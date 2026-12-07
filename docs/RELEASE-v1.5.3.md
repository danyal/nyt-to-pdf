Add a reusable bordered radiolaria test edition 000, dated December 6, 2026.
The rolling feed falls back to it before the first production publication;
edition 001 still starts at 05:00 Pacific on December 7. Permanent device and
browser test URLs use `edition=000`. Test publication is isolated from production
numbering and passes the same image validation. Verified with 33 regression tests,
including test publication, permanent delivery, corruption handling and the
Pacific rollover from 000 to 001.
