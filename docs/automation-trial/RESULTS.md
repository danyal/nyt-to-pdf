# Generation and delivery trial results

December 6, 2026. These are staging tests, not published daily editions.

## Interactive web run — passed

A fresh ChatGPT Work web chat received only the portable input ZIP and the
generation brief. It researched a new subject, acquired an exact-asset CC0
reference, generated two illustration candidates, chose one after comparison,
and executed the supplied renderer/fonts to return trial edition 003, an
astrolabe. The downloadable result includes the content record, reference,
artwork, exact prompt, source evidence, checks, preview and both native PNGs.

Independent review checked the Daderot photograph's own-work CC0 dedication and
published file hash. Science Museum Group and Whipple Museum sources support
the copy. The museum catalogue's CC0 data statement was not used as permission
for the museum's differently licensed photographs.

The downloaded framed and unframed PNGs are 1440 × 2560, opaque grayscale, with
the 16 permitted gray values. Re-rendering from the returned record and assets
using this project's renderer produced identical pixels. Compressed PNG bytes
differ between the hosted and local encoders; pixel equality is the relevant
layout check. All four border strips are black and the interior is unchanged.

The drawing simplifies the fretwork and engraved markings and retains some
ambiguous dark features from the display photograph. The record discloses these
limitations. This is an interpretive illustration awaiting aesthetic and panel
review, not an exact reconstruction of the instrument.

The result ZIP was downloaded manually into local staging. This proves that a
usable generation package can be retrieved; it does not prove unattended upload,
long-term attachment retention or a cloud-to-Unraid connection.

## Saved generation task — output passed; first trigger history ambiguous

A separate control message created one hosted task in the same web chat for
December 6 at 19:23 America/Los_Angeles, with repeat off. Its saved prompt
includes the retained input-file reference, requires fresh source and tool
checks, and requests trial edition 004 with a different subject. It stops after
returning downloadable files and must not publish or create further schedules.

The task returned trial edition 004, an ammonite. It read the original attachment
and verified the input hash, researched a different subject, acquired another
exact-file CC0 photograph and returned all requested files. Both downloaded PNGs
passed independent native-format, palette, border and local pixel-match checks.
The source review supports the competing explanations for marks on ammonites;
the photographed specimen's Canada/Bearpaw attribution comes from the Commons
photo description, not a separately retrieved museum accession record. Preserve
that evidential distinction before production approval.

The web UI did not stream visible task progress just after 19:23. A manual
`Run now` invocation at about 19:25:44 made the platform's latest-run record
ambiguous for the original clock event. The result files carry earlier creation
times (reference 19:23:10, art 19:24:48, final PNGs 19:25:10), consistent with
background work already in progress; file times are not scheduler execution
logs. The exposed latest run completed at 19:26:02 and the one-time generation
task is finished/disabled. No further generation is queued.

## Clean clock-only check — passed automatically

A second lightweight one-time task was configured for 19:33 in the same chat.
Without any manual trigger or follow-up message, it read the original mounted
attachment, computed the expected input SHA-256 and returned a real downloadable
`clock-proof.json`. The runtime clock observation was
`2026-12-07T03:33:14.106960+00:00`, or 19:33:14.106960 Pacific on December 6,
14.1 seconds after the configured time. This isolates automatic triggering and
attachment retention from the already demonstrated generation tools. Both
one-time tasks are now shown completed; neither has another run scheduled.

Together the tests establish cloud research/art/file/render capabilities,
retained input access, downloadable generation packages and a clean automatic
clock trigger. They do not establish a daily deadline guarantee, long-term
novelty tracking, final artwork approval or unattended delivery. No API key was
provided to the hosted runs. The original tests and source evidence are retained
in local staging; no output was installed on the live display.

## Backup delivery — cloud upload and direct Unraid download passed

The hosted chat has a working Google Drive connector but no connected Unraid
tools. A first upload test created an owner-only staging folder and uploaded the
original edition 004 ZIP plus a checksum manifest. Independent connector metadata
confirmed the parent folder, owner-only permissions, file sizes and checksums.

A separate one-time hosted task then uploaded a new proof copy and manifest
without a manual trigger. Drive recorded their creation at 19:54:24 and 19:54:26
Pacific. The task reported that its first code action occurred before its
configured 19:54 time and that it deferred writes until then; preserve that
timing distinction rather than claiming an exact scheduler start guarantee.
Both files were new writes, not reuse of the first upload.

