"""Named facilities and projects that questions, works and answers refer to, with a regex for the text that names them and an OpenStreetMap lookup.
A facility gets a pin only when OpenStreetMap returns a feature of that name inside Goa; otherwise it is listed without a pin. Village or constituency centres are never used as a stand-in."""
import json, re, time, pathlib, urllib.request, urllib.parse
HERE = pathlib.Path(__file__).parent; CACHE = HERE / "data/facility_osm.json"
F = [  # id, name, kind, Nominatim query, token the result's name must contain, regex over the item text
 ("mayem-lake", "Mayem Lake", "Lake / tourism", "Mayem Lake, Bicholim", "mayem", r"mayem lake"),
 ("gothneshwar-lake", "Gothneshwar Lake, Chimulwada", "Lake", "Gothneshwar lake, Mayem, Goa", "gothneshwar", r"gothneshwar lake"),
 ("kudchirem-lake", "Kudchirem Lake", "Lake", "Kudchirem lake, Goa", "kudchire", r"kudchire"),
 ("lamgao-lake", "Lamgao Lake", "Lake", "Lamgao lake, Bicholim", "lamgao", r"lake at lamgao"),
 ("mayem-phc", "Primary Health Centre, Mayem", "Health centre", "Primary Health Centre Mayem, Goa", "mayem", r"(primary|public) health cent\w+ (at )?mayem|health cent\w+ mayem,? bicholim"),
 ("naroa-shc", "Sub Health Centre, Naroa", "Health centre", "Sub Health Centre Naroa, Goa", "naroa", r"health centre at naroa"),
 ("bicholim-chc", "Community Health Centre, Bicholim", "Hospital", "Community Health Centre Bicholim", "bicholim", r"community health cent\w+.{0,12}bicholim|chc.{0,6}bicholim|bicholim.{0,8}\bchc"),
 ("bicholim-police", "Bicholim Police Station", "Police station", "Bicholim Police Station, Goa", "police", r"bicholim police station|police station.{0,8}bicholim"),
 ("bicholim-market", "Bicholim Municipal Market", "Market", "Bicholim Municipal Market, Goa", "market", r"municipal market.{0,35}bicholim|bicholim.{0,25}market"),
 ("bicholim-bus", "Bicholim Bus Stand (Kadamba)", "Bus stand", "Bicholim Bus Stand, Goa", "bicholim", r"bus stand at bicholim|bicholim bus stand|kadamba bus stand|ktc bus stand"),
 ("shivaji-ground", "Chatrapati Shivaji Maharaj Ground, Bicholim", "Sports ground", "Shivaji Maharaj Ground Bicholim", "shivaji", r"shivaji maharaj ground"),
 ("bicholim-court", "Bicholim Court", "Court", "Court Bicholim, Goa", "court", r"bicholim court"),
 ("bicholim-fire", "Fire Station, Bicholim", "Fire station", "Fire Station Bicholim, Goa", "fire", r"fire station (at|in) bicholim|fire station.{0,6}bicholim"),
 ("bicholim-highschool", "Government High School, Bicholim", "School", "Government High School Bicholim", "high school", r"government high school.{0,8}bicholim|high school bicholim"),
 ("bicholim-library", "Government Library, Bicholim", "Library", "Government Library Bicholim", "librar", r"government library.{0,25}bicholim|library premises.{0,15}bicholim"),
 ("mulgao-vet", "Veterinary Hospital, Mulgao", "Hospital", "Veterinary Hospital Mulgao, Goa", "veterin", r"veterin\w+ hospital.{0,12}mulgao"),
 ("sanquelim-fort", "Sanquelim Fort", "Fort / heritage", "Sanquelim Fort, Goa", "fort", r"sanquelim fort"),
 ("sanquelim-bus", "Sanquelim Bus Stand", "Bus stand", "Sanquelim Bus Stand, Goa", "sanquelim", r"sanquelim.{0,60}bus stand|bus stand.{0,40}sanquelim"),
 ("sanquelim-hospital", "Sanquelim Hospital", "Hospital", "Sanquelim Hospital, Goa", "sanquelim", r"sanquelim hospital"),
 ("advalpale-sports", "Advalpale Sports Complex", "Sports complex", "Advalpale sports complex, Goa", "advalpal", r"advalpal"),
 ("salvador-bridge", "Salvador do Mundo bridge (Chodan)", "Bridge", "Chodan Salvador do Mundo bridge", "salvador", r"salvador.{0,4}do.{0,4}mundo bridge|chodan.{0,25}bridge"),
 ("salaulim-dam", "Salaulim Dam", "Dam", "Salaulim Dam, Goa", "salaulim", r"salaulim dam"),
 ("gmc-bambolim", "Goa Medical College, Bambolim", "Hospital", "Goa Medical College Bambolim", "medical", r"goa medical college"),
 ("asilo-mapusa", "North Goa District Hospital (Asilo), Mapusa", "Hospital", "North Goa District Hospital Mapusa", "hospital", r"north goa district hospital"),
 ("ferry-sarmanas", "Ferry point, Sarmanas-Piligao", "Ferry", "Piligao ferry, Goa", "ferry", r"ferry.{0,40}(sarman|pilgao|piligao|tonca)|(sarman|pilgao|piligao).{0,30}ferry"),
 ("ferry-ribandar", "Ribandar-Chodan ferry point", "Ferry", "Ribandar ferry point, Goa", "ferry", r"ribandar.{0,30}(ferry|feery)|chodan.{0,15}(ferry|feery)|ferry (ramp |point )?(at )?(ribandar|chodan)"),
 ("ferry-chorao", "Chorao-Pomburpa ferry ramp", "Ferry", "Chorao ferry, Goa", "ferry", r"chorao.{0,12}(pomburpa )?ferry|ferr\w+ (operating )?in chorao"),
 ("ferry-betim", "Betim ferry ramp", "Ferry", "Betim ferry, Goa", "ferry", r"betim ferry|ferry (point|ramp).{0,8}betim"),
]
def lookup(force=False):
    cache = json.load(open(CACHE, encoding="utf8")) if CACHE.exists() else {}
    for fid, name, kind, q, tok, rx in F:
        if fid in cache and not force: continue
        u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(dict(q=q, format="jsonv2", limit=5, viewbox="73.6,15.8,74.4,14.8", bounded=1, countrycodes="in"))
        r = urllib.request.Request(u, headers={"User-Agent": "GoaNeetiResearch/0.1 (public-interest research)"})
        try: res = json.loads(urllib.request.urlopen(r, timeout=30).read())
        except Exception as e: res = []; print("ERR", fid, e)
        ok = [x for x in res if tok in (x.get("name") or "").lower() or tok in x.get("display_name", "").lower().split(",")[0]]
        cache[fid] = dict(found=bool(ok), q=q, lat=float(ok[0]["lat"]) if ok else None, lon=float(ok[0]["lon"]) if ok else None, display=ok[0]["display_name"] if ok else None,
                          cls=(ok[0]["category"] + "/" + ok[0]["type"]) if ok else None, osm=(ok[0]["osm_type"] + "/" + str(ok[0]["osm_id"])) if ok else None)
        print(fid, "->", cache[fid]["display"][:80] if ok else "NOT FOUND", flush=True); time.sleep(1.3)
    CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False), encoding="utf8"); return cache
if __name__ == "__main__": lookup()
