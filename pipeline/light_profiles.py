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
