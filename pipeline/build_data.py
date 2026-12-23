"""Builds web/data.js from archived raw sources.

Every fact carries source_ids. Nothing here is typed in from memory: values come from
the archived Assembly pages (archive/assembly) and archived Wikipedia wikitext
(archive/wikipedia). Anything not yet researched is declared in COMPLETENESS, not invented.
"""
import json, re, hashlib, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "archive"
members = {m["mem_id"]: m for m in json.load(open(A / "assembly/all_members_index.json"))}
wiki = json.load(open(A / "wikipedia/index.json"))
RETRIEVED_GEO = "2026-12-22"


def page_text(mem_id):
    h = (A / f"assembly/member_{mem_id}.html").read_text(encoding="utf8", errors="ignore")
    h = re.sub(r"<(script|style)[\s\S]*?</\1>", "", h)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


# ---------------- Source registry ----------------
SOURCES = {}


def src(id, **kw):
    SOURCES[id] = kw


for mid, ac in (("252", "Bicholim"), ("259", "Maem"), ("54", "Sanquelim")):
    m = members[mid]
    src(f"SRC-GLA-{mid}", title=f"Member detail: {m.get('name') or ''} (mem_id {mid})".replace(" :", ":"),
        publisher="Goa Legislative Assembly", url=m["url"], tier=1, category="Primary official",
        retrieved=m["retrieved"], published=None, content_hash=m["sha256"],
        archive=f"archive/assembly/member_{mid}.html", method="HTTP fetch + HTML text extraction",
        reliability="Official legislature record", reuse="Public government website; link, do not mirror",
        verified_on="2026-12-22")
for p, ac in (("Bicholim_Assembly_constituency", "Bicholim"), ("Maem_Assembly_constituency", "Maem"),
              ("Sanquelim_Assembly_constituency", "Sanquelim")):
    src(f"SRC-WP-{ac.upper()}", title=f"{ac} Assembly constituency (wikitext)", publisher="Wikipedia (community-edited)",
        url=f"https://en.wikipedia.org/wiki/{p}", tier=3, category="Supplementary (tertiary)",
        retrieved=wiki[p]["retrieved"], published=None, content_hash=wiki[p]["sha256"],
        archive=f"archive/wikipedia/{p}.wikitext", method="MediaWiki raw export",
        reliability="Tertiary compilation; cites ECI but not itself an official record",
        reuse="CC BY-SA 4.0 - used for party label and runner-up figures only", verified_on="2026-12-22")
EXCLUDED_AC = {12, 21}   # omitted from this edition at the editor's instruction
GEO_ACS = sorted(int(x.stem[2:]) for x in (A / "geo").glob("ac*.geojson") if int(x.stem[2:]) not in EXCLUDED_AC)
src("SRC-GEO-MARMA", title="india-electoral-boundaries: Goa assembly constituency polygons (Goa ACs shown)",
    publisher="Marma-Fintech-Organization / Whistling Citizen (aggregating DataMeet / ECI / LGD derived data)",
    url="https://github.com/Marma-Fintech-Organization/india-electoral-boundaries/tree/main/data/states/ga/ac",
    tier=3, category="Supplementary (geospatial)", retrieved=RETRIEVED_GEO + "T01:47:00Z", published=None,
    content_hash="; ".join(f"ac{n}={sha(A / f'geo/ac{n}.geojson')[:16]}" for n in GEO_ACS),
    archive="archive/geo/", method="HTTP fetch of GeoJSON",
    reliability="Upstream marked quality='unverified', sources='TBD'. Simplified polygons (58-106 vertices). Not the official ECI delimitation shapefile.",
    reuse="CC BY-SA 4.0 (dataset licence)", verified_on=RETRIEVED_GEO)

# ---------------- Entities ----------------
SPEC = [
    # ac_no, name, mem_id, wiki key, party, runner-up (name, party, votes)
    (3, "Bicholim", "252", "BICHOLIM", "Independent", ("Naresh Sawal", "Maharashtrawadi Gomantak Party", 9290)),
    (16, "Maem", "259", "MAEM", "Bharatiya Janata Party", ("Santosh Kumar Sawant", "Goa Forward Party", 4738)),
    (17, "Sanquelim", "54", "SANQUELIM", "Bharatiya Janata Party", ("Dharmesh Saglani", "Indian National Congress", 11584)),
]
CONSTS = []
for ac_no, ac, mid, wk, party, ru in SPEC:
    t = page_text(mid)
    m = re.search(r"Home The Legislature M\.L\.A's (.+?) Constituency No/Name: (\d+) - (\w+)", t)
    g = m.group(1)
    name = next(g[i:] for i in range(1, len(g)) if g.startswith(g[i:]) and g[i:].startswith(("Shri.", "Smt.")))
    assert int(m.group(2)) == ac_no and m.group(3) == ac, (m.groups(), ac_no)
    v = re.search(r"Votes Polled : (\d+) Votes Received : (\d+) Won By : (\d+)", t)
    polled, recv, won = map(int, v.groups())
    cm = t[t.find("Committee Memberships"):]
    cm = cm.split("Resolutions associated")[0].split("Bills Associated")[0].split("Calling Attention")[0]
    comms = re.findall(r"Eighth Legislative Assembly 2022 (MEMBER|CHAIRMAN) (.+?)(?= Eighth Legislative| Seventh| Sixth|$)", cm)
    comms = [dict(role=r.title(), committee=c.strip()) for r, c in comms]
    gla, wp = f"SRC-GLA-{mid}", f"SRC-WP-{ac.upper()}"
    SOURCES[gla]["title"] = f"Member detail: {name} ({ac}, mem_id {mid})"
    wp_margin = recv - ru[2]
    margin_status = "Primary-source verified" if wp_margin == won else "Conflicting evidence"
    facts = [
        dict(field="Constituency", value=f"{ac_no} - {ac}", sources=[gla], status="Primary-source verified"),
        dict(field="MLA", value=name, sources=[gla], status="Primary-source verified"),
        dict(field="Party (2022 contest)", value=party, sources=[wp], status="Single-source reported",
             note="Assembly member page does not state party for 2022. Pending cross-check against ECI Form 20 / affidavit."),
        dict(field="Votes polled (2022, as stated by Assembly)", value=polled, sources=[gla], status="Primary-source verified"),
        dict(field="Votes received (2022)", value=recv, sources=[gla], status="Primary-source verified"),
        dict(field="Victory margin (2022)", value=won, sources=[gla] + ([wp] if margin_status != "Primary-source verified" else [wp]),
             status=margin_status,
             note=(None if margin_status == "Primary-source verified" else
                   f"Assembly record states margin {won}. Wikipedia's vote table implies {recv} - {ru[2]} = {wp_margin}. "
                   "Assembly record treated as more authoritative; ECI Form 20 not yet checked. Both values preserved.")),
        dict(field="Runner-up (2022)", value=f"{ru[0]} ({ru[1]}) - {ru[2]:,} votes", sources=[wp], status="Single-source reported"),
    ]
    prior = None
    if mid == "54":
        prior = [dict(year=2017, party="Bharatiya Janata Party", polled=19938, recv=10058, won=2131, sources=[gla]),
                 dict(year=2012, party="Bharatiya Janata Party", polled=21301, recv=14255, won=6918, sources=[gla])]
        facts.append(dict(field="Constitutional office (8th Assembly)", value="Chief Minister (since 28 Mar 2022)",
                          sources=[gla], status="Primary-source verified"))
        facts.append(dict(field="Constitutional office (7th Assembly)",
                          value="Speaker (22 Mar 2017 to 18 Mar 2019); Chief Minister (19 Mar 2019 to 12 Mar 2022)",
                          sources=[gla], status="Primary-source verified"))
    CONSTS.append(dict(ac_no=ac_no, name=ac, district="North Goa", taluka="Bicholim", mla=name, party=party,
                       margin=won, recv=recv, polled=polled, minister=(mid == "54"), facts=facts,
                       committees=comms, committees_source=gla, prior=prior, mem_id=mid))

# ---------------- Affidavits (MyNeta / ADR summaries of ECI affidavits) ----------------
AFF = json.load(open(A / "archive_myneta_parsed.json")) if False else json.load(open(A / "myneta/parsed.json"))
MN_URL = {2022: "https://www.myneta.info/goa2022/candidate.php?candidate_id=%d",
          2017: "https://www.myneta.info/goa2017/candidate.php?candidate_id=%d",
          2012: "https://www.myneta.info/goa2012/candidate.php?candidate_id=%d"}
AC_OF = {227: 3, 44: 16, 157: 17, 35: 17, 22: 17, 177: 19, 170: 19, 73: 19}

def _mn_extra(a):
    """Education detail and criminal-case detail as printed on the archived MyNeta page (ADR's re-keying of the affidavit)."""
    t = open(ROOT / a["file"], encoding="utf8", errors="ignore").read(); x = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)).replace("&nbsp;", " ")
    m = re.search(r"Educational Details Category: (.*?) Details of PAN", x); a["education_detail"] = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    for _c in ("Post Graduate", "Graduate Professional", "Graduate", "Doctorate", "12th Pass", "10th Pass", "8th Pass", "5th Pass", "Literate", "Illiterate", "Others", "Not Given"):
        if a["education_detail"].startswith(_c): a["education_category"] = a.get("education_category") or _c; a["education_detail"] = a["education_detail"][len(_c):].strip(); break
    a["case_detail"] = None
    if (a.get("declared_cases") or 0) > 0:
        m = re.search(r"Cases where accused Serial No\. IPC Sections Applicable Other Details / Other Acts / Sections Applicable (.*?) Cases where convicted", x)
        ch = re.findall(r"\d+ charges related to ([^()]*?) \((?:IPC|BNS) Section-([\d, ]+)\)", x)
        _IPC = {"143": "unlawful assembly", "144": "unlawful assembly", "145": "unlawful assembly", "147": "rioting", "148": "rioting", "149": "unlawful assembly", "341": "wrongful restraint", "342": "wrongful confinement", "323": "causing hurt", "324": "causing hurt", "325": "causing hurt", "379": "theft", "420": "cheating", "406": "criminal breach of trust", "465": "forgery", "468": "forgery", "471": "forgery", "506": "criminal intimidation", "353": "obstructing a public servant", "188": "disobeying a public servant's order"}
        _ty = []
        for _n, _s in ch:
            for _c in re.findall(r"\d+", _s):
                _l = _IPC.get(_c)
                if _l and _l not in _ty: _ty.append(_l)
        a["case_detail"] = dict(types=_ty, accused=re.sub(r"^\d+ ([\d, ]+) (Case No\.)", r"IPC sections \1; \2", m.group(1).strip()) if m else "", charges=[f"{n.strip()} (IPC {s.strip()})" for n, s in ch])
for _a in AFF:
    if (ROOT / _a["file"]).exists(): _mn_extra(_a)
for a in AFF:
    sid = f"SRC-MN-{a['year']}-{a['candidate_id']}"
    a["source"] = sid
    src(sid, title=f"MyNeta: {a['name']} - affidavit information, Goa {a['year']}", publisher="Association for Democratic Reforms (ADR) / MyNeta.info",
        url=MN_URL[a["year"]] % a["candidate_id"], tier=3, category="Secondary (documented civil-society research)",
        retrieved="2026-12-22T01:55:00Z", published=None, content_hash=a["sha256"], archive=a["file"],
        method="HTTP fetch + HTML text parse (pipeline/affidavits.py)",
        reliability="ADR summary of the candidate's self-declared affidavit, re-keyed by ADR. Original ECI affidavit PDF NOT yet retrieved, so figures are not primary-source verified. Values are as declared; ADR notes current status may differ.",
        reuse="Cite and link; do not mirror full pages", verified_on="2026-12-22")
src("SRC-MN-2022-WINNERS", title="MyNeta: Goa 2022 winners list (party, assets, liabilities)", publisher="Association for Democratic Reforms (ADR) / MyNeta.info",
    url="https://www.myneta.info/goa2022/index.php?action=show_winners&sort=default", tier=3, category="Secondary (documented civil-society research)",
    retrieved="2026-12-22T01:50:00Z", published=None, content_hash=sha(A / "myneta/goa2022_winners_list.html"), archive="archive/myneta/goa2022_winners_list.html",
    method="HTTP fetch + HTML parse", reliability="ADR compilation; party label as listed by ADR", reuse="Cite and link", verified_on="2026-12-22")
for c in CONSTS:
    c["affidavits"] = sorted([a for a in AFF if AC_OF[a["candidate_id"]] == c["ac_no"]], key=lambda a: a["year"], reverse=True)
    # party: now supported by two independent secondary/tertiary compilations (neither is the ECI primary record)
    for f in c["facts"]:
        if f["field"].startswith("Party"):
            f["sources"] = f["sources"] + ["SRC-MN-2022-WINNERS"]
            f["status"] = "Multiple-source supported"
            f["note"] = "Wikipedia and ADR/MyNeta agree. Both are secondary compilations; the ECI Form 20 / result record has not yet been retrieved."
    c["earlier_affidavits_note"] = (
        "Earlier affidavits (2012, 2017) for this MLA were found on MyNeta and are compared above." if len(c["affidavits"]) > 1 else
        "No earlier-election affidavit for this person was found in the MyNeta Bicholim/Maem/Sanquelim 2012 and 2017 candidate lists. "
        "That does not mean none exists (they may have contested elsewhere under another spelling); no comparison is shown.")
    for a in c["affidavits"]:
        a.pop("sha256", None)

# ---------------- ECI 2022 Statistical Report (primary official result record) ----------------
import openpyxl, os, datetime
ECI_PAGE = "https://old.eci.gov.in/files/file/14168-goa-general-legislative-election-2022/"
ECI_RAW = A / "eci/raw"
def mt(f): return datetime.datetime.utcfromtimestamp(os.path.getmtime(f)).strftime("%Y-%m-%dT%H:%M:%SZ")
for sid, fn, title, loc in (
    ("SRC-ECI-DR-XLSX", "10_Detailed_Results.xlsx", "Goa General Legislative Election 2022 - Statistical Report: 10. Detailed Results (xlsx)", "Sheet 'Worksheet', rows for AC 3, 16, 17"),
    ("SRC-ECI-DR-PDF", "10_Detailed_Results.pdf", "Goa General Legislative Election 2022 - Statistical Report: 10. Detailed Results (pdf)", "PDF, per-constituency tables (page refs not yet extracted)"),
    ("SRC-ECI-SUCC", "02_List_of_Successful_Candidates.xlsx", "Goa General Legislative Election 2022 - Statistical Report: 2. List of Successful Candidates (xlsx)", "Rows: Bicholim, Maem, Sanquelim")):
    src(sid, title=title, publisher="Election Commission of India", url=ECI_PAGE, tier=1, category="Primary official",
        retrieved=mt(ECI_RAW / fn), published="2022-05-11", content_hash=sha(ECI_RAW / fn), archive=f"archive/eci/raw/{fn}",
        method="Authorised download from ECI archive page + openpyxl parse", locator=loc,
        reliability="Official ECI statistical report built from Returning Officers' index-card data (ECI disclaimer: statutory forms prevail in a dispute)",
        reuse="Public government record; link to ECI page", verified_on="2026-12-22")
wsx = openpyxl.load_workbook(ECI_RAW / "10_Detailed_Results.xlsx", data_only=True).active
ECI = {}
for r in wsx.iter_rows(values_only=True):
    if r[1] in (3, 16, 17):
        nm = re.sub(r"^\d+\s+", "", str(r[3]).strip())
        ECI.setdefault(r[1], []).append(dict(rank=int(str(r[3]).split()[0]), name=nm, party=r[7] if r[7] != "NOTA" else "NOTA",
            votes=int(r[11]), general=int(r[9]), postal=int(r[10]), pct=float(r[12]), electors=int(r[13]), nota=(nm == "NOTA")))
PARTY_FULL = {"NCP": "Nationalist Congress Party", "IND": "Independent", "BJP": "Bharatiya Janata Party", "INC": "Indian National Congress", "MAG": "Maharashtrawadi Gomantak Party",
              "GFP": "Goa Forward Party", "RVLTGONP": "Revolutionary Goans Party", "AAAP": "Aam Aadmi Party", "SHS": "Shiv Sena", "JMBP": "Jan Man Ki Baat Party", "SGF": "Save Goa Front"}
ES = ["SRC-ECI-DR-XLSX", "SRC-ECI-DR-PDF"]
for c in CONSTS:
    rows = sorted(ECI[c["ac_no"]], key=lambda x: x["rank"]); cand = [x for x in rows if not x["nota"]]
    cand.sort(key=lambda x: -x["votes"]); w, ru = cand[0], cand[1]
    gla = f"SRC-GLA-{c['mem_id']}"; old = {f["field"]: f for f in c["facts"]}
    asm_margin = old["Victory margin (2022)"]["value"]; asm_polled = old["Votes polled (2022, as stated by Assembly)"]["value"]
    eci_margin = w["votes"] - ru["votes"]; eci_polled = sum(x["votes"] for x in cand)
    assert w["votes"] == c["recv"], (c["name"], w["votes"], c["recv"])
    def conflict(label, eci_v, asm_v):
        return dict(status="Conflicting evidence", alternatives=[
            dict(value=eci_v, label="ECI Detailed Results (displayed; authoritative result record)", sources=ES),
            dict(value=asm_v, label="Goa Legislative Assembly member page", sources=[gla])],
            note=f"Two official records disagree on {label}: ECI {eci_v:,} vs Assembly page {asm_v:,}. Both preserved. ECI's constituency result table is treated as more authoritative for election results; cause of the difference not established.")
    nf = []
    for f in c["facts"]:
        fd = f["field"]
        if fd.startswith("Party"):
            f.update(value=PARTY_FULL[w["party"]], sources=ES + ["SRC-ECI-SUCC", "SRC-WP-" + c["name"].upper(), "SRC-MN-2022-WINNERS"], status="Primary-source verified",
                     note=f"ECI lists the winner's party as {w['party']}; Wikipedia and ADR/MyNeta agree (corroborating).")
        elif fd.startswith("Votes received"):
            f.update(sources=ES + [gla], status="Primary-source verified", note="ECI and Assembly page agree.")
        elif fd.startswith("Votes polled"):
            f["field"] = "Votes polled (2022, valid votes for candidates, excl. NOTA)"
            if eci_polled == asm_polled:
                f.update(value=eci_polled, sources=ES + [gla], status="Primary-source verified",
                         note="Computed as the sum of candidate totals in the ECI table (formula: Σ candidate votes, NOTA excluded); equals the Assembly page figure.")
            else:
                f.update(value=eci_polled, sources=ES + [gla], **conflict("votes polled", eci_polled, asm_polled))
                f["note"] += " ECI figure is computed as Σ candidate votes excluding NOTA."
        elif fd.startswith("Victory margin"):
            if eci_margin == asm_margin:
                f.update(value=eci_margin, sources=ES + [gla], status="Primary-source verified",
                         note=f"ECI: {w['votes']:,} - {ru['votes']:,} = {eci_margin:,}; matches Assembly page.")
            else:
                f.update(value=eci_margin, sources=ES + [gla, "SRC-WP-" + c["name"].upper()], **conflict("victory margin", eci_margin, asm_margin))
                f["alternatives"][0]["sources"] = ES + ["SRC-WP-" + c["name"].upper()]   # Wikipedia's margin-of-victory row also gives this value (checked in archive)
                f["note"] += f" ECI arithmetic: {w['votes']:,} - {ru['votes']:,}."
            c["margin"] = eci_margin
        elif fd.startswith("Runner-up"):
            f.update(value=f"{ru['name'].title()} ({PARTY_FULL.get(ru['party'], ru['party'])}) - {ru['votes']:,} votes", sources=ES, status="Primary-source verified", note=None)
        nf.append(f)
    nota = next((x for x in rows if x["nota"]), None)
    nf.append(dict(field="Registered electors (ECI)", value=w["electors"], sources=ES, status="Primary-source verified"))
    if nota: nf.append(dict(field="NOTA votes (2022)", value=nota["votes"], sources=ES, status="Primary-source verified"))
    c["facts"] = nf; c["polled"] = eci_polled
    c["candidates"] = [dict(rank=x["rank"], name=x["name"].title() if x["name"].isupper() else x["name"], party=PARTY_FULL.get(x["party"], x["party"]), votes=x["votes"], pct=x["pct"], postal=x["postal"], nota=x["nota"]) for x in rows]
    c["candidates_sources"] = ES

# ---------------- Geometry ----------------
feats = []
for n in GEO_ACS:
    d = json.load(open(A / f"geo/ac{n}.geojson"))
    f = d["features"][0] if "features" in d else d
    g = f["geometry"]; polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    feats.append(dict(ac_no=n, ring=polys[0][0], rings=[pl[0] for pl in polys], props=f["properties"]))

COMPLETENESS = [
    ("Identity and 2022 result", "Researched", "ECI Detailed Results + Assembly record; discrepancies shown, not resolved"),
    ("Committee memberships", "Researched", "Assembly record"),
    ("Election affidavits (assets / liabilities)", "Partially researched", "2022 original ECI affidavits read from page images (read from page images, cross-checked vs ADR/MyNeta); 2012/2017 originals not on the ECI portal"),
    ("Legislative questions", "Researched", "Assembly archive (Bicholim 821, Maem 625; Chief Minister asks none) + PRS cross-check for Bicholim; answers/PDFs not read"),
    ("Development projects", "Partially researched", "8 projects from single news reports (Apr 2025 to Jun 2026); no government work orders or photographs"),
    ("Constituency issues", "Partially researched", "6 issues from single news reports across the three constituencies; no systematic issue survey, no government-response records"),
    ("Promises", "Not yet researched", "Manifestos / statements not yet collected"),
    ("Corporate interests (MCA)", "Not yet researched", "No MCA lookups done; absence is not evidence of absence"),
    ("Political history / defections", "Partially researched", "Only prior election results (Sanquelim, from Assembly record)"),
    ("News archive", "Not yet researched", "Ingestion pipeline not built"),
]

# ---------------- Claim seed (every displayed factual value becomes an independently traceable claim) ----------------
def slug(x): return re.sub(r"[^a-z0-9]+", "-", x.lower()).strip("-")[:48]
CLAIMS = []
def claim(cid, ac, attr, value, sources, status, valid_from=None, alternatives=None, note=None, desc=None):
    CLAIMS.append(dict(claim_id=cid, entity_type="constituency_mla", entity_id=f"AC{ac:02d}", attribute_name=attr, original_value=value,
                       sources=sources, verification_status=status, valid_from=valid_from, alternatives=alternatives, note=note,
                       claim_description=desc or attr, origin="researcher_pipeline"))
