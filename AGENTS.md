# Project instructions

## Purpose and scope

This local folder is `/Users/danyal/Source/visionect`; its public GitHub repository
is `danyal/nyt-to-pdf`. It owns the custom NYT PDF-to-PNG HTTP renderer, not the
proprietary Visionect Software Suite. The runtime container retains the name
`nyt-to-image` so existing Unraid and display configuration keeps working.
It also owns A Closer Look's editorial renderer, publication feed and daily
coordinator, and the reusable `codex-worker` runtime used for its AI stages.

## Architecture

- `nyt_server.py`: Bottle WSGI app, HTTP downloader, Poppler conversion, atomic PNG
  replacement. Importing the module must not start the HTTP server.
- `requirements.txt`: pinned Python dependencies, used for tests and Docker.
- `Dockerfile`: Python 3.13 / Debian Trixie, distribution Poppler packages,
  non-root UID 1000, port 8001, cache `/data/nyt_fp.png`, HTTP health check.
- `docker-compose.yml`: standalone renderer for local use; not the production
  definition for Unraid's separate Visionect/Postgres/Redis stack.
- `.github/workflows/publish-image.yml`: test, render smoke test, and GHCR publish.
- `tests/`: stdlib unittest regression coverage plus a real-Poppler smoke script.
- `docs/MIGRATION-2026-11-25.md`: recovered edits, audit evidence, rollback.
- `frame/render.py`: A Closer Look typesetting, reference/prepared-art provenance,
  grayscale conversion, bordered PNGs and render manifests.
- `frame/publication.py`: validated atomic publication, immutable dated editions,
  feed selection, reusable test edition 000, previews and status.
- `frame/daily.py`: trusted host coordinator for research/evidence checks,
  review, reference acquisition, illustration, rendering and publication.
- `worker/shared_runner.mjs`: persistent Node queue runner inside `codex-worker`;
  invokes the installed Codex CLI for one project-scoped job at a time.
- `worker/shared_client.py`: trusted host submission, input snapshots and waiting;
  also provides `python3 -m worker.shared_client` for other projects.
- `worker/Dockerfile` and `worker/.dockerignore`: separate narrow worker build
  context, based on a verified installed Codex runtime. No credentials in images.
- `worker/install_shared_unraid.py`: new-container installation, saved DockerMan
  template and autostart. Refuses to replace an existing container.
- `worker/install_unraid.py`: A Closer Look's User Scripts readiness schedule;
  preserves unrelated schedules and verifies the live crontab.

## Operational documentation

Read the relevant document before changing a pipeline or deployment:

- [Shared worker](docs/SHARED-CODEX-WORKER.md): request interface, persistent
  storage layout, job lifecycle, installation, limits and operations.
- [Daily coordinator](docs/DAILY-WORKER.md): scheduling, Pacific date/cutoff
  rules, reserve, retries, source verification and publication gates.
- [Live delivery record](docs/LIVE-CLOSER-LOOK.md): deployed source versions,
  completed validation and historical rollout evidence. Verify live state before
  assuming an older deployment record is current.
- `worker/config.example.json`: credential-free coordinator configuration.
- Local-only `.local/closer-look/shared-worker/ROLLBACK.md` and
  `verification.json`: exact shared-worker deployment/rollback details and
  verification receipt. Other private deployment records are under
  `.local/closer-look/` and `.local/migration-2026-11-25/`.

Keep this file an instruction and navigation entry point; detailed procedures
belong in those documents. Update both when architecture or operating rules change.

## Preserve display behavior

Preserve width 1480, DPI 600, grayscale conversion, `use_cropbox=True`,
`hide_annotations=True`, first page only, and both recovered HTML offsets:
left -23px and top -35px. Keep `/` and `/image/nyt_fp.png` working. Do not change
these settings based on generic formatting preferences. Render real output when
changing dependencies or conversion behavior; inspect dimensions and layout.

The date follows `America/Los_Angeles`. Missing PDFs should fall back one day at
a time, up to three editions. Failed downloads/conversions must preserve the last
good PNG. `/healthz` must not cause upstream requests or image conversion.

## Preserve A Closer Look behavior

- Keep the approved 1440 × 2560 opaque grayscale output, sixteen fixed gray
  levels and 32px black border. Its profile differs from the NYT settings above.
  Pixel dimensions determine panel layout; PNG ppi metadata is not panel density.
- Keep the numbered A Closer Look header and upper-right date. Use sentence-case
  headlines, useful two-paragraph copy, and no printed "interpreted illustration"
  label. Preserve source images, rights, prompts and generated-art provenance in
  records and previews; reviewed AI art is not a documentary photograph.
- Preserve `/?mode=closer-look`, `/preview`, `/status?mode=closer-look`, immutable
  image URLs and `edition=000`. Test edition 000 is separate from production
  numbering. Never renumber, overwrite or consume numbers for failed editions.
