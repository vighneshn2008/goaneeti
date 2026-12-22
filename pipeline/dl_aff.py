"""Download one authorised ECI affidavit PDF: python pipeline/dl_aff.py <token> <outname>"""
import sys, urllib.request, urllib.parse, hashlib, pathlib
tok, name = sys.argv[1], sys.argv[2]
u = "https://affidavit.eci.gov.in/affidavit-pdf-download/" + urllib.parse.quote(tok, safe="")
b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
p = pathlib.Path(__file__).resolve().parents[1] / "archive/eci_affidavits" / name; p.write_bytes(b)
print(len(b), b[:5], hashlib.sha256(b).hexdigest())
