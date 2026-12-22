"""Helper for light-tier affidavit JSONs: python -c 'from mk_aff import mk' ; mk(slug, ac, ac_name, candidate, party, pid, uploaded, pdf, pages, rows, **fields)."""
import json, hashlib, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
FIN = ["income-self", "income-spouse", "movable-self", "movable-spouse", "immovable-self", "immovable-spouse", "liab-self", "liab-spouse", "bank-loan", "loans-self", "loans-spouse", "other-liab", "other-assets", "debtors"]
def mk(slug, ac, ac_name, cand, party, pid, uploaded, pdf, pages, rows, income, totals, loans_ref, edu, cases_count, cases_text, case_types=(), shares=None, loan_lenders=None, extra_entities=(), notes=(), about_extra=""):
    sha = hashlib.sha256((ROOT / pdf).read_bytes()).hexdigest()
    R = [dict(key=k, label=l, value=v, excerpt=e, page=p, **({"who": w} if w else {})) for (k, l, v, e, p, w) in rows]
    d = dict(_about=f"Figures read from the scanned page images of the candidate's 2022 Form 26 affidavit (portal id {pid}; uploaded {uploaded}). A person has not yet verified them. Private details (addresses, PAN, phone, e-mail, account and policy numbers, vehicle registrations, dependants' names, the spouse's name) are deliberately left out. Values as at 31 Mar 2021 unless stated. {about_extra}".strip(),
        ac_no=ac, ac=ac_name, candidate=cand, party=party, uploaded=uploaded,
        source=dict(title=f"ECI Candidate Affidavit portal: Form 26 affidavit, {ac_name}, 2022 (portal id {pid}; uploaded {uploaded})", archive=pdf, sha256=sha, pages=pages, downloaded="2026-12-22", method="Authorised public download from the ECI affidavit portal (no login or CAPTCHA)"),
        cases_count=cases_count, cases_text=cases_text, case_types=list(case_types), income=income, totals=totals, loan_lenders=loan_lenders or dict(self={}, spouse={}), shares=shares or {}, extra_entities=list(extra_entities),
        notes=list(notes), rows=R, finance_keys=FIN, loans_ref=loans_ref, education=edu)
    out = ROOT / f"pipeline/data/{slug}_affidavit_2022.json"; json.dump(d, open(out, "w", encoding="utf8"), ensure_ascii=False, indent=1); return out
