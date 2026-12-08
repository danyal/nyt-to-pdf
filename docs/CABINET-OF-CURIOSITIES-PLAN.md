# Switchable frame content: daily curiosity series implementation plan

Implementation update, December 8, 2026: the Codex-on-Unraid daily coordinator,
persistent scheduling installer, bounded repairs/retries and worker status are
implemented. See [daily worker operations](DAILY-WORKER.md) and
[live verification](LIVE-CLOSER-LOOK.md) for current deployment state. The earlier
proposal and trial notes below describe how the project reached this point;
proposed reserve sizes and historical disabled-schedule statements are not the
current operational configuration.

The initial delivery milestone was deployed as v1.5.0: `/?mode=closer-look`, dated
preview and read-only status are live alongside NYT. First production edition
001 was prepared for December 7 at 05:00 Pacific, with a sentence-case headline.
See [live delivery](LIVE-CLOSER-LOOK.md) for the verified behavior and the
current worker deployment and verification.

## Current prototype

Edition 001, **Music made of glass**, is implemented in `frame/render.py`, with
editable content and provenance in `content/closer-look/001-glass-armonica.json`.
Run `.venv/bin/python -m frame.render` to produce the 1440 × 2560 grayscale master,
16-level PNG, manifest and interactive local preview under `.local/closer-look/001/`.
Study 02 uses bundled Libre Bodoni and Source Sans 3, a dated series header,
80px margins and two paragraphs of 44px body copy. The public-domain Met original
is retained alongside an AI background-extracted derivative composed onto solid
white. Sources and edit provenance stay in the record and preview; the printed
credit footer is replaced by a sourced Mozart paragraph. Twenty-one unit checks
pass, including the existing NYT tests. The preview's tone, original/clean image,
frame-surround and zoom controls were exercised in the browser. The black surround
simulates the hardware. The user selected the 32px black border within the existing
margins for future editions; it is now the default preview, download and planned
publication artifact. Unframed exports remain available for diagnostics. Both
preserve interior pixels. The user reported on December 6 that both current
editions look good on the physical device. The border choice does not establish
device approval of regenerated artwork or a measured panel-calibration result.

The user also selected a factual subtitle without a visible "Interpretive
illustration" label. Generated-art provenance remains in the edition record and
browser preview metadata; the printed detail line describes the subject.

Edition 002, **Built by one cell**, now applies the same template to radiolaria.
It uses a clean 1887 Haeckel/Giltsch engraving, with no AI image edit, and two
sourced paragraphs about single-celled marine organisms and fossil evidence of
past oceans. Its record is `content/closer-look/002-radiolaria.json`; output and
preview are under `.local/closer-look/002/`. The renderer gives descending headline
letters additional clearance so the two lines cannot touch. Edition 002's date
is a proposed slot for the local trial, not an installed publication schedule.

An [illustration trial](../content/closer-look/ILLUSTRATION-TRIAL.md) now compares
these device-tested versions with new reference-based drawings tailored to the
panel: stronger contours, open gaps and deliberately grouped gray tones. New
`*-illustrated.json` records retain the main copy/layout and identify the artwork
as interpretive. `frame.compare_illustrations` builds an A/B preview and eight
native test PNGs. Generated-asset hashes, original references and exact prompts
are retained. Visual review found the principal forms preserved, with stylized
fine details. The user liked the regenerated radiolarian and this overall approach,
but found the armonica too fake/3D-rendered. Future artwork trials should favor
natural editorial drawing over polished CGI shading, especially for manufactured
objects. The regenerated versions still await an explicitly reported device
comparison. Hosted edition generation is being tested; delivery is a separate
step, and no daily production automation is installed.

The [portable hosted-generation trial](automation-trial/README.md) now includes
the exact renderer/fonts, an approved fixture, and a generation-only prompt.
An interactive ChatGPT Work web run produced a fresh astrolabe edition, with
source evidence, a separately verified CC0 photograph, regenerated artwork,
structured record, native framed/unframed PNGs and a downloadable package. Local
re-rendering matched the downloaded PNG pixels. This establishes interactive
generation, not unattended delivery. A saved one-time generation task also
returned a fresh ammonite edition with valid assets, records and native PNGs.
A separate clock-only task fired automatically 14.1 seconds after its scheduled
time and verified access to the original attachment without a manual trigger.
Both test tasks are completed. See [trial results](automation-trial/RESULTS.md)
for evidence and the first run's timing-history limitation. No daily production
schedule or live publication pipeline has been enabled.

