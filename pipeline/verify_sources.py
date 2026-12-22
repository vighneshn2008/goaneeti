"""Source verification: for every registered source check (1) a well-formed https URL, (2) the archived copy exists and matches its SHA-256 (when the archive is present locally),
(3) the live URL still answers (polite, one request at a time; Cloudflare-protected ZaubaCorp and token-based ECI portal pages are not re-fetched).
Writes web/source_check.json.  A dead link does not make a figure wrong (the archived copy is the evidence) but is reported."""
import json, hashlib, pathlib, time, urllib.request, urllib.parse, datetime, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
S = json.load(open(ROOT / "backend/claims_seed.json", encoding="utf8"))["sources"]
SKIP = ("zaubacorp.com", "affidavit.eci.gov.in")
out = []; last = {}
for sid, v in sorted(S.items()):
    u = v.get("url") or ""; r = dict(id=sid, url=u, title=v.get("title"), tier=v.get("tier"))
    pu = urllib.parse.urlparse(u); r["url_ok"] = pu.scheme == "https" and bool(pu.netloc)
    a = v.get("archive")
    if a and (ROOT / a).exists() and (ROOT / a).is_file():
        r["archive"] = "present"; r["hash_match"] = hashlib.sha256((ROOT / a).read_bytes()).hexdigest() == v.get("content_hash")
    else: r["archive"] = "not on this machine" if a else "none"
    host = pu.netloc
    if any(h in host for h in SKIP) or not r["url_ok"]: r["live"] = "not re-fetched (protected portal)" if r["url_ok"] else "bad url"
    else:
        w = 2.0 - (time.time() - last.get(host, 0)); w > 0 and time.sleep(w); last[host] = time.time()
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "GoaNeeti-research/0.1"}); resp = urllib.request.urlopen(req, timeout=25); r["live"] = resp.status
        except urllib.error.HTTPError as e: r["live"] = e.code
        except Exception as e: r["live"] = "error: " + type(e).__name__
    out.append(r); print(sid, r.get("live"), r.get("hash_match"), flush=True)
bad = [x for x in out if not x["url_ok"] or x.get("hash_match") is False or (isinstance(x["live"], int) and x["live"] >= 400) or str(x["live"]).startswith("error")]
json.dump(dict(generated=datetime.datetime.utcnow().isoformat() + "Z", total=len(out), hash_mismatch=sum(1 for x in out if x.get("hash_match") is False), live_failed=sum(1 for x in out if isinstance(x["live"], int) and x["live"] >= 400 or str(x["live"]).startswith("error")), results=out), open(ROOT / "web/source_check.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("TOTAL", len(out), "PROBLEMS", len(bad)); [print(" ", x["id"], x["live"], x.get("hash_match")) for x in bad]