- Use `America/Los_Angeles`, including daylight saving. The feed selects prepared
  editions at 05:00; HTTP requests never trigger AI generation. The coordinator
  checks every 15 minutes and prepares today's missing edition plus a two-day
  future reserve. A full reserve makes the check idle with no AI call.
- Preserve the 04:45 preparation cutoff, refresh-window/late-publication rules,
  three-attempt daily budget, 30-minute backoff and midnight budget reset documented
  in `docs/DAILY-WORKER.md`. Failures preserve the last good image.
- Treat lightweight research, retrieved pages and model reviews as evidence to
  verify. Retain actual source retrieval, claim support, image-specific CC0 rights,
  independent review, real copy-fit and visual checks, and the atomic publisher.
  Respect 403/429 responses; hold unverifiable candidates and choose alternatives.

## Shared worker and persistent data

The Codex container stays running; each job starts a fresh CLI conversation.
It is separate from the HTTP renderer and the short-lived offline render
containers. It has no listening HTTP port or Docker socket. Models run remotely
using the existing ChatGPT login; idle queue polling does not call OpenAI.

Use persistent bind-mounted storage, never the container writable layer, for
login/configuration, project data, inputs, outputs, logs and job status. The
generic layout is `<worker-root>/state/` and
`<worker-root>/projects/<project>/jobs/<job-id>/{inputs,outputs,logs}`. A Closer
Look's coordinator state/history lives under its project's `pipeline/` folder.
Deployment-specific paths are in the private records, not public examples.

Require the validated project slug and versioned request schema. Snapshot inputs
before atomically committing the request, reject path traversal and symlinks,
and keep writes within the job workspace. Run one job at a time. Completed and
queued jobs survive restart; interrupted running jobs are marked interrupted,
not automatically replayed. The caller owns bounded retries and domain checks.
Keep timeout/cancellation behavior and durable failure logs. Do not delete project
data as routine container maintenance.

This is for trusted personal workflows sharing a login and allowance; project
folders are not isolation for untrusted tenants. Preserve the non-root read-only
runtime, resource limits and disabled shell tools unless a task explicitly needs
and validates a capability change. Model/reasoning are configurable; the current
edition workflow uses GPT-6.2 Sol at high reasoning. Credentials must never be
submitted as inputs, printed, committed, or included in build/audit archives.

## Validate changes

Run `python -m unittest discover -s tests -v` in an isolated environment and build
the container for runtime/dependency changes. Run the real Poppler smoke script
inside the built image. For deployment, verify `/healthz`, `/`, the PNG's format
and dimensions, logs, and the actual image digest; process health is not evidence
of newspaper freshness. GitHub builds amd64 for Unraid; local Apple Silicon
verification may use arm64. Keep workflows and external actions pinned by commit.
Shared-worker changes also require Node for `tests/test_shared_worker.py`; do not
claim those checks passed if skipped. For worker runtime changes, build the narrow
worker image and test real job submission/results, timeout/restart behavior and
the edition client. Preserve production assignments during integration tests.
Container heartbeat does not establish login validity, available allowance, job
success, edition freshness or a physical panel update.

## Release and deployment

Publish only from this repository to `ghcr.io/danyal/nyt-to-pdf`. Main updates
`edge`; non-prerelease GitHub releases update `stable`/`latest` and version tags.
Do not repoint stable from an ordinary main push or a prerelease. Use the
workflow's `GITHUB_TOKEN`. Keep the repository and package public as requested.

Production uses Unraid. Preserve the existing container identity, port mapping,
autostart, labels, logging, and image-cache mapping when replacing it. Update both
the running image and Unraid's saved DockerMan template. Deployment-specific
access details, exact backups, and rollback records are in the local ignored
migration directory; keep them out of public documentation. The separate
Visionect Software Suite, Redis, and Postgres services are outside this app's
deployment scope.

Before replacing a live container, inspect `docker diff`, compare `/app` source
against Git and the original image, back up its configuration/cache/template, and
keep a rollback container/image. The user previously edited production directly;
reconcile such edits before recreation. Future source changes belong in Git.
For the shared worker, compare `/opt/codex-worker/shared_runner.mjs` against Git
and its original image. Reconcile Docker-injected init/mount entries separately
from source modifications. Preserve its bind mounts, limits, logging, autostart
and saved template; keep a rollback container/image and private configuration
backup without archiving login state.

## Local-only data

`.local/` holds private audit backups (including original source, Docker inspect,
template, and generated image). Root `bin/`, `include/`, `lib/`, and `pyvenv.cfg`
are a pre-existing virtual environment. `test_images/`, `test.pdf`, and `nyt_fp.png`
are old/generated newspaper assets. Keep them out of Git and Docker contexts;
do not delete them merely to clean the repository. The root Docker context
explicitly allows only the delivery Dockerfile, server/dependencies and required
publication modules; the worker has its own separate allowlisted context. Never
publish real configuration secrets, newspaper PDFs/PNGs, or local audit archives.