for c in CONSTS:
    ac = c["ac_no"]
    for f in c["facts"]:
        f["claim_id"] = f"CLM-{ac:02d}-{slug(f['field'])}"
        claim(f["claim_id"], ac, f["field"], f["value"], f["sources"], f["status"], "2022-03-10" if "2022" in f["field"] else None, f.get("alternatives"), f.get("note"))
    for i, m in enumerate(c["committees"]):
        m["claim_id"] = f"CLM-{ac:02d}-committee-{i+1}"
        claim(m["claim_id"], ac, "Committee membership (8th Assembly)", f"{m['role']}: {m['committee']}", [c["committees_source"]], "Primary-source verified")
    for p in (c["prior"] or []):
        p["claim_id"] = f"CLM-{ac:02d}-election-{p['year']}"
        claim(p["claim_id"], ac, f"Election {p['year']} result", f"{p['party']}; received {p['recv']}; polled {p['polled']}; margin {p['won']}", p["sources"], "Primary-source verified")
    for k, cd in enumerate(c["candidates"]):
        cd["claim_id"] = f"CLM-{ac:02d}-cand-{k+1}"
        claim(cd["claim_id"], ac, "2022 candidate result", f"{cd['name']} ({cd['party']}): {cd['votes']} votes", c["candidates_sources"], "Primary-source verified", "2022-03-10")
    for a in c["affidavits"]:
        a["claims"] = {}
        for key, label, val in (("assets", "Declared total assets", a["total_assets"]), ("liabilities", "Declared total liabilities", a["total_liabilities"]),
                                ("cases", "Declared criminal cases (affidavit)", a["declared_cases"]),
                                ("movable", "Declared movable assets total", a["movable"] and a["movable"]["total"]),
                                ("immovable", "Declared immovable assets total", a["immovable"] and a["immovable"]["total"])):
            if val is None: continue
            cid = f"CLM-{ac:02d}-aff{a['year']}-{key}"; a["claims"][key] = cid
            claim(cid, ac, f"{label} ({a['year']} affidavit)", val, [a["source"]], "Single-source reported", f"{a['year']}-01-01",
                  note="ADR/MyNeta summary of a self-declared affidavit; the 2022 original ECI affidavit has since been retrieved and compared; 2012 and 2017 originals are not on the ECI portal.")
# ---------------- Statewide directory (all 40 Assembly member pages) + Council of Ministers ----------------
DIR = json.load(open(A / "assembly/directory_40.json", encoding="utf8"))
src("SRC-GLA-DIR", title="Goa Legislative Assembly: M.L.A's directory (mlas.php) - 40 members", publisher="Goa Legislative Assembly", url="https://goavidhansabha.gov.in/mlas.php",
    tier=1, category="Primary official", retrieved=DIR["retrieved"], published=None, content_hash=DIR["directory_sha256"], archive="archive/assembly/mlas_directory.html",
    method="HTTP fetch + link extraction (40 distinct member pages, constituency numbers 1-40)", locator="Member listing", reliability="Official legislature directory",
    reuse="Public government website; link, do not mirror", verified_on="2026-12-22")
cm_bytes = (A / "assembly/council_of_ministers.html").read_bytes()
src("SRC-GLA-COM", title="Goa Legislative Assembly: Council of Ministers (notification dated 08-Nov-2026 as stated on page)", publisher="Goa Legislative Assembly / Government of Goa",
    url="https://goavidhansabha.gov.in/council-of-ministers.php", tier=1, category="Primary official", retrieved=mt(A / "assembly/council_of_ministers.html"), published="2026-11-08",
    content_hash=hashlib.sha256(cm_bytes).hexdigest(), archive="archive/assembly/council_of_ministers.html", method="HTTP fetch + text parse", locator="Council of Ministers table",
    reliability="Official listing of ministers, parties and portfolios", reuse="Public government website; link, do not mirror", verified_on="2026-12-22")
cm_t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[\s\S]*?</\1>", "", cm_bytes.decode("utf8", "ignore")))).replace("&amp;", "&")
cm_t = cm_t[cm_t.find("looked after by the Chief Minister"):]
COUNCIL = []
for m in re.finditer(r"((?:Shri|Smt|Dr)\. [A-Za-z .]+?) ([A-Z][A-Za-z]+) (Bharatiya Janata Party|Maharashtrawadi Gomantak Party|Indian National Congress|Independent|Goa Forward Party) Portfolio: (.+?)(?= (?:Shri|Smt|Dr)\. [A-Z]| (?:&#8593;|\u2191)? ?Quick Links)", cm_t):
    COUNCIL.append(dict(name=m.group(1).replace("Chief Minister ", "").strip(), ac=m.group(2), party=m.group(3), portfolios_text=m.group(4).strip()))
assert len(COUNCIL) == 12, len(COUNCIL)
by_ac = {c["ac_no"]: c for c in CONSTS}
DIRECTORY = []
for r in DIR["members"]:
    if r["ac_no"] in EXCLUDED_AC: continue
    sid = f"SRC-GLA-{r['mem_id']}"
    if sid not in SOURCES:
        src(sid, title=f"Member detail: {r['name']} ({r['ac']}, mem_id {r['mem_id']})", publisher="Goa Legislative Assembly", url=r["url"], tier=1, category="Primary official",
            retrieved=DIR["retrieved"], published=None, content_hash=r["sha256"], archive=f"archive/assembly/member_{r['mem_id']}.html", method="HTTP fetch + HTML text extraction",
            reliability="Official legislature record", reuse="Public government website; link, do not mirror", verified_on="2026-12-22")
    co = next((x for x in COUNCIL if x["name"] == r["name"]), None)
    d = dict(ac_no=r["ac_no"], ac=r["ac"], mla=r["name"], mem_id=r["mem_id"], recv=r["recv"], won=r["won"], polled=r["polled"], office=r["office8"], notice=r["notice"],
             council=co, profiled=r["ac_no"] in by_ac, source=sid)
    cid = f"CLM-{r['ac_no']:02d}-dir"
    if not d["profiled"]:
        claim(f"{cid}-mla", r["ac_no"], "MLA", r["name"], [sid], "Primary-source verified", desc="MLA per Assembly member page")
        claim(f"{cid}-margin", r["ac_no"], "Victory margin (2022, Assembly page)", r["won"], [sid], "Single-source reported", "2022-03-10",
              note="Stated on the Assembly member page; ECI Form 20 / Detailed Results not yet cross-checked for this constituency.")
    if r["notice"]:
        claim(f"{cid}-notice", r["ac_no"], "Assembly notice on member page", r["notice"], [sid], "Primary-source verified", desc="Notice published on the member's Assembly page; resulting seat status not yet researched")
        d["notice_claim"] = f"{cid}-notice"
    if co:
        claim(f"{cid}-council", r["ac_no"], "Council of Ministers entry (party, portfolios)", f"{co['party']}; Portfolio: {co['portfolios_text']}", ["SRC-GLA-COM"], "Primary-source verified", "2026-11-08")
        d["council_claim"] = f"{cid}-council"
    d["mla_claim"] = f"{cid}-mla" if not d["profiled"] else by_ac[r["ac_no"]]["facts"][1]["claim_id"]
    DIRECTORY.append(d)
# ---- Timeline events: office changes in the 8th Assembly, parsed from each member's Assembly page ("Constitutional Office held") ----
import datetime as _dt
def _d(x): return _dt.datetime.strptime(x.strip(), "%d %b %Y").strftime("%Y-%m-%d")
EVENTS = []
for r in DIR["members"]:
    if r["ac_no"] in EXCLUDED_AC: continue
    raw = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[\s\S]*?</\1>", "", (A / f"assembly/member_{r['mem_id']}.html").read_text(encoding="utf8", errors="ignore"))))
    seg = raw[raw.find("Constitutional Office held"):] if "Constitutional Office held" in raw else ""
    seg = re.split(r"Committee Memberships|Bills Associated|Resolutions associated|Calling Attention associated", seg)[0]
    cur = None
    for tok in re.finditer(r"(Eighth|Seventh|Sixth|Fifth|Fourth|Third|Second|First) Legislative Assembly[^()]*?\d{4}|((?:Chief Minister|Cabinet Minister|Deputy Speaker|Pro Term Speaker|Speaker|Leader of Opposition)) \(([^)]+)\)", seg):
        if tok.group(1): cur = tok.group(1); continue
        if cur != "Eighth": continue
        role, span = tok.group(2), tok.group(3)
        m1 = re.match(r"Since (\d+ \w+ \d{4})$", span); m2 = re.match(r"(\d+ \w+ \d{4}) to (\d+ \w+ \d{4})$", span)
        sid = f"SRC-GLA-{r['mem_id']}"
        if m1: EVENTS.append(dict(date=_d(m1.group(1)), ac_no=r["ac_no"], who=r["name"], text=f"{role} (started)", role=role, kind="start", source=sid))
        elif m2:
            EVENTS.append(dict(date=_d(m2.group(1)), ac_no=r["ac_no"], who=r["name"], text=f"{role} (started)", role=role, kind="start", source=sid))
            EVENTS.append(dict(date=_d(m2.group(2)), ac_no=r["ac_no"], who=r["name"], text=f"{role} (ended)", role=role, kind="end", source=sid))
EVENTS.sort(key=lambda e: (e["date"], e["ac_no"]))
for k, e in enumerate(EVENTS):
    e["claim_id"] = f"CLM-EVT-{k+1:03d}"
    claim(e["claim_id"], 0, "Office held in the 8th Assembly", f"{e['who']}: {e['text']} on {e['date']}", [e["source"]], "Primary-source verified", e["date"], desc="Constitutional office entry on the member's Assembly page")
    CLAIMS[-1]["entity_id"] = "GOA"
# ---- Legislative questions (eAssembly public archive harvest) ----
LEG = {}
OWNERS = {249: 16, 242: 3, 17: 17}   # eAssembly OwnerId -> constituency number (verified below against the tabling text)
for oid, ac in OWNERS.items():
    fp = A / f"eassembly/laq_owner_{oid}.json"
    if not fp.exists(): continue
    raw = json.load(open(fp, encoding="utf8")); items = raw["items"]
    _alias = {16: ("maem", "mayem"), 3: ("bicholim",), 17: ("sanquelim", "sankhali", "sanquelim")}[ac]
    _txt = lambda i: re.sub(r"<[^>]+>", " ", ((i["detail"] or {}).get("QuestionText") or "")).lower()
    named = [i for i in items if any(w in _txt(i) for w in _alias)]
    bad = [i for i in items if i not in named]
    sid = f"SRC-EAS-LAQ-{oid}"
    src(sid, title=f"eAssembly archive search: Legislative Assembly Questions tabled by owner {oid} (8th Assembly)", publisher="Goa Legislative Assembly (eAssembly public archive)",
        url="https://eassemblygoa.gov.in/#/publicSearchArchives", tier=1, category="Primary official", retrieved=raw["retrieved"], published=None,
        content_hash=sha(fp), archive=f"archive/eassembly/laq_owner_{oid}.json", method="Public search API (WS_SearchArchives + WS_PublicGetApplicationDetail), harvested politely",
        locator=f"OwnerId={oid}, AssemblyId=3", reliability=f"Official archive. Owner-to-MLA mapping rests on the archive's OwnerId; as a plausibility check, {len(named)} of {len(items)} question texts name the constituency (most questions do not, so this is a weak check).", reuse="Public government record; link to archive", verified_on="2026-12-22")
    yr, typ, secs = {}, {1: 0, 2: 0}, {}
    for i in items:
        y = (i["inward"] or "")[:4] or "unknown"; yr[y] = yr.get(y, 0) + 1; typ[i["summary"]["QuestionType"]] = typ.get(i["summary"]["QuestionType"], 0) + 1
        secs[i["summary"]["SessionId"]] = secs.get(i["summary"]["SessionId"], 0) + 1
    recent = sorted(items, key=lambda i: i["inward"] or "", reverse=True)[:12]
    LEG[ac] = dict(owner=oid, total=len(items), starred=typ.get(1, 0), unstarred=typ.get(2, 0), by_year=dict(sorted(yr.items())), source=sid, constituency_named=len(named),
        recent=[dict(no=i["summary"]["QuestionNo"], title=(i["summary"]["Title"] or "").strip().title(), submitted=(i["inward"] or "")[:10], starred=i["summary"]["QuestionType"] == 1, app_id=i["application_id"],
                     text=re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", (i["detail"] or {}).get("QuestionText") or "")).replace("&nbsp;", " ").strip()[:420],
                     answer_pdf=((i["detail"] or {}).get("AnswerUpload") or [{}])[0].get("fileName")) for i in recent])
    claim(f"CLM-{ac:02d}-laq-total", ac, "Legislative questions tabled, 8th Assembly (archive search)", len(items), [sid], "Primary-source verified", desc="Count of LAQ records with this member as owner in AssemblyId=3",
          note="Count of records returned by the Assembly's public archive search; the archive may omit withdrawn or unlisted items.")
    claim(f"CLM-{ac:02d}-laq-starred", ac, "Starred questions tabled (8th Assembly)", typ.get(1, 0), [sid], "Primary-source verified")
    claim(f"CLM-{ac:02d}-laq-unstarred", ac, "Unstarred questions tabled (8th Assembly)", typ.get(2, 0), [sid], "Primary-source verified")
    LEG[ac]["claims"] = dict(total=f"CLM-{ac:02d}-laq-total", starred=f"CLM-{ac:02d}-laq-starred", unstarred=f"CLM-{ac:02d}-laq-unstarred")
# ---- Projects & PRS activity (news and PRS pages archived under archive/news) ----
NEWS = {  # file: (source id, headline, publisher, url, published)
 "hotmix.html": ("SRC-NEWS-HOTMIX", "Hot mixing road works launched in Bicholim", "The Goan", "https://www.thegoan.net/goa-news/hot-mixing-road-works-launched-in-bicholim/146163.html", "2026-04-06"),
 "dports.html": ("SRC-NEWS-ADVALPAL", "Rs 10 crore mega sports ground to come up at Latambarcem under Khelo India: Shetye", "The Goan", "https://new.thegoan.net/sports/10-crore-mega-dports-ground-to-come-up-at-latambarase-under-khelo-india-shetye/148787.html", "2026-05-27"),
 "cmpraise.html": ("SRC-NEWS-BICHBDAY", "CM praises Bicholim MLA as a leader in development", "The Goan", "https://www.thegoan.net/goa-news/cm-praises-bicholim-mla-as-a-leader-in-development/133625.html", "2025-07-23"),
 "fort.html": ("SRC-NEWS-SQFORT", "Sanquelim fort to emerge as cultural, tourism hub: CM", "The Goan", "https://www.thegoan.net/goa-news/sanquelim-fort-to-emerge-as-cultural-tourism-hub-cm/149156.html", "2026-06-04"),
 "roadsq.html": ("SRC-NEWS-SQROAD", "CM reviews road widening work in Sanquelim", "The Goan", "https://www.thegoan.net/goa-news/cm-reviews-road-widening-work-in-sanquelim/149709.html", "2026-06-16"),
 "fourlane.html": ("SRC-NEWS-SQMASTER", "Four-lane roads in Sanquelim master plan, says Sawant", "The Goan", "https://thegoan.net/goa-news/fourlane-roads-in-sanquelim-master-plan-says-sawant/129001.html", "2025-04-16"),
 "mayemlake.html": ("SRC-NEWS-MAYEMLAKE", "Mayem Lake gets tourism booster; new kayaking facility inaugurated", "The Goan", "https://www.thegoan.net/goa-news/mayem-lake-gets-tourism-booster-new-kayaking-facility-inaugurated/149694.html", "2026-06-16"),
 "mayem_ore22.html": ("SRC-NEWS-ORE22", "Mayem BJP MLA Premendra Shet backs panchayat resolution against ore transportation", "Prudent Media", "https://www.prudentmedia.in/politics/mayem-bjp-mla-premendra-shet-backs-panchayat-resolution-against-ore-transportation/20968.html", "2022-03-19"),
 "mayem_vedanta.html": ("SRC-NEWS-VISL", "Maem MLA stops mining transportation at Pilgao-Sarmanas over agricultural damage", "Prudent Media", "https://prudentmedia.in/politics/maem-mla-stops-mining-transportation-at-pilgaosarmanas-over-agricultural-damage/37874.html", "2026-08-22"),
 "bic_fpj.html": ("SRC-NEWS-GRIEV23", "Goa: Sanitation, water, power issues raised in Bicholim", "Free Press Journal (The Goan Network)", "https://www.freepressjournal.in/goa/goa-sanitation-water-power-issues-raised-in-bicholim", "2023-03-18"),
 "bic_delim.html": ("SRC-NEWS-DELIM", "Residents oppose delimitation changes ahead of Bicholim municipal polls", "Goemkarponn", "https://goemkarponn.com/residents-oppose-delimitation-changes-ahead-of-bicholim-municipal-polls", "2026-04-06"),
 "sq_mining.html": ("SRC-NEWS-SQMINING", "Mining restart, need of the hour for unemployed Sanquelim locals", "O Heraldo (Herald Goa)", "https://www.heraldgoa.in/goa/mining-restart-need-of-the-hour-for-unemployed-sanquelim-locals/420598", "2022-01-29"),
 "tailoring.html": ("SRC-NEWS-MAYEMSKILL", "Tailoring, computer training centres open at Mayem", "The Goan", "https://www.thegoan.net/goa-news/tailoring-computer-training-centres-open-at-mayem/138499.html", "2025-11-04"),
}
for fn, (sid, head, pub, url, pdate) in NEWS.items():
    fp = A / "news" / fn
    src(sid, title=head, publisher=pub, url=url, tier=3, category="Credible media", retrieved=mt(fp), published=pdate, content_hash=sha(fp), archive=f"archive/news/{fn}",
        method="HTTP fetch; article text read from archived HTML", locator="Article body", reliability="Single news outlet report; statements are attributed to speakers in the article. Page header dates on this site can differ from the publication date, so the article's own 'Published' stamp is used.",
        reuse="Headline and link only; article text not republished", verified_on="2026-12-22")
for key, name, fn in (("SHETYE", "Chandrakant Shetye", "prs_chandrakant-shetye.html"), ("SAWANT", "Pramod Sawant", "prs_sawant.html")):
    fp = A / "news" / fn
    src(f"SRC-PRS-{key}", title=f"PRS Legislative Research MLA Track: {name} (data 10-03-2022 to 02-09-2026)", publisher="PRS Legislative Research", url=f"https://prsindia.org/mlatrack/{'chandrakant-shetye' if key == 'SHETYE' else 'pramod-sawant-1'}",
        tier=2, category="Independent research institution", retrieved=mt(fp), published="2026-09-02", content_hash=sha(fp), archive=f"archive/news/{fn}", method="HTTP fetch of public page",
        locator="Legislative Assembly Activity panel", reliability="Independent non-profit; counting rules and cut-off date differ from the Assembly archive, so figures may not match exactly.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-03-prs-attendance", 3, "Assembly attendance, 2022 to 2 Sep 2026 (PRS MLA Track)", "97.9%", ["SRC-PRS-SHETYE"], "Single-source reported", desc="PRS-reported attendance of the MLA", note="Reported by PRS; not independently recomputed from the attendance register.")
claim("CLM-03-prs-questions", 3, "Questions asked, 2022 to 2 Sep 2026 (PRS MLA Track)", 796, ["SRC-PRS-SHETYE", "SRC-EAS-LAQ-242"], "Conflicting evidence", desc="PRS count of questions",
      alternatives=[dict(value=796, label="PRS MLA Track, data to 2 Sep 2026", sources=["SRC-PRS-SHETYE"]), dict(value=LEG.get(3, {}).get("total"), label="Assembly eAssembly archive search (owner 242), harvested Dec 2026, includes later sessions", sources=["SRC-EAS-LAQ-242"])],
      note="The two counts use different cut-off dates and counting rules; the difference is not treated as an error by either source.")
claim("CLM-17-prs-note", 17, "Legislative activity metrics for Chief Minister (PRS)", "Not reported: ministers do not sign the attendance register, ask questions or introduce private member bills", ["SRC-PRS-SAWANT"], "Single-source reported")

# ---- PRS page for Maem (slug found via PRS state listing) ----
_fp = A / "news" / "prs_shet.html"
src("SRC-PRS-SHET", title="PRS Legislative Research MLA Track: Premendra Vishnu Shet (data 10-03-2022 to 02-09-2026)", publisher="PRS Legislative Research", url="https://prsindia.org/mlatrack/premendra-vishnu-shet",
    tier=2, category="Independent research institution", retrieved=mt(_fp), published="2026-09-02", content_hash=sha(_fp), archive="archive/news/prs_shet.html", method="HTTP fetch of public page",
    locator="Legislative Assembly Activity panel", reliability="Independent non-profit; counting rules and cut-off date differ from the Assembly archive, so figures may not match exactly.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-16-prs-attendance", 16, "Assembly attendance, 2022 to 2 Sep 2026 (PRS MLA Track)", "100%", ["SRC-PRS-SHET"], "Single-source reported", desc="PRS-reported attendance of the MLA", note="Reported by PRS; not independently recomputed from the attendance register.")
claim("CLM-16-prs-questions", 16, "Questions asked, 2022 to 2 Sep 2026 (PRS MLA Track)", 622, ["SRC-PRS-SHET", "SRC-EAS-LAQ-249"], "Conflicting evidence", desc="PRS count of questions",
      alternatives=[dict(value=622, label="PRS MLA Track, data to 2 Sep 2026", sources=["SRC-PRS-SHET"]), dict(value=LEG.get(16, {}).get("total"), label="Assembly eAssembly archive search (owner 249), harvested Dec 2026, includes later sessions", sources=["SRC-EAS-LAQ-249"])],
      note="Different cut-off dates and counting rules; the small gap is not treated as an error by either source.")

# ---- Public issues as reported in the news (each from one report; paraphrased, not quoted at length) ----
ISSUES = [
 dict(ac=16, id="ore", title="Ore trucks on village roads", date="2022-03-19", src="SRC-NEWS-ORE22", theme="Mining & transport",
      summary="Mayem panchayat passed a resolution against ore being transported on village roads. The newly elected MLA said he stood with the villagers and asked the government to repair roads and the water pipeline first.",
      mla="Publicly backed the villagers' resolution (as reported)."),
 dict(ac=16, id="visl", title="Mineral transport dust and soil damaging farmland", date="2026-08-22", src="SRC-NEWS-VISL", theme="Mining & transport",
      summary="Farmers and plantation owners at Pilgao-Sarmanas complained that dust and soil from mineral transport washed into fields during rain, damaging crops. The MLA halted the company's transport there, per the report.",
      mla="Halted the transport at the site (as reported); the report does not say whether it later resumed."),
 dict(ac=16, id="griev23", title="Sanitation, water, power and service complaints at a grievance meeting", date="2023-03-18", src="SRC-NEWS-GRIEV23", theme="Civic services",
      summary="At the 'Prashasan Tumchya Dari' meeting in Bicholim, people from Bicholim, Mayem and Sankhali raised problems with sanitation, water, power, government facilities and staff service. Both local MLAs attended and spoke.",
      mla="Attended and spoke (as reported); the report does not list follow-up actions."),
 dict(ac=3, id="griev23", title="Sanitation, water, power and service complaints at a grievance meeting", date="2023-03-18", src="SRC-NEWS-GRIEV23", theme="Civic services",
      summary="At the 'Prashasan Tumchya Dari' meeting in Bicholim, people from Bicholim, Mayem and Sankhali raised problems with sanitation, water, power, government facilities and staff service. Both local MLAs attended and spoke.",
      mla="Attended and spoke (as reported); the report does not list follow-up actions."),
 dict(ac=3, id="delim", title="Objection to ward delimitation and voter-list changes (Varchawada, Borde)", date="2026-04-06", src="SRC-NEWS-DELIM", theme="Local governance",
      summary="Residents said the new delimitation and voter-list changes ahead of the Bicholim municipal polls were unfair and could affect voting rights, and asked for a review. The MLA replied that election authorities carry out delimitation under the rules and that he did not interfere.",
      mla="Responded that the process is run by election authorities (as reported). This is his stated position, not a finding."),
 dict(ac=17, id="mining", title="Livelihoods lost after the mining closure (Pale, Surla and nearby)", date="2022-01-29", src="SRC-NEWS-SQMINING", theme="Mining & jobs",
      summary="Before the 2022 election, a report said the main open issue in Sanquelim was mining: many people in Pale, Surla and nearby areas lost work after mining stopped and were asking for it to restart, including through a mining corporation.",
      mla="Not stated in the report. Published before the 2022 term began, so it describes the situation at election time, not the MLA's later actions."),
]
for it in ISSUES:
    cid = f"CLM-{it['ac']:02d}-issue-{it['id']}"; it["claim_id"] = cid
    claim(cid, it["ac"], "Public issue reported: " + it["title"], it["summary"], [it["src"]], "Single-source reported", it["date"], desc="Public issue as described in one news report",
          note="One news report. It records what residents or officials said, not an independently verified fact. " + it["mla"])
