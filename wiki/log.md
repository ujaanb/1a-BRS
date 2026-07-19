# Wiki Log

Append-only timeline of wiki operations. Newest entries at the bottom.

Entry header format (mandatory, parseable by `grep "^## \[" wiki/log.md`):
`## [YYYY-MM-DD] <operation> | <short title>`

Allowed operations:
- `ingest` — a raw source was processed into wiki content.
- `query` — an answer was generated from wiki pages.
- `lint` — a health-check pass over wiki structure/content.
- `meta` — schema/index/log/structure maintenance.

---

## [2026-07-19] meta | Instantiate template for Phase 1A med school notes

- Bound the wiki to first-year / Phase 1A medical school study notes; primary tag `med-y1`.
- Defined entity types (anatomical-structure, body-system, molecule, pathway, condition, etc.) and concept guidance in `AGENTS.md` §1 / §3.
- Removed the TEMPLATE callout from `AGENTS.md`; rewrote `README.md` for this domain.
- Updated Domain line in `wiki/index.md`.
- Files touched: `AGENTS.md`, `README.md`, `wiki/index.md`, `wiki/log.md`.

## [2026-07-19] meta | Add Phase 1A topic folders under raw/pdfs

- Created eight topic directories under `raw/pdfs/` (kebab-case) matching curriculum blocks: neurology, psychiatry, endocrinology, MSK/rheum, cardio-resp, dermatology, gastroenterology, urology/renal.
- Documented the layout in `AGENTS.md` §2.
- Files touched: `raw/pdfs/*/`, `AGENTS.md`, `wiki/log.md`.

## [2026-07-19] meta | Scaffold BRS Study Hub HTML site + rebind to Phase 1B

