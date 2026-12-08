# A Closer Look delivery

The first production edition is **001**, dated **December 7, 2026**. Prototype
numbers are separate. Later deployments and retries preserve the production
sequence. Main headlines use sentence case, preserving names and acronyms.

Deployed on December 6, 2026 Pacific time as
[v1.5.0](https://github.com/danyal/nyt-to-pdf/releases/tag/v1.5.0), source commit
`6bdb744f981e6d52b3938101b683cda366311382`. The public amd64 image digest is
`sha256:97fa11533df34df60c015a3734199d9982dcb5437228ae38db79b285ec2e58cc`.
The running image and saved Unraid template were updated; the previous container
and private configuration/cache backups were retained for rollback.

Verification passed 28 tests and both container smoke checks in GitHub. The
published image then passed isolated and live checks for both modes. LAN checks
confirmed the exact 1440 × 2560 bordered artwork and the December 6 NYT front
page at 1480 × 2665 with the recovered offsets. The running release was also
checked against its real prepared data at a simulated 04:59:59/05:00 Pacific
boundary. These checks establish feed readiness; physical-frame placement still
needs observation. Daily research/generation remains disabled.

Use the existing renderer host and port with `/?mode=closer-look` in Visionect.
Keep the URL without a date for daily use. For explicit preview, append
`&date=2026-12-07`. The root `/` and `/?mode=nyt` retain the existing newspaper
behavior and image offsets.

For desktop/mobile review, use `/preview` or `/preview?date=2026-12-07`. This
separate browser page fits the complete image to the available window and links
to the native-size page and PNG download. Use `/?mode=closer-look` in Visionect:
its image remains 1440 × 2560 without browser-preview scaling. The native page
also allows scrolling when opened in a smaller browser window. Both pages use
the identical immutable PNG; preview styling does not alter the artwork.

The HTTP server handles concurrent connections and expires idle/incomplete
connections after five seconds. A slow NYT refresh does not block health,
status or prepared-edition requests; concurrent newspaper reads share the last
good PNG while one refresh is in progress. Socket regressions and a container
smoke check cover browser speculative connections, which the initial sequential
v1.5.0 deployment checks did not detect.

The observed browser stall was fixed and deployed as
[v1.5.1](https://github.com/danyal/nyt-to-pdf/releases/tag/v1.5.1), source
`db9335d369a5961eafc9373e984c39452f152356`. Verification passed 32 tests and three
container smoke checks. The released server responded while six idle sockets
were held open, and the complete 1440 × 2560 preview image loaded in Chrome.
LAN endpoint responses were approximately 40–70ms; container health remained
healthy afterward. The original prepared PNG, edition 001 and publication date
were unchanged.

Browser fitting and native-page scrolling were deployed as
[v1.5.2](https://github.com/danyal/nyt-to-pdf/releases/tag/v1.5.2), source
`2de467b57fbdb92f71fca804d583ee722ced93fb`. The public amd64 image digest is
`sha256:130c798bec12f69b86300c6672190112a00bdcde12d94ab13ce78120bc71c478`.
All 32 tests and three container smoke checks passed. Live Chrome verification
confirmed that the complete preview fits its window and the native 1440 × 2560
page scrolls to the bottom. The PNG is unchanged, container health is healthy,
and recent logs contain no tracebacks. Physical-frame placement remains untested.

The publication day starts at **05:00 America/Los_Angeles**, including daylight
saving. Before that time the rolling URL retains the preceding publication day;
an explicit dated preview can show a prepared future edition. If no past production edition exists, the feed can show the separately published
test edition 000. Without a valid test edition it returns HTTP 503. A future
production edition is never shown early. `/status?mode=closer-look` reports current and next-date
readiness without generating content.

Delivery only reads validated local files. Each HTML response pins an immutable
PNG URL so later publication cannot change the image between the HTML and PNG
GETs. HTML/status use `no-store`; artifact URLs use immutable caching. Unknown or
duplicate modes and invalid dates are rejected. Missing/corrupt current content
falls back to the last valid past edition, retaining its real number and date.
Without a valid past edition the feed returns 503. `/healthz` remains process-only.

The display export is 1440 × 2560, opaque grayscale, with sixteen fixed gray
levels and a 32px black border. The main HTTP image contains only delivery code;
artwork, fonts, worker credentials and research archives are excluded from its
Docker context. Preparation/rendering runs separately with the verified font
shaping stack.

Publish an already reviewed, assigned, rendered edition with:

```sh
python -m frame.publication --root /data/closer-look --record RECORD.json --manifest RENDER-MANIFEST.json --png BORDERED.png
```

The publisher checks the record/render identity, actual PNG profile, palette,
border and header assignment. Production requires `trial: false`. The initial
number must be 1, later numbers must be consecutive, and committed dates cannot
be reassigned. Artifacts/records are written first and the dated manifest is
committed last under a publication lock. Failed preparation does not replace
the last good edition. The default storage is the existing persistent `/data`
volume, under `closer-look/`; `CLOSER_LOOK_PATH` can override that directory.

The initial release provided delivery and the reviewed first edition only.
The daily Codex-on-Unraid coordinator is implemented in v1.6.0; see
[Daily worker operations](DAILY-WORKER.md) for its scheduling, validation, retry
and publication behavior. Deployment and first-run verification are recorded below.
Stale status remains explicit; old content is never relabeled as a fresh edition.

Tests cover Pacific cutoff behavior, publication/retry numbering, future-date
gating, failed/corrupt artifacts, stable read-only delivery and NYT regressions.
Container smoke checks exercise actual Poppler and prepared-edition delivery.


Reusable edition **000** is dated December 6, 2026 and uses the improved
radiolaria artwork. It is stored in `test-edition.json`, outside dated production
assignments. The rolling feed uses it only when no eligible production edition
exists; edition 001 takes over at its normal 05:00 Pacific boundary. A valid past
production edition always takes precedence, including during later outages.
Use `/?mode=closer-look&edition=000` for repeatable device tests, or
`/preview?edition=000` for a fitted browser view. Combining `edition` and `date`
is rejected. Test responses carry `X-Edition-Test: true`; status also identifies
test content. Publishing 000 requires `trial: true`, edition zero, and the same
PNG, border, palette and record/render validation as production:

```sh
python -m frame.publication --test --root /data/closer-look --record RECORD.json --manifest RENDER-MANIFEST.json --png BORDERED.png
```

The test assignment is immutable and does not advance the production counter.

Deployed as [v1.5.3](https://github.com/danyal/nyt-to-pdf/releases/tag/v1.5.3),
source `4f4bc25ca70c9623c9e87987f6de2b9dc3066b1d`, amd64 image digest
`sha256:a05f47e02bacedca719d93c2d51601be8891184230353e3fb570a58ec57fc618`.
All 33 tests and three container smoke checks passed. Live checks confirmed
rolling and explicit test delivery, the exact test PNG checksum, browser image
loading and fit, healthy container state and preserved NYT behavior. Using the
actual prepared data, simulated 04:59:59/05:00 Pacific selection returned 000/001.
Edition 001's PNG is unchanged; rollback configuration and container were retained.

## Daily worker deployment — December 8, 2026

The renderer/status release is
[v1.6.0](https://github.com/danyal/nyt-to-pdf/releases/tag/v1.6.0), source
`c1ae0341388634734d14ec270e654c033dc948cb`, amd64 release digest
`sha256:9b79efd5923972e1bc6c72b27e8729639ed8d26d0bc88e29f525faad6c330a02`.
The separate trusted worker and scheduler installer run source
`18547a1de21de364ef65edac3e7f2e593fa8e0ff`. All 42 regression tests and the three
container smoke checks passed. Main pushes continue to update only `edge`;
the deployed delivery image came from the non-prerelease release workflow.

The catch-up run published **002, “Scales in motion,” dated December 8**, at
11:25 Pacific after source acquisition/quotation matching, file-level CC0
verification, independent factual review with the reference attached, native
reference-guided artwork, real copy-fit rendering and independent final-image
review. Lossless JPEG-to-PNG reference conversion was checked by decoded RGBA
pixel comparison, with hashes retained. The publisher validated the final
1440 × 2560 opaque grayscale PNG, all sixteen gray levels and complete 32px border.
The rolling URL serves its exact immutable artifact with `stale: false`.
Chrome loaded the complete image in the fitted preview. This was a late
catch-up publication; it does not demonstrate meeting that morning's deadline.

The persistent Unraid User Scripts schedule is enabled every 15 minutes. Both
saved scheduling and the live plugin crontab were verified, existing jobs were
preserved, and a clock-triggered run began automatically at **11:30:01 Pacific**
for edition 003 / December 9. Runtime status shows `enabled: true`, a live
heartbeat, target date/number, last successful publication and reserve count.
Native preparation-failure and missed-deadline notification requests were
accepted during testing. External notification delivery depends on Unraid's
configured channels. The target reserve is two future days; readiness is counted
only after a validated dated publication, not when research starts.

Private backups retain the prior container, cache, DockerMan template, scheduler
configuration and versioned worker bundles. The NYT endpoints and actual Poppler
output passed verification, and the separate Visionect stack was not replaced.
Physical-frame display of the newly published edition remains unobserved.


The first scheduled candidate was held because museum frontend pages denied
retrieval. The worker now remembers observed HTTP 403/429 hosts for 24 hours
while keeping distinct API subdomains eligible. Repairs must use the original
source constraints. Only actually cited factual evidence and the exact image's
rights page are mandatory downloads; an unused catalogue identifier link does
not substitute for evidence or block otherwise verified API sources. A generic
website/structured-data CC0 footer cannot satisfy the image-rights gate.

A fresh retry then autonomously researched and prepared **003, “A Shell on Legs,”
for December 9**, completing at 11:54 Pacific. The subject is a nautilus-shell
cup in the form of an ostrich. Its exact photograph has an explicit file-level
CC0 dedication. All source, lossless-reference, fit, native-artwork and final
visual gates passed. The current rolling feed remains 002; an explicit dated
preview can display 003. A real-data 04:59:59/05:00 Pacific selection check returned
002/003, and Chrome loaded the full 1440 × 2560 bordered future edition.
The noon User Scripts event started edition 004 / December 10 without a manual
launcher invocation, exercising the final installed worker and reserve logic.


The fully clock-triggered noon run completed **004, “Holes that weave,” for
December 10**, featuring a Jacquard loom, without a manual launcher or per-edition
content correction. Both future days are now validated and committed. A repeated
routine invocation returned `ready` / `idle` with two future days, created no
job and changed no published records/artifacts. Real-data checks at the two
upcoming 04:59:59/05:00 Pacific boundaries returned 002/003 and 003/004. The live
rolling feed continues to serve December 8's 002 until the next publication day.

## Shared Codex runtime

The edition coordinator now uses the persistent project-scoped
[shared Codex worker](SHARED-CODEX-WORKER.md), deployed from source
`a604a19b763ed7f5806572fc3a94eb33d288585c`. Its saved Unraid template and autostart
entry match the running container. Login state, project inputs, outputs, logs,
and coordinator history are on persistent storage outside the image.

Verification completed two real structured-response jobs in different projects,
one native two-reference image-generation job, and a final image-input review
through the actual edition client. Restarting the final container preserved job
statuses and outputs without replaying completed work. The ordinary edition
readiness check submitted no jobs because the reserve was already filled.

All 47 tests and the three container smoke checks passed in
[CI](https://github.com/danyal/nyt-to-pdf/actions/runs/48159471537). Live HTTP checks
confirmed health, the existing feed and its 1440 × 2560 grayscale PNG with sixteen
levels. All existing publication manifests, records and artifact files were
unchanged. This verifies server delivery, not a physical display refresh.
Private configuration backups, source/image comparison, diff reconciliation and
a stopped rollback container were retained. The renderer image and its stable
release were not replaced by this worker change.