for c in CONSTS: c["issues"] = [i for i in ISSUES if i["ac"] == c["ac_no"]]

# ---- Government answers to questions asked by the MLAs (sample of 10 answer PDFs from the Assembly's public archive) ----
# Summaries are written from the answer text (the solar answer is a scan, read from page images). The answers are the Government's own statements, not independently checked.
ANSWERS = [
 dict(ac=16, key="shet_2022-12-28_002A", no="Starred 002A", subject="Resumption of mining activities in Goa", answered="2023-01-18", by="Pramod Sawant, Minister for Mines & Geology",
      points=["The Government said it is keen on resuming mining and has begun auctioning mining blocks under the central auction rules.", "The first auction (notice issued 30 Sep 2022) finished on 21 Dec 2022: 4 blocks sold, to Vedanta Ltd (Bicholim block, 63.55% premium), Salgaocar Shipping (99.25%), Rajaram Bandekar (Shirigao) Mines (111.28%) and Fomento Resources (86.40%).", "Mining starts only after the winning bidder gets statutory approvals; no date was given.", "The tender requires winners to give preference in jobs to local residents, subject to availability and suitability."],
      excerpt="The Department has successfully completed the auction of 04 Mining Blocks", page="1"),
 dict(ac=16, key="shet_2024-01-07_168", no="Unstarred 168", subject="Re-construction of the primary school at Ona, Mayem constituency", answered="2024-02-05", by="Pramod Sawant, Minister for Education",
      points=["A revised drawing for rebuilding the Government Primary School at Ona (Maulinguem) has been prepared.", "The estimate was still being prepared through the PWD at the time.", "Promised timeline: 360 days after the work order is issued."],
      excerpt="Estimate is under preparation through Public Works Department", page="1"),
 dict(ac=16, key="shet_2025-02-28_116", no="Unstarred 116", subject="Aided schools governed by administrators", answered="2025-03-24", by="Pramod Sawant, Minister for Education",
      points=["Three aided schools in Goa were run by government-appointed authorised officers: Rauji Rane Memorial High School (Maulinguem, Bicholim) since June 2009; Shri Ganesh Vidyalaya (Harvale, Sankhali) since May 2016; St. Thomas Boys High School (Aldona) since May 2023.", "Reason given: conflict between factions of the management.", "Government said action will follow the rules, and that rules to derecognise schools already exist."],
      excerpt="There are 03 Schools wherein authorized officers have been appointed.", page="1"),
 dict(ac=16, key="shet_2025-07-11_009C", no="Starred 009C", subject="Stray cattle menace on public roads", answered="2025-08-06", by="Nilkanth Halarnkar, Minister for Animal Husbandry & Veterinary Services",
      points=["Government said managing stray cattle is the job of municipal councils (in towns) and panchayats (in villages), and that it funds impounding through a state scheme.", "Under that scheme 8,944 cattle were impounded, and ₹21,62,50,135 was released as grant-in-aid in 2024-25.", "Asked whether it has a policy to build cattle farms, the Government answered: No."],
      excerpt="8,944 cattle were impounded", page="1"),
 dict(ac=16, key="shet_2026-02-14_080", no="Unstarred 080", subject="Replacement of old and corroded water pipelines", answered="2026-03-12", by="Subhash Phal Dessai, Minister for Drinking Water",
      points=["The reply gives taluka-wise pipeline burst and leakage figures for 2024-25, and the replacement work orders, only in two annexures.", "The archived PDF does not include those annexures, so no figures are shown here."],
      excerpt="Details are enclosed as per Annexure II.", page="1"),
 dict(ac=3, key="shetye_2022-06-15_016A", no="Starred 016A", subject="Condition of government primary school buildings", answered="2022-07-11", by="Pramod Sawant, Minister for Education",
      points=["Government agreed three school buildings (Sal, Mulgao, Vadaval) were in poor condition.", "Punarvasan school, Sal: repair started, to finish within 120 days after formalities.", "Manasbaag school, Mulgao: work completed and handed over in January 2020, now functioning.", "Naik Wada school, Vadaval: described as a closed school."],
      excerpt="Government Primary School, Naik Wada at Vadaval. Closed School.", page="1"),
 dict(ac=3, key="shetye_2023-06-27_010C", no="Starred 010C", subject="Contractual labourers in the Forest Department", answered="2023-07-27", by="Vishwajit Rane, Minister for Forests",
      points=["Daily-wage workers are engaged for seasonal forestry work, for no more than 240 days in a calendar year.", "The Government confirmed it had received representations from daily wagers asking for temporary status.", "A proposal to regularise them or give them priority in permanent recruitment was moved and is under examination."],
      excerpt="A proposal in this regard is moved and the same is under examination.", page="1"),
 dict(ac=3, key="shetye_2024-01-12_065", no="Unstarred 065", subject="ESI hospital at Mulgao, Bicholim", answered="2024-02-09", by="Atanasio Monserrate, Minister for Labour & Employment",
      points=["The Employees' State Insurance Corporation (a central body) will build a 150-bed model hospital at Mulgao.", "About 20,235 sq. m of land has been acquired, and the sale deed is signed; ESIC has asked the Goa Housing Board to hand over possession.", "ESIC paid ₹14,16,45,000 to the Goa Housing Board for the land in 2023-24. There is no state budget allocation for building it."],
      excerpt="Sale Deed of the proposed land has been executed.", page="1"),
 dict(ac=3, key="shetye_2025-01-10_054", no="Unstarred 054", subject="Solar electricity generation", answered="2025-02-07", by="Ramkrishna Dhavlikar, Minister for New & Renewable Energy",
      points=["State-wide (not specific to Bicholim): 50% state subsidy for rooftop solar; a tender for 30 MW of rooftop solar on 383 government buildings was awarded.", "Feasibility approvals of 35 MW of ground-mounted solar on farmland under PM-KUSUM; 336 MW identified on irrigation canals, with an MoU with IOCL.", "SJVN studied floating solar on 4 dams (Amthane 7.23 MW, Anjune 27.6, Chapoli 27.6, Salaulim 134.8; 197.23 MW in all), and an expression of interest was invited for 100 MW of vertical-axis wind power.", "The taluka-wise list of beneficiaries is in Annexure B, which is not in the archived PDF."],
      excerpt="The tender for the installation of 30MW rooftop solar power plant on 383 numbers of Government Buildings has been awarded.", page="1", scan=True),
 dict(ac=3, key="shetye_2025-12-23_008A", no="Starred 008A", subject="Road works in Bicholim constituency", answered="2026-01-14", by="Digambar Kamat, Minister for Public Works",
      points=["Asked whether many Bicholim roads are in poor condition, the Government said most roads are in traffic-worthy condition, and that potholes are being fixed under routine maintenance.", "The list of works of the last five years (road, cost, dates) is in Annexure A, which is not in the archived PDF.", "The archived reply text does not answer the parts on percentage progress or action against contractors."],
      excerpt="Most of the roads are in traffic worthy condition", page="1"),
]
import json as _j
_idx = {x["file"][:-4]: x for x in _j.load(open(A / "eassembly/answers/index.json", encoding="utf8"))}
for an in ANSWERS:
    fp = A / "eassembly/answers" / (an["key"] + ".pdf"); sid = "SRC-EAS-ANS-" + an["key"].upper().replace("_", "-"); an["src"] = sid
    src(sid, title=f"Assembly question {an['no']}: {an['subject']} (answer PDF)", publisher="Goa Legislative Assembly (eAssembly public archive)", url="https://eassemblygoa.gov.in/", tier=1, category="Primary official",
        retrieved=mt(fp), published=an["answered"], content_hash=sha(fp), archive=f"archive/eassembly/answers/{an['key']}.pdf", method="Public archive download of the answer file (one of a 10-file sample)",
        locator="Question and answer table", reliability="The Government's own written reply. It is the Government's statement, not an independently checked fact." + (" The file is a scan and was read from page images." if an.get("scan") else ""),
        reuse="Public record", verified_on="2026-12-22")
    an["claim_id"] = f"CLM-{an['ac']:02d}-ans-{an['key'].split('_')[-1].lower()}"
    claim(an["claim_id"], an["ac"], f"Government answer to {an['no']} LAQ: {an['subject']}", " ".join(an["points"][:2]), [sid], "Single-source reported", an["answered"], desc="Summary of the Government's written reply to an MLA's question",
          note="Summary written from the answer PDF. It is the Government's own statement.")
    CLAIMS[-1].update(origin="ai", excerpt=an["excerpt"], page=an["page"], excerpt_source=sid)
for c in CONSTS: c["answers"] = [x for x in ANSWERS if x["ac"] == c["ac_no"]]
PROJECTS = [
 dict(ac=3, id="hotmix", name="Hot-mix asphalt road works, Koteshwar to Bicholim bus stand", cat="Roads", status="Work inaugurated (reported 6 Apr 2026); completion not verified", cost="about ₹80 lakh (1 km stretch, per officials quoted)", role="MLA inaugurated the works (as reported)", src="SRC-NEWS-HOTMIX", date="2026-04-06", note="MLA is quoted saying most municipal road projects are tendered and delays stem from pending NOCs and technical issues."),
 dict(ac=3, id="advalpal", name="Advalpal sports complex (Goa Sports Department)", cat="Sports", status="Completed and inaugurated (reported 27 May 2026); about ₹2 crore more planned for electrical works", cost="nearly ₹4 crore (per report)", role="MLA inaugurated the facility (as reported)", src="SRC-NEWS-ADVALPAL", date="2026-05-27", note="Implemented by the Goa Sports Department."),
 dict(ac=3, id="latambarcem", name="Sports ground at Latambarcem under Khelo India", cat="Sports", status="Announced only (27 May 2026); no work order seen", cost="₹10 crore (announced)", role="Announced by MLA", src="SRC-NEWS-ADVALPAL", date="2026-05-27", note="An announcement is not evidence of sanction or progress."),
 dict(ac=17, id="sqfort", name="Sanquelim Fort restoration", cat="Heritage / tourism", status="Restoration completed and inaugurated by the Chief Minister (reported 4 Jun 2026)", cost="₹3.25 crore (Dept of Archaeology, per report)", role="Inaugurated by the CM, who is the constituency's MLA", src="SRC-NEWS-SQFORT", date="2026-06-04", note="Plans for a cultural hub and a renaming were announced; these are announcements."),
 dict(ac=17, id="sqroad", name="Four-lane concrete road, Supachipud-Harvalem to Sanquelim Hospital Junction (Sanquelim Master Plan)", cat="Roads", status="Ongoing: CM said about 80% complete (reported 16 Jun 2026)", cost="about ₹31 crore for about 3 km (per CM)", role="Reviewed by the CM on site", src="SRC-NEWS-SQROAD", date="2026-06-16", note="Includes an integrated utility duct; sewerage pipeline work in town was also described as under way."),
 dict(ac=17, id="sqmaster", name="Sanquelim road widening under the Master Plan (bus stand to Shivaji statue first)", cat="Roads", status="Work launched (reported 16 Apr 2025); about two years was the stated timeline", cost="not stated", role="Launched by the CM", src="SRC-NEWS-SQMASTER", date="2025-04-16", note="Earlier stage of the same road programme as the item above; the reports do not say whether they are the same contract."),
 dict(ac=16, id="mayemlake", name="Kayaking facility, Mayem Lake tourism complex (GTDC)", cat="Tourism", status="Facility inaugurated (reported 16 Jun 2026)", cost="not stated", role="MLA attended and spoke; inaugurated by GTDC chair and a Rajya Sabha MP's presence (as reported)", src="SRC-NEWS-MAYEMLAKE", date="2026-06-16", note="Implemented by the GTDC. The MLA is quoted saying continuous efforts have been made on the lake since he took office; that is his statement, not a verified role."),
 dict(ac=16, id="mayemskill", name="Tailoring training centre and relocated computer training centre, Mayem", cat="Skills", status="Inaugurated (reported 4 Nov 2025)", cost="not stated", role="MLA inaugurated; set up by Vedanta Sesa Goa under its CSR (private-sector funding)", src="SRC-NEWS-MAYEMSKILL", date="2025-11-04", note="A corporate programme, not a government project."),
]
for pr in PROJECTS:
    pr["claim_id"] = f"CLM-{pr['ac']:02d}-proj-{pr['id']}"
    claim(pr["claim_id"], pr["ac"], "Project: " + pr["name"], f"{pr['status']}. Cost: {pr['cost']}. Role: {pr['role']}.", [pr["src"]], "Single-source reported", pr["date"], note=pr["note"], desc="Project record from a single news report")
for c in CONSTS: c["projects"] = [p for p in PROJECTS if p["ac"] == c["ac_no"]]
# ---- Original ECI affidavits (portal PDFs). Figures below were READ FROM THE PAGE IMAGES by an AI model (Claude), so they are
# labelled AI-read / single-source until a person checks them; names, PANs, phone numbers, e-mails and property locations are deliberately omitted. ----
def _inr(n): return "₹{:,}".format(n)
ECI_FILES = {3: ("SRC-ECI-AFF-SHETYE", "shetye_2022_a2749.pdf", "Dr. Chandrakant Shetye: Form 26 affidavit, 2022 (portal id 2749; uploaded 27 Jan 2022)"),
             16: ("SRC-ECI-AFF-SHET", "shet_2022_a3815.pdf", "Premendra Vishnu Shet: Form 26 affidavit, 2022 (portal id 3815, uploaded 28 Jan 2022; a second accepted upload, id 3805, is also archived and not yet compared line by line)"),
             17: ("SRC-ECI-AFF-SAWANT", "sawant_2022_a2523.pdf", "Dr. Pramod Sawant: Form 26 affidavit, 2022 (portal id 2523; uploaded 27 Jan 2022)")}
ITR = lambda d: "; ".join(f"{k}: {_inr(v)}" for k, v in d)
ECI_READ = {
 3: [("Income-tax returns, last 5 years, self", ITR([("2020-21", 40538250), ("2019-20", 30155850), ("2018-19", 37247940), ("2017-18", 28325020), ("2016-17", 27184640)]), 2, "Table (4): Dr. Chandrakant Shetye, total income shown in ITR", ("itr", "self"), None, None),
     ("Income-tax returns, last 5 years, spouse", ITR([("2020-21", 40538250), ("2019-20", 30155850), ("2018-19", 37247940), ("2017-18", 28325020), ("2016-17", 27184640)]), 2, "Table (4): spouse row", ("itr", "spouse"), None, "The affidavit states the same figures for the candidate and the spouse in every year; reproduced as written."),
     ("Pending criminal cases declared", "None (alternative (i) 'no pending criminal case'; Table shows Not Applicable)", 3, "(5) Pending criminal cases (ii): NOT APPLICABLE", None, None, None),
     ("Movable assets, gross total, self", _inr(174092927), 23, "(ix) Gross Total value Rs. 17,40,92,927/-", ("movable", "self"), None, None),
     ("Movable assets, gross total, spouse", _inr(54212723), 23, "(ix) Gross Total value ... Rs. 5,42,12,723/-", ("movable", "spouse"), None, None),
     ("Immovable assets, total current market value, self", _inr(150778000), 28, "(vi) Total of current market value of (i) to (v) above: Rs. 15,07,78,000", ("immovable", "self"), None, None),
     ("Immovable assets, total current market value, spouse", _inr(203248350), 28, "(vi) ... Rs. 20,32,48,350", ("immovable", "spouse"), None, None),
     ("Liabilities, grand total, self", _inr(10139363), 28, "Grand total of liabilities: Rs. 1,01,39,363/-", ("liabilities", "self"), None, None),
     ("Liabilities, grand total, spouse", _inr(24216227), 28, "Grand total of liabilities ... Rs. 2,42,16,227/-", ("liabilities", "spouse"), None, None)],
 16: [("Income-tax returns, last 5 years, self", ITR([("2021-22", 769170), ("2020-21", 873040), ("2019-20", 569010), ("2018-19", 543440), ("2017-18", 462500)]), 2, "Table (4): Self-Premendra Vishnu Shet", ("itr", "self"), None, None),
      ("Income-tax returns, last 5 years, spouse", ITR([("2021-22", 651930), ("2020-21", 497720), ("2019-20", 587404), ("2018-19", 536270), ("2017-18", 424570)]), 2, "Table (4): Spouse row", ("itr", "spouse"), None, None),
      ("Pending criminal cases declared", "None (alternative (i); Table shows Not Applicable)", 2, "Pending criminal cases: I declare that there is no pending criminal case against me", None, None, None),
      ("Movable assets, gross total, self", "₹28,47,724.25", 5, "(ix) Gross Total value Rs 28,47,724.25", ("movable", "self"), None, "Annexure A (page 18) totals self at ₹27,86,724.00 and spouse at ₹1,77,71,585.56 (vs ₹1,78,13,585.56 on page 5). The gaps (₹61,000 and ₹42,000) look like the declared cash-in-hand figures, which Annexure A does not list; this is an inference, not stated in the document."),
      ("Movable assets, gross total, spouse", "₹1,78,13,585.56", 5, "(ix) Gross Total value ... Rs. 1,78,13,585.56", ("movable", "spouse"), None, None),
      ("Immovable assets, total current market value, self", _inr(1450000), 21, "(vi) Total of current market value of (i) to (v) above: Rs. 14,50,000", ("immovable", "self"), None, None),
      ("Immovable assets, total current market value, spouse", _inr(21320000), 21, "(vi) ... Rs. 2,13,20,000.00 (Jointly)", ("immovable", "spouse"), None, "The spouse's agricultural land is declared as jointly held with an approximate value of ₹2,00,00,000 for the joint holding; the total is as written, without apportionment."),
      ("Liabilities, grand total, self", "₹30,63,596.56", 7, "Grand total of liabilities Rs. 3063596.56", ("liabilities", "self"), None, None),
      ("Liabilities, grand total, spouse", "₹1,30,72,537.88", 7, "Grand total of liabilities ... Rs. 13072537.88", ("liabilities", "spouse"), None, None)],
 17: [("Income-tax returns, last 5 years, self", ITR([("2020-21", 635470), ("2019-20", 876010), ("2018-19", 1536850), ("2017-18", 590650), ("2016-17", 549160)]), 2, "Table (v): Self-Dr. Pramod Sawant", ("itr", "self"), None, None),
      ("Income-tax returns, last 5 years, spouse", ITR([("2020-21", 1280840), ("2019-20", 1494470), ("2018-19", 1512140), ("2017-18", 1149500), ("2016-17", 909680)]), 2, "Table (v): Spouse row", ("itr", "spouse"), None, None),
      ("Pending criminal cases declared", "None (alternative (i); Table shows NOT APPLICABLE)", 2, "I declare that there is no pending criminal case against me", None, None, None),
      ("Convictions declared", "None (Table shows NOT APPLICABLE)", 3, "Cases of conviction: Table, all rows NOT APPLICABLE", None, None, None),
      ("Movable assets, gross total, self", _inr(34679728), 5, "(ix) Gross Total value Rs. 3,46,79,728/-", ("movable", "self"), None, None),
      ("Movable assets, gross total, spouse", _inr(15065462), 5, "(ix) Gross Total value ... Rs. 1,50,65,462/-", ("movable", "spouse"), None, None),
      ("Immovable assets, total current market value, self", _inr(42900000), 21, "Annexure B, (vi) Total of current market value of (i) to (v) above: Rs. 4,29,00,000/-", ("immovable", "self"),
         [dict(value="₹3,68,00,000", label="Main affidavit, page 8, item (vi): 'Rs. 3,68,00,000/-'"), dict(value="₹4,29,00,000", label="Annexure B, page 21, item (vi): 'Rs. 4,29,00,000/-' (equals the sum of the annexure line items; ADR/MyNeta uses this figure)")],
         "The affidavit contains two different totals for the candidate's immovable assets. Both are preserved; the difference (₹61,00,000) is not explained in the document, and no inference is drawn."),
      ("Immovable assets, total current market value, spouse", _inr(900000), 21, "Annexure B, (vi): Rs. 9,00,000/-", ("immovable", "spouse"), None, None),
      ("Liabilities, grand total, self", "₹1,45,16,580.67", 9, "Grand total of liabilities Rs. 1,45,16,580.67/-", ("liabilities", "self"), None, None),
      ("Liabilities, grand total, spouse", "₹4,97,427", 9, "Grand total of liabilities Rs. 4,97,427/-", ("liabilities", "spouse"), None, None)],
}
def _num(v): 
    import re as _r
    m = _r.sub(r"[^0-9.]", "", v.split(";")[0] if isinstance(v, str) else str(v)); return int(float(m)) if m and not isinstance(v, str) or (isinstance(v, str) and "20" not in v[:3] and m) else None
for c in CONSTS:
    ac = c["ac_no"]; sid, fn, label = ECI_FILES[ac]; fp = A / "eci_affidavits" / fn
    src(sid, title=f"ECI Candidate Affidavit portal: {label}", publisher="Election Commission of India", url="https://affidavit.eci.gov.in/candidate-affidavit", tier=1, category="Primary official",
        retrieved=mt(fp), published="2022-01-27", content_hash=sha(fp), archive=f"archive/eci_affidavits/{fn}", method="Authorised public download from the ECI affidavit portal (no login or CAPTCHA); figures read from the scanned page images",
        locator="Form 26 (page numbers given per claim)", reliability="Candidate's sworn affidavit as uploaded to ECI (scan). Figures were transcribed by an AI model from page images and cross-checked against the ADR/MyNeta summary; a person has not yet verified them.",
        reuse="Public record", verified_on="2026-12-22")
    mn = c["affidavits"][0] if c["affidavits"] else None
    c["eci_affidavit"] = dict(source=sid, label=label, rows=[])
    for k, (lab, val, page, exc, mpath, alts, note) in enumerate(ECI_READ[ac]):
        cid = f"CLM-{ac:02d}-eciaff-{k+1}"
        agree = None
        if mn and mpath:
            if mpath[0] == "itr":
                mm = mn["itr_income"][mpath[1]]; agree = all(("{:,}".format(v) in val) for v in mm.values())
            else:
                mv = mn[mpath[0]][mpath[1]]; agree = (str(mv) in re.sub(r"[^0-9.]", "", val).split(".")[0]) 
        st = "Conflicting evidence" if alts else "Single-source reported"
        nt = ("Read from the scanned page image. " + ("Matches the ADR/MyNeta summary (which derives from this affidavit). " if agree else ("Does NOT match the ADR/MyNeta summary. " if agree is False else ""))) + (note or "")
        claim(cid, ac, "ECI affidavit 2022: " + lab, val, [sid], st, "2022-01-27", alternatives=([dict(value=a["value"], label=a["label"], sources=[sid]) for a in alts] if alts else None), note=nt.strip())
        CLAIMS[-1].update(origin="ai", excerpt=exc, page=str(page), excerpt_source=sid)
        c["eci_affidavit"]["rows"].append(dict(label=lab, value=val, page=page, claim_id=cid, status=st, agrees_with_myneta=agree, alternatives=alts, note=note))

