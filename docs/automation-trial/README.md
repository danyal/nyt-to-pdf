# A Closer Look: hosted generation trial

This bundle tests **generation first**. It contains the brief, a known-good
example, the approved renderer and its exact fonts. It does not contain the NYT
service, newspaper files, credentials, an upload destination or a production
publication ledger. No part of the trial should publish, upload, deploy or create
a schedule.

The next trial is edition **003**, dated **2026-12-08**, explicitly a trial.
These numbers and dates are test fixtures; 001/002 were template studies, not a
claim that a daily publication system is running. Do not infer new dates from
the time the trial starts.

## Start a fresh hosted run

Attach `a-closer-look-automation-trial.zip` to a new hosted ChatGPT Work run and
paste `GENERATION-PROMPT.txt`. Use only the attachment and prompt for project
context. The bundle itself does not provision browser, image-generation or code
tools. Tool availability must be demonstrated by the actual run.

First extract the archive and read this brief, `EDITION-CONTRACT.md`, and the
example record. Then research a fresh subject, generate artwork from a verified
reference, and return a downloadable edition packet. Use the included Python
renderer to return native PNGs if code execution is available. If any required
capability is unavailable, report its precise status; do not turn a draft or an
art prompt into a claimed completed edition.

## Editorial and artwork brief

**A CLOSER LOOK** is a daily encounter with an intriguing real object, ingenious
mechanism or natural form. A striking image and a short explanation should
reward looking closer. The second paragraph adds a separate discovery rather
than repeating the first. Prefer accessible, accurate explanation over trivia
lists, grand claims or a random artwork slideshow.

Exclude glass armonicas/harmonicas and radiolarians, including close variants:
they are the two subjects already used in this test. This exclusion list is only
a fixture, not a durable novelty ledger. Choose a substantially different
subject. Start with an authoritative museum/archive/scientific institution and
require explicit CC0 permission for the **exact selected reference asset**.
Institution-wide open access or a search thumbnail is insufficient. Do not
reinterpret public-domain language as the prototype's CC0 requirement.

Write two short headline lines, a short object name, an honest detail line and
two paragraphs, roughly 70–85 words combined. This is a starting budget, not a
guarantee of fit. The renderer must confirm text bounds; shorten copy rather than
shrinking its type. No visible source footer. Keep all story/image credits and
claim-level evidence in the record and preview.

The displayed detail line should add factual context about the subject. Omit
"Interpretive illustration" or other generation-method labels from that line;
keep this provenance in the record and browser preview metadata.

Use the sourced image as a factual reference for a new **interpretive
illustration**. Preserve identity, silhouette, proportions, functional/anatomical
structure and meaningful irregularities. Do not invent historical mechanisms or
biological details. Compare the generated image against the reference and list
material simplifications or uncertainties. Generated art is not a photograph,
exact museum reproduction or scientific specimen record.

The user likes the regenerated radiolaria result included here. The generated
armonica was rejected as fake/3D-looking. Aim for natural ink/editorial
illustration or a restrained hand-drawn engraving, with organic line variation.
Avoid CGI/CAD/product-visualization polish, plastic surfaces, uniformly beveled
edges and perfect mechanical meshes. Source fidelity still matters more than a
style instruction.

The panel is **1440 × 2560 portrait, approximately 94 ppi, 16 grayscale levels**.
Artwork sits within a maximum **1200 × 1050 px** region, maintaining aspect
ratio, with no upscaling. Keep the complete subject with clearance, strong
readable contours, visible gaps, a few separated tonal groups and restrained
shading. Avoid broad background gradients, fuzzy pencil haze, scan/paper texture,
fine stippling and cramped hatching. Use transparency or a consistent pure-white
background. Do not draw headlines, labels, borders or watermarks into the art.
An artwork prompt cannot enforce final dimensions or palette; the renderer does.

## Renderer and known-good fixture

The Python module and font binaries are copied exactly from the project. Only
Pillow is required; no OpenAI API key, NYT PDF downloader, Poppler or web server
is involved. If Pillow is unavailable, install the pinned dependency using the
execution environment's normal supported package facility. If installation is
blocked, report that limitation and return the honest partial result.

```sh
python -m pip install -r requirements.txt
python -m frame.render --record content/closer-look/002-radiolaria-illustrated.json --output-dir fixture-check
```

`examples/` contains the final radiolaria PNG with and without a 32px black border
for visual calibration. The user selected the **32px black border** for future
editions; use it as the default preview, download and eventual publication
artifact. Retain the unframed PNG for diagnostics. This preference does not
establish physical-device approval of a regenerated illustration.
The record, reference and regenerated artwork are in
`content/closer-look/`. Its exact historical prompt is retained for provenance;
the current brief's natural-illustration feedback supersedes any polished look.

Render a new packet from the extracted bundle root, for example:

```sh
python -m frame.render --record content/closer-look/003-SUBJECT.json --output-dir output/003
```

The renderer fixes the fonts, positions and type sizes; sets the header number
and upper-right date; preserves two paragraphs; composites art onto white; and
maps the final image to `[0,17,34,...,255]` without dithering. Its two native final
files are `a-closer-look-003-framed.png` (primary delivery) and
`a-closer-look-003.png` (unframed diagnostic).

## Required result and capability report

Return `edition-003-trial.zip` containing the new record, acquired reference,
generated artwork, exact prompt and `checks.json`. Include the final two PNGs
and render manifest when rendering succeeds. Attach/link the framed PNG as the
primary result and the unframed diagnostic PNG separately in the run's reply.
Do not include the example fixture or bundled
fonts again in the result packet.

The result's `checks.json` must distinguish:

- `research`: actual source retrieval and claim support, with retrieval dates.
- `reference_rights`: exact-asset CC0 evidence and acquired reference.
- `image_generation`: actual generated artifact, tool/mode, source comparison.
- `file_creation`: actual downloadable packet, not a proposed filename.
- `rendering`: actual execution using the included renderer and fonts.
- `png_validation`: actual dimensions, mode, palette and border checks.

Each check has `status` (`passed`, `failed`, `unavailable`, or `not_run`) and
concrete evidence/details. Missing web research or image generation is a failed
generation test. Missing code/file tools means the complete edition cannot be
claimed. A text-only draft or artwork prompt may be returned as a clearly labelled
partial result; never invent files, hashes, tool calls or passing checks.

This proves one interactive generation run only. A separate actual scheduled
run must establish unattended tool access and file retention. Durable storage,
transport to Unraid and readiness before 05:00 America/Los_Angeles remain separate
work and are deliberately outside this prompt.

## Rebuild this input bundle locally

```sh
.venv/bin/python -m frame.export_automation_trial
```

The builder uses an explicit allowlist, includes a SHA-256 manifest, extracts to
a temporary directory, re-renders the fixture there and checks the final PNGs.
Output: `.local/closer-look/automation-trial/a-closer-look-automation-trial.zip`.
