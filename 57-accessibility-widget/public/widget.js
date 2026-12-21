/*
 * Gnani voice accessibility widget. One <script> tag, no dependencies.
 *
 *   <script src="https://your-proxy.example.com/widget.js"
 *           data-langs="hi-IN,ta-IN,en-IN" defer></script>
 *
 * Adds a "Listen" button. Visitors pick a language and the page is read aloud, section by
 * section, by Gnani Timbre v3.0 (translated by Gnani Evon v3.5 when the page is in another
 * language). The mic button takes spoken commands ("next", "अगला", "நிறுத்து", "go to
 * contact"), understood by Gnani Prisma v3.0. The API key stays on your proxy (app.py).
 *
 * Options (data- attributes on the script tag):
 *   data-langs   languages to offer, in order (default hi-IN,ta-IN,en-IN)
 *   data-root    CSS selector of the content to read (default main, article, then body)
 *   data-api     proxy address (default: wherever widget.js was loaded from)
 * Mark anything that should not be read with data-gnani-skip.
 */
(function () {
  "use strict";
  var script = document.currentScript;
  var API = (script && script.dataset.api) || (script ? new URL(script.src).origin : "");
  var LANGS = ((script && script.dataset.langs) || "hi-IN,ta-IN,en-IN").split(",").map(function (s) { return s.trim(); });
  var LABEL = { "hi-IN": "हिन्दी", "ta-IN": "தமிழ்", "en-IN": "English", "kn-IN": "ಕನ್ನಡ", "te-IN": "తెలుగు",
                "ml-IN": "മലയാളം", "mr-IN": "मराठी", "bn-IN": "বাংলা", "gu-IN": "ગુજરાતી", "pa-IN": "ਪੰਜਾਬੀ" };
  var PAGE_LANG = (document.documentElement.lang || "en").toLowerCase();
  var SKIP = "nav, footer, aside, script, style, noscript, [aria-hidden=true], [data-gnani-skip], #gnani-a11y";

  var blocks = [], idx = -1, lang = LANGS[0], playing = false, audio = new Audio(), cache = {};

  function collect() {
    var root = (script && script.dataset.root && document.querySelector(script.dataset.root)) ||
               document.querySelector("main") || document.querySelector("article") || document.body;
    blocks = Array.prototype.filter.call(root.querySelectorAll("h1, h2, h3, h4, p, li, blockquote, figcaption"), function (el) {
      if (el.closest(SKIP)) return false;
      if (el.tagName === "LI" && el.querySelector("p")) return false;      // avoid reading twice
      var text = (el.innerText || "").trim();
      return text.length > 1 && el.offsetParent !== null;
    });
  }

  // ---- UI (inside a shadow root, so the site's CSS can't break it) ------------------------
  var host = document.createElement("div");
  host.id = "gnani-a11y";
  var shadow = host.attachShadow({ mode: "open" });
  shadow.innerHTML =
    '<style>' +
    ':host{all:initial}' +
    '.fab{position:fixed;right:20px;bottom:20px;z-index:2147483647;font:600 16px system-ui,sans-serif;background:#1d3fd8;color:#fff;' +
    'border:0;border-radius:28px;padding:12px 18px;box-shadow:0 4px 14px #0004;cursor:pointer}' +
    '.panel{position:fixed;right:20px;bottom:76px;z-index:2147483647;background:#fff;color:#111;border-radius:14px;padding:14px;' +
    'width:280px;box-shadow:0 8px 30px #0003;font:15px/1.4 system-ui,sans-serif;display:none}' +
    '.panel.open{display:block}.row{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}' +
    'button.b{font:inherit;border:1px solid #c8cbd6;background:#f6f7fb;border-radius:8px;padding:7px 10px;cursor:pointer;color:#111}' +
    'button.b[aria-pressed=true]{background:#1d3fd8;color:#fff;border-color:#1d3fd8}' +
    'button.b:active{transform:scale(.96)}' +
    'button.b.rec{background:#d62839;color:#fff;border-color:#d62839;animation:pulse 1s ease-in-out infinite}' +
    'button.b:disabled{opacity:.65;cursor:progress}' +
    '@keyframes pulse{50%{box-shadow:0 0 0 6px #d6283933}}' +
    '@media (prefers-reduced-motion:reduce){button.b.rec{animation:none}}' +
    'button:focus-visible{outline:3px solid #ffb000;outline-offset:2px}.status{font-size:13px;color:#444;min-height:1.2em}' +
    '.brand{font-size:11px;color:#777;margin-top:6px}' +
    '</style>' +
    '<button class="fab" aria-expanded="false" aria-controls="p">&#128266; Listen</button>' +
    '<div class="panel" id="p" role="dialog" aria-label="Listen to this page">' +
    '<div>Listen in</div><div class="row" id="langs"></div>' +
    '<div class="row"><button class="b" id="prev" aria-label="Previous section">&#9664; Back</button>' +
    '<button class="b" id="play" aria-label="Play or pause">&#9654; Play</button>' +
    '<button class="b" id="next" aria-label="Next section">Next &#9654;</button></div>' +
    '<div class="row"><button class="b" id="mic" aria-label="Speak a command">&#127908; Speak a command</button></div>' +
    '<div class="status" id="status" aria-live="polite"></div>' +
    '<div class="brand">Voice by Gnani</div></div>';
  var $ = function (id) { return shadow.getElementById(id); };
  var fab = shadow.querySelector(".fab"), panel = $("p");

  LANGS.forEach(function (code) {
    var b = document.createElement("button");
    b.className = "b"; b.textContent = LABEL[code] || code; b.setAttribute("aria-pressed", String(code === lang));
    b.onclick = function () {
      lang = code;
      Array.prototype.forEach.call($("langs").children, function (c) { c.setAttribute("aria-pressed", "false"); });
      b.setAttribute("aria-pressed", "true");
      cache = {};
      readAt(Math.max(idx, 0));
    };
    $("langs").appendChild(b);
  });

  function status(msg) { $("status").textContent = msg; }

  // ---- Reading -----------------------------------------------------------------------------
  var highlighted = null;
  function highlight(el) {
    if (highlighted) { highlighted.style.outline = highlighted.dataset.gnaniOutline || ""; }
    highlighted = el;
    if (el) {
      el.dataset.gnaniOutline = el.style.outline;
      el.style.outline = "3px solid #ffb000";
      el.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }

  function fetchAudio(i) {
    var key = lang + ":" + i;
    if (cache[key]) return cache[key];
    var text = (blocks[i].innerText || "").trim().slice(0, 1500);
    cache[key] = fetch(API + "/api/tts", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: text, lang: lang, page_lang: PAGE_LANG })
    }).then(function (r) {
      if (!r.ok) return r.json().then(function (e) { throw new Error(e.error || ("HTTP " + r.status)); });
      return r.blob();
    }).then(function (b) { return URL.createObjectURL(b); });
    return cache[key];
  }

  function readAt(i) {
    if (!blocks.length) collect();
    if (i < 0 || i >= blocks.length) { stop(); status("End of page."); return; }
    idx = i; playing = true;
    highlight(blocks[i]);
    $("play").innerHTML = "&#10074;&#10074; Pause";
    status("Reading section " + (i + 1) + " of " + blocks.length + "...");
    fetchAudio(i).then(function (url) {
      if (idx !== i || !playing) return;
      audio.src = url;
      return audio.play();
    }).then(function () {
      if (i + 1 < blocks.length) fetchAudio(i + 1).catch(function () {});   // prefetch, for no gap
    }).catch(function (e) { status("Could not read this section: " + e.message); playing = false; });
  }
  audio.onended = function () { if (playing) readAt(idx + 1); };

  function stop() {
    playing = false; audio.pause();
    $("play").innerHTML = "&#9654; Play";
  }

  fab.onclick = function () {
    var open = !panel.classList.contains("open");
    panel.classList.toggle("open", open);
    fab.setAttribute("aria-expanded", String(open));
    if (open) { collect(); status(blocks.length + " sections found. Pick a language or press Play."); }
  };
  $("play").onclick = function () { if (playing) stop(); else readAt(Math.max(idx, 0)); };
  $("next").onclick = function () { readAt(idx + 1); };
  $("prev").onclick = function () { readAt(Math.max(idx - 1, 0)); };

  // ---- Voice commands: record 3 s of WAV in the browser, send to the proxy --------------------
  function encodeWav(samples, rate) {
    var buf = new ArrayBuffer(44 + samples.length * 2), v = new DataView(buf);
    function str(o, s) { for (var i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); }
    str(0, "RIFF"); v.setUint32(4, 36 + samples.length * 2, true); str(8, "WAVEfmt ");
    v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, rate, true);
    v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); str(36, "data");
    v.setUint32(40, samples.length * 2, true);
    for (var i = 0; i < samples.length; i++) {
      var s = Math.max(-1, Math.min(1, samples[i]));
      v.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    }
    return new Blob([buf], { type: "audio/wav" });
  }

  function downsample(chunks, from, to) {
    var len = chunks.reduce(function (n, c) { return n + c.length; }, 0), all = new Float32Array(len), o = 0;
    chunks.forEach(function (c) { all.set(c, o); o += c.length; });
    var ratio = from / to, out = new Float32Array(Math.floor(len / ratio));
    for (var i = 0; i < out.length; i++) out[i] = all[Math.floor(i * ratio)];
    return out;
  }

  // The mic button shows its own state, so it never looks dead: ready, listening (red, counting down), working.
  var MIC_READY = "&#127908; Speak a command";
  function micState(state, seconds) {
    var b = $("mic");
    b.classList.toggle("rec", state === "listening");
    b.disabled = state === "working";
    b.setAttribute("aria-pressed", String(state === "listening"));
    if (state === "listening") b.innerHTML = "&#9679; Listening... " + seconds;
    else if (state === "working") b.textContent = "Understanding...";
    else b.innerHTML = MIC_READY;
  }

  $("mic").onclick = function () {
    if ($("mic").disabled || $("mic").classList.contains("rec")) return;      // already busy
    if (!navigator.mediaDevices) { status("This browser can't use the microphone here (it needs https or localhost)."); return; }
    var wasPlaying = playing; stop();
    micState("working");
    status("Asking for the microphone...");
    navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
      var ctx = new (window.AudioContext || window.webkitAudioContext)();
      var src = ctx.createMediaStreamSource(stream), proc = ctx.createScriptProcessor(4096, 1, 1), chunks = [];
      proc.onaudioprocess = function (e) { chunks.push(new Float32Array(e.inputBuffer.getChannelData(0))); };
      src.connect(proc); proc.connect(ctx.destination);
      var left = 3;
      micState("listening", left);
      status("Listening for 3 seconds. Say a command now.");
      var tick = setInterval(function () { left -= 1; if (left > 0) micState("listening", left); }, 1000);
      setTimeout(function () {
        clearInterval(tick);
        proc.disconnect(); src.disconnect(); stream.getTracks().forEach(function (t) { t.stop(); });
        var wav = encodeWav(downsample(chunks, ctx.sampleRate, 16000), 16000);
        ctx.close();
        micState("working");
        status("Understanding...");
        fetch(API + "/api/command", { method: "POST", headers: { "Content-Type": "audio/wav" }, body: wav })
          .then(function (r) { return r.json(); })
          .then(function (c) { micState("ready"); act(c, wasPlaying); })
          .catch(function () { micState("ready"); status("Sorry, that didn't work. Try again."); });
      }, 3000);
    }).catch(function () { micState("ready"); status("Microphone permission was not given."); });
  };

  function act(c, wasPlaying) {
    status('Heard: "' + (c.transcript || "") + '"');
    if (c.action === "next") readAt(idx + 1);
    else if (c.action === "previous") readAt(Math.max(idx - 1, 0));
    else if (c.action === "stop") stop();
    else if (c.action === "read") readAt(Math.max(idx, 0));
    else if (c.action === "top") readAt(0);
    else if (c.action === "goto" && c.target) {
      if (!blocks.length) collect();
      var t = c.target.toLowerCase(), found = -1;
      blocks.forEach(function (b, i) { if (found < 0 && /^H[1-4]$/.test(b.tagName) && b.innerText.toLowerCase().indexOf(t) >= 0) found = i; });
      if (found >= 0) readAt(found); else status('No section called "' + c.target + '".');
    } else if (c.action === "language" && c.target && LANGS.indexOf(c.target) >= 0) {
      lang = c.target; cache = {}; readAt(Math.max(idx, 0));
    } else {
      status((c.transcript ? 'Heard "' + c.transcript + '". ' : "Didn't catch a command. ") +
             'Try: next, back, stop, read, or "go to" a heading.');
      if (wasPlaying) readAt(idx);
    }
  }

  function mount() { document.body.appendChild(host); }
  if (document.body) mount(); else document.addEventListener("DOMContentLoaded", mount);
})();
