"""Hand-curated threads over the headline index: for each constituency, the recurring issues, works reported and criticism,
each with the dated headlines that make it up. A thread's status states only what its LATEST headline says (and its date);
nothing is inferred beyond that. Output: web/issues_timeline.json."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[1]
F = json.load(open(R / "web/newsfeed.json", encoding="utf8"))["items"]
def find(frag):
    f = frag.lower(); m = [x for x in F if f in x["t"].lower()]
    if not m: print("MISSING:", frag); return None
    return m[0]
# kind: issue | work | critic.  status = (label, plain wording of what the latest headline says)
T = {
3: [
 ("issue", "Bicholim KTC bus stand", ("Reported complete", "Latest headline: redeveloped bus stand (₹16.43 crore) inaugurated by the Chief Minister, Sep 2026. A later headline (Oct 2026) says its toilets are shut at night."),
   ["Demolition of the Bicholim KTC bus stand begins", "Delayed Bicholim KTC bus stand work hits commuters", "Bicholim bus stand redeveloped at Rs 16cr now open", "Bicholim Bus Stand Toilets Shut at Night"]),
 ("issue", "Bicholim bypass roads", ("No later headline found", "Latest headline (May 2024) says the bypass is 90% complete and will open this year. No headline confirming opening was found."),
   ["Bicholim to get two bypasses by 2025", "Bicholim bypass is 90% complete, to open this year"]),
 ("issue", "Bicholim hospital: operation theatre and wards", ("Reported complete", "Latest headline: operation theatre and laser vein-treatment facility inaugurated at Bicholim CHC (Aug 2026). The MLA had said in Aug 2024 the theatre was being used as a godown."),
   ["work order issued to vet hospital in Bicholim", "Community Health Centre Bicholim OT is a godown", "Soon, operation theatres at Bicholim and Marcaim CHCs", "Bicholim hospital’s OPD refurbished", "OT, laser vein treatment facility inaugurated at Bicholim CHC"]),
 ("issue", "Bicholim mortuary", ("Reported open", "Latest headlines (Dec 2026): the newly inaugurated mortuary remained shut 10 days after inauguration."),
   ["Newly inaugurated Bicholim mortuary remains non-functional"]),
 ("issue", "Water supply", ("Reported open", "Latest headline (Jun 2026): leaking pipelines worsen water shortage across Bicholim villages. Supply had been reported restored in Dec 2022."),
   ["Water supply to Bicholim, Bordem areas fully restored", "Bicholim, Mayem face water woes amid pipeline work", "Leaking pipelines worsen water shortage across Bicholim villages"]),
 ("issue", "Mining and ore transport", ("Reported open", "Latest headline (Dec 2026): residents blocked the Vedanta mining gate over dust and road safety."),
   ["Vedanta Limited wins the bid for Bicholim mining block", "Vedanta commences mining in Goa's Bicholim block", "NGT admits appeals challenging environmental clearance", "Mining transport halted in Poira-Bicholim", "Mulgao lease dues: MLA slams official of mining co", "Piligao villagers criticise govt over unresolved mining issues", "Bicholim residents block Vedanta mining gate"]),
 ("issue", "Flooding and river desilting", ("Clearance reported, work not yet reported", "Latest headline (Nov 2026): GCZMA cleared a 2.8-km desilting of the Bicholim river. No headline on the desilting itself being carried out was found."),
   ["Water dept directed to prepare Bicholim flood prevention plan", "Bicholim locals raise flood, drainage concerns", "Two years after proposal submitted, Bicholim river likely to be dredged", "GCZMA clears 2.8-km Bicholim river desilting"]),
 ("issue", "Stray cattle", ("Reported open", "Latest headline (Aug 2026): stray cattle deaths on the Bicholim–Sanquelim road spark outcry."),
   ["Bicholim locals complain of rise in stray cattle menace", "Stray cattle deaths on Bicholim–Sanquelim road"]),
 ("work", "Bicholim market and administrative building", ("In progress", "Latest headline (Dec 2026): the MLA says the new administrative building will be ready soon."),
   ["Bicholim electricity bldg demolished", "Bicholim market roof blown off, vendor injured; MLA sets 3-day repair deadline", "Bicholim admin building to be ready soon: MLA", "Bicholim to get new administrative building"]),
 ("work", "CCTV cameras in the taluka", ("Announced", "Latest headline on the MLA's plan is from Dec 2023 (27 CCTVs). In Oct 2026 residents demanded CCTV to stop illegal river dumping."),
   ["Bicholim MLA to install 27 CCTVs in taluka", "Bicholim residents demand CCTV surveillance to stop illegal river dumping"]),
 ("work", "Pre-monsoon works", ("Demand made", "Jun 2023 headline: the MLA asked for pre-monsoon works to be completed."), ["Complete pre-monsoon works: Shetye"]),
 ("work", "Sarmanas road: MLA's protest against ore trucks", ("Protest reported", "Aug 2026 headline: the MLA used his own car to block ore trucks over a muddy road in Sarmanas."), ["MLA uses personal car to block ore trucks"]),
 ("critic", "Criticism and opposition statements", ("Statements reported", "Headlines in which a party or leader criticises the government on Bicholim matters; none names the MLA personally."),
   ["Streamline Bicholim traffic, says block Cong committee", "Vijai Sardesai Slams Government Over Land Displacement and Neglect of Farmers in Bicholim", "Long-pending panchayat issues unresolved: Bicholim locals"]),
],
16: [
 ("issue", "Ore transport through Mayem", ("Reported open", "Latest headlines (Oct 2026): Mayem gram sabha passed resolutions to tighten mining NOCs; Aug–Sep 2026 protests over muddy road at Sarmanas."),
   ["Mining company temporarily halts ore transportation through Mayem", "HC stops transport of ore via Mayem", "Allows only 50 trucks to ply for five hours a day through Mayem", "Mining NOC spurs storm at Mayem", "Mayem gram sabha passes resolutions to tighten mining NOC", "Mining Transport Halted at Pilgao-Sarmanas"]),
 ("issue", "Mayem Lake tourism", ("Partly addressed", "Latest headline (Jun 2026): kayaking facility inaugurated at Mayem Lake. Earlier headlines (2023–24) record low footfall and a funding plan under Swadesh Darshan 2.0."),
   ["Goa's Mayem lake sees low tourist footfalls", "Locals seek renewed tourism push to revive Mayem Lake", "Mayem to get funding for eco-tourism infra", "Mayem Lake gets tourism booster; new kayaking facility"]),
 ("issue", "Chorao bridge and ferry links", ("In progress", "Latest headline (Jun 2026): CRZ clearance pending; bridge work to begin after approval. Tender had been completed (Mar 2026)."),
   ["Land acquisition for Chorao-Salvador do Mundo Bridge", "Sarmanas to Khandola trial ferry service soon", "MLA Premendra Shet Backs Ro-Ro Ferry Services", "Tender for Salvador do Mundo–Chorao Bridge Completed", "Chorao Bridge: CRZ clearance pending"]),
 ("work", "Statements and proposals in the Assembly", ("Reported", "Headlines of positions the MLA took: a liquor-ban proposal (Jul 2024), scrapping a C&D debris plant (Oct 2024), desilting rivers (Jan 2026), seizure of POP idols (Aug 2026)."),
   ["Premendra Shet in House", "C&D debris plant at Kudchire to be scrapped", "Urges Desilting of Bicholim and Valvanti Rivers", "CM orders seizure of POP Ganesh idols"]),
 ("critic", "Criticism and opposition reaction", ("Reported", "Headlines of colleagues, residents or rival parties pushing back."),
   ["MLA Shet proposes liquor ban, but cannot dampen the spirits", "Mayem residents protest proposed pvt law college", "Arvind Kejriwal after inaugurating party office in Mayem"]),
],
17: [
 ("work", "Sanquelim Fort restoration", ("In progress", "Latest headline (Jun 2026): the Chief Minister says the fort will become a cultural and tourism hub. Jan 2026: restoration nears completion; Jan 2023: delayed by over six months."),
   ["Restoration work of Sanquelim fort delayed", "Restoration of Sanquelim Fort nears completion", "Festival at Sanquelim fort planned to revive market", "Sanquelim fort to emerge as cultural, tourism hub"]),
 ("work", "Road widening and repairs", ("In progress", "Latest headline (Jun 2026): the Chief Minister reviewed road-widening work. Sep 2025: GSIDC allocated ₹36.2 crore; locals demanded road repairs."),
   ["GSIDC allocates Rs 36.2 cr to widen key roads", "Sanquelim locals demand road repairs", "CM reviews road widening work in Sanquelim"]),
 ("work", "Schools, colleges and sports", ("Reported", "Headlines of announcements and inaugurations: pharmacy college (Jun 2025), Khelo Goa centre (Dec 2024), renovated primary schools inaugurated (Oct 2026)."),
   ["Sanquelim will get pharmacy college", "Khelo Goa centres at Ponda, Sanquelim", "inaugurates renovated government primary schools in Sanquelim", "offers to partner with National School of Drama"]),
 ("work", "Municipality: solar, waste, market", ("Reported", "Headlines: solar power project inaugurated at Sanquelim municipality (Oct 2025); four-way waste separation (Aug 2026); new weekly-market space for vendors (Jan 2026)."),
   ["Sawant inaugurates solar power project at Sanquelim", "Sanquelim initiates four-way waste separation", "New space for vendors at Sanquelim weekly market"]),
 ("work", "Development progress statement", ("Statement by the CM", "Jan 2026 headline: the CM says 80% of development works in Sanquelim are complete (a statement, not independently checked). Mar 2026: Sanquelim cited as a model for community farming."),
   ["CM Says 80% Development Works Completed in Sanquelim", "Sanquelim constituency emerges as model for community farming"]),
 ("issue", "Water supply", ("Reported open", "Latest headlines: Sanquelim among areas with most water complaints (Sep 2026); a Sanquelim pipeline considered to diversify Panaji's supply (Dec 2026)."),
   ["Saligao, Sanquelim complained the most over water problems", "Sanquelim pipeline considered to diversify Panaji"]),
 ("issue", "Traffic, bridges and market safety", ("Reported open", "Latest headline (Oct 2026): heavy vehicles flout the height ban at Sanquelim bridge, causing jams. Jul 2023: government to audit Sanquelim bridges."),
   ["Govt to audit Sanquelim bridges", "Heavy vehicles flout ban, cause jams at Sanquelim bridge", "Sanquelim mkt fire: Three shops gutted", "Sanquelim Fish Vendors Oppose New Market"]),
 ("issue", "Waste dump and mining dumps", ("Reported open", "Oct 2025: protest after a death linked to foul smell from a waste dump at Kudne; Jun 2024: locals call for steps to curb landslides from mining dumps."),
   ["Kudne-Sanquelim Residents Protest After Man’s Death", "Sanquelim locals call for steps to curb landslides from mining dumps"]),
 ("critic", "Opposition attacks on the Chief Minister", ("Reported", "Headlines of opposition demands and attacks aimed at the Chief Minister (state-level issues, not specific to the constituency): the Dec 2025 nightclub fire, forest land (Oct 2024), live-in remark (Dec 2026)."),
   ["Opposition Leaders Demand Resignation Of CM Pramod", "CM Pramod Sawant Must Resign", "Burglars break into BJP office in Goa CM’s Sanquelim", "Sunil Kawthankar Demands CM Pramod Sawant’s Resignation", "Congress demands Goa CM Pramod Sawant’s resignation for linking rape cases", "11 eye Cong ticket to take on CM in Sanquelim"]),
],
}
out = {}
for ac, th in T.items():
    L = []
    for kind, topic, (lab, why), frags in th:
        it = [x for x in (find(f) for f in frags) if x]
        it.sort(key=lambda x: x["d"]); L.append(dict(kind=kind, topic=topic, status=lab, basis=why, items=[dict(t=x["t"], s=x["s"], d=x["d"], u=x["u"]) for x in it]))
    out[ac] = L
json.dump(out, open(R / "web/issues_timeline.json", "w", encoding="utf8"), ensure_ascii=False)
print({a: (len(v), sum(len(t["items"]) for t in v)) for a, v in out.items()})
