# Light-tier profiles (affidavit-only constituencies). Executed from build_data.py with its globals (src, claim, AFF_ONLY, _pev, aff_result, aff_education, aff_questions ...).
def light_profile(ac, jpath, sid, wiki, events, relatives=(), edu=None, owner=None, who=None, wiki_note=None, party_note=None, completeness_extra=(), registry=None):
    affidavit_generic(ROOT / jpath, sid)
    ws = []
    if wiki:
        wf = A / wiki["file"]
        src(wiki["id"], title=wiki["title"], publisher="Wikipedia", url=wiki["url"], tier=3, category="Reference", retrieved=mt(wf), published=None, content_hash=sha(wf), archive="archive/" + wiki["file"], method="MediaWiki raw export", locator=wiki.get("locator", "Infobox and article text"),
            reliability="Community-edited reference work.", reuse="Cite with link", verified_on="2026-12-22"); ws = [wiki["id"]]
    O = AFF_ONLY[ac]; evs = []
    for k, date, party, text, srcs, note, status in events:
        evs.append(_pev(ac, k, date, party, text, srcs, note=note, status=status or "Single-source reported"))
    O["party_history"] = dict(changed=any(e["party"] != evs[0]["party"] for e in evs), events=evs, note=party_note or "No change of party was found in the sources checked. That is not proof that none happened.")
    O["relatives"] = list(relatives)
    if edu: O["education"] = aff_education(ac, text=edu[0], cat=edu[1], sid=sid, page=edu[2])
    aff_result(ac)
    if owner: aff_questions(ac, owner, who)
    comp = [["Election result (ECI)", "Researched", "2022 result and margin from the ECI detailed results."], ["Affidavit 2022 (assets, income, liabilities, cases)", "Researched", "Read from the affidavit's text layer and scanned pages, page-referenced, not yet checked by a person."],
        ["Party history and relatives", "Researched", "From the affidavit, the ECI result and Wikipedia."], ["News headlines and issues timeline", "Researched", "Headline-level only."],
        ["Assembly questions tabled", "Partially researched" if owner else "Researched", ("Titles and counts from the archive; replies not read (light tier)." if owner else "No questions are recorded under this member in the 8th Assembly archive.")],
        ["Projects with sources and map", "Not yet researched", "None documented yet."], ["Earlier affidavits (2017, 2012)", "Not yet researched", "Not found on the portal in the first pass (light tier)."]] + list(completeness_extra)
    O["completeness"] = comp
    if registry: O["registry_note"] = registry
    return O

