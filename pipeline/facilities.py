"""Named facilities that works, issues and Assembly questions refer to.
A pin is placed ONLY where OpenStreetMap has a feature with that name; the OSM element id is kept as the source. A facility with no OSM feature is not pinned and not listed here.
Items whose text matches `rx` are attached to the facility (kind decides the icon). Nothing is placed at a village or constituency centre."""
F = [  # id, name, kind, lat, lon, OSM element, note, regex over the item text
 ("mayem-lake", "Mayem Lake", "lake", 15.5746, 73.9406, "way/1382978444", "", r"mayem lake|maem lake"),
 ("sanquelim-phc", "Primary Health Centre, Sanquelim", "health", 15.5568, 74.0161, "way/546557225", "", r"(health cent\w+|hospital).{0,25}sanquelim|sanquelim.{0,25}(health cent\w+|hospital)"),
 ("sanquelim-market", "Sanquelim Municipal Market", "market", 15.5624, 74.0081, "way/1020109702", "", r"sanquelim.{0,20}market|market.{0,20}sanquelim"),
 ("sanquelim-bus", "Sankhali (Sanquelim) KTC bus stand", "bus", 15.5612, 74.0100, "way/1219810096", "", r"(sanquelim|sankhali).{0,40}bus (stand|stop)|bus (stand|stop).{0,40}(sanquelim|sankhali)"),
 ("bicholim-bus", "Bicholim bus stand", "bus", 15.5884, 73.9498, "way/1219847664", "", r"bus stand (at|in) bicholim|bicholim bus stand|kadamba bus stand|ktc bus stand"),
 ("bicholim-hospital", "Bicholim Hospital (community health centre)", "health", 15.5888, 73.9655, "node/7671188453", "OSM names it \"Bicholim Hospital\"; matched by name.", r"community health cent\w+.{0,12}bicholim|chc.{0,6}bicholim|bicholim.{0,8}\bchc|bicholim hospital"),
 ("sarmanas-ferry", "Sarmanas ferry", "ferry", 15.5445, 73.9604, "node/4275460390", "", r"sarmanas|ferry.{0,40}(pilgao|piligao|tonca)|(pilgao|piligao).{0,30}ferry|tonca marcel"),
 ("naroa-ferry", "Naroa ferry", "ferry", 15.5408, 73.9231, "node/2576328658", "", r"naroa ferry|ferry.{0,20}naroa"),
 ("chorao-ferry", "Chorao-Ribandar ferry (jetty)", "ferry", 15.5131, 73.8708, "node/728175910", "", r"chorao.{0,12}ferry|ferr\w+ (operating )?in chorao"),
 ("betim-ferry", "Betim ferry terminal", "ferry", 15.5057, 73.8255, "node/2537811205", "", r"betim ferry|ferry (point|ramp).{0,8}betim"),
 ("bicholim-highschool", "Government High School, Bicholim", "school", 15.5886, 73.9483, "way/1466791324", "", r"government high school.{0,8}bicholim|high school bicholim"),
 ("salaulim-dam", "Salaulim Dam", "dam", 15.2137, 74.1796, "way/782347717", "", r"salaulim dam"),
 ("gmc-bambolim", "Goa Medical College, Bambolim", "health", 15.4650, 73.8619, "way/1505956486", "", r"goa medical college"),
 ("asilo-mapusa", "North Goa District Hospital, Mapusa", "health", 15.5969, 73.8203, "way/1155613086", "OSM names it \"District Hospital, Mapusa\".", r"north goa district hospital"),
]