# ---- Business and corporate interests DECLARED in the 2022 affidavits (public sources only; MCA registry data is behind login/CAPTCHA and is not used).
# Each entry is what the candidate declared. No ownership, control or conflict of interest is inferred from any entry. ----
CORP = {
 3: [dict(kind="Partnership firm", name="Vision Healthcare Holdings", who="Candidate", value=20400000, page=22, ex="Partnership Firms 1) Vision Healthcare Holdings Rs. 2,04,00,000/-", note="Declared under 'any other assets such as value of claims/interest'."),
     dict(kind="Partnership firm", name="Vision Super Speciality Eye Hospital, Kudal", who="Candidate", value=1921097, page=23, ex="4) Vision super Speciality Eye Hospital Kudal Rs. 19,21,097/-", note="Listed in the same declaration as the partnership firm above."),
     dict(kind="Partnership firm", name="Vision Retina Clinic", who="Candidate", value=428949, page=23, ex="5) Vision Retina Clinic Rs. 4,28,949/-", note="Listed in the same declaration as the partnership firm above."),
     dict(kind="Partnership firm", name="Care Imaging Centre", who="Candidate", value=-355974, page=23, ex="3) Care Imaging Cente Rs. -355,974/-", note="Shown as a negative figure in the affidavit."),
     dict(kind="Partnership firm", name="Care CT Scan", who="Candidate", value=-24481, page=23, ex="2) Care CT Scan Rs. -24,481/-", note="Shown as a negative figure in the affidavit."),
     dict(kind="Company", name="Vivid Realty Group", who="Candidate", value=3900000, page=23, ex="6) Vivid Realty Group Rs. 39,00,000/- Company", note="Labelled 'Company' in the affidavit."),
     dict(kind="Company", name="Shetye Vision Hospital Pvt. Ltd.", who="Candidate", value=100000, page=23, ex="7) Shetye Vision Hospital Pvt. Ltd. Rs. 1,00,000/-", note=None),
     dict(kind="Proprietorship (occupation)", name="Vision Multispecialty Hospital & Vision Eye Care", who="Candidate", value=None, page=30, ex="Proprietor of M/s. vision Multi specialty Hospital & Vision EYe Care", note="Declared as part of the candidate's occupation (ophthalmologist)."),
     dict(kind="Proprietorship (occupation)", name="Vision Hospital & Vision Clinic", who="Spouse", value=None, page=30, ex="Proprietor of M/s Vision Hospital & vision clinic", note="Declared as part of the spouse's occupation (anaesthetist).")],
 16: [dict(kind="Proprietorship (business)", name="Shree Sateri Painters", who="Spouse", value=None, page=11, ex="SHREE SATERI PAINTERS (Proprietor- [spouse name omitted])", note="The affidavit gives the spouse's source of income as business and names the spouse as proprietor of this firm. It also lists construction equipment (JCB earth movers, a sewage tanker) in the firm's name and commercial loans taken for the firm."),
      dict(kind="Co-operative society", name="Mayem Gramvikas Multi-Purpose Co-operative Society Ltd.", who="Spouse / firm", value=None, page=24, ex="Mayem Gramvikas Multi Purpose Co-operative Society Limited., Mayem Loan Account", note="Appears in the loan and deposit tables; the affidavit lists a loan account with this society.")],
 17: [dict(kind="Co-operative society (shares)", name="Gomanchal Dairy Farming Co-op. Society", who="Candidate", value=300000, page=16, ex="SHARES Gomanchal Dairy Farming Coop. Society Rs. 3,00,000/-", note="Declared under investments in shares."),
      dict(kind="Shares", name="HDFC Securities", who="Candidate", value=347034, page=16, ex="HDFC Securities Rs. 3,47,034/-", note="Declared under investments in shares."),
      dict(kind="Co-operative bank (shares)", name="Bicholim Urban Co-op. Bank Ltd.", who="Spouse", value=15100, page=16, ex="Bicholim Urban Coop. Bank Ltd. Rs. 15,100/-", note="Declared under investments in shares."),
      dict(kind="Mutual funds", name="Aditya Birla SL Frontline Equity, ICICI Pru Multicap, UTI Regular Savings", who="Spouse", value=650000, page=16, ex="Aditya Birla SL Frontline Equity Fund Rs. 2,60,000/- ICICI Pru. Multicap Fund Rs. 2,60,000/- UTI Regular Savings Fund Rs. 1,30,000/-", note="Three funds, ₹6,50,000 in total.")],
}

SECTOR = {'Vision Healthcare Holdings': 'Healthcare services', 'Vision Super Speciality Eye Hospital, Kudal': 'Healthcare services', 'Vision Retina Clinic': 'Healthcare services', 'Care Imaging Centre': 'Healthcare services', 'Care CT Scan': 'Healthcare services', 'Vivid Realty Group': 'Real estate', 'Shetye Vision Hospital Pvt. Ltd.': 'Healthcare services', 'Vision Multispecialty Hospital & Vision Eye Care': 'Healthcare services', 'Vision Hospital & Vision Clinic': 'Healthcare services', 'Shree Sateri Painters': 'Construction & equipment', 'Mayem Gramvikas Multi-Purpose Co-operative Society Ltd.': 'Co-operative / finance', 'Gomanchal Dairy Farming Co-op. Society': 'Agriculture / dairy co-operative', 'HDFC Securities': 'Investments', 'Bicholim Urban Co-op. Bank Ltd.': 'Co-operative / finance', 'Aditya Birla SL Frontline Equity, ICICI Pru Multicap, UTI Regular Savings': 'Investments'}
for _ac, _l in CORP.items():
    for _e in _l: _e["sector"] = SECTOR[_e["name"]]
CONTRACTS = {3: (31, "Contracts with appropriate Government and any public company or companies (a) Details of contracts entered by the candidate Nil"), 16: (8, "Contracts with appropriate Government and any public company or companies: NOT APPLICABLE"), 17: (10, "Contracts with appropriate Government and any public company or companies: (a) Details of contracts entered by the candidate NIL")}
for c in CONSTS:
    ac = c["ac_no"]; sid = ECI_FILES[ac][0]; c["corporate"] = dict(source=sid, entries=[], contracts=None)
    for k, e in enumerate(CORP[ac]):
        cid = f"CLM-{ac:02d}-corp-{k+1}"; e["claim_id"] = cid
        claim(cid, ac, f"Declared business interest ({e['kind']}): {e['name']}", (e["who"] + ": " + (_inr(e["value"]) if e["value"] is not None else "no value stated")), [sid], "Single-source reported", "2022-01-27",
              desc="Business or corporate interest declared in the 2022 ECI affidavit", note="Declared by the candidate in the affidavit; no ownership, control or conflict of interest is inferred. " + (e["note"] or ""))
        CLAIMS[-1].update(origin="ai", excerpt=e["ex"], page=str(e["page"]), excerpt_source=sid); c["corporate"]["entries"].append(e)
    pg, ex = CONTRACTS[ac]; cid = f"CLM-{ac:02d}-corp-contracts"
    claim(cid, ac, "Contracts with the Government or public companies declared in the 2022 affidavit", "None declared (Nil / Not applicable)", [sid], "Single-source reported", "2022-01-27", desc="Government contracts declared by the candidate", note="What the candidate declared; not independently checked against government contract records.")
    CLAIMS[-1].update(origin="ai", excerpt=ex, page=str(pg), excerpt_source=sid); c["corporate"]["contracts"] = dict(claim_id=cid, page=pg)


# ---- Loans, liabilities and immovable property DECLARED in the 2022 affidavits (read from the scanned pages; amounts are outstanding balances; EMI is not declared) ----
FIN = {
 3: dict(loans=[
   dict(who="Candidate", lender="An individual (Krishna Shetye)", nature="Loan from an individual", amount=900000, page=28, ex="Loan or dues to any other individuals/entity: Rs. 900,000 to Krishna Shetye"),
   dict(who="Candidate", lender="Creditors", nature="Other liability (creditors)", amount=9239363, page=28, ex="Any other liability: Creditors Rs. 92,39,363/-"),
   dict(who="Spouse", lender="Creditors", nature="Other liability (creditors)", amount=24216227, page=28, ex="Any other liability: Creditors Rs. 2,42,16,227/-")],
   props=[dict(who="Candidate", what="All immovable property (agricultural and non-agricultural land, buildings), current market value", amount=150778000, page=28, ex="Total of current market value of (i) to (v) above Rs. 15,07,78,000"),
          dict(who="Spouse", what="All immovable property, current market value", amount=203248350, page=28, ex="Total of current market value Rs. 20,32,48,350")],
   totals=dict(candidate=10139363, spouse=24216227), bank="The affidavit declares no loan from a bank or financial institution (Nil) for the candidate or spouse."),
 16: dict(loans=[
   dict(who="Candidate", lender="Bank of India, Bicholim", nature="Loan (nature not stated in the row)", amount=988375.56, page=22, ex="Bank of India, Bicholim Branch Rs. 9,88,375.56 Out standing Balance"),
   dict(who="Candidate", lender="Canara Bank, Sanquelim", nature="Personal loan", amount=1000000, page=22, ex="Canara Bank, Sanquelim Branch Personnel Loan Rs. 10,00,000.00"),
   dict(who="Candidate", lender="Loan against an LIC endowment policy", nature="Loan against LIC policy", amount=500000, page=22, ex="Loan against LIC Policy (endowment Policy) Rs. 5,00,000.00"),
   dict(who="Candidate", lender="Mayem Gramvikas Multi-Purpose Co-operative Society", nature="Co-operative society loan", amount=575221, page=22, ex="Mayem Gramvikas Multi-Purpose Co.-Operative Society Rs. 5,75,221.00"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="Commercial loan for JCB", amount=1462583, page=22, ex="Commercial Loan - for JCB Rs. 14,62,583.00"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="Loan against fixed deposit (Shree Sateri Painters)", amount=176482.21, page=22, ex="Loan against FD SHREE SATERI PAINTERS Rs. 1,76,482.21"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="Gold loan", amount=467300, page=22, ex="Gold Loan Rs. 4,67,300.00"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="COVID personal loan", amount=174000, page=22, ex="COVID PERSONAL LOAN Rs. 1,74,000.00"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="COVID personal loan", amount=987000, page=22, ex="COVID PERSONAL LOAN Rs. 9,87,000.00"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="Loan against overdraft (Shree Sateri Painters)", amount=1264549.67, page=22, ex="Loan against OD SHREE SATERI PAINTERS Rs. 12,64,549.67"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="Commercial loan (Shree Sateri Painters)", amount=1179975, page=23, ex="Commercial Loan SHREE SATERI PAINTERS Rs. 11,79,975.00"),
   dict(who="Spouse", lender="Bank of India, Bicholim", nature="Commercial loan (Shree Sateri Painters)", amount=1505271, page=23, ex="Commercial Loan SHREE SATERI PAINTERS Rs. 15,05,271.00"),
   dict(who="Spouse", lender="IndusInd Bank, Panaji", nature="Commercial loan (Shree Sateri Painters)", amount=490000, page=23, ex="Commercial Loan SHREE SATERI PAINTERS Rs. 4,90,000.00"),
   dict(who="Spouse", lender="IndusInd Bank, Panaji", nature="Commercial loan (Shree Sateri Painters)", amount=2525000, page=23, ex="Commercial Loan SHREE SATERI PAINTERS Rs. 25,25,000.00"),
   dict(who="Spouse", lender="IndusInd Bank, Panaji", nature="Commercial loan (Shree Sateri Painters)", amount=2500000, page=24, ex="Commercial Loan SHREE SATERI PAINTERS Rs. 25,00,000.00"),
   dict(who="Spouse", lender="Mayem Gramvikas Multi-Purpose Co-operative Society", nature="Co-operative society loan", amount=286635, page=24, ex="Loan Account No.: 8/LTS/14 Rs. 2,86,635.00"),
   dict(who="Spouse", lender="Mayem Gramvikas Multi-Purpose Co-operative Society", nature="Co-operative society loan against deposit", amount=53742, page=24, ex="Loan Account No.: 8/FDL/12 Rs. 53,742.00")],
   props=[dict(who="Spouse", what="Four agricultural plots at Mayem (about 9.38 acres, jointly), bought 2015-16 for about Rs 1.69 crore; declared current value about Rs 2.00 crore", amount=20000000, page=19, ex="Approximately 9.38125 acres (jointly) ... Approximately Total Rs. 1,68,62,000.00/- ... Approximately Rs. 2,00,00,000.00/- (Jointly)"),
          dict(who="Candidate", what="Agricultural land at Dodamarg, Sindhudurg (about 1 acre), bought 11 Nov 2019 for Rs 4,00,000", amount=450000, page=19, ex="Dodamarg, Sindhudurg ... Approximately 01 acres ... 11/11/2019 ... Rs. 4,50,000.00/-"),
          dict(who="Candidate", what="Share (1/3) of an ancestral 2BHK house, 1,270 sq ft, Bicholim", amount=1000000, page=21, ex="2BHK RCC House (Inherent Property) ... Rs. 30,00,000.00/- (1/3 Share) = Rs. 10,00,000/-")],
   totals=dict(candidate=3063596.56, spouse=13072537.88), bank="The affidavit gives outstanding balances only; EMI amounts are not declared."),
 17: dict(loans=[
   dict(who="Candidate", lender="State Bank of India", nature="Housing loan", amount=1498779.10, page=22, ex="Housing Loan- State Bank of India Rs. 14,98,779.10/-"),
   dict(who="Candidate", lender="State Bank of India", nature="Housing loan top-up", amount=4272958.21, page=22, ex="Housing Loan- Top-up State Bank of India Rs. 42,72,958.21/-"),
   dict(who="Candidate", lender="State Bank of India", nature="Kisan Credit Card long-term loan", amount=95843.36, page=22, ex="KCC LONG TERM LOAN Rs. 95,843.36/- State Bank of India"),
   dict(who="Candidate", lender="Directorate of Accounts (Government of Goa)", nature="Car advance", amount=954000, page=22, ex="Car Advance- Directorate of Accounts Rs. 9,54,000/-"),
   dict(who="Candidate", lender="Directorate of Accounts (Government of Goa)", nature="House building advance", amount=1695000, page=22, ex="House Building Advance- Directorate of Accounts Rs. 16,95,000/-"),
   dict(who="Candidate", lender="Individual (Bhausaheb Suryaji Rane)", nature="Loan from an individual", amount=800000, page=22, ex="1. Bhausaheb Suryaji Rane- Rs. 8,00,000/-"),
   dict(who="Candidate", lender="Individual (Pratibha Bhausaheb Rane)", nature="Loan from an individual", amount=2400000, page=22, ex="2. Pratibha Bhausaheb Rane- Rs. 24,00,000/-"),
   dict(who="Candidate", lender="Individual (Rupesh Thanekar)", nature="Loan from an individual", amount=200000, page=22, ex="3. Rupesh Thanekar- Rs. 2,00,000/-"),
   dict(who="Candidate", lender="Sannavarya Seth Enterprises (firm)", nature="Loan from a firm", amount=2600000, page=22, ex="4. Sannavarya Seth Enterprises- Rs. 26,00,000/-"),
   dict(who="Spouse", lender="Shree Shantadurga Higher Secondary Staff Co-op. Society, Bicholim", nature="Co-operative society loan", amount=497427, page=22, ex="Shree Shantadurga Higher Secondary School Staff Coop. Society Ltd. Bicholim Rs. 4,97,427/-")],
   props=[dict(who="Candidate", what="All immovable property (land at Mayem, Talekhol-Dodamarg and Poriem-Sattari; a plot at Harvalem; a flat), current market value, including about Rs 15 lakh as a share of ancestral property", amount=42900000, page=21, ex="Rs. 4,29,00,000/- Total of current market value of (i) to (v) above ... Proportionate share of Approx. Rs. 15,00,000/- in Ancestral undivided residential property"),
          dict(who="Spouse", what="Immovable property, current market value", amount=900000, page=20, ex="Rs. 9,00,000/-")],
   totals=dict(candidate=14516580.67, spouse=497427), bank="The affidavit gives outstanding balances only; EMI amounts are not declared. The candidate's loans include housing, vehicle and house-building advances."),
}
for c in CONSTS:
    ac = c["ac_no"]; sid = ECI_FILES[ac][0]; f = FIN[ac]; f["source"] = sid
    for k, e in enumerate(f["loans"]):
        cid = f"CLM-{ac:02d}-loan-{k+1}"; e["claim_id"] = cid
        claim(cid, ac, f"Declared liability ({e['who']}): {e['nature']}, {e['lender']}", _inr(e["amount"]) + " outstanding", [sid], "Single-source reported", "2022-01-27", desc="Loan or liability declared in the 2022 ECI affidavit", note="Outstanding balance as declared. EMI or instalment is not stated.")
        CLAIMS[-1].update(origin="ai", excerpt=e["ex"], page=str(e["page"]), excerpt_source=sid)
    for k, e in enumerate(f["props"]):
        cid = f"CLM-{ac:02d}-prop-{k+1}"; e["claim_id"] = cid
        claim(cid, ac, f"Declared immovable property ({e['who']})", e["what"] + ": " + _inr(e["amount"]), [sid], "Single-source reported", "2022-01-27", desc="Immovable property declared in the 2022 ECI affidavit", note="Values are the candidate's own declared figures, not independently valued.")
        CLAIMS[-1].update(origin="ai", excerpt=e["ex"], page=str(e["page"]), excerpt_source=sid)
    c["finance_detail"] = f
# ---- Public-sector appointment and company-registry lookups ----
_dip = A / "corp/dip_gshc.html"
src("SRC-GOA-DIP-GSHCL", title="iGOOD official directory: Goa State Horticultural Corporation Ltd. (contacts)", publisher="Department of Information & Publicity, Government of Goa", url="https://dip.goa.gov.in/igood/viewSubCategoryOneDetails/MTE1",
    tier=1, category="Primary official", retrieved=mt(_dip), published=None, content_hash=sha(_dip), archive="archive/corp/dip_gshc.html", method="HTTP fetch of public page; telephone numbers are not republished", locator="Contact list", reliability="Official government directory; gives the post but no appointment date.", reuse="Public record", verified_on="2026-12-22")
for _f, _sid, _q in (("zauba_shetye_vision.html", "SRC-ZAUBA-SEARCH-SVH", "SHETYE VISION HOSPITAL"), ("zauba_vivid.html", "SRC-ZAUBA-SEARCH-VIVID", "VIVID REALTY"), ("z_SHETYE-VISION.html", "SRC-ZAUBA-SVH-2", "SHETYE VISION"), ("z_SHETYE-HOSPITAL.html", "SRC-ZAUBA-SVH-3", "SHETYE HOSPITAL"), ("z_VISION-HOSPITAL-GOA.html", "SRC-ZAUBA-SVH-4", "VISION HOSPITAL GOA"), ("z_VIVID-REALTY-GROUP.html", "SRC-ZAUBA-VIVID-2", "VIVID REALTY GROUP")):
    _fp = A / "corp" / _f
    src(_sid, title=f"ZaubaCorp public company search: {_q}", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/companysearchresults/" + _q.replace(" ", "-"), tier=3, category="Aggregator",
        retrieved=mt(_fp), published=None, content_hash=sha(_fp), archive=f"archive/corp/{_f}", method="HTTP fetch of the public search-results page (no login)", locator="Search results", reliability="Third-party aggregator of Ministry of Corporate Affairs data; a search by name is not proof that a company does or does not exist, and the official MCA portal was not used.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-16-corp-appt-gshcl", 16, "Public-sector appointment: Chairman, Goa State Horticultural Corporation Ltd.", "Shri Premendra V. Shet is listed as Chairman", ["SRC-GOA-DIP-GSHCL", "SRC-NEWS-GRIEV23"], "Multiple-source supported", None,
      desc="Post held in a state-owned corporation", note="Listed in the official directory (no appointment date) and described as Chairperson of the Corporation in a March 2023 news report.")
claim("CLM-03-corp-registry-svh", 3, "Company-registry search: Shetye Vision Hospital Pvt. Ltd. (declared in the affidavit)", "No matching record in four ZaubaCorp name searches (Shetye Vision Hospital, Shetye Vision, Vision Hospital Goa: 0 records; Shetye Hospital: 2 unrelated Nashik and Bangalore entities)", ["SRC-ZAUBA-SEARCH-SVH", "SRC-ZAUBA-SVH-2", "SRC-ZAUBA-SVH-3", "SRC-ZAUBA-SVH-4"], "Single-source reported", "2026-12-22",
      desc="Result of a public company-data search", note="Not found by this search; it may be registered under a different spelling. The official MCA portal needs a login or CAPTCHA and was not used.")
claim("CLM-03-corp-registry-vivid", 3, "Company-registry search: Vivid Realty Group (declared in the affidavit)", "No matching record (Vivid Realty Group: 0 records; Vivid Realty: 4 unrelated companies outside Goa)", ["SRC-ZAUBA-SEARCH-VIVID", "SRC-ZAUBA-VIVID-2"], "Single-source reported", "2026-12-22",
      desc="Result of a public company-data search", note="The declared 'Vivid Realty Group' may be a group name or unregistered; the search cannot say. No link to any other company is drawn.")
CLAIMS[-3].update(origin="researcher_pipeline"); 
CLAIMS[-2].update(origin="ai", excerpt="0 records found. No results found for “SHETYE VISION HOSPITAL”", page="1", excerpt_source="SRC-ZAUBA-SEARCH-SVH")
CLAIMS[-1].update(origin="ai", excerpt="Companies named VIVID REALTY 4 records found.", page="1", excerpt_source="SRC-ZAUBA-SEARCH-VIVID")
_by = {c["ac_no"]: c for c in CONSTS}
_by[16]["corporate"]["appointments"] = [dict(post="Chairman, Goa State Horticultural Corporation Ltd.", claim_id="CLM-16-corp-appt-gshcl", sources=["SRC-GOA-DIP-GSHCL", "SRC-NEWS-GRIEV23"], note="A state-owned corporation. Listed in the official directory; appointment date not stated.", sector="Public-sector appointment")]
_by[3]["corporate"]["registry"] = [dict(entity="Shetye Vision Hospital Pvt. Ltd.", result="No matching record in 4 name searches", claim_id="CLM-03-corp-registry-svh", source="SRC-ZAUBA-SEARCH-SVH"), dict(entity="Vivid Realty Group", result="No matching record (4 similar names elsewhere)", claim_id="CLM-03-corp-registry-vivid", source="SRC-ZAUBA-SEARCH-VIVID")]

_wk = A / "corp/wiki_shet.html"
src("SRC-WIKI-SHET", title="Premendra Shet (Wikipedia)", publisher="Wikipedia", url="https://en.wikipedia.org/wiki/Premendra_Shet", tier=3, category="Reference", retrieved=mt(_wk), published=None, content_hash=sha(_wk), archive="archive/corp/wiki_shet.html",
    method="HTTP fetch of public page", locator="Infobox 'Relatives' and article text", reliability="Community-edited reference work; the relationship is stated but not independently confirmed here.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-16-rel-anant-shet", 16, "Relative: Anant Shet (brother)", "Wikipedia states he is the brother of former Goa Assembly Speaker Anant Shet", ["SRC-WIKI-SHET"], "Single-source reported", "2026-12-22",
      desc="A publicly stated family relationship", note="A family relationship only. It is not evidence of any shared business interest, and none is implied.")
