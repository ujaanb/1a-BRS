# BRS Study Hub (Phase 1B)

Personal LLM-maintained knowledge base and HTML study site for **Phase 1B Bioregulatory Systems (BRS)** at Imperial College London.

Template matches [ujaanb.github.io/1b-BRS](https://ujaanb.github.io/1b-BRS/). Drop lecture PDFs into `raw/pdfs/<topic>/`, ask the agent to ingest / generate notes, and lecture pages appear under `site/topics/`.

Operating contract: [`AGENTS.md`](./AGENTS.md). Pattern: [`docs/LLM-WIKI.md`](./docs/LLM-WIKI.md).

---

## Quick start

1. Put PDFs in the matching folder under `raw/pdfs/` (e.g. `raw/pdfs/endocrinology/`).
2. In Cursor: *"Ingest this PDF and generate the lecture note page."*
3. Open `site/index.html` in a browser (or serve the `site/` folder) to browse topics.
4. Ask questions against the wiki anytime; useful answers can be filed under `wiki/analyses/`.

---

## What lives where

| Path | Role |
|------|------|
| `raw/pdfs/<topic>/` | Immutable lecture PDFs by topic |
| `site/` | HTML study hub (home, topics, practice) |
| `wiki/` | LLM-owned knowledge pages backing the notes |
| `wiki/index.md` | Catalog — start here to find wiki pages |
| `AGENTS.md` | Schema the agent follows every session |

### Topics (site + PDF folders)

1. Cardiovascular & Resp → `cardiovascular-and-resp`
2. Dermatology → `dermatology`
3. Development & Aging → `development-and-aging`
4. Endocrinology → `endocrinology`
5. Gastroenterology → `gastroenterology`
6. MSK & Rheumatology → `msk-and-rheumatology`
7. Neurology & Neuroscience → `neurology-and-neuroscience`
8. Pharmacology & Therapeutics → `pharmacology-and-therapeutics`
9. Population Health → `population-health`
10. Psychiatry → `psychiatry`
11. Urology & Renal → `urology-and-renal`

---

## Domain snapshot

- **In scope:** Phase 1B BRS topic blocks and clinical correlations as taught.
- **Out of scope:** Phase 1A (unless explicitly added), later clerkships, admin.
- **Primary tag:** `brs-1b`
