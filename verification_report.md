# Verification report — PSM study book

Book: *Park's Textbook of Preventive and Social Medicine*, K. Park, 28th ed. 2025.
Source: 1,073 phone photos of the printed book. The text was read by software and then checked against the photos. This note says honestly what was checked and what was not, so no one trusts a value blindly.

## What the repo contains
- 28 chapters, 355 markdown files (`book/`), built from the photos.
- 772 tables, boxes, figures and formulas typed from the photos by hand (`tables_src/`), each shown with its own cropped picture (`images/`, 796 files).
- 156 whole pages typed by hand (`tools/hand/`) — these are the pages the scan read badly.
- 585 abbreviations (`abbreviations.md`), the book's own list.
- Every printed page as a photo in `pages/` (`pNNNN.jpg`, 4-digit printed page), so any number can be checked on the page itself.

## What was checked
- The whole book was built with no "missing area" or crash.
- Every table/box/figure id used in the text points to a real typed table (no broken links).
- Pages the scan flagged as damaged were looked at one by one against the photos. The badly damaged ones were re-typed by hand from the photos (newborn care, blindness programme, COVID, TB diagnosis, diabetes, disaster, occupational health, mental health, genetics, disinfection, AIDS control and more).
- A whole-book scan for garbled text (`badwords.py`, `broken.py`) was run after the last build: **0 pages with many strange words remain**; the few still listed were read by eye and are only rare proper names, drug names, foods or reference lists (e.g. Ayurveda names, tOPV/bOPV, H1N1, vCJD, G2D), not errors.
- A spread of pages across all chapters was spot-checked against the photos.
- ~95 clear OCR letter-swaps were corrected across the whole book (`tools/word_fixes.json`).

## What was NOT fully checked (be careful)
- Not every one of the ~1,060 pages was compared word-for-word against its photo. Rare names and some numbers inside long tables may still carry a scan error. **Before relying on any dose, number or table value, open the page photo (`pages/pNNNN.jpg`) and confirm it.**
- Some rare words the word lists do not know were left as the scan read them; most are correct names, but a few may be slightly off.

## Known gaps in the source photos
- **Printed page 624 is missing** — it was never photographed. Its text is not in the book; the sentence before it may stop mid-way and the next page may start mid-way.
- **Printed page 842 is cut at the edges** — a little text near the margins may be missing.
- A few pages that are only reference lists were left as read, not re-typed.

Generated 2026-12-30.