# ---- Canacona (AC 40): Ramesh Tawadkar (Speaker 2022-25, Cabinet Minister since Aug 2025) ----
_t = light_profile(40, "pipeline/data/canacona_affidavit_2022.json", "SRC-ECI-AFF-TAWADKAR",
    dict(id="SRC-WIKI-TAWADKAR", title="Ramesh Tawadkar (Wikipedia)", url="https://en.wikipedia.org/wiki/Ramesh_Tawadkar", file="corp/wiki_tawadkar.wikitext", locator="Infobox and article text"),
    [("early", "2005", "BJP", "First elected to the Goa Assembly at a 2005 by-poll from Poinguinim; Wikipedia lists him as a Bharatiya Janata Party member (its categories also place him among Maharashtrawadi Gomantak Party politicians, without dates)", ["SRC-WIKI-TAWADKAR"], "Wikipedia only; the page gives no date or reason for any MGP link.", None),
     ("min12", "2012", "BJP", "Won Canacona in 2012 and served as Cabinet Minister for Agriculture and Animal Husbandry in the BJP government (2012 to 2017)", ["SRC-WIKI-TAWADKAR"], None, None),
     ("win22", "2022-03-10", "BJP", "Won Canacona on a BJP ticket in the 2022 election", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-TAWADKAR"], None, "Primary-source verified"),
     ("spk", "2022-03-29", "BJP", "Elected Speaker of the Goa Legislative Assembly (29 Mar 2022); term ended 21 Aug 2025", ["SRC-WIKI-TAWADKAR"], None, None),
     ("min25", "2025-08-22", "BJP", "Sworn in as Cabinet Minister for Art and Culture, Tribal Welfare, and Sports and Youth Affairs (22 Aug 2025)", ["SRC-WIKI-TAWADKAR"], None, None)],
    relatives=[], edu=("B.A., CES College, Cuncolim, 1991; B.P.Ed., Shivaji University, Kolhapur, 1992", "Graduate", 10),
    completeness_extra=[["Company registry check", "Not yet researched", "Radiance Agro Pvt Ltd (shares) and Adyagelo Radiance Agro Pvt Ltd (advance) are named in the affidavit; the registry has not been searched yet."]])

_t["questions_note"] = "No question is recorded under him as a member in the 8th Assembly archive: he was Speaker from 29 Mar 2022 to 21 Aug 2025 and has been a minister since. Questions put to his departments since Aug 2025 have not been collected."

_zc = A / "corp/zauba_canacona.txt"
src("SRC-ZAUBA-TAWADKAR", title="ZaubaCorp company page: Radiance Agro Private Limited", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/RADIANCE-AGRO-PRIVATE-LIMITED-U01407GA2015PTC007778",
    tier=3, category="Aggregator", retrieved=mt(_zc), published=None, content_hash=sha(_zc), archive="archive/corp/zauba_canacona.txt", method="Public pages opened in the browser pane (no login, no CAPTCHA); text extract saved, email and address omitted", locator="Company information; directors table; other directorships",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; a name match is not proof of identity and the official MCA portal was not used.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-40-corp-registry", 40, "Company-registry check: Radiance Agro Pvt. Ltd. (declared in the affidavit)", "A company of this name is listed (CIN U01407GA2015PTC007778, private, ROC Goa, incorporated 16 Dec 2015, active). Its directors include Ramesh Bombo Tawadkar (from 2015; the affidavit gives the candidate's father's name as Bombo) and Janu Tawadkar (from 2021). The same director is also listed on Mallikarjun Multifruits Processing (from 2021) and Shree Balaram Charitable Foundation (from 2023).", ["SRC-ZAUBA-TAWADKAR"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Matched on company name, state, and the candidate's name with his father's name; no document confirms it. Being listed as a director is not a finding about anyone, and a shared surname is not a stated relationship.")
AFF_ONLY[40]["registry"] = [dict(entity="Radiance Agro Pvt. Ltd. (and Adyagelo Radiance Agro Pvt. Ltd., the advance's recipient)", result="Listed: active private company, ROC Goa, incorporated 2015; he is named among its directors (name and father's-name match)", claim_id="CLM-40-corp-registry", source="SRC-ZAUBA-TAWADKAR")]
AFF_ONLY[40]["registry_note"] = "Company-registry check (ZaubaCorp pages opened in the browser pane; MCA portal not used): the declared shareholding and the Rs 13 lakh advance relate to a Goa company, Radiance Agro Pvt Ltd, of which he is listed as a director. The co-operative credit societies named in the affidavit are not MCA companies and were not searched. Name match only."
AFF_ONLY[40]["registry_graph"] = dict(source="SRC-ZAUBA-TAWADKAR", claim_id="CLM-40-corp-registry", root=[
    _co("Radiance Agro Pvt. Ltd.", "Active · Goa registrar", ["Private company, registrar of companies Goa, incorporated 16 Dec 2015, status Active.", "Declared in the 2022 affidavit: shares of Rs 50,000 and an advance of Rs 13 lakh to 'Adyagelo Radiance Agro Pvt. Ltd.'."], [
        _pe("Ramesh Bombo Tawadkar", "Director since 2015", ["Listed as a director since 16 Dec 2015.", "Shown as the MLA by name and father's-name match only."], [_co("Mallikarjun Multifruits Processing", "Director from 2021"), _co("Shree Balaram Charitable Foundation", "Director from 2023")], kind="mla"),
        _pe("Janu Tawadkar", "Director since 2021", ["Listed as a director from 15 Jan 2021. " + _NM]),
        _pe("Bhanudas Laximan Khutkar", "Past director, to 2021", ["Ceased on 16 Jan 2021."])])])
AFF_ONLY[40]["completeness"] = [r for r in AFF_ONLY[40]["completeness"] if not r[0].startswith("Company registry")] + [["Company registry check", "Researched", "ZaubaCorp pages read for the declared private company and its directors; co-operative societies are not MCA companies. MCA portal not used."]]

# ---- Cortalim (AC 27): Antonio Vas (Independent) ----
_psrc("SRC-NEWS-VAS-ZP1", "goanewshub_vas_zp.html", "Independent candidate Merciana Mendes E Vaz won Cortalim ZP by-polls", "Goa News Hub", "https://goanewshub.com/independent-candidate-merciana-mendes-e-vaz-won-cortalim-zp-by-polls/", "2022-10-18", "Headline (page saved; body text not captured)")
_psrc("SRC-NEWS-VAS-ZP2", "goemkarponn_vas_zp.html", "Merciana Vas wins Cortalim ZP seat by 1,858 votes", "Goemkarponn", "https://goemkarponn.com/merciana-vas-wins-cortalim-zp-seat-by-1858-votes/", "2025-12-23", "Headline (page saved; body text not captured)")
claim("CLM-27-rel-spouse", 27, "Relative: Merciana Vas (spouse, a Zilla Panchayat member)", "The affidavit names his spouse as Merciana Mendes E Vaz; headlines report a Merciana Mendes E Vaz winning the Cortalim Zilla Panchayat by-poll as an independent (Oct 2022) and Merciana Vas winning the Cortalim ZP seat again (Dec 2025)", ["SRC-ECI-AFF-VAS", "SRC-NEWS-VAS-ZP1", "SRC-NEWS-VAS-ZP2"], "Single-source reported", "2026-12-22", desc="A publicly stated family relationship", note="Same-name match between the affidavit and the news headlines; the saved pages do not state the relationship in their text. Named because she holds public office.")
light_profile(27, "pipeline/data/cortalim_affidavit_2022.json", "SRC-ECI-AFF-VAS",
    dict(id="SRC-WIKI-VAS", title="Antonio Vas (Wikipedia)", url="https://en.wikipedia.org/wiki/Antonio_Vas", file="corp/wiki_vas.wikitext", locator="Infobox and article text"),
    [("win22", "2022-03-10", "IND", "Won Cortalim as an Independent candidate in the 2022 election (the affidavit says he was not set up by any party)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-VAS"], "Wikipedia gives a victory margin of 4,167 votes over a former BJP MLA; the ECI results used here show a margin of 1,178 votes over the second-placed candidate.", "Primary-source verified")],
    relatives=[dict(name="Merciana Vas (Mendes E Vaz)", relation="Spouse (named in the affidavit)", role="Zilla Panchayat member, Cortalim (elected at the Oct 2022 by-poll; re-elected Dec 2025): same-name match", claim_id="CLM-27-rel-spouse", sources=["SRC-ECI-AFF-VAS", "SRC-NEWS-VAS-ZP1", "SRC-NEWS-VAS-ZP2"])],
    edu=("S.S.C. (Xth) pass, Goa Board, Our Lady of Perpetual Succour High School, Cortalim, 1986", "10th Pass", 13), owner=253, who="Antonio Vas",
    registry="Company-registry check: no private company or firm is named in the affidavit (the declared interests are shares of a co-operative credit society and of a Comunidade, and his own fish-trading and bus business). Co-operative societies are not MCA companies. No director search was run on his name in this pass.",
    completeness_extra=[["Company registry check", "Researched", "No private company is named in the affidavit; co-operative and Comunidade shares are not MCA companies."]])


# ---- Cumbarjua (AC 15): Rajesh Faldessai (INC 2022, joined BJP Sep 2022) ----
_t = light_profile(15, "pipeline/data/cumbarjua_affidavit_2022.json", "SRC-ECI-AFF-FALDESSAI",
    dict(id="SRC-WIKI-FALDESSAI", title="Rajesh Faldessai (Wikipedia)", url="https://en.wikipedia.org/wiki/Rajesh_Faldessai", file="corp/wiki_faldessai.wikitext", locator="Infobox and article text"),
    [("win22", "2022-03-10", "INC", "Won Cumbarjua on an Indian National Congress ticket in the 2022 election (the affidavit names the Indian National Congress as the party that set him up)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-FALDESSAI"], "The Wikipedia infobox lists the Congress as his party from 2021 to 2022.", "Primary-source verified"),
     ("bjp22", "2022-09", "BJP", "Joined the Bharatiya Janata Party in September 2022 (Wikipedia: 'soon after' the election)", ["SRC-WIKI-FALDESSAI"], "Wikipedia only; the date is given as a month. Not yet checked against a news report.", None)],
    relatives=[], edu=("XII in Arts, 2014, Haryana Council of Open Schooling", "12th Pass", 14), owner=248, who="Rajesh Faldessai",
    completeness_extra=[["Company registry check", "Researched", "ZaubaCorp pages read for the two private companies declared in the affidavit and their directors; MCA portal not used."]])
_zc = A / "corp/zauba_cumbarjua.txt"
src("SRC-ZAUBA-FALDESSAI", title="ZaubaCorp company pages: Faldessai Mines and Minerals International Private Limited; Aparanta Minerals Private Limited", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/FALDESSAI-MINES-AND-MINERALS-INTERNATIONAL-PRIVATE-LIMITED-U14200GA2012PTC006875",
    tier=3, category="Aggregator", retrieved=mt(_zc), published=None, content_hash=sha(_zc), archive="archive/corp/zauba_cumbarjua.txt", method="Public pages opened in the browser pane (no login, no CAPTCHA); text extract saved, e-mail and address omitted", locator="Company information; directors table; other directorships",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; a name match is not proof of identity and the official MCA portal was not used.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-15-corp-registry", 15, "Company-registry check: Faldessai Mines and Minerals International Pvt. Ltd. and Aparanta Minerals Pvt. Ltd. (declared in the affidavit)", "Both companies are listed: Faldessai Mines and Minerals International Private Limited (CIN U14200GA2012PTC006875; ROC Goa; incorporated 6 Feb 2012; Active; mining and quarrying n.e.c.) and Aparanta Minerals Private Limited (CIN U14294GA2016PTC013029; ROC Goa; incorporated 1 Nov 2016; Active; other mining and quarrying). A director named Rajesh Kushali Faldessai is a whole-time director of both from 1 Apr 2020; a second whole-time director on both has the name the affidavit gives for his spouse; a third director of the first company, Shetty Shodhan, is also listed on Karnataka mineral companies.", ["SRC-ZAUBA-FALDESSAI", "SRC-ECI-AFF-FALDESSAI"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Matched on company name, state, the candidate's full name and his declared profession ('Directors in 2 Company'); no document confirms it. Being listed as a director is not a finding about anyone.")
