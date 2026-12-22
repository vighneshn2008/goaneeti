/* GoaNeeti opening sequence: a generic rally speaker, a car, then the Goa Legislative Assembly (aerial photo, CC BY 3.0, credited).
   Illustrative only: the figure is not a real person and carries no party colours. No sound. Skippable; shown once per browser session; honours reduced-motion. */
(function () {
  var KEY = "gn_intro", T = [], el;
  var PERSON = function (cls) { return '<svg class="' + cls + '" viewBox="0 0 120 200" aria-hidden="true"><ellipse cx="60" cy="196" rx="30" ry="4" fill="rgba(0,0,0,.35)"/><path d="M38 70Q60 58 82 70L88 150 32 150Z" fill="#f3efe6"/><path d="M44 66Q60 78 76 66L80 96Q60 104 40 96Z" fill="#7a8b86"/><rect x="42" y="150" width="14" height="42" rx="5" fill="#d9d3c4"/><rect x="64" y="150" width="14" height="42" rx="5" fill="#d9d3c4"/><g class="arm"><path d="M80 74Q104 66 108 40" stroke="#f3efe6" stroke-width="13" stroke-linecap="round" fill="none"/><circle cx="108" cy="36" r="7" fill="#c98e63"/></g><path d="M40 74Q30 96 36 118" stroke="#f3efe6" stroke-width="12" stroke-linecap="round" fill="none"/><rect x="53" y="52" width="14" height="14" rx="5" fill="#c98e63"/><circle cx="60" cy="40" r="19" fill="#c98e63"/><path d="M41 36Q44 18 60 19Q77 18 79 36Q70 28 60 29Q50 28 41 36Z" fill="#241a14"/></svg>'; };
  var CAR = '<svg viewBox="0 0 400 150" aria-hidden="true"><ellipse cx="200" cy="140" rx="170" ry="7" fill="rgba(0,0,0,.4)"/><path d="M26 112Q22 84 52 78L110 70Q140 38 190 36L262 38Q298 44 318 74L360 82Q382 90 380 112Z" fill="#f2f0ea"/><path d="M118 72Q142 46 188 44L196 72Z" fill="#7fb3d6"/><path d="M206 44L258 46Q284 52 300 72L206 72Z" fill="#7fb3d6"/><g class="who"><circle cx="160" cy="62" r="9" fill="#2a1d16"/></g><rect x="26" y="102" width="354" height="8" fill="#cfcabd"/><path d="M372 90L384 92Q388 100 380 106L368 104Z" fill="#ffe9a8"/><path class="beam" d="M384 96L520 70L520 128Z" fill="rgba(255,236,170,.28)"/><g class="wheel"><circle cx="106" cy="112" r="25" fill="#16181b"/><circle cx="106" cy="112" r="12" fill="#b9bec4"/><path d="M106 100V124M94 112H118" stroke="#6b7076" stroke-width="3"/></g><g class="wheel"><circle cx="300" cy="112" r="25" fill="#16181b"/><circle cx="300" cy="112" r="12" fill="#b9bec4"/><path d="M300 100V124M288 112H312" stroke="#6b7076" stroke-width="3"/></g></svg>';
  var CHURCH = '<svg class="church" viewBox="0 0 120 160" aria-hidden="true"><path d="M30 160V70L60 30 90 70V160Z" fill="#f4e9da" opacity=".92"/><rect x="52" y="8" width="16" height="28" fill="#f4e9da"/><path d="M60 0V10M55 5H65" stroke="#f4e9da" stroke-width="3"/><path d="M50 160V110Q60 96 70 110V160Z" fill="#7a5a44"/><circle cx="60" cy="66" r="7" fill="#7a5a44"/></svg>';
  var TILES = (function () { var h = '', c = 10, r = 4, i, j; for (j = 0; j < r; j++) for (i = 0; i < c; i++) h += '<u style="background-position:' + (i * 100 / (c - 1)) + '% ' + (j * 100 / (r - 1)) + '%;--d:' + ((i * 7 + j * 13) % 17) * 0.09 + 's;--rx:' + ((i * 37 + j * 11) % 60 - 30) + 'deg;--tz:' + (-300 - (i * 53 + j * 29) % 500) + 'px"></u>'; return h; })();
  var FOLK = (function () { var h = ''; for (var i = 0; i < 7; i++) h += '<s style="animation-delay:' + (-i * 1.7) + 's;bottom:' + (3 + (i % 3) * 3) + '%"></s>'; return h; })();
  function crowd(n, up) { var h = ""; for (var i = 0; i < n; i++) h += "<i" + (i % up === 0 ? ' class="up"' : "") + "></i>"; return h; }
  function build() {
    el = document.createElement("div"); el.id = "intro"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "Opening sequence");
    el.innerHTML =
      '<div class="cam">' +
      '<div class="scene sc1"><div class="zoom"><div class="sky"></div><i class="cloud" style="top:10%;--s:70s"></i><i class="cloud" style="top:24%;--s:95s;animation-delay:-30s;transform:scale(.7)"></i><div class="glow"></div><div class="layer hills"></div>' + CHURCH + '<div class="layer palms"></div><div class="flags"></div>' +
      '<div class="stage"><div class="spot" style="left:-6vmin"></div><div class="spot" style="right:-6vmin;animation-delay:-2s"></div>' + PERSON("speaker") + '<i class="wave"></i><i class="wave b"></i><i class="wave c"></i><div class="deck"></div></div>' +
      '<div class="crowd r1">' + crowd(16, 3) + '</div><div class="crowd r2">' + crowd(9, 4) + '</div></div></div>' +
      '<div class="scene sc2"><div class="sky"></div><i class="cloud" style="top:14%;--s:40s"></i><i class="cloud" style="top:30%;--s:55s;animation-delay:-20s"></i><span class="bird" style="top:20%"></span><div class="glow" style="top:30%;opacity:.55"></div><div class="layer hills"></div><div class="layer palms"></div><div class="road"></div>' +
      '<div class="walker">' + PERSON("w") + '</div><div class="car">' + CAR + '</div></div>' +
      '<div class="scene sc3"><div class="sky"></div><div class="layer palms" style="bottom:12%"></div><div class="road" style="height:12%"></div>' +
      '<div class="asm"><div class="tiles">' + TILES + '</div><i class="sweep"></i><div class="flagpole"><b></b></div><div class="folk">' + FOLK + '</div><span class="bird" style="top:12%"></span><span class="bird" style="top:22%;animation-delay:-3s;transform:scale(.7)"></span><i class="spark" style="left:40%;top:86%"></i><i class="spark" style="left:78%;top:84%;animation-delay:-.6s"></i></div><div class="car" style="bottom:3.5%;width:20vmin;margin-left:-10vmin;transform:translateX(-80vw)">' + CAR + '</div></div>' +
      '</div><div class="vig"></div><div class="ibrand"><i></i>GoaNeeti</div>' +
      '<button class="skip" type="button">Skip intro ›</button>' +
      '<div class="cap" id="icap"></div><button class="enter" type="button">Enter GoaNeeti →</button><div class="bar"></div>' +
      '<div class="note">Illustration: the speaker is generic, not a real person or party. Photo: Goa Legislative Assembly complex by Ramchandra9, CC BY 3.0, via Wikimedia Commons.</div>';
    document.body.appendChild(el);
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
