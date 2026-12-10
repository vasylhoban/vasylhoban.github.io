/* Truth or Dare: Nothing to Hide — promo pages. No dependencies. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hasIO = "IntersectionObserver" in window;

  /* nav: solid once the page scrolls */
  var nav = doc.querySelector(".nav"), ticking = false;
  function onScroll() {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () { nav.classList.toggle("is-solid", window.scrollY > 24); ticking = false; });
  }
  if (nav) { window.addEventListener("scroll", onScroll, { passive: true }); onScroll(); }

  /* hero sky: falling cards only while the hero is on screen */
  var hero = doc.querySelector(".hero");
  if (hero && hasIO) new IntersectionObserver(function (e) { hero.classList.toggle("is-paused", !e[0].isIntersecting); }).observe(hero);

  /* reveal on scroll, once */
  var rv = doc.querySelectorAll(".reveal");
  if (hasIO) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add("in"); });

  /* language menu: close on outside click / Escape */
  var langs = doc.querySelector(".langs");
  if (langs) {
    doc.addEventListener("click", function (e) { if (langs.open && !langs.contains(e.target)) langs.open = false; });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape" && langs.open) { langs.open = false; langs.querySelector("summary").focus(); } });
  }

  /* cards rail buttons */
  var rail = doc.querySelector(".rail");
  if (rail) {
    var btns = doc.querySelectorAll(".rb");
    var step = function () { var c = rail.querySelector(".tcard"); return c ? c.getBoundingClientRect().width + 20 : 320; };
    var sync = function () {
      var max = rail.scrollWidth - rail.clientWidth - 2;
      btns[0].disabled = rail.scrollLeft <= 2; btns[1].disabled = rail.scrollLeft >= max;
    };
    btns.forEach(function (b) {
      b.addEventListener("click", function () { rail.scrollBy({ left: step() * +b.dataset.dir, behavior: reduce ? "auto" : "smooth" }); });
    });
    rail.addEventListener("scroll", function () { requestAnimationFrame(sync); }, { passive: true });
    sync();
  }

  /* the demo: one real turn of the game */
  var demo = doc.querySelector(".demo"), dataEl = doc.getElementById("demo-data");
  if (!demo || !dataEl) return;
  var D = JSON.parse(dataEl.textContent), T = D.t;
  var choice = demo.querySelector(".choice"), card = demo.querySelector(".qcard");
  var tiles = demo.querySelectorAll(".tile"), fateBtn = demo.querySelector("[data-fate]");
  var turnEl = demo.querySelector(".turn"), chip = card.querySelector(".chip"), lead = card.querySelector(".leadin span");
  var dot = card.querySelector(".leadin i"), qtext = card.querySelector(".qtext"), wm = card.querySelector(".wm");
  var doneBtn = card.querySelector("[data-done]"), skipBtn = card.querySelector("[data-skip]");
  var players = demo.querySelectorAll(".pl"), scores = [0, 0], turn = 0, busy = false, kind = "truth";
  var colors = ["#6CB8FF", "#E89265"];
  var skipLabel = skipBtn.innerHTML;
  var queues = { truth: [], dare: [] }, pos = { truth: 0, dare: 0 };
  D.deck.forEach(function (c) { queues[c.type].push(c); });
  var timerEl = doc.createElement("p"); timerEl.className = "qtimer";
  qtext.insertAdjacentElement("afterend", timerEl);
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, reduce ? Math.min(ms, 120) : ms); }); };

  function fill(type) {
    var q = queues[type], c = q[pos[type]++ % q.length];
    kind = type;
    card.classList.remove("qcard-truth", "qcard-dare");
    card.classList.add("qcard-" + type);
    chip.textContent = (type === "truth" ? T.truth : T.dare) + " · " + c.level;
    lead.textContent = (type === "truth" ? T.leadin_truth : T.leadin_dare).replace("{name}", D.names[turn]);
    dot.style.setProperty("--pc", colors[turn]);
    qtext.textContent = c.text;
    qtext.className = "qtext " + (c.text.length > 125 ? "sz-s" : c.text.length > 85 ? "sz-m" : "");
    timerEl.textContent = c.timer ? "⏱ " + T.timer.replace("{s}", c.timer) : "";
    wm.textContent = type === "truth" ? "?" : "!";
    doneBtn.querySelector("b").textContent = type === "truth" ? "+1" : "+2";
  }

  function open(type) {
    if (busy) return; busy = true;
    fill(type);
    card.hidden = false;
    requestAnimationFrame(function () { demo.dataset.state = "card"; });
    wait(420).then(function () { busy = false; doneBtn.focus({ preventScroll: true }); });
  }

  function next(points) {
    if (points) {
      scores[turn] += points;
      var b = players[turn].querySelector("b");
      b.textContent = scores[turn]; b.classList.remove("bump"); void b.offsetWidth; b.classList.add("bump");
    }
    return wait(points ? 260 : 120).then(function () {
      card.classList.add("is-leaving");
      return wait(320);
    }).then(function () {
      turn = 1 - turn;
      players.forEach(function (p, i) { p.classList.toggle("is-turn", i === turn); });
      turnEl.textContent = T.demo_turn.replace("{name}", D.names[turn]);
      demo.dataset.state = "choice";
      card.hidden = true;
      card.classList.remove("is-leaving");
      doneBtn.classList.remove("is-filling");
      skipBtn.innerHTML = skipLabel;
      return wait(260);
    }).then(function () { busy = false; tiles[0].focus({ preventScroll: true }); });
  }

  tiles.forEach(function (t) { t.addEventListener("click", function () { open(t.dataset.pick); }); });

  doneBtn.addEventListener("click", function () {
    if (busy) return; busy = true;
    doneBtn.classList.add("is-filling");
    wait(900).then(function () { return next(kind === "truth" ? 1 : 2); });
  });

  skipBtn.addEventListener("click", function () {
    if (busy) return; busy = true;
    skipBtn.textContent = T.skip_confirmed;
    wait(900).then(function () { return next(0); });
  });

  fateBtn.addEventListener("click", function () {
    if (busy) return; busy = true; fateBtn.disabled = true;
    var pick = Math.random() < 0.5 ? "truth" : "dare", wrap = demo.querySelector(".tiles");
    var steps = reduce ? [] : [80, 80, 90, 100, 120, 150, 190, 240, 300];
    var i = 0, lit = 0;
    if (steps.length % 2 === (pick === "truth" ? 1 : 0)) steps.push(360);
    wrap.classList.add("is-fating");
    (function spin() {
      tiles.forEach(function (t, k) { t.classList.toggle("lit", k === lit); });
      if (i < steps.length) { setTimeout(function () { lit = 1 - lit; i++; spin(); }, steps[i]); return; }
      tiles.forEach(function (t) { t.classList.toggle("lit", t.dataset.pick === pick); });
      turnEl.textContent = T.fate_picked.replace("{x}", pick === "truth" ? T.truth : T.dare);
      wait(650).then(function () {
        wrap.classList.remove("is-fating");
        tiles.forEach(function (t) { t.classList.remove("lit"); });
        fateBtn.disabled = false; busy = false;
        open(pick);
        wait(500).then(function () { turnEl.textContent = T.demo_turn.replace("{name}", D.names[turn]); });
      });
    })();
  });
})();
