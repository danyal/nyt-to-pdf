# A Closer Look — template editions

## 001 — Music made of glass

`001-glass-armonica.json` is editable content for the first local template study.
Its publication date and serial are fixed inputs, so rerendering does not silently
change the date or increment the edition. This record is not a daily-job approval.

The factual account was checked against [The Franklin Institute](https://fi.edu/en/science-and-education/collection/benjamin-franklins-glass-armonica).
The photo depicts [The Met's 18th-century glass harmonica](https://www.metmuseum.org/art/collection/search/501781),
possibly German, accession 89.4.1211, from the Crosby Brown Collection of Musical
Instruments, 1889. It is an example of the instrument, not Franklin's original
1761 object. The caption's pedal-driven mechanism describes Franklin's design.

The museum marks its image Public Domain under its [Open Access policy](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access).
The local JPEG was obtained directly from the museum image endpoint recorded in
the JSON; it is 1200 × 952 grayscale pixels, SHA-256
`2c0bd071f928c60b654bdccca1ff5b27c0283071a9df7a858d379889b9d6ea62`.
A [Commons copy of this photograph](https://commons.wikimedia.org/wiki/File:Glass_Harmonica_MET_140376.jpg)
is also explicitly designated CC0, but is not the exact file downloaded here.
The original photograph is preserved for comparison. Template study 02 uses
`assets/glass-harmonica-clean.png`, a transparent derivative created with the
built-in image_gen tool, then composited onto flat white by the renderer. The
prompt is saved in `assets/glass-harmonica-clean.prompt.txt`; the JSON records
both original and prepared hashes. This is an AI-edited derivative, not an
unmodified archival photograph. Compare it against the original when checking
small object details. The final panel PNG quantizes to 16 fixed grayscale values;
the master retains continuous grayscale.

The added second paragraph is supported by [the British Library's autograph
score record, Zweig MS 61](https://searcharchives.bl.uk/catalog/040-001945810):
Mozart's Adagio and Rondo, K617, for armonica, flute, oboe, viola and cello, entered
in his own catalogue on 23 May 1791. Factual/image sources remain in the edition
record and browser preview. Study 02 replaces the printed credit footer with
this additional story. The optional black surround simulates a physical frame
in the browser. The default PNG is border-free; the additional `-framed.png`
download draws a 32px black border into the outer safe margin without shrinking
the typography or image. Both files remain 1440 × 2560 and 16-level grayscale.

The bundled Libre Bodoni and Source Sans 3 fonts are distributed with their SIL
Open Font License texts and source/blob records under `assets/fonts/`.

## 002 — Built by one cell

`002-radiolaria.json` uses [Cromyatractus tetracelyphus](https://commons.wikimedia.org/wiki/File:Cromyatractus_tetracelyphus.jpg),
a 1250 × 1450 extract of figure 1 in Haeckel/Giltsch's 1887 [Challenger Plate 15](https://commons.wikimedia.org/wiki/File:Radiolaria_(Challenger)_Plate_015.jpg).
The small inset marked “a” shows the two inner medullary shells. This is a
historical scientific illustration, not a microscope photograph or generated
specimen. The plate's name is preserved as a historical label rather than a claim
about modern taxonomy. The exact extract is explicitly designated CC0. SHA-256:
`903f2cd3f5add298b21885ad2207fd98521406942dba386d8f105c9c861d7679`.

The white-ground original is reduced proportionally into a 905 × 1050 image area;
it is not cropped, enlarged or AI-edited. Factual sources cover single-celled
marine plankton and silica skeletons ([Smithsonian Ocean](https://ocean.si.edu/ocean-life/plankton/glassy-radiolarian-beauty)),
fossil preservation ([UCL](https://www.ucl.ac.uk/GeolSci/micropal/radiolaria.html)),
and concrete uses of radiolarian assemblages for sediment ages and ancient-ocean
conditions ([ODP Site 1125](https://www.iodp.tamu.edu/publications/181_IR/chap_09/c9_html4.htm),
[ODP Site 1085](https://www-odp.tamu.edu/publications/175_IR/chap_13/c13_7.htm)).
The dated UCL taxonomy is not adopted. Additional historical plate groups should
be checked individually before assuming that every organism once labelled
“Radiolaria” belongs to the same modern group or builds a silica skeleton.

Its December 7 date is a proposed second edition for this local template trial;
no publication or device schedule has been installed. Render with the `--record`
and `--output-dir` options documented in the project README. Both studies retain
the same fonts, type sizes, numbered/date header and two-paragraph text area. The
headline layout allows extra clearance when the first line has a descender.
