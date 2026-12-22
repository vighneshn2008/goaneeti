/* GoaNeeti opening sequence: a generic rally speaker, a car, then the Goa Legislative Assembly (own SVG drawing).
   Illustrative only: the figure is not a real person and carries no party colours. No sound. Skippable; shown once per browser session; honours reduced-motion. */
(function () {
  var KEY = "gn_intro", T = [], el;
  /* ---- artwork (all original SVG drawings, no photographs, no party colours) ---- */
  var URI = function (svg) { return 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")'; };
  var PERSON = function (cls) { return '<svg class="' + cls + '" viewBox="0 0 120 200" aria-hidden="true"><defs><linearGradient id="kg' + cls + '" x1="0" x2="1"><stop offset="0" stop-color="#fff7e6"/><stop offset="1" stop-color="#cfc6b2"/></linearGradient><radialGradient id="fg' + cls + '" cx=".35" cy=".3"><stop offset="0" stop-color="#d9a37a"/><stop offset="1" stop-color="#a86f4a"/></radialGradient></defs>' +
    '<ellipse cx="60" cy="196" rx="34" ry="4.5" fill="rgba(0,0,0,.4)"/>' +
    '<path d="M44 150L42 192Q42 196 48 196H58L60 152Z" fill="#d8d0bd"/><path d="M76 150L78 192Q78 196 72 196H62L60 152Z" fill="#c7bea9"/><rect x="40" y="190" width="20" height="6" rx="3" fill="#2a1e17"/><rect x="62" y="190" width="20" height="6" rx="3" fill="#2a1e17"/>' +
    '<path d="M34 74Q60 60 86 74L94 152Q60 162 26 152Z" fill="url(#kg' + cls + ')"/>' +
    '<path d="M38 72Q60 62 82 72L86 138Q60 146 34 138Z" fill="#2f4352"/><path d="M52 66L60 100L68 66Z" fill="#f4eee0"/><path d="M60 100V143" stroke="#1e2d38" stroke-width="1.4"/><circle cx="57" cy="112" r="1.4" fill="#cdb98a"/><circle cx="57" cy="126" r="1.4" fill="#cdb98a"/>' +
    '<path d="M36 78Q22 100 34 122" stroke="#f1ead9" stroke-width="12" stroke-linecap="round" fill="none"/><circle cx="35" cy="124" r="6" fill="url(#fg' + cls + ')"/>' +
    '<path d="M26 196V108" stroke="#454d55" stroke-width="2.4"/><rect x="21" y="98" width="10" height="14" rx="5" fill="#222a31"/><path d="M26 98V92" stroke="#454d55" stroke-width="2"/>' +
    '<g class="arm"><path d="M84 76Q104 70 108 44" stroke="#f1ead9" stroke-width="13" stroke-linecap="round" fill="none"/><path d="M84 76Q104 70 108 44" stroke="#2f4352" stroke-width="3" stroke-linecap="round" fill="none" opacity=".35"/><circle cx="108" cy="38" r="7" fill="url(#fg' + cls + ')"/></g>' +
    '<rect x="53" y="52" width="14" height="16" rx="6" fill="#a86f4a"/>' +
    '<ellipse cx="60" cy="40" rx="17.5" ry="20" fill="url(#fg' + cls + ')"/><ellipse cx="42.5" cy="42" rx="3" ry="5" fill="#b87b54"/><ellipse cx="77.5" cy="42" rx="3" ry="5" fill="#b87b54"/>' +
    '<path d="M42 36Q42 16 60 16Q79 16 78 36Q72 26 62 26Q50 24 42 36Z" fill="#1d1511"/><path d="M50 44Q60 50 70 44" stroke="#7a4a30" stroke-width="1.6" fill="none" stroke-linecap="round"/><circle cx="53" cy="38" r="1.7" fill="#2a1a12"/><circle cx="67" cy="38" r="1.7" fill="#2a1a12"/>' +
    '<path d="M36 76Q48 66 60 68" stroke="#fff" stroke-opacity=".35" stroke-width="2" fill="none"/></svg>'; };
  var CAR = '<svg viewBox="0 0 400 150" aria-hidden="true"><defs><linearGradient id="cb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#e9e6dd"/><stop offset="1" stop-color="#b9b4a6"/></linearGradient><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a9d3ee"/><stop offset=".6" stop-color="#4f86ad"/><stop offset="1" stop-color="#2d5a7c"/></linearGradient><radialGradient id="hl"><stop offset="0" stop-color="#fffbe0"/><stop offset="1" stop-color="#ffd26a"/></radialGradient></defs>' +
    '<ellipse cx="200" cy="140" rx="176" ry="8" fill="rgba(0,0,0,.45)"/>' +
    '<path d="M22 114Q18 86 48 80L108 70Q140 38 192 35L264 37Q300 44 320 74L362 82Q386 90 384 114Z" fill="url(#cb)"/>' +
    '<path d="M22 114Q18 86 48 80L108 70Q140 38 192 35L264 37Q300 44 320 74L362 82Q386 90 384 114Z" fill="none" stroke="#8d897d" stroke-width="1.2"/>' +
    '<path d="M116 72Q142 45 190 43L198 72Z" fill="url(#cg)"/><path d="M208 43L258 45Q286 52 302 72L208 72Z" fill="url(#cg)"/><path d="M130 66Q150 50 176 49" stroke="#fff" stroke-opacity=".5" stroke-width="3" fill="none" stroke-linecap="round"/>' +
    '<g class="who"><circle cx="164" cy="60" r="9" fill="#2a1d16"/><path d="M150 72Q164 66 178 72Z" fill="#2a1d16"/></g>' +
    '<path d="M203 44V104M122 80H196M210 80H300" stroke="#9a968a" stroke-width="1.3" fill="none"/><rect x="180" y="84" width="14" height="3.5" rx="1.7" fill="#7b776c"/><rect x="266" y="84" width="14" height="3.5" rx="1.7" fill="#7b776c"/>' +
    '<rect x="22" y="102" width="362" height="9" rx="2" fill="#bdb8aa"/><rect x="22" y="103" width="362" height="2" fill="#fff" opacity=".6"/>' +
    '<path d="M372 88L386 91Q392 100 384 108L368 106Z" fill="url(#hl)"/><path d="M22 92L34 90L34 104L22 106Z" fill="#c43b2f"/>' +
    '<path class="beam" d="M386 98L540 66L540 134Z" fill="rgba(255,236,170,.3)"/>' +
    '<g class="wheel"><circle cx="106" cy="112" r="26" fill="#14161a"/><circle cx="106" cy="112" r="15" fill="#c9ced4"/><circle cx="106" cy="112" r="4" fill="#6b7076"/><path d="M106 98V126M92 112H120M96 102L116 122M116 102L96 122" stroke="#7d838a" stroke-width="2.2"/></g>' +
    '<g class="wheel"><circle cx="300" cy="112" r="26" fill="#14161a"/><circle cx="300" cy="112" r="15" fill="#c9ced4"/><circle cx="300" cy="112" r="4" fill="#6b7076"/><path d="M300 98V126M286 112H314M290 102L310 122M310 102L290 122" stroke="#7d838a" stroke-width="2.2"/></g></svg>';
  var CHURCH = '<svg class="church" viewBox="0 0 200 230" aria-hidden="true"><defs><linearGradient id="chg" x1="0" x2="1"><stop offset="0" stop-color="#fbeed6"/><stop offset="1" stop-color="#d9c3a4"/></linearGradient></defs>' +
    '<path d="M20 230V104H56V230Z M144 230V104H180V230Z" fill="url(#chg)"/><path d="M56 230V84Q56 70 70 66L100 56L130 66Q144 70 144 84V230Z" fill="url(#chg)"/>' +
    '<path d="M20 104L38 62L56 104Z M144 104L162 62L180 104Z" fill="#f4e4c9"/><rect x="30" y="40" width="16" height="26" fill="#f4e4c9"/><rect x="154" y="40" width="16" height="26" fill="#f4e4c9"/>' +
    '<path d="M28 40Q38 20 48 40Z M152 40Q162 20 172 40Z" fill="#e8d4b3"/><path d="M38 20V8M33 13H43M162 20V8M157 13H167" stroke="#f4e4c9" stroke-width="2.6"/>' +
    '<path d="M84 66Q100 40 116 66Z" fill="#f4e4c9"/><path d="M100 52V30M94 38H106" stroke="#f4e4c9" stroke-width="3"/>' +
    '<path d="M70 66Q60 74 56 84M130 66Q140 74 144 84" stroke="#caa97f" stroke-width="3" fill="none"/>' +
    '<path d="M86 230V168Q100 148 114 168V230Z" fill="#6a4a35"/><path d="M86 230V168Q100 148 114 168" fill="none" stroke="#fff3da" stroke-width="3"/>' +
    '<circle cx="100" cy="118" r="9" fill="#ffcc66"/><circle cx="100" cy="118" r="9" fill="none" stroke="#fff3da" stroke-width="2.4"/>' +
    '<g fill="#ffcc66"><path d="M33 120Q38 112 43 120V138H33Z"/><path d="M157 120Q162 112 167 120V138H157Z"/><path d="M33 168Q38 160 43 168V186H33Z"/><path d="M157 168Q162 160 167 168V186H157Z"/></g>' +
    '<g stroke="#caa97f" stroke-width="2" fill="none"><path d="M16 230H184"/><path d="M70 230V222H130V230"/></g></svg>';
  function frond(tx, ty, L, a) { var r = a * Math.PI / 180, ex = tx + L * Math.cos(r), ey = ty + L * Math.sin(r) + L * .42, cx = tx + L * .55 * Math.cos(r), cy = ty + L * .55 * Math.sin(r) - L * .22; return '<path d="M' + tx + " " + ty + "Q" + cx + " " + cy + " " + ex + " " + ey + "Q" + (cx + 2) + " " + (cy + L * .14) + " " + tx + " " + ty + 'Z"/>'; }
  function palm(x, base, h, lean, col) { var tx = x + lean, ty = base - h, f = ""; [188, 214, 242, 270, 298, 326, 352, 14].forEach(function (a) { f += frond(tx, ty, h * .52, a); });
    return '<g fill="' + col + '"><path d="M' + x + " " + base + "Q" + (x + lean * .1) + " " + (base - h * .55) + " " + tx + " " + ty + '" stroke="' + col + '" stroke-width="' + Math.max(4, h / 28) + '" fill="none" stroke-linecap="round"/>' + f + '<circle cx="' + (tx - 3) + '" cy="' + (ty + 5) + '" r="3.2"/><circle cx="' + (tx + 4) + '" cy="' + (ty + 6) + '" r="3.2"/></g>'; }
  function house(x, y, w, wall, roof) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + w * .55 + '" fill="' + wall + '"/><path d="M' + (x - 5) + " " + y + "L" + (x + w * .2) + " " + (y - w * .3) + "H" + (x + w * .8) + "L" + (x + w + 5) + " " + y + 'Z" fill="' + roof + '"/><rect x="' + (x + w * .42) + '" y="' + (y + w * .2) + '" width="' + w * .16 + '" height="' + w * .35 + '" fill="#4a3426"/><rect x="' + (x + w * .12) + '" y="' + (y + w * .14) + '" width="' + w * .14 + '" height="' + w * .14 + '" fill="#ffd27a"/>'; }
  var HILLS = '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="200" viewBox="0 0 900 200"><defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b8f8d"/><stop offset="1" stop-color="#3d6358"/></linearGradient><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c5445"/><stop offset="1" stop-color="#173528"/></linearGradient></defs>' +
    '<path d="M0 118Q90 70 200 104T430 92T660 108T900 118V200H0Z" fill="url(#a)" opacity=".75"/><path d="M0 150Q130 100 290 140T580 128T900 150V200H0Z" fill="url(#b)"/>' +
    '<g>' + house(150, 128, 26, "#e7d6bd", "#8a3c2b") + house(184, 133, 20, "#dcc6a8", "#7a3325") + house(560, 122, 28, "#e9d9c1", "#8a3c2b") + house(598, 128, 20, "#d8c1a1", "#7a3325") + '</g>' +
    '<path d="M0 176Q200 160 450 172T900 176V200H0Z" fill="#102a1e"/></svg>';
  var PALMS = '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="220" viewBox="0 0 600 220">' + palm(110, 222, 110, -8, "#15402f") + house(214, 190, 54, "#d8c5a8", "#7d3326") + palm(70, 222, 170, 14, "#0b2118") + palm(450, 222, 180, 18, "#0b2118") + '</svg>';
  var FOLK = function (v) { var c = "#0c1823", raise = v === 3, hair = v === 1 ? '<path d="M17 24Q17 6 30 6Q43 6 43 24Q43 36 38 44H22Q17 36 17 24Z" fill="' + c + '"/>' : "", arm = raise ? '<path d="M49 62Q60 40 56 22" stroke="' + c + '" stroke-width="8" stroke-linecap="round" fill="none"/><circle cx="56" cy="17" r="5" fill="' + c + '"/><circle cx="56" cy="11" r="7" fill="#ffe9a8" opacity=".35"/><rect x="53" y="6" width="6" height="10" rx="1.5" fill="#fff0b8"/>' : "";
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 120"><path d="M8 120V74Q8 48 30 46Q52 48 52 74V120Z" fill="' + c + '"/><circle cx="30" cy="27" r="12" fill="' + c + '"/><rect x="25" y="34" width="10" height="14" fill="' + c + '"/>' + hair + arm + '<path d="M8 118V74Q8 48 30 46M18 20Q22 14 30 14" stroke="#f6a85a" stroke-opacity=".6" stroke-width="1.6" fill="none"/></svg>'; };
  function art() { var s = document.createElement("style"); s.id = "intro-art";
    s.textContent = "#intro .hills{background-image:" + URI(HILLS) + ";background-size:900px 100%;animation-name:scrollh!important}#intro .palms{background-image:" + URI(PALMS) + ";background-size:600px 100%}@keyframes scrollh{to{background-position:-900px 100%}}" +
      "#intro .church{width:20vmin;height:23vmin;left:12%;bottom:29%}#intro .arm{transform-origin:84px 76px}#intro .crowd i{width:6.2vmin;height:13vmin;background:center bottom/contain no-repeat;border-radius:0;animation:bob 1.4s ease-in-out infinite}#intro .crowd i:before,#intro .crowd i:after{display:none}#intro .crowd.r2 i{width:9vmin;height:19vmin;filter:brightness(.4);background-color:transparent}#intro .crowd.r1 i{background-color:transparent}#intro .crowd.r1{bottom:9%}#intro .crowd.r2{bottom:1%}" +
      [0, 1, 2, 3].map(function (v) { return "#intro .crowd i.v" + v + "{background-image:" + URI(FOLK(v)) + "}"; }).join("") + "#intro .crowd i.v3{animation:bob 1.2s ease-in-out infinite,hnd 1.6s ease-in-out infinite alternate;transform-origin:50% 100%}@keyframes hnd{to{rotate:3deg}}";
    document.body.appendChild(s); }
  function crowd(n, up) { var h = ""; for (var i = 0; i < n; i++) h += '<i class="v' + (i % up === 0 ? 3 : i % 3) + '"></i>'; return h; }
  function build() {
    if (!document.getElementById("intro-art")) art();
    el = document.createElement("div"); el.id = "intro"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "Opening sequence");
    el.innerHTML =
      '<div class="cam">' +
      '<div class="scene sc1"><div class="zoom"><div class="sky"></div><i class="cloud" style="top:10%;--s:70s"></i><i class="cloud" style="top:24%;--s:95s;animation-delay:-30s;transform:scale(.7)"></i><div class="glow"></div><div class="layer hills"></div>' + CHURCH + '<div class="layer palms"></div><div class="flags"></div>' +
      '<div class="stage"><div class="spot" style="left:-6vmin"></div><div class="spot" style="right:-6vmin;animation-delay:-2s"></div>' + PERSON("speaker") + '<i class="wave"></i><i class="wave b"></i><i class="wave c"></i><div class="deck"></div></div>' +
      '<div class="crowd r1">' + crowd(16, 3) + '</div><div class="crowd r2">' + crowd(9, 4) + '</div></div></div>' +
      '<div class="scene sc2"><div class="sky"></div><i class="cloud" style="top:14%;--s:40s"></i><i class="cloud" style="top:30%;--s:55s;animation-delay:-20s"></i><span class="bird" style="top:20%"></span><div class="glow" style="top:30%;opacity:.55"></div><div class="layer hills"></div><div class="layer palms"></div><div class="road"></div>' +
      '<div class="walker">' + PERSON("w") + '</div><div class="car">' + CAR + '</div></div>' +
      '<div class="scene sc3"><div class="sky"></div><div class="asm" id="asm"><div class="acar">' + CAR + '</div></div></div>' +
      '</div><div class="vig"></div><div class="ibrand"><i></i>GoaNeeti</div>' +
      '<button class="skip" type="button">Skip intro ›</button>' +
      '<div class="cap" id="icap"></div><button class="enter" type="button">Enter GoaNeeti →</button><div class="bar"></div>' +
      '<div class="note">Illustration: the speaker is generic, not a real person or party. The Assembly drawing is an artist impression, not a photograph.</div>';
    document.body.appendChild(el);
    fetch("assets/assembly.svg?v=161").then(function (r) { return r.text(); }).then(function (t) { var a = el && el.querySelector("#asm"); if (a) a.insertAdjacentHTML("afterbegin", t); }).catch(function () {});
    el.querySelector(".skip").onclick = end; el.querySelector(".enter").onclick = end;
    document.addEventListener("keydown", function k(e) { if (el && e.key === "Escape") { end(); document.removeEventListener("keydown", k); } });
  }
  function cap(t, s) { var c = el.querySelector("#icap"); c.classList.remove("on"); setTimeout(function () { c.innerHTML = t + (s ? "<small>" + s + "</small>" : ""); c.classList.add("on"); }, 350); }
  function at(ms, f) { T.push(setTimeout(f, ms)); }
  function end() {
    T.forEach(clearTimeout); T = []; try { sessionStorage.setItem(KEY, "1"); } catch (e) {}
    if (!el) return; el.classList.add("gone"); document.documentElement.style.overflow = ""; var x = el; el = null; setTimeout(function () { x.remove(); }, 1000);
  }
  function play() {
    build(); document.documentElement.style.overflow = "hidden";
    var bar = el.querySelector(".bar"); setTimeout(function () { bar.style.transitionDuration = "27s"; bar.style.width = "100%"; }, 50);
    at(60, function () { el.classList.add("s1"); cap("The sun is going down. The crowd is not.", "Somewhere in Goa, a rally."); });
    at(3200, function () { cap("\u201CRoads, water, jobs: for every village.\u201D", "A promise, spoken into a microphone."); });
    at(6400, function () { cap("The applause fades. The lights go out.", "But promises do not end at the rally."); });
    at(8600, function () { el.classList.remove("s1"); el.classList.add("s2"); cap("The leader climbs into a car.", "Five years begin on the road."); });
    at(9800, function () { el.querySelector(".walker").style.left = "42%"; });
    at(12000, function () { el.classList.add("drive"); cap("Past the villages that were promised.", "Past the roads, the taps, the schools."); });
    at(15200, function () { el.classList.remove("s2"); el.classList.add("s3"); cap("And on to the House at Porvorim.", "The Goa Legislative Assembly."); });
    at(19000, function () { cap("There, every question is asked on the record.", "Every rupee is declared on oath."); });
    at(22400, function () { cap("GoaNeeti keeps that record, with a reference for every figure.", "Know your constituency. Follow the evidence."); el.querySelector(".enter").classList.add("on"); });
    at(30000, end);
  }
  window.gnIntro = { start: function () { try { if (sessionStorage.getItem(KEY)) return; } catch (e) {} if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return; if (/^#\/(terms|rep|evidence|search|news)/.test(location.hash)) return; play(); }, replay: function () { try { sessionStorage.removeItem(KEY); } catch (e) {} if (!el) play(); } };
})();
