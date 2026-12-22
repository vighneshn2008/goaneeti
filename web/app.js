(function () {
  "use strict";
  const D = window.GN_DATA, S = D.sources, DIR = D.directory, PROFILED = Object.fromEntries(D.constituencies.map((c) => [c.ac_no, c])), LEG = D.legislature || {};
  const dirBy = Object.fromEntries(DIR.map((d) => [d.ac_no, d]));
  const $ = (s, r = document) => r.querySelector(s);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (n) => (typeof n === "number" ? n.toLocaleString("en-IN") : n);
  const inr = (n) => (n == null ? "—" : "₹" + n.toLocaleString("en-IN"));
  const cr = (n) => (n == null ? "—" : "₹" + (n / 1e7).toFixed(2) + " Cr");
  const strip = (n) => n.replace(/^(Shri|Smt|Dr)\.\s*/, "");
  const pad = (n) => String(n).padStart(2, "0");
  const PCOL = { BJP: "#F28C28", INC: "#3b7ea1", MAG: "#8a5a9e", IND: "#5c6f7a", "?": "#d6cdb6" };
  const ABB = { "Bharatiya Janata Party": "BJP", "Indian National Congress": "INC", "Maharashtrawadi Gomantak Party": "MAG", Independent: "IND" };
  const CHIP = { "Primary-source verified": "c-prim", "Independently corroborated": "c-prim", "Multiple-source supported": "c-multi", "Single-source reported": "c-single", "Partially verified": "c-single", "Conflicting evidence": "c-conf" };
  const chipFull = (s) => `<span class="chip ${CHIP[s] || "c-none"}">${esc(s)}</span>`;
  const chip = () => ""; // labels live in the notes at the end of each page
  let FN = [];
  const cb = (claim, label, sources) => { const key = (claim || "") + "|" + (sources || []).join(","); let i = FN.findIndex((f) => f.key === key); if (i < 0) { FN.push({ key, claim: claim || "", label: label || "", sources: sources || [] }); i = FN.length - 1; } return `<sup class="fn" data-fn="${i}" tabindex="0" title="Source and notes">${i + 1}</sup>`; };
  const openBtn = (claim, label, sources) => `<button class="src" data-c="${claim || ""}" data-l="${esc(label || "")}" data-s="${(sources || []).join(",")}">Open</button>`;
  let ALL_P = null; const allClaims = () => (ALL_P = ALL_P || fetch("api/claims.json").then((r) => r.json()));
  let CLAIMS_P = null; const claimMap = () => (CLAIMS_P = CLAIMS_P || allClaims().then((l) => Object.fromEntries(l.map((c) => [c.claim_id, c]))).catch(() => ({})));
  const notesHtml = () => !FN.length ? "" : `<section class="s alt notes"><div class="wrap"><h3>References</h3><p class="sub">Numbers in the page match the list below. Tap a number to open the full evidence.</p><ol>${FN.map((f, i) => `<li id="fn${i}"><b>${esc(f.label || "Reference")}</b>${f.claim ? ` <span class="st" data-st="${esc(f.claim)}"></span>` : ""}<br><small>${(f.sources.length ? f.sources : []).filter((s) => S[s]).map((s) => `${esc(S[s].publisher)} · <a href="${esc(S[s].url)}" target="_blank" rel="noopener noreferrer">${esc(S[s].title.slice(0, 80))}</a> · retrieved ${esc(S[s].retrieved.slice(0, 10))}`).join("<br>") || (f.claim ? "References listed in the evidence view" : "")}</small> <a href="#" class="fnopen" data-fn="${i}">Evidence →</a></li>`).join("")}</ol></div></section>`;
  async function fillNotes() { const els = document.querySelectorAll("[data-st]"); if (!els.length) return; const m = await claimMap(); els.forEach((e) => { const c = m[e.dataset.st]; if (!c) return; e.innerHTML = chipFull(c.verification_status) + (c.alternatives ? `<span class="alt-box" style="display:block"><b>References disagree:</b> ${c.alternatives.map((x) => `${esc(fmt(x.value))} (${esc(x.label)})`).join(" · ")}</span>` : "") + (c.note ? ` <small style="color:#747D82">${esc(c.note)}</small>` : ""); }); }
  const councilClaim = (d) => `CLM-${pad(d.ac_no)}-dir-council`;

  function partyOf(ac) {
    const p = PROFILED[ac]; if (p) return ABB[p.party] || p.party;
    const d = dirBy[ac]; if (d && d.council) return ABB[d.council.party] || d.council.party; const ph = ((D.affidavit_only || {})[ac] || {}).party_history; return ph && ph.events.length ? ph.events[ph.events.length - 1].party : null;
  }
  const roleOf = (d) => (d.council ? (d.ac_no === 17 ? "Chief Minister" : "Cabinet Minister") : null);
  const marginOf = (d) => (PROFILED[d.ac_no] ? PROFILED[d.ac_no].margin : d.won);
  const composition = () => { const c = {}; DIR.forEach((d) => { const p = partyOf(d.ac_no) || "?"; c[p] = (c[p] || 0) + 1; }); return c; };
  const legTotal = () => Object.values(legAll()).reduce((a, l) => a + l.total, 0);
  const nLeg = () => Object.values(legAll()).filter((l) => l.total).length;
  const fdate = (iso) => new Date(iso + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });

  // ---------- map ----------
  const pts = D.geometry.flatMap((g) => (g.rings || [g.ring]).flat());
  const B = { x0: Math.min(...pts.map((p) => p[0])), x1: Math.max(...pts.map((p) => p[0])), y0: Math.min(...pts.map((p) => p[1])), y1: Math.max(...pts.map((p) => p[1])) };
  const K = Math.cos(((B.y0 + B.y1) / 2) * Math.PI / 180), MW = 560, MH = 500, PAD = 40;
  const SC = Math.min((MW - 2 * PAD) / ((B.x1 - B.x0) * K), (MH - 2 * PAD) / (B.y1 - B.y0));
  const prj = (p) => [PAD + (p[0] - B.x0) * K * SC, MH - PAD - (p[1] - B.y0) * SC];
  function mapSVG(o) {
    const paths = D.geometry.filter((g) => dirBy[g.ac_no]).map((g) => {
      const d = dirBy[g.ac_no]; const rs = (g.rings || [g.ring]).map((r) => r.map(prj)), xs = rs.reduce((m, r) => (r.length > m.length ? r : m), []), dd = rs.map((r) => "M" + r.map((p) => p.map((v) => v.toFixed(1)).join(",")).join("L") + "Z").join("");
      const cx = xs.reduce((a, b) => a + b[0], 0) / xs.length, cy = xs.reduce((a, b) => a + b[1], 0) / xs.length;
      const dim = o.match && !o.match(d) ? " dim" : "";
      return `<path class="ac${dim}${o.sel === g.ac_no ? " sel" : ""}" data-ac="${g.ac_no}" tabindex="0" d="${dd}" fill="${o.fill(d)}" aria-label="${esc(d.ac)}"/>${o.labels === false ? "" : `<text class="aclab" x="${cx.toFixed(0)}" y="${cy.toFixed(0)}">${esc(d.ac)}</text>`}`;
    }).join("");
    return `<svg class="map" viewBox="0 0 ${MW} ${MH}" role="img" aria-label="Constituency map">${paths}</svg><div class="maptip" hidden></div>`;
  }
  function bindMap(root, onSel) {
    const tip = $(".maptip", root); if (!tip) return;
    root.querySelectorAll("path.ac").forEach((p) => {
      const d = dirBy[+p.dataset.ac];
      p.onmousemove = (e) => { const r = root.getBoundingClientRect(); tip.hidden = false; tip.style.left = Math.max(0, Math.min(e.clientX - r.left + 14, r.width - 240)) + "px"; tip.style.top = e.clientY - r.top + 14 + "px";
        tip.innerHTML = `<b>${esc(d.ac)}</b>${esc(d.mla)}<br>${esc(partyOf(d.ac_no) || "Party: not yet researched")}${roleOf(d) ? " · " + roleOf(d) : ""}<br>2022 margin: ${fmt(marginOf(d))} votes`; };
      p.onmouseleave = () => (tip.hidden = true); p.onclick = () => onSel(+p.dataset.ac); p.onkeydown = (e) => e.key === "Enter" && onSel(+p.dataset.ac);
    });
  }
  const partyFill = (d) => PCOL[partyOf(d.ac_no) || "?"];
  const mMax = Math.max(...DIR.map(marginOf));
  const marginFill = (d) => { const t = marginOf(d) / mMax; return `hsl(160,${30 + 30 * t}%,${80 - 44 * t}%)`; };

  // ---------- charts ----------
  function donut(sl, size, label) {
    const tot = sl.reduce((a, s) => a + s.v, 0) || 1; let a0 = -Math.PI / 2; const R = size / 2, r = R * 0.62;
    const P = (a, rr) => [R + rr * Math.cos(a), R + rr * Math.sin(a)];
    const arcs = sl.filter((s) => s.v).map((s) => { const a1 = a0 + (s.v / tot) * 2 * Math.PI - 0.0001, big = a1 - a0 > Math.PI ? 1 : 0;
      const [x0, y0] = P(a0, R), [x1, y1] = P(a1, R), [x2, y2] = P(a1, r), [x3, y3] = P(a0, r); a0 = a1 + 0.0001;
      return `<path d="M${x0},${y0}A${R},${R} 0 ${big} 1 ${x1},${y1}L${x2},${y2}A${r},${r} 0 ${big} 0 ${x3},${y3}Z" fill="${s.c}"><title>${esc(s.l)}: ${s.v}</title></path>`; }).join("");
    return `<svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}" role="img" aria-label="${esc(label || "chart")}" style="flex:none">${arcs}<text x="${R}" y="${R + size / 18}" text-anchor="middle" font-family="Fraunces,Georgia,serif" font-size="${size / 5.5}" fill="#10283A" font-weight="600">${tot}</text></svg>`;
  }
  function stackBars(years, series) {
    const W = 520, H = 220, L = 34, Bt = 28, T = 10, mx = Math.max(1, ...years.map((y) => series.reduce((a, s) => a + (s.data[y] || 0), 0)));
    const bw = (W - L) / years.length;
    let out = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Questions by year">`;
    [0, 0.5, 1].forEach((f) => { const y = H - Bt - f * (H - Bt - T); out += `<line x1="${L}" x2="${W}" y1="${y}" y2="${y}" stroke="#e3dccb"/><text x="${L - 6}" y="${y + 4}" text-anchor="end" font-size="10" fill="#747D82">${Math.round(mx * f)}</text>`; });
    years.forEach((yr, i) => { let acc = 0; series.forEach((s) => { const v = s.data[yr] || 0, h = (v / mx) * (H - Bt - T); out += `<rect x="${L + i * bw + bw * 0.2}" y="${H - Bt - acc - h}" width="${bw * 0.6}" height="${h}" fill="${s.c}"><title>${esc(s.l)} ${yr}: ${v}</title></rect>`; acc += h; });
      out += `<text x="${L + i * bw + bw / 2}" y="${H - 8}" text-anchor="middle" font-size="11" fill="#747D82">${yr}</text>`; });
    return out + "</svg>" + `<div class="legend" style="display:flex;gap:16px;flex-wrap:wrap">${series.map((s) => `<div><i class="dot" style="background:${s.c}"></i>${esc(s.l)}</div>`).join("")}</div>`;
  }
  const legYears = () => { const y = new Set(); Object.values(legAll()).forEach((l) => Object.keys(l.by_year).forEach((k) => y.add(k))); return [...y].sort(); };
  const legSeries = () => Object.entries(legAll()).filter(([, l]) => l.total).map(([ac, l], i) => ({ l: strip(dirBy[ac].mla), c: ["#F28C28", "#164B3B", "#3b7ea1"][i % 3], data: l.by_year }));
  const empty = (t, m) => `<div class="empty"><b>${esc(t)}</b>${m}</div>`;
  const ph = (t, m) => `<div class="ph"><b>${esc(t)}</b>${esc(m)}</div>`;
  const PHN = "Photograph unavailable — documentary records available";

  // ---------- pages ----------
  const pages = {};
  pages.home = () => {
    const comp = composition(), known = DIR.length - (comp["?"] || 0), ev = D.events[D.events.length - 1], lt = legTotal(), e0 = D.events.slice().reverse();
    const slices = ["BJP", "INC", "MAG", "IND", "?"].filter((k) => comp[k]).map((k) => ({ l: k === "?" ? "Party not yet researched" : k, v: comp[k], c: PCOL[k] }));
    const sample = PROFILED[3].facts.find((f) => f.field.startsWith("Victory margin")) || PROFILED[3].facts[0];
    return `
    <section class="hero dark" id="hero"><div class="wrap">
      <div><div class="kick">Public accountability · Goa</div><h1>Know your representative. Understand your constituency. Follow the evidence.</h1>
        <p class="lead">GoaNeeti brings together publicly available information about Goa's elected representatives, their legislative participation, constituency development, public projects, declared assets and reported local issues, organised into an accessible, evidence-linked public record.</p>
        <div class="ctas"><a class="btn lt" href="#/explore">Explore Constituencies</a><a class="btn ol" href="#/reps">Explore Representatives</a><a class="btn ol" href="#/evidence">Explore the Evidence</a></div>
        <p class="indep">Independent and non-partisan. Not a campaign site, a news aggregator or a ranking. Coverage is partial and growing: ${Object.keys(PROFILED).length + Object.keys(AFFO()).length} of ${DIR.length} listed constituencies have research profiles so far.</p></div>
      <div class="mapwrap"><div class="mapcol"><div class="mapcard" id="hmap">${mapSVG({ fill: partyFill, labels: false })}</div>
        <div class="note-bar">Boundaries loaded for ${D.geometry.length} of ${DIR.length} constituencies so far. ${cb("", "Map boundaries", [D.map_source])}</div></div>
        <div class="glance"><h4>Goa at a glance</h4>
          <div class="g"><b>${DIR.length}</b><span>Constituencies shown (of 40) ${cb("CLM-GOA-constituencies", "Constituencies")}</span></div>
          <div class="g">${donut(slices, 64, "party composition")}<span>Party known for ${known} of ${DIR.length} seats<br><small style="color:#747D82">Composition is partial</small></span></div>
          <div class="g"><b>${D.council.length}</b><span>Ministers incl. Chief Minister ${cb("CLM-GOA-council", "Council of Ministers")}</span></div>
          <div class="g"><b>${lt ? fmt(lt) : "—"}</b><span>${lt ? "Questions tabled by the " + nLeg() + " MLAs researched" : "Legislative questions: collection in progress"}</span></div></div></div>
      <div class="credit" id="credit"></div>
    </div></section>
    ${introSections()}
    <section class="s"><div class="wrap"><div class="tiles">
      <a class="tile navy lnk" href="#/reps"><div class="th2"><span class="ico">${ICON.vote}</span><h4>Party map</h4></div><div class="flexrow">${ring((100 * known) / DIR.length, "#F28C28", known, "of " + DIR.length + " seats")}<div class="slegend v">${slices.filter((s) => s.l.length < 5).map((s) => `<span><i style="background:${s.c}"></i>${esc(s.l)} <b>${s.v}</b></span>`).join("")}</div></div><p class="tn">Party known so far; the rest is not yet researched.</p></a>
      <a class="tile cream lnk" href="#/legislature"><div class="th2"><span class="ico">${ICON.talk}</span><h4>Questions in the Assembly</h4>${cb("", "Assembly question archive", Object.values(legAll()).map((l) => l.source))}</div><p class="mult dk">${lt ? fmt(lt) : "—"}</p>${legYears().length ? colChart(legYears().map((y) => [y, Object.values(legAll()).reduce((s, l) => s + ((l.by_year || {})[y] || 0), 0)]), fmt, "#164B3B") : ""}<p class="tn">Tabled by the ${nLeg()} MLAs researched so far.</p></a>
    </div></div></section>
    <section class="s" id="explorer"><div class="wrap"><div class="explorer">
      <div><h2 style="font-size:30px">Explore ${DIR.length} constituencies</h2><p style="color:#747D82">Pick a constituency to see its MLA, the 2022 result and the evidence behind each figure. ${Object.keys(PROFILED).length + Object.keys(AFFO()).length} constituencies have research profiles so far (${Object.keys(PROFILED).length} in depth, ${Object.keys(AFFO()).length} built from the sworn affidavit, Assembly question titles and news headlines); the rest show only Assembly-record summaries and are being added one by one.</p>
        <input class="field" id="hq" placeholder="Search constituency, MLA or party…" aria-label="Search constituencies"><p style="margin-top:14px"><a class="btn pri" href="#/explore">View Goa Map →</a></p></div>
      <div><div class="clist" id="hlist"></div></div><div id="hprev"></div></div></div></section>
    <section class="s"><div class="wrap"><div class="two">
      <div class="card"><h3>Goa's political landscape</h3><p class="sub">Seats with a known party (of ${DIR.length} shown)</p><div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">${donut(slices, 140, "party composition")}<div class="legend" style="flex:1;min-width:120px">${slices.map((s) => `<div><i class="dot" style="background:${s.c}"></i>${esc(s.l)}<b>${s.v}</b></div>`).join("")}</div></div>
        <p class="sub" style="margin-top:12px">Parties known from the Council of Ministers page and the researched constituencies; the rest is not yet researched. ${cb("", "Party sources", ["SRC-GLA-COM", "SRC-ECI-DR-XLSX"])}</p></div>
      <div class="card"><h3>Legislative activity</h3><p class="sub">Questions tabled by year submitted (researched MLAs only)</p>${legYears().length ? stackBars(legYears(), legSeries()) : empty("Collection in progress", "Question records are still being gathered.")}<p style="margin:8px 0 0"><a href="#/legislature">View legislative records →</a></p></div></div></div></section>
    <section class="s"><div class="wrap"><div class="sh"><div><h2>Council of Ministers${cb("CLM-GOA-council", "Council of Ministers")}</h2><p>Every minister with the portfolios listed on the Assembly's Council of Ministers page. Select a name to open the profile.</p></div></div>
      <div class="mgrid">${DIR.filter((d) => d.council).sort((x, y) => (y.ac_no === 17) - (x.ac_no === 17)).map((d) => { const pr = partyOf(d.ac_no); return `<a class="mcard" href="#/rep/${d.ac_no}"><div class="mtop">${thumb(d.ac_no, 56)}<b>${esc(strip(d.mla))}</b>${pr ? `<span class="chip c-none">${esc(pr)}</span>` : ""}</div><small>${esc(d.ac)} (AC ${d.ac_no})${d.ac_no === 17 ? " · Chief Minister" : ""}</small><p>${esc(d.council.portfolios_text || "Portfolios not listed")}</p>${PROFILED[d.ac_no] || AFFO()[d.ac_no] ? `<span class="chip c-prim">researched profile</span>` : ""}</a>`; }).join("")}</div></div></section>
`;
  };


  // ---------- introduction sections ----------
  function introSections() {
    const nProf = Object.keys(PROFILED).length + Object.keys(AFFO()).length, nQ = nLeg();
    const disc = [
      ["01", "Representatives", "Public profiles of elected MLAs: the 2022 result, party history, and what each declared in the election affidavit.", "#/reps", "Browse representatives"],
      ["02", "Constituency development", "Publicly documented projects, infrastructure and government initiatives, each with a reference. An announcement is not a completion.", "#/development", "See development"],
      ["03", "Legislative performance", "Assembly questions, debates, attendance and participation, wherever the records are available.", "#/legislature", "See the Assembly record"],
      ["04", "Public issues", "Issues and concerns reported in each constituency, with links to the original reporting. Reports, not findings.", "#/problems", "See reported issues"],
      ["05", "Financial disclosures", "Declared assets, liabilities, income and company interests, with context. Declared is not the same as verified.", "#/corporate", "See disclosures"],
      ["06", "Evidence explorer", "Open the original documents and references behind every published figure, and download the audit trail.", "#/evidence", "Inspect the evidence"]];
    const dims = [
      ["Legislative participation", "Questions tabled in the Assembly, by year and subject, where the Assembly's records have been gathered.", "#/legislature"],
      ["Constituency-level development", "Projects and initiatives in the area, from official and press records.", "#/development"],
      ["Documented public works", "Specific works with a named place, shown on the map. Only items tied to a real project are pinned.", "#/development"],
      ["Publicly reported local issues", "Problems reported in the press, dated and linked. A later silence does not mean a problem was solved.", "#/problems"],
      ["Election and financial disclosures", "The sworn 2022 affidavit: assets, liabilities, income, declared cases and education.", "#/reps"],
      ["Availability and quality of evidence", "How many references stand behind a figure, and how reliable each is.", "#/evidence"]];
    let trail = "";
    const pc = PROFILED[3] || Object.values(PROFILED)[0];
    const f = pc && pc.facts.find((x) => x.field.startsWith("Victory margin"));
    const src = f && S[f.sources[0]];
    if (f && src) trail = `<div class="trail" aria-label="Example: from a claim to its source">
        <div class="tstep"><span class="tn">1 · The claim</span><b>${esc(pc.ac_name || (dirBy[pc.ac_no] || {}).ac || "Constituency " + pc.ac_no)}: ${esc(f.field)}</b><p class="big">${fmt(f.value)} votes</p><span class="chip ${CHIP[f.status] || "c-none"}">${esc(f.status)}</span></div>
        <div class="tarr" aria-hidden="true">→</div>
        <div class="tstep"><span class="tn">2 · The evidence</span><p>${esc(f.note || "")}</p><p class="mut">Every claim carries a note on how it was checked, and the page or sheet it came from.</p></div>
        <div class="tarr" aria-hidden="true">→</div>
        <div class="tstep"><span class="tn">3 · The original source</span><b>${esc(src.publisher)}</b><p>${esc(src.title)}</p><p class="mut">${esc(src.category)} · published ${esc(src.published || "date not stated")} · retrieved ${esc((src.retrieved || "").slice(0, 10))}<br>Archived copy fingerprint (SHA-256): ${esc((src.content_hash || "").slice(0, 12))}…</p><p>${src.url ? `<a href="${esc(src.url)}" target="_blank" rel="noopener">Open the original</a> · ` : ""}${openBtn(f.claim_id, f.field, f.sources)}</p></div>
      </div><p class="sub trailnote">This is a real record from the site's data (not a mock-up): the Bicholim 2022 result, traced to the Election Commission's published report. Press the <b>Open</b> button to see the full trail.</p>`;
    return `
    <section class="s intro-s" id="discover"><div class="wrap">
      <div class="sh"><div><span class="eyebrow">What you can discover</span><h2>Six ways into one public record</h2><p>Each part links to the live section. Coverage differs between representatives: where a record has not been gathered, the page says so rather than guessing.</p></div></div>
      <div class="dgrid">${disc.map((d) => `<a class="dcard" href="${d[3]}"><span class="dn">${d[0]}</span><h3>${d[1]}</h3><p>${d[2]}</p><span class="go">${d[4]} →</span></a>`).join("")}</div></div></section>
    <section class="s intro-s alt" id="reportcard"><div class="wrap">
      <div class="sh"><div><span class="eyebrow">The five-year record</span><h2>A representative's term, laid out dimension by dimension</h2><p>Over a five-year term an MLA leaves a public trail: questions asked, works reported, issues raised, declarations filed. GoaNeeti sets these side by side so you can read them yourself.</p></div></div>
      <div class="dims">${dims.map((d, i) => `<a class="dim" href="${d[2]}"><span class="dn">${i + 1}</span><b>${d[0]}</b><p>${d[1]}</p></a>`).join("")}</div>
      <div class="twocol">
        <div class="note-card"><h4>No scores, grades or rankings</h4><p>GoaNeeti does not rate MLAs. Counts such as questions tabled are counts of records, not measures of quality or effort, and there is no documented method that could turn these dimensions into a fair single number.</p></div>
        <div class="note-card"><h4>Performance is not the same as information</h4><p>A blank here means no record has been gathered yet. It does not mean the representative did nothing. So far ${nProf} of ${DIR.length} listed constituencies have research profiles, and Assembly question records are gathered for ${nQ} MLAs.</p></div></div></div></section>
    <section class="s intro-s" id="evidence-first"><div class="wrap">
      <div class="sh"><div><span class="eyebrow">Evidence first</span><h2>Every claim has a source. Every source can be examined.</h2><p>This is what separates a public record from an opinion.</p></div></div>
      <div class="ev2"><ul class="evl">
        <li><b>Figures link to original documents.</b> Each number opens its reference, with the page or excerpt where possible.</li>
        <li><b>News links to the original report.</b> Headlines are shown as published, not summarised or verified.</li>
        <li><b>Allegations are not facts.</b> A case, an FIR or a headline is not a finding. Everyone is presumed innocent unless a court decides otherwise.</li>
        <li><b>Declared is not verified.</b> Assets are what a candidate declared in a sworn affidavit, not a measure of wealth.</li>
        <li><b>Missing is not inactive.</b> Absence of a record is never read as inactivity.</li>
        <li><b>AI-read figures are flagged.</b> Figures read from scanned affidavits by an AI model are labelled and need checking against the original.</li>
        <li><b>Sources are classified.</b> Each reference shows its type (for example official record or press report) and a status label: <span class="chip c-prim">Primary-source verified</span> <span class="chip c-multi">Multiple-source supported</span> <span class="chip c-single">Single-source reported</span></li></ul>
      <div>${trail || ""}</div></div></div></section>
    <section class="s intro-s alt" id="howto"><div class="wrap">
      <div class="sh"><div><span class="eyebrow">Start here</span><h2>Find your MLA in three steps</h2></div></div>
      <ol class="steps"><li><b>Pick your constituency</b><p>Use the map or the list below. If you are not sure which one you live in, the Election Commission's voter portal shows it.</p></li>
        <li><b>Read the tabs</b><p>Each profile has Overview, Development, Legislative, Finances, Corporate, Issues, Opposition and Evidence tabs.</p></li>
        <li><b>Check the original</b><p>Press the numbered note or the Open button beside any figure to see the reference. Decide for yourself.</p></li></ol>
      <p class="mid"><a class="btn pri" href="#/explore">Explore Constituencies</a></p></div></section>`;
  }

  const thumb = (ac, s) => { const ph = ((window.GN_PHOTOS || {}).photos || {})[ac]; return ph ? `<img class="thumb" src="${esc(ph.file)}" alt="" loading="lazy" style="width:${s}px;height:${Math.round(s * 1.2)}px">` : ""; };
  const rowBtn = (d, on) => `<button data-ac="${d.ac_no}" class="${on ? "on" : ""}"><i class="dot" style="background:${PCOL[partyOf(d.ac_no) || "?"]}"></i>${thumb(d.ac_no, 30)}<span><b style="font-family:var(--serif);color:var(--navy)">${esc(d.ac)}</b><small>${esc(d.mla)}${roleOf(d) ? " · " + roleOf(d) : ""}</small></span>${PROFILED[d.ac_no] ? `<span class="chip c-prim" style="margin-left:auto">full profile</span>` : `<span class="no">AC ${d.ac_no}</span>`}</button>`;

  pages.explore = () => {
    const parties = [...new Set(DIR.map((d) => partyOf(d.ac_no)).filter(Boolean))];
    return `<div class="pagehead"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › Explore Goa</div><h1>Explore Goa</h1><p>Party and ministerial status by constituency. Boundaries are loaded for ${D.geometry.length} constituencies so far; every constituency is listed beside the map.</p></div></div>
    <section class="s"><div class="wrap"><div class="filters"><input id="xq" placeholder="Search constituency, MLA, party" style="min-width:260px"><select id="xp"><option value="">All parties</option>${parties.map((p) => `<option>${p}</option>`).join("")}<option value="?">Party not yet researched</option></select>
      <select id="xm"><option value="">All members</option><option value="y">Ministers (Council)</option><option value="n">Not in Council</option></select>
      <select id="xc"><option value="party">Colour: party (where known)</option><option value="margin">Colour: 2022 victory margin</option></select></div>
      <div class="mapside"><div class="mapbig dark"><div id="xmap" style="position:relative"></div><div class="note-bar">Boundary reference: ${cb("", "Boundaries", [D.map_source])} · flagged <b>unverified</b> upstream; simplified polygons.</div></div>
      <div><div class="card" style="padding:14px"><div class="clist" id="xlist" style="max-height:520px;margin:0"></div></div></div></div></div></section>`;
  };
  function bindExplore() {
    const st = { q: "", p: "", m: "", c: "party" };
    const match = (d) => { const par = partyOf(d.ac_no) || "?", txt = [d.ac, d.mla, par].join(" ").toLowerCase();
      return (!st.q || txt.includes(st.q)) && (!st.p || par === st.p) && (!st.m || (st.m === "y") === !!d.council); };
    const draw = () => { $("#xmap").innerHTML = mapSVG({ fill: st.c === "party" ? partyFill : marginFill, match }); bindMap($("#xmap"), (ac) => (location.hash = "#/rep/" + ac));
      $("#xlist").innerHTML = DIR.filter(match).map((d) => rowBtn(d)).join("") || `<p class="sub" style="padding:10px">No match.</p>`; $("#xlist").querySelectorAll("button").forEach((b) => (b.onclick = () => (location.hash = "#/rep/" + b.dataset.ac))); };
    $("#xq").oninput = (e) => { st.q = e.target.value.toLowerCase(); draw(); }; $("#xp").onchange = (e) => { st.p = e.target.value; draw(); }; $("#xm").onchange = (e) => { st.m = e.target.value; draw(); }; $("#xc").onchange = (e) => { st.c = e.target.value; draw(); }; draw();
  }
  function bindHomeExplorer() {
    let sel = 3, q = "";
    const draw = () => {
      const l = DIR.filter((d) => !q || [d.ac, d.mla, partyOf(d.ac_no) || ""].join(" ").toLowerCase().includes(q));
      $("#hlist").innerHTML = l.map((d) => rowBtn(d, d.ac_no === sel)).join(""); $("#hlist").querySelectorAll("button").forEach((b) => (b.onclick = () => { sel = +b.dataset.ac; draw(); }));
      const d = dirBy[sel], p = PROFILED[sel], f = p ? p.facts.find((x) => x.field.startsWith("Victory margin")) : null;
      $("#hprev").innerHTML = `<div style="padding:26px"><h3 style="font-size:26px">${esc(d.ac)}</h3><p class="sub">${esc(d.mla)} · ${esc(partyOf(sel) || "party not yet researched")}${roleOf(d) ? " · " + roleOf(d) : ""}</p>
        ${(window.GN_PHOTOS || {}).photos && window.GN_PHOTOS.photos[sel] ? `<div class="avatar ph" style="width:96px;height:120px;margin:6px 0 10px"><img src="${esc(window.GN_PHOTOS.photos[sel].file)}" alt="Candidate photograph" loading="lazy"></div>` : ""}
        <div class="hint" style="margin-top:14px"><b>2022 victory margin:</b> ${fmt(marginOf(d))} votes ${f ? openBtn(f.claim_id, f.field, f.sources) : openBtn(d.mla_claim.replace("-mla", "-margin"), "Victory margin")}</div>
        <p style="margin:14px 0 0"><a class="btn pri sm" href="#/rep/${sel}">Open constituency →</a></p></div>`;
    };
    $("#hq").oninput = (e) => { q = e.target.value.toLowerCase(); draw(); }; draw();
  }

  // ---------- profile ----------
  function affidavit(c) {
    const A = c.affidavits; if (!A.length) return empty("No affidavit loaded", "");
    const a = A[0], row = (l, v, extra) => `<tr><th>${l}</th><td>${v}${extra || ""}</td></tr>`;
    const own = (r) => (r ? ["self", "spouse", "dependent1", "dependent2", "dependent3", "huf"].filter((k) => r[k]).map((k) => `${k.replace("dependent", "dependant ")}: ${inr(r[k])}`).join("<br>") : "—");
    const cats = Object.entries(a.immovable_by_category || {}).filter(([, v]) => v.subtotal).map(([k, v]) => row(esc(k.replace(/_/g, " ")), inr(v.subtotal) + ` <small style="color:#747D82">(${v.items} item${v.items === 1 ? "" : "s"})</small>`)).join("");
    const itr = ["self", "spouse"].filter((w) => a.itr_income && a.itr_income[w] && Object.keys(a.itr_income[w]).length).map((w) => row("ITR income, " + w, Object.entries(a.itr_income[w]).map(([y, v]) => `${esc(y)}: ${inr(v)}`).join("<br>"))).join("");
    let cmp = "";
    if (A.length > 1) { const asc = [...A].sort((x, y) => x.year - y.year), mx = Math.max(...asc.map((x) => x.total_assets));
      const rows = asc.map((x, i) => { const p = asc[i - 1], d = (k) => (p && p[k] ? `${x[k] - p[k] >= 0 ? "+" : "−"}${inr(Math.abs(x[k] - p[k]))} (${(((x[k] - p[k]) / p[k]) * 100).toFixed(0)}%)` : "—"); return row(x.year + cb("", "Affidavit " + x.year, [x.source]), `Assets ${inr(x.total_assets)} <small style="color:#747D82">${d("total_assets")}</small><br>Liabilities ${inr(x.total_liabilities)} <small style="color:#747D82">${d("total_liabilities")}</small><br>Declared cases: ${x.declared_cases}`); }).join("");
      cmp = `<h3 style="margin:26px 0 8px">Declared assets &amp; liabilities across elections ${cb("", "Asset comparison", asc.map((x) => x.source))}</h3><table class="t">${rows}</table><div class="bars" style="margin-top:12px">${asc.map((x) => `<div class="b"><span>${x.year} assets</span><div class="t"><i style="width:${(100 * x.total_assets) / mx}%;background:#F28C28"></i></div><span>${cr(x.total_assets)}</span></div><div class="b"><span>${x.year} liabilities</span><div class="t"><i style="width:${(100 * x.total_liabilities) / mx}%;background:#164B3B"></i></div><span>${cr(x.total_liabilities)}</span></div>`).join("")}</div>
        `; }
    const ea = c.eci_affidavit, eciBlock = ea ? `<div class="card" style="margin-bottom:20px"><h3>Original ECI affidavit ${cb("", "ECI affidavit", [ea.source])}</h3><p class="sub">${esc(ea.label)}.</p><table class="t">${ea.rows.map((r) => `<tr><th>${esc(r.label)}<br><small style="font-weight:400">affidavit p. ${r.page}</small></th><td>${esc(typeof r.value === "number" ? inr(r.value) : r.value)} ${cb(r.claim_id, r.label)} ${chip(r.status)}${r.agrees_with_myneta === true ? ` <small style="color:#747D82">matches ADR/MyNeta</small>` : r.agrees_with_myneta === false ? ` <small style="color:var(--conf)">DIFFERS from ADR/MyNeta</small>` : ""}${r.alternatives ? `<div class="alt-box"><b>Two totals appear in the same affidavit; both preserved</b>${r.alternatives.map((x) => `<div>• ${esc(x.value)} — ${esc(x.label)}</div>`).join("")}</div>` : ""}${r.note ? `<div class="alt-box" style="border-color:#c9bfa8;background:#faf6ec;color:#4c5a63">${esc(r.note)}</div>` : ""}</td></tr>`).join("")}</table></div>` : "";
    return eciBlock + `
      <table class="t">${row("Total declared assets (" + a.year + ")", inr(a.total_assets), cb(a.claims.assets, "Declared assets") + chip("Single-source reported"))}${row("Total declared liabilities", inr(a.total_liabilities), cb(a.claims.liabilities, "Declared liabilities") + chip("Single-source reported"))}
      ${row("Movable assets", inr(a.movable && a.movable.total) + `<br><small style="color:#747D82">${own(a.movable)}</small>`)}${row("Immovable assets (market value)", inr(a.immovable && a.immovable.total) + `<br><small style="color:#747D82">${own(a.immovable)}</small>`)}${cats}
      ${row("Liabilities", inr(a.liabilities && a.liabilities.total) + `<br><small style="color:#747D82">${own(a.liabilities)}</small>`)}${itr}${row("Profession (self / spouse)", esc(a.profession_self) + " / " + esc(a.profession_spouse))}${row("Education", esc(a.education_category) + (a.education_detail ? "<br><small style=\"color:#747D82\">" + esc(a.education_detail) + "</small>" : ""))}
      ${row("Criminal cases declared", a.declared_cases === 0 ? "None declared" : a.declared_cases + " declared (accusation only" + (a.convictions_declared ? "" : "; no conviction declared") + "). " + caseNote(a.case_detail))}</table>
      <p class="sub">Property addresses and bank-account details are deliberately not republished. A locality-level property map is not yet built.</p>${cmp}<p class="sub">${esc(c.earlier_affidavits_note || "")}</p>`;
  }
  function projList(pr) {
    if (!pr || !pr.length) return "";
    return `<div class="plist">` +
      pr.map((x) => `<div class="proj"><div><b>${esc(x.name)}</b>${cb(x.claim_id, x.name, [x.src])}<br><small>${esc(x.cat)} · ${esc(x.status)} · ${esc(x.cost)}</small></div><details><summary>Details</summary><p><b>MLA's role as reported:</b> ${esc(x.role)}<br><b>Report:</b> ${esc(S[x.src].publisher)}, ${esc(x.date)} · <a href="${esc(S[x.src].url)}" target="_blank" rel="noopener noreferrer">link</a><br><small>${esc(x.note)}</small></p></details></div>`).join("") + `</div>`;
  }
  // ---------- plain-language insights ----------
  const crore = (n) => (n == null ? "—" : n >= 1e7 ? "₹" + (n / 1e7).toFixed(2) + " Cr" : n >= 1e5 ? "₹" + (n / 1e5).toFixed(1) + " lakh" : "₹" + fmt(n));
  const times = (b, a) => (a > 0 ? (b / a >= 10 ? (b / a).toFixed(0) : (b / a).toFixed(1)) + "×" : "—");
  const insCard = (big, text, mark, tone) => `<div class="icard ${tone || ""}"><b>${big}</b><span>${text} ${mark || ""}</span></div>`;
  const yrKey = (k) => parseInt(String(k).slice(0, 4), 10);
  function incomeSeries(a, who) { const m = a.itr_income && a.itr_income[who]; if (!m) return []; return Object.entries(m).map(([k, v]) => [k.replace(/\s/g, ""), v]).sort((x, y) => yrKey(x[0]) - yrKey(y[0])); }
  function wealthCard(p) {
    const A = [...p.affidavits].sort((x, y) => x.year - y.year); if (!A.length) return "";
    const f = A[0], l = A[A.length - 1], mk = cb(l.claims.assets, "Declared assets", [l.source]);
    if (A.length > 1) { const yrs = l.year - f.year, cagr = (Math.pow(l.total_assets / f.total_assets, 1 / yrs) - 1) * 100;
      return insCard(times(l.total_assets, f.total_assets), `Declared assets grew from ${crore(f.total_assets)} (${f.year}) to ${crore(l.total_assets)} (${l.year}) — about ${cagr.toFixed(0)}% a year. Liabilities: ${crore(f.total_liabilities)} → ${crore(l.total_liabilities)}.`, mk); }
    return insCard(crore(l.total_assets), `declared assets in ${l.year}, against ${crore(l.total_liabilities)} of declared liabilities. Only one affidavit is on file, so growth can't be shown yet.`, mk);
  }
  function incomeCard(p) {
    const a = p.affidavits[0]; if (!a) return ""; const s = incomeSeries(a, "self"), sp = incomeSeries(a, "spouse"); if (s.length < 2) return "";
    const f = s[0], l = s[s.length - 1], same = sp.length && JSON.stringify(sp) === JSON.stringify(s);
    let t = `Income in tax returns rose from ${crore(f[1])} (${f[0]}) to ${crore(l[1])} (${l[0]}) for the candidate`;
    if (sp.length > 1 && !same) t += `, and ${times(sp[sp.length - 1][1], sp[0][1])} for the spouse`; if (same) t += " (the affidavit lists identical figures for the spouse)";
    return insCard(times(l[1], f[1]), t + ".", cb(`CLM-${pad(p.ac_no)}-eciaff-1`, "Income-tax figures (ECI affidavit)", [p.eci_affidavit && p.eci_affidavit.source]), "ai");
  }
  // ---------- infographic building blocks ----------
  const ICON = {
    vote: '<svg viewBox="0 0 24 24"><path d="M4 9l8-5 8 5v2H4zM6 12h2v6H6zm5 0h2v6h-2zm5 0h2v6h-2zM4 19h16v2H4z"/></svg>',
    coin: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 9.5c0-1.2 1.3-2 3-2s3 .8 3 2-1.3 1.8-3 2-3 .8-3 2 1.3 2 3 2 3-.8 3-2M12 6v1.5m0 9V18"  fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
    chart: '<svg viewBox="0 0 24 24"><path d="M4 20V4m0 16h16M8 16v-4m4 4V8m4 8v-6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    talk: '<svg viewBox="0 0 24 24"><path d="M4 5h16v11H9l-5 4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8 9h8M8 12h5" stroke="currentColor" stroke-width="1.8"/></svg>',
    shield: '<svg viewBox="0 0 24 24"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 12l2.5 2.5L16 9.5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    build: '<svg viewBox="0 0 24 24"><path d="M3 21h18M6 21V9l6-5 6 5v12M10 21v-6h4v6" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
    person: '<svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M4 21c0-4.5 3.6-7 8-7s8 2.5 8 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    people: '<svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17" cy="9" r="2.6" fill="none" stroke="currentColor" stroke-width="2"/><path d="M2.5 20c0-4 3-6 6.500-6s6.500 2 6.500 6M16 14.500c3 0 5.500 1.600 5.500 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    brief: '<svg viewBox="0 0 24 24"><rect x="3" y="7" width="18" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 7V5h6v2M3 13h18" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    flag: '<svg viewBox="0 0 24 24"><path d="M5 21V4m0 1h12l-2 4 2 4H5" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
    up: '<svg viewBox="0 0 24 24"><path d="M5 17l5-5 3 3 6-7M14 8h5v5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  };
  const tile = (cls, icon, title, inner, note, mark) => `<div class="tile ${cls}"><div class="th2"><span class="ico">${ICON[icon] || ""}</span><h4>${title}</h4>${mark || ""}</div>${inner}${note ? `<p class="tn">${note}</p>` : ""}</div>`;
  const ring = (pct, color, text, sub) => { const r = 44, c = 2 * Math.PI * r; return `<div class="ringbox"><svg viewBox="0 0 110 110"><circle cx="55" cy="55" r="${r}" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="13"/><circle cx="55" cy="55" r="${r}" fill="none" stroke="${color}" stroke-width="13" stroke-linecap="round" stroke-dasharray="${((c * pct) / 100).toFixed(1)} ${c.toFixed(1)}" transform="rotate(-90 55 55)"/></svg><div class="rc"><b>${text}</b><span>${sub || ""}</span></div></div>`; };
  const colChart = (items, fmtv, color) => { const mx = Math.max(...items.map((x) => x[1]), 1); return `<div class="cols">${items.map(([l, v]) => `<div class="col"><em>${fmtv(v)}</em><i style="height:${Math.max(4, (100 * v) / mx)}%;background:${color}"></i><span>${esc(l)}</span></div>`).join("")}</div>`; };
  const lineChart = (items, fmtv, color) => { const W = 260, H = 100, px = 14, mx = Math.max(...items.map((x) => x[1])), mn = Math.min(...items.map((x) => x[1])), rng = mx - mn || 1;
    const pts = items.map((x, i) => [px + (i * (W - 2 * px)) / Math.max(items.length - 1, 1), H - 20 - ((x[1] - mn) / rng) * (H - 42)]);
    return `<svg class="line" viewBox="0 0 ${W} ${H + 16}"><polygon points="${pts.map((q) => q.join(",")).join(" ")} ${pts[pts.length - 1][0]},${H - 12} ${pts[0][0]},${H - 12}" fill="${color}" opacity=".18"/><polyline points="${pts.map((q) => q.join(",")).join(" ")}" fill="none" stroke="${color}" stroke-width="3" stroke-linejoin="round"/>${pts.map((q, i) => `<circle cx="${q[0]}" cy="${q[1]}" r="4.5" fill="#fff" stroke="${color}" stroke-width="2.5"/>${i === 0 || i === pts.length - 1 ? `<text x="${q[0]}" y="${q[1] - 12}" text-anchor="${i ? "end" : "start"}" class="lv">${fmtv(items[i][1])}</text>` : ""}<text x="${q[0]}" y="${H + 8}" text-anchor="${i === 0 ? "start" : i === pts.length - 1 ? "end" : "middle"}" class="lx">${esc(items[i][0].replace(/^20\d\d-20(\d\d)$/, "FY$1").replace(/^20(\d\d)$/, "$1").replace(/^20(\d\d-\d\d)$/, "$1"))}</text>`).join("")}</svg>`; };
  const stackedBar = (parts) => { const tot = parts.reduce((s, x) => s + x.v, 0) || 1; return `<div class="sbar">${parts.map((x) => `<i style="width:${(100 * x.v) / tot}%;background:${x.c}" title="${esc(x.l)}"></i>`).join("")}</div><div class="slegend">${parts.map((x) => `<span><i style="background:${x.c}"></i>${esc(x.l)} <b>${x.t || ""}</b></span>`).join("")}</div>`; };
  const profLine = (l) => l && (l.profession_self || l.profession_spouse) ? `<div class="prof"><span><i class="pi">${ICON.brief}</i><em><small>Profession (self)</small>${esc(l.profession_self || "not stated")}</em></span><span><i class="pi">${ICON.people}</i><em><small>Profession (spouse)</small>${esc(l.profession_spouse || "not stated")}</em></span></div>` : "";
  const houses = (n) => `<div class="houses">${Array.from({ length: n }, () => `<span>${ICON.build}</span>`).join("")}</div>`;

  const PCOL2 = { MGP: "#d9a21b", BJP: "#F28C28", Independent: "#747D82", INC: "#3b7ea1" };
  function partyHistory(p) {
    const h = p.party_history; if (!h || !h.changed) return "";
    const ev = h.events.map((e) => `<li><i style="background:${PCOL2[e.party] || "#747D82"}"></i><div><b>${esc(e.date.length === 10 ? new Date(e.date).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : e.date.length === 7 ? new Date(e.date + "-01").toLocaleDateString("en-GB", { month: "short", year: "numeric" }) : e.date)}</b> <span class="chip c-none">${esc(e.party)}</span>${cb(e.claim_id, "Party history", e.sources)}<p>${esc(e.event)}</p>${e.note ? `<small>${esc(e.note)}</small>` : ""}</div></li>`).join("");
    return `<div class="phist"><h3 style="margin:0 0 4px">Party history${h.changed ? ` <span class="flag">⚑ changed party</span>` : ""}</h3><p class="sub" style="margin:0 0 10px">${esc(h.note)}</p><ol class="tl h">${ev}</ol></div>`;
  }
  const mlaPhoto = (ac, ini) => { const P = (window.GN_PHOTOS || {}).photos || {}, ph = P[ac]; return ph ? `<div class="avatar ph"><img src="${esc(ph.file)}" alt="Candidate photograph of ${esc(ph.ecl_name)}" loading="lazy"></div>` : ""; };
  const PSYM = { "Bharatiya Janata Party": ["BJP.png", "Lotus"], BJP: ["BJP.png", "Lotus"], "Indian National Congress": ["INC.png", "Hand"], INC: ["INC.png", "Hand"], "Maharashtrawadi Gomantak Party": ["MGP.png", "Lion"], MAG: ["MGP.png", "Lion"], MGP: ["MGP.png", "Lion"], "Aam Aadmi Party": ["AAP.png", "Broom"], "Revolutionary Goans Party": ["RGP.jpg", "Football"], "Goa Forward Party": ["GFP.png", "Coconut"] };
  const partySym = (n, size) => { const s = PSYM[n]; return s ? `<img class="psym" src="assets/party/${s[0]}" alt="${esc(s[1])} election symbol" title="Election symbol: ${esc(s[1])}" height="${size || 28}">` : ""; };
  function relativesBlock(p) {
    const k = p.corporate; if (!k) return "";
    const rel = (k.relatives || []);
    if (!rel.length) return "";
    return `<div class="phist"><h3 style="margin:0 0 4px">Relatives in politics</h3><p class="sub" style="margin:0 0 10px">Relationships stated in a public reference; no shared interest is implied.</p><div class="plist">${rel.map((r) => `<div class="proj"><b>${esc(r.name)}</b> · ${esc(r.relation)}${cb(r.claim_id, r.name, r.sources)}<br><small>${esc(r.role)}</small></div>`).join("")}</div></div>`;
  }
  const minBanner = (ac) => ((D.dept_questions || {})[ac] ? `<div class="hint" style="margin:0 0 12px"><b>This overview covers only his work in the constituency.</b> His work as a minister for the whole state is on the <a href="#/rep/${ac}/ministry">Ministry tab</a>. Click here to open it.</div>` : "");
  function summaryCard(p, d) {
    const ac = p.ac_no, lg = LEG[ac], pr = D.prs[ac], L = [], add = (h, t) => L.push(`<li><b>${h}</b> ${t}</li>`);
    const pj = p.projects || [], iss = p.issues || [], an = p.answers || [];
    add("Work", pj.length ? `${pj.length} project${pj.length > 1 ? "s" : ""} found in the news: ${pj.slice(0, 3).map((x) => esc(x.name || x.title)).join("; ")}${pj.length > 3 ? "…" : ""}. ${iss.length ? iss.length + " public issue(s) also recorded." : ""} Each rests on a single news report, not independently verified.` : "No development work researched yet.");
    if (ac === 17) add("Assembly", "As Chief Minister he answers questions rather than tabling them." + (pr && pr.attendance ? ` Attendance ${esc(pr.attendance)} (PRS).` : ""));
    else if (lg) { const tp = {}; GM.items.forEach((x) => { if (x.k === "laq" && x.ac === ac) tp[x.tp] = (tp[x.tp] || 0) + 1; }); const top = Object.entries(tp).sort((x, y) => y[1] - x[1]).filter((x) => x[0] !== "Other").slice(0, 3);
      add("Assembly", `${fmt(lg.total)} questions tabled (${lg.starred} starred)${pr ? `, attendance ${esc(pr.attendance)}` : ""}. Most asked about: ${top.map(([t, n]) => esc(t.toLowerCase()) + " (" + n + ")").join(", ")}.`); }
    if (ac !== 17) { const id = "agq" + ac; L.push(`<li id="${id}"><b>Assembly work</b> <i>reading replies…</i></li>`);
      AFTER.push(async () => { const el = document.getElementById(id); if (!el) return; const LD = await laqDetail(), E = Object.values(LD).filter((e) => e.ac === ac && e.ai);
        const dev = new Set(GM.items.filter((x) => x.k === "laq" && x.ac === ac && DEVTP.includes(x.tp)).map((x) => x.i));
        const fwd = /\b(will be|proposed|proposal|tender|sanctioned|administrative approval|under construction|in progress|work has been (?:awarded|started)|to be (?:completed|taken up|commenced)|expected to)\b/i;
        const up = E.filter((e) => fwd.test(e.ai)).sort((p, q) => String(q.d).localeCompare(String(p.d))).slice(0, 3);
        el.innerHTML = `<b>Assembly work</b> ${dev.size} questions on development subjects (roads, water, health, power, housing, farming, education, mining). ${up.length ? `Replies that mention planned or ongoing work, latest first: ${up.map((e) => esc(e.ti.toLowerCase()) + " (" + esc(dayFmt(e.d)) + ")").join("; ")}. A reply mentioning work is not a completed work.` : ""} <a href="#/rep/${ac}/development">See all on the Development tab</a>`; }); }
    const nw = GM.items.filter((x) => x.ac === ac && (x.k === "work" || x.k === "issue")).length;
    add("News", `${pj.length + iss.length} news-based record${pj.length + iss.length === 1 ? "" : "s"} so far${nw ? `, ${nw} placed on the map` : ""}. Headline-level only.`);
    return `<div class="phist sumcard"><h3 style="margin:0 0 6px">At a glance</h3><ul class="plain sum">${L.join("")}</ul>${prosCons(ac)}</div>`;
  }
  function overview(p, d, myEv) {
    const ac = p.ac_no, w = p.candidates[0], r = p.candidates[1], tot = p.candidates.reduce((s, x) => s + x.votes, 0), lg = LEG[ac], pr = D.prs[ac], a = p.affidavits[0], A = [...p.affidavits].sort((x, y) => x.year - y.year);
    const vm = cb(p.facts.find((f) => f.field.startsWith("Victory margin")).claim_id, "Victory margin", p.facts[0].sources) + (p.facts.some((f) => f.alternatives) ? `<span class="neq" title="Sources differ slightly">≠</span>` : "");
    const T = [];
    T.push(tile("navy", "vote", "2022 election", `<div class="flexrow">${ring(w.pct, "#F28C28", w.pct + "%", "of votes")}<p class="big2">${fmt(p.margin)}<small> vote margin</small></p></div>` + stackedBar(p.candidates.slice(0, 4).map((x, i) => ({ l: strip(x.name) + " (" + (ABB[x.party] || x.party) + ")", v: x.votes, c: PCOL[ABB[x.party]] || ["#F28C28", "#5aa088", "#9bb4c4", "#c9bfa8"][i], t: fmt(x.votes) }))), `${esc(strip(w.name))} won by ${((100 * p.margin) / tot).toFixed(1)} points over ${esc(strip(r.name))}.`, vm));
    if (A.length) { const f = A[0], l = A[A.length - 1];
      T.push(tile("saf", "coin", "Declared wealth", `<p class="mult">${A.length > 1 ? times(l.total_assets, f.total_assets) : crore(l.total_assets)}</p>` + (A.length > 1 ? colChart(A.map((x) => [String(x.year), x.total_assets]), crore, "rgba(255,255,255,.9)") : "") + profLine(l), A.length > 1 ? `Declared assets, ${f.year} → ${l.year}. Liabilities now ${crore(l.total_liabilities)}.` : `Declared assets in ${l.year}; liabilities ${crore(l.total_liabilities)}. One affidavit only, so no growth shown.`, cb(l.claims.assets, "Declared assets", [l.source])));
      const s = incomeSeries(a, "self");
      if (s.length > 1) T.push(tile("forest", "up", "Income in tax returns", `<p class="mult">${times(s[s.length - 1][1], s[0][1])}</p>` + lineChart(s, crore, "#F28C28"), `Candidate's reported income, ${s[0][0]} → ${s[s.length - 1][0]}.`, cb(`CLM-${pad(ac)}-eciaff-1`, "Income-tax figures (ECI affidavit)", [p.eci_affidavit && p.eci_affidavit.source]))); }
    if (ac === 17) { /* the Chief Minister tables no questions: no card */ }
    else if (false) {}
    const pj = (p.projects || []).length;
    { const h = p.party_history, sw = h && h.changed ? Math.max(1, (h.events || []).length - 1) : 0, rel = ((p.corporate || {}).relatives || []);
      const fd = (d) => (d.length === 10 ? new Date(d).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : d.length === 7 ? new Date(d + "-01").toLocaleDateString("en-GB", { month: "short", year: "numeric" }) : d);
      if (sw) T.push(tile("cream wide", "talk", "Party changes", `<p class="mult dk">${sw}<small> time${sw > 1 ? "s" : ""}</small></p><ol class="tl h">${h.events.map((e) => `<li><i style="background:${PCOL2[e.party] || "#747D82"}"></i><div><b>${esc(fd(e.date))}</b> <span class="chip c-none">${esc(e.party)}</span>${cb(e.claim_id, "Party history", e.sources)}<p>${esc(e.event)}</p></div></li>`).join("")}</ol>`, esc(h.note || ""), ""));
      if (rel.length) T.push(tile("cream", "talk", "Relatives in politics", `<p class="mult dk">${rel.length}</p><div class="plist">${rel.map((r) => `<div class="proj"><b>${esc(r.name)}</b> · ${esc(r.relation)}${cb(r.claim_id, r.name, r.sources)}<br><small>${esc(r.role)}</small></div>`).join("")}</div>`, "Relationships stated in a public reference; no shared interest is implied.", "")); }
    T.push(tile("white", "build", "Projects in the news", `<p class="mult dk">${pj}</p>${houses(pj)}`, pj ? "Each from a single news report; none independently verified." : "None researched yet.", pj ? cb("", "Project news reports", [...new Set(p.projects.map((x) => x.src))]) : ""));
    if (a) T.push(tile("white", "shield", "Declared criminal cases", `<p class="mult dk">${a.declared_cases === 0 ? "0" : a.declared_cases}</p>` + typeList(a.case_detail && a.case_detail.types) + earlierTypes(p), (a.declared_cases === 0 ? "None declared in the 2022 affidavit." : "Declared accusations only, not findings. " + caseNote(a.case_detail)) + earlierCases(p), cb(a.claims.assets, "Affidavit", [a.source])));
    if (a && a.education_category) T.push(eduTile(a.education_category, a.education_detail, cb(a.claims.assets, "Affidavit", [a.source])));
    const roles = [...myEv.map((e) => `${esc(e.text)} (${fdate(e.date)})`), `${p.committees.length} committee membership${p.committees.length === 1 ? "" : "s"} ${cb("", "Committee memberships (Assembly member page)", [p.committees_source])}`];
    const facts = p.facts.map((f) => `<tr><th>${esc(f.field)}</th><td>${esc(fmt(f.value))} ${cb(f.claim_id, f.field, f.sources)}${f.alternatives ? `<span class="neq" title="Sources differ">≠</span>` : ""}</td></tr>`).join("");
    return `${TC ? (TC.push(...T), "") : `<div class="tiles">${T.join("")}</div>`}
      <div class="rolebar"><b>Roles</b>${roles.map((x) => `<span><i>${ICON.flag}</i>${x}</span>`).join("")}${p.prior ? `<span><i>${ICON.vote}</i>Earlier: ${p.prior.map((x) => `${esc(x.year)} ${esc(x.party)}`).join(" · ")}</span>` : ""}</div>
      <details class="more"><summary>Show all election details</summary><table class="t">${facts}</table></details>
      <details class="more"><summary>Show committee list</summary><table class="t">${p.committees.map((m) => `<tr><th>${esc(m.role)}</th><td>${esc(m.committee)}</td></tr>`).join("")}</table></details>`;
  }
  const regUrl = (n) => "https://www.zaubacorp.com/companysearchresults/" + encodeURIComponent(n.replace(/\b(pvt|ltd|private|limited)\.?/gi, "").replace(/[^A-Za-z0-9 ]/g, " ").trim().replace(/\s+/g, "-").toUpperCase());
  function finDetail(p) {
    const f = p.finance_detail; if (!f) return "";
    const m = (n) => crore(n), by = (w) => f.loans.filter((e) => e.who === w);
    const sum = (l) => l.reduce((s, e) => s + e.amount, 0);
    const rows = (l) => l.map((e) => `<tr><td>${esc(e.lender)}<br><small>${esc(e.nature)}</small></td><td class="num">${m(e.amount)}</td><td>${cb(e.claim_id, e.nature + ", " + e.lender, [f.source])}</td></tr>`).join("");
    const grp = (w, title) => by(w).length ? `<h4 style="margin:14px 0 6px">${title} · ${m(sum(by(w)))} outstanding</h4><table class="t loans">${rows(by(w))}</table>` : "";
    return `<div class="phist"><h3 style="margin:0 0 4px">Loans and liabilities declared</h3><p class="sub" style="margin:0 0 6px">As declared in the 2022 affidavit. Amounts are the balance outstanding. ${esc(f.bank)}</p>${grp("Candidate", "Candidate")}${grp("Spouse", "Spouse (name not republished)")}
      <h3 style="margin:22px 0 6px">Immovable property declared</h3><div class="plist">${f.props.map((e) => `<div class="proj"><b>${m(e.amount)}</b> · ${esc(e.who)}${cb(e.claim_id, "Immovable property", [f.source])}<br><small>${esc(e.what)} · affidavit p. ${e.page}</small></div>`).join("")}</div></div>`;
  }
  const caseNote = (cd) => (cd ? `Case on record: ${esc(cd.accused || "details in the affidavit")}${cd.charges && cd.charges.length ? ". Charges named: " + cd.charges.map(esc).join("; ") : ""}.` : "");
  const typeList = (arr) => (arr && arr.length ? `<ul class="plain" style="margin:6px 0 0;font-size:13px">${arr.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>` : "");
  const eduTile = (cat, det, c) => tile("white", "talk", "Education", `<p class="mult dk" style="font-size:24px;line-height:1.15">${esc(cat || "Not stated")}</p><p class="sub" style="margin:6px 0 0">${esc(det || "")}</p>`, "Self-declared in the 2022 affidavit; not checked against the institutions.", c);
  const earlierTypes = (p) => { const L = p.affidavits.slice().sort((x, y) => y.year - x.year); return L.filter((x) => x !== L[0] && x.declared_cases > 0).map((x) => `<p class="sub" style="margin:6px 0 0"><b>Earlier (${x.year} affidavit): ${x.declared_cases} case${x.declared_cases > 1 ? "s" : ""}</b>${typeList(x.case_detail && x.case_detail.types)}</p>`).join(""); };
  const earlierCases = (p) => { const L = p.affidavits.slice().sort((x, y) => y.year - x.year), cur = L[0]; return L.filter((x) => x !== cur && x.declared_cases > 0).map((x) => ` Earlier, the ${x.year} affidavit declared ${x.declared_cases} case${x.declared_cases > 1 ? "s" : ""}: ${caseNote(x.case_detail)} An accusation, not a finding${x.convictions_declared ? "" : "; no conviction declared"}.`).join(""); };
  function finances(p) {
    const A = [...p.affidavits].sort((x, y) => x.year - y.year); if (!A.length) return empty("No affidavit loaded", "");
    const f = A[0], l = A[A.length - 1], s = incomeSeries(l, "self"), sp = incomeSeries(l, "spouse"), conf = p.eci_affidavit && p.eci_affidavit.rows.find((r) => r.alternatives), mk = cb(l.claims.assets, "Declared assets", [l.source]);
    const T = [];
    T.push(tile("saf", "coin", "Declared assets", `<p class="mult">${A.length > 1 ? times(l.total_assets, f.total_assets) : crore(l.total_assets)}</p>` + (A.length > 1 ? colChart(A.map((x) => [String(x.year), x.total_assets]), crore, "rgba(255,255,255,.9)") : "") + profLine(l), A.length > 1 ? `Grew from ${crore(f.total_assets)} to ${crore(l.total_assets)} between ${f.year} and ${l.year}.` : `Only the ${l.year} affidavit is on file.`, mk));
    T.push(tile("navy", "chart", `What it is made of (${l.year})`, stackedBar([{ l: "Movable (cash, vehicles, investments)", v: (l.movable && l.movable.total) || 0, c: "#F28C28", t: crore(l.movable && l.movable.total) }, { l: "Immovable (land, buildings)", v: (l.immovable && l.immovable.total) || 0, c: "#5aa088", t: crore(l.immovable && l.immovable.total) }]), `Total ${crore(l.total_assets)}. Liabilities: ${crore(l.total_liabilities)} (${((100 * l.total_liabilities) / Math.max(l.total_assets, 1)).toFixed(0)}% of assets).`, mk));
    if (s.length > 1) T.push(tile("forest", "up", "Income in tax returns", `<p class="mult">${times(s[s.length - 1][1], s[0][1])}</p>` + lineChart(s, crore, "#F28C28"), `Candidate${sp.length > 1 && JSON.stringify(sp) !== JSON.stringify(s) ? `; spouse ${times(sp[sp.length - 1][1], sp[0][1])}` : sp.length ? "; the affidavit gives the same figures for the spouse" : ""}.`, cb(`CLM-${pad(p.ac_no)}-eciaff-1`, "Income-tax figures (ECI affidavit)", [p.eci_affidavit && p.eci_affidavit.source])));
    T.push(tile("white", "shield", "Declared criminal cases", `<p class="mult dk">${l.declared_cases}</p>` + typeList(l.case_detail && l.case_detail.types) + earlierTypes(p), (l.declared_cases === 0 ? "None declared in the 2022 affidavit." : "Declared accusations only, not findings. " + caseNote(l.case_detail)) + earlierCases(p), cb(l.claims.assets, "Affidavit", [l.source])));
    return `<div class="tiles">${T.join("")}</div>
      ${conf ? `<div class="hint" style="margin-top:16px">One thing to know: the affidavit states two different totals for the candidate's immovable assets — ${conf.alternatives.map((x) => esc(x.value)).join(" and ")}. Both are kept. ${cb(conf.claim_id, "Immovable assets: two totals in one affidavit", [p.eci_affidavit.source])}</div>` : ""}
      
      <details class="more"><summary>Show every declared figure and the check against the original ECI affidavit</summary>${affidavit(p)}</details>`;
  }
  const evSrcs = () => [...new Set(D.events.map((e) => e.source))];
  function issueList(is) {
    if (!is || !is.length) return "";
    return `<div class="plist">` +
      is.map((x) => `<div class="proj"><div><span class="chip c-none">${esc(x.theme)}</span> <b>${esc(x.title)}</b>${cb(x.claim_id, x.title, [x.src])}<br><small>Reported ${esc(fdate(x.date))} · ${esc(S[x.src].publisher)}</small></div><p style="margin:8px 0 0;font-size:14.5px">${esc(x.summary)}</p><p style="margin:6px 0 0;font-size:13.5px;color:#5b6870"><b>MLA's response, as reported:</b> ${esc(x.mla)}</p></div>`).join("") + `</div>`;
  }
  const allIssues = () => D.constituencies.flatMap((c) => c.issues || []);
  function answerList(an) {
    if (!an || !an.length) return "";
    return `<h3 style="margin:26px 0 10px">What the Government answered <small style="font-weight:400;color:#747D82">· a sample of ${an.length} replies</small></h3><div class="plist">` + an.map((x) => `<div class="proj"><div><b>${esc(x.subject)}</b>${cb(x.claim_id, x.no + ": " + x.subject, [x.src])}<br><small>${esc(x.no)} · answered ${esc(fdate(x.answered))} by ${esc(x.by)}</small></div><ul class="plain" style="font-size:14.5px;margin-top:8px">${x.points.map((t) => `<li>${esc(t)}</li>`).join("")}</ul></div>`).join("") + `</div>`;
  }
  // ---------- real map (Leaflet + OpenStreetMap) and "what he does" overview ----------
  const GM = window.GN_MAP || { places: {}, items: [], stats: {} };
  let AFTER = []; let TC = null;
  const KINDS = { work: ["Works & projects (news)", "#F28C28"], issue: ["Public issues (news)", "#c2410c"], answer: ["Government answers", "#7a3d8a"], laq: ["Questions by the MLAs", "#164B3B"], assembly: ["Question titles, all MLAs", "#5b7488"] };
  const OWN = Object.fromEntries(Object.values(GM.owners || {}).map((o) => [o.owner, o.name]));
  function mapPanel(id, o) {
    o = o || {}; AFTER.push(() => initMap(id, o));
    const kinds = o.kinds || ["work", "issue", "answer", "laq", "assembly"], on = new Set(o.on || ["work", "issue", "answer", "laq"]);
    return `<div class="lmapbox"><div class="lfilters">${kinds.map((k) => `<label><input type="checkbox" data-k="${k}" ${on.has(k) ? "checked" : ""}><i style="background:${KINDS[k][1]}"></i>${KINDS[k][0]}</label>`).join("")}
      <label><input type="checkbox" data-layer="pins" checked><b>Pins</b> (facilities, and one per named place for project questions)</label><label><input type="checkbox" data-layer="zones" checked><b>Boundaries</b> (no exact site)</label><select data-topic><option value="">All topics</option>${Object.keys((GM.stats && GM.stats.all_topics) || {}).map((t) => `<option>${esc(t)}</option>`).join("")}</select></div>
      <div id="${id}" class="lmap"></div><p class="sub" data-note></p></div>`;
  }
  function initMap(id, o) {
    const el = document.getElementById(id); if (!el) return; const box = el.closest(".lmapbox"), note = box.querySelector("[data-note]");
    if (!window.L) { el.innerHTML = `<p class="sub" style="padding:20px">The map needs an internet connection to load OpenStreetMap.</p>`; return; }
    const map = L.map(el, { scrollWheelZoom: false }).setView(o.center || [15.38, 74.05], o.zoom || 9);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 18, attribution: "© OpenStreetMap contributors" }).addTo(map);
    const layer = L.layerGroup().addTo(map), zones = L.layerGroup().addTo(map);
    const ICO = { ferry: "\u{1F6A2}", health: "\u{1F3E5}", bus: "\u{1F68C}", market: "\u{1F3EA}", lake: "\u{1F4A7}", school: "\u{1F3EB}", dam: "\u{1F30A}", hospital: "\u{1F3E5}", medical: "\u{1F3E5}" };
    const geo = {}; D.geometry.forEach((g) => (geo[g.ac_no] = g));
    // Only questions about an actual project (a named work or facility at a named place) go on the map; general questions (vacancies, schemes, statistics, lists) do not.
    const PROJ = /construct|repair|upgrad|renovat|redevelop|resurfac|widening|re-?build|new (?:building|bridge|road|school|hospital|health|bus|market|jetty|substation|sub-station|stadium|complex|college|ITI|park|canal|office)|building|bridge|flyover|overbridge|road|highway|bypass|footpath|hospital|health cent|primary health|community health|school|college|ITI\b|anganwadi|stadium|market|jetty|ferry|water supply|pipeline|sewer|sewage|drain|substation|sub-station|cabling|transformer|bus (?:stand|depot|shelter)|project|embankment|khazan|canal|dam\b|lake|crematori|cemetery|community hall|street ?light|beautif|park\b|complex|work (?:at|in|on)|works?\b/i;
    const NOTPROJ = /vacanc|recruit|posts? (?:of|filled|lying)|salar|pension|stat(?:istic|us of (?:scheme|applic))|number of|details of (?:persons|employees|cases|beneficiar)|list of|licen[cs]e|permit|case[s]? (?:registered|pending)|scholarship|compensation to|subsid|grant to/i;
    const isProj = (it) => (it.k !== "laq" && it.k !== "assembly") || (((it.f && it.f.length) || (it.p && it.p.length)) && PROJ.test(it.t || "") && !NOTPROJ.test(it.t || ""));
    const placeEmoji = (its) => { const t = its.map((x) => (x.t || "") + " " + (x.tp || "")).join(" ").toLowerCase(), has = (r) => r.test(t);
      return has(/hospital|health|medical|clinic|dispensary/) ? "\u{1F3E5}" : has(/school|college|iti\b|education|anganwadi/) ? "\u{1F3EB}" : has(/water|sewer|sewage|drain|pipeline|lake|dam\b|canal/) ? "\u{1F4A7}" : has(/electric|power|substation|transformer|street ?light/) ? "\u{1F4A1}" : has(/market|fish/) ? "\u{1F3EA}" : has(/bus|ferry|jetty|transport/) ? "\u{1F68C}" : has(/farm|agricultur|paddy|khazan/) ? "\u{1F33E}" : has(/road|bridge|flyover|highway|bypass|footpath|junction/) ? "\u{1F6A7}" : has(/housing|flat|colony/) ? "\u{1F3E0}" : "\u{1F4CD}"; };
    const draw = () => {
      layer.clearLayers(); zones.clearLayers(); const ks = new Set([...box.querySelectorAll("input[data-k]:checked")].map((x) => x.dataset.k)), tp = box.querySelector("[data-topic]").value, showPins = box.querySelector("[data-layer=pins]").checked, showZones = box.querySelector("[data-layer=zones]").checked, fb = {}, zb = {}, pb = {}; let nPin = 0, nZone = 0, nPlace = 0;
      GM.items.forEach((it, idx) => {
        if (!ks.has(it.k)) return; if (o.ac && it.ac && it.ac !== o.ac) return; if (o.ac && it.k === "laq" && it.ac !== o.ac) return; if (o.owner && it.k === "laq" && it.o !== o.owner) return; if (tp && it.tp !== tp) return;
        if (!isProj(it)) return; it._i = idx; if (it.f && it.f.length) { nPin++; it.f.forEach((f) => (fb[f] = fb[f] || []).push(it)); } else if ((it.k === "laq" || it.k === "assembly") && it.p && it.p.length) { nPlace++; it.p.forEach((n) => { if (GM.places[n]) (pb[n] = pb[n] || []).push(it); }); } else if (it.ac && it.k !== "assembly") { nZone++; (zb[it.ac] = zb[it.ac] || []).push(it); }
      });
      const list = (its) => `<ul class="pp">${its.slice().sort((x, y) => String(y.d).localeCompare(String(x.d))).slice(0, 8).map((x) => `<li><button data-it="${x._i}"><span style="color:${KINDS[x.k][1]}">●</span> ${esc(x.t.slice(0, 90))}</button><small>${x.d ? " · " + esc(fdate(x.d)) : ""}</small></li>`).join("")}</ul>${its.length > 8 ? `<small>+ ${its.length - 8} more</small>` : ""}`;
      const zmax = Math.max(1, ...Object.values(zb).map((x) => x.length));
      if (showZones) Object.entries(zb).forEach(([ac, its]) => {
        const g = geo[ac]; if (!g) return; const nm = (dirBy[ac] || {}).ac || "AC " + ac;
        (g.rings || [g.ring]).forEach((r) => L.polygon(r.map((q) => [q[1], q[0]]), { color: "#1d4ed8", weight: 2, dashArray: "6 4", fillColor: "#1d4ed8", fillOpacity: 0.08 + 0.72 * (its.length / zmax) }).bindPopup(`<b>${esc(nm)} constituency</b><br><small>${its.length} items name no exact site, so they are shown for the whole constituency</small>${list(its)}`, { maxWidth: 330 }).addTo(zones));
      });
      if (showPins) Object.entries(fb).forEach(([f, its]) => {
        const fc = GM.facilities[f]; if (!fc) return;
        L.marker([fc.lat, fc.lon], { icon: L.divIcon({ className: "", html: `<div class="pin">${ICO[fc.kind] || "\u{1F4CD}"}</div>`, iconSize: [34, 34], iconAnchor: [17, 17] }) }).bindPopup(`<b>${esc(fc.n)}</b><br><small>${its.length} item${its.length > 1 ? "s" : ""} · location from OpenStreetMap</small>${list(its)}`, { maxWidth: 330 }).addTo(layer);
      });
      if (showPins) Object.entries(pb).forEach(([n, its]) => {
        const pl = GM.places[n]; if (!pl) return; const seen = new Set(), u = its.filter((x) => (seen.has(x._i) ? false : seen.add(x._i)));
        L.marker([pl.lat, pl.lon], { icon: L.divIcon({ className: "", html: `<div class="pin" style="background:#fff;border-color:#164B3B">${placeEmoji(u)}</div>`, iconSize: [30, 30], iconAnchor: [15, 15] }) }).bindPopup(`<b>${esc(n)}</b><br><small>${u.length} project question${u.length > 1 ? "s" : ""} name this place. The pin is at the place's centre (OpenStreetMap place node), not at an exact site.</small>${list(u)}`, { maxWidth: 330 }).addTo(layer);
      });
      note.textContent = `${nPlace} project questions are pinned per named place (at the place's centre; the icon shows the kind of project, the popup the count); ` + `${nPin} items are pinned at a named facility (OpenStreetMap). ${nZone} more name no exact site and are shown only as the shaded constituency boundary (darker blue = more items). Only questions about an actual project (a named work or facility) are mapped; general questions are left off.`;
    };
    box.querySelectorAll("input,select").forEach((x) => (x.onchange = draw)); draw(); setTimeout(() => map.invalidateSize(), 200);
  }
  let IT_P = null; const issuesTL = () => (IT_P = IT_P || fetch("issues_timeline.json?v=162").then((r) => r.json()).catch(() => ({})));
  function corpIssueCard(ac) {
    const p = PROFILED[ac], o = AFFO()[ac]; let names = [], flagged = [];
    if (p && p.corporate) { names = [...new Set(p.corporate.entries.map((e) => e.name))]; flagged = [...new Set(p.corporate.entries.filter((e) => SECT_RANK[e.sector]).map((e) => e.name + " (" + e.sector.toLowerCase() + ")"))]; }
    else if (o) { names = [...new Set([...Object.keys(o.shares), ...Object.keys(o.loan_lenders.self), ...Object.keys(o.loan_lenders.spouse), ...(o.extra_entities || []).map((e) => e.name)])]; flagged = names.filter((n) => /realt|estate|realty|builder|construct/i.test(n)).map((n) => n + (/builder|construct/i.test(n) ? " (construction, by name)" : " (real estate, by name)")); }
    if (!names.length) return "";
    return `<h3 style="margin:26px 0 8px">Corporate interests</h3><div class="proj${flagged.length ? " hl" : ""}"><b>${names.length} business interest${names.length === 1 ? "" : "s"} declared in the 2022 affidavit</b> <a href="#/rep/${ac}/corporate">Open the Corporate tab</a><br><small>${flagged.length ? `Sectors worth a closer look: ${flagged.map(esc).join("; ")}. ` : ""}Declared interests only: no conflict of interest, wrongdoing or link to any public decision is implied${o ? ", and no company-registry check has been done" : ""}.</small></div>`;
  }
  function issueTimeline(ac) {
    const id = "itl" + ac; AFTER.push(async () => { const box = document.getElementById(id); if (!box) return; const T = (await issuesTL())[ac] || [];
      if (!T.length) { box.innerHTML = ""; return; }
      const hl = (x) => `<li><a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer">${esc(x.t)}</a><small> · ${esc(x.s)} · ${esc(fdate(x.d))}</small></li>`;
      const card = (t) => `<div class="proj"><b>${esc(t.topic)}</b> <span class="chip">${esc(t.status)}</span><br><small>${esc(t.basis)}</small></div>`;
      const yrs = [2026, 2025, 2024, 2023, 2022], issues = T.filter((t) => t.kind === "issue");
      const yb = yrs.map((y, i) => { const rows = issues.map((t) => ({ t, h: t.items.filter((x) => x.d.startsWith(y)) })).filter((r) => r.h.length); if (!rows.length) return "";
        return `<details class="more" ${i === 0 ? "open" : ""}><summary><b>${y}</b> · ${rows.length} issue${rows.length > 1 ? "s" : ""} in the headlines</summary>${rows.map((r) => `<h4 style="margin:12px 0 4px">${esc(r.t.topic)}</h4><ul class="plain">${r.h.map(hl).join("")}</ul>`).join("")}</details>`; }).join("");
      const sec = (title, kind, sub) => { const l = T.filter((t) => t.kind === kind); return l.length ? `<h3 style="margin:22px 0 4px">${title}</h3><p class="sub" style="margin:0 0 8px">${sub}</p><div class="plist">${l.map((t) => card(t) + `<details class="more" style="margin:-4px 0 10px"><summary>Headlines (${t.items.length})</summary><ul class="plain">${t.items.map(hl).join("")}</ul></details>`).join("")}</div>` : ""; };
      box.innerHTML = `<h3 style="margin:0 0 4px">Issues in the constituency, year by year</h3><p class="sub" style="margin:0 0 10px">Built from dated news headlines. A status says only what the <i>latest</i> headline found says and when; "no later headline found" is not the same as unresolved or solved. Headlines only; articles are not summarised.</p>${yb}
        <h3 style="margin:22px 0 4px">Where each issue stands</h3><p class="sub" style="margin:0 0 8px">Per the latest headline found.</p><div class="plist">${issues.map(card).join("")}</div>
        ${sec("Works and positions reported", "work", "Headlines of work, announcements or positions linked to the MLA or the constituency. Announcements are not completions.")}${sec("Criticism reported", "critic", "Headlines of opponents, residents or rivals criticising the government or the MLA. Allegations and statements, not findings.")}`; });
    return `<div class="phist" id="${id}"><p class="sub">Loading the issue timeline…</p></div>`;
  }
  let XA_P = null; const xAcc = () => (XA_P = XA_P || fetch("x_accounts.json?v=162").then((r) => r.json()).catch(() => null));
  function xPanel(filterAc) {
    const id = "xp" + (filterAc || "all"); AFTER.push(async () => { const box = document.getElementById(id); if (!box) return; const X = await xAcc(); if (!X) { box.innerHTML = ""; return; }
      const row = (n, sub, h, src, url) => `<div class="proj"><b>${esc(n)}</b>${sub ? " · " + esc(sub) : ""}<br>${h ? `<a href="https://x.com/${esc(h)}" target="_blank" rel="noopener noreferrer">@${esc(h)} on X ↗</a>` : `<span class="chip">Handle not confirmed</span>`} <small>· ${url ? `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${esc(src)}</a>` : esc(src)}</small></div>`;
      const ppl = X.people.filter((p) => !filterAc || p.ac === filterAc || !p.ac);
      box.innerHTML = `<h3 style="margin:0 0 4px">Follow on X</h3><p class="sub" style="margin:0 0 10px">${esc(X.note)} Checked ${esc(fdate(X.checked))}.</p><h4 style="margin:10px 0 6px">People</h4><div class="plist">${ppl.map((p) => row(p.name, p.role, p.handle, p.src, p.url)).join("")}</div>${filterAc ? "" : `<h4 style="margin:14px 0 6px">News outlets</h4><div class="plist">${X.outlets.map((o) => row(o.name, "", o.handle, o.src, o.url)).join("")}</div>`}`; });
    return `<div class="phist" id="${id}"></div>`;
  }
  function devNews(only, proj) {
    const bid = "devnews" + (only || "") + (proj ? "p" : "");
    AFTER.push(async () => { const box = document.getElementById(bid); if (!box) return; const T = await issuesTL(); const names = Object.fromEntries(DIR.map((d) => [d.ac_no, d.ac]));
      const dev = (t) => (proj ? t.kind === "work" : t.kind !== "ministry" && (t.kind === "work" || (t.kind === "issue" && /complete|progress|Partly|Clearance|No later/i.test(t.status))));
      const cls = (t) => (/Reported complete|Reported open$/i.test(t.status) ? "done" : "");
      const hl = (x) => `<li><a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer">${esc(x.t)}</a><small> · ${esc(x.s)} · ${esc(fdate(x.d))}</small></li>`;
      box.innerHTML = `<h3 style="margin:0 0 4px">${proj ? "Projects" : "Works and progress"} reported in the news</h3><p class="sub" style="margin:0 0 10px">From dated headlines (${Object.values(T).reduce((n, l) => n + l.filter(dev).reduce((m, t) => m + t.items.length, 0), 0)} headlines). The status is what the latest headline found says and when; an announcement is not a completion, and a project's credit is not assumed to belong to the MLA.</p>` +
        Object.entries(names).filter(([ac]) => !only || +ac === only).map(([ac, nm]) => { const l = (T[ac] || []).filter(dev); if (!l.length) return ""; const order = (t) => (/complete/i.test(t.status) ? 0 : /progress|Partly|Clearance/i.test(t.status) ? 1 : 2);
          return `<h4 style="margin:16px 0 6px">${nm}</h4><div class="plist">${l.sort((x, y) => order(x) - order(y)).map((t) => `<div class="proj"><b>${esc(t.topic)}</b> <span class="chip">${esc(t.status)}</span><br><small>${esc(t.basis)}</small><details class="more" style="margin-top:4px"><summary>Headlines (${t.items.length})</summary><ul class="plain">${t.items.map(hl).join("")}</ul></details></div>`).join("")}</div>`; }).join(""); });
    return `<div class="phist" id="${bid}"><p class="sub">Loading…</p></div>`;
  }
  function prosCons(ac) {
    const id = "pc" + ac; AFTER.push(async () => { const box = document.getElementById(id); if (!box) return; const T = (await issuesTL())[ac] || []; if (!T.length) { box.innerHTML = ""; return; }
      const last = (t) => t.items[t.items.length - 1], lk = (t) => { const x = last(t); return x ? `<a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer">${esc(x.s)}, ${esc(fdate(x.d))}</a>` : ""; };
      const good = T.filter((t) => t.kind !== "ministry" && (t.kind === "work" || /complete|progress|Partly|Clearance/i.test(t.status))), bad = T.filter((t) => t.kind === "critic" || /Reported open$/i.test(t.status));
      const li = (t) => `<li><b>${esc(t.topic)}</b> <span class="chip">${esc(t.status)}</span><br><small>${esc(t.basis)} Latest: ${lk(t)}.</small></li>`;
      const lastD = (t) => (last(t) || {}).d || "", byD = (l) => l.slice().sort((x, y) => lastD(y).localeCompare(lastD(x))), nn = Math.min(good.length, bad.length) || Math.max(good.length, bad.length), G = byD(good), B = byD(bad), gs = G.slice(0, nn), gm = G.slice(nn), bs = B.slice(0, nn), bm = B.slice(nn);
      box.innerHTML = `<h3 style="margin:0 0 4px">Credit and opposition reported in the news</h3><p class="sub" style="margin:0 0 10px">Summarised from dated headlines. "Credit" lists works and progress reported in his area; it does not mean he alone did them. "Opposition" lists opponents' or residents' statements and problems still reported open. Neither column is a verdict.</p>
        <div class="two"><div class="card"><h4 style="margin:0 0 6px;color:#164B3B">Credit and progress <small>(${good.length})</small></h4><ul class="plain">${gs.map(li).join("") || (good.length ? "" : "<li>None found in the headlines collected.</li>")}</ul>${gm.length ? `<details class="more"><summary>${gm.length} more</summary><ul class="plain">${gm.map(li).join("")}</ul></details>` : ""}</div><div class="card"><h4 style="margin:0 0 6px;color:#c2410c">Opposition and open problems <small>(${bad.length})</small></h4><ul class="plain">${bs.map(li).join("") || "<li>None found in the headlines collected.</li>"}</ul>${bm.length ? `<details class="more"><summary>${bm.length} more</summary><ul class="plain">${bm.map(li).join("")}</ul></details>` : ""}</div></div>${good.length !== bad.length ? `<p class="sub" style="margin-top:8px">The two columns show the same number of entries; the full counts are in brackets and the rest are under "more". The counts differ because the headlines collected differ, not because anything was left out.</p>` : ""}`; });
    return `<div id="${id}" style="margin-top:14px;padding-top:12px;border-top:1px solid var(--line,#e5e7eb)"></div>`;
  }
  function criticismTab(ac) {
    const id = "ct" + ac; AFTER.push(async () => { const box = document.getElementById(id); if (!box) return; const T = (await issuesTL())[ac] || [];
      const hl = (x) => `<li><a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer">${esc(x.t)}</a><small> · ${esc(x.s)} · ${esc(fdate(x.d))}</small></li>`;
      const crit = T.filter((t) => t.kind === "critic"), open = T.filter((t) => t.kind === "issue" && /Reported open$/i.test(t.status));
      const blk = (t) => `<div class="proj"><b>${esc(t.topic)}</b> <span class="chip">${esc(t.status)}</span><br><small>${esc(t.basis)}</small><ul class="plain" style="margin-top:6px">${t.items.slice().reverse().map(hl).join("")}</ul></div>`;
      box.innerHTML = (crit.length || open.length) ? `<h3 style="margin:0 0 4px">Opposition reported</h3><p class="sub" style="margin:0 0 10px">What opponents, residents and rival parties have said, and problems still reported open, from news headlines (newest first). Statements are allegations or opinions, not findings; the MLA's replies are not collected here unless a headline carries them. Headlines only.</p>${crit.length ? `<h4 style="margin:14px 0 6px">Opposition statements and criticism</h4><div class="plist">${crit.map(blk).join("")}</div>` : `<p class="sub">No opposition statements about this MLA found in the headlines collected so far.</p>`}${open.length ? `<h4 style="margin:18px 0 6px">Problems still reported open</h4><div class="plist">${open.map(blk).join("")}</div>` : ""}` : `<div class="empty">No opposition statements found in the headlines collected so far. This is not evidence that there is none; this constituency's news has not been fully researched.</div>`; });
    return `<div class="phist" id="${id}"><p class="sub">Loading…</p></div>`;
  }
  let LD_P = null; const laqDetail = () => (LD_P = LD_P || fetch("laq_detail.json?v=162").then((r) => r.json()).catch(() => ({})));
  const dayFmt = (d) => (d ? fdate(d) : "date not stated");
  const DEVTP = ["Roads & transport", "Water & sanitation", "Health", "Power & energy", "Land & housing", "Agriculture & fisheries", "Education & skills", "Mining & environment"];
  function devQuestions(only) {
    const bid = "devq" + (only || "");
    AFTER.push(async () => { const box = document.getElementById(bid); if (!box) return; const LD = await laqDetail(); const own = Object.fromEntries(Object.entries(GM.owners || {}).map(([a, o]) => [a, o.name + " (" + o.area + ")"])); if (only && !own[only]) { box.innerHTML = ""; return; }
      const by = {}; GM.items.forEach((x, i) => { if (x.k === "laq" && DEVTP.includes(x.tp) && own[x.ac]) { ((by[x.ac] = by[x.ac] || {})[x.tp] = by[x.ac][x.tp] || []).push([x, i]); } });
      const row = ([x, i]) => { const e = LD[x.i] || {}, sm = e.ai ? e.ai.split(/(?<=\.)\s/)[0].slice(0, 190) : ""; return `<button class="qrow" data-it="${i}"><b>${esc(x.t)}</b><small>${esc(x.r)} · ${esc(dayFmt(x.d))}${sm ? " · Reply: " + esc(sm) : ""}</small></button>`; };
      box.innerHTML = `<h3 style="margin:0 0 4px">Development questions asked in the Assembly</h3><p class="sub" style="margin:0 0 10px">Questions the MLAs tabled on roads, water, health, power, housing, farming, education and mining, with the reply summarised. A question asked, or a reply promising something, is not a completed work. Tap a question for the full reply summary.</p>` +
        Object.entries(own).filter(([ac]) => !only || +ac === only).map(([ac, nm]) => { const g = by[ac]; if (!g) return ""; const tot = Object.values(g).reduce((n, l) => n + l.length, 0);
          return `<h4 style="margin:16px 0 6px">${esc(nm)} · ${tot} questions</h4>` + Object.entries(g).sort((p, q) => q[1].length - p[1].length).map(([t, l], gi) => `<details class="more" ${gi < 2 ? "open" : ""}><summary><b>${esc(t)}</b> · ${l.length}</summary><div>${l.sort((p, q) => String(q[0].d).localeCompare(String(p[0].d))).slice(0, 25).map(row).join("")}${l.length > 25 ? `<p class="sub">Showing the latest 25 of ${l.length}. All of them are on the MLA's Legislative tab.</p>` : ""}</div></details>`).join(""); }).join(""); });
    return `<div class="phist" id="${bid}"><p class="sub">Loading…</p></div>`;
  }
  function askSummary(ac) {
    const id = "as" + ac; AFTER.push(async () => { const box = document.getElementById(id); if (!box) return; const LD = await laqDetail(), L = Object.values(LD).filter((e) => e.ac === ac); if (!L.length) { box.innerHTML = ""; return; }
      const cnt = (f) => { const c = {}; L.forEach((e) => { const k = f(e); if (k) c[k] = (c[k] || 0) + 1; }); return Object.entries(c).sort((p, q) => q[1] - p[1]); };
      const tp = {}; GM.items.forEach((x) => { if (x.k === "laq" && x.ac === ac) tp[x.tp] = (tp[x.tp] || 0) + 1; }); const topics = Object.entries(tp).sort((p, q) => q[1] - p[1]).filter((x) => x[0] !== "Other");
      const dept = cnt((e) => e.dp).slice(0, 5), yr = cnt((e) => (e.d || "").slice(0, 4)).sort((p, q) => p[0] - q[0]), busiest = yr.slice().sort((p, q) => q[1] - p[1])[0];
      const st = L.filter((e) => e.st === "Starred").length, rep = L.filter((e) => e.a || e.sc).length;
      box.innerHTML = `<h3 style="margin:0 0 6px">What he asks about, in brief</h3><ul class="plain sum"><li><b>Volume</b> ${L.length} questions tabled in the 2022–27 term (${st} starred), most in ${esc(busiest[0])} (${busiest[1]}). ${rep} have a published reply on file.</li>
        <li><b>Main subjects</b> ${topics.slice(0, 5).map(([t, n]) => esc(t.toLowerCase()) + " (" + n + ")").join(", ")}. Subjects are grouped by keywords in each title; many titles fit none of the groups.</li>
        <li><b>Asked of</b> ${dept.map(([d, n]) => esc(d) + " (" + n + ")").join(", ")} (the minister named in the reply, where the reply could be read).</li>
        <li><b>Year by year</b> ${yr.map(([y, n]) => y + ": " + n).join(" · ")}.</li></ul><p class="sub">Counts only; computed from the question titles and reply headers. Each question's reply is summarised when opened below.</p>`; });
    return `<div class="phist sumcard" id="${id}"></div>`;
  }
  async function openItem(it) {
    const L = $("#layer"); L.innerHTML = `<div class="scrim"></div><aside class="drawer" role="dialog" aria-label="Details"><div style="display:flex;justify-content:space-between;align-items:center"><h3>${esc(KINDS[it.k] ? KINDS[it.k][0].replace(/ \(.*/, "") : "Item")}</h3><button class="btn ghost sm" id="dx">Close ✕</button></div><div id="db">Loading…</div></aside>`;
    const close = () => (L.innerHTML = ""); $(".scrim").onclick = close; $("#dx").onclick = close; let h = "";
    if (it.k === "laq" && it.i) {
      const e = (await laqDetail())[it.i];
      if (!e) h = `<h4>${esc(it.t)}</h4><p class="sub">Question text not available.</p>`;
      else {
        const rep = e.ai ? `<h4>Reply in brief</h4><p class="ans">${esc(e.ai)}</p><p class="sub">Summary written by an AI from the published reply PDF and its attachments. It can contain errors: check the figures against the Assembly archive.</p>${e.ps ? `<details><summary>The reply, part by part (the Government's own words)</summary><ul class="plain">${e.ps.map(([l, t]) => `<li><b>(${esc(l)})</b> ${esc(t.replace(/\*{2,}/g, ""))}</li>`).join("")}</ul></details>` : ""}` : e.s ? `<h4>Reply, summarised</h4><ul class="plain">${e.s.map((x) => `<li>${esc(x)}</li>`).join("")}</ul><p class="sub">Summary written by us from the published reply PDF.</p>`
          : (e.ps || e.an) ? (() => { const m = []; (e.ps || []).forEach(([l, t]) => { t = t.replace(/\*{2,}/g, "").trim(); if (m.length && m[m.length - 1][0] === l) m[m.length - 1][1] += " " + t; else m.push([l, t]); });
            const refs = m.some(([, t]) => /annexure/i.test(t)); return `<h4>Reply in brief</h4>${m.length ? `<ul class="plain">${m.map(([l, t]) => `<li><b>(${esc(l)})</b> ${t ? esc(t) : "<i>no separate answer text in the PDF (it may be covered by the neighbouring part or an annexure)</i>"}</li>`).join("")}</ul>` : `<p class="ans">${esc(e.x || "")}</p>`}${e.an ? `<h4>Attachments in the PDF</h4><ul class="plain">${e.an.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : refs && !e.np ? `<p class="sub">The reply refers to an annexure, but the published PDF has no annexure pages.</p>` : ""}<p class="sub">Taken automatically from the published PDF: the Government's own words with the repeated question removed. Annexure tables are described, not reproduced.</p>`; })()
          : e.a ? `<h4>Reply in brief</h4><p class="ans">${esc(e.x || e.a.slice(0, 400))}</p><p class="sub">The opening of the Government's published reply, shortened; not a rewrite.</p>`
          : e.sc ? `<h4>Reply</h4><p class="sub">The published reply is a scanned image, so its text could not be read automatically.</p>` : `<h4>Reply</h4><p class="sub">The reply document has not been retrieved yet.</p>`;
        h = `<h4 style="margin-top:0">${esc(e.ti)}</h4><p class="sub">${esc(e.st)} question ${esc(e.no)} · tabled ${esc(dayFmt(e.d))} by ${esc(OWN[+it.i.split("-")[0]] || "")}${it.i ? "" : ""}</p><h4>The question</h4><p class="ans">${esc(e.q)}</p>${rep}`;
      }
    } else if (it.k === "assembly") h = `<h4 style="margin-top:0">${esc(it.t)}</h4><p class="sub">An Assembly question title (reference ${esc(it.r || "")}). Only the title was collected for questions by other MLAs.</p>`;
    else {
      let rec = null; D.constituencies.forEach((c) => [...(c.projects || []), ...(c.issues || []), ...(c.answers || [])].forEach((x) => { if (x.claim_id === it.r) rec = x; }));
      if (rec) h = `<h4 style="margin-top:0">${esc(rec.name || rec.title || rec.subject)}</h4><p class="sub">${esc(it.d ? dayFmt(it.d) : "")} ${rec.status ? "· " + esc(rec.status) : ""}${rec.theme ? " · " + esc(rec.theme) : ""}</p>${rec.summary ? `<p class="ans">${esc(rec.summary)}</p>` : ""}${rec.note ? `<p class="ans">${esc(rec.note)}</p>` : ""}${rec.points ? `<ul class="plain">${rec.points.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}${openBtn(it.r, it.t, it.src ? [it.src] : [])}`;
      else h = `<h4 style="margin-top:0">${esc(it.t)}</h4>${it.st ? `<p class="sub">${esc(it.d ? dayFmt(it.d) : "")} · ${esc(it.st)}</p>` : ""}${it.b ? `<p class="ans">${esc(it.b)}</p><p class="sub">Read from dated news headlines; see the constituency\u2019s Issues tab for the headlines.</p>` : ""}`;
    }
    if (it.f && it.f.length) h += `<p class="sub">Location: ${it.f.map((f) => esc((GM.facilities[f] || {}).n || f)).join(", ")} (OpenStreetMap)</p>`;
    $("#db").innerHTML = h;
  }
  document.addEventListener("click", (e) => { const b = e.target.closest("[data-it]"); if (b) { e.preventDefault(); openItem(GM.items[+b.dataset.it]); } });
  function questionBrowser(ac) {
    const idx = []; GM.items.forEach((x, i) => { if (x.k === "laq" && x.ac === ac) idx.push(i); }); idx.sort((a, b) => String(GM.items[b].d).localeCompare(String(GM.items[a].d)));
    const id = "qb" + ac; AFTER.push(() => { const box = document.getElementById(id); if (!box) return; const inp = box.querySelector("input"), sel = box.querySelector("select"), list = box.querySelector(".qlist"), more = box.querySelector("button.more"), cnt = box.querySelector(".qcount"); let shown = 40;
      const draw = () => { const t = inp.value.toLowerCase(), tp = sel.value, m = idx.filter((i) => (!tp || GM.items[i].tp === tp) && (!t || GM.items[i].t.toLowerCase().includes(t))); cnt.textContent = m.length + " of " + idx.length + " questions"; list.innerHTML = m.slice(0, shown).map((i) => { const x = GM.items[i]; return `<button class="qrow" data-it="${i}"><b>${esc(x.t)}</b><small>${esc(x.r)} · ${esc(dayFmt(x.d))} · ${esc(x.tp)}</small></button>`; }).join(""); more.style.display = m.length > shown ? "" : "none"; };
      inp.oninput = sel.onchange = () => { shown = 40; draw(); }; more.onclick = () => { shown += 60; draw(); }; draw(); });
    const tps = [...new Set(idx.map((i) => GM.items[i].tp))].sort();
    return `<div class="phist" id="${id}"><h3 style="margin:0 0 4px">Every question he has asked</h3><p class="sub" style="margin:0 0 10px">Tap a question to read it and the Government's reply. <span class="qcount"></span></p><div class="lfilters"><input type="search" placeholder="Search questions…" style="flex:1;min-width:180px;padding:8px 10px;border:1px solid var(--line);border-radius:8px"><select><option value="">All topics</option>${tps.map((t) => `<option>${esc(t)}</option>`).join("")}</select></div><div class="qlist"></div><button class="btn ghost sm more" style="margin-top:8px">Show more</button></div>`;
  }
  const hbars = (rows, color) => { const mx = Math.max(...rows.map((r) => r[1]), 1); return `<div class="bars">${rows.map(([n, v]) => `<div class="b"><span>${esc(n)}</span><div class="t"><i style="width:${(100 * v) / mx}%;background:${color}"></i></div><span>${fmt(v)}</span></div>`).join("")}</div>`; };
  const topRows = (obj, n) => Object.entries(obj || {}).sort((a, b) => b[1] - a[1]).slice(0, n);
  function doesPanel(ac, p, d) {
    const S0 = GM.stats || {}, T = [];
    if (ac === 17) {
      const c = S0.to_cm || { total: 0, by_year: {}, topics: {}, recent: [] };
      T.push(tile("navy", "vote", "What he does", `<p class="big2" style="font-size:30px">Chief Minister</p><p class="tn">${esc(d.council ? d.council.portfolios_text : "")}</p>`, "Ministers answer questions; they do not ask them.", cb("CLM-GOA-council", "Council of Ministers", ["SRC-GLA-COM"])));
      T.push(tile("cream", "talk", "Questions put to him", `<p class="mult dk">${fmt(c.total)}</p>` + colChart(Object.entries(c.by_year).filter(([y]) => y !== "undefined").map(([y, v]) => [y, v]), fmt, "#164B3B"), "Questions in the 8th Assembly addressed to him as a minister (all departments he holds), by year of the sitting.", cb("", "Assembly question archive", Object.values(legAll()).map((l) => l.source))));
      T.push(tile("white", "chart", "What they ask him about", hbars(topRows(c.topics, 6), "#F28C28"), "Grouped by keywords in each question's title; many fit none of the groups."));
    } else if (p) {
      const lg = LEG[ac], st = (S0.topics || {})[ac] || {}, t17 = (S0.to17 || {})[ac] || { cm: 0, other: 0 }, plc = {};
      GM.items.filter((x) => x.k === "laq" && x.ac === ac).forEach((x) => x.p.forEach((n) => (plc[n] = (plc[n] || 0) + 1)));
      T.push(tile("navy", "vote", "What he does", `<ul class="plain" style="margin:0;font-size:15px">${[`Elected MLA for ${esc(d.ac)} since 2022`, `${p.committees.length} committee membership${p.committees.length === 1 ? "" : "s"}`, `Has asked ${fmt(lg ? lg.total : 0)} questions in the Assembly`].map((x) => `<li>${x}</li>`).join("")}</ul>`, "He is not a minister, so questions are asked by him, not put to him.", cb("", "Assembly member page", [d.source])));
      T.push(tile("cream", "talk", "Who he asks", `<p class="mult dk">${fmt(lg ? lg.total : 0)}</p><div class="sbar" style="background:rgba(16,40,58,.12)"><i style="width:${(100 * t17.cm) / Math.max(t17.cm + t17.other, 1)}%;background:#F28C28"></i><i style="flex:1;background:#164B3B"></i></div><div class="slegend"><span><i style="background:#F28C28"></i>Chief Minister <b>${t17.cm}</b></span><span><i style="background:#164B3B"></i>Other ministers <b>${t17.other}</b></span></div>` + (lg && lg.by_year ? colChart(Object.entries(lg.by_year).map(([y, v]) => [y, v]), fmt, "#164B3B") : ""), `Questions he has tabled by year and by the minister addressed. ${lg ? lg.starred + " starred, " + lg.unstarred + " unstarred." : ""}`, lg ? cb(lg.claims.total, "Questions tabled", [lg.source]) : ""));
      T.push(tile("white", "chart", "What he asks about", hbars(topRows(st, 6), "#164B3B"), "Grouped by keywords in each question's title; many fit none of the groups."));
      const pl = topRows(plc, 5); if (pl.length) T.push(tile("white", "flag", "Places in his questions", hbars(pl, "#F28C28"), "Villages and towns named in the text of his questions. Many questions name no place."));
    }
    if (TC) { TC.push(...T); return ""; }
    return `<div class="tiles" style="margin-bottom:20px">${T.join("")}</div>`;
  }
  const repMap = (ac, o) => `<h3 style="margin:26px 0 10px">${o.title}</h3>` + mapPanel("m" + ac + (o.tag || ""), Object.assign({ ac, owner: ((GM.owners || {})[ac] || {}).owner || 0, center: [15.58, 73.98], zoom: 11 }, o));
  const pieChart = (pct, size) => { const r = 50, cx = 60, cy = 60, a = (pct / 100) * 2 * Math.PI, x = cx + r * Math.sin(a), y = cy - r * Math.cos(a), big = pct > 50 ? 1 : 0;
    const present = pct >= 99.99 ? `<circle cx="60" cy="60" r="50" fill="#164B3B"/>` : `<path d="M60 60 L60 10 A50 50 0 ${big} 1 ${x.toFixed(2)} ${y.toFixed(2)} Z" fill="#164B3B"/>`;
    return `<svg viewBox="0 0 120 120" width="${size || 200}" height="${size || 200}"><circle cx="60" cy="60" r="50" fill="#e3a46a"/>${present}<circle cx="60" cy="60" r="50" fill="none" stroke="#fff" stroke-width="2"/></svg>`; };
  function attendanceTile(ac) {
    const pr = D.prs[ac]; if (!pr || !pr.attendance) return "";
    const pct = parseFloat(pr.attendance); if (isNaN(pct)) return "";
    return tile("white", "person", "Attendance in the Assembly", `<div class="flexrow" style="justify-content:center">${pieChart(pct, 210)}<div><p class="mult dk">${esc(pr.attendance)}</p><div class="slegend v" style="font-size:15px"><span><i style="background:#164B3B"></i>Present ${pct.toFixed(1)}%</span><span><i style="background:#e3a46a"></i>Absent ${(100 - pct).toFixed(1)}%</span></div></div></div>`, `Share of sittings attended, ${esc(pr.window)} (PRS MLA Track).`, cb(pr.claims.attendance, "PRS attendance", [pr.source]));
  }
  const SECT_RANK = { "Real estate": 1, "Healthcare services": 2, "Construction & equipment": 3 };
  const SECT_TOPICS = { "Real estate": ["Land & housing"], "Healthcare services": ["Health"], "Construction & equipment": ["Roads & transport", "Water & sanitation"] };
  const SECT_ICON = { "Real estate": "build", "Healthcare services": "shield", "Construction & equipment": "build" };
  const SECT_COL = { "Real estate": "#F28C28", "Healthcare services": "#B4533A", "Construction & equipment": "#C98A1B", "Public-sector appointment": "#164B3B" };
  function netGraph(c) {
    const k = c.corporate; if (!k) return "";
    const G = k.graph || { root: [], claim_id: "", source: k.source };
    const norm = (s) => String(s).toLowerCase().replace(/m\/s|pvt\.?|ltd\.?|private|limited|[^a-z0-9 ]/g, " ").replace(/\s+/g, " ").trim();
    const used = new Set(), roots = [];
    const regFor = (name) => { const nn = norm(name); if (!nn) return null; return G.root.find((r, i) => { const rn = norm(r.t); return !used.has(i) && rn && (rn === nn || rn.startsWith(nn) || nn.startsWith(rn)) && (used.add(i), true); }); };
    const SC = { "Real estate": "#F28C28", "Healthcare services": "#B4533A", "Construction & equipment": "#C98A1B", "Public-sector appointment": "#164B3B" };
    (k.appointments || []).forEach((p) => roots.push({ t: p.post, s: "Appointment", k: "decl", sq: 1, col: SC[p.sector] || "#164B3B", info: ["Public-sector appointment declared or reported.", p.sector ? "Sector: " + p.sector : ""].filter(Boolean), claim: p.claim_id, src: p.sources, kids: [] }));
    k.entries.forEach((e) => { const sp = /spouse/i.test(e.who), g = regFor(e.name); roots.push({ t: e.name, s: (sp ? "Spouse · " : "") + (e.kind || "").split("(")[0].trim(), k: "decl", sq: !!g, col: SC[e.sector] || "#747D82", info: [(sp ? "Declared for the spouse" : "Declared by the candidate") + (e.kind ? " · " + e.kind : ""), e.sector ? "Sector: " + e.sector + " (a sector worth a closer look, not a finding)" : ""].filter(Boolean).concat(g ? ["Found in the company registry: " + g.s].concat(g.info || []) : (k.hasGraph ? ["No registry match was searched or found for this entry."] : [])), claim: e.claim_id, src: [k.source], kids: g ? g.kids : [], cap: g ? g.cap : 4 }); });
    G.root.forEach((r, i) => { if (!used.has(i)) roots.push({ ...r, col: "#164B3B", claim: G.claim_id, src: [G.source] }); });
    (k.relatives || []).forEach((r) => roots.push({ t: r.name, s: r.relation, k: "rel", info: [r.relation + (r.role ? " · " + r.role : ""), "Named in a public source."], claim: r.claim_id, src: r.sources, kids: [] }));
    if (!roots.length) return "";
    return treeGraph(roots, c.mla, G, !!(k.hasGraph || (k.registry || []).length));
  }
  function corpBlock(c) {
    const k = c && c.corporate; if (!k) return "";
    const ac = c.ac_no, tp = ((GM.stats || {}).topics || {})[ac] || {}, lgT = LEG[ac] ? LEG[ac].total : 0;
    const ex = (v) => (v === null || v === undefined ? "no value stated" : (v < 0 ? "−" : "") + crore(Math.abs(v)));
    const overlap = (sec) => { const ts = SECT_TOPICS[sec]; if (!ts) return ""; const n = ts.reduce((s, t) => s + (tp[t] || 0), 0); return n ? `Same area as <b>${n}</b> of the ${fmt(lgT)} questions he has asked (${ts.join(" + ").toLowerCase()}).` : ""; };
    const flagged = k.entries.filter((e) => SECT_RANK[e.sector]).sort((x, y) => SECT_RANK[x.sector] - SECT_RANK[y.sector]), rest = k.entries.filter((e) => !SECT_RANK[e.sector]);
    const bySec = {}; flagged.forEach((e) => (bySec[e.sector] = bySec[e.sector] || []).push(e));
    const card = (e, hl) => `<div class="proj${hl ? " hl" : ""}"><div>${hl ? `<span class="flag">⚑ ${esc(e.sector)}</span> ` : `<span class="chip c-none">${esc(e.sector)}</span> `}<b>${esc(e.name)}</b>${cb(e.claim_id, e.name, [k.source])}<br><small>${esc(e.kind)} · ${esc(e.who)} · declared value: ${ex(e.value)} · affidavit p. ${e.page}</small></div>${e.note ? `<p style="margin:6px 0 0;font-size:13.5px;color:#5b6870">${esc(e.note)}</p>` : ""}</div>`;
    const tiles = [tile("navy", "brief", "Business interests declared", `<p class="mult">${k.entries.length}</p>`, "Firms, companies, societies and shareholdings listed in the 2022 affidavit.", cb("", "ECI affidavit", [k.source])),
      tile("white", "shield", "Government contracts declared", `<p class="mult dk">None</p>`, "The affidavit states Nil / Not applicable for contracts with the Government or public companies.", cb(k.contracts.claim_id, "Government contracts", [k.source]))];
    if ((k.appointments || []).length) tiles.push(tile("cream", "flag", "Public-sector post", `<p class="big2" style="font-size:26px">Chairman</p><p class="tn">${esc(k.appointments[0].post.replace("Chairman, ", ""))}</p>`, k.appointments[0].note, cb(k.appointments[0].claim_id, "Public-sector appointment", k.appointments[0].sources)));
    return `<div class="tiles" style="margin-bottom:18px">${tiles.join("")}</div>${netGraph(c)}
      ${flagged.length ? `<h3 style="margin:8px 0 8px">⚑ Sectors worth a closer look</h3><p class="sub" style="margin-bottom:10px">Declared interests in sectors that also come up in public decisions, highlighted in this order: real estate, services, construction. A sector overlap is a fact to look at, not a finding.</p><div class="plist">${Object.keys(bySec).sort((x, y) => SECT_RANK[x] - SECT_RANK[y]).map((sec) => `<div class="hlgroup"><div class="hlhead"><b>${esc(sec)}</b> <span>${overlap(sec)}</span></div>${bySec[sec].map((e) => card(e, true)).join("")}</div>`).join("")}</div>` : ""}
      ${rest.length ? `<h3 style="margin:22px 0 8px">Other declared interests</h3><div class="plist">${rest.map((e) => card(e, false)).join("")}</div>` : ""}
      <h3 style="margin:22px 0 8px">Relatives and co-directors</h3><div class="plist">${(k.relatives || []).length ? k.relatives.map((r) => `<div class="proj"><b>${esc(r.name)}</b> · ${esc(r.relation)}${cb(r.claim_id, r.name, r.sources)}<br><small>${esc(r.role)}</small><p style="margin:6px 0 0;font-size:13.5px;color:#5b6870">${esc(r.note)}</p></div>`).join("") : `<div class="proj"><small>No relative or co-director is named in the references checked: the affidavit (which names the spouse only as a role), the official assembly profile and the public company search. Not found is not the same as none exists. Names are never matched by surname or address.</small></div>`}</div>
      ${k.registry_note ? `<div class="hint" style="margin-top:14px"><b>Company-registry check.</b> ${esc(k.registry_note)}</div>` : ""}${(k.registry || []).length ? `<h3 style="margin:22px 0 8px">Company-registry check</h3><div class="plist">${k.registry.map((r) => `<div class="proj"><b>${esc(r.entity)}</b>${cb(r.claim_id, r.entity + ": registry search", [r.source])} <a href="${regUrl(r.entity)}" target="_blank" rel="noopener">View on ZaubaCorp (MCA data) ↗</a> · <a href="https://www.mca.gov.in/content/mca/global/en/mca/master-data/MDS.html" target="_blank" rel="noopener">MCA master data ↗</a><br><small>${esc(r.result)}. Other directors: none to list, as no company record was found to read them from. Searched in ZaubaCorp's public company data; the official MCA portal needs a login or CAPTCHA and was not used.</small></div>`).join("")}</div>` : ""}`;
  }
  const AFFO = () => (D.affidavit_only || {});
  const legAll = () => { const m = Object.assign({}, LEG); Object.entries(AFFO()).forEach(([ac, o]) => { const q = o.own_questions; if (!m[ac] && q && q.total) m[ac] = { total: q.total, by_year: q.by_year || {}, source: q.source, aff: true }; }); return m; };
  function affTiles(ac, inner) {
    const o = AFFO()[ac]; if (!o) return "";
    const t = o.totals, row = (k) => o.rows.find((r) => r.key === k), cid = (k) => (row(k) || {}).claim_id, S = [o.source];
    const inc = Object.entries(o.income.self).map(([y, v]) => [y.slice(0, 4) === y.slice(5) ? y : y, v]);
    const T4 = `
      ${tile("saf", "coin", "Declared wealth", `<p class="mult">${crore(t.self_assets)}</p>`, `Candidate's declared assets (movable ${crore(t.movable_self)} plus immovable ${crore(t.immovable_self)}), as at 31 Mar 2021. Spouse: ${crore(t.spouse_assets)}. Added up by GoaNeeti from the affidavit.`, cb(cid("immovable-self"), "Immovable assets", S))}
      ${tile("navy", "chart", "What it is made of", stackedBar([{ l: "Movable (cash, vehicles, investments)", v: t.movable_self || 0, c: "#F28C28", t: crore(t.movable_self) }, { l: "Immovable (land, buildings)", v: t.immovable_self || 0, c: "#5aa088", t: crore(t.immovable_self) }]), `Candidate's total ${crore(t.self_assets)}. Liabilities: ${crore(t.self_liab)} (${((100 * t.self_liab) / Math.max(t.self_assets, 1)).toFixed(0)}% of assets).`, cb(cid("movable-self"), "Movable assets", S))}
      ${tile("white", "chart", "Declared liabilities", `<p class="mult dk">${crore(t.self_liab)}</p>`, `Candidate. Spouse: ${crore(t.spouse_liab)}. Details are on the Finances tab.`, cb(cid("liab-self"), "Liabilities", S))}
      ${tile("forest", "up", "Income in tax returns", `<p class="mult">${crore(Object.values(o.income.self).slice(-1)[0])}</p>` + lineChart(Object.entries(o.income.self).map(([y, v]) => [y, v]), crore, "#F28C28"), `Candidate's income, ${Object.keys(o.income.self)[0]} → ${Object.keys(o.income.self).slice(-1)[0]}.`, cb(cid("income-self"), "Income-tax figures", S))}
      ${tile("cream", "talk", "Declared criminal cases", `<p class="mult dk">${o.cases_count || 0}</p>` + typeList(o.case_types), o.cases_count ? "Pending cases declared in the affidavit are accusations, not findings; no conviction is declared. " + esc(o.cases_text || "") + " A declaration is not a check of court records." : "No pending case and no conviction declared in the affidavit. A declaration is not a check of court records.", cb(cid("cases-pending"), "Cases declared", S))}
      ${o.education ? eduTile(o.education.category, o.education.detail, cb(o.education.claim_id, "Education", [o.education.source])) : ""}
    `;
    return inner ? T4 : `<div class="tiles" style="margin-top:14px">${T4}</div>`;
  }
  function affGlance(ac) {
    const id = "ag" + ac; AFTER.push(async () => { const el = document.getElementById(id); if (!el) return; const T = (await issuesTL())[ac] || [], NF = await newsFeed(), n = (NF.items || []).filter((x) => x.acs.includes(ac)).length;
      const work = T.filter((t) => t.kind === "work"), iss = T.filter((t) => t.kind === "issue");
      const o = AFFO()[ac]; el.innerHTML = `<li><b>Work</b> ${work.length} work thread${work.length === 1 ? "" : "s"} found in the news: ${work.map((t) => esc(t.topic.toLowerCase())).join("; ") || "none yet"}. ${iss.length} public issue${iss.length === 1 ? "" : "s"} also recorded. Each rests on dated headlines only.</li>
        <li><b>Assembly</b> ${o.own_questions ? `${fmt(o.own_questions.total)} question titles tabled in the 8th Assembly (titles only, replies not read).` : "As a minister he answers questions rather than tabling them; questions put to his departments have not been collected yet."}</li>
        <li><b>News</b> ${n} headlines name ${esc(dirBy[ac].ac)} or the MLA. Headline-level only.</li>`; });
    return `<div class="phist sumcard"><h3 style="margin:0 0 6px">At a glance</h3><ul class="plain sum" id="${id}"><li><i>Reading the news index…</i></li></ul>${prosCons(ac)}</div>`;
  }
  function affDoes(ac) {
    const o = AFFO()[ac], d = dirBy[ac], q = o && o.own_questions; if (!q) return "";
    const S0 = GM.stats || {}, t17 = (S0.to17 || {})[ac], T = [], plc = {};
    GM.items.filter((x) => x.k === "laq" && x.ac === ac).forEach((x) => (x.p || []).forEach((n) => (plc[n] = (plc[n] || 0) + 1)));
    T.push(tile("navy", "vote", "What he does", `<ul class="plain" style="margin:0;font-size:15px">${[`Elected MLA for ${esc(d.ac)} since 2022`, `Has asked ${fmt(q.total)} questions in the Assembly`, d.office ? esc(d.office) : ""].filter(Boolean).map((x) => `<li>${x}</li>`).join("")}</ul>`, "Questions are asked by him, not put to him.", cb(q.claim_id, "Questions tabled", [q.source])));
    if (t17) T.push(tile("cream", "talk", "Who he asks", `<p class="mult dk">${fmt(q.total)}</p><div class="sbar" style="background:rgba(16,40,58,.12)"><i style="width:${(100 * t17.cm) / Math.max(t17.cm + t17.other, 1)}%;background:#F28C28"></i><i style="flex:1;background:#164B3B"></i></div><div class="slegend"><span><i style="background:#F28C28"></i>Chief Minister <b>${t17.cm}</b></span><span><i style="background:#164B3B"></i>Other ministers <b>${t17.other}</b></span></div>` + colChart(Object.entries(q.by_year).map(([y, v]) => [y, v]), fmt, "#164B3B"), "Questions he has tabled by year and by the minister addressed.", cb(q.claim_id, "Questions tabled", [q.source])));
    T.push(tile("white", "chart", "What he asks about", hbars(topRows(q.topics, 6), "#164B3B"), "Grouped by keywords in each question's title; many fit none of the groups.", cb(q.claim_id, "Questions tabled", [q.source])));
    const pl = topRows(plc, 5); if (pl.length) T.push(tile("white", "flag", "Places in his questions", hbars(pl, "#F28C28"), "Villages and towns named in the text of his questions. Many questions name no place."));
    return T.join("");
  }
  function affOverview(ac) {
    const o = AFFO()[ac]; if (!o) return "";
    return `${minBanner(ac)}<div class="tiles">${affPartyRel(ac, "el")}${affTiles(ac, true)}${affDoes(ac)}${affPartyRel(ac, "rest")}</div>${affGlance(ac)}<div class="hint" style="margin-top:14px">The wealth, liability, income and case tiles come from the candidate's sworn Form 26 (ECI portal, uploaded 28 Jan 2022). Figures were read from scanned pages by an AI model and have not yet been checked by a person. ${(AFFO()[ac].own_questions) ? "Replies to his Assembly questions have not been read." : "Assembly questions and replies have not been researched for this constituency yet."}</div>${AFFO()[ac].cases_text ? `<div class="hint" style="margin-top:10px"><b>Declared cases.</b> ${esc(AFFO()[ac].cases_text)} ${cb((AFFO()[ac].rows.find((r) => r.key === "cases-pending") || {}).claim_id, "Cases declared", [AFFO()[ac].source])} <small>Accusations, not findings.</small></div>` : ""}`;
  }
  function affFinance(ac) {
    const o = AFFO()[ac]; if (!o) return null;
    const S = [o.source], R = (k) => o.rows.find((r) => r.key === k);
    const line = (k) => { const r = R(k); return `<tr><th>${esc(r.label)}</th><td>${esc(r.value)} ${cb(r.claim_id, r.label, S)} <small>(affidavit p. ${r.page})</small></td></tr>`; };
    const E = o.earlier || [], eT = E.length > 1 ? `<div class="tiles" style="margin-top:14px">${tile("saf", "coin", "Wealth across elections", `<p class="mult">${(E[E.length - 1].assets / E[0].assets).toFixed(1)}×</p>` + colChart(E.map((x) => [String(x.year), x.assets]), crore, "rgba(255,255,255,.9)"), `Total assets as summed by ADR/MyNeta (candidate and family together): ${crore(E[0].assets)} in ${E[0].year} to ${crore(E[E.length - 1].assets)} in ${E[E.length - 1].year}. Earlier years are read from ADR pages only, not from the affidavit PDFs.`, cb("", "MyNeta pages", E.map((x) => x.source)))}
      ${tile("white", "chart", "Declared liabilities across elections", E.map((x) => `<div class="b"><small>${x.year}</small> <b>${crore(x.liabilities)}</b></div>`).join(""), "As summed by ADR/MyNeta.", cb("", "MyNeta pages", E.map((x) => x.source)))}
      ${tile("cream", "talk", "Declared criminal cases across elections", E.map((x) => `<div class="b"><small>${x.year}</small> <b>${x.cases}</b></div>` + (x.cases > 0 ? typeList(x.case_detail && x.case_detail.types) : "")).join(""), "Declared accusations only, not findings. " + E.filter((x) => x.cases > 0).map((x) => x.year + ": " + caseNote(x.case_detail)).join(" "), cb("", "MyNeta pages", E.map((x) => x.source)))}</div>` : "";
    const lend = (m) => Object.entries(m).map(([n, v]) => `<tr><td>${esc(n)}</td><td>${inr(v)}</td></tr>`).join("") || `<tr><td>Nil declared</td><td></td></tr>`;
    const loanT = `<h3 style="margin:22px 0 8px">Loans and liabilities declared</h3><div class="two"><div><table class="t loans"><tr><th>Candidate's unsecured loans (companies named)</th><th>Outstanding</th></tr>${lend(o.loan_lenders.self)}</table></div><div><table class="t loans"><tr><th>Spouse's unsecured loans (companies named)</th><th>Outstanding</th></tr>${lend(o.loan_lenders.spouse)}</table></div></div><p class="sub">${cb((R("loans-self") || {}).claim_id, "Loan tables", S)} ${o.loans_ref || "Annexure E (p. 16)"}. Loans are shown as declared; nothing about the lenders is implied. Private individual lenders are not named.</p>
      <p class="sub">Immovable property declared (current market value): candidate ${inr(o.totals.immovable_self)} ${cb((R("immovable-self") || {}).claim_id, "Immovable property", S)}. Property details are not republished.</p>`;
    return `${affTiles(ac)}${eT}<h3 style="margin:22px 0 8px">Assets, income and liabilities declared</h3><table class="t">${(o.finance_keys || ["income-self", "income-spouse", "movable-self", "movable-spouse", "immovable-self", "immovable-spouse", "liab-self", "liab-spouse", "bank-loan", "loans-self", "loans-spouse", "other-liab"]).map(line).join("")}</table>
      <p class="sub">Values are as declared at 31 Mar 2021. EMI amounts are not declared in affidavits. Loans from companies are listed as declared; the affidavit gives no further detail and nothing is implied about them.</p>${loanT}`;
  }
  const TG = [];
  function tgRender(N) {
    const T = TG[N], G = T.G, X = [60, 250, 450, 650, 850, 1040], W = 1120, gap = 62, nodes = [], edges = [];
    const wrap = (s, n) => { const o = []; let c = ""; String(s).split(" ").forEach((w) => { if ((c + " " + w).trim().length > n && c) { o.push(c); c = w; } else c = (c + " " + w).trim(); }); if (c) o.push(c); return o.slice(0, 3); };
    let y = 56;
    function place(n, d, parent, path) {
      const rec = { n, d, path, y: 0, parent }; nodes.push(rec); if (parent) edges.push([parent, rec]);
      const open = T.open.has(path), all = n.kids || [], lim = T.all.has(path) ? all.length : n.cap || 4, shown = open ? all.slice(0, lim) : [], hidden = open ? all.length - shown.length : 0;
      const list = shown.map((k, i) => ({ n: k, p: path + "/" + i })); if (hidden > 0) list.push({ n: { t: "+" + hidden + " more", s: "tap to show all", k: "more", info: [], kids: [], more: path }, p: path + "/more" });
      if (!list.length) { rec.y = y; y += gap; } else { const ys = list.map((k) => place(k.n, d + 1, rec, k.p)); rec.y = (ys[0] + ys[ys.length - 1]) / 2; }
      return rec.y;
    }
    const rootY = T.roots.map((r, i) => place(r, 1, null, "r" + i)), cyM = (rootY[0] + rootY[rootY.length - 1]) / 2, H = Math.max(y + 10, 120);
    const maxD = Math.max(...nodes.map((q) => q.d));
    const col = { co: "#164B3B", pe: "#747D82", mla: "#F28C28", pub: "#3b7ea1", more: "#c9cfd2", rel: "#3b7ea1", decl: "#747D82" };
    const path = (x1, y1, x2, y2) => `<path d="M${x1} ${y1} C ${(x1 + x2) / 2} ${y1}, ${(x1 + x2) / 2} ${y2}, ${x2} ${y2}" fill="none" stroke="#b3bcc1" stroke-width="1.4"/>`;
    T.nodes = nodes;
    const heads = ["", "Declared interest", "Directors listed", "Their other companies", "Directors listed", "Their other companies"];
    const svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Network of declared interests for ${esc(T.mla)}" style="width:100%;height:auto;min-width:${Math.min(maxD, 5) * 170 + 120}px">
      ${nodes.filter((q) => q.d === 1).map((q) => path(X[0], cyM, X[1], q.y)).join("")}${edges.map(([p, c]) => path(X[p.d], p.y, X[c.d], c.y)).join("")}
      <circle cx="${X[0]}" cy="${cyM}" r="11" fill="#F28C28"/><text x="${X[0]}" y="${cyM - 18}" text-anchor="middle" font-size="12" font-weight="700" fill="#10283A">${esc(T.mla.length > 16 ? T.mla.split(" ").slice(-2).join(" ") : T.mla)}</text>
      ${nodes.map((r, qi) => { const x = X[r.d], c = r.n.col || col[r.n.k] || "#747D82", L = wrap(r.n.t, 21), more = r.n.k === "more", exp = T.open.has(r.path), can = (r.n.kids || []).length > 0; return `<g class="rgn" data-g="${N}" data-q="${qi}" style="cursor:pointer" tabindex="0" role="button" aria-label="${esc(r.n.t)}">${r.n.k === "co" || r.n.sq ? `<rect x="${x - 8}" y="${r.y - 8}" width="16" height="16" fill="${c}"/>` : `<circle cx="${x}" cy="${r.y}" r="${more ? 5 : r.n.k === "pe" ? 6 : 8}" fill="${c}"/>`}${can && !more ? `<text x="${x}" y="${r.y + 4}" text-anchor="middle" font-size="12" font-weight="700" fill="#fff" style="pointer-events:none">${exp ? "−" : "+"}</text>` : ""}${L.map((t, j) => `<text x="${x}" y="${r.y - 13 - (L.length - 1 - j) * 12}" text-anchor="middle" font-size="11" font-weight="${more ? 400 : 600}" fill="#10283A">${esc(t)}</text>`).join("")}${r.n.s ? `<text x="${x}" y="${r.y + 22}" text-anchor="middle" font-size="9.5" fill="#5b6870">${esc(wrap(r.n.s, 26)[0])}</text>` : ""}</g>`; }).join("")}
      <g font-size="10.5" font-weight="700" fill="#747D82" text-anchor="middle"><text x="${X[0]}" y="16">MLA</text>${[1, 2, 3, 4, 5].filter((d) => d <= maxD).map((d) => `<text x="${X[d]}" y="16">${heads[d]}</text>`).join("")}</g></svg>`;
    const sel = T.selPath ? nodes.find((q) => q.path === T.selPath) : null;
    const det = sel ? (() => { const n = sel.n, kind = { co: "Company", pe: "Director listed", mla: "Director listed (matches the MLA's name)", pub: "Director listed (matches a public representative's name)", more: "More entries", rel: "Relative named in a public source", decl: "Declared in the affidavit" }[n.k] || ""; const lst = (n.kids || []).map((k) => `<li>${esc(k.t)}${k.s ? ` <small>· ${esc(k.s)}</small>` : ""}</li>`).join(""); let r = sel; while (r.parent) r = r.parent; const cl = r.n.k === "decl" || r.d === 1 ? r.n : r.n; const claim = sel.d === 1 ? n.claim : G.claim_id || cl.claim, src = sel.d === 1 ? n.src : G.claim_id ? [G.source] : cl.src;
      return `<div class="sc" style="margin-top:10px"><b>${esc(n.t)}</b><p class="sub" style="margin:2px 0 6px">${esc(kind)}${n.s && n.k !== "more" ? " · " + esc(n.s) : ""}</p>${(n.info || []).length ? `<ul class="plain">${n.info.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}${lst ? `<p class="sub" style="margin:8px 0 2px"><b>${n.k === "co" ? "Directors listed" : "Companies listed"}</b> (${(n.kids || []).length}) <small>· tap the name in the graph to open or close them</small></p><ul class="plain">${lst}</ul>` : ""}${claim ? `<p class="sub">${cb(claim, n.t, src || [])} Reference and evidence</p>` : ""}<p class="sub">Name match only; being listed together is not evidence of any wrongdoing or relationship.</p></div>`; })() : `<p class="sub" style="margin-top:8px">Tap a name to open its sub-graph (directors, then their other companies) and see its details here.</p>`;
    return `<div style="overflow-x:auto">${svg}</div>${det}`;
  }
  function treeGraph(roots, mla, G, withReg) {
    const N = TG.push({ roots, mla, G, withReg, open: new Set(), all: new Set(), selPath: null }) - 1;
    return `<div class="netg"><h3 style="margin:22px 0 4px">Network of declared interests${withReg ? " and company-registry links" : ""}</h3><p class="sub" style="margin:0 0 8px">Left: what the candidate's own affidavit declares (shares, firms, spouse's holdings) and relatives named in public sources. ${withReg ? `Beyond that: directors and other companies read from ZaubaCorp pages that republish Ministry of Corporate Affairs records ${cb(G.claim_id, "Registry network", [G.source])}. ` : "No company-registry check has been done for these entries, so no directors are shown. "}<b>Tap a name with a + to open its sub-graph</b>; tap again to close it. No link between firms, and no director outside a cited record, is inferred; a person is shown as the MLA or a public representative by name match only, and being listed together as directors is not evidence of wrongdoing or of any other relationship.</p><div class="tg" data-g="${N}">${tgRender(N)}</div><div class="netleg"><span><i style="background:#164B3B"></i>Company found in the registry</span><span><i style="background:#F28C28"></i>Real estate / named like the MLA</span><span><i style="background:#C98A1B"></i>Construction</span><span><i style="background:#3b7ea1"></i>Relative or public representative</span><span><i style="background:#747D82"></i>Other declared interest or listed director</span></div></div>`;
  }
  function tgClick(g) {
    const N = +g.dataset.g, T = TG[N]; if (!T) return; const r = T.nodes[+g.dataset.q]; if (!r) return;
    if (r.n.k === "more") { T.all.add(r.n.more); T.selPath = r.n.more; } else { if ((r.n.kids || []).length) T.open.has(r.path) ? T.open.delete(r.path) : T.open.add(r.path); T.selPath = r.path; }
    g.closest(".tg").innerHTML = tgRender(N);
  }
  function affCorporate(ac) {
    const o = AFFO()[ac]; if (!o) return null;
    const S = [o.source], R = (k) => o.rows.find((r) => r.key === k), d = dirBy[ac];
    const sec = (n) => (/builder|construct|develop/i.test(n) ? "Construction" : /realt|estate|realty/i.test(n) ? "Real estate" : "");
    const E = [], seen = {};
    const push = (name, kind, who, key, val) => { const k = who + "|" + name.replace(/Estates?/i, "Estate"); if (seen[k]) { seen[k].val += val ? "; " + val : ""; return; } const e = { name, kind, sector: sec(name) || "Other", who, claim_id: (R(key) || {}).claim_id, val: val || "", page: (R(key) || {}).page }; seen[k] = e; E.push(e); };
    Object.entries(o.shares).forEach(([n, v]) => push(n, "Shares", "Candidate", "shares-self", "shares worth " + inr(v)));
    Object.entries(o.loan_lenders.self).forEach(([n, v]) => push(n, "Unsecured loan taken from this company", "Candidate", "loans-self", "loan outstanding " + inr(v)));
    Object.entries(o.loan_lenders.spouse).forEach(([n, v]) => push(n, "Unsecured loan taken from this company", "Spouse", "loans-spouse", "loan outstanding " + inr(v)));
    (o.extra_entities || []).forEach((e) => push(e.name, e.kind, e.who, e.key, e.val));
    const c = { ac_no: ac, mla: d.mla, corporate: { source: o.source, entries: E, relatives: o.relatives || [], registry: o.registry || [], hasGraph: !!o.registry_graph, graph: o.registry_graph, appointments: [] } };
    const flagged = E.filter((e) => e.sector !== "Other"), rest = E.filter((e) => e.sector === "Other");
    const card = (e, hl) => `<div class="proj${hl ? " hl" : ""}"><div>${hl ? `<span class="flag">⚑ ${esc(e.sector)}</span> ` : `<span class="chip c-none">${esc(e.sector)}</span> `}<b>${esc(e.name)}</b>${cb(e.claim_id, e.name, S)}</div><small>${esc(e.who)} · ${esc(e.kind)}${e.val ? " · " + esc(e.val) : ""}${e.page ? " · affidavit p. " + e.page : ""}</small></div>`;
    const names = [...new Set(E.map((e) => e.name))], ct = R("contracts");
    const tiles = [tile("navy", "brief", "Business interests declared", `<p class="mult">${names.length}</p>`, "Companies and firms named in the shares, loan and other-asset tables of the 2022 affidavit.", cb(((R("shares-self") || R("other-assets")) || {}).claim_id, "Declared interests", S)),
      tile("white", "shield", "Government contracts declared", `<p class="mult dk">None</p>`, "The affidavit states NIL for contracts with the Government or public companies.", cb((ct || {}).claim_id, "Contracts", S))];
    return `<div class="tiles" style="margin-bottom:18px">${tiles.join("")}</div>${netGraph(c)}
      ${flagged.length ? `<h3 style="margin:8px 0 8px">⚑ Sectors worth a closer look</h3><p class="sub" style="margin-bottom:10px">Companies whose names contain real-estate or construction words. Sector is read from the name only; the affidavit gives no more detail, and no wrongdoing or conflict is implied. A company-registry check has not been done.</p><div class="plist">${flagged.map((e) => card(e, true)).join("")}</div>` : ""}
      ${rest.length ? `<h3 style="margin:22px 0 8px">Other declared interests</h3><div class="plist">${rest.map((e) => card(e, false)).join("")}</div>` : ""}
      <h3 style="margin:22px 0 8px">Relatives and co-directors</h3><div class="plist">${(o.relatives || []).map((r) => `<div class="proj"><b>${esc(r.name)}</b> · ${esc(r.relation)}${cb(r.claim_id, r.name, r.sources)}<br><small>${esc(r.role)}. A family relationship only; no shared interest is implied.</small></div>`).join("")}</div>
      <p class="sub">${o.registry_graph ? "Co-directors were read only for the companies found in the registry check (see the registry network below); the other firms have not been checked." : "Co-directors of the companies named have not been checked: that needs company-registry data, which is not available to this project yet."}</p>
      ${(o.notes || []).map((n) => `<p class="sub">${esc(n)}</p>`).join("")}${(o.registry || []).length ? `<h3 style="margin:22px 0 8px">Company-registry check</h3><div class="plist">${o.registry.map((r) => `<div class="proj"><b>${esc(r.entity)}</b>${cb(r.claim_id, "Registry check", [r.source])}<p class="sub" style="margin:4px 0 0">${esc(r.result)}</p></div>`).join("")}</div>` : ""}${o.registry_note ? `<div class="hint" style="margin-top:12px">${esc(o.registry_note)}<br>${names.filter((n) => /pvt|ltd|resorts|holdings|builders|comforts/i.test(n)).map((n) => `<a href="${esc(regUrl(n))}" target="_blank" rel="noopener noreferrer">${esc(n)}</a>`).join(" · ")}</div>` : ""}`;
  }
  function newsPanel(ac, mode) {
    const id = "np" + ac + mode; AFTER.push(async () => { const box = document.getElementById(id); if (!box) return; const NF = await newsFeed();
      const OPP = /opposition|criticis|slam|allege|alleg|demand|protest|congress|aap\b|rgp|gfp|attack|questions|blame|corrupt|scam|fail|row\b|controvers|probe|complain/i;
      let l = (NF.items || []).filter((x) => x.acs.includes(ac)); if (mode === "opp") l = l.filter((x) => OPP.test(x.t));
      if (!l.length) { box.innerHTML = `<div class="empty">No headlines found yet${mode === "opp" ? " that mention opposition, criticism or protest" : ""}. This does not mean there are none: the news sweep has not been completed for this constituency.</div>`; return; }
      const yr = {}; l.forEach((x) => (yr[x.d.slice(0, 4)] = yr[x.d.slice(0, 4)] || []).push(x));
      box.innerHTML = `<h3 style="margin:0 0 4px">${mode === "opp" ? "Headlines that mention opposition, criticism or protest" : "Headlines naming the constituency or the MLA"} · ${l.length}</h3><p class="sub" style="margin:0 0 10px">${mode === "opp" ? "Picked by keywords in the headline, so some are not about the MLA and some relevant ones may be missed. A statement by an opponent is an allegation or opinion, not a finding. " : ""}Headlines only (title, outlet, date, link): articles are not read or summarised, and the headlines are not yet grouped into works and issues for this constituency.</p>` +
        Object.keys(yr).sort().reverse().map((y, i) => `<details class="more" ${i === 0 ? "open" : ""}><summary><b>${y}</b> · ${yr[y].length}</summary><ul class="plain">${yr[y].slice(0, 60).map((x) => `<li><a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer">${esc(x.t)}</a><small> · ${esc(x.s)} · ${esc(fdate(x.d))}</small></li>`).join("")}${yr[y].length > 60 ? `<li class="sub">Showing 60 of ${yr[y].length}; the News page has all of them.</li>` : ""}</ul></details>`).join(""); });
    return `<div class="phist" id="${id}"><p class="sub">Loading…</p></div>`;
  }
  function deptQ(ac, q) {
    q = q || (D.dept_questions || {})[ac]; if (!q) return "";
    const who = ac === 17 ? "the Chief Minister" : "his departments", me = ac === 17 ? "He" : "He";
    const yr = Object.entries(q.by_year).filter(([y]) => y !== "unknown"), top = Object.entries(q.topics), mx = Math.max(...top.map((t) => t[1]));
    return `<h3 style="margin:22px 0 8px">Questions put to ${who}</h3><p class="sub"><b>${fmt(q.total)}</b> question titles in the 8th Assembly ${cb(q.claim_id, "Questions addressed", [q.source])}. Titles only; replies not read.${ac === 19 ? " Count approximate (department match)." : ""}</p>
      <div class="tiles">${tile("navy", "talk", "Questions per year", lineChart(yr.map(([y, n]) => [y, n]), fmt, "#F28C28"), "2026 is part of a year. Year is estimated from the sitting number.", cb(q.claim_id, "Questions addressed", [q.source]))}
      ${tile("white", "chart", "What they are about", top.map(([t, n]) => `<div class="b" style="grid-template-columns:200px 1fr"><span>${esc(t)}</span><span><i style="display:block;height:10px;width:${Math.max(3, Math.round((n / mx) * 100))}%;background:#F28C28"></i> <small>${fmt(n)}</small></span></div>`).join(""), "Topic read from title keywords only; 'Other' means no keyword matched.", "")}</div>
      <h3 style="margin:18px 0 8px">Most recent question titles</h3><ul class="plain">${q.recent.map((r) => `<li>${esc(r.title)} <small>· sitting ${r.sitting}, no. ${esc(r.no)}</small></li>`).join("")}</ul>`;
  }
  function ministryTab(ac) {
    const d = dirBy[ac], pf = d.council && d.council.portfolios_text, q = (D.dept_questions || {})[ac], id = "mn" + ac;
    AFTER.push(async () => { const box = document.getElementById(id); if (!box) return; const ALL = (await issuesTL())[ac] || [], T = ALL.filter((t) => t.kind === "ministry"), SUM = ALL.filter((t) => t.kind === "msum");
      if (!T.length && !SUM.length) { box.innerHTML = `<div class="empty">No works under his portfolios have been grouped from the news yet.</div>`; return; }
      const hl = (x) => `<li><a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer">${esc(x.t)}</a><small> · ${esc(x.s)} · ${esc(fdate(x.d))}</small></li>`;
      const th = (t) => `<details class="mrow"><summary><b>${esc(t.topic.replace(/^[^:]+: /, ""))}</b> <small>· ${t.items.length}</small></summary><span class="chip">${esc(t.status)}</span><p class="sub" style="margin:6px 0">${esc(t.basis)}</p><ul class="plain">${[...t.items].reverse().map(hl).join("")}</ul></details>`;
      const groups = SUM.map((s) => ({ s, th: T.filter((t) => t.ptf === s.topic), op: ALL.filter((t) => t.kind === "critic" && t.ptf === s.topic) })), loose = T.filter((t) => !SUM.some((s) => s.topic === t.ptf));
      box.innerHTML = `<p class="sub" style="margin:18px 0 10px">Statewide works and decisions from news headlines. Open a line for details. Announcements are not completed works.</p>
        ${groups.map((g) => `<div class="phist sumcard" style="margin:0 0 16px"><h3 style="margin:0 0 4px">${esc(g.s.topic)}</h3><p style="margin:0 0 10px">${esc(g.s.basis)}</p><div class="two"><div><h4 style="margin:0 0 6px">Work reported</h4>${g.th.map(th).join("") || '<small>None grouped yet.</small>'}</div><div><h4 style="margin:0 0 6px">Opposition reported</h4>${g.op.length ? g.op.map(th).join("") : "<small>None found in the headlines checked.</small>"}</div></div><details style="margin-top:8px"><summary><small>${g.s.items.length} headlines behind the sentence</small></summary><ul class="plain">${[...g.s.items].reverse().map(hl).join("")}</ul></details></div>`).join("")}${loose.map(th).join("")}`; });
    return `<h3 style="margin:0 0 8px">Office and portfolios</h3><table class="t"><tr><th>Office</th><td>${esc(d.office || "")} ${cb("", "Assembly page", [d.source])}</td></tr>${pf ? `<tr><th>Portfolios</th><td>${esc(pf)} ${cb(d.council_claim, "Council of Ministers entry")}</td></tr>` : ""}</table>
      <div id="${id}"><div class="empty">Reading the news index…</div></div>${deptQ(ac)}
      <div class="hint" style="margin-top:14px">Replies to these questions are not included yet.</div>`;
  }
  function ownQ(q) {
    const yr = Object.entries(q.by_year), top = Object.entries(q.topics), mx = Math.max(...top.map((t) => t[1]));
    return `<h3 style="margin:22px 0 8px">Questions tabled in the 8th Assembly</h3><p class="sub"><b>${fmt(q.total)}</b> question titles ${cb(q.claim_id, "Questions tabled", [q.source])}. Titles only; replies not read. Year is the date the application was received, which can differ from the sitting.</p>
      <div class="tiles">${tile("navy", "talk", "Questions per year", lineChart(yr.map(([y, n]) => [y, n]), fmt, "#F28C28"), "2026 is part of a year.", cb(q.claim_id, "Questions tabled", [q.source]))}
      ${tile("white", "chart", "What they are about", top.map(([t, n]) => `<div class="b" style="grid-template-columns:200px 1fr"><span>${esc(t)}</span><span><i style="display:block;height:10px;width:${Math.max(3, Math.round((n / mx) * 100))}%;background:#F28C28"></i> <small>${fmt(n)}</small></span></div>`).join(""), "Topic read from title keywords only; 'Other' means no keyword matched.", "")}</div>
      <h3 style="margin:18px 0 8px">Most recent question titles</h3><ul class="plain">${q.recent.map((r) => `<li>${esc(r.title)} <small>· ${esc(fdate(r.date))}, no. ${esc(r.no)}</small></li>`).join("")}</ul>`;
  }
  function affLegislative(ac) {
    const d = dirBy[ac], o = AFFO()[ac]; const pf = d.council && d.council.portfolios_text, q = o.dept_questions;
    const qs = "";
    return `<h3 style="margin:0 0 8px">Office and portfolios</h3><table class="t"><tr><th>Office</th><td>${esc(d.office || "")} ${cb("", "Assembly page", [d.source])}</td></tr>${pf ? `<tr><th>Portfolios</th><td>${esc(pf)} ${cb(d.council_claim, "Council of Ministers entry")}</td></tr>` : ""}</table>${o.own_questions ? ownQ(o.own_questions) : ""}${GM.items.some((x) => x.k === "laq" && x.ac === ac) ? askSummary(ac) + questionBrowser(ac) + repMap(ac, { title: "Where his questions point", kinds: ["laq", "answer"], on: ["laq", "answer"], tag: "q" }) : ""}
      <div class="hint" style="margin-top:14px">${q ? "As a minister he tables no questions of his own: the questions put to his departments and his work in office are on the Ministry tab. " : ""}${q ? "His Assembly member page lists no committee membership." : "Committee memberships have not been researched."}${o.own_questions ? "" : (o.questions_note ? " " + esc(o.questions_note) : " His own questions have not been collected.")}</div>`;
  }
  function affPartyRel(ac, part) {
    const o = AFFO()[ac]; if (!o) return "";
    const fd = (x) => (x.length === 10 ? new Date(x).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : x.length === 7 ? new Date(x + "-01").toLocaleDateString("en-GB", { month: "short", year: "numeric" }) : x);
    const h = o.party_history, sw = h && h.changed ? h.events.filter((e, i) => i > 0 && e.party !== h.events[i - 1].party).length : 0, rel = o.relatives || [], R = o.result;
    const elT = R ? tile("navy", "vote", "2022 election", `<p class="big2">${fmt(R.margin)}<small> vote margin</small></p>` + stackedBar(R.candidates.filter((c) => c.party !== "NOTA").slice(0, 4).map((c, i) => ({ l: c.name + " (" + c.party + ")", v: c.votes, c: ["#F28C28", "#9aa7ad", "#5b8aa6", "#cdbf9d"][i] }))), `Winner ${esc(R.candidates[0].name)}: ${fmt(R.candidates[0].votes)} votes (${R.candidates[0].pct}%). Electors ${fmt(R.electors)}.`, cb(R.margin_claim, "Victory margin", [R.source])) : "";
    const restT = `${sw ? tile("cream wide", "talk", "Party changes", `<p class="mult dk">${sw}<small> time${sw > 1 ? "s" : ""}</small></p><ol class="tl h">${h.events.map((e) => `<li><i style="background:${PCOL2[e.party] || "#747D82"}"></i><div><b>${esc(fd(e.date))}</b> <span class="chip c-none">${esc(e.party)}</span>${cb(e.claim_id, "Party history", e.sources)}<p>${esc(e.event)}</p></div></li>`).join("")}</ol>`, esc(h.note || ""), "") : ""}
      ${rel.length ? tile("cream", "talk", "Relatives in politics", `<p class="mult dk">${rel.length}</p><div class="plist">${rel.map((r) => `<div class="proj"><b>${esc(r.name)}</b> · ${esc(r.relation)}${cb(r.claim_id, r.name, r.sources)}<br><small>${esc(r.role)}</small></div>`).join("")}</div>`, "Relationships stated in a public reference; no shared interest is implied.", "") : ""}`;
    return part === "el" ? elT : part === "rest" ? restT : `<div class="tiles" style="margin-top:14px">${elT}${restT}</div>`;
  }
  const allProjects = () => D.constituencies.flatMap((c) => c.projects || []);
  pages.rep = (ac, tab) => {
    ac = +ac; const d = dirBy[ac]; if (!d) return notFound();
    const p = PROFILED[ac], par = partyOf(ac), ini = strip(d.mla).split(" ").map((w) => w[0]).slice(0, 2).join("");
    const myEv = D.events.filter((e) => e.ac_no === ac), lg = LEG[ac];
    const tabs = [["overview", "Overview"], ["development", "Development"], ["legislative", "Legislative"], ...((D.dept_questions || {})[ac] ? [["ministry", "Ministry"]] : []), ["finances", "Finances"], ["corporate", "Corporate"], ["issues", "Issues"], ["criticism", "Opposition"], ["evidence", "Evidence"]];
    tab = tab || "overview";
    const nr = (t) => empty("Not yet researched", `${esc(t)} for ${esc(d.ac)} has not been researched. Absence of records here is not evidence that nothing exists.`);
    let body = "";
    if (tab === "overview") {
      body = p ? (() => { TC = []; const rest = overview(p, d, myEv); doesPanel(ac, p, d); const ORD = ["2022 election", "Declared wealth", "Income in tax", "Declared criminal", "Attendance", "Party changes", "Relatives in politics", "What he does", "Who he asks", "Questions in the", "In the Assembly", "What he asks about", "Places in his", "Projects in the news"], rk = (h) => { const m = (h.match(/<h4[^>]*>([^<]*)/) || [])[1] || ""; const i = ORD.findIndex((o) => m.includes(o)); return i < 0 ? 50 : i; }; const tiles = TC.filter(Boolean).sort((x, y) => rk(x) - rk(y)); TC = null; return minBanner(ac) + `<div class="tiles">${tiles.join("")}</div>` + summaryCard(p, d) + rest; })()
      : AFFO()[ac] ? affOverview(ac) : `<div class="two"><div><table class="t"><tr><th>MLA</th><td>${esc(d.mla)} ${cb(d.mla_claim, "MLA")}</td></tr><tr><th>Constituency</th><td>${d.ac_no} · ${esc(d.ac)}</td></tr><tr><th>Party</th><td>${par ? esc(par) + cb(councilClaim(d), "Council entry") : "<i>not yet researched</i>"}</td></tr>
        <tr><th>2022 victory margin</th><td>${fmt(d.won)} votes ${cb(d.mla_claim.replace("-mla", "-margin"), "Victory margin")} ${chip("Single-source reported")}<div class="alt-box" style="border-color:#c9bfa8;background:#faf6ec;color:#4c5a63">Stated on the Assembly member page; ECI results not yet cross-checked for this constituency.</div></td></tr>
        ${d.office ? `<tr><th>Office (Assembly page)</th><td>${esc(d.office)} ${cb("", "Assembly page", [d.source])}</td></tr>` : ""}${myEv.length ? myEv.map((e) => `<tr><th>${fdate(e.date)}</th><td>${esc(e.text)}</td></tr>`).join("") : ""}${d.council ? `<tr><th>Portfolios</th><td>${esc(d.council.portfolios_text)} ${cb(councilClaim(d), "Council of Ministers")}</td></tr>` : ""}</table></div>
        <div>${AFFO()[ac] ? "" : empty("Summary profile", "This constituency has an Assembly-record summary only. Election results, affidavits, legislative and corporate research have not started.")}</div></div>`;
    } else if (tab === "development") body = devNews(ac) + ((!p && AFFO()[ac]) ? newsPanel(ac, "all") : "") + devQuestions(ac) + (projList(p ? p.projects : []) ? `<h3 style="margin:22px 0 8px">Projects</h3>` + projList(p ? p.projects : []) : "") + (p ? repMap(ac, { title: "Works, issues and questions on the map", kinds: ["work", "issue", "answer", "laq"], on: ["work", "issue", "answer", "laq"], tag: "d" }) : "");
    else if (tab === "ministry" && (D.dept_questions || {})[ac]) body = ministryTab(ac);
    else if (tab === "legislative" && !p && AFFO()[ac]) body = affLegislative(ac);
    else if (tab === "legislative") body = ac === 17 ? `${p.committees.length ? `<h3 style="margin:24px 0 8px">Committee memberships</h3><table class="t">${p.committees.map((m) => `<tr><th>${esc(m.role)}</th><td>${esc(m.committee)} ${cb(m.claim_id, "Committee")}</td></tr>`).join("")}</table>` : ""}` : lg ? `<div class="stats"><div class="stat"><b>${fmt(lg.total)}</b><span>Questions tabled</span></div><div class="stat"><b>${lg.starred}</b><span>Starred</span></div><div class="stat"><b>${lg.unstarred}</b><span>Unstarred</span></div><div class="stat"><b>${p ? p.committees.length : "—"}</b><span>Committee entries</span></div></div>
      ${D.prs[ac] ? `<div class="hint" style="margin-bottom:16px"><b>Independent cross-check (PRS MLA Track, ${esc(D.prs[ac].window)}):</b> attendance ${esc(D.prs[ac].attendance)} ${cb(D.prs[ac].claims.attendance, "PRS attendance", [D.prs[ac].source])}; questions ${D.prs[ac].questions} ${cb(D.prs[ac].claims.questions, "PRS questions")}. The two counts differ because of cut-off dates and counting rules; both are shown rather than reconciled.</div>` : ""}
      ${askSummary(ac)}${questionBrowser(ac)}${repMap(ac, { title: "Where his questions point", kinds: ["laq", "answer"], on: ["laq", "answer"], tag: "q" })}<div class="two" style="margin-top:22px"><div class="card"><h3>Questions per year ${cb(lg.claims.total, "Questions tabled (archive search)", [lg.source])}</h3>${stackBars(Object.keys(lg.by_year), [{ l: "Questions by year submitted", c: "#F28C28", data: lg.by_year }])}</div><div><h3 style="margin-bottom:8px">Recent questions</h3>${lg.recent.map((r) => `<div style="padding:10px 0;border-bottom:1px solid var(--line)"><b>${r.starred ? "★ " : ""}${esc(r.title)}</b><br><small style="color:#747D82">No. ${esc(r.no)} · submitted ${esc(r.submitted)} · ${esc(r.text.slice(0, 160))}…</small></div>`).join("")}<p class="sub" style="margin-top:10px">Government answers are published as PDFs in the Assembly's archive; a sample is summarised above. ${cb(lg.claims.total, "Archive search", [lg.source])}</p></div></div>` : (p ? empty("Question harvest pending", "Legislative question records for this MLA are still being collected; nothing is shown until they are verified.") + (p.committees.length ? `<h3 style="margin:24px 0 8px">Committee memberships</h3><table class="t">${p.committees.map((m) => `<tr><th>${esc(m.role)}</th><td>${esc(m.committee)} ${cb(m.claim_id, "Committee")}</td></tr>`).join("")}</table>` : "") : nr("Legislative records"));
    else if (tab === "finances") body = p ? finances(p) + finDetail(p) : (affFinance(ac) || nr("Election affidavits"));
    else if (tab === "corporate") body = (p && p.corporate ? corpBlock(p) : (affCorporate(ac) || nr("Corporate (MCA) records")));
    else if (tab === "criticism") body = criticismTab(ac);
    else if (tab === "issues") body = issueTimeline(ac) + corpIssueCard(ac) + xPanel(ac) + (issueList(p && p.issues) ? `<h3 style="margin:26px 0 8px">Issues recorded with references</h3>` + issueList(p && p.issues) : "");
    else body = `<div id="evlist">Loading claims…</div>`;
    return `<div class="pagehead dark"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › <a href="#/reps">Representatives</a> › ${esc(d.ac)}</div>
      <div class="profhead">${mlaPhoto(d.ac_no, ini)}<div><h1>${esc(d.mla)}</h1><p style="margin:6px 0 10px"><a href="#/reps" title="Open the directory of all representatives">Directory</a> · ${esc(d.ac)} (AC ${d.ac_no})${p ? " · " + esc(p.taluka) + " taluka · " + esc(p.district) : ""}</p>
        ${par ? `<span class="pill">${partySym(par, 18)}${esc(Object.keys(ABB).find((k) => ABB[k] === par) || par)}</span> ` : `<span class="pill" style="background:rgba(255,255,255,.12);color:#c9d5db">Party not yet researched</span> `}${roleOf(d) ? `<span class="pill" style="background:rgba(255,255,255,.14);color:#fff">${roleOf(d)}</span>` : ""}
        <p style="margin:14px 0 0;font-size:14px;color:#c9d5db">2022 victory margin <b style="color:#fff;font:600 26px var(--serif);margin:0 6px">${fmt(marginOf(d))}</b> votes</p></div></div></div></div>
      <section class="s"><div class="wrap"><div class="tabs">${tabs.map(([k, l]) => `<button class="${k === tab ? "on" : ""}" data-tab="${k}">${l}</button>`).join("")}</div>${body}</div></section>`;
  };
  async function bindRep(ac) {
    document.querySelectorAll(".tabs button").forEach((b) => (b.onclick = () => (location.hash = `#/rep/${ac}/${b.dataset.tab}`)));
    const el = $("#evlist"); if (!el) return;
    try { const cl = (await allClaims()).filter((c) => c.entity_id === "AC" + pad(ac));
      el.innerHTML = `<p class="sub">${cl.length} claims on record for this constituency · <a href="api/export/${ac}.csv">Download evidence CSV</a> · <a href="api/export/${ac}.json" target="_blank">JSON</a></p><table class="t loans"><tr><th>Claim</th><th>Value</th><th>Status</th><th></th></tr>${cl.map((c) => `<tr><td>${esc(c.attribute_name)}</td><td>${esc(String(c.original_value).slice(0, 70))}</td><td>${chipFull(c.verification_status)}</td><td>${openBtn(c.claim_id, c.attribute_name)}</td></tr>`).join("")}</table>
      ${!PROFILED[ac] && AFFO()[ac] ? `<h3 style="margin:26px 0 8px">Research completeness</h3><div class="bars">${(AFFO()[ac].completeness || [["Election result (ECI)", "Researched", "2022 result and margin from the ECI detailed results."], ["Affidavit 2022 (assets, income, liabilities, cases)", "Researched", "AI-read from scanned pages, page-referenced, not yet checked by a person."], ["Party history and relatives", "Researched", "From Wikipedia and the ADR/MyNeta winners list."], ["News headlines and issues timeline", "Researched", "Headline-level only; 14 threads."], ["Assembly questions and replies", "Not yet researched", "Questions put to his departments have not been collected."], ["Projects with sources and map", "Not yet researched", "No project has been documented with a source and a place."], ["Company registry check", "Not yet researched", "ZaubaCorp refused automated access; the MCA portal is not used."], ["Earlier affidavits (2017, 2012)", "Partially researched", "Totals read from ADR/MyNeta pages only."]]).map(([s, st, n]) => `<div class="b" style="grid-template-columns:230px 1fr"><span>${esc(s)}</span><span><span class="chip ${st === "Researched" ? "c-prim" : st.startsWith("Partially") ? "c-single" : "c-none"}">${esc(st)}</span> <small style="color:#747D82">${esc(n)}</small></span></div>`).join("")}</div>` : ""}
      ${PROFILED[ac] ? `<h3 style="margin:26px 0 8px">Research completeness</h3><div class="bars">${D.completeness.map(([s, st, n]) => `<div class="b" style="grid-template-columns:230px 1fr"><span>${esc(s)}</span><span><span class="chip ${st === "Researched" ? "c-prim" : st.startsWith("Partially") ? "c-single" : "c-none"}">${esc(st)}</span> <small style="color:#747D82">${esc(n)}</small></span></div>`).join("")}</div>` : ""}`;
    } catch (e) { el.innerHTML = empty("API not reachable", "Start the server: <code>python -m uvicorn backend.app:app --port 8765</code>"); }
  }

  pages.reps = () => `<div class="pagehead"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › Representatives</div><h1>Representatives</h1><p>All ${DIR.length} shown MLAs, side by side. This is a reference table, not a ranking: columns are raw records with their coverage, and no composite score is computed.</p></div></div>
    <section class="s"><div class="wrap"><div class="filters"><input id="rq" placeholder="Filter by name, constituency, party" style="min-width:280px"></div><div class="card" style="padding:6px 18px;overflow:auto"><table class="t cols" id="rt"></table></div>
    </div></section>`;
  function bindReps() {
    let key = "ac", dir = 1, q = "";
    const rows = DIR.map((d) => ({ d, par: partyOf(d.ac_no), role: roleOf(d), margin: marginOf(d), q: legAll()[d.ac_no] ? legAll()[d.ac_no].total : null }));
    const val = { ac: (r) => r.d.ac_no, mla: (r) => r.d.ac, party: (r) => r.par || "zz", role: (r) => r.role || "zz", margin: (r) => r.margin, q: (r) => (r.q == null ? -1 : r.q) };
    const draw = () => { const l = rows.filter((r) => !q || [r.d.ac, r.d.mla, r.par || ""].join(" ").toLowerCase().includes(q)).sort((a, b) => (val[key](a) > val[key](b) ? 1 : -1) * dir);
      $("#rt").innerHTML = `<tr><th data-k="ac">AC</th><th data-k="mla">Constituency · MLA</th><th data-k="party">Party</th><th data-k="role">Office</th><th data-k="margin">2022 margin</th><th data-k="q">Questions</th><th></th></tr>` +
        l.map((r) => `<tr><td>${r.d.ac_no}</td><td><div class="who">${thumb(r.d.ac_no, 34)}<span><a href="#/rep/${r.d.ac_no}"><b>${esc(r.d.ac)}</b></a><br><small style="color:#747D82">${esc(r.d.mla)}</small></span></div></td><td>${r.par ? `<i class="dot" style="display:inline-block;background:${PCOL[r.par] || "#999"}"></i> ${esc(r.par)}` : `<small style="color:#747D82">not yet researched</small>`}</td><td>${esc(r.role || "—")}</td><td>${fmt(r.margin)}</td><td>${r.q == null ? `<small style="color:#747D82">not collected</small>` : fmt(r.q)}</td><td>${PROFILED[r.d.ac_no] ? `<span class="chip c-prim">full profile</span>` : ""}</td></tr>`).join("");
      $("#rt").querySelectorAll("th[data-k]").forEach((t) => (t.onclick = () => { dir = key === t.dataset.k ? -dir : 1; key = t.dataset.k; draw(); })); };
    $("#rq").oninput = (e) => { q = e.target.value.toLowerCase(); draw(); }; draw();
  }

  pages.legislature = () => {
    const rows = Object.keys(legAll()).map((k) => ({ ac: +k, d: dirBy[k], l: legAll()[k] })).filter((r) => r.l.total).sort((x, y) => y.l.total - x.l.total);
    const best = legYears().length ? Object.entries(Object.fromEntries(legYears().map((y) => [y, Object.values(legAll()).reduce((s, l) => s + ((l.by_year || {})[y] || 0), 0)]))).sort((x, y) => y[1] - x[1])[0] : null;
    return `<div class="pagehead"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › Legislature</div><h1>Legislative activity</h1><p>Questions tabled in the 8th Goa Assembly by the MLAs researched so far, and who holds office.</p></div></div>
    <section class="s"><div class="wrap"><div class="ins">
      ${insCard(legTotal() ? fmt(legTotal()) : "—", `questions tabled by ${nLeg()} researched MLAs${best ? `; busiest year ${best[0]} (${best[1]})` : ""}.`, cb("", "Assembly question archive", Object.values(legAll()).map((l) => l.source)))}
      ${insCard(String(D.council.length), "members in the Council of Ministers, including the Chief Minister.", cb("CLM-GOA-council", "Council of Ministers", ["SRC-GLA-COM"]))}
      ${insCard(String(D.events.length), "dated changes in offices held on record (Speaker, ministers, and similar).", cb("", "Office records (Assembly member pages)", evSrcs()))}</div>
    <div class="tiles" style="margin-bottom:20px">
      ${tile("navy", "talk", "Questions in the 8th Assembly", `<p class="mult">${fmt((GM.stats || {}).total_all || 0)}</p>`, "Question titles collected from the Assembly's public archive, all members.", cb("", "Assembly question archive", Object.values(legAll()).map((l) => l.source)))}
      ${tile("cream", "vote", "Put to the Chief Minister", `<p class="mult dk">${fmt(((GM.stats || {}).to_cm || {}).total || 0)}</p>` + colChart(Object.entries(((GM.stats || {}).to_cm || {}).by_year || {}).filter(([y]) => y !== "undefined"), fmt, "#164B3B"), "Questions addressed to Dr Pramod Sawant as a minister, by year.")}
      ${tile("white", "chart", "What the Assembly asks about", hbars(topRows((GM.stats || {}).all_topics, 7), "#F28C28"), "Grouped by keywords in each question's title.")}
      </div>
    <h3 style="margin:6px 0 10px">Where questions and works point</h3>${mapPanel("maplg", { kinds: ["laq", "assembly", "work", "answer"], on: ["laq", "assembly"], zoom: 10 })}
    <div class="two" style="margin-top:22px"><div class="card"><h3>Questions by year</h3>${legYears().length ? stackBars(legYears(), legSeries()) : empty("Collection in progress", "Nothing is shown until records are gathered.")}</div>
      <div class="card"><h3>Who asked how much</h3><table class="t">${rows.map((r) => `<tr><th><a href="#/rep/${r.ac}">${esc(strip(r.d.mla))}</a><br><small style="font-weight:400">${esc(r.d.ac)}</small></th><td><b>${fmt(r.l.total)}</b> <small>(${r.l.starred} starred)</small></td></tr>`).join("")}<tr><th>${esc(strip(dirBy[17].mla))}<br><small style="font-weight:400">Chief Minister</small></th><td><small>answers questions rather than asking them</small></td></tr></table></div></div>
    <details class="more"><summary>Show the Council of Ministers</summary><table class="t">${D.council.map((m) => `<tr><th style="width:42%">${esc(strip(m.name))}<br><small style="font-weight:400">${esc(m.ac)} · ${esc(ABB[m.party] || m.party)}</small></th><td><small>${esc(m.portfolios_text)}</small></td></tr>`).join("")}</table></details>
    <details class="more"><summary>Show offices held, 8th Assembly</summary><div class="timeline" style="padding:10px 0">${D.events.map((e) => `<div class="tl"><div class="d">${fdate(e.date)}</div><div class="bar"></div><b>${esc(strip(e.who))}</b><span>${esc(e.text)}</span></div>`).join("")}</div></details></div></section>`;
  };

  const stub = (title, intro, body) => `<div class="pagehead"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › ${esc(title)}</div><h1>${esc(title)}</h1><p>${intro}</p></div></div><section class="s"><div class="wrap">${body}</div></section>`;
  const tabbed = (id, tabs) => { AFTER.push(() => { const root = document.getElementById(id); if (!root) return; const bs = root.querySelectorAll(".dtb button"), ps = root.querySelectorAll(".dtp"); bs.forEach((b, i) => (b.onclick = () => { bs.forEach((x, j) => x.classList.toggle("on", i === j)); ps.forEach((p, j) => (p.hidden = i !== j)); })); });
    return `<div id="${id}"><div class="dtb">${tabs.map((t, i) => `<button class="${i ? "" : "on"}">${t[0]}</button>`).join("")}</div>${tabs.map((t, i) => `<div class="dtp"${i ? " hidden" : ""}>${t[1]}</div>`).join("")}</div>`; };
  pages.development = () => stub("Development tracker", "Projects and the map, each with a source. An announcement is not a completion.", `
    <div class="ins">${insCard(String(allProjects().length), "projects (single news reports each).", "")}${insCard(String(allProjects().filter((x) => /inaugurated|Completed/i.test(x.status)).length), "reported inaugurated or completed.", "")}${insCard("0", "verified project photographs; none is shown unless it genuinely shows the project.", "")}</div>
    ${tabbed("devtabs", [["Map", mapPanel("mapdev", { kinds: ["work", "laq", "assembly"], on: ["work", "laq"], zoom: 10 }) + `<p class="sub" style="margin-top:8px">Place names and coordinates: OpenStreetMap contributors.</p>`], ["Projects", devNews(0, true) + D.constituencies.map((c) => `<h4 style="margin:14px 0 6px">${esc(c.name)}</h4>${projList(c.projects)}`).join("")]])}
    <details class="more"><summary>How a project gets published</summary><table class="t"><tr><th style="width:36px">1</th><td>Reference collected (work order, tender, department release or credible report)</td></tr><tr><th>2</th><td>MLA's role classified: initiated, proposed, facilitated, supported, or government-implemented</td></tr><tr><th>3</th><td>Status backed by a dated document</td></tr><tr><th>4</th><td>Photograph checked: original publication, name, location, date, reverse-image check</td></tr></table><p>Being present at an inauguration is not ownership: each project records the MLA's <i>documented</i> involvement separately.</p></details>`);
  function problemsBody() {
    AFTER.push(async () => { const box = document.getElementById("probs"); if (!box) return; const T = await issuesTL(); const hl = (x) => `<li><a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer">${esc(x.t)}</a><small> · ${esc(x.s)} · ${esc(fdate(x.d))}</small></li>`;
      const all = []; Object.entries(T).forEach(([ac, l]) => l.forEach((t) => { if (t.kind === "issue" || t.kind === "critic") all.push({ ac: +ac, t }); }));
      let f = "", k = ""; const sel = box.querySelector("[data-pc]"), kd = box.querySelector("[data-pk]"), out = box.querySelector(".pout");
      sel.innerHTML = `<option value="">All constituencies</option>` + [...new Set(all.map((x) => x.ac))].map((a) => `<option value="${a}">${esc((dirBy[a] || {}).ac)}</option>`).join("");
      const draw = () => { const m = all.filter((x) => (!f || x.ac === +f) && (!k || (k === "open" ? x.t.kind === "issue" && /open$/i.test(x.t.status) : k === "crit" ? x.t.kind === "critic" : x.t.kind === "issue" && !/open$/i.test(x.t.status)))).sort((p, q) => (q.t.items[q.t.items.length - 1] || {}).d > (p.t.items[p.t.items.length - 1] || {}).d ? 1 : -1);
        box.querySelector(".pc").textContent = m.length + " threads"; out.innerHTML = m.map((x) => `<div class="proj"><b>${esc(x.t.topic)}</b> <span class="chip">${esc((dirBy[x.ac] || {}).ac)}</span> <span class="chip">${esc(x.t.status)}</span><br><small>${esc(x.t.basis)}</small><details class="more" style="margin-top:4px"><summary>Headlines (${x.t.items.length})</summary><ul class="plain">${x.t.items.slice().reverse().map(hl).join("")}</ul></details></div>`).join("") || `<p class="sub">Nothing matches.</p>`; };
      sel.onchange = () => { f = sel.value; draw(); }; kd.onchange = () => { k = kd.value; draw(); }; draw(); });
    return `<div id="probs"><div class="lfilters"><select data-pc></select><select data-pk><option value="">All kinds</option><option value="open">Still reported open</option><option value="prog">Other issue threads</option><option value="crit">Criticism and opposition</option></select><span class="pc sub"></span></div><div class="pout plist"></div></div>`;
  }
  pages.problems = () => stub("Problems", "Problems people and the press report in researched constituencies, from dated news headlines. These are reports and allegations, not findings; a missing later headline does not mean a problem is solved or unresolved.", `
    ${mapPanel("mapprob", { kinds: ["issue", "work", "answer", "laq", "assembly"], on: ["issue"], zoom: 10 })}<div style="height:18px"></div>${problemsBody()}
    <details class="more"><summary>About this page</summary><p>Each thread groups headlines on one topic. Status is what the latest headline found says and when. Headlines only; articles are not summarised, and opposition statements are opinions or allegations.</p></details>`);
  pages.map = () => { location.replace("#/development"); return ""; };
  pages.issues = () => stub("Constituency issues", "Public issues as described in news reports, with the MLA's response where one was reported.", `
    <div class="ins">${insCard(String(allIssues().length), "issues documented with sources in 3 fully profiled constituencies, each from a single news report.", "")}<div class="card ins-link"><b>More:</b> news-headline issue threads for every researched constituency are on the <a href="#/problems">Problems page</a>, and works on the <a href="#/development">Development page</a>.</div>${insCard(String(new Set(allIssues().map((x) => x.theme)).size), "themes: " + [...new Set(allIssues().map((x) => x.theme))].join(", ") + ".", "")}</div>
    ${D.constituencies.map((c) => `<h3 style="margin:22px 0 10px">${esc(c.name)}</h3>${issueList(c.issues) || ""}`).join("")}
    `);
  pages.corporate = () => stub("Corporate interests", "Firms, companies and shareholdings that the researched MLAs declared in their 2022 election affidavits. Company-registry (MCA) data is not included.", `
    <div class="ins">${insCard(String(D.constituencies.reduce((s, c) => s + ((c.corporate || { entries: [] }).entries.length), 0) + Object.values(AFFO()).reduce((s, o) => s + new Set([...Object.keys(o.shares), ...Object.keys(o.loan_lenders.self), ...Object.keys(o.loan_lenders.spouse), ...(o.extra_entities || []).map((e) => e.name)]).size, 0)), "declared business interests across the researched MLAs.", "")}${insCard("0", "government contracts declared by any of them.", "")}</div>
    ${D.constituencies.map((c) => `<h3 style="margin:22px 0 10px">${esc(c.name)} · ${esc(strip(c.mla))}</h3>${corpBlock(c)}`).join("")}${Object.keys(AFFO()).map((ac) => `<h3 style="margin:22px 0 10px">${esc(dirBy[ac].ac)} · ${esc(strip(dirBy[ac].mla))}</h3>${affCorporate(+ac)}`).join("")}`);
  let NF_P = null; const newsFeed = () => (NF_P = NF_P || fetch("newsfeed.json?v=162").then((r) => r.json()).catch(() => ({ items: [], n: 0 })));
  function newsIndex() {
    AFTER.push(async () => { const box = document.getElementById("nfx"); if (!box) return; const F = await newsFeed(), it = F.items, inp = box.querySelector("input"), ac = box.querySelector("[data-ac]"), yr = box.querySelector("[data-yr]"), list = box.querySelector(".nlist"), cnt = box.querySelector(".ncount"), more = box.querySelector("button.more"); let shown = 50; const cnts = {}; it.forEach((x) => x.acs.forEach((c) => (cnts[c] = (cnts[c] || 0) + 1))); ac.innerHTML = `<option value="">All constituencies</option>` + Object.keys(cnts).map(Number).sort((p, q) => cnts[q] - cnts[p]).map((c) => `<option value="${c}">${esc((dirBy[c] || {}).ac || c)} (${cnts[c]})</option>`).join("");
      const draw = () => { const t = inp.value.toLowerCase(), m = it.filter((x) => (!ac.value || x.acs.includes(+ac.value)) && (!yr.value || x.d.startsWith(yr.value)) && (!t || (x.t + " " + x.s).toLowerCase().includes(t))); cnt.textContent = m.length + " of " + it.length + " headlines";
        list.innerHTML = m.slice(0, shown).map((x) => `<div class="proj"><a href="${esc(x.u)}" target="_blank" rel="noopener noreferrer"><b>${esc(x.t)}</b></a><br><small>${esc(x.s)} · ${esc(fdate(x.d))} · ${x.acs.map((a) => esc((dirBy[a] || {}).ac || a)).join(", ")}</small></div>`).join(""); more.style.display = m.length > shown ? "" : "none"; };
      inp.oninput = ac.onchange = yr.onchange = () => { shown = 50; draw(); }; more.onclick = () => { shown += 100; draw(); }; draw(); });
    return `<div class="phist" id="nfx"><h3 style="margin:0 0 4px">Headline index</h3><p class="sub" style="margin:0 0 10px">News whose headline or search snippet names an MLA or constituency, collected from public news-search feeds. Headlines and links only: these are not verified claims and the articles are not summarised. <span class="ncount"></span></p>
      <div class="lfilters"><input type="search" placeholder="Search headlines or outlets…" style="flex:1;min-width:180px;padding:8px 10px;border:1px solid var(--line);border-radius:8px"><select data-ac><option value="">All constituencies</option><option value="3">Bicholim</option><option value="16">Maem</option><option value="17">Sanquelim</option></select><select data-yr><option value="">All years</option>${[2026, 2025, 2024, 2023, 2022].map((y) => `<option>${y}</option>`).join("")}</select></div><div class="nlist plist"></div><button class="btn ghost sm more" style="margin-top:8px">Show more</button></div>`;
  }
  pages.news = () => {
    const tag = {}; D.constituencies.forEach((c) => [...(c.projects || []).map((x) => x.src), ...(c.issues || []).map((x) => x.src)].forEach((s) => ((tag[s] = tag[s] || new Set()).add(c.name)))); 
    const items = Object.entries(S).map(([id, s]) => ({ ...s, source_id: id })).filter((s) => s.category === "Credible media").sort((x, y) => (y.published || "").localeCompare(x.published || ""));
    return stub("News archive", "Headlines, publishers and original links only. Articles are archived for verification but never republished.", `
    <div class="ins">${insCard(String(items.length), "news reports cited as references for the projects and issues listed on the profiled constituencies. The searchable headline index below is larger and covers all constituencies.", "")}</div>
    ${xPanel()}${newsIndex()}<h3 style="margin:26px 0 8px">References used for projects and issues</h3>
    <div class="plist">${items.map((s) => `<div class="proj"><div><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer"><b>${esc(s.title)}</b></a><br><small>${esc(s.publisher)} · ${esc(fdate(s.published))}${tag[s.source_id] ? " · " + [...tag[s.source_id]].map(esc).join(", ") : ""}</small></div></div>`).join("")}</div>
    `);
  };

  pages.terms = () => `<div class="pagehead"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › Terms and disclaimer</div><h1>Terms, disclaimer and right of reply</h1><p>Last updated 22 December 2026. Please read this before relying on anything on this site.</p></div></div>
    <section class="s"><div class="wrap" style="max-width:820px"><div class="card" style="padding:22px 26px;line-height:1.6">
    <h3>1. What this site is</h3><p>GoaNeeti is an independent, volunteer-run, non-commercial public-interest project that compiles publicly available records about the elected members of the Goa Legislative Assembly (2022–27). It is not an official, government, party or candidate website, and it does not support or oppose any party or person. Nothing here is an appeal to vote for or against anyone.</p>
    <h3>2. No warranty, no responsibility</h3><p><b>The information may be incomplete, out of date or wrong.</b> It is provided "as is" and "as available", for general information only, without warranty of any kind, express or implied, including accuracy, completeness, timeliness or fitness for any purpose. It is not legal, financial, electoral or professional advice. To the fullest extent permitted by law, the maintainers and contributors accept no responsibility or liability for any loss, damage, cost or consequence arising from your use of, or reliance on, this site or anything linked from it. Nothing in this notice excludes or limits any liability that cannot lawfully be excluded or limited.</p>
    <h3>3. Check the original</h3><p>Every figure links to the public document or report (its reference) it was taken from, with the page or excerpt where possible. <b>Always check the original reference before you rely on, quote, republish or act on anything here.</b> A reference's status label (for example "Single-source reported") describes how well a figure is documented; it is not a judgement about any person.</p>
    <h3>4. Allegations are not findings</h3><p>A pending case or FIR declared in an affidavit, a news headline, an opponent's statement, a company directorship, or a matching name is <b>not</b> evidence that anyone did anything wrong, and is not a finding of guilt. Every person is presumed innocent unless and until a court of law decides otherwise. Where a case is shown, the site shows only what the sworn affidavit itself states (court, sections, stage), and a later outcome may not be shown. A "name match" in a company registry does not establish that two people are the same or related.</p>
    <h3>5. Figures read by AI, and news</h3><p>Figures taken from scanned affidavits were read from page images by an AI model. They are labelled as such, have not been checked by a person unless stated, and may contain errors. News items are headlines as published by the outlet, grouped by topic; the articles are not summarised or verified, and an announcement is not a completion. Whether a project is the credit or responsibility of any individual is not established by a headline.</p>
    <h3>6. Privacy</h3><p>The site does not republish home addresses, phone numbers, e-mail addresses, bank or account numbers, tax or identity numbers, or vehicle registrations, and it does not name minors. Private spouses, relatives and individual lenders are not named; relatives are named only where they themselves hold public office. If you believe something private has been published, tell us (section 7) and we will remove it.</p>
    <h3>7. Corrections, right of reply and removal</h3><p>If you find an error, if you are named and wish to respond, or if you ask for removal of private information, please <a href="https://github.com/vighneshn2008/goaneeti/issues/new?template=correction.yml" target="_blank" rel="noopener">open a correction request</a> (a public form on GitHub; a free GitHub account is needed, and what you write there is public) giving the page, the statement, and a link to a better reference. We aim to review requests promptly, to correct or remove verified errors, and, where a person replies, to publish the reply beside the statement. Corrections create a new version of a claim and the history is kept (<a href="#/evidence">Evidence explorer</a>). For a legal notice, include it in the request or in the repository's issue tracker, naming the specific statement complained of.</p>
    <h3>8. Third-party content and links</h3><p>Documents, headlines, photographs and maps belong to their publishers (including the Goa Legislative Assembly, the Election Commission of India, news outlets, Wikipedia contributors and OpenStreetMap contributors) and are linked or briefly quoted for identification and public-interest reference only. We do not control and are not responsible for external sites. The compiled dataset is offered under CC BY 4.0 and the code under the MIT licence (see the repository), subject to the rights of those publishers.</p>
    <h3>9. Using the site</h3><p>You use this site at your own risk. By continuing past the notice shown on first visit you confirm that you have read and accept these terms. We may change them and the content at any time; the date above shows the latest update. These terms are governed by the laws of India.</p>
    <p class="sub">This notice is a good-faith plain-language statement. It is not a substitute for advice from a qualified lawyer.</p>
    </div></div></section>`;
  pages.evidence = () => `<div class="pagehead"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › Evidence</div><h1>Evidence explorer</h1><p>Every published value is a claim backed by evidence from a registered source. Search them, open the original, download the audit trail.</p></div></div>
    <section class="s"><div class="wrap"><div id="qa" class="stats"></div><div class="filters"><input id="eq" placeholder="Search claims…" style="min-width:260px"><select id="es"><option value="">All statuses</option><option>Primary-source verified</option><option>Multiple-source supported</option><option>Single-source reported</option><option>Conflicting evidence</option></select><a class="btn ghost sm" href="qa.html">Full QA dashboard →</a></div><div class="card" style="padding:6px 18px;overflow:auto"><table class="t cols" id="et"><tr><td>Loading…</td></tr></table></div></div></section>`;
  async function bindEvidence() {
    try {
      const [cl, qa] = await Promise.all([allClaims(), fetch("api/qa.json").then((r) => r.json())]);
      const err = qa.results.filter((r) => r.severity === "error" && r.failed).length, warn = qa.results.filter((r) => r.severity === "warning" && r.failed).length;
      $("#qa").innerHTML = `<div class="stat"><b>${cl.length}</b><span>Claims on record</span></div><div class="stat"><b>${Object.keys(S).length}</b><span>Registered references</span></div><div class="stat"><b>${err}</b><span>QA error checks failing</span></div><div class="stat"><b>${warn}</b><span>QA warnings (human review)</span></div>`;
      let q = "", st = ""; const draw = () => { const l = cl.filter((c) => (!st || c.verification_status === st) && (!q || (c.attribute_name + " " + c.original_value + " " + c.entity_id).toLowerCase().includes(q)));
        $("#et").innerHTML = `<tr><th>Entity</th><th>Claim</th><th>Value</th><th>Status</th><th>Evidence</th></tr>` + l.slice(0, 60).map((c) => `<tr><td>${esc(c.entity_id)}</td><td>${esc(c.attribute_name)}</td><td>${esc(String(c.original_value).slice(0, 60))}</td><td>${chipFull(c.verification_status)}</td><td>${openBtn(c.claim_id, c.attribute_name)} <small style="color:#747D82">${c.evidence.length} src</small></td></tr>`).join("") + (l.length > 400 ? `<tr><td colspan=5>Showing the first 60 of ${l.length}: refine the search to narrow down</td></tr>` : ""); };
      $("#eq").oninput = (e) => { q = e.target.value.toLowerCase(); draw(); }; $("#es").onchange = (e) => { st = e.target.value; draw(); }; draw();
    } catch (e) { $("#et").innerHTML = `<tr><td>${empty("API not reachable", "Run <code>python -m uvicorn backend.app:app --port 8765</code>")}</td></tr>`; }
  }

  pages.search = (q) => {
    q = decodeURIComponent(q || "").trim(); const ql = q.toLowerCase();
    const acs = DIR.filter((d) => [d.ac, d.mla, partyOf(d.ac_no) || "", d.council ? d.council.portfolios_text : ""].join(" ").toLowerCase().includes(ql));
    const srcs = Object.entries(S).filter(([, s]) => (s.title + s.publisher).toLowerCase().includes(ql));
    return `<div class="pagehead"><div class="wrap"><div class="crumbs"><a href="#/">Home</a> › Search</div><h1>Results for “${esc(q)}”</h1></div></div><section class="s"><div class="wrap"><div class="two"><div><h3 style="margin-bottom:8px">Constituencies &amp; representatives (${acs.length})</h3><div class="card" style="padding:6px 16px">${acs.length ? `<div class="clist" style="max-height:none;margin:0">${acs.map((d) => rowBtn(d)).join("")}</div>` : `<p class="sub" style="padding:12px">No match.</p>`}</div>
      <h3 style="margin:24px 0 8px">References (${srcs.length})</h3><div class="card">${srcs.slice(0, 12).map(([id, s]) => `<p style="margin:6px 0">${esc(s.title)} ${cb("", s.title, [id])}</p>`).join("") || `<p class="sub">No match.</p>`}</div></div>
      <div><h3 style="margin-bottom:8px">Claims</h3><div class="card" id="sclaims">Searching…</div></div></div></div></section>`;
  };
  async function bindSearch(q) {
    document.querySelectorAll("#view .clist button").forEach((b) => (b.onclick = () => (location.hash = "#/rep/" + b.dataset.ac)));
    try { const cl = (await allClaims()).filter((c) => { const t = decodeURIComponent(q || "").toLowerCase(); return (c.attribute_name + " " + JSON.stringify(c.original_value)).toLowerCase().includes(t); }).slice(0, 25);
      $("#sclaims").innerHTML = cl.length ? cl.map((c) => `<p style="margin:8px 0">${esc(c.attribute_name)}: <b>${esc(String(c.original_value).slice(0, 60))}</b> ${chipFull(c.verification_status)} ${openBtn(c.claim_id, c.attribute_name)}</p>`).join("") : `<p class="sub">No claims match.</p>`; } catch (e) { $("#sclaims").textContent = "Claim search needs the API server."; }
  }
  const notFound = () => `<div class="pagehead"><div class="wrap"><h1>Not found</h1></div></div><section class="s"><div class="wrap"><a href="#/">Back home</a></div></section>`;

  // ---------- evidence drawer ----------
  async function openDrawer(claim, label, srcIds, intro) {
    const L = $("#layer"); L.innerHTML = `<div class="scrim"></div><aside class="drawer" role="dialog" aria-label="Evidence"><div style="display:flex;justify-content:space-between;align-items:center"><h3>Evidence</h3><button class="btn ghost sm" id="dx">Close ✕</button></div><p class="sub">${esc(label)}</p>${intro || ""}<div id="db">Loading…</div></aside>`;
    const close = () => (L.innerHTML = ""); $(".scrim").onclick = close; $("#dx").onclick = close;
    const card = (s, id, e) => `<div class="sc"><b>${esc(s.title)}</b><dl><dt>Source ID</dt><dd>${esc(id)}</dd><dt>Publisher</dt><dd>${esc(s.publisher)}</dd><dt>Tier</dt><dd>Tier ${s.tier} · ${esc(s.category)}</dd><dt>Original</dt><dd><a href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${esc(s.url)}</a></dd>
      <dt>Published</dt><dd>${esc(s.published || "not stated")}</dd><dt>Retrieved</dt><dd>${esc(s.retrieved)}</dd>${e ? `<dt>Location</dt><dd>${esc(e.document_location || "—")}${e.document_page ? " · page " + esc(e.document_page) : ""}</dd><dt>Excerpt</dt><dd>${e.evidence_excerpt ? `<q>${esc(e.evidence_excerpt)}</q>` : `<i>No excerpt auto-located (derived value or non-text reference). A reviewer must check the reference.</i>`}</dd>` : ""}
      <dt>Reliability</dt><dd>${esc(s.reliability)}</dd><dt>Archived copy</dt><dd><code>${esc(s.archive)}</code></dd><dt>SHA-256</dt><dd><code style="word-break:break-all">${esc(s.content_hash)}</code></dd></dl></div>`;
    let head = "", ids = srcIds || [], em = {};
    if (claim) { try { const c = await fetch("api/claims/" + encodeURIComponent(claim) + ".json").then((r) => { if (!r.ok) throw 0; return r.json(); }); c.evidence.forEach((e) => (em[e.source_id] = e)); ids = c.evidence.map((e) => e.source_id);
      head = `<div class="sc cl"><b>Claim ${esc(c.claim_id)}</b> ${chipFull(c.verification_status)}<dl><dt>Value</dt><dd>${esc(JSON.stringify(c.original_value))}</dd><dt>Valid from</dt><dd>${esc(c.valid_from || "—")}</dd><dt>Version</dt><dd>v${c.version}${(c.history || []).map((h) => " · " + esc(h.changed_at.slice(0, 10) + " " + h.reason)).join("")}</dd></dl>
        ${c.alternatives ? `<div class="alt-box"><b>Conflicting values preserved</b>${c.alternatives.map((a) => `<div>• ${esc(fmt(a.value))} — ${esc(a.label)}</div>`).join("")}</div>` : ""}${c.note ? `<p class="sub">${esc(c.note)}</p>` : ""}<a href="api/claims/${encodeURIComponent(c.claim_id)}.json" target="_blank">Machine-readable record</a></div>`; } catch (e) { head = `<div class="hint">Live claim record unavailable (API not running). Showing reference metadata only.</div>`; } }
    $("#db").innerHTML = head + (ids.filter((i) => S[i]).map((i) => card(S[i], i, em[i])).join("") || "<p>No references attached.</p>");
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Enter") { const g = e.target.closest && e.target.closest(".rgn"); if (g) tgClick(g); } });
  document.addEventListener("click", (e) => { const g0 = e.target.closest(".rgn"); if (g0) { tgClick(g0); return; } const f = e.target.closest(".fn,.fnopen"); if (f) { e.preventDefault(); const n = FN[+f.dataset.fn]; if (n) openDrawer(n.claim, n.label, n.sources); return; } const b = e.target.closest("button[data-c],button[data-s]"); if (b) { e.preventDefault(); openDrawer(b.dataset.c, b.dataset.l, (b.dataset.s || "").split(",").filter(Boolean)); } });

  // ---------- router ----------
  function route() {
    FN = []; AFTER = []; const h = location.hash.replace(/^#\/?/, ""), [path, qs] = h.split("?"), seg = path.split("/"), r = seg[0] || "home"; let html;
    if (r === "rep" || r === "c") html = pages.rep(seg[1], seg[2]); else if (r === "search") html = pages.search((qs || "").replace(/^q=/, "")); else html = (pages[r] || notFound)();
    $("#view").innerHTML = html + notesHtml(); fillNotes(); window.scrollTo(0, 0); $("#links").classList.remove("open");
    document.querySelectorAll(".links a").forEach((a) => a.classList.toggle("on", a.dataset.r === (r === "rep" || r === "c" ? "reps" : r)));
    if (r === "home") { bindMap($("#hmap"), (ac) => (location.hash = "#/rep/" + ac)); bindHomeExplorer(); heroPhoto(); } else if (r === "explore") bindExplore(); else if (r === "reps") bindReps(); else if (r === "evidence") bindEvidence();
    else if (r === "rep" || r === "c") bindRep(+seg[1]); else if (r === "search") bindSearch((qs || "").replace(/^q=/, ""));
    AFTER.forEach((f) => { try { f(); } catch (e) { console.error(e); } }); document.title = "GoaNeeti · " + (r === "home" ? "Public accountability, Goa" : r[0].toUpperCase() + r.slice(1));
  }
  async function heroPhoto() { try { const j = await fetch("assets/hero.json").then((r) => { if (!r.ok) throw 0; return r.json(); }); const h = $("#hero"); h.classList.add("photo"); h.style.backgroundImage = `url(${j.file})`; $("#credit").innerHTML = `Photo: ${esc(j.title)} · ${esc(j.credit)} · <a style="color:#fff" href="${esc(j.license_url)}">${esc(j.license)}</a> · <a style="color:#fff" href="${esc(j.url)}">Wikimedia Commons</a>`; } catch (e) { $("#credit").textContent = "Hero photograph: a licensed, attributed Goa photograph can be added at assets/hero.json."; } }
  $("#sform").onsubmit = (e) => { e.preventDefault(); const v = $("#gq").value.trim(); if (v) location.hash = "#/search?q=" + encodeURIComponent(v); };
  $("#burger").onclick = () => $("#links").classList.toggle("open");
  (async () => { try { const j = await fetch("news_outlets.json?v=162").then((r) => r.json()); const el = $("#outlets"); if (!el || !j.outlets) return; const o = j.outlets.filter((x) => !/^(MSN|Indiatimes|India)$/.test(x.name)).slice(0, 9); el.innerHTML = "<b>References:</b> Goa Assembly and Election Commission records, plus headlines from " + o.map((x) => esc(x.name) + (x.youtube ? " (YouTube channel)" : "")).join(", ") + " and others."; } catch (e) {} })();
  window.addEventListener("hashchange", route); route();
})();