_by[16]["corporate"]["relatives"] = [dict(name="Anant Shet", relation="Brother", role="Former Speaker, Goa Legislative Assembly (public office)", claim_id="CLM-16-rel-anant-shet", sources=["SRC-WIKI-SHET"], note="Stated by Wikipedia only. No business link between them is documented in the sources checked.")]
_by[3]["corporate"]["relatives"] = []; _by[17]["corporate"]["relatives"] = []

# ---- Party history / defections ----
def _psrc(sid, fn, title, pub, url, pdate, loc, rel="Reported by a news outlet or reference work; single report.", tier=3, cat="Credible media"):
    fp = A / "party" / fn
    src(sid, title=title, publisher=pub, url=url, tier=tier, category=cat, retrieved=mt(fp), published=pdate, content_hash=sha(fp), archive="archive/party/" + fn, method="HTTP fetch of public page", locator=loc, reliability=rel, reuse="Cite with link", verified_on="2026-12-22")
_psrc("SRC-NEWS-SHET-MGP", "prudent_shet.html", "Big blow to BJP as Premendra Shet joins MGP", "Prudent Media", "https://www.prudentmedia.in/politics/big-blow-to-bjp-as-premendra-shet-joins-mgp/19449.html", "2021-11-11", "Article text")
_psrc("SRC-NEWS-SHET-TALKS", "goanewshub_shet.html", "MGP leader Premendra Shet, another senior politician likely to join BJP", "Goa News Hub", "https://goanewshub.com/mgp-leader-premendra-shet-another-senior-politician-likely-to-join-bjp/", "2021-12-06", "Article text")
_psrc("SRC-NEWS-SHET-BJP", "gomantak_zantye.html", "Mayem MLA Praveen Zantye to quit BJP, set to join MGP", "Gomantak Times", "https://www.gomantaktimes.com/news/elections-2022/mayem-mla-praveen-zantye-to-quit-bjp-set-to-join-mgp", None, "Article text, first paragraph")
_psrc("SRC-WIKI-MAEM", "wiki_maem.html", "Maem Assembly constituency (Wikipedia)", "Wikipedia", "https://en.wikipedia.org/wiki/Maem_Assembly_constituency", None, "2022 election table", tier=3, cat="Reference")
_psrc("SRC-WIKI-BICHOLIM", "wiki_bicholim.html", "Bicholim Assembly constituency (Wikipedia)", "Wikipedia", "https://en.wikipedia.org/wiki/Bicholim_Assembly_constituency", None, "2022 election table", tier=3, cat="Reference")
_psrc("SRC-WIKI-SAWANT", "wiki_sawant.html", "Pramod Sawant (Wikipedia)", "Wikipedia", "https://en.wikipedia.org/wiki/Pramod_Sawant", None, "Infobox and Political career", tier=3, cat="Reference")
_psrc("SRC-WIKI-SHETYE", "wiki_shetye.html", "Chandrakant Shetye (Wikipedia)", "Wikipedia", "https://en.wikipedia.org/wiki/Chandrakant_Shetye", None, "Lead paragraph", tier=3, cat="Reference")
def _pev(ac, k, date, party, text, srcs, note=None, status="Single-source reported"):
    cid = f"CLM-{ac:02d}-party-{k}"
    claim(cid, ac, "Party history: " + text[:60], text, srcs, status, date if len(date) == 10 else None, desc="A party affiliation or change of party", note=note)
    return dict(date=date, party=party, event=text, claim_id=cid, sources=srcs, note=note)
_ph = {
  16: dict(changed=True, events=[
    _pev(16, "mgp", "2021-11-11", "MGP", "Reported as a BJP youth leader and Mayem panch who joined the Maharashtrawadi Gomantak Party (MGP)", ["SRC-NEWS-SHET-MGP"]),
    _pev(16, "talks", "2021-12-06", "MGP", "Described as an MGP leader shortlisted as its candidate, saying he was in talks with the BJP", ["SRC-NEWS-SHET-TALKS"]),
    _pev(16, "bjp", "2021-12", "BJP", "Inducted into the BJP as MGP's probable Mayem candidate", ["SRC-NEWS-SHET-BJP"], note="The report gives the month only."),
    _pev(16, "win", "2022-03-10", "BJP", "Won Maem on a BJP ticket in the 2022 election", ["SRC-WIKI-MAEM"]),
  ], note="Earlier party membership (before the 2021 report) was not found in the sources checked. His brother Anant Shet represented Maem for the BJP (2007 and 2012, per Wikipedia)."),
  3: dict(changed=False, events=[
    _pev(3, "ind", "2022-03-10", "Independent", "Won Bicholim as an Independent in 2022; this is the first contest in the constituency's published result tables, and AAP supported him", ["SRC-WIKI-BICHOLIM", "SRC-WIKI-SHETYE"])
  ], note="No change of party is documented in the sources checked. Any earlier affiliation was not found; that is not proof there was none."),
  17: dict(changed=False, events=[
    _pev(17, "bjp", "2008", "BJP", "Listed as a BJP member since 2008; first contest was the 2008 Pale by-election on a BJP ticket", ["SRC-WIKI-SAWANT"], note="Wikipedia also says he has been associated with the RSS since his youth. Party membership has been continuous in the sources checked.")
  ], note="No change of party is documented in the sources checked."),
}
for _c in CONSTS: _c["party_history"] = _ph[_c["ac_no"]]
claim("CLM-GOA-constituencies", 0, "Assembly constituencies shown in this edition (of 40 statutory seats)", len(DIRECTORY), ["SRC-GLA-DIR"], "Primary-source verified", desc="Count of directory entries shown; Two of the 40 seats are not shown in this edition (editorial decision); the figure is therefore 38 of 40, not 40.", note="Edition shows 38 of 40 constituencies; two seats are intentionally omitted.")
claim("CLM-GOA-council", 0, "Members of the Council of Ministers (incl. Chief Minister)", len(COUNCIL), ["SRC-GLA-COM"], "Primary-source verified", "2026-11-08")
for k, d in enumerate(DIRECTORY): pass
CLAIMS[:] = [dict(c, entity_id="GOA") if c["claim_id"].startswith("CLM-GOA") else c for c in CLAIMS]

PRS = {16: dict(attendance="100%", questions=622, window="10 Mar 2022 to 2 Sep 2026", source="SRC-PRS-SHET", claims=dict(attendance="CLM-16-prs-attendance", questions="CLM-16-prs-questions")), 3: dict(attendance="97.9%", questions=796, window="10 Mar 2022 to 2 Sep 2026", source="SRC-PRS-SHETYE", claims=dict(attendance="CLM-03-prs-attendance", questions="CLM-03-prs-questions")), 17: dict(note="PRS does not report legislative activity for the Chief Minister: ministers do not sign the attendance register, ask questions or introduce private member bills.", source="SRC-PRS-SAWANT", claims=dict(note="CLM-17-prs-note"))}

# ---------------- Affidavit-only profiles (constituencies without a full profile yet) ----------------
def _in(n):
    n = int(n); s = str(abs(n)); head, tail = s[:-3], s[-3:]
    if head:
        parts = []
        while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        tail = ",".join(parts) + "," + tail
    return ("-" if n < 0 else "") + tail
def _cr(n): return "Rs {:,.2f} crore".format(n / 1e7) if n >= 1e7 else "Rs {:,.2f} lakh".format(n / 1e5)
AFF_ONLY = {}
def affidavit_only(path, sid, fname):
    J = json.load(open(path, encoding="utf8")); ac = J["ac_no"]; S = J["source"]
    src(sid, title=S["title"], publisher="Election Commission of India", url="https://affidavit.eci.gov.in/candidate-affidavit", tier=1, category="Primary official",
        retrieved=mt(ROOT / S["archive"]), published="2022-01-28", content_hash=S["sha256"], archive=S["archive"], method=S["method"] + "; figures read from the scanned page images",
        locator="Form 26 (page numbers given per claim)",
        reliability="Candidate's sworn affidavit as uploaded to ECI (scan). Figures were transcribed by an AI model from page images; a person has not yet verified them. Private details (addresses, PAN, contact details, account numbers, spouse's and minors' names) are not republished.",
        reuse="Public record", verified_on="2026-12-22")
    D_ = {"ac": ac, "candidate": J["candidate"], "source": sid, "uploaded": "2022-01-28", "rows": []}
    def add(key, label, value, ex, page, who="Candidate"):
        cid = f"CLM-{ac:02d}-aff-{key}"
        claim(cid, ac, f"{label}", value, [sid], "Single-source reported", "2022-01-28", desc="Declared in the 2022 ECI affidavit", note="Value as at 31 Mar 2021 as declared; not independently checked.")
        CLAIMS[-1].update(origin="ai", excerpt=ex, page=str(page), excerpt_source=sid)
        D_["rows"].append(dict(key=key, label=label, value=value, claim_id=cid, page=page, who=who))
        return cid
    cs = J["criminal_cases"]
    add("cases-pending", "Pending criminal cases (affidavit)", "None declared", "I declare that there is no pending criminal case against me.", 3)
    add("cases-convicted", "Convictions (affidavit)", "None declared", "I declare that I have NOT been convicted for any criminal offence.", 4)
    add("profession", "Profession (self; spouse)", f"{J['profession']['self']}; {J['profession']['spouse']}", "Details of profession or occupation: Self - Business. Spouse - Doctor", 9)
    it = J["income_tax_returns_rs"]
    add("income-self", "Income shown in tax returns (candidate)", "; ".join(f"{k}: Rs {_in(v)}" for k, v in it["self"].items()), "Total income shown in Income-tax return, Self: " + "; ".join(f"{k} Rs {_in(v)}" for k, v in it["self"].items()), 2)
    add("income-spouse", "Income shown in tax returns (spouse)", "; ".join(f"{k}: Rs {_in(v)}" for k, v in it["spouse"].items()), "Total income shown in Income-tax return, Spouse: " + "; ".join(f"{k} Rs {_in(v)}" for k, v in it["spouse"].items()), 2, "Spouse")
    add("movable-self", "Movable assets, gross total (candidate)", f"Rs {_in(J['movable_assets_rs']['self'])}", "Gross Total value Rs. 2,18,11,887/-", 5)
    add("movable-spouse", "Movable assets, gross total (spouse)", f"Rs {_in(J['movable_assets_rs']['spouse'])}", "Gross Total value Rs. 4,03,55,221/-", 5, "Spouse")
    add("immovable-self", "Immovable assets, current market value (candidate)", f"Rs {_in(J['immovable_assets_current_market_value_rs']['self'])}", "Total of Current Market Value of (i) to (v) above Rs. 14,18,50,200/-", 7)
    add("immovable-spouse", "Immovable assets, current market value (spouse)", f"Rs {_in(J['immovable_assets_current_market_value_rs']['spouse'])}", "Total of Current Market Value of (i) to (v) above Rs. 2,73,76,288/-", 7, "Spouse")
    add("liab-self", "Grand total of liabilities (candidate)", f"Rs {_in(J['liabilities_rs']['self_total'])}", "Grand total of liabilities Rs. 3,59,44,735/-", 8)
    add("liab-spouse", "Grand total of liabilities (spouse)", f"Rs {_in(J['liabilities_rs']['spouse_total'])}", "Grand total of liabilities Rs. 8,03,54,190/-", 8, "Spouse")
    ls = J["unsecured_loans_self_rs"]["from_companies"]
    add("loans-self", "Unsecured loans from companies (candidate)", "; ".join(f"{k}: Rs {_in(v)}" for k, v in ls.items()), "Annexure E, Details of unsecured loans: " + "; ".join(f"{k} {v}" for k, v in ls.items()), 16)
    lp = J["unsecured_loans_spouse_rs"]["from_companies"]
    add("loans-spouse", "Unsecured loans from companies (spouse)", "; ".join(f"{k}: Rs {_in(v)}" for k, v in lp.items()), "Annexure E, Details of unsecured loans: " + "; ".join(f"{k} {v}" for k, v in lp.items()), 16, "Spouse")
    add("bank-loan", "Bank loan (candidate)", "State Bank of India vehicle loan, Rs 1,87,413 outstanding", "Loan or dues to Bank/Financial Institution(s): State Bank of India, Miramar Goa, Vehicle Loans Rs. 1,87,413/-", 8)
    add("other-liab", "Other liability (candidate)", f"{J['other_liability_self']['text']}: Rs {_in(J['other_liability_self']['amount_rs'])}", "Annexure F, Other Liabilities: Advance received towards flat in Mumbai from Devyang Realty Holdings, 10760000.00", 17)
    sh = J["shares_in_companies_self_rs"]
    add("shares-self", "Shares in companies (candidate)", "; ".join(f"{k}: Rs {_in(v)}" for k, v in sh.items() if k not in ("page", "total")) + f" (total Rs {_in(sh['total'])})", "Annexure B, Particulars of Shares: Karapur Agro Pvt. Ltd. 4852000; Karapur Estates Pvt. Ltd. 50000; Meridian Estates Pvt. Ltd. 570000; Sterling Resorts 110000; Goa Peoples Co-operative Bank Ltd. 5010; Total 5587010", 13)
    add("contracts", "Contracts with government or public companies", "NIL for candidate, spouse and dependents", "Details of contracts entered by the candidate .. NIL. Details of contracts entered into by spouse .. NIL.", 9)
    D_["totals"] = dict(self_assets=J["declared_total_assets_rs"]["self"], spouse_assets=J["declared_total_assets_rs"]["spouse"], self_liab=J["liabilities_rs"]["self_total"], spouse_liab=J["liabilities_rs"]["spouse_total"],
                        movable_self=J["movable_assets_rs"]["self"], immovable_self=J["immovable_assets_current_market_value_rs"]["self"])
    D_["income"] = it; D_["notes"] = J["neutral_notes"]
    D_["spouse_in_politics"] = "The candidate's spouse, Deviya Rane, is also an elected MLA (Poriem, 2022), per the ADR/MyNeta winners list."
    D_["loan_lenders"] = dict(self=ls, spouse=lp); D_["shares"] = {k: v for k, v in sh.items() if k not in ("page", "total")}
    AFF_ONLY[ac] = D_
affidavit_only(ROOT / "pipeline/data/valpoi_affidavit_2022.json", "SRC-ECI-AFF-RANE", "rane_2022_a2866.pdf")

# ---- Valpoi (AC 19): election result, party history, relatives, registry status ----
_wr = A / "corp/wiki_rane.wikitext"
src("SRC-WIKI-RANE", title="Vishwajit Rane (Wikipedia)", publisher="Wikipedia", url="https://en.wikipedia.org/wiki/Vishwajit_Rane", tier=3, category="Reference", retrieved=mt(_wr), published=None, content_hash=sha(_wr),
    archive="archive/corp/wiki_rane.wikitext", method="MediaWiki raw export", locator="Infobox and 'Political career' section",
    reliability="Community-edited reference work. It contains an internal inconsistency (one sentence places his 2022 win in Poriem; the ECI result and the Assembly record say Valpoi). The ECI record is preferred.", reuse="Cite with link", verified_on="2026-12-22")
# ---- Valpoi: questions put TO the minister's departments (archive titles only; not questions he tabled) ----
import statistics as _st, collections as _co, collections as _cl
_TOP = [("Roads & transport", r"road|bridge|bypass|traffic|bus|transport|highway|flyover|pothole|rail"), ("Water & sanitation", r"water|pipeline|drain|sewage|sewer|sanitation|garbage|waste|toilet|lake"),
          ("Health", r"hospital|health|medical|doctor|clinic|ambulance|medicine|ayush|nurse|esi"), ("Education & skills", r"school|education|college|teacher|student|iti|skill|university|scholarship|anganwadi"),
          ("Mining & environment", r"mining|mineral|ore|forest|environment|wildlife|crz|eco|pollution|river|tree"), ("Power & energy", r"electric|power|solar|energy|wind|substation|transformer"),
          ("Land & housing", r"land|housing|house|sanad|conversion|property|plot|revenue|survey|tenant|mundkar"), ("Jobs & welfare", r"employ|job|recruit|vacanc|scheme|pension|welfare|subsid|labour|worker|dayanand|griha"),
          ("Law, police & courts", r"police|crime|court|law|drug|accident|cyber|fir|prison|jail|fire"), ("Agriculture & fisheries", r"farm|agricultur|fish|crop|cattle|animal|horticulture|paddy|veterinary|cashew|coconut"),
          ("Tourism, sports & culture", r"tourism|tourist|sport|culture|art|festival|heritage|fort|beach|stadium|museum|temple|church")]
def _topic19(t):
    t = t.lower()
    for n, r in _TOP:
        if re.search(r, t): return n
    return "Other"
_TOP26 = [("Transport: buses, taxis, vehicles", r"transport|bus|kadamba|ktc|taxi|cab|vehicle|rickshaw|motorcycle|licen[cs]e|scrap|driving|permit|ferry|aggregator|goamiles"), ("Industries, estates and investment", r"industr|estate|idc|gidc|plot|invest|msme|ipb|khadi|handloom|trade|commerce|startup|incentive|export|factory"),
          ("Panchayats and village administration", r"panchayat|gram sabha|bdo|village|zilla|secretar|sarpanch|ward"), ("Protocol, legislative affairs and events", r"protocol|liberation|function|legislative|assembly|committee|visit|guest|bill|act\b|amendment")]
def _topic26(t):
    t = t.lower()
    for n, r in _TOP26:
        if re.search(r, t): return n
    return "Other"
# Further ministers: archive QuestionToMember code -> (AC, departments text, topic regexes). Added as each minister's constituency is done.
_EXTRA = {172: (20, "sports and youth affairs, art and culture, rural development agencies", [("Sports: infrastructure, grounds and associations", r"sport|stadium|athlet|playground|football|ground|complex|track|player|joggers|swimming|cricket"), ("National Games 2023", r"national games"), ("Art and culture: Kala Academy and cultural institutions", r"kala|cultur|ravindra|academy|theatre|mandir|auditorium|festival|heritage|library|sammans"), ("Rural development agencies (RDA)", r"\brda\b|rural|village organi|beneficiar"), ("Grants and awards", r"grant|award|scheme|prize|scholar"), ("Department: staff and works", r"staff|recruit|vacan|works|pending|budget|payment")]),
          254: (28, "law and judiciary, environment, ports", [("Environment, CRZ and pollution", r"crz|coastal|environment|pollut|noise|music|biodivers|temperature|waste|plastic|tree"), ("Law, courts and legal services", r"court|law|judic|legal|notary|advocate|tribunal|reform|bail|prosecut"), ("Ports, jetties, vessels and rivers", r"port|jetty|jetties|vessel|river|captain|ferry|mpa|marina|dredg"), ("Department: staff, revenue and administration", r"staff|recruit|vacan|dead stock|revenue|outsourc|achievement|payment")]),
          37: (37, "public works, water supply and sewerage, environment", [("Public works: roads, bridges and contractors", r"pwd|road|bridge|highway|hot ?mix|tender|contractor|flyover|bypass|public works"), ("Water supply, treatment and sewerage", r"water|sewer|sal river|treatment|drain|mld|pipeline|tank"), ("Environment, CRZ and waste", r"crz|coastal|environment|pollut|forest|waste|tree|wetland|turtle"), ("Law and quasi-judicial matters", r"court|law|judic|legal|quasi|notary|tribunal"), ("Department: staff and recruitment", r"recruit|staff|vacan")]),
          40: (40, "art and culture, tribal welfare, sports and youth affairs", [("Sports: infrastructure, stadiums and grants", r"sport|stadium|athlet|playground|football|cricket|swimming|fide|ground|complex|youth"), ("Art and culture: Ravindra Bhavans, Kala Academy and grants", r"ravindra|kala academy|culture|cultural|festival|heritage|library|mand|kosambi|state festivals|art and|auditorium|sammans|awards"), ("Tribal welfare: Forest Rights Act and tribal sub-plan", r"tribal|tribe|scheduled tribe|\bfra\b|frc|forest rights|forest dwellers|tsp|sub-?plan|birsa|reservation"), ("Atal Asra Yojana", r"atal asra"), ("Department: budget, staff and grants", r"budget|recruit|vacan|staff|grant|pending|allocation|funds|expenditure|schemes")]),
          166: (4, "fisheries, animal husbandry and veterinary services, factories and boilers", [("Fisheries: subsidies and support for fishermen", r"subsid|fuel|diesel|reimburs|traditional|fishermen|fisherman|trawler|fish ?trader|fish ?van|mobile fish"), ("Fisheries: enforcement, illegal fishing and marine life", r"illegal|enforcement|marine|catch|sea level|export|ban"), ("Fisheries: jetties and infrastructure", r"jetty|jetties|landing|infrastructure|chapora|cortalim|baina|desterro"), ("Animal husbandry: dairy, milk, Kamdhenu and gaushalas", r"kamdhenu|dairy|milk|gaushala|livestock|poultry|cattle|goa dairy"), ("Veterinary services, rabies and stray animals", r"veterinar|rabies|dog|stray|cruelty|vaccinat|animal"), ("Factories, boilers and industrial safety", r"factor|boiler|accident|industrial|safety|inspect"), ("Department: staff, schemes and administration", r"recruit|vacan|staff|scheme|properties|activities|payments|receivables|pending applications")]),174: (22, "water resources, co-operation, provedoria", [("Mhadei / Mahadayi dispute", r"mhadei|mahadayi"), ("Co-operation, societies and banks", r"co-?op|society|societies|bank|dairy|registrar|credit"), ("Provedoria, homes and asylums", r"provedoria|asylum|old age|orphan|homes?\b|relief fund"), ("Irrigation, canals, dams and tanks", r"irrigat|canal|dam\b|tillari|anjunem|reservoir|tank|lake|sluice|manas|khazan"), ("Rivers, creeks, nallahs and flood protection", r"river|creek|nall?ah|flood|erosion|embankment|bund|protection wall|retaining|tetrapod|desilt"), ("Groundwater and water bodies", r"groundwater|ground water|borewell|water bod|rejuvenat|harvest|recharge"), ("Water Resources Department: staff and works", r"wrd|water resource|vacan|recruit|engineer|tender|projects|works")]),
          39: (39, "social welfare, drinking water, empowerment of persons with disabilities, river navigation, archives and archaeology", [("Persons with disabilities", r"disab|pwd|divyang|handicap"), ("River navigation, ferries and ro-ro", r"ferry|ferries|ro-?ro|navigation|boat|river|jetty"), ("Archaeology, heritage and temples", r"archaeolog|heritage|temple|church|masjid|fort|monument|artefact|archive|sites?\b|restor"), ("Caste certificates, reservation and OBC/SC/ST", r"caste|obc|reserv|scheduled|\bsc\b|\bst\b|ambedkar|hostel|census"), ("Drinking water and supply", r"water|pipeline|tank|salaulim|tanker"), ("Social welfare schemes (Dayanand, Atal Asra)", r"dayanand|dsss|dss|atal|asra|social|welfare|widow|senior|pension|scheme")]),
          9: (9, "tourism, information technology, electronics and communications, printing and stationery", [("Tourism, beaches and GTDC", r"tourism|tourist|beach|gtdc|shack|water ?sport|life ?guard|drishti|heritage|sunburn|edm|festival|jetty|touts|hawkers|taxi|caravan|residency|fort aguada|events"), ("Information technology and start-ups", r"information tech|\bit\b|doit|start-?up|software|broadband|portal|digital|e-office|cctv|electronic|internet|fiber|robotic|itg|msme"), ("Printing and stationery", r"printing|stationery|press")]),
          13: (11, "revenue, labour and employment, waste management", [("Waste management and garbage", r"waste|garbage|dump|scrap|sewage|legacy"), ("Labour, jobs and employment", r"labour|job|employ|unemploy|wage|industrial dispute|esi |esi$|worker|vacanc"), ("Land, revenue, mutation and conversions", r"land|mutation|partition|tenan|mundkar|conversion|sanad|khazan|collector|revenue|alwara|zone|regulari|encroach|disaster|flood|sluice|mpl")]),
          173: (24, "agriculture, civil supplies and consumer affairs, handicrafts, textiles and coir", [("Civil supplies, ration cards and consumer affairs", r"ration|civil suppl|consumer|fair price|\bpds\b|ujwala|ujjwala|\blpg\b|gas"), ("Handicrafts, textiles and coir", r"handicraft|textile|coir|cocopeat|coconut|artisan|weaver|vishwakarma"), ("Farmers: subsidy, compensation, support prices and Krishi cards", r"farmer|subsid|compensation|support price|krishi|kisan|msp|paddy|crop|cashew|seed|fertili|organic|horticult|agricultur|sugar|soil|wild animal|stray|saline|farm"), ]),
          23: (23, "power, housing, new and renewable energy", [("Housing and the Housing Board", r"housing|flat|colony|allot"), ("Museum, archives and historical records", r"museum|archive|gazetteer|historical|records of"), ("New and renewable energy, solar and EVs", r"solar|renewable|green energy|geda|bess|electric vehicle|\bev\b|energy"), ("Power: supply, cabling, meters and staff", r"electric|power|transformer|sub-?station|cabl|load|voltage|lineman|line helper|meter|street ?light|led|tariff|outage|fluctuat")]),
          31: (31, "public works, captain of ports and legal metrology", [("Legal metrology and consumer weights", r"metrology|weights|measures|weighing|petrol pump|dispens"), ("Ports, rivers, jetties and ferries", r"port|jetty|river|dredg|ferry|marina|captain|barge|navigation|canal"), ("Roads, bridges and public works (PWD)", r"pwd|public works|road|bridge|highway|bypass|flyover|footpath|drain|building|work|staff|contract|tender|junction|culvert")])}
