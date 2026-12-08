# nyt-to-pdf

A small service for a Visionect e-paper display. It downloads the New York Times
front-page **PDF**, converts its first page to **PNG**, and serves an HTML wrapper.
The repository name describes the source document; the display consumes PNG/HTML.

## Endpoints and display settings

- `GET /`: refresh the front page and return the display HTML.
- `GET /image/nyt_fp.png`: return the last successfully rendered image.
- `GET /healthz`: process health, without downloading or rendering a newspaper.

The renderer tries today, yesterday, and the day before when an edition returns
404. Other download/render failures are logged. An existing image is served on
failure; without one, `/` returns HTTP 502. Health alone does not prove freshness.
Downloads use connect/read timeouts; rendering has a 60-second timeout.

Rendering preserves the recovered deployment's settings: 1480-pixel width,
600 DPI, grayscale conversion, PDF crop box, hidden annotations, and HTML offsets
of `margin-left: -23px; margin-top: -35px;`. Height follows the PDF aspect ratio.
The November 25, 2026 baseline was 1480 × 2665 pixels.

## Run

```sh
docker compose up -d
# Or build the current local source:
docker compose up -d --build
```

Open `http://localhost:10070/`. The container listens on port 8001 and runs as UID
1000. Compose stores the rendered PNG in the `nyt-cache` volume at `/data`.
`TZ` defaults to `America/Los_Angeles`; `IMAGE_PATH` defaults to `/data/nyt_fp.png`
inside Docker. No NYT or Visionect credentials are required.

The historical compose file in this folder described the separate proprietary
Visionect Software Suite, Postgres, and Redis. It was not the deployment for this
app. The replacement compose file runs only this custom renderer. Existing Unraid
vendor containers remain managed separately.

## Development and tests

Use Python 3.13 and Poppler (`poppler-utils` / Homebrew `poppler`). Keep the
environment in `.venv/`, rather than putting it directly in the project root.

```sh
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
docker build -t nyt-to-pdf:qa .
docker run --rm -i --network none --entrypoint python nyt-to-pdf:qa - < tests/smoke_render.py
```

Unit tests exercise missing-edition fallback, HTTP errors, cached-image survival,
display offsets, static-image restrictions, and health behavior. The container
smoke test also exercises real Poppler with a generated PDF, without NYT access.

## A Closer Look daily feed

Use `/?mode=closer-look` for the prepared daily edition. `/preview` fits it to a
browser window, and `/status?mode=closer-look` reports freshness and worker
progress. Add `edition=000` for the permanent bordered test edition. Production
editions change at 05:00 Pacific; a missing edition retains the last good image
with explicit stale status.

The [daily Unraid worker](docs/DAILY-WORKER.md) uses the existing isolated Codex
ChatGPT login to research, check, illustrate, render and publish editions ahead
of time. It runs separately from the HTTP renderer; credentials and daily assets
are excluded from the delivery image. See [deployment verification](docs/LIVE-CLOSER-LOOK.md).
AI stages use a persistent [shared Codex worker](docs/SHARED-CODEX-WORKER.md)
with project-scoped persistent inputs, outputs and logs; other trusted workflows
can use the same submission interface.

## A Closer Look — local template prototype

The first edition is a native portrait study for the daily curiosity series.
It uses a public-domain Met photograph, separately typeset copy, licensed bundled
fonts, a numbered header and the edition date at the upper right.

```sh
.venv/bin/python -m frame.render
.venv/bin/python -m http.server 8761 --bind 127.0.0.1 --directory .local/closer-look/001
```

Open `http://127.0.0.1:8761/` to compare the 16-level panel export with its grayscale
master, compare original/cleaned image backgrounds, show/hide the simulated frame,
or switch to actual pixels. The generated PNGs and preview are under
`.local/closer-look/001/`; edit `content/closer-look/001-glass-armonica.json` for
copy and `frame/render.py` for layout, then rerender. Source/asset provenance is
recorded with the edition. Font licenses are included under `assets/fonts/`.

All page exports are 1440 × 2560, opaque grayscale. The original photograph is
retained; the prepared transparent asset uses AI background extraction and is
composited onto flat white. The numbered header and two paragraphs are typeset by
the renderer. Sources/credits remain in the record and browser preview rather
than in a printed footer. The frame surround simulates the hardware. The two
download links offer the native panel PNG either without a border (`.png`) or
with a 32px black border inside the canvas (`-framed.png`), preserving every
interior pixel and the original dimensions. The
panel export uses 16 fixed gray values; its 94 ppi metadata does not control the
hardware's pixel density. Physical-frame readability and tonal treatment still
need review. This prototype does not change the NYT service or container, and
daily preparation/URL dispatch remain implementation work in the plan.