AFF_ONLY[15]["registry"] = [dict(entity="Faldessai Mines and Minerals International Pvt. Ltd.", result="Listed: active private company, ROC Goa, incorporated 2012; whole-time directors include a name match to the MLA", claim_id="CLM-15-corp-registry", source="SRC-ZAUBA-FALDESSAI"),
    dict(entity="Aparanta Minerals Pvt. Ltd.", result="Listed: active private company, ROC Goa, incorporated 2016; whole-time directors include a name match to the MLA", claim_id="CLM-15-corp-registry", source="SRC-ZAUBA-FALDESSAI")]
AFF_ONLY[15]["registry_note"] = "Company-registry check (ZaubaCorp pages opened in the browser pane; MCA portal not used): the two private companies in which the affidavit declares shares and unsecured loans are listed with a director of the MLA's name. Both are in mining and quarrying; the affidavit declares one pending mining-related criminal case against him (charges not framed), which is a separate matter. Name match only."
AFF_ONLY[15]["registry_graph"] = dict(source="SRC-ZAUBA-FALDESSAI", claim_id="CLM-15-corp-registry", root=[
    _co("Faldessai Mines and Minerals International Pvt. Ltd.", "Active · Goa registrar", ["Private company, registrar of companies Goa, incorporated 6 Feb 2012, status Active; mining and quarrying n.e.c.", "Declared in the 2022 affidavit: his 16,392 shares (book value Rs 16,39,200), an unsecured loan of Rs 52,23,118 from the company, and 500 shares held by the spouse."], [
        _pe("Rajesh Kushali Faldessai", "Whole-time director from 1 Apr 2020", ["Listed as a director; earlier as a 'director' until 1 Apr 2020.", "Shown as the MLA by full-name match only."], [_co("Aparanta Minerals Pvt. Ltd.", "Whole-time director from 1 Apr 2020")], kind="mla"),
        _pe("Co-director (declared as his spouse)", "Whole-time director from 1 Apr 2020", ["A director with the name the affidavit gives for the spouse; not named here because she is not a public representative."]),
        _pe("Shetty Shodhan", "Director from 30 Sep 2019", ["Also listed as managing director of Sri Ashwatta Narayana Minerals India Pvt. Ltd. (Karnataka, from 2018) and a director of Taanish Resources Pvt. Ltd. (Karnataka, from 2021). " + _NM])]),
    _co("Aparanta Minerals Pvt. Ltd.", "Active · Goa registrar", ["Private company, registrar of companies Goa, incorporated 1 Nov 2016, status Active; other mining and quarrying n.e.c.", "Declared in the 2022 affidavit: his 500 shares (Rs 50,000), an unsecured loan of Rs 8,43,688 from the company, and 500 shares held by the spouse."], [
        _pe("Rajesh Kushali Faldessai", "Whole-time director from 1 Apr 2020", ["Listed on this company too. Shown as the MLA by full-name match only."], kind="mla"),
        _pe("Co-director (declared as his spouse)", "Whole-time director from 1 Apr 2020", ["Same name as above."])])])
AFF_ONLY[15]["completeness"] = [r for r in AFF_ONLY[15]["completeness"] if not r[0].startswith("Company registry")] + [["Company registry check", "Researched", "ZaubaCorp pages read for both declared private companies and their directors; MCA portal not used."]]