def _topicx(code, t):
    t = t.lower()
    for n, r in _EXTRA[code][2]:
        if re.search(r, t): return n
    return "Other"
_ap = A / "eassembly/laq_all_summaries.json"
if _ap.exists():
    _sy = {}
    for _o in (249, 242):
        for _i in json.load(open(A / f"eassembly/laq_owner_{_o}.json", encoding="utf8"))["items"]:
            _sy.setdefault(_i["detail"]["SittingId"], []).append(int(_i["inward"][:4]))
    _sy = {k: round(_st.median(v)) for k, v in _sy.items()}
    _raw = json.load(open(_ap, encoding="utf8")); _stat = {19: [_cl.Counter(), _cl.Counter(), []], 17: [_cl.Counter(), _cl.Counter(), []], 26: [_cl.Counter(), _cl.Counter(), []], **{_c: [_cl.Counter(), _cl.Counter(), []] for _c in _EXTRA}}
    for _s, _rows in _raw["sittings"].items():
        for _r in _rows:
            _m = _r["AppSummary"]; _q = _m.get("QuestionToMember"); _q = 173 if _q == 251 else _q
            if _q not in _stat: continue
            _t = (_m.get("Title") or "").strip().title(); _stat[_q][0][str(_sy.get(int(_s), "unknown"))] += 1; _stat[_q][1][(_topicx(_q, _t) if _q in _EXTRA else _topic26(_t) if _q == 26 else _topic19(_t))] += 1
            if not re.search(r"taleigao|taleigaon|ponda", _t, re.I): _stat[_q][2].append((int(_s), str(_m.get("QuestionNo")), _t))
    _byy, _byt, _rec = _stat[19]; _rec.sort(reverse=True); _tot = sum(_byy.values())
    src("SRC-EAS-LAQ-ALL", title="eAssembly archive search: question titles of the 8th Assembly (all sittings harvested)", publisher="Goa Legislative Assembly (eAssembly public archive)",
        url="https://eassemblygoa.gov.in/#/publicSearchArchives", tier=1, category="Primary official", retrieved=_raw["retrieved"], published=None, content_hash=sha(_ap), archive="archive/eassembly/laq_all_summaries.json",
        method="Public search API (WS_SearchArchives), titles and the minister addressed, harvested politely", locator="AssemblyId=3, field QuestionToMember",
        reliability="Official archive. Questions are matched to this minister by the archive's QuestionToMember code 19; that code was matched to him because the titles fall in his departments (health, women and child development), not from a published key. Year is estimated from the sitting number.", reuse="Public record", verified_on="2026-12-22")
    claim("CLM-19-laq-addressed", 19, "Assembly questions addressed to this minister's departments, 8th Assembly (archive titles)", _tot, ["SRC-EAS-LAQ-ALL"], "Single-source reported", "2026-12-22",
          desc="Count of archive question records whose addressed minister code is 19", note="These are questions put to his departments by members; he did not table them. The code-to-person match is inferred from department topics; treat the count as approximate.")
    CLAIMS[-1].update(origin="researcher_pipeline")
    DEPTQ = {}
    DEPTQ[19] = AFF_ONLY[19]["dept_questions"] = dict(total=_tot, by_year=dict(sorted(_byy.items())), topics=dict(_byt.most_common()), recent=[dict(sitting=a, no=b, title=t) for a, b, t in _rec[:15]], claim_id="CLM-19-laq-addressed", source="SRC-EAS-LAQ-ALL")
    _b17, _t17, _r17 = _stat[17]; _r17.sort(reverse=True)
    claim("CLM-17-laq-addressed", 17, "Assembly questions addressed to the Chief Minister, 8th Assembly (archive titles)", sum(_b17.values()), ["SRC-EAS-LAQ-ALL"], "Single-source reported", "2026-12-22",
          desc="Count of archive question records whose addressed minister code is 17", note="Questions put to the Chief Minister by members; he did not table them. Code 17 matches his member id on the Assembly site.")
    DEPTQ[17] = dict(total=sum(_b17.values()), by_year=dict(sorted(_b17.items())), topics=dict(_t17.most_common()), recent=[dict(sitting=a, no=b, title=t) for a, b, t in _r17[:15]], claim_id="CLM-17-laq-addressed", source="SRC-EAS-LAQ-ALL")
    _b26, _t26, _r26 = _stat[26]; _r26.sort(reverse=True)
    src_note26 = "Questions are matched to this minister by the archive's QuestionToMember code 26; matched because the titles fall in his departments (transport, industries, panchayats), not from a published key."
    claim("CLM-26-laq-addressed", 26, "Assembly questions addressed to this minister's departments, 8th Assembly (archive titles)", sum(_b26.values()), ["SRC-EAS-LAQ-ALL"], "Single-source reported", "2026-12-22",
          desc="Count of archive question records whose addressed minister code is 26", note="These are questions put to his departments by members; he did not table them. " + src_note26 + " Treat the count as approximate.")
    CLAIMS[-1].update(origin="researcher_pipeline")
    DEPTQ[26] = dict(total=sum(_b26.values()), by_year=dict(sorted(_b26.items())), topics=dict(_t26.most_common()), recent=[dict(sitting=a, no=b, title=t) for a, b, t in _r26[:15]], claim_id="CLM-26-laq-addressed", source="SRC-EAS-LAQ-ALL")
    for _c, (_acx, _dep, _tp) in _EXTRA.items():
        _bx, _tx, _rx = _stat[_c]; _rx.sort(reverse=True)
        claim(f"CLM-{_acx}-laq-addressed", _acx, "Assembly questions addressed to this minister's departments, 8th Assembly (archive titles)", sum(_bx.values()), ["SRC-EAS-LAQ-ALL"], "Single-source reported", "2026-12-22",
              desc=f"Count of archive question records whose addressed minister code is {_c}", note=f"These are questions put to his departments by members; he did not table them. Questions are matched to this minister by the archive's QuestionToMember code {_c}; matched because the titles fall in his departments ({_dep}), not from a published key. Treat the count as approximate.")
        CLAIMS[-1].update(origin="researcher_pipeline")
        DEPTQ[_acx] = dict(total=sum(_bx.values()), by_year=dict(sorted(_bx.items())), topics=dict(_tx.most_common()), recent=[dict(sitting=a, no=b, title=t) for a, b, t in _rx[:15]], claim_id=f"CLM-{_acx}-laq-addressed", source="SRC-EAS-LAQ-ALL")
AFF_ONLY[19]["earlier"] = [dict(year=a["year"], party=a["party"], assets=a["total_assets"], liabilities=a["total_liabilities"], cases=a["declared_cases"], case_detail=a.get("case_detail"), source=a["source"]) for a in sorted((x for x in AFF if AC_OF[x["candidate_id"]] == 19), key=lambda x: x["year"])]
_rane = AFF_ONLY[19]
_rane["party_history"] = dict(changed=True, events=[
    _pev(19, "inc_early", "Before 2007", "INC", "Began his political career in the Indian National Congress and was General Secretary of the Goa Pradesh Congress Committee", ["SRC-WIKI-RANE"]),
    _pev(19, "ind07", "2007", "Independent", "Resigned as General Secretary of the Goa Pradesh Congress Committee and from the party, and contested the 2007 election from Valpoi as an independent", ["SRC-WIKI-RANE"], note="Wikipedia's reason: the Congress would not give tickets to two members of one family. The infobox gives Congress membership as 2007 to 2017."),
    _pev(19, "inc10", "2010-06-24", "INC", "Resigned as independent MLA and minister, joined the Indian National Congress and re-contested the Valpoi by-election", ["SRC-WIKI-RANE"]),
    _pev(19, "inc17", "2017-03-16", "INC", "Resigned from the Indian National Congress and as Valpoi MLA", ["SRC-WIKI-RANE"]),
    _pev(19, "bjp17", "2017-04-07", "BJP", "Joined the Bharatiya Janata Party; sworn in as a cabinet minister on 12 April 2017", ["SRC-WIKI-RANE"]),
    _pev(19, "win22", "2022-03-10", "BJP", "Won Valpoi on a BJP ticket in the 2022 election", ["SRC-ECI-DR-XLSX"], status="Primary-source verified"),
  ], note="Taken from Wikipedia only (one source); dates are as stated there. Wikipedia elsewhere says the 2022 win was in Poriem; the ECI result record shows Valpoi, so that line is treated as an error.")
claim("CLM-19-rel-father", 19, "Relative: Pratapsingh Rane (father)", "Wikipedia states he is the son of former Chief Minister of Goa Pratapsingh Rane", ["SRC-WIKI-RANE"], "Single-source reported", "2026-12-22", desc="A publicly stated family relationship", note="A family relationship only; no shared interest is implied.")
claim("CLM-19-rel-spouse", 19, "Relative: Deviya Rane (spouse, also an MLA)", "Wikipedia states his spouse Deviya Rane also won the Poriem constituency on a BJP ticket in 2022", ["SRC-WIKI-RANE"], "Single-source reported", "2026-12-22", desc="A publicly stated family relationship", note="Named because she is herself an elected representative (public office). A family relationship only; no shared interest is implied.")
_rane["relatives"] = [dict(name="Pratapsingh Rane", relation="Father", role="Former Chief Minister of Goa (public office)", claim_id="CLM-19-rel-father", sources=["SRC-WIKI-RANE"]),
                      dict(name="Deviya Rane", relation="Spouse", role="MLA, Poriem (public office, elected 2022)", claim_id="CLM-19-rel-spouse", sources=["SRC-WIKI-RANE"])]
_wsx2 = openpyxl.load_workbook(ECI_RAW / "10_Detailed_Results.xlsx", data_only=True).active
_res = []
for _r in _wsx2.iter_rows(values_only=True):
    if _r[1] == 19:
        _nm2 = re.sub(r"^\d+\s+", "", str(_r[3]).strip()); _res.append(dict(rank=int(str(_r[3]).split()[0]), name=_nm2.title() if _nm2 != "NOTA" else "NOTA", party=_r[7], votes=int(_r[11]), pct=float(_r[12]), electors=int(_r[13])))
for _k, _cd in enumerate(_res):
    _cd["claim_id"] = f"CLM-19-cand-{_k+1}"
    claim(_cd["claim_id"], 19, "2022 candidate result", f"{_cd['name']} ({_cd['party']}): {_cd['votes']} votes", ["SRC-ECI-DR-XLSX"], "Primary-source verified", "2022-03-10")
claim("CLM-19-margin-eci", 19, "Victory margin (2022), computed from ECI votes", f"{_res[0]['votes'] - _res[1]['votes']} votes ({_res[0]['votes']} minus {_res[1]['votes']})", ["SRC-ECI-DR-XLSX", "SRC-GLA-32"], "Primary-source verified", "2022-03-10", note="Matches the margin stated on the Assembly member page (8,085).")
_rane["result"] = dict(candidates=_res, margin=_res[0]["votes"] - _res[1]["votes"], margin_claim="CLM-19-margin-eci", source="SRC-ECI-DR-XLSX", electors=_res[0]["electors"])
_rane["registry_note"] = "Company-registry (ZaubaCorp) searches for the companies named in the affidavit were not completed: the aggregator refused automated access (HTTP 403) and the official MCA portal needs a login or CAPTCHA, which are not used. Use the search links below to check by hand."

# ---- Calangut (AC 8): affidavit-only profile (generic route: rows come from the JSON) ----
def affidavit_generic(path, sid):
    J = json.load(open(path, encoding="utf8")); ac = J["ac_no"]; S = J["source"]; up = J["uploaded"]
    src(sid, title=S["title"], publisher="Election Commission of India", url="https://affidavit.eci.gov.in/candidate-affidavit", tier=1, category="Primary official",
        retrieved=mt(ROOT / S["archive"]), published=up, content_hash=S["sha256"], archive=S["archive"], method=S["method"] + "; figures read from the scanned page images",
        locator="Form 26 (page numbers given per claim)",
        reliability="Candidate's sworn affidavit as uploaded to ECI (scan). Figures were transcribed by an AI model from page images; a person has not yet verified them. Private details (addresses, PAN, contact details, account numbers, minors' names, private individuals' names) are not republished.",
        reuse="Public record", verified_on="2026-12-22")
    D_ = {"ac": ac, "candidate": J["candidate"], "source": sid, "uploaded": up, "rows": []}
    for r in J["rows"]:
        cid = f"CLM-{ac:02d}-aff-{r['key']}"
        claim(cid, ac, r["label"], r["value"], [sid], "Single-source reported", up, desc="Declared in the 2022 ECI affidavit", note="Value as at 31 Mar 2021 as declared; not independently checked." + (" A pending case is an accusation, not a finding." if r["key"] == "cases-pending" else ""))
        CLAIMS[-1].update(origin="ai", excerpt=r["excerpt"], page=str(r["page"]), excerpt_source=sid)
        D_["rows"].append(dict(key=r["key"], label=r["label"], value=r["value"], claim_id=cid, page=r["page"], who=r.get("who", "Candidate")))
    for k in ("totals", "income", "notes", "loan_lenders", "shares", "cases_count", "cases_text", "finance_keys", "loans_ref"): D_[k] = J[k]
    D_["case_types"] = J.get("case_types", [])
    D_["extra_entities"] = [dict(e, claim_id=f"CLM-{ac:02d}-aff-{e['key']}", page=next(r["page"] for r in J["rows"] if r["key"] == e["key"])) for e in J["extra_entities"]]
    AFF_ONLY[ac] = D_
affidavit_generic(ROOT / "pipeline/data/calangut_affidavit_2022.json", "SRC-ECI-AFF-LOBO")
_wl = A / "corp/wiki_lobo.wikitext"
src("SRC-WIKI-LOBO", title="Michael Lobo (politician) (Wikipedia)", publisher="Wikipedia", url="https://en.wikipedia.org/wiki/Michael_Lobo_(politician)", tier=3, category="Reference", retrieved=mt(_wl), published=None, content_hash=sha(_wl),
    archive="archive/corp/wiki_lobo.wikitext", method="MediaWiki raw export", locator="Infobox and 'Political career' section",
    reliability="Community-edited reference work; the page carries 'autobiography' and 'conflict of interest' notices. It dates his Leader of Opposition term 31 Mar to 10 Jul 2022, while the Assembly member page says 4 Apr to 13 Sep 2022; both are shown.", reuse="Cite with link", verified_on="2026-12-22")
_lobo = AFF_ONLY[8]
_lobo["party_history"] = dict(changed=True, events=[
    _pev(8, "inc_early", "Before 2007", "INC", "Began his political career in the Indian National Congress", ["SRC-WIKI-LOBO"]),
    _pev(8, "bjp07", "2007", "BJP", "Moved to the Bharatiya Janata Party (infobox: BJP 2007 to 2022); won Calangute on a BJP ticket in 2012 and 2017 and served as a minister in the BJP government", ["SRC-WIKI-LOBO"], note="Wikipedia only; the 2012 and 2017 results are not yet checked against ECI records here."),
    _pev(8, "inc22", "2022-01-11", "INC", "Resigned as minister and MLA on 10 January 2022 and joined the Indian National Congress the next day; contested Calangute for Congress", ["SRC-WIKI-LOBO", "SRC-ECI-AFF-LOBO"], note="The affidavit confirms he stood as the Indian National Congress candidate."),
    _pev(8, "win22", "2022-03-10", "INC", "Won Calangute on a Congress ticket in the 2022 election", ["SRC-ECI-DR-XLSX"], status="Primary-source verified"),
    _pev(8, "lop22", "2022", "INC", "Leader of Opposition: Wikipedia says 31 Mar to 10 Jul 2022, the Assembly member page says 4 Apr to 13 Sep 2022", ["SRC-WIKI-LOBO", "SRC-GLA-51"], note="The two sources disagree on both dates; neither is preferred."),
    _pev(8, "bjp22", "2022-09-14", "BJP", "Joined the Bharatiya Janata Party with seven other Congress MLAs, after meeting the Chief Minister", ["SRC-WIKI-LOBO"]),
  ], note="Taken from Wikipedia and the Assembly member page; dates are as stated there. Wikipedia's page on him carries a conflict-of-interest notice.")
claim("CLM-08-rel-spouse", 8, "Relative: Delilah Lobo (spouse, also an MLA)", "The ADR/MyNeta 2022 winners list and the Assembly directory show Delilah Lobo as MLA for Siolim; Wikipedia names her as his spouse", ["SRC-WIKI-LOBO", "SRC-GLA-253"], "Single-source reported", "2026-12-22", desc="A publicly stated family relationship", note="Named because she is herself an elected representative (public office). A family relationship only; no shared interest is implied.")
_lobo["relatives"] = [dict(name="Delilah Lobo", relation="Spouse", role="MLA, Siolim (public office, elected 2022)", claim_id="CLM-08-rel-spouse", sources=["SRC-WIKI-LOBO", "SRC-GLA-253"])]
_res8 = []
for _r in _wsx2.iter_rows(values_only=True):
    if _r[1] == 8:
        _nm2 = re.sub(r"^\d+\s+", "", str(_r[3]).strip()); _res8.append(dict(rank=int(str(_r[3]).split()[0]), name=_nm2.title() if _nm2 != "NOTA" else "NOTA", party=_r[7], votes=int(_r[11]), pct=float(_r[12]), electors=int(_r[13])))
for _k, _cd in enumerate(_res8):
    _cd["claim_id"] = f"CLM-08-cand-{_k+1}"
    claim(_cd["claim_id"], 8, "2022 candidate result", f"{_cd['name']} ({_cd['party']}): {_cd['votes']} votes", ["SRC-ECI-DR-XLSX"], "Primary-source verified", "2022-03-10")
claim("CLM-08-margin-eci", 8, "Victory margin (2022), computed from ECI votes", f"{_res8[0]['votes'] - _res8[1]['votes']} votes ({_res8[0]['votes']} minus {_res8[1]['votes']})", ["SRC-ECI-DR-XLSX", "SRC-GLA-51"], "Primary-source verified", "2022-03-10", note="Compared with the margin on the Assembly member page.")
_lobo["result"] = dict(candidates=_res8, margin=_res8[0]["votes"] - _res8[1]["votes"], margin_claim="CLM-08-margin-eci", source="SRC-ECI-DR-XLSX", electors=_res8[0]["electors"])
_lobo["registry_note"] = "Company-registry (ZaubaCorp) searches were not completed: the aggregator refused automated access (HTTP 403) and the official MCA portal needs a login or CAPTCHA, which are not used. Names above come only from the affidavit; nothing about them is implied."
_lq = A / "eassembly/laq_owner_8.json"
if _lq.exists():
    _li = json.load(open(_lq, encoding="utf8"))["items"]; _ly, _lt, _lr = _cl.Counter(), _cl.Counter(), []
    for _i in _li:
        _t = re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m.group(1) + m.group(2).lower(), re.sub(r"'S\b", "'s", (_i["summary"].get("Title") or "").strip().title())); _y = str(_i["inward"])[:4]
        _ly[_y] += 1; _lt[_topic19(_t)] += 1
        if not re.search(r"taleigao|taleigaon|ponda", _t, re.I): _lr.append((str(_i["inward"])[:10], str(_i["summary"].get("QuestionNo")), _t))
    _lr.sort(reverse=True)
    src("SRC-EAS-LAQ-8", title="eAssembly archive search: questions tabled by Michael Lobo, 8th Assembly", publisher="Goa Legislative Assembly (eAssembly public archive)", url="https://eassemblygoa.gov.in/#/publicSearchArchives", tier=1, category="Primary official",
        retrieved=json.load(open(_lq, encoding="utf8"))["retrieved"][:10], published=None, content_hash=sha(_lq), archive="archive/eassembly/laq_owner_8.json", method="Public search API (WS_SearchArchives), OwnerId=8, details fetched politely", locator="AssemblyId=3, OwnerId=8",
        reliability="Official archive. OwnerId 8 was matched to him because one tabling text names him and the titles concern Calangute; the year is the application's inward date, which can differ from the sitting.", reuse="Public record", verified_on="2026-12-22")
    claim("CLM-08-laq-tabled", 8, "Assembly questions tabled, 8th Assembly (archive titles)", len(_li), ["SRC-EAS-LAQ-8"], "Single-source reported", "2026-12-22", desc="Count of archive question records under OwnerId 8", note="Archive titles only; replies have not been read.")
    CLAIMS[-1].update(origin="researcher_pipeline")
    _lobo["own_questions"] = dict(total=len(_li), by_year=dict(sorted(_ly.items())), topics=dict(_lt.most_common()), recent=[dict(date=a, no=b, title=t) for a, b, t in _lr[:15]], claim_id="CLM-08-laq-tabled", source="SRC-EAS-LAQ-8")
