# Generation and delivery on Unraid

Tested December 6, 2026. The live NYT renderer and its image cache remain intact.

## Primary candidate: Codex CLI worker

Run a separate non-root Linux container with the reviewed renderer/fonts,
private persistent Codex state, a subject/edition ledger and an output staging
mount. An Unraid scheduler can invoke `codex exec`; the server can publish an
already validated edition before 05:00 America/Los_Angeles without the Mac.

The isolated server test built official Codex CLI 0.174.0, verified its Linux
commands and, with explicit authorization, signed directly into ChatGPT using
device authorization. One noninteractive built-in image-generation call used the
existing radiolaria reference and returned a real PNG in about 35 seconds. No API
key or production cache mount was supplied. The login credential stays in private
server state, outside source, generated packages and renderer mounts.

The [official CLI](https://learn.chatgpt.com/docs/codex/cli) supports Linux and
[noninteractive runs](https://learn.chatgpt.com/docs/non-interactive-mode).
[Headless ChatGPT sign-in](https://learn.chatgpt.com/docs/auth#login-on-headless-devices)
is supported; no API key is inherently required for this authentication path.
[Native CLI image generation](https://learn.chatgpt.com/docs/image-generation)
and reference inputs are documented and now proven in this limited server probe.
Do not silently substitute an API-key fallback if native image generation becomes
unavailable.

The CLI's core shell sandbox could not create a nested namespace in the locked-down
container. Disabling both `shell_tool` and `unified_exec` allowed native image
generation through its separate JavaScript tool orchestration extension. Keep
deterministic rendering outside the credential-bearing generator. Native web
research also worked through this extension in the subsequent fresh-edition trial.
Trusted server orchestration handled acquisition, file creation and rendering;
this does not prove a general model-driven shell workflow in that container.

The generated asset also passed through the reviewed renderer to framed and
unframed native-size, 16-gray PNGs. Cross-platform comparison caught a missing
optional font-shaping library; adding `libfribidi0` 1.0.16-1 to a separate test
renderer image enabled the same RAQM shaping stack as the Mac. Both resulting
PNGs then matched the Mac pixel-for-pixel, including text geometry. Compressed
file bytes differ across encoders. No additional image generation, live NYT
container change or main Dockerfile edit was needed. The existing edition 002
copy was reused; fresh daily research was not part of this probe, and its heavier,
simplified illustration is not an approved replacement.

The subsequent **edition 005** trial prepared a fresh articulated-dragon subject
from discovery through the bordered PNG on Unraid. GPT-6.2 Sol / High researched
three candidates and selected the Art Institute of Chicago's c. 1880 Myōchin
dragon. The server acquired an exact-file CC0 photograph, generated a new drawing
using that photo and the approved radiolaria style example, and rendered the
result in the separate offline container. A copy-overflow repair and independent
source review narrowed the final text before rendering. The final native-size,
16-gray bordered PNG matched the Mac's decoded pixels exactly and omits the
visible illustration-method label. Artwork and physical-panel approval remain
pending. See [the staged run and its limits](RESULTS.md#fresh-edition-005--staged-unraid-generation-passed).

The generation stages executed from Unraid using hosted OpenAI tools; the Mac
provided setup/orchestration, independent review and retrieval/verification.
Manual stage launches, review and copy repair were used. This establishes a
supervised fresh-edition path without an API key, not unattended daily operation.

The final worker must pin and verify the demonstrated deterministic Python and
font-shaping runtime. It also needs a durable launcher, repeatable source/artwork
review handling, novelty/readiness state, retries, deadline behavior and atomic
publication. The isolated staged trial is not that final worker.

## Backup: hosted ChatGPT → private Drive → Unraid

This route passed a real transport test:

1. A hosted one-time task uploaded a complete edition ZIP and checksum manifest
   into a private staging folder, without a manual trigger or Mac file relay.
2. Unraid fetched the actual uploaded objects directly with its installed rclone.
3. The server verified ZIP/manifest hashes, package integrity and both native
   1440 × 2560, 16-level PNGs before retaining them in a separate staging inbox.

The hosted chat cannot currently invoke the Unraid management connector. Drive
is the transport rather than a direct server upload endpoint. No new public
listener or file-sharing permission was added.

The user approved a read-only Drive connection on Unraid. Its OAuth permission
can read Drive account-wide even though the transfer job targets only the
staging folder. Keep the private configuration out of Git, image builds and
generated packages. The task must verify the folder and uploaded-file privacy
and hash its actual output; Unraid must validate what it downloads independently.

The server fetch was launched for this test. A production polling job, duplicate
handling, atomic intake/publication, a reserve and deadline/failure behavior
remain to be implemented. Keep AI work outside Visionect's morning HTTP GET.
Serving the last good PNG must remain possible if generation or delivery fails.

## Next implementation decision

Codex on the always-on server is the primary candidate because generation,
validation and staging can share durable local files. Native headless image
generation and one supervised fresh edition from research through the bordered
PNG have passed. Repeatable unattended preparation and publication remain.
The tested hosted/Drive route remains a viable backup.
Choose the final schedule only after the source/artwork gates and server intake
are concrete; one successful trial does not establish a daily deadline guarantee.

Exact server paths, private file IDs, auth/setup records and image build logs are
retained in ignored local trial records rather than public deployment instructions.