The backup transport has since passed a staging test: an unattended hosted task
uploaded an edition ZIP and manifest to private Drive storage, and Unraid fetched
and validated those objects directly. The user approved a private read-only Drive
connection on the server. Daily polling and live publication remain uninstalled.
An isolated Codex CLI 0.174.0 container also signed directly into ChatGPT on Unraid
with the user's approval. A noninteractive built-in image-generation call used
the existing radiolaria reference and returned a real PNG in about 35 seconds,
without an API key. Core shell tools were disabled because their nested sandbox
could not start; the native image tool worked through separate JavaScript tool
orchestration. A separate renderer produced native-size, 16-gray framed and
unframed PNGs. Comparison caught a missing optional font-shaping library; adding
it to a separate test renderer image produced identical decoded PNG pixels and
text geometry on Mac and Unraid. The live NYT container and main Dockerfile were
unchanged; production must pin and verify the demonstrated shaping runtime. The
drawing is a capability probe, not an approved replacement or a fresh daily
edition. The always-on Codex worker is now the primary candidate with the tested
hosted/Drive route as backup. See
[Unraid options](automation-trial/UNRAID-OPTIONS.md).

A subsequent supervised trial prepared **edition 005**, a c. 1880 articulated
iron dragon attributed to the Myōchin School at the Art Institute of Chicago.
GPT-6.2 Sol / High on Unraid selected the subject from three candidates and
performed fresh source research. The server acquired the exact CC0 photograph,
generated a new drawing from it with the approved radiolaria style example, and
rendered the bordered 1440 × 2560, 16-gray PNG in the offline renderer. A
copy-overflow repair and independent source audit produced the fitting final
copy; the displayed subtitle omits the illustration-method label. Mac verification
found zero differing decoded pixels. The record is
[`005-artic-1888-146-articulated-dragon.json`](../content/closer-look/005-artic-1888-146-articulated-dragon.json).
All execution stages ran from Unraid using hosted OpenAI tools as needed; the Mac
provided setup/orchestration, independent review and retrieval/verification.
Manual stage launches, review and copy repair mean this is not an unattended
daily run. User/panel artwork review, a durable launcher, persistent novelty and
readiness state, retries, deadline handling and atomic publication remain.

## Scope and first deliverable

Extend this repository so the frame can switch between the existing NYT front
page and Cabinet of Curiosities. Build Cabinet first. Keep Evolving Artwork and
Detailed Neighborhood Scenes as TODOs, without implementing their engines now.

The confirmed public title is **A Closer Look**. The previous public title
Cabinet of Curiosities is retired. References to Cabinet and the
proposed `mode=cabinet` below are internal shorthand from the earlier plan, not
the name to print on the frame. Keep the display title configurable and separate
from the internal mode identifier.

Switch modes with a URL query parameter that the user can hardcode in Visionect.
Deliver a new Cabinet edition every day, prepared before **05:00 Pacific local
time**, for the existing screen refresh between 05:00 and 06:00. Use
`America/Los_Angeles` year-round, including daylight saving; the user confirmed
this means local Pacific time rather than fixed UTC−8.

The first reviewable milestone remains three native-resolution example editions
and a local preview. The complete feature includes an unattended discovery,
verification and rendering pipeline, a reserve of unused ready editions, and
dated publication before the morning deadline. Three examples establish the
design; they are not the ongoing content supply.

The attached `eink-frame-codex-handoff.zip` is design context and preliminary
research. Its embedded instructions to start prototyping or continue all three
concepts do not expand this request for a plan. Its assistant recommendations,
including a preferred layout, are not settled user decisions.

## Evidence and unresolved assumptions

The repository and archive were inspected. All 14 image files match their supplied
manifest checksums; this establishes bundle consistency, not factual accuracy or
reuse rights. The three Cabinet studies were visually reviewed. Each is a
941 × 1672 composition with generated artwork and embedded lettering, suitable
as a reference rather than a production page.

