# pitchpage — SPEC (v1)

One command turns a Google Maps business into a polished one-page demo website, for cold outreach to local businesses. Python 3.11+, uv, src layout, console script `pitchpage`.

## Pinned external interfaces (verified 2026-08-23)

- **Places API (New) Place Details** — `GET https://places.googleapis.com/v1/places/{PLACE_ID}` with headers `X-Goog-Api-Key: <key>` and `X-Goog-FieldMask` (mask is REQUIRED or the API errors). Pin the mask constant to exactly: `displayName,formattedAddress,nationalPhoneNumber,websiteUri,regularOpeningHours,rating,userRatingCount,reviews,primaryType,types`. Response fields: `displayName.text`, `formattedAddress`, `nationalPhoneNumber`, `websiteUri`, `regularOpeningHours.weekdayDescriptions[]` (strings like "Sun: 18:00–06:00"), `rating`, `userRatingCount`, `primaryType`, `types[]`, `reviews[]` with `rating`, `text.text`, `authorAttribution.displayName`, `relativePublishTimeDescription`. Note in README: `reviews` bills at the Enterprise+Atmosphere SKU. Sources: https://developers.google.com/maps/documentation/places/web-service/place-details , https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places
- **Keyless map embed** — iframe `src="https://www.google.com/maps?q={urlencoded query}&output=embed"` (verified: 301s to Google's official `https://www.google.com/maps/embed?origin=mfe&pb=...`, loads without a key). Directions CTA: `https://www.google.com/maps/dir/?api=1&destination={urlencoded}` — Maps URLs are documented keyless ("You don't need a Google API key to use Maps URLs"). Source: https://developers.google.com/maps/documentation/urls/get-started
- **Anthropic SDK (optional path only)** — package `anthropic` (1.x, Python ≥3.10). `from anthropic import Anthropic`; client reads `ANTHROPIC_API_KEY` env var. Call: `client.messages.create(model="claude-opus-5", max_tokens=1024, messages=[{"role": "user", "content": prompt}])`; text at `message.content[0].text`. No prefill (rejected on current models), no `thinking` param needed. Source: https://github.com/anthropics/anthropic-sdk-python

## v1 scope checklist

- [ ] `Business` + `SiteConfig` pydantic models (schemas below)
- [ ] `pitchpage init` writes annotated biz.json template
- [ ] `pitchpage fetch` — Places client + normalizer (mapping below)
- [ ] Deterministic copywriter (category phrasing tables), optional Claude copywriter with hard fallback
- [ ] `pitchpage build` — Jinja2 render, themes `clean` and `bold`, single self-contained index.html (inline CSS/JS) + `assets/` for copied local photos
- [ ] Dismissible outreach banner from `pitchpage.toml` (localStorage key `pitchpage-banner`)
- [ ] `pitchpage build --all` batch mode; `pitchpage serve` (stdlib http.server)
- [ ] Tests (plan below), ruff clean, CI workflow, README per repo standards (must state: no scraping — Google Maps scraping violates ToS; only official API or manual entry)

## NON-GOALS (v1)

No deploys (README shows manual Netlify drop / `wrangler pages deploy`), no CMS, no multi-page, no analytics, no photo download from Places (media endpoint = separate billed call; photos come from user-supplied paths/URLs), no photo gallery (hero image only), no i18n, no Lighthouse tooling (just semantic HTML + meta/og tags), no retry/backoff logic in the Places client, no async.

## File tree (exact)

    pitchpage/
    ├── README.md  LICENSE  CLAUDE.md  AGENTS.md  pyproject.toml  .gitignore
    ├── pitchpage.toml.example
    ├── .github/workflows/ci.yml
    ├── src/pitchpage/
    │   ├── __init__.py        # __version__ = "0.1.0"
    │   ├── cli.py             # argparse subcommands: init, fetch, build, serve
    │   ├── model.py           # Business, Service, Testimonial, SiteConfig
    │   ├── places.py          # FIELD_MASK const, fetch_place(), normalize()
    │   ├── copywriter.py      # Copy dataclass, template_copy(), claude_copy()
    │   ├── build.py           # build_site(), slugify(), theme loading
    │   ├── serve.py           # serve(dir, port) via http.server
    │   └── templates/clean.html.j2, bold.html.j2   # each self-contained (inline <style>/<script>)
    ├── demo/demo.sh, demo/sunrise_cafe.json, demo/photos/hero.jpg (any small CC0 jpg)
    └── tests/
        ├── conftest.py        # --update-golden pytest option; fixture loaders
        ├── fixtures/biz_cafe.json, biz_plumber.json, place_details_cafe.json, pitchpage.toml
        ├── goldens/clean.html, bold.html
        └── test_model.py  test_places.py  test_copywriter.py  test_build_golden.py  test_cli.py

## CLI surface (argparse; exact flags; exit 0 ok / 1 any error with message on stderr)

- `pitchpage init [PATH]` — PATH default `biz.json`; refuses existing file unless `--force`.
- `pitchpage fetch PLACE_ID [-o PATH] [--force]` — `-o` default `biz.json`; requires env `GOOGLE_PLACES_API_KEY` (error if unset). Writes normalized biz.json; prints reminder to fill `services` and `photos` by hand.
- `pitchpage build BIZ_JSON... [--theme {clean,bold}] [-o OUT] [--config PATH] [--all] [--no-llm]` — theme default `clean`, `-o` default `out`, `--config` default `./pitchpage.toml` (missing file = banner omitted + stderr note). One input → `OUT/index.html` (+ `OUT/assets/`). Multiple inputs require `--all` (error otherwise) → `OUT/<slug>/index.html` each. `--no-llm` forces deterministic copy even if `ANTHROPIC_API_KEY` is set.
- `pitchpage serve [DIR] [--port N]` — DIR default `out`, port default 8000.

## Data formats

**biz.json / Business** (extra keys starting with `_` ignored via pydantic `extra="ignore"` + template uses `_instructions` list of strings): `name: str` (required, min 1); `category: str = "business"`; `phone: str = ""`; `address: str = ""`; `website: str = ""`; `maps_query: str = ""` (empty → `f"{name} {address}"`); `hours: list[str] = []` (weekday-description strings, rendered as table rows split on first `": "`); `services: list[Service] = []` (`name: str`, `blurb: str = ""` — empty blurb filled by copywriter); `testimonials: list[Testimonial] = []` (`quote: str`, `author: str = "A customer"`, `rating: int | None = None`, 1–5); `photos: list[str] = []` (local paths relative to the biz.json, or http(s) URLs); `brand_color: str = "#2563eb"` (must match `^#[0-9a-fA-F]{6}$`); `rating: float | None`; `review_count: int | None`.

**pitchpage.toml / SiteConfig**: table `[author]` with `name: str` (required), `email: str = ""`, `feedback_url: str = ""`. Parsed with stdlib `tomllib`. Banner text: `Demo built for {business} by {name} — want it live? {email} · Feedback: {feedback_url}` (empty parts and their separators dropped).

**Places normalization** (`normalize(raw) -> Business`, every source field optional): `displayName.text`→name; `primaryType` else `types[0]` else `"business"`→category; `nationalPhoneNumber`→phone; `formattedAddress`→address; `websiteUri`→website; `regularOpeningHours.weekdayDescriptions`→hours; `rating`→rating; `userRatingCount`→review_count; `reviews` filtered to rating≥4, first 3 in API order, `text.text` truncated to 280 chars→testimonials(quote, author=`authorAttribution.displayName`, rating). photos/services always empty. `fetch_place(place_id, api_key, transport=None)` — transport is `Callable[[url, headers], dict]`, default stdlib `urllib.request`; tests inject a stub. `tests/fixtures/place_details_cafe.json` is a hand-recorded response using exactly the pinned field names (include reviews, weekdayDescriptions, primaryType).

## Copywriter

`Copy(headline: str, tagline: str, blurbs: dict[str, str])` (blurbs keyed by service name). `template_copy(biz)` is a pure function: map category to bucket — food_drink (cafe, restaurant, bakery, bar, pizza…), beauty (hair_salon, barber, nail_salon, spa…), trades (plumber, electrician, roofer, hvac, contractor…), health (dentist, doctor, chiropractor, veterinarian…), fitness (gym, yoga…), auto (car_repair, car_wash, car_dealer…), retail (store, florist, shop…), else default. Each bucket: one headline format, one tagline format, 3 blurb formats cycled by service index (`.format(name=..., service=...)`). Substring match on category, first bucket wins, order fixed. `claude_copy(biz, client=None)`: lazy-import anthropic (ImportError → fallback); one `messages.create` (model `claude-opus-5`, max_tokens 1024) asking for strict JSON `{"headline","tagline","blurbs"}` given the business JSON incl. testimonials; parse `content[0].text` with `json.loads` (strip markdown fences if present). ANY exception → `template_copy` + stderr warning. build.py picks claude path only when `ANTHROPIC_API_KEY` set and not `--no-llm`. User-provided non-empty `Service.blurb` always wins over generated.

## Themes (both templates, Jinja2 autoescape on)

Shared content contract: `<html lang="en">`, viewport meta, `<title>`, meta description, og:title/og:description/og:type=website (og:image only if photos[0] is http(s)); header hero (photos[0] as background if present, else brand_color gradient) with headline, tagline, CTA buttons `tel:{phone}` and directions URL (each rendered only if source field non-empty); services grid (section omitted if empty); hours `<table>` (omitted if empty); testimonials with ★ from rating; map iframe (pinned embed URL); footer with rating/review_count if present; banner div (only when config present) with dismiss button + ≤5-line inline JS using localStorage. clean = light, system-ui font stack, brand_color accents. bold = dark hero, oversized type, brand_color section blocks. `build_site(biz, theme, out_dir, config, copy)` copies local photos to `out/assets/` (rewrites src), passes URLs through. `slugify(name)`: lowercase, non-alnum→`-`, collapse/strip `-`.

## Test plan (all offline, no keys; goldens byte-identical; `pytest --update-golden` rewrites them)

- `test_model.py` — init template output parses into Business; `_instructions` ignored; bad brand_color and rating=6 rejected; defaults applied.
- `test_places.py` — stub transport: fetch_place hits exact URL `https://places.googleapis.com/v1/places/X` with exact `X-Goog-Api-Key`/`X-Goog-FieldMask` headers (asserted verbatim vs FIELD_MASK); normalize(place_details_cafe.json) → exact expected Business (proves every mapping incl. review filter/truncation); normalize({}) and missing-reviews/hours responses still yield a valid Business.
- `test_copywriter.py` — template_copy on biz_cafe is exact expected strings (twice → identical, proves determinism); plumber → trades bucket; unknown category → default bucket; claude_copy with stub client returning canned JSON parses correctly, and stub raising → falls back to template_copy (proves no-network fallback).
- `test_build_golden.py` — build biz_cafe with fixture pitchpage.toml, theme clean == goldens/clean.html; same for bold; build without config → no banner markup; local photo copied to assets/ and src rewritten.
- `test_cli.py` — via `cli.main([...])`: init writes file, refuses overwrite, `--force` works; fetch without env var errors cleanly; build --all with both fixture bizs creates `out/biz-name-slug/index.html` × 2; multiple inputs without `--all` errors; `--no-llm` accepted. serve is not tested (thin http.server wrapper — document in CLAUDE.md).

## Demo script (demo/demo.sh, offline; real output captured into README)

`set -euo pipefail; cd "$(dirname "$0")/.."` then: build sunrise_cafe.json clean → `demo/out-clean`, bold → `demo/out-bold` (with pitchpage.toml.example copied as config); `grep -o '<title>.*</title>'` both; `ls -la` one output dir; print next-step hint (`pitchpage serve demo/out-clean`). demo/sunrise_cafe.json: complete fictional cafe (7 hours lines, 3 services, 2 testimonials, brand_color `#c2703d`, photo `photos/hero.jpg`).

## Dependencies (pin the justification in README)

Runtime: `pydantic>=2` (schema validation is the product's input contract), `jinja2>=3` (templating). Optional extra `llm`: `anthropic>=1.0`. Dev: `pytest`, `ruff`. Everything else stdlib (argparse, urllib.request, tomllib, http.server, json, shutil). CI: ubuntu-latest, `astral-sh/setup-uv@v5` + `uv sync --dev` (no llm extra — proves fallback), `uv run ruff check .`, `uv run pytest`.
