# pitchpage

One command turns a Google Maps business into a polished one-page demo website — built for cold outreach: make a demo site for a local business that has none, send it to the owner, collect feedback, get paid.

**No scraping.** Scraping Google Maps violates Google's Terms of Service. pitchpage only uses the official [Places API (New)](https://developers.google.com/maps/documentation/places/web-service/place-details) with your own API key, or data you type in yourself.

The same fictional cafe, built once per theme (regenerate with `./demo/screenshots.sh`):

| `clean` theme | `bold` theme |
| --- | --- |
| ![Sunrise Cafe demo site in the clean theme: light layout with hero photo, call and directions buttons, service cards, hours table, and the outreach banner](assets/theme-clean.png) | ![Sunrise Cafe demo site in the bold theme: dark layout with oversized uppercase headline, outlined buttons, dark service cards, and the outreach banner](assets/theme-bold.png) |

## Quickstart

```sh
uv sync
uv run pitchpage init biz.json      # fill in the template by hand
uv run pitchpage build biz.json && uv run pitchpage serve out
```

If you have a `GOOGLE_PLACES_API_KEY`, you can pre-fill the template from a [place ID](https://developers.google.com/maps/documentation/places/web-service/place-id) instead of typing: `uv run pitchpage fetch PLACE_ID`. Note that requesting `reviews` bills at the Enterprise + Atmosphere SKU. Either way you still add `services` and `photos` yourself — the API doesn't provide them.

Copy `pitchpage.toml.example` to `pitchpage.toml` to get the outreach banner ("Demo built for X by you — want it live?") with your contact and feedback-form link on every site you build. That banner is the whole outreach loop in v1.

For an outreach run: `uv run pitchpage build --all leads/*.json` builds one site per lead under `out/<business-slug>/`.

If `ANTHROPIC_API_KEY` is set, one Claude call rewrites the headline/tagline/service blurbs from the business data; otherwise (or with `--no-llm`) a deterministic template copywriter is used. Tests only exercise the deterministic path.

## Demo

Run `./demo/demo.sh` (offline, builds a fictional cafe in both themes):

```
Built demo/out-clean/index.html
Built demo/out-bold/index.html

<title>Sunrise Cafe — Fresh, local, and made with care. Come hungry.</title>
<title>Sunrise Cafe — Fresh, local, and made with care. Come hungry.</title>

total 16
drwxr-xr-x@ 4 ryanwang  staff   128 Aug 23 15:36 .
drwxr-xr-x@ 8 ryanwang  staff   256 Aug 23 15:36 ..
drwxr-xr-x@ 3 ryanwang  staff    96 Aug 23 15:36 assets
-rw-r--r--@ 1 ryanwang  staff  5675 Aug 23 15:36 index.html

Preview it: uv run pitchpage serve demo/out-clean
```

To put a demo live for a prospect, drag the output folder into [Netlify Drop](https://app.netlify.com/drop), or:

```sh
npx wrangler pages deploy demo/out-clean --project-name sunrise-cafe
```

## Design

```
biz.json ──┐
           ├─ Business (pydantic) ─ copywriter ─┐
Places API ┘        │                           ├─ Jinja2 theme ─ out/index.html
                    │       pitchpage.toml ─────┘                 out/assets/
                    └─ (validation is the input contract)
```

- Two input paths (official API or hand-filled JSON) normalize into one `Business` model; everything downstream trusts it. `pydantic` is the input contract, `jinja2` does the rendering — those are the only two runtime dependencies.
- Each theme is one self-contained Jinja2 template (inline CSS/JS), so a built site is a single `index.html` plus copied photos. Nothing to bundle, nothing to break.
- The copywriter is deterministic by default (category phrasing tables). The Claude path is optional and falls back to the templates on any failure, so builds never hard-depend on an API.
- Golden-file tests pin the exact HTML output of both themes; `pytest --update-golden` re-records after intentional template changes.

## Limitations

- No deploys — you drag the folder to Netlify/Cloudflare yourself (see above).
- Hero image only; no photo gallery, and photos are never downloaded from the Places API (separate billed endpoint).
- One page, English only, no CMS, no analytics.
- The Places client has no retry/backoff — it's a one-shot fetch you run once per lead.
- Template copy is serviceable, not brilliant. The Claude path is better but optional.

## Why I built this

I do backend work and use coding agents daily, and I kept seeing the same thing in my neighborhood: good businesses with no website, or a Facebook page from 2014. The classic hustle — build them a demo first, then ask — always stalled for me on the boring parts: normalizing whatever data I had, getting the meta tags right, remembering to swap the phone number. So I turned the whole loop into one command with a pydantic model in the middle and golden tests around the output. The part I care most about is what it doesn't do: no scraping, no fake reviews, and the LLM copywriting degrades to plain templates so the pipeline never blocks on an API key.

## License

MIT
