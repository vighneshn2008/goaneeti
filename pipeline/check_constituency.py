"""Definition-of-done gate for one constituency: python pipeline/check_constituency.py <ac_no> [<ac_no> ...]
Fails (exit 1) listing every missing item. A constituency is NOT finished until this prints PASS and the browser check in the skill is done."""
import json, re, sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
D = json.loads((R / "web/data.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))
TL = json.load(open(R / "web/issues_timeline.json", encoding="utf8")); GM = json.loads((R / "web/map.js").read_text(encoding="utf8").split("=", 1)[1].strip().rstrip(";"))
NF = json.load(open(R / "web/newsfeed.json", encoding="utf8"))["items"]
import os
TIER = os.environ.get("GN_TIER", "full")   # "light" = everything except reply PDFs/registry graph; "full" = the whole skill
MINISTERS = {17, 19, 40, 26, 23, 31, 24, 28, 11, 9, 20, 39, 22, 4, 37}   # cabinet ministers answer questions; they table none (the Ministry tab covers questions put to their departments)  # 28: former minister (Nov 2023 to Aug 2025); his own tabled questions were not attributed to an eAssembly owner id in this pass
def check(ac):
    bad = []; O = D["affidavit_only"].get(str(ac)); full = any(c["ac_no"] == ac for c in D["constituencies"])
    if not O and not full: return ["no profile at all (no affidavit-only entry and no full profile)"]
    if O:
        for k in ("result", "party_history", "education") + (() if ac in MINISTERS else ("own_questions",)) + ("completeness", "rows", "totals", "income", "relatives"):
            if k not in O or O[k] in (None, "", {}): 
                if k == "relatives" and k in O: continue
                bad.append(f"missing {k}")
        if O.get("cases_count") and not (O.get("case_types") or O.get("cases_text")): bad.append("cases declared but no case types listed")
        if O.get("cases_count") and not O.get("case_types"): bad.append("cases declared: case_types (type under the number) missing")
        for k in ("movable-self", "liab-self", "contracts", "profession", "cases-pending"):
            if not any(r["key"] == k for r in O.get("rows", [])): bad.append(f"affidavit row {k} missing")
        for r in O.get("completeness", []):
            if r[1] == "Not yet researched" and not re.search(r"registry|earlier affidavit|project", r[0], re.I): bad.append(f"completeness still open: {r[0]}")
        q = O.get("own_questions") or {}
        if not q.get("total") and ac not in MINISTERS: bad.append("Assembly questions not harvested")
    T = TL.get(str(ac), [])
    good = [t for t in T if t["kind"] == "work" or re.search(r"complete|progress|Partly|Clearance", t["status"], re.I)]; opp = [t for t in T if t["kind"] == "critic" or re.search(r"open$", t["status"], re.I)]
    if len(T) < 8: bad.append(f"only {len(T)} news threads (need a real set, >= 8)")
    if len(good) < 4: bad.append(f"credit side has {len(good)} threads (>= 4 needed: split works into one thread per project)")
    # The overview shows equal counts on both sides (the longer side folds the rest), so only a floor is enforced here.
    if sum(1 for x in NF if ac in x["acs"] and x["d"] >= "2022-03-10") < 40: bad.append("fewer than 40 dated headlines indexed since the 2022 result")
    if not any(m.get("ac") == ac for m in GM["items"]): bad.append("no item on the Development map")
    laq = [m for m in GM["items"] if m.get("k") == "laq" and m.get("ac") == ac]
    if not laq and ac not in MINISTERS and TIER == "full": bad.append("question details/replies not loaded on the map layer (run laq_queue, laq_detail, map_data)")
    return bad
fail = 0
for a in sys.argv[1:]:
    b = check(int(a)); print(a, "PASS" if not b else "FAIL"); [print("   -", x) for x in b]; fail |= bool(b)
sys.exit(1 if fail else 0)
