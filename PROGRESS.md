# PSM book repo: progress (read this first when you take over)

Book: *Park's Textbook of Preventive and Social Medicine*, K. Park, 28th ed. 2025. PDF `C:\Users\ppriy\Downloads\parthiv study book 3 PSM.pdf` (1,073 phone photos). Same job and same final shape as `../ent-study` (finished). Goal: a clean study repo + one mixed master prompt for all 3 books (eye, ENT, PSM).

## Page map (`tools/pagemap.py`; every printed number was looked at by eye with `tools/numsheet.py` on 2026-12-30)
- **Printed page 624 is MISSING: it was never photographed** (between PDF 635 and 636). Pages 680 and 998 were photographed twice (PDF 691+692, PDF 1010+1013); the second photo is not used.
- PDF n = printed n-12 up to PDF 635 · n-11 for PDF 636-691 · n-12 for PDF 693-1012 · n-13 from PDF 1014. Always use `pagemap.py`, never do the sum by hand.
- Chapter 1 starts at PDF 13; ch. 25 ends at printed 1048; Abbreviations 1049-1050; Index 1051-1060 (3 columns).

## How a page is read (all in tools/, all resumable)
1. `raw/jpg` = photos; `raw/str` = straightened photos (`dewarp.py`). All boxes everywhere are in px of `raw/str`.
2. Readers: `raw/hid` (hidden text of the PDF, not on PDF 513-812), `raw/r1` (Windows OCR), `raw/r5` (pen underlines lifted out + squeezed edge stretched, `clean.py`, `prep.py`), `raw/r2` (only 511-812), `raw/r3` (only the first 60 pages).
3. `vocab.py` -> `vote.py A B` -> `raw/voted` (letter-by-letter vote) · `lm.py` = which words follow each other in this book.
4. `gaps.py A B` (ink that no reader read) -> `reread.py A B` (second engine RapidOCR on doubtful words + gaps) -> `final.py A B` -> `raw/final` + `raw/open` (words left for the eye).
5. `eyesheet.py make A B` -> picture sheets `raw/eye/sNNN.jpg`; answers with `eyesheet.py save NNN`; they are kept in `tools/eye/pNNNN.json`; run `final.py` again afterwards. **Once eye answers exist never run vote.py / gaps.py again: the answers are tied to the word numbers of raw/voted and raw/gaps.**
6. `feat.py` + `layout.py` = blocks, tables, figures. Repairs by hand: `tools/regions.json` (made with `python tools/reg.py < lines`; read the px from `K=5 python tools/grid.py OUT.jpg pages`), `tools/tnum.json`. `python tools/tlist.py A B` lists what was found.
7. Tables: `tsheet.py A B [n]` -> sheets `raw/ts/sN.jpg` of tables not typed yet; typed with `python tools/tsave.py < file` (it reads stdin; blocks start with `@@ id`; ids use the PRINTED page: `p0238_t4`, `p0238_x1` = unnumbered, `p0232_fig2` = words of a flow chart); `tcheck.py A B` compares them with the readers.
8. `build.py` -> `book/`, `images/`, `pages/`; `make_docs.py` -> index files, chapters.csv, manifest.json, abbreviations.md. Whole pages typed by hand: `tools/hand/`.

## State (update this list) - 2026-12-30, 18:00
- Page map, areas of tables / boxes / figures: done, looked at on every page; `areacheck.py`, `capcheck.py`, `tcheck.py` run over the whole book and every hit looked at.
- ALL tables of the book are typed from the photos (`tables_src/`, about 600 files, with the 70 small figures and all formulas). Headings I worded myself carry "(added heading ...)".
- Hand-typed whole pages: everything in `tools/hand/` (87 pages; `ls tools/hand`). They join their neighbours correctly (`tools/joins.py`).
- Words that were read twice at the column edges are taken out: `tools/ghost.json` ({pdf page: [[x, y, word]]}, used by `layout.py`), found with `tools/twice.py A B` (-> `raw/t/twice/`, done for the whole book) and `tools/twolines.py write` (done, do not run it a second time).
- Lines cut by the photo edge: done (`edgesheet.py`, `strip.py` for PDF 48 50 88 92 96 100 102 104, right side).
- **NEVER run vote.py or gaps.py again** (the eye answers in `tools/eye/` hang on the word numbers of `raw/voted`).
- Rules for the whole book are in `build.py` (`tidy`, `dots`, `refs`, `degrees`), headings repaired by `tools/heads.json`, lost colons and lost "a" by `tools/small.json`, topics of the chapters by `tools/chapters.json`.