With the user's explicit approval, a separate private read-only Drive connection
was authenticated on Unraid. Its OAuth permission is account-wide read-only;
the transfer configuration targets only the staging folder. The credential
stays in a private server file and is not part of the source or generated image.

Unraid fetched the scheduled proof ZIP and manifest directly from Drive using
its installed rclone. The Mac issued setup and verification commands but did
not relay the edition bytes. On the server, ZIP/manifest SHA-256, ZIP integrity
and paths, both 1440 × 2560 opaque grayscale PNGs, all 16 palette values, black
frame strips and unchanged interior pixels passed. A separate read-only
validation container used the existing renderer image; the live renderer and
display cache were not modified. This proves the backup transport. The server
download was invoked for the test; a daily polling/publication job is not enabled.

## Codex on Unraid — sign-in and native image generation passed

An isolated Linux amd64 image using a pinned official Node base and official
Codex CLI 0.174.0 was built on Unraid. The CLI version and noninteractive help
checks passed as a non-root user, with networking disabled, a read-only root
filesystem, no added capabilities, and no host mounts. The installed command
accepts reference-image input. No scheduler or always-running worker was
installed.

With the user's explicit approval, the isolated worker then signed into ChatGPT
directly using device authorization and retained its credential in private server
state. No desktop credential was copied and no API key was supplied.

One noninteractive reference-image probe invoked the actual built-in `image_gen`
tool and returned a real 941 × 1672 PNG in about 35 seconds. It used the existing
radiolaria reference, with the exact native tool prompt and generated asset
retained in private trial records. This establishes native reference-based image
generation using the ChatGPT login on this server.

Docker's nested namespace restriction prevented the CLI's core shell sandbox
from starting. The probe disabled both `shell_tool` and `unified_exec`; native
image generation still worked through the separate JavaScript tool orchestration
extension. This is a limited image-generation architecture, not evidence that a
general shell-enabled editorial worker works in the same locked-down container.

A separate deterministic renderer received only the generated asset, prompt and
reviewed render kit, without the Codex credential state. It produced framed and
unframed 1440 × 2560 opaque, 16-gray PNGs using edition 002's existing copy.
Independent comparison initially caught different text layout between Mac and
server. The server lacked an optional font-shaping library. Adding only
`libfribidi0` 1.0.16-1 to a separate test renderer image enabled RAQM 0.11.0 with
Pillow 13.0.0, HarfBuzz 14.5.0 and FreeType 2.14.3, matching the Mac runtime.
Re-rendering the same generated asset then produced identical decoded pixels in
both framed and unframed PNGs, with zero differing pixels and matching text
geometry. Compressed PNG bytes still differ across encoders; decoded pixels are
the layout check. This required no additional image-generation call and changed
neither the live NYT container nor the main Dockerfile. Production must explicitly
include and check the shaping dependency to retain this result.

The first probe's drawing is thicker and more simplified than the earlier liked radiolaria
artwork; it is a capability probe, not an approved replacement. This test did not
research a fresh subject or establish a daily editorial pipeline. The remaining
runtime, source/artwork checks and scheduling work is described in
[Unraid runtime options](UNRAID-OPTIONS.md).

## Radiolaria quality reproduction — original prompt restored

The first server probe did not reproduce the earlier generation inputs exactly.
Its factual JPEG was byte-identical, but the image prompt requested fewer mesh
openings, strong contours and a few flat gray groups instead of the earlier
delicate, detailed engraving treatment. It also requested a 9:16 artwork canvas,
although the artwork occupies a shorter region within the portrait page, and
changed transparency to white. The detail loss was visible in the generated
raster before resizing or 16-gray conversion. Its narrow aspect ratio reduced
the final artwork width to 591px, compared with approximately 905px for v1.

The earlier desktop transcript records GPT-6.1 Sol / Ultra. The first server
transcript records GPT-6.2 Sol without an explicit effort override; the worker's
cached model default was Low, but effective effort was not explicitly recorded.
The native image tool receipts do not expose its backend/model or an image
quality setting, so these reasoning settings do not establish differing image
generation quality levels.

