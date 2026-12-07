Add a fit-to-window browser preview at `/preview`, with optional `date` selection,
a native-size link and a PNG download. It displays the same immutable prepared
PNG as the device URL. The native device view now permits scrolling in smaller
browser windows while retaining its 1440 × 2560 image size.

The device URL, prepared images, edition numbering, publication dates and 05:00
Pacific boundary are unchanged. Verification includes the existing 32 tests,
container smoke checks, browser fit/scroll checks and native viewport dimensions.
