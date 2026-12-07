Add a prepared A Closer Look feed at `/?mode=closer-look` while preserving the
existing NYT routes, conversion settings and display offsets. Prepared editions
switch at 05:00 Pacific, use immutable bordered PNGs and retain the last good
past edition if the current one is unavailable. Status reports actual dates and
readiness. The first production sequence starts at 001; staging numbers are not
carried into production.

Main headlines now use sentence case. The renderer, reference-based artwork
studies and supervised Unraid research-to-PNG trial are retained for further
iteration. Sources and generated-art provenance remain inspectable without a
printed method label.

Validation: 28 unit tests, real-Poppler container smoke test, prepared-edition
container smoke test, and a real 1440 × 2560 bordered seed render. Daily automated
research/generation is a separate follow-up and is not enabled by this release.