_lobo["completeness"] = [["Election result (ECI)", "Researched", "2022 result and margin from the ECI detailed results."], ["Affidavit 2022 (assets, income, liabilities, cases)", "Researched", "AI-read from scanned pages, page-referenced, not yet checked by a person."],
    ["Party history and relatives", "Researched", "From Wikipedia, the Assembly member page and the ADR/MyNeta winners list."], ["News headlines and issues timeline", "Researched", "Headline-level only."],
    ["Assembly questions tabled", "Partially researched", "Titles and counts from the archive; replies not read."], ["Projects with sources and map", "Not yet researched", "No project has been documented with a source and a place."],
    ["Company registry check", "Not yet researched", "ZaubaCorp refused automated access; the MCA portal is not used."], ["Earlier affidavits (2017, 2012)", "Not yet researched", "ADR links only the 2022 profile; earlier ones have not been found."]]

# ---- Generic helpers for affidavit-only constituencies (used from Aldona, AC 10, onwards) ----
def aff_result(ac):
    rs = []
    for r in _wsx2.iter_rows(values_only=True):
        if r[1] == ac:
            nm = re.sub(r"^\d+\s+", "", str(r[3]).strip()); rs.append(dict(rank=int(str(r[3]).split()[0]), name=nm.title() if nm != "NOTA" else "NOTA", party=r[7], votes=int(r[11]), pct=float(r[12]), electors=int(r[13])))
    for k, cd in enumerate(rs):
        cd["claim_id"] = f"CLM-{ac:02d}-cand-{k+1}"
        claim(cd["claim_id"], ac, "2022 candidate result", f"{cd['name']} ({cd['party']}): {cd['votes']} votes", ["SRC-ECI-DR-XLSX"], "Primary-source verified", "2022-03-10")
    claim(f"CLM-{ac:02d}-margin-eci", ac, "Victory margin (2022), computed from ECI votes", f"{rs[0]['votes'] - rs[1]['votes']} votes ({rs[0]['votes']} minus {rs[1]['votes']})", ["SRC-ECI-DR-XLSX"], "Primary-source verified", "2022-03-10", note="Computed from the ECI detailed results.")
    AFF_ONLY[ac]["result"] = dict(candidates=rs, margin=rs[0]["votes"] - rs[1]["votes"], margin_claim=f"CLM-{ac:02d}-margin-eci", source="SRC-ECI-DR-XLSX", electors=rs[0]["electors"])
def aff_questions(ac, owner, who):
    f = A / f"eassembly/laq_owner_{owner}.json"
    if not f.exists(): return
    J_ = json.load(open(f, encoding="utf8")); li = J_["items"]; ly, lt, lr = _cl.Counter(), _cl.Counter(), []
    for i in li:
        t = re.sub(r"(\d)(St|Nd|Rd|Th)\b", lambda m: m.group(1) + m.group(2).lower(), re.sub(r"'S\b", "'s", (i["summary"].get("Title") or "").strip().title())); y = str(i["inward"])[:4]
        ly[y] += 1; lt[_topic19(t)] += 1
        if not re.search(r"taleigao|taleigaon|ponda", t, re.I): lr.append((str(i["inward"])[:10], str(i["summary"].get("QuestionNo")), t))
    lr.sort(reverse=True); sid = f"SRC-EAS-LAQ-{ac}"
    src(sid, title=f"eAssembly archive search: questions tabled by {who}, 8th Assembly", publisher="Goa Legislative Assembly (eAssembly public archive)", url="https://eassemblygoa.gov.in/#/publicSearchArchives", tier=1, category="Primary official",
        retrieved=J_["retrieved"][:10], published=None, content_hash=sha(f), archive=f"archive/eassembly/laq_owner_{owner}.json", method=f"Public search API (WS_SearchArchives), OwnerId={owner}, details fetched politely", locator=f"AssemblyId=3, OwnerId={owner}",
        reliability="Official archive. The OwnerId was matched to the member from the question titles (constituency places named). The year is the application's inward date where the full record was read, otherwise estimated from the sitting.", reuse="Public record", verified_on="2026-12-22")
    claim(f"CLM-{ac:02d}-laq-tabled", ac, "Assembly questions tabled, 8th Assembly (archive titles)", len(li), [sid], "Single-source reported", "2026-12-22", desc=f"Count of archive question records under OwnerId {owner}", note="Archive titles only; replies have not been read.")
    CLAIMS[-1].update(origin="researcher_pipeline")
    AFF_ONLY[ac]["own_questions"] = dict(total=len(li), by_year=dict(sorted(ly.items())), topics=dict(lt.most_common()), recent=[dict(date=a, no=b, title=t) for a, b, t in lr[:15]], claim_id=f"CLM-{ac:02d}-laq-tabled", source=sid)
def aff_education(ac, cand_id=None, text=None, cat=None, sid=None, page=None):
    if cand_id:
        a = next((x for x in AFF if x["candidate_id"] == cand_id and x["year"] == 2022), None)
        if a is None:
            fl = f"archive/myneta/goa2022_cand{cand_id}.html"; a = dict(file=fl, declared_cases=0); _mn_extra(a); sid = f"SRC-MN-2022-{cand_id}"; cat = a["education_category"]
            src(sid, title=f"MyNeta: 2022 candidate page (candidate_id {cand_id})", publisher="Association for Democratic Reforms (ADR) / MyNeta.info", url=f"https://www.myneta.info/goa2022/candidate.php?candidate_id={cand_id}", tier=3, category="Secondary (documented civil-society research)",
                retrieved=mt(ROOT / fl), published=None, content_hash=sha(ROOT / fl), archive=fl, method="HTTP fetch + HTML parse", reliability="ADR summary of the candidate's self-declared affidavit.", reuse="Cite and link; do not mirror full pages", verified_on="2026-12-22")
            text = a["education_detail"]
        else: cat, text, sid = a["education_category"], a["education_detail"], a["source"]
    cid = f"CLM-{ac:02d}-education"
    claim(cid, ac, "Educational qualification (affidavit)", f"{cat}: {text}", [sid], "Single-source reported", "2022-01-28", desc="Qualification as declared in the 2022 affidavit", note="Self-declared; not checked against institutions.")
    return dict(category=cat, detail=text, claim_id=cid, source=sid, page=page)

AFF_ONLY[8]["education"] = aff_education(8, cand_id=61); AFF_ONLY[19]["education"] = aff_education(19, cand_id=177)
# Calangute: earlier-election affidavits (MyNeta 2012 and 2017 pages for Michael Lobo; same name and constituency) beside the 2022 MyNeta page
def _mn_page(fl):
    t = open(ROOT / fl, encoding="utf8", errors="ignore").read(); x = re.sub(r"\s+", " ", re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)); x = re.sub(r"<[^>]+>", " ", x).replace("&nbsp;", " "); x = re.sub(r"\s+", " ", x)
    m = re.search(r"(?:Criminal Cases: (\d+)|No criminal cases) Assets & Liabilities Assets: Rs ([\d,]+).*?Liabilities: Rs ([\d,]+)", x); return int(m.group(1) or 0), int(m.group(2).replace(",", "")), int(m.group(3).replace(",", "")), t
_lb = []
for _y, _cid, _party in ((2012, 64, "Bharatiya Janata Party"), (2017, 29, "Bharatiya Janata Party"), (2022, 61, None)):
    _fl = f"archive/myneta/goa{_y}_cand{_cid}.html"
    if not (ROOT / _fl).exists(): continue
    _nc, _as, _li, _raw_t = _mn_page(_fl); _sid = f"SRC-MN-{_y}-{_cid}"
    if _y != 2022:
        src(_sid, title=f"MyNeta: Michael Lobo - affidavit information, Goa {_y}", publisher="Association for Democratic Reforms (ADR) / MyNeta.info", url=MN_URL[_y] % _cid, tier=3, category="Secondary (documented civil-society research)",
            retrieved=mt(ROOT / _fl), published=None, content_hash=sha(ROOT / _fl), archive=_fl, method="HTTP fetch of the public candidate page (read as text)",
            reliability="ADR summary of the candidate's self-declared affidavit, re-keyed by ADR. The ECI affidavit PDF for this year was not retrieved, so figures are not primary-source verified. Same name and constituency (Calangute) as the 2022 winner; identity by name and constituency only.", reuse="Cite and link; do not mirror full pages", verified_on="2026-12-23")
    _cd = None
    if _y == 2017: _cd = dict(types=["criminal intimidation", "theft", "forgery and use of a forged document", "unlawful assembly and rioting", "mischief", "causing hurt", "causing disappearance of evidence"], accused="Two cases at the cognizance stage (Calangute police station; JMFC Mapusa), no charges framed, no conviction declared", charges=[])
    if _y == 2012: _cd = dict(types=["town and country planning offence"], accused="One case under section 17A of the Town and Country Planning Act (JMFC Mapusa, cognizance taken); no conviction declared", charges=[])
    _lb.append(dict(year=_y, party=_party or "Indian National Congress", assets=_as, liabilities=_li, cases=_nc, declared_cases=_nc, case_detail=_cd, source=_sid))
AFF_ONLY[8]["earlier"] = _lb
claim("CLM-08-earlier-affidavits", 8, "Earlier declared wealth, liabilities and cases (2012, 2017) from MyNeta", "; ".join(f"{e['year']}: assets Rs {e['assets']:,}, liabilities Rs {e['liabilities']:,}, {e['cases']} declared case(s)" for e in _lb), [e["source"] for e in _lb if e["year"] != 2022], "Single-source reported", "2026-12-23", desc="Totals as shown on the MyNeta candidate pages for the 2012 and 2017 elections", note="Secondary source (ADR re-keying of the affidavit); the ECI PDFs for these years were not retrieved. Declared cases are accusations at the stage shown, not findings.")

# ---- Aldona (AC 10): Carlos Alvares Ferreira ----
affidavit_generic(ROOT / "pipeline/data/aldona_affidavit_2022.json", "SRC-ECI-AFF-FERREIRA")
_wf = A / "corp/wiki_ferreira.wikitext"
src("SRC-WIKI-FERREIRA", title="Carlos \u00c1lvares Ferreira (Wikipedia)", publisher="Wikipedia", url="https://en.wikipedia.org/wiki/Carlos_%C3%81lvares_Ferreira", tier=3, category="Reference", retrieved=mt(_wf), published=None, content_hash=sha(_wf),
    archive="archive/corp/wiki_ferreira.wikitext", method="MediaWiki raw export", locator="Infobox and 'Career' section", reliability="Community-edited reference work.", reuse="Cite with link", verified_on="2026-12-22")
_fer = AFF_ONLY[10]
_fer["party_history"] = dict(changed=False, events=[
    _pev(10, "win22", "2022-03-10", "INC", "Won Aldona on an Indian National Congress ticket in the 2022 election (the affidavit also states he was set up by the Indian National Congress)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-FERREIRA"], status="Primary-source verified"),
    _pev(10, "wiki", "2022", "INC", "Wikipedia lists him as an Indian National Congress politician, the party's legal-cell head for Goa, and a former Advocate General of Goa", ["SRC-WIKI-FERREIRA"], note="Wikipedia only; no change of party is recorded in the sources checked."),
  ], note="No change of party was found in the sources checked. That is not proof that none happened.")
_fer["relatives"] = []
_fer["education"] = aff_education(10, text="B.A. (Bombay University) April 1985; LL.B. (Goa University) March 1989; Diploma ABRSM, piano teaching, 1992", cat="Graduate Professional", sid="SRC-ECI-AFF-FERREIRA", page=18)
aff_result(10); aff_questions(10, 245, "Carlos Alvares Ferreira")
_fer["completeness"] = [["Election result (ECI)", "Researched", "2022 result and margin from the ECI detailed results."], ["Affidavit 2022 (assets, income, liabilities, cases)", "Researched", "AI-read from scanned pages, page-referenced, not yet checked by a person."],
    ["Party history", "Researched", "From the affidavit, ECI result and Wikipedia; no change of party found."], ["News headlines and issues timeline", "Researched", "Headline-level only."],
    ["Assembly questions tabled", "Partially researched", "Titles and counts from the archive; replies not read."], ["Projects with sources and map", "Not yet researched", "None documented yet."],
    ["Company registry check", "Not yet researched", "ZaubaCorp refused automated access; the MCA portal is not used."], ["Earlier affidavits (2017, 2012)", "Not yet researched", "ADR links only the 2022 profile; earlier ones were not found."]]

# ---- Benaulim (AC 32): Venzy Viegas ----
affidavit_generic(ROOT / "pipeline/data/benaulim_affidavit_2022.json", "SRC-ECI-AFF-VIEGAS")
_wv = A / "corp/wiki_viegas.wikitext"
src("SRC-WIKI-VIEGAS", title="Venzy Viegas (Wikipedia)", publisher="Wikipedia", url="https://en.wikipedia.org/wiki/Venzy_Viegas", tier=3, category="Reference", retrieved=mt(_wv), published=None, content_hash=sha(_wv),
    archive="archive/corp/wiki_viegas.wikitext", method="MediaWiki raw export", locator="Infobox and 'Career' section", reliability="Community-edited reference work; some lines carry citation-needed tags.", reuse="Cite with link", verified_on="2026-12-22")
_vv = AFF_ONLY[32]
_vv["party_history"] = dict(changed=False, events=[
    _pev(32, "win22", "2022-03-10", "AAP", "Won Benaulim on an Aam Aadmi Party ticket in the 2022 election, defeating the former Chief Minister Churchill Alemao (All India Trinamool Congress)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-VIEGAS"], status="Primary-source verified"),
    _pev(32, "leader", "2022-03", "AAP", "Appointed legislative party leader of AAP in the Goa Assembly (March 2022)", ["SRC-WIKI-VIEGAS"], note="Wikipedia only (it cites a Times of India report)."),
    _pev(32, "wp", "2022-05-24", "AAP", "Became AAP Working President (the infobox gives 24 May 2022; the page also lists him as AAP Goa vice president from January 2022)", ["SRC-WIKI-VIEGAS"], note="Wikipedia only; the two descriptions of his party post are not reconciled."),
  ], note="No change of party was found in the sources checked. That is not proof that none happened.")
_vv["relatives"] = []
_vv["education"] = aff_education(32, text=_vv_edu if False else "Highest Nautical Diploma in Nautical Science, South Tyneside College, South Shields, United Kingdom, 2011", cat="Graduate Professional", sid="SRC-ECI-AFF-VIEGAS", page=13)
aff_result(32); aff_questions(32, 255, "Venzy Viegas")
_vv["completeness"] = [["Election result (ECI)", "Researched", "2022 result and margin from the ECI detailed results."], ["Affidavit 2022 (assets, income, liabilities, cases)", "Researched", "AI-read from scanned pages, page-referenced, not yet checked by a person."],
    ["Party history", "Researched", "From the affidavit, ECI result and Wikipedia; no change of party found."], ["News headlines and issues timeline", "Researched", "Headline-level only."],
    ["Assembly questions tabled", "Partially researched", "Titles and counts from the archive."], ["Projects with sources and map", "Not yet researched", "None documented yet."],
    ["Company registry check", "Not yet researched", "The registry lookup needs a CAPTCHA, which is not solved automatically."], ["Earlier affidavits (2017, 2012)", "Not yet researched", "ADR links only the 2022 profile; earlier ones were not found."]]

# ---- Benaulim: company-registry check (ZaubaCorp page read in the browser pane) ----
_zf = A / "corp/zauba_marine_integrated.txt"
src("SRC-ZAUBA-MIS", title="ZaubaCorp company page: Marine Integrated Services Private Limited (and name searches for the other declared firms)", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/MARINE-INTEGRATED-SERVICES-PRIVATE-LIMITED-U50102GA2015PTC007639",
    tier=3, category="Aggregator", retrieved=mt(_zf), published=None, content_hash=sha(_zf), archive="archive/corp/zauba_marine_integrated.txt", method="Public pages opened in the browser pane (no login, no CAPTCHA); text extract saved, email and address omitted", locator="Company information; directors table; search results",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; a name match is not proof of identity and the official MCA portal was not used.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-32-corp-registry-mis", 32, "Company-registry check: Marine Integrated Services Pvt. Ltd. (declared in the affidavit)", "A company of this name is listed (CIN U50102GA2015PTC007639, private, ROC Goa, incorporated 24 Apr 2015, active, paid-up capital Rs 5,00,000). Its listed directors are Venzy Viegas, Shaji Ummer and Joselan Savio Pereira; the first matches the MLA by name only.", ["SRC-ZAUBA-MIS"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Matched on company name, state and director name; identity is not confirmed by a document. His declared shareholding (Rs 3,75,000) is below the paid-up capital shown.")
claim("CLM-32-corp-registry-other", 32, "Company-registry check: MIS Trading Ltd, Marine Equipment Co, Mac Hotels (declared in the affidavit)", "MIS Trading Ltd and Marine Equipment Co: no clear name match in the search results. Mac Hotels Limited (CIN L55101GA1990PLC001100, public, Goa, active) exists; its listed directors do not include the MLA, consistent with a share investment.", ["SRC-ZAUBA-MIS"], "Single-source reported",
      desc="Result of a public company-data lookup", note="A name search is not proof that a firm does or does not exist; the firm may be unregistered or spelled differently.")
AFF_ONLY[32]["registry"] = [dict(entity="Marine Integrated Services Pvt. Ltd.", result="Listed: active private company, ROC Goa; he is named among its directors", claim_id="CLM-32-corp-registry-mis", source="SRC-ZAUBA-MIS"), dict(entity="MIS Trading Ltd; Marine Equipment Co; Mac Hotels", result="First two: no clear match. Mac Hotels Limited exists (listed public company); he is not among its directors", claim_id="CLM-32-corp-registry-other", source="SRC-ZAUBA-MIS")]
AFF_ONLY[32]["completeness"] = [r for r in AFF_ONLY[32]["completeness"] if not r[0].startswith("Company registry")] + [["Company registry check", "Researched", "ZaubaCorp pages opened in the browser pane; MCA portal not used."]]

# ---- Valpoi and Calangute: company-registry check (ZaubaCorp pages read in the browser pane) ----
_zf2 = A / "corp/zauba_valpoi_calangute.txt"
src("SRC-ZAUBA-VC", title="ZaubaCorp public name searches for firms declared by the Valpoi and Calangute MLAs", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/companysearchresults/BIENVENUE-BEACH-VILLA-HOSPITALITY",
    tier=3, category="Aggregator", retrieved=mt(_zf2), published=None, content_hash=sha(_zf2), archive="archive/corp/zauba_valpoi_calangute.txt", method="Public pages opened in the browser pane (no login, no CAPTCHA); text extract saved", locator="Search results and company pages",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; a name match is not proof of identity, and the official MCA portal was not used.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-19-corp-registry", 19, "Company-registry check: firms declared in the affidavit", "Bienvenue Beach Villa Hospitality, Devaa Fortune Villas and Devyang Realty Holdings each have one registry entry, all registered in Maharashtra; the Bienvenue entry lists Deviya Vishwajit Rane (a public representative) and one other person as directors (directors of the other two were not read). Karapur Agro, Karapur Estates, Meridian Estates, Palmyra Realtors and Vedas Realtors: no record found.", ["SRC-ZAUBA-VC"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Matched by name only; no record found does not mean the firm does not exist. Being named as a director is not a finding about anyone.")
claim("CLM-08-corp-registry", 8, "Company-registry check: firms named in the affidavit", "Elite Builders: the only exact-name entry is a Bangalore-registered private company, not in Goa. De Baga Deck Comforts and Dream Space Builders: no record found.", ["SRC-ZAUBA-VC"], "Single-source reported",
      desc="Result of a public company-data lookup", note="These are named only in an annexure as claims or interests. No record found does not mean the firm does not exist or is unrelated.")
AFF_ONLY[8]["registry"] = [dict(entity="Elite Builders; De Baga Deck Comforts; Dream Space Builders", result="Elite Builders: only a Bangalore entry; the other two: no record found", claim_id="CLM-08-corp-registry", source="SRC-ZAUBA-VC")]
for _a in (19, 8):
    AFF_ONLY[_a]["registry_note"] = "Company-registry check: ZaubaCorp public pages (opened in the browser pane) were searched by name; the official MCA portal was not used. Results are name matches only. Firms not listed in the check above have not been searched; use the links to search by hand."
    AFF_ONLY[_a]["completeness"] = [r for r in AFF_ONLY[_a].get("completeness", []) if not r[0].startswith("Company registry")] + ([["Company registry check", "Researched", "ZaubaCorp pages read for the declared firms and their directors; not searched: " + {19: "Sterling Resorts and the co-operative bank (not MCA companies), and the directors of the further companies", 8: "Oracle Builders and the directors of the further companies"}[_a] + ". MCA portal not used."]] if AFF_ONLY[_a].get("completeness") else [])

# ---- Registry network (tree): company -> directors -> their other companies -> their directors -> their other companies ----
def _co(name, note="", info=(), kids=(), cap=4): return dict(t=name, s=note, k="co", info=list(info), kids=list(kids), cap=cap)
def _pe(name, role, info=(), kids=(), kind="pe", cap=4): return dict(t=name, s=role, k=kind, info=list(info), kids=list(kids), cap=cap)
_NM = "Name match only; being listed together is not evidence of any wrongdoing or relationship."
_vmax_dirs = [
    _pe("Tushar Ranjan Mohapatra", "Director (current)", ["Listed as a current director of VMAX Marine Projects."], [_co("Smart Maritime LLP", "Partner from 2016"), _co("Udya Agro Ventures Pvt. Ltd.", "Director from 2022"), _co("Udya Shipping Services Pvt. Ltd.", "Director from 2001"), _co("Lacare Infra Pvt. Ltd.", "Director, ceased 2019")]),
    _pe("Durga Saran Pandey", "Director (current)", ["Listed as a current director of VMAX Marine Projects.", "No other company listed."]),
    _pe("Rajagopal Panigrahi", "Past director, to 2018", ["Ceased as director of VMAX Marine Projects on 20 Jan 2018."], [_co("Mahib Shipping Pvt. Ltd.", "Director from 2008"), _co("Invincible Infratech Pvt. Ltd.", "Director from 2009"), _co("IPSRC Foundation", "Additional director from 2022"), _co("Spice Projects Engineering (India) Pvt. Ltd.", "Managing director, to 2010"), _co("Vighnahar Ship Management and Services Pvt. Ltd.", "Director, ceased 2016"), _co("Integrated-Quality Assessment Services Pvt. Ltd.", "Director, ceased 2012")]),
    _pe("Ashok Kumar Sahu", "Past director, to 2017", ["Ceased as director of VMAX Marine Projects on 29 Sep 2017."], [_co("Norsea Shipping and Logistics Pvt. Ltd.", "Director from 2007"), _co("Pragati Seaways Pvt. Ltd.", "Director from 2011"), _co("Oiloind Global Business Pvt. Ltd.", "Director from 2022"), _co("Essphar Pvt. Ltd.", "Director from 2022"), _co("Niyama Pharmaceuticals Pvt. Ltd.", "Additional director from 2022"), _co("Rapti Gangasagar Infrastructure Pvt. Ltd.", "Director from 2022")]),
    _pe("Lakshmi Narayana Behera", "Past director, to 2017", ["Ceased as director of VMAX Marine Projects on 29 Sep 2017."], [_co("Global Marine Infratech Pvt. Ltd.", "Director, ceased 2010"), _co("Laameer Marine Services Pvt. Ltd.", "Director, ceased 2015")])]
