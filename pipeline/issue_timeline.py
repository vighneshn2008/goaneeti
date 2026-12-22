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
19: [
 ("issue", "Drinking water: worms in tap water", ("Reported open", "Latest headline (Jun 2026): fresh worm sightings in Valpoi tap water escalate safety concerns in Sattari. Earlier headlines: villages short of drinking water (2018), turbid water at Sanvordem (Oct 2025). No headline on a fix was found."),
   ["Forest all around, but Valpoi villages cry for drinking water", "Turbid water irks Sanvordem locals", "Worms found in tap water alarms Valpoi locals", "Worm Found in Valpoi Tap Water, Renewing Concerns", "Worm Found Again in Tap Water at Valpoi", "Fresh Worm Sightings In Valpoi Escalate"]),
 ("issue", "Valpoi community health centre: boy's amputation case", ("Action reported", "Latest headlines (May 2026): the CHC doctor was suspended, a preliminary probe reported serious lapses, and the minister announced Rs 25 lakh aid to the boy's family. No later headline on the final outcome was found."),
   ["Doctor suspended for medical negligence after boy loses leg", "Valpoi CHC Doctor Suspended Over Alleged Negligence", "Boy Loses Leg, Valpoi CHC Doctor Suspended", "Preliminary Probe Finds Serious Lapses In Valpoi CHC", "Announces ₹25 Lakh Aid for Sattari Boy"]),
 ("issue", "Valpoi police station: custodial-assault allegations and vigilance action", ("No outcome reported", "Latest headlines (Nov 2026): the Directorate of Vigilance searched the residence of a suspended police constable in Valpoi. Earlier: a PSI was transferred over custodial-assault allegations (May 2026), people protested for a second day, and a constable was suspended (Sep 2026). No headline on the outcome was found."),
   ["PSI Transferred From Valpoi Police Station Amid Custodial Assault", "PSI’s transfer not enough", "Firecrackers Burst Outside Valpoi Police Station", "Directorate of Vigilance conducts search at suspended police constable", "Vigilance officials search suspended police driver"]),
 ("issue", "Forests, wildlife sanctuary and tiger reserve", ("Statements reported", "Latest headline (Mar 2026): the Government will frame a policy on human-wildlife conflict, the minister said. May and Oct 2025 headlines: Vagheri Hills to be included in a wildlife sanctuary; the minister conveyed local sentiments on a tiger-reserve proposal. No final decision was found in the headlines."),
   ["Valpoi farmers don't want forest reserve", "Vagheri Hills to Be Included in Wildlife Sanctuary", "Conveys Local Sentiments to CEC on Tiger Reserve", "Goa Govt to Frame Policy to Tackle Rising Human"]),
 ("issue", "JNV Valpoi land issue", ("Promise reported", "Latest headline (Jul 2026): the Chief Minister promised a swift solution to the Jawahar Navodaya Vidyalaya land issue. No later headline found."),
   ["CM Promises Swift Solution To JNV Valpoi Land Issue"]),
 ("issue", "Illegal stone quarrying", ("Reported open", "Latest headline (Jul 2026): an environment activist approached the DySP over alleged police inaction on illegal quarrying in Valpoi."),
   ["Environment Activist Approaches DySP Over Valpoi Police"]),
 ("work", "Roads, bridge and bus links", ("Launch reported", "Latest headline (Feb 2026): the Chief Minister launched the Davem–Sanvordem bridge project. Earlier: a new Valpoi–Belagavi route opened for light vehicles (Jun 2023) and a KTCL bus service via Morlem was inaugurated (Jun 2025). No headline on the bridge's completion was found."),
   ["Valpoi's Nanus-Ganjem road", "Put plan in place to tackle traffic snarls", "New Valpoi-Belagavi Route Opened", "New Valpoi-Belagavi road reduces distance", "Inauguration of KTCL Bus Service from Parye to Valpoi", "CM launches Davem–Sanvordem bridge project"]),
 ("work", "Valpoi hospital and health facilities", ("Facilities reported added", "Headlines report a new dialysis unit (Feb 2018) and a physiotherapy centre at the CHC (Aug 2024). In Oct 2025 a headline reported waterlogging near Valpoi hospital after heavy rain."),
   ["Valpoi gets new dialysis unit", "Health dept to adopt Sattari, Sanguem", "New Physiotherapy Centre Opens at Community Health Centre Valpoi", "Heavy Rain Causes Waterlogging Near Valpoi Hospital"]),
 ("work", "Government and civic buildings", ("Reported complete", "Latest headline (Oct 2026): the Chief Minister inaugurated a new zonal agriculture office building in Valpoi. A Dec 2026 headline said the Valpoi BDO office was deserted well before closing time."),
   ["Valpoi Civic Body Leases Out 40 Shops", "CM Pramod Sawant Inaugurates New Zonal Agriculture Office Building in Valpoi", "Valpoi BDO office deserted"]),
 ("work", "Sports ground and waste management", ("Announced", "Oct 2022: the minister said Valpoi would get two futsal grounds. Aug 2026: an RFID-enabled waste-management model in Valpoi and Usgao was reviewed. No headline confirming completion was found."),
   ["Valpoi to have two futsal grounds", "RFID-Enabled Waste Management Model in Valpoi"]),
 ("critic", "Section 39A land-use law: protests and the minister's replies", ("Statements reported", "Latest headlines (Jul 2026): the minister said Section 39A will permanently protect eco-sensitive areas, while an activist demanded his resignation. Earlier: protesters marched to his home (Feb 2026) and thousands gathered in Valpoi to support him (Mar 2026). Allegations and replies are statements, not findings."),
   ["Responds to Justice Rebello", "Congress caused maximum land conversions", "Cops drag Goa MLA out of govt office", "Protesters march to minister", "Thousands gather in Valpoi to support Vishwajit Rane", "554 survey numbers converted into NDZ", "Section 39A to Permanently Protect", "Anti-39A Anger Grows"]),
 ("critic", "Karapur land-case allegations", ("Allegations reported", "Latest headline (Aug 2026): a Congress leader sought an ACB probe into a land mutation at Karapur. Earlier headlines report a protest by villagers, claims by a family member (Jun 2026) and the minister saying a legal process will follow (Jul 2026). These are allegations; no finding was found in the headlines."),
   ["The Samiti argues that farmers were cheated", "Cheated Lodha Too", "Karapur-Sarvan Protest Reaching Delhi", "Files Complaint Against Verna PI, SDPO", "Milind Prabhu Seeks ACB Probe into Karapur"]),
 ("critic", "Health-department jobs and loss allegations (2025)", ("Statements reported", "Latest headlines (Jun 2025): Congress demanded the Health Minister's sacking, protests were held outside GMCH, and the minister apologised to a doctor and said anyone with proof of bribery for jobs should file an FIR. Mar 2025: the Congress alleged a Rs 7 crore loss; the minister said there is no issue. These are allegations and replies, not findings."),
   ["Cong Raises Allegations Against Vishwajit Rane Over Rs 7 Cr", "File FIR, if someone has proof of me accepting bribe", "Congress party demands sacking", "Protests outside GMCH", "apologises to Dr Rudresh Kuttikar"]),
 ("critic", "Opposition activity in Valpoi ahead of 2027", ("Statements reported", "Latest headlines (Sep to Nov 2026): the Congress said it is sharpening its focus on Valpoi, and Congress workers protested the vandalism of a candidate's banners. A former Congress block president joined the AAP (Nov 2025). These describe party activity, not outcomes."),
   ["Arjun Gurav, Former Congress Block President", "Congress Makes Organisational Push in Sattari", "Congress Focuses On Grassroots Strengthening", "PK effect: Will MLA rulers of Valpoi", "Congress Draws Line on Defectors", "Congress workers protest vandalism of Milind Prabhu"]),
],
8: [
 ("issue", "Dance bars and illegal nightclubs", ("Reported open", "Latest headlines (Aug 2026): the panchayat sealed four clubs at Saunta Vaddo and was then told to remove the seals. Earlier: a police notice on dance bars was reported (Jan 2022), two bars were sealed (Dec 2022), the police inspector was reported under scanner (Jan 2023) and the High Court ordered action (Dec 2023). Headlines only; no outcome of the 2026 dispute was found."),
   ["reveals Calangute PI", "Quick Action: Two dance bars sealed", "Illegal Dance Bars: Calangute VP", "Calangute PI comes under scanner for failure to act against dance bars", "bars exist in Calangute", "Finally, Goa HC orders action against illegal dance bars", "After HC Rap, Goa Govt cracks down on Illegal Nightclubs", "Illegal Clubs In Residential Areas Of Calangute To Face Action", "Calangute Panchayat Seals Four Saunta Vaddo Clubs", "Calangute Panchayat Told To Remove Seals From Four Clubs"]),
 ("issue", "Tourism slump, shacks and nightlife", ("Reported open", "Latest headlines (Dec 2025 to Jun 2026): the MLA said more accommodation options make tourists less visible; shacks were reported shut with few tourists (Apr 2026); locals pushed back on charter-season crowding (Jun 2026). Earlier: he led shack owners to the Chief Minister over licence fees (Sep 2022) and made a remark on idli-sambar in beach shacks that drew wide coverage (Feb 2025)."),
   ["Where are the foreign tourists, asks Michael Lobo", "Michael Lobo leads shack owners to CM", "Goa MLA Michael Lobo Blames Idli-Sambar", "Michael Lobo Urges Goa Government to Bring Sunburn Festival Back", "Rise in Accommodation Options Makes Tourists Less Visible", "Shacks Shut in Calangute", "Overtourism or Opportunity"]),
 ("issue", "Touts and tourist harassment", ("Reported open", "Latest headlines (Jul 2025): the panchayat said touts and photographers were getting tourism permits without its knowledge. Earlier: 76 touts were fined and 25 arrested at the beach (Oct and Dec 2024)."),
   ["76 touts face fines", "25 touts arrested", "Crack Down on Touts, Illegal Agents", "Left in Dark as Touts"]),
 ("issue", "Traffic, parking and roads", ("Reported open", "Latest headlines (Oct to Dec 2026): residents protested road works by GSIDC in Calangute (Oct 2026) and the panchayat issued receipts at a temporary parking zone (Dec 2026). Earlier: temporary parking plans for Calangute-Baga (Dec 2024) and a call for a bypass (Dec 2024); traffic violations were reported up 128% in Jan to May 2026."),
   ["works on to improve busy Calangute-Mapusa road", "Urgent Need for a Bypass Road to Calangute Coastal Belt", "Temporary Parking Plans in Calangute-Baga", "128% surge in traffic violations", "Residents protest GSIDC road works", "Receipts issued at temporary parking zone"]),
 ("issue", "Water supply", ("Reported open", "Latest headlines (Oct to Dec 2026): a Tillari shutdown was reported to delay Calangute water plans, residents reported persistent shortages despite a new pumping station (Nov 2026) and a pipeline burst amid road works (Dec 2026). The MLA had promised 24x7 water just before the 2021 elections."),
   ["promises 24 x 7 water supply", "Tillari shutdown to delay Calangute water plans", "persistent water shortages despite new pumping station", "Water pipeline bursts in Calangute amid road works"]),
 ("issue", "Parra land filling, plan changes and court cases", ("Reported open", "Latest headline (Sep 2023): the High Court issued notice on a Goa Foundation petition on the Calangute and Parra outline development plans. In May 2022 an FIR was reported for land filling at Parra, a minister said the MLA and his spouse were booked for land filling and tree cutting, and the MLA said he was being personally targeted. These are allegations and replies, not findings; no later headline on the outcome was found."),
   ["Goa: FIR against Lobo duo for illegal land filling at Parra", "wife booked for land filling", "Vishwajit Rane is personally targeting me", "How can same TCP officers scrap their own plan", "TCP notifies changes in Calangute-Candolim", "GOA GOVT HAS GONE AGAINST ASSURANCE GIVEN TO NGT", "HC issues notice on Goa Foundation PIL"]),
 ("issue", "Nazri Beach Resort and alleged illegal construction", ("Reported in court", "Latest headlines (Nov 2026): the Bombay High Court issued notices to the MLA over an alleged illegal construction at Anjuna, and the court sought replies from him and officials. Earlier: the High Court issued notice over a long-pending demolition at the Nazri Beach Resort (Dec 2025), he told the court he would demolish the illegal portion by 31 May (Feb 2026) and demolition of a portion of a resort linked to him began (Jun 2026). Court notices record allegations, not findings."),
   ["HC issues notice to Calangute MLA over long-pending demolition", "Nazri Beach Resort Case", "Demolition of Portion of Resort Linked to Michael Lobo", "Bombay High Court Issues Notices to Calangute MLA", "Goa HC Takes Up Anjuna Coastal Construction Issue"]),
 ("issue", "Watersports boat accident (Dec 2024)", ("Action reported", "Dec 2024: over 20 people were rescued after a tourist boat capsized off Calangute; the operator's licence was suspended and two people were arrested. No later headline on the case was found."),
   ["Watersports Boat Accident at Calangute", "Over 20 rescued after tourist boat capsizes", "Calangute Boat Tragedy: License suspended"]),
 ("issue", "Drugs, nightlife safety and crime", ("Reported open", "Latest headlines (Dec 2025 to Dec 2026): the MLA sought strict action on nightclub safety lapses (Dec 2025), ordered a crackdown on illegal massage parlours in Baga (Apr 2026), clarified names given in a drug-related case (Aug 2026) and called for a ban on casinos along the coast after a shooting at Calangute (Dec 2026)."),
   ["Youth Turning to Theft", "Drug Smuggling Racket Busted Inside Colvale Jail", "Michael Lobo Seeks Strict Action on Nightclub Safety Lapses", "Illegal Massage Parlours in Baga", "Michael Lobo Clarifies Names Given in Drug-Related Case", "Michael Lobo Calls for Ban on Casinos"]),
 ("issue", "Shivaji statue row (2023)", ("No later headline found", "Latest headlines (Jun 2023): stones were pelted at the Calangute panchayat office during protests over the removal of a statue, a minister said the sarpanch was wrong, and the sarpanch said people had been misled. No later headline was found."),
   ["Calangute Panchayat Office During Protests", "Calangute Sarpanch was wrong", "People were misled by certain section from Calangute"]),
 ("issue", "Trees and road widening", ("Assurances given", "Headlines (Dec 2023, Feb 2024, Apr 2026): the MLA said trees under road widening in Calangute would be saved, those on the Nagoa road would not be axed, and no trees would be cut for Calangute works. No headline confirming the outcome was found."),
   ["Trees Coming Under Road-Widening In Calangute To Be Saved", "Trees on Nagoa road", "No Trees to Be Cut for Calangute Works"]),
 ("work", "Utility and infrastructure works", ("In progress", "Latest headlines (Sep to Oct 2026): the MLA defended the Calangute utility works and a road was inaugurated. Oct 2025: he and a minister inspected power and infrastructure works said to be worth Rs 600 crore in Calangute and Saligao. Jul 2026: a Rs 15 crore makeover of the Poriat stadium was reported. No headline confirming completion was found."),
   ["Michael Lobo, Kedar Naik Inspect", "Lobo defends Calangute utility works", "Road Inaugurated in Calangute", "Poriat stadium set for", "New Street lights Illuminate Calangute Main Road"]),
 ("critic", "Defection from Congress to BJP (2022)", ("Statements reported", "Latest headlines (Sep 2026): Congress workers burned effigies of defectors in Calangute and the MLA hit back; the Congress said its doors were closed to defectors. Earlier: eight of 11 Congress MLAs joined the BJP (Sep 2022) and the Speaker dismissed the Congress's disqualification plea against two of them (May 2024). Statements by opponents are allegations or opinions, not findings."),
   ["Congress Collapses In Goa", "Goa Speaker Ramesh Tawadkar dismisses Congress", "Congress Burns Effigies Of Defectors In Calangute", "Congress Says Doors Closed to Defectors", "Goa: Congress leaders Michael Lobo and Digambar Kamat refute defection allegations"]),
 ("critic", "Rivals' criticism in Calangute", ("Statements reported", "Latest headlines (Oct to Nov 2026): a former sarpanch moved to resign from the BJP and blamed the MLA, residents demanded a white paper on Rs 500 crore of development funds (Oct 2026), and Calangute Congress demanded scrapping of a proposed GTDC shopping complex (Nov 2026). Earlier: the state Congress president said illegally converted lands show his work (Oct 2022), a former MLA alleged a setting with another politician (Oct 2023) and a rival challenged him over constructions (Oct 2025). These are allegations or opinions, not findings."),
   ["Manoj Parab and Michael Lobo", "Sudesh Mayekar Challenges MLA Michael Lobo", "demand white paper", "Former Sarpanch Roshan Redkar Moves to Resign", "Calangute Congress Demands Scrapping of Proposed GTDC", "Illegally converted huge lands show"]),
],}
M19 = [
 ("ministry", "Health: hospitals, cancer care and ambulances", ("Announcements and openings reported", "Latest headline (Dec 2026): the state plans more dialysis centres and 40 advanced ambulances. Earlier headlines report a second sub-district hospital planned at Curchorem (Jan 2024), operation theatres planned at Bicholim and Marcaim CHCs (Mar 2025), an MRI facility inaugurated at the South Goa District Hospital (Jul 2026) and chemotherapy services starting at the district hospitals (Jun 2026). Each rests on a news report; completion is not confirmed by the headlines."),
   ["Curchorem to get Goa", "Soon, operation theatres at Bicholim", "Chemotherapy Services to Begin", "Reviews South Goa District Hospital", "Inaugurates MRI Facility at South Goa District Hospital", "Inspects Work on State Cancer Institute", "Goa to Commission 40 New Ambulances", "Goa plans more dialysis centres"]),
 ("ministry", "Health: new schemes, policies and pilots", ("Announced", "Latest headline (Dec 2026): a Goa AI-based healthcare monitoring pilot for up to 550 patients was announced. Earlier: free hemophilia treatment (Apr 2026), an adult vaccination policy (Sep 2026), a Rs 120 crore yearly home-based care plan (Dec 2026) and an AI lung-cancer screening initiative (Dec 2026). These are announcements; results are not in the headlines."),
   ["Free Treatment for Hemophilia", "Adult Vaccination Policy", "Ozempic-Like Drug", "Healthcare Expansion to Open Hundreds of Jobs", "Home-Based Care", "AI-Powered Lung Cancer Screening", "AI-Based Healthcare Monitoring Pilot"]),
 ("ministry", "Health: inspections and responses to incidents", ("Actions reported", "Latest headline (Oct 2026): the minister pledged action on Margao infrastructure and service complaints, after a midnight inspection at the Goa Medical College hospital (Oct 2026). Earlier: an inquiry ordered into a power outage at the Mapusa district hospital (Jun 2026) and a project halted over water contamination at Dabolim (Apr 2026). The headlines do not report the outcomes."),
   ["Orders Inquiry Into Four-Hour Power Outage", "Blames Builder, Orders Project Halt", "Midnight Inspection at GMCH", "Margao infrastructure and service complaints"]),
 ("ministry", "Food and drug safety (FDA)", ("Enforcement reported", "Latest headline (Nov 2026): the Food and Drugs Administration destroyed 2,450 kg of chicken in Margao and Verna after seizing 6,000 kg in two months. Earlier headlines report a strengthened monitoring drive (May 2026)."),
   ["FDA Strengthening Food", "Restaurants Buying Meat", "FDA Crackdown on Illegal Transportation", "FDA Seizes 6,000 Kg", "Destruction of 2,450 Kg"]),
 ("ministry", "Town and country planning (TCP)", ("Statements reported", "Latest headline (Jul 2026): the minister said Section 39A will permanently protect eco-sensitive areas. Earlier: TCP revenue of Rs 710 crore in five years (Jan 2026), steep fines for illegal hill cutting (Jun 2026), 554 survey numbers converted into No Development Zone (Jun 2026). Protests against the law are on the Opposition tab. These are the minister's statements, not audited."),
   ["TCP Dept Generated Rs 710 Crore", "Steep Fines for Illegal Hill Cutting", "TCP Board to Protect All Private Forests", "13,000 Mangrove Survey Numbers", "554 survey numbers converted into NDZ", "Section 39A to Permanently Protect"]),
 ("ministry", "Forests, wildlife and environment", ("Statements reported", "Latest headline (Dec 2026): a marine conservation task force with NGOs and scientists is planned. Earlier: Vagheri Hills to be included in a wildlife sanctuary (May 2025), local sentiments on a tiger-reserve proposal conveyed to the CEC (Oct 2025) and a policy on human-wildlife conflict (Mar 2026)."),
   ["Vagheri Hills to Be Included in Wildlife Sanctuary", "Conveys Local Sentiments to CEC on Tiger Reserve", "Frame Policy to Tackle Rising Human", "Meets Union Minister Bhupender Yadav", "Marine Conservation Task Force"]),
 ("ministry", "Women and child development", ("Statements reported", "Latest headline (Oct 2025): Rashtriya Poshan Maah marked in Goa. Mar 2025: the minister asked MLAs to identify land for cluster-based anganwadis across Goa."),
   ["Identify land to build cluster based Anganwadi", "Rashtriya Poshan Maah"]),
 ("ministry", "Urban development: markets", ("Statements reported", "Latest headline (Oct 2026): Vasco market fire victims to get rebuilt shops through GSIDC, the minister said. Apr 2026: Mapusa market vendors continued a shutdown despite assurances."),
   ["Mapusa Market Vendors Continue Shutdown", "Vasco market fire victims"]),
]
M17 = [
 ("ministry", "Infrastructure and public works", ("Openings and launches reported", "Latest headline (Dec 2026): the Chief Minister said the Gaundalim overbridge will open before April 2027 and the Vasco fire station by January end. Earlier: the Zuari bridge (Dec 2022), a Tuem water plant due in March (Feb 2026) and the Bicholim bus stand (Sep 2026)."),
   ["drives car on new Zuari bridge", "Har Ghar Nal Se Jal", "Tuem water plant to go live", "Gaundalim overbridge to open", "Vasco fire station project", "Redeveloped KTC Bus Stand at Bicholim", "CM inaugurates sub-yard building at Canacona"]),
 ("ministry", "Mining", ("Statements reported", "Latest headline (Dec 2026): the Chief Minister met the Union Mines Minister to discuss the mining sector. Earlier: a mining block deal with Vedanta (Feb 2024), protection for temples and homes in leases (Jul 2024), an extended debt relief scheme (Apr 2026) and an appeal to locals not to oppose mining (Nov 2026)."),
   ["MPDA Deal with Vedanta", "Temples and residences in mining leases", "mining debt relief scheme extended", "Urges Locals Not to Oppose Mining", "Union Mines Minister Kishan Reddy"]),
 ("ministry", "Jobs and recruitment", ("Promises reported", "Latest headline (Dec 2026): the Chief Minister promised secure employment for every Goan youth by the next Liberation Day and said police vacancies will be filled in 8 months. Apr 2025: non-teaching jobs at the Tivim university to go to locals."),
   ["non-teaching jobs at Tivim varsity", "Appointment Letters to 10 Freedom", "Police vacancies to be filled", "SECURE EMPLOYMENT FOR EVERY GOAN YOUTH"]),
 ("ministry", "Cabinet changes", ("Changes reported", "Latest headline (Nov 2026): a new minister was sworn in ahead of the 2027 polls. Earlier: cabinet expansion (Apr 2022) and a minister dropped on Revolution Day (Jun 2025)."),
   ["expands cabinet, inducts 3 new ministers", "Govind Gaude Dropped", "Sankalp Amonkar sworn in as minister"]),
 ("ministry", "Responses to incidents and complaints", ("Actions reported", "Latest headline (Dec 2026): a vigilance probe into the Doddamani land case and an inspection of fish-meal plants at Cuncolim were ordered. Dec 2025: after a nightclub fire the Chief Minister announced Rs 5 lakh ex-gratia and ordered a shack demolished. The headlines do not report outcomes."),
   ["announces 5 lakh ex-gratia", "orders demolition of Luthras", "Vigilance probe into Doddamani", "inspection of Cuncolim fish meal"]),
]
for _k, _v in ((19, M19), (17, M17)): T[_k] = T[_k] + _v

