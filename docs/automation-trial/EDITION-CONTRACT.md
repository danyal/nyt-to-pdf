# Trial edition packet contract

Use the included `content/closer-look/002-radiolaria-illustrated.json` as the
concrete compatible example. Create a new record alongside it, with only the new
subject's assets under that directory's `assets/`. All paths below are relative
to the directory containing the record; paths must stay inside that directory.

```json
{
  "id": "new-subject-slug",
  "series": "A CLOSER LOOK",
  "edition": 3,
  "publication_date": "2026-12-08",
  "headline_lines": ["Short first line", "Short second."],
  "object_name": "SHORT OBJECT NAME",
  "object_detail": "Short factual context about the subject",
  "body": "First short, source-grounded paragraph.",
  "second_paragraph": "Second short paragraph adding a distinct discovery.",
  "image": {
    "path": "assets/003-subject-reference.jpg",
    "source_page": "ACTUAL_SOURCE_PAGE_URL",
    "object_page": "ACTUAL_OBJECT_PAGE_URL",
    "download_url": "ACTUAL_ACQUIRED_REFERENCE_URL",
    "license": "CC0-1.0",
    "license_page": "ACTUAL_EXACT_ASSET_RIGHTS_EVIDENCE_URL",
    "credit": "Actual reference creator/institution/attribution",
    "depiction": "Actual reference depiction type",
    "original_size_px": [0, 0],
    "sha256": "COMPUTED_REFERENCE_SHA256",
    "prepared": {
      "path": "assets/003-subject-illustration.png",
      "sha256": "COMPUTED_GENERATED_ASSET_SHA256",
      "source_sha256": "SAME_COMPUTED_REFERENCE_SHA256",
      "method": "Reference-guided interpretive ink/editorial illustration for 16-level e-ink",
      "tool_mode": "ACTUAL_TOOL_AND_MODE",
      "prompt_file": "assets/003-subject-illustration.prompt.txt",
      "preview_label": "Interpretive illustration",
      "reference_label": "Reference image",
      "depiction": "Interpretive illustration based on a sourced reference; not an exact object/specimen record",
      "review_status": "Actual source-comparison result; device review pending"
    }
  },
  "factual_sources": [
    {
      "title": "Actual authoritative source title",
      "url": "ACTUAL_RETRIEVED_URL",
      "claim_notes": ["Specific claim supported by this source and its limits."]
    }
  ],
  "verification_date": "ACTUAL_YYYY-MM-DD",
  "review_status": "generation trial; describe actual completed reviews and remaining limits",
  "footer_story": "Story sources: actual institutions/titles",
  "footer_image": "Interpretive illustration after actual reference attribution",
  "print_credits": false,
  "trial": true
}
```

The strings in capitals, draft prose and zero dimensions above are placeholders,
not values to ship. Use measured dimensions and hashes, actual retrieved URLs,
real evidence and the actual tool mode. The renderer requires CC0 on the
**reference**; do not assert that the generated asset itself carries the source's
CC0 designation. Preserve the source asset and prepared derivative separately.

Keep `object_detail` as useful factual context. Do not print "Interpretive
illustration", "Interpreted illustration" or another generation-method label in
the displayed subtitle. Record the artwork's interpretive nature and actual
generation method in `image.prepared.depiction`, `method` and preview metadata.

Main headlines use sentence case, preserving proper names and acronyms. Do not
write the main headline in all caps. Trial numbering is separate from production:
the first live edition is 001 for December 7, 2026; retries and later deployments
do not reset that production sequence. The date is the Pacific publication day,
which begins at 05:00, rather than the time of generation.

The two headline strings must actually fit in bundled Libre Bodoni at 182px; a
character count cannot guarantee it. Body text stays at 44px with 59px leading.
The renderer deliberately fails on overflow. Do not edit its font sizes, margins,
body wrapping or other geometry just to fit a subject. Shorten the copy.

Required packet contents, with relative paths intact:

```text
content/closer-look/003-subject.json
content/closer-look/assets/003-subject-reference.jpg
content/closer-look/assets/003-subject-illustration.png
content/closer-look/assets/003-subject-illustration.prompt.txt
checks.json
output/003/a-closer-look-003-framed.png          # primary delivery if rendering succeeded
output/003/a-closer-look-003.png                 # unframed diagnostic export
output/003/a-closer-look-003-manifest.json       # if rendering succeeded
```

The user selected the **32px black border** for future editions. Treat
`a-closer-look-003-framed.png` as the default preview, download and eventual
publication artifact. Retain the unframed PNG for diagnostics. The renderer adds
the border; do not draw it into the generated artwork. This preference does not
establish physical-device approval of a new illustration.

Additional review/evidence files are welcome. Keep the packet limited to this
edition; do not copy the whole input bundle, example assets, fonts, installed
packages, unrelated files or credentials into it. Do not treat a chat attachment
as a proven durable publication destination.