# ---- Cuncolim (AC 34): Yuri Alemao (INC; Leader of the Opposition since Sep 2022) ----
claim("CLM-34-rel-father", 34, "Relative: Joaquim Alemao (father)", "Wikipedia states he was born to Joaquim Alemao, a former urban development minister and MLA from the Cuncolim constituency", ["SRC-WIKI-ALEMAO"], "Single-source reported", "2026-12-22", desc="A publicly stated family relationship", note="Named because he held public office. A family relationship only; no shared interest is implied.")
claim("CLM-34-rel-uncle", 34, "Relative: Churchill Alemao (paternal uncle)", "Wikipedia states his paternal uncle is Churchill Alemao, a former Chief Minister of Goa", ["SRC-WIKI-ALEMAO"], "Single-source reported", "2026-12-22", desc="A publicly stated family relationship", note="Named because he held public office. A family relationship only; no shared interest is implied.")
_t = light_profile(34, "pipeline/data/cuncolim_affidavit_2022.json", "SRC-ECI-AFF-ALEMAO",
    dict(id="SRC-WIKI-ALEMAO", title="Yuri Alemao (Wikipedia)", url="https://en.wikipedia.org/wiki/Yuri_Alemao", file="corp/wiki_alemao.wikitext", locator="Infobox and article text"),
    [("ncp12", "2012-02", "NCP", "Began his political career in the Nationalist Congress Party in Feb 2012; contested Sanguem in 2012 and lost by 483 votes; later president of the NCP's Goa youth wing", ["SRC-WIKI-ALEMAO"], "Wikipedia only.", None),
     ("gfp18", "2018-08", "GFP", "Left the NCP in Aug 2018 and joined the Goa Forward Party", ["SRC-WIKI-ALEMAO"], "Wikipedia only.", None),
     ("inc20", "2020-11", "INC", "Resigned from the Goa Forward Party in Nov 2020 and joined the Indian National Congress later that month", ["SRC-WIKI-ALEMAO"], "Wikipedia only.", None),
     ("win22", "2022-03-10", "INC", "Won Cuncolim on an Indian National Congress ticket in the 2022 election", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-ALEMAO"], "Wikipedia's text gives the margin as 6,632 votes, which is the runner-up's vote count; the ECI results show 9,866 votes against 6,632, a margin of 3,234.", "Primary-source verified"),
     ("lop22", "2022-09-30", "INC", "Became Leader of the Congress Legislature Party in Goa (20 Sep 2022) and Leader of the Opposition in the Goa Assembly (30 Sep 2022)", ["SRC-WIKI-ALEMAO"], "Wikipedia only; news headlines of Sep 2022 also report the appointments.", None)],
    relatives=[dict(name="Joaquim Alemao", relation="Father", role="Former urban development minister and Cuncolim MLA (public office)", claim_id="CLM-34-rel-father", sources=["SRC-WIKI-ALEMAO"]),
               dict(name="Churchill Alemao", relation="Paternal uncle", role="Former Chief Minister of Goa (public office)", claim_id="CLM-34-rel-uncle", sources=["SRC-WIKI-ALEMAO"])],
    edu=("Commercial Pilot Licence, Basair Aviation College, New South Wales, Sydney, Australia, 15 Aug 2006", "Others", 6), owner=257, who="Yuri Alemao",
    completeness_extra=[["Company registry check", "Researched", "ZaubaCorp pages read for the declared private company and LLP and their partners; MCA portal not used."]])
_zc = A / "corp/zauba_cuncolim.txt"
src("SRC-ZAUBA-ALEMAO", title="ZaubaCorp pages: Paradise Inland Shipping Private Limited; Paradise Retreat LLP", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/PARADISE-INLAND-SHIPPING-PRIVATE-LIMITED-U61200GA2009PTC006238",
    tier=3, category="Aggregator", retrieved=mt(_zc), published=None, content_hash=sha(_zc), archive="archive/corp/zauba_cuncolim.txt", method="Public pages opened in the browser pane (no login, no CAPTCHA); text extract saved, e-mail and address omitted", locator="Company information; directors table; other directorships",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; a name match is not proof of identity and the official MCA portal was not used.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-34-corp-registry", 34, "Company-registry check: Paradise Inland Shipping Pvt. Ltd. and Paradise Retreat LLP (declared in the affidavit)", "Both are listed: Paradise Inland Shipping Private Limited (CIN U61200GA2009PTC006238; ROC Goa; incorporated 9 Dec 2009; Active; inland water transport; paid-up capital Rs 4,82,83,400) and Paradise Retreat LLP (LLPIN AAC-9786; ROC Goa; incorporated 26 Nov 2014; Active; hotels and restaurants; obligation of contribution Rs 99,02,000). A director named Yuri Lenon Elias Alemao has been a director of the company since 9 Dec 2009 and is a designated partner of the LLP from 10 Oct 2015; a second person with the name the affidavit gives for the spouse is a co-director and co-partner; a past director, Braz Carter Danillo Alemao, ceased on 10 Oct 2015.", ["SRC-ZAUBA-ALEMAO", "SRC-ECI-AFF-ALEMAO"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Matched on company name, state and the candidate's full name; the affidavit declares the shares and LLP capital. A shared surname with a past director is not a stated relationship. Being listed as a director or partner is not a finding about anyone.")
AFF_ONLY[34]["registry"] = [dict(entity="Paradise Inland Shipping Pvt. Ltd.", result="Listed: active private company, ROC Goa, incorporated 2009; director from 2009 with the MLA's full name", claim_id="CLM-34-corp-registry", source="SRC-ZAUBA-ALEMAO"),
    dict(entity="Paradise Retreat LLP", result="Listed: active LLP, ROC Goa, incorporated 2014 (hotels and restaurants); designated partner from 2015 with the MLA's full name", claim_id="CLM-34-corp-registry", source="SRC-ZAUBA-ALEMAO")]
AFF_ONLY[34]["registry_note"] = "Company-registry check (ZaubaCorp pages opened in the browser pane; MCA portal not used): the affidavit declares unlisted shares in Paradise Inland Shipping Pvt Ltd (book value Rs 12.6 crore) and capital and a current account in Paradise Retreat LLP; both are listed in the registry with a director or partner of the MLA's full name. Name match only."
AFF_ONLY[34]["registry_graph"] = dict(source="SRC-ZAUBA-ALEMAO", claim_id="CLM-34-corp-registry", root=[
    _co("Paradise Inland Shipping Pvt. Ltd.", "Active · Goa registrar", ["Private company, registrar of companies Goa, incorporated 9 Dec 2009, status Active; inland water transport; paid-up capital Rs 4,82,83,400.", "Declared in the 2022 affidavit: his unlisted shares (cost Rs 38,00,000; book value Rs 12,61,62,380) and shares of Rs 10,000 cost held by the spouse."], [
        _pe("Yuri Lenon Elias Alemao", "Director since 9 Dec 2009", ["Listed as a director since incorporation.", "Shown as the MLA by full-name match only."], [_co("Paradise Retreat LLP", "Designated partner from 10 Oct 2015")], kind="mla"),
        _pe("Co-director (declared as his spouse)", "Director from 30 Sep 2016", ["A director with the name the affidavit gives for the spouse; not named here because she is not a public representative."]),
        _pe("Braz Carter Danillo Alemao", "Past director, to 10 Oct 2015", ["Listed as a past director; no other directorship is listed. " + _NM])]),
    _co("Paradise Retreat LLP", "Active · Goa registrar", ["Limited liability partnership, registrar of companies Goa, incorporated 26 Nov 2014, status Active; hotels and restaurants; obligation of contribution Rs 99,02,000.", "Declared in the 2022 affidavit: capital of Rs 98,92,000 and a current account of Rs 6,99,62,507 in his name, plus the spouse's capital and current account."], [
        _pe("Yuri Lenon Elias Alemao", "Designated partner from 10 Oct 2015", ["Shown as the MLA by full-name match only."], kind="mla"),
        _pe("Co-partner (declared as his spouse)", "Designated partner from 10 Oct 2015", ["Same name as above."])])])
AFF_ONLY[34]["completeness"] = [r for r in AFF_ONLY[34]["completeness"] if not r[0].startswith("Company registry")] + [["Company registry check", "Researched", "ZaubaCorp pages read for both declared entities and their partners; MCA portal not used."]]


# ---- Curchorem (AC 37): Nilesh Cabral (BJP; minister Mar 2022 to Nov 2023) ----
_t = light_profile(37, "pipeline/data/curchorem_affidavit_2022.json", "SRC-ECI-AFF-CABRAL",
    dict(id="SRC-WIKI-CABRAL", title="Nilesh Cabral (Wikipedia)", url="https://en.wikipedia.org/wiki/Nilesh_Cabral", file="corp/wiki_cabral.wikitext", locator="Infobox and article text"),
    [("bjp12", "2012-03-07", "BJP", "Won Curchorem in 2012 as a BJP candidate, defeating the Congress's Shyam Satardekar; Wikipedia notes he was seen as an outsider to the RSS cadre. Chairman of the Goa Tourism Development Corporation from Apr 2012 to Jan 2017", ["SRC-WIKI-CABRAL"], "Wikipedia only.", None),
     ("bjp17", "2017-03-16", "BJP", "Re-elected from Curchorem in 2017; again GTDC chairman (Apr 2017 to Nov 2018)", ["SRC-WIKI-CABRAL"], "Wikipedia only.", None),
     ("min18", "2018-09-24", "BJP", "Sworn in as Cabinet Minister for Power, Non-Conventional Energy, Law and Judiciary and Legislative Affairs on 24 Sep 2018", ["SRC-WIKI-CABRAL"], "Wikipedia only.", None),
     ("win22", "2022-03-10", "BJP", "Won Curchorem on a BJP ticket in the 2022 election; news headlines of 2022 describe him as PWD and environment minister", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-CABRAL"], "Portfolios after Mar 2022 come from news headlines, not from an official list.", "Primary-source verified"),
     ("res23", "2023-11-19", "BJP", "Resigned from the state cabinet on 19 Nov 2023 at the party's request, to make room for a former Congress MLA (Wikipedia gives the date; news headlines of Nov 2023 report the reason)", ["SRC-WIKI-CABRAL"], "Wikipedia and news headlines; the reasons are as reported by the press.", None)],
    relatives=[], edu=("Three-year Diploma in Mining and Mine Surveying, 1992, Government Polytechnic, Panaji (Board of Technical Examination, Goa)", "Graduate Professional", 11), owner=37, who="Nilesh Cabral",
    completeness_extra=[["Company registry check", "Partially researched", "The affidavit declares Rs 4 crore of shares in 'Fabrizio India Pvt. Ltd.', which was not found by name on ZaubaCorp; other firms named (advances, deposits) have not been searched."]])
_zc = A / "corp/zauba_curchorem.txt"
src("SRC-ZAUBA-CABRAL", title="ZaubaCorp name searches: Fabrizio India", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/companysearchresults/FABRIZIO-INDIA",
    tier=3, category="Aggregator", retrieved=mt(_zc), published=None, content_hash=sha(_zc), archive="archive/corp/zauba_curchorem.txt", method="Public search pages opened in the browser pane (no login, no CAPTCHA); result list saved", locator="Search results",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; a failed name search does not show that a company does not exist.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-37-corp-registry", 37, "Company-registry check: 'Fabrizio India Pvt. Ltd.' (shares declared in the affidavit)", "The affidavit declares shares worth Rs 4,00,00,000 in Fabrizio India Pvt. Ltd. (Annexure C). Two name searches on ZaubaCorp ('Fabrizio India' and 'Fabrizio') returned no company of exactly that name; the nearest results (Fabrico India Pvt. Ltd., Meerut; Fabrilo India Marketing Pvt. Ltd., Delhi) are unrelated names and are not treated as matches.", ["SRC-ZAUBA-CABRAL", "SRC-ECI-AFF-CABRAL"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Not found by name; the affidavit's spelling may differ from the registered name. No inference is drawn.")
AFF_ONLY[37]["registry"] = [dict(entity="Fabrizio India Pvt. Ltd. (shares declared)", result="Not found by name in the ZaubaCorp search; spelling in the affidavit may differ", claim_id="CLM-37-corp-registry", source="SRC-ZAUBA-CABRAL")]
AFF_ONLY[37]["registry_note"] = "Company-registry check (ZaubaCorp name search in the browser pane; MCA portal not used): the shares worth Rs 4 crore declared in 'Fabrizio India Pvt. Ltd.' were not found by name. The firms named under advances given and deposits received (Avtani Enterprises, Royal Security Closures, Prime Minerals) are not necessarily companies and have not been searched in this pass."


# ---- Curtorim (AC 29): Aleixo Reginaldo Lourenco (Independent; supported the BJP government) ----
_t = light_profile(29, "pipeline/data/curtorim_affidavit_2022.json", "SRC-ECI-AFF-LOURENCO",
    dict(id="SRC-WIKI-LOURENCO", title="Reginaldo Lourenco (Wikipedia)", url="https://en.wikipedia.org/wiki/Reginaldo_Lourenco", file="corp/wiki_lourenco.wikitext", locator="Infobox and article text"),
    [("sgf07", "2007", "SGF", "First elected from Curtorim in 2007 as a Save Goa Front member (Wikipedia lists the party for 2007 to 2012)", ["SRC-WIKI-LOURENCO"], "Wikipedia only.", None),
     ("inc12", "2012", "INC", "Listed with the Indian National Congress from 2012 (Wikipedia gives 2012 to 2021); re-elected from Curtorim in 2012 and, on a Congress ticket, in 2017 with 12,841 votes", ["SRC-WIKI-LOURENCO"], "Wikipedia only; the 2017 result table in the same article lists him as INC.", None),
     ("ind22", "2022-03-10", "IND", "Contested the 2022 election as an Independent and won Curtorim with 8,960 votes against 3,905 for the Congress candidate; he then lent support to the BJP to form the government", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-LOURENCO", "SRC-WIKI-LOURENCO"], "The affidavit and the ECI result show him as Independent. Wikipedia's party box ends the Congress listing in 2021; the date and route of his exit from the Congress are not documented in the sources read here (a Feb 2022 news headline says he had 'jumped ships').", "Primary-source verified"),
     ("gidc22", "2022", "IND", "Chairman of the Goa Industrial Development Corporation from 2022 (Wikipedia)", ["SRC-WIKI-LOURENCO"], "Wikipedia only.", None)],
    relatives=[], edu=("Secondary School Certificate (S.S.C.), Goa Board, Loyola High School, Margao, 1985", "10th Pass", 11), owner=29, who="Aleixo Reginaldo Lourenco",
    completeness_extra=[["Company registry check", "Not applicable", "The affidavit declares no company or LLP; its shares are in a co-operative society and a communidade."]])


# ---- Dabolim (AC 26): Mauvin Godinho (BJP; Cabinet Minister) ----
_t = light_profile(26, "pipeline/data/dabolim_affidavit_2022.json", "SRC-ECI-AFF-GODINHO",
    dict(id="SRC-WIKI-GODINHO", title="Mauvin Godinho (Wikipedia)", url="https://en.wikipedia.org/wiki/Mauvin_Godinho", file="corp/wiki_godinho.wikitext", locator="Article text"),
    [("inc94", "1994", "INC", "Represented Cortalim from 1994 to 2012 (Wikipedia); a senior member of the Indian National Congress until 2016", ["SRC-WIKI-GODINHO"], "Wikipedia only; it does not give the party for each earlier term.", None),
     ("dab12", "2012", "INC", "Has represented Dabolim since 2012", ["SRC-WIKI-GODINHO"], "Wikipedia only.", None),
     ("bjp16", "2016-12", "BJP", "Left the Indian National Congress and joined the Bharatiya Janata Party in December 2016", ["SRC-WIKI-GODINHO"], "Wikipedia only.", None),
     ("min17", "2017-04-12", "BJP", "Won Dabolim in 2017 (7,234 votes per Wikipedia) and was inducted as Cabinet Minister on 12 Apr 2017; later held the Panchayat portfolio", ["SRC-WIKI-GODINHO"], "Wikipedia only.", None),
     ("win22", "2022-03-10", "BJP", "Won Dabolim on a BJP ticket in the 2022 election", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-GODINHO"], None, "Primary-source verified")],
    relatives=[], edu=("B.Com, M.E.S. College, University of Bombay, 1979-1980", "Graduate", 10), owner=None, who="Mauvin Godinho",
    completeness_extra=[["Company registry check", "Not applicable", "The affidavit declares partnerships and proprietary concerns and listed shares, not private companies; no registry check was needed in this pass."]])
_t["questions_note"] = "No question is recorded under him as a member: he has been a Cabinet Minister since April 2017 (Wikipedia), and ministers answer rather than table questions. Questions put to his departments have not been collected in this pass."


# ---- Fatorda (AC 30): Vijai Sardesai (Goa Forward Party) ----
_t = light_profile(30, "pipeline/data/fatorda_affidavit_2022.json", "SRC-ECI-AFF-SARDESAI",
    dict(id="SRC-WIKI-SARDESAI", title="Vijai Sardesai (Wikipedia)", url="https://en.wikipedia.org/wiki/Vijai_Sardesai", file="corp/wiki_sardesai.wikitext", locator="Infobox and article text"),
    [("inc", "to 2012", "INC", "Began in student politics (Goa University Students Council chairman), was president of the Goa Pradesh Youth Congress and a co-opted councillor of the Margao Municipal Council, all with the Indian National Congress (Wikipedia)", ["SRC-WIKI-SARDESAI"], "Wikipedia only; dates of these posts are not given.", None),
     ("ind12", "2012", "IND", "Denied the Congress ticket for Fatorda in 2012, quit the party and won as an independent (Wikipedia)", ["SRC-WIKI-SARDESAI"], "Wikipedia only.", None),
     ("gfp17", "2017-01-16", "GFP", "Joined the Goa Forward Party (launched 25 Jan 2016) on 16 Jan 2017 and won Fatorda in 2017 (Wikipedia)", ["SRC-WIKI-SARDESAI"], "Wikipedia only.", None),
     ("min17", "2017-03-14", "GFP", "After the 2017 election GFP's three MLAs supported the BJP government; he became a cabinet minister on 14 Mar 2017 and was Deputy Chief Minister from 19 Mar to 13 Jul 2019 (Wikipedia)", ["SRC-WIKI-SARDESAI"], "Wikipedia only; the end of the arrangement in July 2019 is not described in the portion read.", None),
     ("win22", "2022-03-10", "GFP", "Won Fatorda on a Goa Forward Party ticket in the 2022 election (GFP contested in alliance with the Congress per news headlines of Jun 2022)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-SARDESAI"], "The alliance detail comes from news headlines.", "Primary-source verified")],
    relatives=[], edu=("B.Sc. (Agriculture), July 1992, Konkan Krishi Vidyapeeth, Dapoli, Ratnagiri, Maharashtra", "Graduate", 23), owner=30, who="Vijai Sardesai",
    completeness_extra=[["Company registry check", "Partially researched", "One private company declared in the affidavit (Konkan Coast Recipes Pvt. Ltd.) was checked on ZaubaCorp; the LLP, partnerships and other concerns declared were not searched in this pass."]])
_zf = A / "corp/zauba_fatorda.txt"
src("SRC-ZAUBA-SARDESAI", title="ZaubaCorp: Konkan Coast Recipes Private Limited", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/KONKAN-COAST-RECIPES-PRIVATE-LIMITED-U51909GA2018PTC013553",
    tier=3, category="Aggregator", retrieved=mt(_zf), published=None, content_hash=sha(_zf), archive="archive/corp/zauba_fatorda.txt", method="Public company page opened in the browser pane (no login, no CAPTCHA); key facts saved", locator="Company information and directors",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; may lag the registry.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-30-corp-registry", 30, "Company-registry check: Konkan Coast Recipes Pvt. Ltd. (shares declared in the affidavit)", "The affidavit declares 900 shares (Rs 9,000) in Konkan Coast Recipes Pvt. Ltd. held by the declared spouse. ZaubaCorp lists a private company of that name (CIN U51909GA2018PTC013553, incorporated 2 May 2018, ROC Goa, active, paid-up capital Rs 1,11,110, last balance sheet filed for 31 Mar 2023, no charges shown) with three directors, one of whom bears the same name as the declared spouse. This is a name match only; being listed as a director is not evidence of any wrongdoing or relationship.", ["SRC-ZAUBA-SARDESAI", "SRC-ECI-AFF-SARDESAI"], "Single-source reported",
      desc="Result of a public company-data lookup", note="Name match only; no inference is drawn.")
AFF_ONLY[30]["registry"] = [dict(entity="Konkan Coast Recipes Pvt. Ltd. (900 shares declared by the spouse)", result="Found on ZaubaCorp: active private company, ROC Goa, incorporated 2018; a director shares the spouse's name (name match only)", claim_id="CLM-30-corp-registry", source="SRC-ZAUBA-SARDESAI")]
AFF_ONLY[30]["registry_note"] = "Company-registry check (ZaubaCorp page in the browser pane; MCA portal not used): only Konkan Coast Recipes Pvt. Ltd. was checked. Matrix Beach Resort LLP, the partnerships and other concerns declared in the affidavit have not been searched in this pass."

# ---- Mandrem (AC 1): Jit Arolkar (Maharashtrawadi Gomantak Party) ----
_t = light_profile(1, "pipeline/data/mandrem_affidavit_2022.json", "SRC-ECI-AFF-AROLKAR",
    dict(id="SRC-WIKI-AROLKAR", title="Jit Arolkar (Wikipedia)", url="https://en.wikipedia.org/wiki/Jit_Arolkar", file="corp/wiki_arolkar.wikitext", locator="Infobox and article text"),
    [("win22", "2022-03-10", "MAG", "Won Mandrem on a Maharashtrawadi Gomantak Party ticket in the 2022 election, defeating Dayanand Sopte (BJP) by 715 votes (Wikipedia; ECI result)", ["SRC-ECI-DR-XLSX", "SRC-WIKI-AROLKAR"], "Earlier party history is not described in the sources read; news reports in 2025 and 2026 describe speculation about a move to the BJP, but no change of party is reported.", "Primary-source verified")],
    relatives=[], edu=("S.S.C., Goa Board, March 1999, Manguirish Vidyalaya English High School", "10th Pass", 16), owner=240, who="Jit Arolkar",
    completeness_extra=[["Company registry check", "Partially researched", "One private company declared in the affidavit (Dereck Developers Pvt. Ltd.) was checked on ZaubaCorp; the proprietary concern and other holdings declared were not searched in this pass."]])
_zm = A / "corp/zauba_mandrem.txt"
src("SRC-ZAUBA-AROLKAR", title="ZaubaCorp: Dereck Developers Private Limited", publisher="ZaubaCorp (company-data aggregator of MCA records)", url="https://www.zaubacorp.com/DERECK-DEVELOPERS-PRIVATE-LIMITED-U70200GA2012PTC007057",
    tier=3, category="Aggregator", retrieved=mt(_zm), published=None, content_hash=sha(_zm), archive="archive/corp/zauba_mandrem.txt", method="Public company page opened in the browser pane (no login, no CAPTCHA); key facts saved, address and e-mail not copied", locator="Company information and directors",
    reliability="Third-party aggregator of Ministry of Corporate Affairs data; may lag the registry.", reuse="Cite with link", verified_on="2026-12-22")
claim("CLM-1-corp-registry", 1, "Company-registry check: Dereck Developers Pvt. Ltd. (shares declared in the affidavit)", "The affidavit declares 990 shares of Rs 100 each in Dereck Developers Pvt. Ltd. (book value Rs 26,45,950). ZaubaCorp lists a private company of that name (CIN U70200GA2012PTC007057, incorporated 26 Sep 2012, ROC Goa, active, paid-up capital Rs 1,00,000, last balance sheet filed for 31 Mar 2022) with two directors, neither of whom bears the MLA's name; the page does not list shareholders. This is a name match only; the page does not confirm or contradict the declared holding.", ["SRC-ZAUBA-AROLKAR", "SRC-ECI-AFF-AROLKAR"], "Single-source reported", "2026-12-22",
      desc="Result of a public company-data lookup", note="Name match only; no inference is drawn.")
AFF_ONLY[1]["registry"] = [dict(entity="Dereck Developers Pvt. Ltd. (990 shares declared)", result="Found on ZaubaCorp: active private company, ROC Goa, incorporated 2012; two directors listed, neither bearing the MLA's name; shareholders not listed (name match only)", claim_id="CLM-1-corp-registry", source="SRC-ZAUBA-AROLKAR")]
AFF_ONLY[1]["registry_note"] = "Company-registry check (ZaubaCorp page in the browser pane; MCA portal not used): only Dereck Developers Pvt. Ltd. was checked. The proprietary concern and other holdings declared in the affidavit have not been searched in this pass."

# ---- Mapusa (AC 5): Joshua De Souza (BJP, Deputy Speaker) ----
_t = light_profile(5, "pipeline/data/desouza_affidavit_2022.json", "SRC-ECI-AFF-DESOUZA",
    dict(id="SRC-WIKI-DESOUZA", title="Joshua De Souza (Wikipedia)", url="https://en.wikipedia.org/wiki/Joshua_De_Souza", file="corp/wiki_desouza.wikitext", locator="Infobox, personal life and posts held"),
    [("bypoll19", "2019-05-28", "BJP", "Won the Mapusa by-election on a BJP ticket after the death of his father, the sitting MLA, and became the MLA on 28 May 2019 (Wikipedia)", ["SRC-WIKI-DESOUZA"], "Wikipedia only.", None),
     ("win22", "2022-03-10", "BJP", "Won Mapusa on a BJP ticket in the 2022 election, defeating Sudhir Kandolkar (INC)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-DESOUZA"], None, "Primary-source verified")],
    relatives=[dict(name="Francis D'Souza", relation="Father (died 14 Feb 2019)", role="Former Deputy Chief Minister of Goa and the Mapusa MLA before him (Wikipedia)", claim_id="CLM-5-rel-father", sources=["SRC-WIKI-DESOUZA"])],
    edu=("B.Com., 2009, St. Xavier's College, Mapusa, Goa University", "Graduate", 10), owner=192, who="Joshua De Souza",
    registry="Company-registry check: the affidavit declares investments in Automotives De Cristel LLP, Crystal Tradelinks, Gao Properties LLP, Food Way and a sundry receivable from Royal Aqua Global Pvt Ltd. None of these was searched in the company registry in this pass.",
    completeness_extra=[["Office held", "Partly researched", "Wikipedia reports that he has been Deputy Speaker of the Goa Legislative Assembly since 22 July 2022; the Assembly's own pages were not checked."], ["Company registry check", "Not yet researched", "Four business concerns and one private company are declared in the affidavit; none was searched in this pass."]])
claim("CLM-5-rel-father", 5, "Relative: Francis D'Souza (father, former Deputy Chief Minister)", "Wikipedia states that Joshua De Souza is the son of Francis D'Souza, a former Deputy Chief Minister of Goa, who died on 14 February 2019, after which Joshua contested and won the 2019 Mapusa by-election.", ["SRC-WIKI-DESOUZA"], "Single-source reported", "2026-12-22", desc="A publicly stated family relationship", note="Wikipedia only. Named because the relative held public office; he is no longer living.")


# ---- Marcaim (AC 23): Sudin Dhavalikar (MGP; Cabinet Minister) ----
_t = light_profile(23, "pipeline/data/dhavalikar_affidavit_2022.json", "SRC-ECI-AFF-DHAVALIKAR",
    dict(id="SRC-WIKI-DHAVALIKAR", title="Sudin Dhavalikar (Wikipedia)", url="https://en.wikipedia.org/wiki/Sudin_Dhavalikar", file="corp/wiki_dhavalikar.wikitext", locator="Infobox, career and ministry portfolios"),
    [("mgp90", "Early 1990s", "MGP", "Joined the Maharashtrawadi Gomantak Party in the early 1990s and has been a senior leader of it since (Wikipedia)", ["SRC-WIKI-DHAVALIKAR"], "Wikipedia only.", None),
     ("mla99", "1999-06-08", "MGP", "Has represented Marcaim since 8 June 1999 (Wikipedia: a six-term member)", ["SRC-WIKI-DHAVALIKAR"], "Wikipedia only.", None),
     ("dcm19", "2019-03", "MGP", "Was Deputy Chief Minister from 19 to 27 March 2019 and was dropped from the Cabinet when two MGP MLAs left to join the BJP; he remained in the MGP (Wikipedia)", ["SRC-WIKI-DHAVALIKAR"], "Wikipedia only.", None),
     ("win22", "2022-03-10", "MGP", "Won Marcaim on an MGP ticket in the 2022 election", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-DHAVALIKAR"], None, "Primary-source verified"),
     ("min22", "2022-04-09", "MGP", "Sworn in as a Cabinet Minister on 9 April 2022 (Power, New and Renewable Energy and other portfolios); the MGP and the BJP said their alliance had been restored", ["SRC-GLA-43", "SRC-WIKI-DHAVALIKAR"], "The Council of Ministers entry and Wikipedia; the portfolios differ slightly between them.", None)],
    relatives=[], edu=("S.S.C. 1973-74, A. J. de Almeida High School; B.Sc. (Subsidiary) 1977-78, Smt. Parvatibai Chowgule College, Margao, University of Bombay", "Graduate (as stated)", 12), owner=None, who="Sudin Dhavalikar",
    registry="Company-registry check: the affidavit names no private company or firm in which he or his spouse holds an interest; his declared assets are deposits, shares and mutual funds (Annexure II), insurance and loans given, and his sources of income are interest, investment and real estate. No director search was run on his name in this pass.",
    completeness_extra=[["Company registry check", "Not yet researched", "No private company is named in the affidavit; no director search was run in this pass."], ["Education claim", "Reported, not checked", "Wikipedia reports a 2015 complaint by two AAP members alleging an earlier affidavit overstated a B.Sc. degree. It is an allegation; its outcome was not checked here."], ["Relatives", "Researched", "No relative is listed: the affidavit names the spouse (not a public representative); Wikipedia names a brother with a Wikipedia article, whose office was not checked."]])
_t["questions_note"] = "No question is recorded under him as a member: he has been a Cabinet Minister since April 2022, and ministers answer rather than table questions (he held ministerial office in earlier terms too, per Wikipedia). Questions put to his departments are shown on the Ministry tab."


# ---- Margao (AC 31): Digambar Kamat (INC 2022 -> BJP Sep 2022; Cabinet Minister since Aug 2025) ----
_t = light_profile(31, "pipeline/data/kamat_affidavit_2022.json", "SRC-ECI-AFF-KAMAT",
    dict(id="SRC-WIKI-KAMAT", title="Digambar Kamat (Wikipedia)", url="https://en.wikipedia.org/wiki/Digambar_Kamat", file="corp/wiki_kamat.wikitext", locator="Infobox and political career"),
    [("inc89", "1989", "INC", "Member of the Indian National Congress from 1989 to 1994 (Wikipedia infobox)", ["SRC-WIKI-KAMAT"], "Wikipedia only.", None),
     ("bjp94", "1994", "BJP", "Joined the BJP in 1994 and has represented Margao since 1994 (Wikipedia)", ["SRC-WIKI-KAMAT"], "Wikipedia only.", None),
     ("inc05", "2005", "INC", "Returned to the Indian National Congress in 2005 (Wikipedia)", ["SRC-WIKI-KAMAT"], "Wikipedia only.", None),
     ("cm07", "2007-06-08", "INC", "Chief Minister of Goa from 8 June 2007 to 9 March 2012 (Wikipedia)", ["SRC-WIKI-KAMAT"], "Wikipedia only.", None),
     ("lop19", "2019-07-18", "INC", "Leader of the Opposition from 18 July 2019 to 31 March 2022 (Wikipedia)", ["SRC-WIKI-KAMAT"], "Wikipedia only.", None),
     ("win22", "2022-03-10", "INC", "Won Margao on an Indian National Congress ticket in the 2022 election", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-KAMAT"], None, "Primary-source verified"),
     ("bjp22", "2022-09-14", "BJP", "Joined the BJP on 14 September 2022 with Michael Lobo and six other Congress MLAs (Wikipedia); Congress had sought the disqualification of two MLAs in July 2022", ["SRC-WIKI-KAMAT"], "Wikipedia only; the Speaker later dismissed the disqualification pleas (headlines, May 2024).", None),
     ("min25", "2025-08-27", "BJP", "Sworn in as a Cabinet Minister in August 2025 and given Public Works, Captain of Ports and Legal Metrology", ["SRC-GLA-25", "SRC-WIKI-KAMAT"], "The Council of Ministers entry gives 27 Aug 2025; Wikipedia gives 21 Aug 2025 (the swearing-in).", None)],
    relatives=[], edu=("Bachelor of Science, 1973, Smt. Parvatibai Chowgule College, University of Bombay", "Graduate", 15), owner=None, who="Digambar Kamat",
    registry="Company-registry check: the affidavit names no private company or firm in which he or his spouse holds an interest; his declared assets are bank deposits, listed-company shares and mutual funds, PPF accounts and property. No director search was run on his name in this pass.",
    completeness_extra=[["Company registry check", "Not yet researched", "No private company is named in the affidavit; no director search was run in this pass."], ["Relatives", "Researched", "No relative is listed: the affidavit names the spouse, who is not a public representative."]])
_t["questions_note"] = "Questions he tabled as a member (Leader of the Opposition until March 2022, then a member until he became a Cabinet Minister in August 2025) were not collected in this pass. Questions put to his departments are shown on the Ministry tab."


# ---- Mormugao (AC 24): Sankalp Amonkar (INC 2022 -> BJP Sep 2022; Cabinet Minister since Nov 2026) ----
_t = light_profile(24, "pipeline/data/amonkar_affidavit_2022.json", "SRC-ECI-AFF-AMONKAR",
    dict(id="SRC-WIKI-AMONKAR", title="Sankalp Amonkar (Wikipedia)", url="https://en.wikipedia.org/wiki/Sankalp_Amonkar", file="corp/wiki_amonkar.wikitext", locator="Infobox and career"),
    [("win22", "2022-03-10", "INC", "Won Mormugao on an Indian National Congress ticket in the 2022 election, defeating the sitting BJP MLA Milind Naik by 1,941 votes (Wikipedia)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-AMONKAR", "SRC-WIKI-AMONKAR"], None, "Primary-source verified"),
     ("bjp22", "2022-09-14", "BJP", "Moved from the Indian National Congress to the BJP in September 2022 (Wikipedia infobox: BJP 2022 to present); news headlines of 14 to 18 September 2022 report his exit and allegations against Congress leaders", ["SRC-WIKI-AMONKAR"], "Wikipedia and headlines; the exact joining date was not checked against a primary record.", None),
     ("min26", "2026-11-07", "BJP", "Sworn in as a Cabinet Minister in November 2026 and given Agriculture, Civil Supplies and Consumer Affairs, and Handicrafts, Textile and Coir", ["SRC-GLA-261", "SRC-WIKI-AMONKAR"], "Council of Ministers entry and Wikipedia.", None)],
    relatives=[], edu=("Bachelor of Arts, April 1997, Mormugao Education Society, Zuarinagar, Goa University", "Graduate", 23), owner=251, who="Sankalp Amonkar",
    registry="Company-registry check: the affidavit lists business concerns (for example Amonkar Shipping and West Coast Shipyard) as places where capital or advances are held, and names several firms as lenders or borrowers; it does not say whether any is a registered company. No director search was run on his name in this pass.",
    completeness_extra=[["Company registry check", "Not yet researched", "The affidavit names business concerns; whether any is a registered company was not checked in this pass."], ["Relatives", "Researched", "No relative is listed: the affidavit names the spouse and two dependants, who are not public representatives; the dependants are not named here."]])


# ---- Navelim (AC 33): Ulhas Tuenkar (BJP) ----
_t = light_profile(33, "pipeline/data/tuenkar_affidavit_2022.json", "SRC-ECI-AFF-TUENKAR",
    dict(id="SRC-WIKI-TUENKAR", title="Ulhas Tuenkar (Wikipedia)", url="https://en.wikipedia.org/wiki/Ulhas_Tuenkar", file="corp/wiki_tuenkar.wikitext", locator="Infobox and lead"),
    [("win22", "2022-03-10", "BJP", "Won Navelim on a Bharatiya Janata Party ticket in the 2022 election, defeating Valanka Alemao of the Trinamool Congress by 430 votes (Wikipedia)", ["SRC-ECI-DR-XLSX", "SRC-ECI-AFF-TUENKAR", "SRC-WIKI-TUENKAR"], None, "Primary-source verified")],
    relatives=[], edu=("Fitter course, Industrial Training Institute, Farmagudi, Goa, 1982", "Others", 9), owner=256, who="Ulhas Tuenkar",
    registry="Company-registry check: the affidavit names no private company or firm in which he or his spouse holds an interest; his declared income is salary, allowances and rent, and the spouse's is bank interest. No director search was run on his name in this pass.",
    completeness_extra=[["Company registry check", "Not yet researched", "No private company is named in the affidavit; no director search was run in this pass."], ["Party history before 2022", "Researched", "Wikipedia gives only the 2022 BJP ticket; no earlier party membership was found in the sources checked. That is not proof that none existed."], ["Relatives", "Researched", "No relative is listed: the affidavit names the spouse, a retired bank employee, and dependants who are not public representatives; they are not named here."]])