M19 += [
 ("msum", "Health (including food and drug safety)", ("", "New hospital facilities and schemes reported (latest Dec 2026); opposition demanded his sacking (Jun 2025) and alleged a Rs 7 crore loss, which he denied. Allegations, not findings."),
   ["Cong Raises Allegations Against Vishwajit Rane Over Rs 7 Cr", "Congress party demands sacking", "Protests outside GMCH", "Doctor suspended for medical negligence", "Goa plans more dialysis centres"]),
 ("msum", "Town and country planning and urban development", ("", "Hill-cutting fines and No Development Zone conversions reported; protesters demanded his resignation over Section 39A (Feb to Jul 2026) and he said it protects eco-sensitive land. Opinions, not findings."),
   ["Protesters march to minister", "Anti-39A Anger Grows", "Section 39A to Permanently Protect", "TCP Dept Generated Rs 710 Crore", "Mapusa Market Vendors Continue Shutdown"]),
 ("msum", "Forests, wildlife and environment", ("", "Sanctuary extension, a human-wildlife policy and a marine task force reported; Valpoi farmers protested a forest reserve in 2019. No other opposition found."),
   ["Valpoi farmers don't want forest reserve", "Vagheri Hills to Be Included in Wildlife Sanctuary", "Frame Policy to Tackle Rising Human", "Marine Conservation Task Force"]),
 ("msum", "Women and child development", ("", "Only an anganwadi land call (Mar 2025) and a nutrition-month event (Oct 2025) reported; no opposition found."),
   ["Identify land to build cluster based Anganwadi", "Rashtriya Poshan Maah"]),
]
M17 += [
 ("msum", "Chief Minister", ("", "Bridge, water, bus-stand and fire-station projects, mining and jobs announcements reported; opposition demanded his resignation and criticised his Dec 2026 remark on rape cases. Opinions, not findings."),
   ["Opposition Leaders Demand Resignation Of CM", "Congress Slams Goa CM Pramod Sawant Over", "Sawant hits back at Rahul", "Gaundalim overbridge to open", "Union Mines Minister Kishan Reddy"]),
]
for _k, _v in ((19, M19[-4:]), (17, M17[-1:])): T[_k] = T[_k] + _v
PTF = {"Health: hospitals, cancer care and ambulances": "Health (including food and drug safety)", "Health: new schemes, policies and pilots": "Health (including food and drug safety)",
       "Health: inspections and responses to incidents": "Health (including food and drug safety)", "Food and drug safety (FDA)": "Health (including food and drug safety)",
       "Town and country planning (TCP)": "Town and country planning and urban development", "Urban development: markets": "Town and country planning and urban development",
       "Forests, wildlife and environment": "Forests, wildlife and environment", "Women and child development": "Women and child development",
       "Section 39A land-use law: protests and the minister's replies": "Town and country planning and urban development",
       "Health-department jobs and loss allegations (2025)": "Health (including food and drug safety)",
       "Opposition attacks on the Chief Minister": "Chief Minister"}

out = {}
for ac, th in T.items():
    L = []
    for kind, topic, (lab, why), frags in th:
        it = [x for x in (find(f) for f in frags) if x]
        it.sort(key=lambda x: x["d"]); L.append(dict(ptf=PTF.get(topic, "Chief Minister" if ac == 17 and kind == "ministry" else ""), kind=kind, topic=topic, status=lab, basis=why, items=[dict(t=x["t"], s=x["s"], d=x["d"], u=x["u"]) for x in it]))
    out[ac] = L
json.dump(out, open(R / "web/issues_timeline.json", "w", encoding="utf8"), ensure_ascii=False)
print({a: (len(v), sum(len(t["items"]) for t in v)) for a, v in out.items()})
