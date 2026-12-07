# Regenerated illustration trial

On December 6, 2026 the user reported that both existing editions looked good on
the physical device, and proposed using the found images as references for new
artwork tailored to the display. The current versions remain the baseline. The
regenerated versions have not yet been compared on the physical display.

In the subsequent visual review, the user liked the regenerated radiolarian and
the overall reference-guided generation approach. The regenerated armonica was
rejected as too artificial and 3D-rendered. Future prompts should aim for natural
hand-drawn editorial illustration with restrained, irregular linework rather than
polished CGI, CAD-like geometry or glossy material shading. Keep both variants
for comparison; this feedback does not establish physical-device approval of the
regenerated files.

The user subsequently selected the **32px black border** for future editions.
It is the default preview and primary download; unframed files remain diagnostic
exports. This choice does not establish device approval of new artwork.

The trial uses the built-in `image_gen` tool with one factual reference per image.
Prompts request transparent backgrounds, stronger contours, open gaps, separated
tonal groups and restrained shading for the approximately 905–1200px artwork area
on a 1440 × 2560, roughly 94 ppi, 16-level grayscale panel. Exact output dimensions
and the 16-value palette are enforced by the Python renderer, not promised by
the generation prompt. All headings and copy remain conventionally typeset.

| Edition | Generated asset | Final prompt |
| --- | --- | --- |
| Armonica | [glass-armonica-eink-illustration-v1.png](assets/glass-armonica-eink-illustration-v1.png) | [Prompt](assets/glass-armonica-eink-illustration-v1.prompt.txt) |
| Radiolaria | [radiolaria-eink-illustration-v1.png](assets/radiolaria-eink-illustration-v1.png) | [Prompt](assets/radiolaria-eink-illustration-v1.prompt.txt) |
| Radiolaria — Unraid prompt reproduction | [radiolaria-eink-illustration-v2-unraid.png](assets/radiolaria-eink-illustration-v2-unraid.png) | [Prompt](assets/radiolaria-eink-illustration-v2-unraid.prompt.txt) |

The variant content records are `001-glass-armonica-illustrated.json` and
`002-radiolaria-illustrated.json`. They preserve the verified main copy, title,
number, date and page geometry. Their displayed object-detail lines provide
factual context about the subject, without an "Interpretive illustration" label.
The record and browser preview metadata identify each redraw as an interpretation,
with reference and generated asset hashes, generation method, exact prompt path
and pending device review. The existing content records and artwork are retained.

Visual review found the principal source structures retained: nested glass bowls
on one spindle, wooden case/stand and side hardware; elongated radiolarian lattice,
nested shells, opposing axial spines and the inset of inner shells. Fine details
are stylized, including the instrument's crest/carpentry and the skeleton's pore
geometry. These are interpretive illustrations, not exact object/species records.

## Radiolaria quality reproduction

The first Unraid capability probe used the same factual JPEG, verified by hash,
but changed the generation instructions. It explicitly requested fewer mesh
openings, stronger contours and a few flat gray groups, while omitting the
earlier prompt's delicate 2–4px struts, richer nested lattice and controlled
engraving-like shading. It also requested a 9:16 artwork canvas, confusing the
whole page with the approximately 905 × 1050 artwork slot, and changed the
transparent background to white. Its raw drawing was already much simpler
before panel conversion; the renderer did not cause that loss of detail.

The earlier desktop run used GPT-6.1 Sol with Ultra reasoning. The first Unraid
run used GPT-6.2 Sol without an explicit reasoning override; its cached model
default was Low, but the effective effort was not recorded explicitly. A further
Unraid run explicitly used **GPT-6.2 Sol / Low**, the byte-identical original
image prompt, the same factual JPEG and `transparent_background=true`. It made
one native image-generation call and returned a 1164 × 1351 RGBA image, restoring
the earlier artwork aspect ratio. The image generator's backend/model and an
image-quality level are not exposed in these saved tool results; Codex reasoning
effort should not be reported as an observed image-quality setting.

Visual comparison found this new version much closer to v1: numerous smaller
pores, finer struts, readable layered shells, engraving-like shading and a more
detailed inset replace the basic probe's bold, simplified treatment. Some mesh
joins and shadow areas are rougher or denser than v1; pore connections, inner
shell spacing and inset anatomy remain interpretive. Fine shading still needs
panel review. This supports the changed prompt/composition as the main working
diagnosis; it does not isolate every setting or remove generation variability.

The sibling record is `002-radiolaria-illustrated-v2-unraid.json`; v1 remains
intact. The new version awaits user and device review. This reused edition 002's
copy and subject, with no fresh discovery, schedule or live publication. The
comparison command below still builds the original v1 study pair.

Rebuild the comparison and native device-test pack:

```sh
.venv/bin/python -m frame.compare_illustrations
.venv/bin/python -m http.server 8763 --bind 127.0.0.1 --directory .local/closer-look/illustration-tests
```

Open `http://127.0.0.1:8763/`. The comparison uses the current device-tested page
on the left and the regenerated interpretation on the right. The ZIP contains
eight native PNGs: two subjects × current/regenerated × no border/32px border.
The current armonica baseline is the previously approved cleaned-photo version,
not the uneven-background archival source. Per-edition previews also retain the
archival reference for inspection. No production feed or schedule changes occur.

For the device comparison, inspect bowl-rim separation, open lattice pores,
shadow detail, thin contours/hatching, white-background consistency and the
overall effect from across the room. Cleaner or numerically sharper imagery is
not automatically more attractive. Select the treatment from the physical trial;
keep original imagery when exact historical or scientific depiction matters.
