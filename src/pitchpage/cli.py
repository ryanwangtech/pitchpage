"""pitchpage CLI: init, fetch, build, serve."""

import argparse
import contextlib
import json
import os
import sys
from pathlib import Path

from pydantic import ValidationError

from . import __version__
from .build import THEMES, build_site, slugify
from .copywriter import claude_copy, template_copy
from .model import INIT_TEMPLATE, Business, SiteConfig
from .places import fetch_place, normalize
from .serve import serve


def _err(msg: str) -> int:
    print(f"pitchpage: {msg}", file=sys.stderr)
    return 1


def _cmd_init(args) -> int:
    path = Path(args.path)
    if path.exists() and not args.force:
        return _err(f"{path} already exists (use --force to overwrite)")
    path.write_text(json.dumps(INIT_TEMPLATE, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote template to {path}. Fill it in, then run: pitchpage build {path}")
    return 0


def _cmd_fetch(args) -> int:
    api_key = os.environ.get("GOOGLE_PLACES_API_KEY")
    if not api_key:
        return _err("GOOGLE_PLACES_API_KEY is not set")
    out = Path(args.output)
    if out.exists() and not args.force:
        return _err(f"{out} already exists (use --force to overwrite)")
    try:
        biz = normalize(fetch_place(args.place_id, api_key))
    except Exception as exc:
        return _err(f"fetch failed: {exc}")
    out.write_text(biz.model_dump_json(indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}. Now fill in 'services' and 'photos' by hand — the API doesn't have them.")
    return 0


def _load_config(path: str) -> SiteConfig | None:
    if not Path(path).exists():
        print(
            f"pitchpage: no config at {path}; building without the outreach banner",
            file=sys.stderr,
        )
        return None
    return SiteConfig.from_toml(path)


def _cmd_build(args) -> int:
    inputs = [Path(p) for p in args.biz_json]
    if len(inputs) > 1 and not args.all:
        return _err("multiple inputs require --all")
    try:
        config = _load_config(args.config)
    except Exception as exc:
        return _err(f"bad config {args.config}: {exc}")

    use_claude = bool(os.environ.get("ANTHROPIC_API_KEY")) and not args.no_llm
    for biz_path in inputs:
        try:
            biz = Business.model_validate_json(biz_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, ValidationError) as exc:
            return _err(f"invalid business file {biz_path}: {exc}")
        copy = claude_copy(biz) if use_claude else template_copy(biz)
        out_dir = Path(args.output) / slugify(biz.name) if args.all else Path(args.output)
        try:
            index = build_site(biz, args.theme, out_dir, config, copy, base_dir=biz_path.parent)
        except OSError as exc:
            return _err(f"build failed for {biz_path}: {exc}")
        print(f"Built {index}")
    return 0


def _cmd_serve(args) -> int:
    if not Path(args.dir).is_dir():
        return _err(f"{args.dir} is not a directory (run 'pitchpage build' first?)")
    with contextlib.suppress(KeyboardInterrupt):
        serve(args.dir, args.port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pitchpage",
        description="Turn a Google Maps business into a one-page demo website.",
    )
    parser.add_argument("--version", action="version", version=f"pitchpage {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="write an annotated biz.json template")
    p.add_argument("path", nargs="?", default="biz.json")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=_cmd_init)

    p = sub.add_parser("fetch", help="fetch business data from the Google Places API")
    p.add_argument("place_id")
    p.add_argument("-o", "--output", default="biz.json")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=_cmd_fetch)

    p = sub.add_parser("build", help="render the site")
    p.add_argument("biz_json", nargs="+")
    p.add_argument("--theme", choices=THEMES, default="clean")
    p.add_argument("-o", "--output", default="out")
    p.add_argument("--config", default="pitchpage.toml")
    p.add_argument("--all", action="store_true", help="batch mode: one site per input")
    p.add_argument("--no-llm", action="store_true", help="skip Claude even if key is set")
    p.set_defaults(func=_cmd_build)

    p = sub.add_parser("serve", help="preview a built site locally")
    p.add_argument("dir", nargs="?", default="out")
    p.add_argument("--port", type=int, default=8000)
    p.set_defaults(func=_cmd_serve)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