_vmax = _co("VMAX Marine Projects Pvt. Ltd.", "Mumbai · status: Strike", ["Private company, registrar of companies Mumbai, incorporated 16 Nov 2015.", "Registry status on the page: Strike.", "A director of this name (matching the MLA) is shown from 16 Nov 2015 until 29 Sep 2017."], _vmax_dirs, cap=5)
G32 = dict(source="SRC-ZAUBA-MIS", claim_id="CLM-32-corp-registry-mis", root=[
    _co("Marine Integrated Services Pvt. Ltd.", "Active · Goa registrar", ["Private company, registrar of companies Goa, incorporated 24 Apr 2015.", "Status: Active. Paid-up capital Rs 5,00,000. Last annual meeting 30 Sep 2023; last balance sheet filed to 31 Mar 2023.", "Declared in the 2022 affidavit as a shareholding of Rs 3,75,000."], [
        _pe("Venzy Viegas", "Director since 2015", ["Listed as a director since 24 Apr 2015.", "Shown as the MLA by name match only."], [_vmax], kind="mla", cap=3),
        _pe("Shaji Ummer", "Director since 2015", ["Listed as a director since 24 Apr 2015.", "No other company listed."]),
        _pe("Joselan Savio Pereira", "Director since 2015", ["Listed as a director from 1 Jun 2015 (additional director 1 Jun 2015 to 30 Dec 2016).", "No other company listed."])])])
AFF_ONLY[32]["registry_graph"] = G32
_NAG = ["Fit Agro India Pvt. Ltd.", "Karapur Agro Pvt. Ltd."]
_SAW = [_co("NSS Real Estate Developers Pvt. Ltd.", "Director from 2007"), _co("Mannah Logistics and Warehousing Pvt. Ltd.", "Director from 2020"), _co("Ascharya Investments and Trading Co. Pvt. Ltd.", "Director from 2007"), _co("Suvi Financial Services Pvt. Ltd.", "Director from 2007"), _co("Prathmesh Technology Pvt. Ltd.", "Director from 2007"), _co("Perabola Financial Advisory Pvt. Ltd.", "Director from 2007")]
_MIN = [_co(n + " Mining Pvt. Ltd.", "Director from 2015") for n in ("Rachita", "Anixs", "Superstar", "Richway", "Unity", "Aarti", "Bonanza", "Samruddhi")]
_TOR = [_co("Devyang Realty Holdings Pvt. Ltd.", "Director from 2007"), _co("Meridian Estates Pvt. Ltd.", "Director from 2006"), _co("Palmyra Realtors Pvt. Ltd.", "Director from 2006"), _co("Marco Polo Investments and Realtors Pvt. Ltd.", "Director from 2006"), _co("Princess Real Estates Pvt. Ltd.", "Director from 2006"), _co("Sea View Estates Pvt. Ltd.", "Director from 2006"), _co("Golden View Realtors Pvt. Ltd.", "Director from 2006"), _co("Marco Polo Estates Pvt. Ltd.", "Director from 2006"), _co("Vedas Realtors Pvt. Ltd.", "Director, ceased 2014"), _co("Mitzvah Warehousing Pvt. Ltd.", "Director, ceased 2020"), _co("Malhar Realtors Pvt. Ltd.", "Director, ceased 2010")]
_FOUND = "Found through the directors' tables on other registry pages."
G19 = dict(source="SRC-ZAUBA-VC", claim_id="CLM-19-corp-registry", root=[
    _co("Bienvenue Beach Villa Hospitality Pvt. Ltd.", "Active · Mumbai registrar", ["Private company, registrar of companies Mumbai, incorporated 22 May 2015.", "Status: Active."], [
        _pe("Deviya Vishwajit Rane", "Director since 2020 · public representative", ["Listed as a director since 25 Jul 2020.", "Shown as a public representative by name match only (the relative named on this profile)."], [_co("Karapur Estates Pvt. Ltd.", "Director from 2021"), _co("Karapur Agro Pvt. Ltd.", "Director from 2015"), _co("Fit Agro India Pvt. Ltd.", "Director from 2012"), _co("Devaa Fortune Villas Pvt. Ltd.", "Director from 2020"), _co("Bio-Tech Agro Pvt. Ltd.", "Director, ceased 2019")], kind="pub", cap=5),
        _pe("Sushma Vilan Sawant", "Director since 2015", ["Listed as a director since 14 Dec 2015."], [_co("Devyang Realty Holdings Pvt. Ltd.", "Director, ceased 2007")] + _SAW + [_co("Bio-Tech Agro Pvt. Ltd.", "Director, ceased 2007")], cap=3),
        _pe("Satyendra Vithaldas Nagwekar", "Past director, to 2020", ["Ceased on 3 Aug 2020."], [_co("Fit Agro India Pvt. Ltd.", "Director from 2014"), _co("Karapur Agro Pvt. Ltd.", "Director from 2014")] + _SAW, cap=3),
        _pe("Nitin Chunilal Shah", "Past director, to 2015", ["Ceased on 16 Dec 2015."], _MIN + [_co("Devaa Fortune Villas Pvt. Ltd.", "Director, ceased 2015")], cap=3),
        _pe("Heer Nitin Shah", "Past director, to 2015", ["Ceased on 16 Dec 2015."], _MIN + [_co("Devaa Fortune Villas Pvt. Ltd.", "Director, ceased 2015")], cap=3)], cap=5),
    _co("Devaa Fortune Villas Pvt. Ltd.", "Active · Mumbai registrar", ["Private company, registrar of companies Mumbai, incorporated 22 May 2015.", "Status: Active.", "Declared in the 2022 affidavit."], [
        _pe("Deviya Vishwajit Rane", "Director since 2020 · public representative", ["Listed as a director since 25 Jul 2020 (name match only). Her other companies are shown under Bienvenue."], kind="pub"),
        _pe("Vandana Sainath Chari", "Director since 2015", ["Listed as a director since 7 Dec 2015."], [_co("Action Agro (India) Pvt. Ltd.", "Director from 2019"), _co("Bio-Tech Agro Pvt. Ltd.", "Director from 2015"), _co("Caphealthy Pharma Pvt. Ltd.", "Director from 2020"), _co("Vedas Realtors Pvt. Ltd.", "Director from 2015")]),
        _pe("Surendrakumar Radheshyam Soni", "Past director, to 2018", ["Ceased on 20 Mar 2018."], [_co("Vedas Realtors Pvt. Ltd.", "Director from 2015"), _co("Venturepoint Realty Pvt. Ltd.", "Director from 2024")]),
        _pe("Clemex Torres", "Past director, to 2020", ["Additional director until 29 Sep 2018, then director until 3 Aug 2020."], _TOR, cap=5),
        _pe("Nitin Chunilal Shah", "Past director, to 2015", ["Ceased on 11 Dec 2015. His other companies are shown under Bienvenue."]),
        _pe("Heer Nitin Shah", "Past director, to 2015", ["Ceased on 11 Dec 2015. His other companies are shown under Bienvenue."])], cap=6),
    _co("Devyang Realty Holdings Pvt. Ltd.", "Listed · Maharashtra", ["Declared in the 2022 affidavit.", "Company page not read. " + _FOUND], [_pe("Clemex Torres", "Director from 2007", ["Listed as a director since 26 Mar 2007 (his other companies are shown under Devaa)."]), _pe("Sushma Vilan Sawant", "Director, ceased 2007", ["Other companies are shown under Bienvenue."])]),
    _co("Karapur Agro Pvt. Ltd.", "Listed", ["Declared in the 2022 affidavit.", "Company page not read. " + _FOUND], [_pe("Vishwajit Pratapsingh Rane", "Director from 2014; MD 1995 to 2013", ["Found by the full-name director search (name match; the MLA).", "Director from 30 Sep 2014; managing director 11 Sep 1995 to 1 Jul 2013; additional director 4 to 6 Sep 2013."], kind="mla"), _pe("Deviya Vishwajit Rane", "Director from 2015", ["Public representative by name match."], kind="pub"), _pe("Satyendra Vithaldas Nagwekar", "Director from 2014")]),
    _co("Karapur Estates Pvt. Ltd.", "Active · Goa registrar", ["Declared in the 2022 affidavit.", "Private company, registrar of companies Goa, incorporated 1 Jan 1998, status Active. Activity: growing of vegetables, horticultural specialties and nursery products."], [_pe("Vishwajit Pratapsingh Rane", "Director from 1998", ["Found by the full-name director search (name match; the MLA).", "Director from 1 Jan 1998."], kind="mla"), _pe("Deviya Vishwajit Rane", "Director from 2021", ["Director from 29 Oct 2021 (additional director before that). Public representative by name match."], kind="pub"), _pe("Pratapsingh Rane", "Past director, to 2022", ["Ceased on 27 Jan 2022. Same name as the relative named on this profile (name match only)."], [_co("Organic Plantations Pvt. Ltd.", "Director from 2007")], kind="pub"), _pe("Vijayadevi Pratapsingh Rane", "Past director, to 2022", ["Ceased on 27 Jan 2022."], [_co("Organic Plantations Pvt. Ltd.", "Director from 2007")])], cap=4),
    _co("Hawk Agro Pvt. Ltd.", "Strike Off · Goa registrar", ["Found by the full-name director search; not named in the affidavit rows read for this profile.", "Private company, registrar of companies Goa, incorporated 14 Aug 2006, registry status: Strike Off. Activity: agricultural and animal husbandry services."], [_pe("Vishwajit Pratapsingh Rane", "Director from 2006", ["Director from 14 Aug 2006 (name match; the MLA)."], kind="mla"), _pe("Hemant Sharma", "Director from 2006", ["Listed as a director from 14 Aug 2006."], [_co("Hyperbola Realty Management Pvt. Ltd.", "Director from 2009"), _co("Brocolli Realty (Goa) Pvt. Ltd.", "Director from 2009"), _co("Brotu Designs Pvt. Ltd.", "Director from 2011"), _co("Karapur Agro Pvt. Ltd.", "Director, ceased 2016"), _co("Fit Agro India Pvt. Ltd.", "Director, ceased 2016"), _co("Brat Agro Pvt. Ltd.", "Director, ceased 2017"), _co("Hexven Iron Trading Pvt. Ltd.", "Director, ceased 2018"), _co("Haizelnut Sweet Caterers and Ice Cream Pvt. Ltd.", "Director, ceased 2021"), _co("Goa Organics Pvt. Ltd.", "Director, ceased 2013"), _co("Handsel (Goa) Pvt. Ltd.", "Director, ceased 2013"), _co("Adroit Wealth Advisory Pvt. Ltd.", "Director, ceased 2012"), _co("Parabola Land and Holdings Pvt. Ltd.", "Director, ceased 2013"), _co("Parabola Land Management Pvt. Ltd.", "Director, ceased 2013")], cap=4)], cap=3),
    _co("Meridian Estates Pvt. Ltd.", "Listed", ["Declared in the 2022 affidavit (also spelled Meridian Estate).", "Company page not read. " + _FOUND], [_pe("Clemex Torres", "Director from 2006")]),
    _co("Palmyra Realtors Pvt. Ltd.", "Listed", ["Declared in the 2022 affidavit.", "Company page not read. " + _FOUND], [_pe("Clemex Torres", "Director from 2006")]),
    _co("Vedas Realtors Pvt. Ltd.", "Listed", ["Declared in the 2022 affidavit.", "Company page not read. " + _FOUND], [_pe("Vandana Sainath Chari", "Director from 2015"), _pe("Surendrakumar Radheshyam Soni", "Director from 2015"), _pe("Clemex Torres", "Director, ceased 2014")])])
AFF_ONLY[19]["registry_graph"] = G19
for _c in CLAIMS:
    if _c["claim_id"] == "CLM-19-corp-registry":
        _c["value"] = "All eight firms declared in the affidavit that were searched have a registry entry (Bienvenue Beach Villa Hospitality, Devaa Fortune Villas, Devyang Realty Holdings, Karapur Agro, Karapur Estates, Meridian Estates, Palmyra Realtors, Vedas Realtors); the first three are registered in Maharashtra. Deviya Vishwajit Rane (a public representative, by name) is listed as a director of Bienvenue, Devaa, Karapur Estates and Karapur Agro. Co-directors and their other companies are in the network graph. Early name searches returned 0 records for five of these, so they missed existing entries; the directors' tables on other registry pages show the entries."
        _c["note"] = "Matched by name only; being named as a director is not a finding about anyone. Directors of Karapur, Meridian, Palmyra, Vedas and Devyang were taken from other pages' tables; those company pages were not read."
AFF_ONLY[19]["registry"] = [dict(entity="Bienvenue Beach Villa Hospitality; Devaa Fortune Villas; Devyang Realty Holdings; Karapur Agro; Karapur Estates", result="Listed. Deviya Vishwajit Rane (public representative, by name) is among the directors of most of them", claim_id="CLM-19-corp-registry", source="SRC-ZAUBA-VC"), dict(entity="Meridian Estates; Palmyra Realtors; Vedas Realtors", result="No record found in name searches", claim_id="CLM-19-corp-registry", source="SRC-ZAUBA-VC")]

_by[17]["corporate"]["registry_note"] = "ZaubaCorp name searches (opened in the browser pane, 22 Dec 2026): Gomanchal Dairy Farming Co-op. Society: no matching record (the only near name is an unrelated 2024 company in Karnataka). Bicholim Urban Co-op. Bank: 0 records. Co-operative societies and banks register with the state registrar, not the Ministry of Corporate Affairs, so no match is expected. HDFC Securities Limited exists as a company, but the affidavit lists it as a securities account, so no directors were pulled. The spouse's mutual funds are not companies. A director search under his full name found six listings under one director number, shown in the graph above."
# ---- Sanquelim: director search under the MLA's full name ----
_zs = A / "corp/zauba_sawant_fullname.txt"
src("SRC-ZAUBA-SAWANT", title="ZaubaCorp director search and company page: Pramod Pandurang Sawant", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/directorsearchresults/PRAMOD-PANDURANG-SAWANT",
    tier=3, category="Aggregator", retrieved=mt(_zs), published=None, content_hash=sha(_zs), archive="archive/corp/zauba_sawant_fullname.txt", method="Public pages opened in the browser pane (no login, no CAPTCHA); text extract saved", locator="Director search results; LLP page",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data. The director's own page returned a server error, so roles and dates were not read, except for the LLP page. Identification as the MLA rests on the shared director number and the Goa state corporations, not on a document.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-17-corp-registry-fullname", 17, "Company-registry director search under the MLA's full name", "Six listings under one director number. State-owned (by registry number): EDC Limited (director from 29 Feb 2024), Goa Electronics Limited (director from 26 Apr 2023; earlier directorship ceased 27 Jan 2022), Goa State Infrastructure Development Corporation Limited (nominee director from 25 Apr 2019; earlier entries ceased 2013 and 2022) and Sewerage & Infrastructural Development Corporation of Goa Limited (nominee director from 4 Jun 2024). Private: Laffadar Space Infra LLP (Mumbai, incorporated 10 Nov 2022; partner from 7 Dec 2022, ongoing) and Farmboss Agritech Private Limited (Goa, 2022; directorship ceased 28 Mar 2023).", ["SRC-ZAUBA-SAWANT"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Identified as the MLA by the project's editor because the same director number is attached to several Goa government companies; no document confirms it. The two private entries began after the affidavit's 31 Mar 2021 figures date, so their absence from the affidavit is not an omission. Being listed is not a finding about anyone.")
_G17 = dict(source="SRC-ZAUBA-SAWANT", claim_id="CLM-17-corp-registry-fullname", root=[
    _co("EDC Limited", "State govt company · Goa", ["State government company, registrar of companies Goa, incorporated 12 Mar 1975, status Active.", "Listed as a director from 29 Feb 2024 (name and director-number match; identified by the project's editor)."], [
        _pe("Pramod Pandurang Sawant", "Director from 2024", ["Director from 29 Feb 2024."], kind="mla"),
        _pe("Bhalchandra Shrikant Pai Angle", "Managing director from 2022", ["Listed as managing director from 1 May 2022."]), _pe("Manish Pal", "Nominee director from 2022", ["Listed as nominee director from 12 Apr 2022."]),
        _pe("Lalita Correia Afonso", "Director from 2019"), _pe("Santosh Ravindranath Kenkre", "Director from 2019"), _pe("Purushottam Raya Pednekar", "Director from 2015"), _pe("Ralph Andre De Sousa", "Director from 2015"), _pe("Shivprasad Vassudev Manerker", "Director from 2019"), _pe("Sandip Padmanabh Bhandare", "Director from 2015")], cap=4),
    _co("Goa Electronics Limited", "State govt company · Goa", ["State government company (by its registry number), registered in Goa.", "Listed as a director from 26 Apr 2023, ongoing; an earlier directorship ceased on 27 Jan 2022."]),
    _co("Goa State Infrastructure Development Corporation Ltd.", "State govt company · Goa", ["State government company (by its registry number), registered in Goa.", "Listed as nominee director from 25 Apr 2019, ongoing. Earlier entries: additional director (ceased 4 Sep 2013) and director (ceased 27 Jan 2022)."]),
    _co("Sewerage & Infrastructural Development Corporation of Goa Ltd.", "State govt company · Goa", ["State government company (by its registry number), registered in Goa.", "Listed as nominee director from 4 Jun 2024, ongoing."]),
    _co("Laffadar Space Infra LLP", "Active · Mumbai · incorporated Nov 2022", ["Limited liability partnership, registrar Mumbai I, incorporated 10 Nov 2022, status Active.", "Listed as a partner from 7 Dec 2022, ongoing (the MLA, identified by the project's editor). This is after the date of the affidavit's figures (31 Mar 2021) and after the January 2022 filing.", "Other designated partner listed: Chandan Narsinha Chari."], [_pe("Chandan Narsinha Chari", "Designated partner", ["Listed as the other designated partner. Other companies not read."])]),
    _co("Farmboss Agritech Pvt. Ltd.", "Goa company · 2022 (from CIN)", ["Private company registered in Goa in 2022 (from its registry number CIN U01100GA2022PTC015643).", "Listed as a director whose directorship ceased on 28 Mar 2023. The company's own page returned a server error, so its other directors were not read."])])
_by[17]["corporate"]["graph"] = _G17; _by[17]["corporate"]["hasGraph"] = True
_by[17]["corporate"]["registry"] = [dict(entity="Director search: Pramod Pandurang Sawant", result="Six listings under one director number (four Goa state corporations, one Mumbai LLP, one private company)", claim_id="CLM-17-corp-registry-fullname", source="SRC-ZAUBA-SAWANT")]

claim("CLM-19-corp-registry-fullname", 19, "Company-registry director search under the MLA's full name", "Three listings under director number 02478004: Karapur Estates Pvt Ltd (director from 1998), Hawk Agro Pvt Ltd (director from 2006) and Karapur Agro Pvt Ltd (director from 2014; managing director 1995 to 2013). Hawk Agro is not among the firms named in the affidavit rows read for this profile.", ["SRC-ZAUBA-VC"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Name match on the full name; company pages for these three were not read. Being listed as a director is not a finding about anyone.")
_FN = "A director search under his full name (ZaubaCorp, 22 Dec 2026) returned 0 records."
AFF_ONLY[8]["registry_note"] += " " + _FN
AFF_ONLY[10]["registry_note"] = "Company-registry check: the only declared holding is Cipla Ltd, a listed company held by the spouse, so there is no private firm to search. A director search under his full name (ZaubaCorp, 22 Dec 2026) returned 0 records. Name searches only; the MCA portal was not used."
AFF_ONLY[10]["completeness"] = [r for r in AFF_ONLY[10].get("completeness", []) if not r[0].startswith("Company registry")] + [["Company registry check", "Researched", "Director search under the full name: 0 records; no private firm declared."]]
_by[3]["corporate"]["registry_note"] = "A director search under the name Chandrakant Shetye (ZaubaCorp, 22 Dec 2026) returned 25 near-name records and none with exactly that name, so nothing is attributed to him."
_by[16]["corporate"]["registry_note"] = "A director search under the full name Premendra Vishnu Shet (ZaubaCorp, 22 Dec 2026) returned 0 records; searches under a shorter spelling were not run."

exec(compile(open(ROOT / "pipeline/light_profiles.py", encoding="utf8").read(), "light_profiles.py", "exec"))
# Canacona: 2012 declaration (MyNeta candidate 56, same name, party and constituency; the page links the 2022 declaration) beside the 2022 ECI affidavit totals (candidate + spouse)
_nc, _as, _li, _t12 = _mn_page("archive/myneta/goa2012_cand56.html")
src("SRC-MN-2012-56", title="MyNeta: Ramesh Tawadkar - affidavit information, Goa 2012", publisher="Association for Democratic Reforms (ADR) / MyNeta.info", url=MN_URL[2012] % 56, tier=3, category="Secondary (documented civil-society research)",
    retrieved=mt(ROOT / "archive/myneta/goa2012_cand56.html"), published=None, content_hash=sha(ROOT / "archive/myneta/goa2012_cand56.html"), archive="archive/myneta/goa2012_cand56.html", method="HTTP fetch of the public candidate page (read as text)",
    reliability="ADR summary of the candidate's self-declared affidavit, re-keyed by ADR. The ECI PDF for 2012 was not retrieved. Same name, party and constituency as the 2022 winner; identity by name and constituency only.", reuse="Cite and link; do not mirror full pages", verified_on="2026-12-23")
AFF_ONLY[40]["earlier"] = [dict(year=2012, party="Bharatiya Janata Party", assets=_as, liabilities=_li, cases=_nc, declared_cases=_nc, case_detail=None, source="SRC-MN-2012-56"),
    dict(year=2022, party="Bharatiya Janata Party", assets=7758817 + 8719808, liabilities=3201496 + 872700, cases=1, declared_cases=1, case_detail=None, source="SRC-ECI-AFF-TAWADKAR")]
AFF_ONLY[40]["earlier_affidavits_note"] = "The 2012 figures are from MyNeta (ADR) and the 2022 figures are the candidate and spouse totals from the ECI affidavit; MyNeta also adds dependants, so totals are not strictly like-for-like. A 2017 declaration was not found: he was denied the party ticket that year (Wikipedia) and the 2017 candidate list was not searched."
claim("CLM-40-earlier-affidavits", 40, "Earlier declared wealth, liabilities and cases (2012) from MyNeta", f"2012: assets Rs {_as:,}, liabilities Rs {_li:,}, {_nc} declared case(s)", ["SRC-MN-2012-56"], "Single-source reported", "2026-12-23", desc="Totals as shown on the MyNeta candidate page for the 2012 election", note="Secondary source (ADR re-keying of the affidavit); the ECI PDF for 2012 was not retrieved.")
json.dump(dict(sources=SOURCES, claims=CLAIMS), open(ROOT / "backend/claims_seed.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
for _ac_, _dq_ in DEPTQ.items():
    if _ac_ in AFF_ONLY: AFF_ONLY[_ac_].setdefault("dept_questions", _dq_)
PAYLOAD = dict(prs=PRS, legislature=LEG, events=EVENTS, directory=DIRECTORY, council=COUNCIL, built="2026-12-22", sources=SOURCES, constituencies=CONSTS, geometry=feats,
               completeness=COMPLETENESS, map_source="SRC-GEO-MARMA", affidavit_only=AFF_ONLY, dept_questions=DEPTQ)
(ROOT / "web/data.js").write_text("window.GN_DATA = " + json.dumps(PAYLOAD, indent=1, ensure_ascii=False) + ";", encoding="utf8")
for c in CONSTS:
    print(c["ac_no"], c["name"], c["mla"], c["party"], c["recv"], c["margin"], [f["status"] for f in c["facts"]][5], len(c["committees"]))