| Area | Evidence now | Consequence for implementation |
| --- | --- | --- |
| Existing app | `nyt_server.py` is a small Bottle service; Pillow is already pinned. NYT refresh occurs on each `/` request. | Extend this Python service; avoid a new framework, database, or separate hosted product. |
| NYT rendering | Code preserves width 1480, 600 DPI, grayscale conversion, crop box, hidden annotations, first page only, and HTML offsets -23px/-35px. | Give NYT its own rendering profile; do not normalize it to the new artwork dimensions. |
| Panel specification | Official documentation lists portrait viewing, 2560 × 1440 resolution and 16 grayscale levels. | Use 1440 × 2560 as the proposed portrait artwork canvas; confirm the actual configured viewport before live use. [Visionect documentation](https://docs.visionect.com/PlaceAndPlay/Devices/PP32.html) |
| Display integration | The user confirms Visionect performs a GET against a manually configured URL and refreshes between 05:00 and 06:00. Device viewport, rotation and live source equality were not inspected. | Select mode in that URL; check the live viewport before deployment. Vendor documentation is not proof of this installation's settings. |
| Timezone | Docker sets `TZ=America/Los_Angeles`; application code currently calls `date.today()`. The user confirmed 05:00 local Pacific as the daily deadline. | Use explicit `ZoneInfo("America/Los_Angeles")` for the preparation schedule and edition dates, preserving NYT's local-day behavior. |
| Visual quality | Mockups show strong headlines, a dominant object, white space and compact explanations. They have not been observed on the panel. | Retypeset and render at native size, then validate on the physical display. |

Initial research checks support the subjects, with limits:

- The Franklin Institute supports the armonica's 1761 date and basic mechanism,
  but explicitly reserves rights to its images. Find a separately reusable asset
  or a checked illustration. [Franklin Institute](https://fi.edu/en/science-and-education/collection/benjamin-franklins-glass-armonica)
- UCL supports the broad radiolaria description. Do not copy its classification
  uncritically or identify generated forms as named specimens. Verify the exact
  final caption and selected image together. [UCL reference](https://www.ucl.ac.uk/GeolSci/micropal/radiolaria.html)
- Curta remains a candidate requiring model/control checks and asset-level rights
  verification. An official indexed museum record supports the basic arithmetic
  description, but direct retrieval was incomplete during planning. Do not infer
  that every Smithsonian image is CC0. [Curta record](https://airandspace.si.edu/collection-objects/curta-mechanical-calculator/nasm_A20070038000), [Open Access FAQ](https://www.si.edu/openaccess/faq)

These are preliminary checks, not approval of final captions or illustrations.
No production artwork has been selected or licensed by this planning exercise.

## Proposed architecture

Keep `nyt_server.py` as the import-safe entry point and preserve its existing NYT
functions initially. Add a small `frame/` package for Cabinet rendering, content
preparation and daily publication. Use a simple mapping of implemented mode names
to handlers. Add further abstractions only when a second new concept needs them.

Separate three concerns:

1. **Content preparation:** a hosted ChatGPT Work task discovers candidates,
   retrieves evidence and artwork, writes copy, checks it and sends ready content
   packages to Unraid's intake. Unraid renders them into the ready reserve.
2. **Rendering:** approved records plus local assets and bundled fonts produce
   reproducible PNGs. No model calls, research browsing or remote font requests
   occur when the frame polls.
3. **Delivery:** Bottle reads the requested mode from the URL and serves the
   prepared dated edition. Visionect stores the chosen URL; the app does not
   persist a global active mode. GETs do not advance or generate Cabinet content.

Suggested additions, with names finalized during implementation:

| Location | Responsibility |
| --- | --- |
| `frame/curiosities.py` | Native image composition, typography, grayscale export and overflow checks. |
| `frame/content.py` | Validate edition records, evidence, artwork terms and readiness requirements. |
| `frame/pipeline.py` | Coordinate researched edition packages, novelty/assets and ready rendering. Codex on Unraid is the primary editorial candidate; hosted ChatGPT remains a tested backup. |
| `frame/scheduler.py` | Local preparation/intake/readiness checks, retries and deadline handling; keep generation outside HTTP requests. |
| `frame/state.py` | Persistent dated assignments, render identity, history and atomic publication. |
| `content/curiosities/` | Seed examples and only assets cleared for public redistribution. Daily generated material lives under `/data`, not in daily Git commits or image releases. |
| `assets/fonts/` | Fixed serif/sans font files and their licenses. |
| `tests/` | NYT regressions, Cabinet/content/state checks and a real Cabinet render smoke test. |
| `.local/` | Private/reference-only handoff files and local previews; excluded from Git and Docker. |

Use the existing Pillow dependency for the first renderer. Measure actual glyph
bounds and line wrapping with bundled fonts; fail overflow rather than silently
shrinking captions to unreadable sizes. Reconsider the renderer only if the first
native-size proof demonstrates a material typography limitation.

### Routes and switching behavior

| Request | Result |
| --- | --- |
| `GET /` or `GET /?mode=nyt` | Existing NYT refresh and HTML behavior. |
| `GET /?mode=closer-look` | Cabinet edition for the current publication day, already prepared on disk. |
| `GET /?mode=closer-look&date=2026-12-07` | Optional read-only preview of a particular prepared date; omit `date` from the permanent Visionect URL. |
| `GET /image/nyt_fp.png` | Existing newspaper cache, always independent of Cabinet. |
| `GET /image/cabinet/<render-id>.png` | Immutable, allowlisted prepared Cabinet artifact. |
| `GET /status?mode=closer-look` | Read-only readiness, actual edition date, stale state, reserve size and worker errors. |

Reject unknown, duplicate or unimplemented mode values with a clear 400 response;
validate date format and restrict image paths. Reserve the other concepts in
documentation until implemented. There is no active-mode database, apply action,
mode-changing POST endpoint or switching control panel. A local preview may use
plain links to the same read-only URLs.

Pin the HTML to its immutable image URL so a later job cannot change the artifact
between Visionect's HTML and PNG GETs. Serve the rolling Cabinet page with an
explicit revalidation/no-cache policy; immutable artifacts can be cached by ID.
Repeated GETs on a publication day return the same committed edition, with the
explicit missed-deadline recovery exception described below. Keep
`/healthz` process-only; neither health nor status may fetch, generate or render.
Service publication status is not proof that the physical panel refreshed.

Preserve the recovered NYT wrapper exactly. Cabinet gets its own portrait wrapper
with explicit dimensions and no inherited NYT offsets; verify placement against
the real viewport before considering that wrapper calibrated.

### Persistence and failure behavior

Keep `/data/nyt_fp.png` and the existing `IMAGE_PATH` behavior. Store new state and
Cabinet artifacts under `/data/frame/`, using a configurable root for local work.
Record edition ID/revision, content and asset hashes, layout/font versions,
render ID, assigned publication date and successful render time. Track NYT
edition date separately from render time when adding newspaper freshness metadata.

Render into a temporary file, reopen and validate it, then publish an immutable
artifact. Under an interprocess lock, atomically commit one dated manifest only
after all its assets are usable. A tentative candidate reservation may be replaced
before the cutoff if its checks fail. Once committed, the date assignment is
immutable; retries reuse it rather than consuming another reserve edition.
Serialize competing
publishers and enforce one subject/edition per date. Use a small JSON catalog and
dated manifests initially; a database is unnecessary unless scale justifies it.

Retain dated manifests, the published-subject ledger, evidence packets, a
last-good Cabinet reference and their artifacts across container recreation.
Retain files referenced by in-flight pages. Recover from dated history if a
convenience pointer is corrupt, validating hashes and dimensions before use.

On preparation failure, select a different unused ready reserve edition before
the cutoff. If none is available, preserve the last-good Cabinet and report its
actual date as stale; never label yesterday's edition as new or silently switch
`mode=cabinet` to NYT. Without any usable Cabinet output, return an explicit 503.
Preserve the existing NYT three-edition fallback and failure behavior unchanged.

## Cabinet content and design

Begin with the glass armonica, radiolaria and Curta as candidates, replacing a
subject if an accurate, usable image cannot be found. Deliver three editions
that test different artwork: fine linework, intricate natural form and a dark
object photograph. Build one complete edition first to prove typography and
asset handling before preparing the other two.

Use one design family with two controlled arrangements: headline-first and
image-first. Do not select a final arrangement based on the earlier assistant's
preference. Retain the small series identity/edition number, dominant image,
expressive serif headline and readable supporting type. Begin with approximately
30–70 words of main explanation; use the lower space for an optional second
paragraph that adds a discovery rather than repeating the explanation. Keep
factual sources and image provenance separately in the record and preview;
printed credits are a layout choice subject to the selected asset's terms. The
page must be satisfying without a phone link.

### Series header

Use a restrained header row with the chosen series title and edition number on
the left, and the edition's date aligned to the upper-right corner. Retain the
thin rule underneath. This header stays consistent across both layout variants.

The title is confirmed; the date styling and template remain open to iteration:

```text
A CLOSER LOOK  001                         DEC 06, 2026
─────────────────────────────────────────────────────
```

Production begins with edition `001` on December 7, 2026, independently of the
prototype/test numbers. Continue `002`, `003` and beyond `999`; retries and later
deployments do not reset the production sequence. Main headlines use sentence
case, preserving proper names/acronyms, rather than all caps.
Assign the number when the publication date is finalized, rather than when a
reserve subject is discovered. Persist number/date with the final render; retries
do not renumber it. The printed date is the assigned Pacific publication date,
not the preparation date or the time of a GET. A stale fallback keeps its original
number and date. Typeset the header into the final image so delivery cannot mix
one edition's artwork with another edition's metadata.

Use background extraction for suitable object photos, composing onto white before
16-level mapping so studio gradients do not become distracting bands. Keep the
original and edited versions, record the method/prompt/hashes, and compare object
details before accepting an edited asset. A clean-background treatment is an
optional preparation branch, not a reason to reconstruct every photograph.

Do not upscale the supplied page mockups as final output. Separate artwork from
text, replace or check invented object details, and typeset final copy normally.
Generated artwork may be used only with an honest depiction label and an
accuracy review appropriate to the claim; it is not a museum photograph or a
scientific specimen record.

Each JSON edition record should contain:

- Stable ID, revision, subject/model/specimen identity, short explanation and
  optional category tags; assigned edition number and publication date when the
  record is finalized. Keep the configurable series title separate from the
  subject's headline.
- Factual sources, claim-level evidence notes, verification date and unresolved
  questions; editorial/reviewer approval recorded separately.
- Artwork path and checksum, creator, source URL, depiction type, image credit,
  explicit reuse terms and evidence that redistribution is permitted.
- Layout variant, crop/focal point and treatment settings; avoid arbitrary
  per-edition drawing code.
- Separate factual, image-rights and depiction-accuracy check results, including
  whether review was human or automated. Only editions passing all required gates
  enter the ready reserve. Daily publication must not depend on human approval.

Render an opaque, grayscale 1440 × 2560 PNG. Produce black-and-white and 16-level
grayscale comparisons for the first proof; examine fine lines, dark-object detail
and caption readability. Choose tonal mapping/dithering using actual panel
results, accounting for any additional Visionect conversion. Preserve a master
render so display treatment can change without rebuilding editorial content.

## Daily discovery and preparation

"New each day" means a previously unpublished subject and edition, with fresh
editorial presentation. Preparation may happen days ahead. Use authentic museum
or archival imagery as the initial default, with generated headlines/captions
grounded in retrieved evidence. Entirely generated daily illustrations can be
added later after a separate accuracy/quality trial.

### Finding worthwhile material

Start with two structured collection adapters, Cleveland and The Met, then add
Smithsonian to broaden science/technology coverage. Treat these as integration
candidates: current documentation was checked, but API availability, field
coverage and usable yield still need a small real-data trial.

| Source | Use and required checks |
| --- | --- |
| Cleveland Museum of Art | Search unusual craft/design objects with an image and useful explanation. Read `description`/`did_you_know`; require the object's `share_license_status` to be `CC0` and check the actual selected asset. Metadata availability alone is insufficient. [Official API](https://openaccess-api.clevelandart.org/) |
| The Met | Search instruments, ingenious tools and distinctive designed objects. Require `isPublicDomain`, an available authorized image and adequate source detail. Use the documented paginated `/public/collection/v1.1/search`; the old search endpoint has a documented retirement date in October 2026. [Official API](https://metmuseum.github.io/) |
| Smithsonian, expansion adapter | Adds natural history, inventions and technology. Configure API access during implementation and require the individual image's CC0 designation; do not generalize from an institution-wide open-access policy. [Developer tools](https://www.si.edu/openaccess/devtools), [asset policy](https://www.si.edu/openaccess/faq) |

Rotate search themes: sound/instruments, mechanisms/tools, natural forms,
scientific images, architecture/design and unusual craftsmanship. Include the
user's music, SF and technology interests where reliable material is available,
while preserving range. Rank for visual intrigue, a strong explanatory payoff,
evidence quality and black-and-white suitability. An available museum image is
not sufficient by itself; avoid drifting into a random artwork slideshow.

Persist source IDs, normalized subject identities, image hashes and prior
publication history. Reject exact duplicates across sources and close variants
of recently used subjects; balance theme and visual treatment over recent weeks.
Save rejection reasons so discovery does not repeatedly revisit poor candidates.

### Automated editorial pipeline

1. **Discover a batch:** retrieve and cache candidate records from approved
   sources, respecting documented request limits, with bounded timeouts/retries.
2. **Assemble evidence:** save source URLs, retrieval dates, relevant factual
   support, object identity, selected image provenance and explicit reuse terms.
   Catalogue fields may support simple attribution/date/material claims; obtain
   additional authoritative support for mechanisms, surprising historical claims
   or explanations that exceed the catalogue. Preserve qualified dates and
   disputed attributions instead of converting them to certainties.
3. **Draft from that packet:** generate a concise headline and 30–70-word
   explanation using only retrieved evidence. Map every factual claim to its
   support. Reject a candidate if its interesting story cannot be substantiated.
4. **Verify separately:** a second pass checks claims against the actual evidence,
   and deterministic gates check required fields, identity and image rights.
   Unsupported statements trigger revision or rejection. A model's confidence
   score or a second model agreeing is not proof of accuracy.
5. **Prepare and render:** acquire the approved image through its permitted access
   path, select crop/tone/layout and typeset the final caption. Validate exact
   dimensions, font availability, text bounds, credits and source resolution.
   An automated visual pass can flag weak results, with physical legibility
   established during the initial panel trial rather than claimed by the model.
6. **Queue only passing editions:** keep `discovered → evidence_ready → drafted →
   verified → rendered → ready → assigned → published` states plus `held/rejected`.
   Ambiguity goes to a hold queue without blocking the next morning's edition.
   Preserve the evidence, model/prompt revision and final artifact identity.

Review the first three examples manually to calibrate these gates. Then trial
the unattended pipeline against varied subjects and inspect its results before
enabling live daily publication. Automated checks reduce error; they do not turn
preliminary research into guaranteed truth. Keep evidence inspectable and allow
individual subjects to be retired/corrected.

### Reserve, timing and runtime

Maintain a target of **14 unused, fully checked and rendered editions**, with a
low-water mark of seven. Refill in batches each evening and after failures as
needed within configured limits. Start unattended operation with at least seven
ready editions. Readiness means local evidence, artwork, fonts and a checked
rendered master exist, with a fixed region reserved for the series header. After
assigning a date and number, compose the final header locally and revalidate the
finished PNG before the cutoff. This last step needs no external request. A list
of promising topics does not count as reserve.

| Pacific local time | Proposed work |
| --- | --- |
| 19:00, previous evening | Hosted ChatGPT Work task discovers/prepares candidate packages and sends them to the Unraid inbox to replenish the reserve. |
| 03:00 | Check today's assignment and prepare/select an unused ready edition. Reuse an existing valid assignment on retries. |
| By 04:30 | Finish render and evidence/readiness checks; retry bounded failures using another candidate. |
| 04:45 cutoff | Commit today's immutable dated manifest and PNG; use a ready reserve edition if fresh preparation failed. Record any deadline risk/failure. |
| 05:00–06:00 | Visionect GETs retrieve the same prepared edition, without research, generation or rendering. |

All artifacts and the dated manifest are ready before 05:00. Define Cabinet's
publication day as 05:00 through just before 05:00 the next local day, independent
of NYT's existing calendar-day behavior. Before 05:00, the rolling Cabinet URL
continues serving the prior publication day; a prepared future edition is not
released early. At 05:00 the server selects the already committed dated record;
no scheduler event needs to fire at that instant.

Run one intake/publication coordinator in the always-on Unraid app container, explicitly
started by the executable entry point and never on module import. Use periodic
due-job checks and startup catch-up, persistent job state and an interprocess
lock. Keep cloud editorial work and slow preparation outside HTTP handlers; reuse
a CLI entry point for manual dry runs and test clocks. The deterministic publish
schedule belongs with the app; the preferred editorial worker is Codex on Unraid,
with hosted ChatGPT Work as the tested backup. Neither should depend on an awake
laptop.

Do not change a committed day's edition because a later candidate is better.
If the app missed the cutoff entirely, serve the last-good edition with stale
status throughout the 05:00–06:00 window and record the missed deadline. After
06:00, permit a first late publication for that date if no dated assignment was
committed; subsequent GETs use that fixed edition. A multi-day outage does not
consume editions for
days that were never published. Preserve publication history rather than claiming
it proves the physical screen displayed an edition.

Expose next-date readiness, remaining ready editions, last successful job,
worker heartbeat, verification failures and deadline misses through logs/status.
If the reserve is exhausted, keep the last good image and report a freshness
failure; never invent support or loosen the gates just to make the date. Repeated
upstream failures or an outage of the server itself can still prevent new daily
content; reserve and early deadlines provide a buffer, not an absolute guarantee.

Prefer the user's ChatGPT allowance for editorial work rather than a separately
billed API worker. Check hosted model/tool availability during the trial, keep
preparation bounded, and monitor allowance/credit use. Configure any publishing
credentials outside Git/images. Prefer authentic source images; image editing
is optional and must be verified in the actual hosted task environment.

## Production AI boundary — Codex candidate and hosted backup

The user is also open to Codex generation. An isolated Codex CLI container on the
always-on Unraid server has now passed direct ChatGPT sign-in, native reference
image generation and one supervised fresh edition from discovery through the
bordered PNG. It can keep source records and staging files on the server,
avoiding the hosted attachment handoff and a dependency on the Mac remaining
awake. The fresh trial included source checking, a fitting-copy revision and
independent review, but used manually launched stages. Durable unattended
launching, novelty/readiness state, retries, review handling, deadline behavior
and publication still need implementation. Production must also pin the
demonstrated rendering runtime. See
[runtime options](automation-trial/UNRAID-OPTIONS.md)
for the shell-disabled staged architecture and its limits.

The original hosted option uses a **hosted ChatGPT Work scheduled task**
for discovery, research, copywriting and evidence checking, followed by an
authenticated handoff to the existing Unraid renderer. This replaces the earlier
recommendation to run an OpenAI-API editorial worker on Unraid. No separately
keyed OpenAI API calls are required for AI work performed inside ChatGPT.

Current [scheduled-task documentation](https://learn.chatgpt.com/docs/automations)
supports cloud tasks using uploaded context, connected tools, skills and plugins.
They do not retain this local repository between runs. Keep the editorial brief,
examples and necessary tools in cloud-accessible context; the canonical history
and ready queue belong on Unraid or another durable connected store. A local
desktop automation would require the computer and app to remain running, so it
is not the preferred runtime for this approach.

Proposed split:

1. **ChatGPT, evening:** read the series rules and publication history; research
   unused subjects; select a rights-checked source image; write the headline and
   two paragraphs; record evidence and perform a separate source-checking pass.
   Use image cleanup only if that tool is available in the hosted run and the
   derivative passes comparison against the original.
2. **Delivery adapter:** submit a versioned edition package containing structured
   copy, source URLs/evidence, artwork or a retrievable image URL, image rights
   and checksums. Prefer an available authenticated publishing tool; a supported
   shared-folder upload that Unraid pulls is another possible transport. A chat
   attachment alone is not a verified delivery mechanism. Never rely on a local
   path or expiring chat-download URL remaining accessible to Unraid.
3. **Unraid:** validate and ingest the package, reject duplicate/incomplete
   editions, retrieve any permitted source asset, and render the typography,
   date/number, selected 32px black border and 16-level PNG locally using the existing code.
   No AI key is needed for these deterministic steps.
4. **Publication:** maintain 7–14 ready unused editions, commit by 04:45 Pacific
   local time, and serve the prepared PNG to Visionect's 05:00–06:00 GET. Retain
   the last-good image if preparation or delivery fails.

The **hosted ChatGPT → private Drive → Unraid handoff passed a staging proof**.
A hosted one-time task uploaded the edition package and manifest without a
manual trigger, and Unraid directly fetched and validated the actual uploaded
objects. This does not establish a daily deadline guarantee or live publication.
Other connected tools require their own runtime checks; tools exposed in this
interactive Codex chat do not establish which tools a hosted scheduled run can
use. App actions that request approval can pause a task; custom publishing
connections also have plan-specific permissions. See
[scheduled-task limits and approvals](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt)
and [custom MCP connection requirements](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).

Before enabling a daily schedule, turn the supervised fresh-edition path into a
durable repeatable launcher, pin and check the tested Unraid rendering
dependencies, and implement novelty/intake/readiness state, review handling,
retries, reserve, deadline and publication behavior. The production scheduler and
publishing integration have not been installed by this work. Successful staged
generation and transport tests are not a working daily publishing pipeline.

Scheduled ChatGPT runs [consume plan allowance or workspace credits](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt).
This avoids a separate OpenAI API bill, subject to the account's usage limits;
it is not unlimited background processing. An API-backed worker remains an
optional fallback if the hosted tools cannot support the required delivery.

## Implementation sequence and acceptance

| Phase | Work | Completion evidence |
| --- | --- | --- |
| 1. Establish baseline and URL contract | Run existing tests; add query dispatch with NYT as default and separate NYT/Cabinet profiles. Confirm the live integration read-only when needed for the device trial. | Existing regressions pass; `/` and `/?mode=nyt` agree; invalid modes fail clearly; no changes to calibrated NYT output. |
| 2. One complete edition | Verify a subject and asset, create its content record, bundle licensed fonts, implement measured layout and native export. | Inspect a real PNG at full size and entryway viewing scale; exact dimensions, correct copy/credits and no clipping. |
| 3. Three-edition local preview | Add the remaining examples, both layout arrangements and export, served through the same mode URLs. | All three exports are reproducible; artwork and captions reviewed together; Cabinet GETs do no preparation. |
| 4. Discovery and editorial pipeline | Turn the staged Codex-on-Unraid path into repeatable grounded drafting, separate checking and ready-package creation with durable novelty state; retain the tested hosted route as backup. | Supervised and unattended runs both produce usable staging packages; a varied batch has inspectable evidence; uncertain subjects are rejected. |
| 5. Daily preparation and publication | Add the coordinator, dated atomic publication, cutoff/retry rules, status and recovery; fill the reserve. | Clock-driven trials cover multiple publication days, failures and restarts; everything is ready before 05:00 and stable throughout the refresh window. |
| 6. Package and frame trial | Update narrow Docker allowlists/COPY entries, add Cabinet smoke coverage, build and inspect both modes; perform a deliberate physical-frame trial. | Container checks pass; no bundled secrets/reference archives; actual panel confirms margins, tone and readable text; URL switching works; NYT remains recoverable. |

Phase 3 is the first user review point. Phase 6 requires a separate deployment
decision after concrete exports and the daily pipeline are available for review.
Do not infer authorization to replace the live feed from the attached brief.

Implementation validation should cover:

- Existing `python -m unittest discover -s tests -v` in an isolated environment,
  including NYT fallback dates, conversion settings, offsets, restricted static
  routes and cached-image survival.
- Cabinet dimensions, format, selected grayscale treatment, missing/invalid
  content and fonts, text overflow, and approval gates. Visually inspect all three
  real outputs; structural tests alone cannot establish visual quality.
- Header title/number placement, right-aligned date, Pacific publication date
  rather than preparation date, stable numbering across retries, and truthful
  date/number retention on stale fallback images.
- Query-parameter parsing, default NYT behavior, independent caches, immutable
  image URLs and no global active-mode mutation.
- `/healthz` and content status performing no upstream requests or conversion;
  Cabinet refresh needing no network.
- Explicit LA publication-day boundaries, UTC/LA differences, spring/fall DST,
  cutoff readiness and identical assigned output throughout 05:00–06:00.
- Daily novelty and theme balance, evidence/rights rejection, reserve refill and
  exhaustion, time/spend limits, idempotent retries and missed-day recovery.
- Concurrent coordinators and crashes between artifact creation and dated
  manifest commit; corrupt manifests, missing assets and stale-status accuracy.
- Container build, existing real-Poppler smoke script inside the built image and
  an offline Cabinet render using packaged modules/fonts/assets. Keep CI actions
  pinned by commit and retain amd64 verification for Unraid.

The current Docker context allows only three files. Expand it narrowly for the
new code, reviewed content and licensed fonts, never the whole handoff archive,
`.local/`, existing environments or generated newspaper assets. Assets without
public redistribution rights stay out of the public repository and image.

For eventual deployment, follow `AGENTS.md` and the local migration records:
reconcile `docker diff` and live `/app` source against Git and the original image;
back up configuration, cache and DockerMan template; retain rollback container
and image. Preserve container identity, ports, autostart, labels, logging and cache
mapping. Update both the running image and saved Unraid template. Verify health,
HTML, PNG dimensions, logs, digest, content identity and the physical frame.
Publish through the existing GHCR release workflow; ordinary main pushes must
not advance stable. Leave the separate vendor stack outside this change.

## Deferred concepts and decisions

- **TODO — Evolving Artwork:** stable base composition, explicit scene state,
  controlled/local edits, event history and resumable checkpoints. Reuse the
  mode-dispatch/artifact boundary later; do not implement a scene engine now.
- **TODO — Detailed Neighborhood Scenes:** choose density, independently verify
  Mission Bay geometry/landmarks and image rights, then create a correct base
  illustration. Preserve both supplied drafts as references, not verified maps.
  Hidden targets and a neighborhood/evolving-art hybrid remain optional.
- **Later decisions:** final layout and fonts after the first native proof;
  tonal treatment and wrapper placement after the panel trial; hosted tool access,
  publishing transport and usage budget after the editorial trial. Daily novelty and the deadline
  before 05:00 Pacific local time are confirmed requirements. These remaining
  implementation decisions do not prevent starting the local Cabinet milestone.
