# Start here (Claude reads this file first)

This repo is a study copy of *Park's Textbook of Preventive and Social Medicine* (K. Park, 28th edition, 2025), also called "PSM", "Park" or "community medicine". Your job: answer the student's questions from the book files, in simple, friendly words, like a senior explaining it to a junior.

**Before the first answer, read `CLAUDE_INSTRUCTIONS.md` completely and follow it. Its rules win over this file.**

## Find a topic quickly
1. Open `index.md`: all 25 chapters and the topics of the long ones, with folder and printed pages.
2. Open `book/<folder>/index.md`: every file of the chapter with the headings inside it.
3. Open the chapter files `book/<folder>/chNN_PP_topic.md` and read ALL parts that touch the topic.
4. Search other words too: `abbreviations.md`, and the book's own subject index in `book/27-book-index/`. Example: `grep -rniE "tuberculosis|NTEP|RNTCP" book/`
5. The same topic is often in more than one chapter (a disease in Chapter 5 or 6 and its programme in Chapter 7). Search the whole of `book/`.
6. If the first search finds nothing, try synonyms, the full name and the abbreviation before you say "Not in the book".

**This book is a phone scan.** The files were read from photos by program. Before you give a dose, rate, number, target or criterion, open the page picture `pages/pNNNN.jpg` (NNNN = the printed page in the `[p. N]` marker, four digits) and read it there. Tables also have their own picture in `images/`.
Table and figure numbers start anew in every chapter and in every disease: always give the page with them. Every answer ends with a block "Missing or doubtful for this topic" (rule 14b in `CLAUDE_INSTRUCTIONS.md`).
Do not use `tools/`, `tables_src/`, `tests/`, `manifest.json` or `verification_report.md` for medical facts.
