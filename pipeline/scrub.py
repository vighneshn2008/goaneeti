"""Privacy scrub applied to every excerpt published from third-party documents: phone numbers, e-mail addresses and private addresses are removed;
a text that carries a list of individuals' names with addresses is cut before the list."""
import re
PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)|(?<!\d)0\d{2,4}[\s-]?\d{6,8}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|e-?mail\w*@\S+", re.I)
ADDR = re.compile(r"(?i)\b(?:H\.?\s?No\.?|House\s?No\.?|Flat\s?No\.?|Plot\s?No\.?)\s*[\w/\-]+")
def scrub(t):
    if not isinstance(t, str): return t
    m = ADDR.search(t)
    if m and len(t) > 120 and m.start() > 40:
        t = t[: max(0, m.start() - 60)].rstrip() + " [names and addresses of private individuals omitted]"
    elif m: t = ADDR.sub("[address removed]", t)
    t = EMAIL.sub("[e-mail removed]", t); t = PHONE.sub("[phone removed]", t)
    return t