A further isolated Unraid test explicitly used **GPT-6.2 Sol / Low**, the same
reference JPEG, the byte-for-byte original image prompt and transparency enabled.
One actual native image-generation call produced a 1164 × 1351 RGBA image without
an API key. Visual review found it much closer to the earlier liked version,
restoring many smaller pores, fine struts, layered shells, engraving-like shading
and a detailed inset. This supports the changed prompt/composition as the main
working explanation; the run does not isolate prompt wording, background,
aspect ratio and generation variability individually.

The new artwork is saved separately as
[`radiolaria-eink-illustration-v2-unraid.png`](../../content/closer-look/assets/radiolaria-eink-illustration-v2-unraid.png),
with its [exact prompt](../../content/closer-look/assets/radiolaria-eink-illustration-v2-unraid.prompt.txt)
and sibling record `002-radiolaria-illustrated-v2-unraid.json`. The original v1
remains intact. Some mesh joins and shadows are rougher or denser, and pore
topology, inner-shell spacing and inset anatomy remain interpretations. User
approval and physical-panel review are pending. This reused edition 002's
subject and copy; it did not research or publish a fresh edition.

The same versioned record and artwork were then rendered on Unraid in the
font-corrected isolated renderer. Both native 1440 × 2560, opaque 16-gray PNGs
matched the Mac's decoded pixels exactly. The 32px border is complete and changes
no interior pixels. The existing 21-test suite also passed after the preview
default and new asset changes.

The user selected the **32px black border** for future editions. Bordered PNGs
are now the default preview and primary delivery artifact; unframed exports
remain diagnostic. This preference does not approve the new artwork on device.

## Fresh edition 005 — staged Unraid generation passed

A fresh subject was selected and prepared through the isolated Unraid worker:
the Art Institute of Chicago's **Articulated Dragon**, accession 1888.146,
attributed to the Myōchin School, Japan, c. 1880. GPT-6.2 Sol / High considered
three candidates and researched the selected subject using native web tools.
The research stage took roughly 4 minutes 15 seconds, with 17 JavaScript web
invocations and 29 completed web events; it performed no image generation.

Unraid downloaded the exact Commons DSC00245 photograph by Daderot, whose current
revision is cropped and edited by Worldantiques. The exact file page applies
CC0 to the selected photograph. The acquired JPEG is 4117 × 2193 pixels. The
edition record distinguishes the photograph's caption-based object match from
the museum catalogue's accession record and preserves the rights evidence.

The initial 77-word copy overflowed the fixed template. A server-worker copy-only
revision and independent source audit produced 65 words that fit. The audit
removed unsupported claims about individual scale movement and posing the whole
figure by hand, and omitted YouTube evidence that was not independently available.
The final copy relies on the museum record, Japan Search, Tokyo National Museum
and the selected photograph, with claim-level limits retained.

One actual native image-generation call on Unraid used GPT-6.2 Sol / High as
orchestrator, the acquired factual photograph and the approved radiolaria v2
drawing as a style example. It completed in about 72 seconds and returned a
1774 × 887 RGBA raster with transparency. The exact image-tool prompt, source
and generated asset are saved alongside
[`005-artic-1888-146-articulated-dragon.json`](../../content/closer-look/005-artic-1888-146-articulated-dragon.json).
No API key was supplied.

The offline, font-corrected renderer on Unraid produced the bordered
1440 × 2560, opaque L-mode PNG using only the 16 permitted gray values. The
32px black border is complete, the copy fits, and the displayed subtitle contains
factual context without an illustration-method label. Generated-art provenance
remains in the record and preview metadata. Independent Mac re-rendering matched
the server's decoded pixels exactly. The existing 21-test suite passed.

Independent visual review found the illustration suitable for a trial, with
stylized scales, joints and head details and some polished metallic shading.
User and physical-panel review remain pending; this is an interpretation of the
source object, not an exact catalogue reproduction.

Research, reference acquisition, native artwork generation and final rendering
were executed from Unraid, using hosted OpenAI research/generation tools where
applicable. The Mac provided setup/orchestration, independent review, retrieval
and verification. Stages were launched and reviewed manually, including copy
repair. This proves a supervised fresh edition from discovery through native
PNG, not unattended or fully autonomous daily operation. A durable launcher,
novelty/readiness state, retries, review handling, deadline behavior and atomic
publication remain implementation work.

No daily production schedule or live publication integration has been installed.

Private chat/file references and downloaded artifacts remain under ignored
`.local/closer-look/automation-trial/` and
`.local/closer-look/codex-unraid-trial/`; the portable input instructions and
builder are the reusable project sources.