- Rebound domain from Phase 1A / `med-y1` to Phase 1B BRS / `brs-1b` to match the [live hub template](https://ujaanb.github.io/1b-BRS/).
- Created `site/` with `index.html`, `practice.html`, shared `css/styles.css`, and empty topic index pages for all 11 BRS blocks.
- Aligned `raw/pdfs/` folder slugs with `site/topics/` (added development, pharmacology, population health; renamed cardio-resp, MSK, urology).
- Documented site layout and lecture-note HTML workflow in `AGENTS.md` / `README.md`.
- Files touched: `site/**`, `raw/pdfs/**`, `AGENTS.md`, `README.md`, `wiki/index.md`, `wiki/log.md`.

## [2026-07-19] ingest | Dermatology, psychiatry, urology-and-renal lecture HTML

- Ingested 8 Notion-export PDFs into study-hub lecture pages (full Q&A text, reading-order reconstruction).
- Dermatology: `7.1` (97 Qs), `7.2` (42 Qs).
- Psychiatry: `3.1` (43 Qs), `3.3` (30 Qs).
- Urology & Renal: `9.1` (85 Qs; 31 prompts lack answers in PDF — closed Notion toggles), `9.2` (23 Qs), `9.3` (55 Qs), `9.8` (12 Qs).
- Updated topic indexes + home badges (2 / 2 / 4 lectures ready).
- Generator script: `scripts/generate_lecture_html.py`.
- Files touched: `site/topics/dermatology/**`, `site/topics/psychiatry/**`, `site/topics/urology-and-renal/**`, `site/index.html`, `scripts/generate_lecture_html.py`, `wiki/log.md`.

## [2026-07-19] meta | Remove Q-count badges from lecture cards

- Removed “N Qs” / “N question blocks” from topic lecture lists and lecture page leads.
- Updated `scripts/generate_lecture_html.py` and `AGENTS.md` so future lecture pages omit question counts.
- Files touched: `site/topics/**`, `site/css/styles.css`, `scripts/generate_lecture_html.py`, `AGENTS.md`, `wiki/log.md`.

## [2026-07-19] ingest | MSK & rheumatology lecture HTML (5.1–5.7)

- Ingested 7 Notion-export PDFs into study-hub lecture pages (full Q&A reconstruction).
- `5.1` MSK intro (28 Qs), `5.2` cartilage/OA (35), `5.3` muscle contraction (38), `5.4` injury/healing I (62), `5.5` injury/healing II (24), `5.6` emergency presentations (9), `5.7` rheumatology I (43). A few prompts lack answers (closed Notion toggles / image-only).
- Updated MSK topic index + home badge to **7 lectures ready**; generator now lists MSK lectures and Phase 1A eight-topic home grid.
- Files touched: `site/topics/msk-and-rheumatology/**`, `site/index.html`, `scripts/generate_lecture_html.py`, `wiki/log.md`.

## [2026-07-19] ingest | Endocrinology lecture HTML (4.1–4.13)

- Ingested 11 Notion-export PDFs into study-hub lecture pages (no `4.5` / `4.9` in `raw/`).
- Pituitary (`4.1`–`4.2`), thyroid (`4.3`), adrenal (`4.4`), Ca/PO₄ (`4.6`), glucose (`4.7`), diabetes I (`4.8`), reproductive I–III (`4.10`–`4.12`), sex hormones (`4.13`).
- Updated endocrinology topic index + home badge to **11 lectures ready**.
- Files touched: `site/topics/endocrinology/**`, `site/index.html`, `scripts/generate_lecture_html.py`, `wiki/log.md`.

## [2026-07-19] ingest | Neurology & neuroscience lecture HTML (2.2–2.14)

- Ingested 13 Notion-export PDFs into study-hub lecture pages (no `2.1` in `raw/`).
- Cells/NMJ (`2.2`), membrane/AP (`2.3`), neuropharm intro (`2.4`), transmitters (`2.5`), neuroanatomy (`2.6`), epilepsy (`2.7`), ANS (`2.8`), CNS (`2.9`), PNS (`2.10`), CNS/PNS disorders (`2.11`–`2.12`), brainstem/CNs (`2.13`), neurological disorders (`2.14`).
- Updated neurology topic index + home badge to **13 lectures ready**.
- Files touched: `site/topics/neurology-and-neuroscience/**`, `site/index.html`, `scripts/generate_lecture_html.py`, `wiki/log.md`.

## [2026-07-19] ingest | Gastroenterology lecture HTML (8.1–8.12)

- Ingested 12 Notion-export PDFs into study-hub lecture pages.
- Upper GI (`8.1`), pancreas/small bowel (`8.2`), hepatobiliary (`8.3`), obstructive jaundice (`8.4`), large bowel (`8.5`), ions/vitamins/minerals (`8.6`), gut regulation (`8.7`), digestion (`8.8`), GI disorders (`8.9`), liver failure (`8.10`), GI cancers (`8.11`), pancreatitis (`8.12`).
- Updated gastroenterology topic index + home badge to **12 lectures ready**.
- Files touched: `site/topics/gastroenterology/**`, `site/index.html`, `scripts/generate_lecture_html.py`, `wiki/log.md`.

## [2026-07-19] ingest | Cardiovascular & resp lecture HTML (6.2–6.16)

- Ingested 12 Notion-export PDFs into study-hub lecture pages (no `6.1` / `6.11`–`6.13` in `raw/`).
- Heart intro (`6.2`), CV mechanics (`6.3`), airways (`6.4`), cardiac cycle (`6.5`), microcirculation (`6.6`), BP measurement (`6.7`), ventilation/gas exchange (`6.8`), exercise (`6.9`), cardiorespiratory mechanics (`6.10`), heart control (`6.14`), CV disorders I (`6.15`), lung control (`6.16`).
- Updated cardio-resp topic index + home badge to **12 lectures ready**.
- Files touched: `site/topics/cardiovascular-and-resp/**`, `site/index.html`, `scripts/generate_lecture_html.py`, `wiki/log.md`.

## [2026-07-19] meta | Practice questions from lecture notes

- Built practice UI: topic picker (incl. all topics), SBA / VSAQ / SAQ / mixed types, question count, plus one-click **Start mixed questions**.
- Generator `scripts/generate_practice_bank.py` extracts Q&amp;A from lecture HTML → `site/js/practice-question-bank.js` (~2183 items across 8 topics).
- Progress saved in browser `localStorage`. SAQs are self-marked against model answers.
- Files touched: `site/practice.html`, `site/js/practice.js`, `site/js/practice-question-bank.js`, `site/css/styles.css`, `scripts/generate_practice_bank.py`, `wiki/log.md`.

## [2026-07-19] meta | Publish site to GitHub Pages (1a-BRS)

- Initialized git, linked remote `https://github.com/ujaanb/1a-BRS.git`, pushed `main`.
- Added Pages workflow deploying `site/` (same pattern as 1b-BRS); `raw/` stays local via `.gitignore`.
- Public site: `https://ujaanb.github.io/1a-BRS/`.
- Files touched: `.github/workflows/pages.yml`, `.gitignore`, `wiki/log.md`.
