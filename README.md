# GoaNeeti

**An evidence-first public record of Goa's elected representatives.** Every figure on the site links to the document it came from. Where something is not yet researched, the site says so.

**Live site: https://vighneshn2008.github.io/goaneeti/**

## What it covers
Goa's 2022–27 Legislative Assembly: 38 of the 40 constituencies are in the directory, and all 38 have a researched profile. Full-tier research (replies read, registry checks, earlier affidavits) is being extended constituency by constituency, in alphabetical order; the rest stay at light tier and say so on the page.

| Tier | Constituencies | What the profile holds |
|---|---|---|
| **Full** | Aldona, Benaulim, Bicholim, Calangute, Canacona, Cortalim, Cumbarjua, Cuncolim, Curchorem, Curtorim, Dabolim, Fatorda, Maem, Mandrem, Mapusa, Marcaim, Sanquelim, Valpoi | Election result, sworn affidavits (assets, liabilities, income, criminal cases and their types), earlier-election declarations where found, questions asked and the government's replies (reply PDFs read, with labelled AI-written summaries of a sample), development works, local issues, company-registry checks where the affidavit names a firm, relatives in politics, party history and a news timeline |
| **Light** | The other 20 constituencies in the directory (every one except Taleigao and Ponda, which are not covered) | The 2022 affidavit, result, party history, education, titles and counts of the MLA's questions (replies not read), at least eight news threads with dated headlines, a map item. Registry checks are marked "not yet researched". Ministers and the Speaker also have a **Ministry** tab: portfolios, questions put to their departments, and portfolio news threads |
| **Not yet researched** | the rest | Directory entry and Assembly-record summaries only; the site says so on the page |

Every profile has the same tabs: Overview, Development, Legislative, Finances, Corporate, Issues, Opposition and Evidence. The Development page's map pins projects at named facilities, and shows one pin per named place for questions about actual projects. News headlines are balanced across 2022 to 2026 and are headlines only; articles are not summarised, and an announcement is not treated as a completion.

## Disclaimer
This is an independent, volunteer-run public-interest project, not an official or party website. **The information may be incomplete, out of date or wrong, and is provided "as is" with no warranty; the maintainers accept no responsibility or liability for its use, to the fullest extent permitted by law.** An FIR, a pending case, a headline, a directorship or a name match is **not** a finding of guilt; everyone is presumed innocent unless a court decides otherwise. Always check the original reference. The site shows this notice before the first page opens, and the full terms are at `#/terms` on the live site (`web/app.js`, `pages.terms`). This is a good-faith statement, not legal advice; have it reviewed by a lawyer before relying on it.

Every claim must link to a **reference** (the code and database call these *sources*). `pipeline/verify_sources.py` re-checks each reference (well-formed address, archived copy against its SHA-256 hash, live link) and writes `web/source_check.json`; `pipeline/scrub.py` removes phone numbers, e-mail addresses and private addresses from every published excerpt.

## Principles
1. **No fabrication.** Nothing is invented or inferred. A fact without a traceable source is not published.
2. **Claim → Evidence → Source.** Each fact is a *claim* with excerpts from registered *sources*, a verification status and a version history (`db/schema.sql`, `backend/`).
3. **Neutrality.** An allegation is not a fact, an association is not a conflict, and a shared sector is a thing to look at, not a finding. Conflicting evidence is kept side by side.
4. **Honest gaps.** Missing data shows as "not yet researched". "Not found" never means "does not exist".
5. **Privacy.** No private addresses, phone numbers, e-mails, bank details or tax IDs are republished.
6. **AI-read figures.** Figures read from scanned documents by an AI model are labelled, can never be marked verified, and keep their page and excerpt. They may contain errors; check the source.

## Open data
The same records are published as static files: [`web/api/claims.json`](web/api/claims.json) (all claims with evidence), `web/api/claims/<id>.json` (one claim with its sources and history), `web/api/export/<ac>.csv` (per constituency) and `web/api/qa.json` (automated provenance checks).

## Run it locally
```
pip install fastapi "uvicorn[standard]" pytest httpx pydantic pymupdf
python pipeline/build_data.py      # build web/data.js and the claim seed
python backend/ingest.py           # validate and load claims into SQLite
python pipeline/export_static.py   # write web/api/*
python -m uvicorn backend.app:app --port 8765   # optional API + site at http://127.0.0.1:8765
python -m pytest backend/test_backend.py -q
```
`web/` is a plain static site (no build step); open `web/index.html` through any static server.

## Deploy on GitHub Pages
Already enabled (Settings → Pages → Source: **GitHub Actions**). The workflow in `.github/workflows/pages.yml` publishes `web/` on every push to `main`. All paths are relative, so it works under `https://<user>.github.io/<repo>/`.

## Repository layout
`pipeline/` research harvesters and the data builder · `backend/` validator, SQLite store, API, QA · `db/schema.sql` PostgreSQL schema · `web/` the site and its static API · `archive/` local copies of source documents (not committed: third-party material, large; the scripts re-create it).

## Corrections and right of reply
Spot an error or want to respond to something published about you? [Open an issue](../../issues/new) with the page, the claim and a link to a better source. Corrections create a new version of a claim; history is never overwritten.

## Licence and data terms
Code: [MIT](LICENSE). The compiled dataset is offered under **CC BY 4.0** (credit "GoaNeeti" and link back). Underlying documents belong to their publishers: the Goa Legislative Assembly, Election Commission of India, ADR/MyNeta, PRS Legislative Research, news outlets and Wikipedia (CC BY-SA). Map data © OpenStreetMap contributors (ODbL). The home-page image is credited in `web/assets/hero.json`.

Versions: see [CHANGELOG](CHANGELOG.md).