The second study, **Built by one cell**, applies the same layout to a historical
radiolarian engraving and two sourced paragraphs:

```sh
.venv/bin/python -m frame.render --record content/closer-look/002-radiolaria.json --output-dir .local/closer-look/002
.venv/bin/python -m http.server 8762 --bind 127.0.0.1 --directory .local/closer-look/002
```

Open `http://127.0.0.1:8762/` for edition 002. Its source already has a clean white
background and is used without AI editing. Number/date identify a proposed edition;
creating a template preview does not publish or schedule it on the frame.

An additional [illustration trial](content/closer-look/ILLUSTRATION-TRIAL.md)
compares both current editions with reference-based redraws tailored to the
panel. Run `.venv/bin/python -m frame.compare_illustrations` to rebuild its
side-by-side preview and eight-PNG device-test ZIP. The current device-tested
editions remain intact; regenerated variants retain their interpretive-drawing
provenance in the record and preview metadata.

The [hosted generation trial](docs/automation-trial/README.md) packages the brief,
approved renderer/fonts and radiolaria example for a fresh ChatGPT Work run.
Run `.venv/bin/python -m frame.export_automation_trial` to build and verify its
selectively included input ZIP. The trial returns downloadable edition files;
daily operation and live publication require further implementation.
The [trial results](docs/automation-trial/RESULTS.md) record successful hosted
generation, native-file checks, an automatic clock/attachment test, a scheduled
private Drive upload and direct Unraid retrieval/validation. A separate Codex CLI
worker also signed into ChatGPT on Unraid and generated a real reference-based
image in a noninteractive test, without an API key. A separate renderer matched
the Mac's framed and unframed PNG pixels after adding a missing font-shaping
dependency. A subsequent fresh
[articulated-dragon edition 005](content/closer-look/005-artic-1888-146-articulated-dragon.json)
ran research, source-image acquisition, native artwork generation and bordered
PNG rendering from Unraid. It uses the selected 32px border and a factual
subtitle without an illustration-method label. This was a supervised staged run,
including copy repair and independent source/artwork review; it does not establish
unattended daily operation or artwork approval on the panel. See
[runtime options](docs/automation-trial/UNRAID-OPTIONS.md) for the durable launcher,
runtime pinning, state, retries, review, deadline and publication work that remains.

## A Closer Look live feed

Use the existing renderer host/port with `/?mode=closer-look`. For a dated preview,
append `&date=2026-12-07`. The first production edition is **001**, assigned to
December 7, 2026; prototype numbers are separate. Publication changes at **05:00
America/Los_Angeles**, including daylight saving. Main headlines use sentence case.

`/status?mode=closer-look` reports current/next readiness and stale content. Reads
serve prepared immutable bordered PNGs; they never run research or generation.
Before the first publication boundary the rolling feed returns 503, while the
dated preview is available. Later failures retain the last good edition's real
number/date. Existing `/`, `/?mode=nyt` and `/image/nyt_fp.png` keep working.

See [delivery and publishing](docs/LIVE-CLOSER-LOOK.md). Daily unattended generation
is a separate follow-up; this release supplies the feed and the reviewed first
edition. The HTTP image contains no generated artwork, fonts or worker credentials.

## Publishing and updating

Repository: https://github.com/danyal/nyt-to-pdf

Image: `ghcr.io/danyal/nyt-to-pdf`

GitHub Actions tests changes and builds a Linux amd64 image for Unraid. Pull
requests build and test without publishing. Main-branch pushes publish `edge`
and `sha-<commit>`; version tags publish the version. Publishing a non-prerelease
GitHub release additionally advances `stable` and `latest`. Thus ordinary code
pushes do not change the image followed by the display.

```sh
git tag v1.4.0
git push origin v1.4.0
gh release create v1.4.0 --title 'v1.4.0' --notes-file RELEASE_NOTES.md
```

Create a fresh release-notes file for the release you are publishing. Release
publishing uses the workflow's built-in `GITHUB_TOKEN`, with `packages: write`;
no personal registry token is stored. The container package must be public for
anonymous Unraid pulls. Existing version tags are for rollback; do not move them.

Unraid's `nyt-to-image` container follows `ghcr.io/danyal/nyt-to-pdf:stable` on
host port 10070. Publishing and installing are separate operations: Unraid can
detect a new image; applying an update recreates the container. This migration
does not enable scheduled automatic installation. Keep persistent cache ownership
compatible with UID 1000. See `docs/MIGRATION-2026-11-25.md` for audit and rollback.
