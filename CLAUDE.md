# pitchpage — agent notes

Static one-page demo-site generator for local businesses. Python 3.11+, uv, src layout.

## Commands

- Setup: `uv sync`
- Tests: `uv run pytest` (all offline, no keys needed)
- Re-record goldens after intentional template changes: `uv run pytest --update-golden`
- Lint: `uv run ruff check .`
- Demo: `./demo/demo.sh`

## Architecture

- `src/pitchpage/model.py` — `Business`/`Service`/`Testimonial`/`SiteConfig` (pydantic). The single input contract; everything downstream trusts a validated `Business`.
- `src/pitchpage/places.py` — Places API (New) client. `FIELD_MASK` is pinned; `fetch_place(place_id, key, transport=)` takes an injectable transport (tests pass a stub, default is urllib). `normalize(raw)` maps the response to `Business`.
- `src/pitchpage/copywriter.py` — `template_copy` (deterministic category buckets) and `claude_copy` (optional; ANY failure falls back to `template_copy`).
- `src/pitchpage/build.py` — `build_site()` renders `templates/{clean,bold}.html.j2` (self-contained, inline CSS/JS), copies local photos to `out/assets/`.
- `src/pitchpage/cli.py` — argparse subcommands `init | fetch | build | serve`. `main(argv) -> int`, exit 1 with message on stderr.
- `src/pitchpage/serve.py` — thin http.server wrapper; intentionally untested.

## Conventions

- Tests must stay offline and keyless: stub transports and stub Anthropic clients only. Never call a real API in tests.
- Golden files (`tests/goldens/*.html`) are byte-identical assertions. Template edits require `--update-golden` plus a look at the diff.
- Non-goals for v1 (do not add): deploys, multi-page, photo galleries, retries, async, i18n.
- No scraping of Google Maps, ever — official API or manual entry only.

## Definition of done

`uv run pytest` green, `uv run ruff check .` clean, goldens updated deliberately (never blindly), README examples still true.
