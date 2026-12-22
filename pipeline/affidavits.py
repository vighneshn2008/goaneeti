"""Parse archived MyNeta (ADR) affidavit-summary pages. Values are as declared in affidavits and
re-keyed by ADR volunteers; the original ECI affidavit PDF is the primary source (link still to be attached)."""
import re, json, hashlib, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "archive/myneta"

def text(p):
    t = p.read_text(encoding="utf8", errors="ignore")
    t = re.sub(r"<(script|style)[\s\S]*?</\1>", "", t)
    t = re.sub(r"&nbsp;?", " ", re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)

def money(s):  # strip "17 Crore+" style helper text, return list of Nil/ints
    s = re.sub(r"\d+\s+(Crore|Lacs|Thou)\+", " ", s)
    return [0 if x == "Nil" else int(x.replace(",", "")) for x in re.findall(r"Nil|\d[\d,]*\d|\d", s)]

COLS = ["self", "spouse", "huf", "dependent1", "dependent2", "dependent3"]

def row(s, label, stop=250):
    i = s.find(label)
    if i < 0: return None
    seg = s[i + len(label): i + len(label) + stop]
    seg = re.split(r"Disclaimer|Totals|Gross|ii |Details", seg)[0]
    v = money(seg)
    if len(v) < 7: return None
    return dict(zip(COLS, v[:6]), total=v[6])

def parse(path, year, cid):
    s = text(path)
    head = re.search(r"^(.*?)\((.*?)\(([A-Z]+)\)\):Constituency- (.*?)\(", s)
    out = dict(year=year, candidate_id=cid, file=str(path.relative_to(ROOT)).replace("\\", "/"),
               sha256=hashlib.sha256(path.read_bytes()).hexdigest(), name=head.group(1).strip() if head else None,
               party=head.group(2).strip() if head else None)
    m = re.search(r"Age: (\d+)", s); out["age"] = int(m.group(1)) if m else None
    m = re.search(r"Self Profession: (.*?) Spouse Profession: (.*?) (?:Other Elections|Print Profile)", s)
    out["profession_self"], out["profession_spouse"] = (m.group(1), m.group(2)) if m else (None, None)
    m = re.search(r"Category: (Post Graduate|Graduate Professional|Graduate|Doctorate|12th Pass|10th Pass|8th Pass|5th Pass|Literate|Illiterate|Others|Not Given)", s); out["education_category"] = m.group(1) if m else None
    m = re.search(r"Assets: Rs (\d[\d,]*)\D.*?Liabilities: Rs (\d[\d,]*)", s)
    out["total_assets"], out["total_liabilities"] = (int(m.group(1).replace(",", "")), int(m.group(2).replace(",", ""))) if m else (None, None)
    m = re.search(r"Crime-O-Meter (No criminal cases|Number of Criminal Cases: ?(\d+))", s)
    out["declared_cases"] = 0 if (m and m.group(1).startswith("No")) else (int(m.group(2)) if m else None)
    out["convictions_declared"] = ("No Cases" in s[s.find("Cases where convicted"):s.find("Cases where convicted") + 200]) if "Cases where convicted" in s else None
    out["movable"] = row(s, "Total Value (as per Affidavit)")
    out["immovable"] = row(s, "Total Current Market Value of (i) to (v) (as per Affidavit)")
    out["liabilities"] = row(s, "Grand Total of Liabilities (as per affidavit)") or row(s, "Total of Liabilities (as per affidavit)")
    cats = {}
    imm = s[s.find("Details of Immovable"):s.find("Total Current Market Value")]
    for name, pat in (("agricultural_land", "i Agricultural Land"), ("non_agricultural_land", "ii Non Agricultural Land"),
                      ("commercial_buildings", "iii Commercial Buildings"), ("residential_buildings", "iv Residential Buildings"),
                      ("other", "v Others")):
        i = imm.find(pat)
        if i >= 0: cats[name] = i
    order = sorted(cats.items(), key=lambda kv: kv[1]); sub = {}
    for k, (name, i) in enumerate(order):
        seg = imm[i: order[k + 1][1] if k + 1 < len(order) else len(imm)]
        m = re.findall(r"(?:Nil ){0,5}Rs ([\d,]+) \d+ (?:Crore|Lacs|Thou)\+|Rs ([\d,]+) ", seg)
        tail = re.findall(r"Rs ([\d,]{4,})", seg)
        sub[name] = dict(subtotal=int(tail[-1].replace(",", "")) if tail else None, items=len(re.findall(r"Purchase Date", seg)))
    out["immovable_by_category"] = sub
    itr = {}
    ip = s[s.find("Details of PAN"):s.find("Data Readability")]
    for who in ("self", "spouse"):
        m = re.search(rf"{who} [YN] .*?(?= spouse | huf )" if who == "self" else r"spouse [YN] .*?(?= huf )", ip)
        if m:
            itr[who] = {a: int(b.replace(",", "")) for a, b in re.findall(r"(\d{4} - \d{4}) \*\* Rs ([\d,]+)", m.group(0))}
    out["itr_income"] = itr
    return out

if __name__ == "__main__":
    SPEC = [("goa2022_cand227", 2022, 227), ("goa2022_cand44", 2022, 44), ("goa2022_cand157", 2022, 157),
            ("goa2017_cand35", 2017, 35), ("goa2012_cand22", 2012, 22),
            ("goa2022_cand177", 2022, 177), ("goa2017_cand170", 2017, 170), ("goa2012_cand73", 2012, 73)]
    res = [parse(RAW / f"{n}.html", y, c) for n, y, c in SPEC]
    json.dump(res, open(ROOT / "archive/myneta/parsed.json", "w"), indent=1)
    for r in res:
        print(r["year"], r["name"], r["party"], r["total_assets"], r["total_liabilities"], r["declared_cases"], r["education_category"])
        print("  mov", r["movable"], ); print("  imm", r["immovable"]); print("  liab", r["liabilities"])
        print("  cats", {k: v["subtotal"] for k, v in r["immovable_by_category"].items()}, "itr", {k: list(v.items())[:2] for k, v in r["itr_income"].items()})
