# pitchpage — contributor guide for coding agents

Generates a static one-page demo website for a local business. Python 3.11+, uv, src layout, console script `pitchpage`.

## Build / test / lint

```sh
uv sync                          # install (dev deps included)
uv run pytest                    # full suite — offline, no API keys
uv run pytest --update-golden    # re-record tests/goldens/*.html after template changes
uv run ruff check .              # lint; must be clean
./demo/demo.sh                   # end-to-end smoke run
```

## Map

| Path | Role |
|---|---|
| `src/pitchpage/model.py` | pydantic models — the validated input contract |
| `src/pitchpage/places.py` | official Places API client + `normalize()`; injectable transport |
| `src/pitchpage/copywriter.py` | deterministic `template_copy`; `claude_copy` falls back on any error |
| `src/pitchpage/build.py` | Jinja2 render of `templates/{clean,bold}.html.j2`, photo copying |
| `src/pitchpage/cli.py` | argparse: `init`, `fetch`, `build`, `serve` |
| `src/pitchpage/serve.py` | http.server wrapper (untested by design) |
| `tests/` | golden-file HTML tests, stub transport/client tests, CLI tests |

## Rules

- Tests stay offline and keyless. LLM and HTTP calls are stubbed; the deterministic copywriter is the only path tests exercise.
- Goldens are byte-identical. Never regenerate them without reviewing the HTML diff.
- v1 non-goals — do not implement: deploys, CMS, multi-page, galleries, retries/backoff, async.
- Never scrape Google Maps. Data comes from the official Places API or hand-edited JSON only.
- Minimum code that solves the problem; no speculative abstraction.

## Done means

`uv run pytest` passes, `uv run ruff check .` is clean, and any template change comes with intentionally reviewed golden updates.