### Tools for reading a page again (use these)
- `python tools/bad.py` -> which pages still have many doubtful words (raw/t/bad.json: p = printed page).
- **`python tools/proof.py PDFPAGE`** -> `raw/t/f_NNNNL.jpg` and `f_NNNNR.jpg` (left / right column) + the read lines with their y; doubtful words stand in {braces}. Look at both pictures.
- **`python tools/block.py < file`** = type a damaged piece again, line by line (help text on top of the file; examples `raw/t/b641.txt`, `raw/t/b995.txt`). y of the first and the last line come from the proof list. One typed line = one printed line. Do not type headings with it.
- `python tools/putw.py < file` = single wrong words: `PDFPAGE | words as read | right words | y`.
- Then `python tools/final.py N N` for that PDF page, and look at `python tools/show.py PRINTEDPAGE -l`.
- `eyesheet.py make A B` / `save NNN` = sheets with doubtful single words (best for pages with few of them).
- **Best way for a badly damaged page: type the whole page by hand** into `tools/hand/pPPPP.md` (PPPP = printed page): paragraphs separated by an empty line, `## heading`, `### small heading`, `- ` list lines; a table / box / figure of that page is put in with a line `{{area p0999_t1}}` (ids = names in `tables_src/` or `images/`). build.py says so if an id does not exist.
- `bash tools/build2.sh > raw/build2.log` = the whole book in two halves, about 9 min (run it in the background). One chapter: `python tools/build.py 5`.
- After a change in `tools/regions.json` (`python tools/reg.py < lines` = `PDFPAGE kind NUM x0 y0 x1 y1 | title` or `PDFPAGE drop X Y`) run `python tools/tlist.py N N`. New areas get made-up numbers so that the ids of the others stay the same: `a1, a2` = missed tables, `f1, f2` = formulas (`python tools/formsave.py < lines`, help on top of the file; what was typed: `raw/t/f1.txt`, `raw/t/f2.txt`).
- Checks: `python tools/refcheck.py` (every "Fig./Table N" of the text is near by), `python tools/formfind.py A B` (squashed fractions), `python raw/t/bookgap.py` (numbers missing in the row of tables / figures), `python raw/t/gapcheck.py` (words lost), `python raw/t/dotcheck.py` (stray fat dots).
- Type only what the photo shows. The book's own misprints stay and go into `notes/print-notes.md`; a word nobody can read goes into `notes/unclear.md`.

### State of the built book: 2026-12-30, 21:30 (Sonnet + Opus session)
**DONE + PUSHED to GitHub (private) 0xkzor/psm-study on 2026-12-30.** `verification_report.md` is in the repo (honest list of what was and was not checked). The combined 3-book prompt is `Downloads/MASTER-PROMPT-study-books.txt`. Only thing a future session could still do: open more page photos one by one to double-check numbers in long tables; and if the brother photographs page 624 (missing) and page 842 (cut), add them.
Whole book built without an error, with every hand page and the read-twice filter in it. **All the badly damaged pages have now been typed by hand** (`tools/hand/`, ~155 pages). The pages left in `raw/t/type_pages.txt` were each looked at with `python tools/show.py P` and they READ FINE — the flagged words are only rare proper names, drug names, foods or reference lists (e.g. p2 Ayurveda names, p251 mOPV1, p756/792 foods, p458 VALCOR/alloxan, p391 Fluconazole). Do NOT retype those unless the user asks.
- `tools/word_fixes.json` holds ~95 whole-word repairs found this session (OCR letter-swaps like disintectants->disinfectants, Ziedler->Zeidler). Right-but-rare words were left alone.
- Hand pages typed this session (printed numbers): 56, 100, 142, 144, 190, 193, 207, 214, 216, 231, 238, 273, 307, 313, 325, 342, 399, 406, 451, 456, 515, 522, 527, 540, 552, 556, 561, 598, 602, 604, 605, 613, 620, 621, 669, 673-676, 679-682, 684, 692, 693, 752(check)/753, 775, 787, 852, 901, 903, 904, 912, 938, 950, 955, 957, 963-966, 969, 974, 980, 1025, 1048. Pictures for typing are in `raw/t/f_NNNNL.jpg` / `R.jpg`.

### Left to do, in this order
1. **Final checks (next):** run `python tools/badwords.py; python tools/broken.py; python tools/typelist.py` after the last build; anything still listed is almost certainly fine (rare names) — spot-check 2-3 with `show.py P` and move on.
3. `python tools/unknown.py > raw/t/unk.txt`: words no word list knows -> look them up in the photo -> `tools/word_fixes.json` {"wrong": "right"}; right but rare words -> `tools/word_ok.txt`. Build again, then `python tools/make_docs.py`.
4. 50 random pages against the photo (`show.py P` + `view.py P`); every kind of mistake found is repaired in the WHOLE book. 20-fact self-test -> `tests/self_test.md`; link check; `verification_report.md` (honest: what was checked, how many mistakes were found, what was not checked).
5. Upload as a **PRIVATE** repo `0xkzor/psm-study` (gh account 0xkzor, chunks under 60 MB, then switch gh back to axiovfirm-star). `raw/` is not uploaded. **Ask the user before making it public** (page 4 of the book: "All rights reserved ... not to be reproduced without prior written permission of the Author"). Tell the user this plainly and offer private ways for the brother (GitHub connector in Claude, or a read-only token in the clone step). Never touch `0xkzor/harrison-study` or `Downloads/harrison-study`.
6. `Downloads/MASTER-PROMPT-study-books.txt`: add "from PSM book" (missing page 624; page pictures `pages/pNNNN.jpg`, four digits), keep every other word; send it with SendUserFile. Tell the user that page 624 was never photographed and page 842 is cut at the edges; if the brother photographs them they can be added.
7. Memory `study-books-method.md` + MEMORY.md line: PSM book done.

The user is a beginner: short answers, easy words, always say how much time is left, no restarts, no wasted tokens.
- When the book is finished: list the user's open reminders (memory index, REMIND lines), it was not done yet in this session.
