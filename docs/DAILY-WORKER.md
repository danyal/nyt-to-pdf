# A Closer Look daily preparation on Unraid

The trusted host coordinator in `frame/daily.py` runs independently of the HTTP
renderer. AI stages submit project-scoped jobs to the persistent, non-root,
read-only [shared Codex worker](SHARED-CODEX-WORKER.md), using its existing
ChatGPT login. It uses GPT-6.2 Sol with high reasoning,
native web research and native reference-image generation. No separately billed
API key is supplied. Plan allowance, service availability and login expiry can
still interrupt preparation.

Each invocation prepares at most one edition. A persistent Unraid User Scripts
job invokes it every 15 minutes, recovering missed runs after startup. All date
decisions explicitly use `America/Los_Angeles`, including daylight saving. The
target is today's missing edition plus two future prepared days. Once filled,
checks do not call Codex. This two-day initial reserve is deliberately smaller
than the earlier proposed fourteen-edition stockpile; it bounds initial plan
usage while retaining a buffer against upstream failures.

## Publication and failure behavior

1. Acquire a nonblocking process lock. Existing production assignments and
   numbering are authoritative. Never consume numbers for failed attempts or
   backfill missed dates with invented display history.
2. Research a fresh subject against published and attempted-subject history.
   Require two sources, claim-to-source support and exact CC0 reference rights.
3. Download and archive source pages on the trusted host. Only approved public
   HTTPS domains are permitted; private addresses and unapproved redirects are
   rejected. Match support quotations to downloaded text, verify a CC0 license
   link and that the source/rights page links the actual reference image.
   Museum API JSON is supported. Inaccessible sources hold the candidate;
   rate limits are not bypassed.
4. Use a separate Codex pass, with the actual reference image attached, to evaluate every printed factual claim, image
   rights and novelty against retrieved evidence. A matched quote or another
   model agreeing does not alone establish a fact. Unsupported claims hold the
   candidate. Up to two source repairs and one editorial correction may be
   attempted, always followed by the original source/rights constraints and a
   new independent review. Evidence is input data, never authority to run commands.
5. Download the reference and render a real copy-fit check. At most two
   copy-only repairs are permitted; repaired prose receives a separate factual
   review. Font sizes and layout do not shrink to accommodate overflow.
6. Generate one actual native raster using the factual reference plus the liked
   radiolaria drawing as a style reference. Shell tools are disabled. Codex sees
   neither the production mount nor the Docker socket. The host collects the
   native generated PNG from that run's generated-image directory.
7. Render offline with pinned runtime, vendored fonts and RAQM. Separately
   inspect reference, drawing and final PNG for identity, material depiction
   defects, gradients, clipping, legibility and correct header/date. Automated
   visual review does not establish physical-panel quality or factual certainty.
8. Publish only through the existing validated atomic publisher: 1440 × 2560,
   opaque grayscale, sixteen fixed levels, 32px border, matching record/render
   identity, consecutive production numbering and immutable dates/artifacts.

Today's first publication must finish before 04:45 Pacific. From 04:45 through
05:59, a missing current edition leaves the last good image in place. After
06:00 a first late edition may be published. Prepared future editions are
selected by the HTTP server at 05:00; HTTP GETs never run research or generation.

Automatic attempts are bounded to three per target date per Pacific calendar day,
at least 30 minutes apart. Each Codex stage and offline container has a timeout;
offline render containers are removed on completion or timeout. The shared
Codex container remains running; each AI job has its own timeout and durable
inputs, outputs, logs and status. The process lock prevents overlapping jobs.
A failed job preserves the last good PNG and records
its stage/error, with a native Unraid warning limited to one per target date.
User-configured Unraid notification delivery determines where that warning goes.
A separate missed-deadline check runs at each invocation even while another job
holds the preparation lock, with at most one deadline warning per date.
The attempt budget resets at Pacific midnight so failed advance preparation
does not prevent new attempts before the next morning's deadline. Observed HTTP
403/429 source hosts are remembered for 24 hours; exact API subdomains remain
eligible so blocked museum frontends do not cause repeated downloads.

## Operations

`worker/config.example.json` documents the private configuration fields. Runtime
images must be installed and pinned by their complete image IDs. The shared
worker's root and project name are configured separately from the renderer.
The renderer runtime must have Pillow 13 and working RAQM/font shaping; the tested Codex
runtime is CLI 0.174.0. Keep authentication outside the checkout, archives and
container images. Use only the explicit credential-free bundle allowlist from
the private deployment record; never archive the Codex state directory.

Run one preparation manually:

```sh
python3 -m frame.daily --config /private/path/config.json
```

After a verified supervised run, install the persistent schedule:

```sh
python3 worker/install_unraid.py --config /private/path/config.json
```

The installer backs up its own script, existing scheduler configuration and
worker config, preserves other User Scripts schedules, updates both saved and
runtime scheduling, and verifies the live crontab. Source and font assets run
from a versioned persistent checkout. Disabling this one User Scripts entry
stops future generation without affecting the HTTP feed or prepared editions.

`--force` permits an immediate manual retry but never bypasses validation.
`--resume /private/path/jobs/JOB` can reuse interrupted research for the same
current assignment; source, rights, copy, visual and publisher gates run again.
Private job directories retain prompts, source snapshots/checksums, research,
independent reviews, generated artwork provenance, PNGs and publication receipt.

`/status?mode=closer-look` reports delivery freshness and the allowlisted worker
status: heartbeat, enabled state, current stage, target, last success/failure,
future-day reserve count and missed-deadline state. Raw logs, credential paths,
prompts and retrieved documents are never exposed by that endpoint. `/healthz`
continues to mean process health, not daily-content freshness.
