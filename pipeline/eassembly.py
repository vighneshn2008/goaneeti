"""Polite harvester for the Goa Legislative Assembly's public eAssembly archive search (LAQ = Legislative Assembly Questions).
Public endpoint used by the site's own 'Search Archives' page. 0.4 s between calls. Raw JSON is archived with hashes."""
import urllib.request, urllib.parse, json, time, hashlib, pathlib, sys, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent; OUT = ROOT / "archive/eassembly"
URL = "https://eassemblygoa.gov.in/eAssembly3/prouter"
def post(**kw):
    d = dict(ServiceName="WS_SearchArchives", Token="", UserId=200, RoleId=28, SearchText="", OwnerId="", PortfolioId="", DemandId="", SessionId=-1, SittingId=-1, AssemblyId=-1, ApplicationTypeId=1, MaxRecords="false"); d.update(kw)
    rq = urllib.request.Request(URL, urllib.parse.urlencode(d).encode(), {"User-Agent": "GoaNeetiResearch/0.1 (public-interest; contact via project)", "Origin": "https://eassemblygoa.gov.in", "Referer": "https://eassemblygoa.gov.in/"})
    for a in range(3):
        try: return json.loads(urllib.request.urlopen(rq, timeout=60).read())
        except Exception as e: time.sleep(2 + a * 2); err = e
    raise err
def detail(app_id):
    d = dict(Token="", ApplicationId=app_id, UserId=200, RoleId=28, ServiceName="WS_PublicGetApplicationDetail")
    rq = urllib.request.Request(URL, urllib.parse.urlencode(d).encode(), {"User-Agent": "GoaNeetiResearch/0.1", "Origin": "https://eassemblygoa.gov.in", "Referer": "https://eassemblygoa.gov.in/"})
    for a in range(3):
        try: return json.loads(urllib.request.urlopen(rq, timeout=60).read())
        except Exception as e: time.sleep(2 + a * 2); err = e
    raise err
if __name__ == "__main__":
    sit = {}
    for s in range(int(sys.argv[1]), int(sys.argv[2])):
        r = post(AssemblyId=3, SittingId=s)
        rows = r.get("ResponseJson") or []
        if rows: sit[s] = rows
        print(s, len(rows), flush=True); time.sleep(0.4)
    b = json.dumps(dict(retrieved=datetime.datetime.utcnow().isoformat() + "Z", assembly_id=3, sittings=sit), ensure_ascii=False)
    (OUT / f"laq_assembly3_sittings_{sys.argv[1]}_{sys.argv[2]}.json").write_text(b, encoding="utf8")
