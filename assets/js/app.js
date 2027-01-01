/* =========================================================
   A little wish · Happy New Year 2027
   Vanilla JavaScript — không framework, không phụ thuộc ngoài
   ========================================================= */
(function () {
  "use strict";

  document.documentElement.classList.add("js");

  const $ = (selector, scope = document) => scope.querySelector(selector);
  const $$ = (selector, scope = document) => Array.from(scope.querySelectorAll(selector));
  const reduceMotionQuery = window.matchMedia("(prefers-reduced-motion: reduce)");
  let reduceMotion = reduceMotionQuery.matches;
  reduceMotionQuery.addEventListener?.("change", (event) => { reduceMotion = event.matches; });

  const pad = (value) => String(value).padStart(2, "0");
  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
  const rand = (min, max) => min + Math.random() * (max - min);
  const nowMs = () => Date.now() + (Number(window.__NY_TEST_OFFSET_MS__) || 0);
  const pick = (list) => list[Math.floor(Math.random() * list.length)];

  /* ---------- Nội dung & giới hạn ---------- */
  const LIMITS = { name: 32, message: 420 };
  const TRACK_TITLE = "Một Năm Mới Bình An";
  const DEFAULTS = {
    to: "bạn",
    from: "Một người luôn mong bạn hạnh phúc",
    message:
      "Năm 2026 sắp khép lại, mang theo những điều đã qua và để lại trong lòng mình thật nhiều biết ơn. Mình mong năm 2027 sẽ đến với bạn thật nhẹ nhàng: có thêm một chút bình an, thêm vài điều đáng nhớ và thật nhiều lý do để mỉm cười.\n\nDù năm nay bạn đã đi qua những gì, xin hãy tin rằng những điều tốt đẹp vẫn đang trên đường tới. Chúc bạn một năm mới an yên, rực rỡ và trọn vẹn theo cách của riêng mình.",
  };
  const CANONICAL_BASE = "https://hngiahuy0112.github.io/happy-new-year-2027/";
  const SHORT_HOME_URL = "https://is.gd/hngiahuy2027";
  const SHORTENER_ENDPOINT = "https://is.gd/create.php";
  const SHORTENER_TIMEOUT_MS = 9000;
  const NEW_YEAR_TARGET = new Date(2027, 0, 1, 0, 0, 0, 0).getTime();
  const truncateChars = (value, max) => Array.from(value).slice(0, max).join("");

  function cleanName(value, max = LIMITS.name) {
    return truncateChars(String(value || "").replace(/\s+/g, " ").trim(), max);
  }

  function cleanMessage(value) {
    const text = String(value || "")
      .replace(/\r\n?/g, "\n")
      .replace(/[ \t]+\n/g, "\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim();
    return truncateChars(text, LIMITS.message);
  }

  /* Tin nhắn được mã hoá base64url để liên kết gọn và an toàn với tiếng Việt / emoji */
  function encodeMessage(text) {
    try {
      const bytes = new TextEncoder().encode(text);
      let binary = "";
      for (let index = 0; index < bytes.length; index += 0x8000) {
        binary += String.fromCharCode.apply(null, bytes.subarray(index, index + 0x8000));
      }
      return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
    } catch (error) {
      return "";
    }
  }

  function decodeMessage(encoded) {
    try {
      let base64 = String(encoded || "").replace(/-/g, "+").replace(/_/g, "/");
      while (base64.length % 4) base64 += "=";
      const binary = atob(base64);
      const bytes = Uint8Array.from(binary, (character) => character.charCodeAt(0));
      return new TextDecoder().decode(bytes);
    } catch (error) {
      return "";
    }
  }

  function readStateFromUrl() {
    const params = new URLSearchParams(window.location.search);
    const to = cleanName(params.get("to")) || DEFAULTS.to;
    const from = cleanName(params.get("from")) || DEFAULTS.from;
    let message = DEFAULTS.message;
    if (params.has("m")) {
      const decoded = cleanMessage(decodeMessage(params.get("m")));
      if (decoded) message = decoded;
    } else if (params.has("msg")) {
      const plain = cleanMessage(params.get("msg"));
      if (plain) message = plain;
    }
    return { to, from, message };
  }

  let state = readStateFromUrl();

  function getBaseUrl() {
    if (window.location.protocol === "http:" || window.location.protocol === "https:") {
      let path = window.location.pathname || "/";
      if (/\/index\.html?$/i.test(path)) path = path.replace(/index\.html?$/i, "");
      return window.location.origin + path;
    }
    return CANONICAL_BASE;
  }

  function buildShareUrl(current = state) {
    const params = new URLSearchParams();
    if (current.to !== DEFAULTS.to) params.set("to", current.to);
    if (current.from !== DEFAULTS.from) params.set("from", current.from);
    if (current.message !== DEFAULTS.message) {
      const encoded = encodeMessage(current.message);
      if (encoded) params.set("m", encoded);
    }
    const query = params.toString();
    return getBaseUrl() + (query ? `?${query}` : "");
  }

  function isDefaultGreeting(current = state) {
    return (
      current.to === DEFAULTS.to &&
      current.from === DEFAULTS.from &&
      current.message === DEFAULTS.message
    );
  }

  /* ---------- Liên kết ngắn ----------
     Nội dung cá nhân hoá vẫn nằm trong URL gốc. Khi chia sẻ, URL đó được gửi
     tới is.gd một lần cho mỗi nội dung; kết quả được lưu trong bộ nhớ để các
     lần sao chép / chia sẻ sau dùng lại mà không gọi lại dịch vụ. */
  const SHORT_LINK_CACHE = new Map();
  const SHORT_LINK_PENDING = new Map();

  function isValidShortUrl(value) {
    return /^https:\/\/is\.gd\/[A-Za-z0-9_-]+$/.test(value);
  }

  function requestShortLink(rawUrl) {
    if (SHORT_LINK_CACHE.has(rawUrl)) return Promise.resolve(SHORT_LINK_CACHE.get(rawUrl));
    if (SHORT_LINK_PENDING.has(rawUrl)) return SHORT_LINK_PENDING.get(rawUrl);
    if (rawUrl.length <= 40) {
      SHORT_LINK_CACHE.set(rawUrl, rawUrl);
      return Promise.resolve(rawUrl);
    }

    const endpoint = new URL(SHORTENER_ENDPOINT);
    endpoint.searchParams.set("format", "json");
    endpoint.searchParams.set("url", rawUrl);
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), SHORTENER_TIMEOUT_MS);
    const request = fetch(endpoint.toString(), {
      method: "GET",
      mode: "cors",
      credentials: "omit",
      headers: { Accept: "application/json" },
      referrerPolicy: "no-referrer",
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) throw new Error(`is.gd trả về HTTP ${response.status}`);
        const data = await response.json();
        const shortUrl = typeof data?.shorturl === "string" ? data.shorturl.trim() : "";
        if (data?.errorcode || !isValidShortUrl(shortUrl)) {
          throw new Error(data?.errormessage || "Phản hồi rút gọn không hợp lệ");
        }
        SHORT_LINK_CACHE.set(rawUrl, shortUrl);
        return shortUrl;
      })
      .finally(() => {
        window.clearTimeout(timer);
        SHORT_LINK_PENDING.delete(rawUrl);
      });
    SHORT_LINK_PENDING.set(rawUrl, request);
    return request;
  }

  function shareUrlForDisplay() {
    if (isDefaultGreeting()) return SHORT_HOME_URL;
    const rawUrl = buildShareUrl();
    return SHORT_LINK_CACHE.get(rawUrl) || rawUrl;
  }

  function shareNeedsShortening() {
    return !isDefaultGreeting() && !SHORT_LINK_CACHE.has(buildShareUrl());
  }

  async function resolveShareLink() {
    if (isDefaultGreeting()) return { url: SHORT_HOME_URL, shortened: true };
    const rawUrl = buildShareUrl();
    if (SHORT_LINK_CACHE.has(rawUrl)) {
      const cached = SHORT_LINK_CACHE.get(rawUrl);
      return { url: cached, shortened: cached !== rawUrl };
    }
    try {
      const shortUrl = await requestShortLink(rawUrl);
      if (buildShareUrl() === rawUrl) renderShareUrl();
      return { url: shortUrl, shortened: shortUrl !== rawUrl };
    } catch (error) {
      renderShareUrl();
      return { url: rawUrl, shortened: false };
    }
  }

  function recipientLabel(current = state) {
    return current.to === DEFAULTS.to ? "bạn" : current.to;
  }

  function fromInSentence(current = state) {
    if (current.from === DEFAULTS.from) return current.from.charAt(0).toLowerCase() + current.from.slice(1);
    return current.from;
  }

  function renderMessage(body, text) {
    body.replaceChildren();
    text.split(/\n{2,}/).forEach((block) => {
      const paragraph = document.createElement("p");
      block.split("\n").forEach((line, index) => {
        if (index > 0) paragraph.appendChild(document.createElement("br"));
        paragraph.appendChild(document.createTextNode(line));
      });
      body.appendChild(paragraph);
    });
  }

  /* ---------- Toast ---------- */
  const toast = $("#toast");
  const toastText = $("#toastText");
  let toastTimer = null;

  function showToast(message, duration = 3400) {
    if (!toast || !toastText) return;
    toastText.textContent = message;
    toast.classList.add("is-visible");
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), duration);
  }

  /* ---------- Starfield ---------- */
  function createStarfield(canvas) {
    if (!canvas) return { start() {}, stop() {} };
    const ctx = canvas.getContext("2d");
    if (!ctx) return { start() {}, stop() {} };
    let width = 0, height = 0, dpr = 1, stars = [], shootingStars = [];
    let running = false, frameId = null, lastFrame = 0, nextShootAt = 0;

    function makeStars() {
      const count = clamp(Math.round((width * height) / 7600), 60, 180);
      stars = Array.from({ length: count }, () => {
        const bright = Math.random() > 0.9;
        const tintRoll = Math.random();
        return {
          x: Math.random() * width, y: Math.random() * height,
          radius: bright ? rand(1.15, 1.9) : rand(0.35, 1.05),
          alpha: bright ? rand(0.65, 0.95) : rand(0.2, 0.72),
          phase: rand(0, Math.PI * 2), speed: rand(0.35, 1.35), drift: rand(-0.7, 0.7),
          tint: tintRoll < 0.26 ? "255,226,174" : tintRoll < 0.46 ? "190,211,255" : "255,247,232",
          bright,
        };
      });
    }

    function drawStatic() {
      ctx.clearRect(0, 0, width, height);
      stars.forEach((star) => {
        ctx.beginPath();
        ctx.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${star.tint}, ${star.alpha})`;
        ctx.fill();
      });
    }

    function resize() {
      width = canvas.clientWidth || window.innerWidth;
      height = canvas.clientHeight || window.innerHeight;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      makeStars();
      if (!running) drawStatic();
    }

    function spawnShootingStar(time) {
      const fromLeft = Math.random() < 0.7;
      const angle = fromLeft ? rand(0.32, 0.58) : rand(2.55, 2.82);
      const speed = rand(360, 600);
      shootingStars.push({
        x: fromLeft ? rand(width * 0.08, width * 0.55) : rand(width * 0.55, width * 0.9),
        y: rand(height * 0.06, height * 0.38),
        vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
        bornAt: time, life: rand(0.85, 1.35), length: rand(90, 170),
      });
      nextShootAt = time + rand(3800, 7800);
    }

    function draw(now, delta) {
      ctx.clearRect(0, 0, width, height);
      const seconds = now / 1000;
      stars.forEach((star) => {
        const twinkle = 0.58 + 0.42 * Math.sin(seconds * star.speed + star.phase);
        const alpha = clamp(star.alpha * twinkle, 0.06, 1);
        const x = ((star.x + seconds * star.drift) % (width + 24) + width + 24) % (width + 24) - 12;
        ctx.beginPath();
        ctx.arc(x, star.y, star.radius, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${star.tint}, ${alpha})`;
        ctx.fill();
        if (star.bright) {
          ctx.save();
          ctx.globalAlpha = alpha * 0.55;
          ctx.strokeStyle = `rgb(${star.tint})`;
          ctx.lineWidth = 0.7;
          ctx.beginPath();
          ctx.moveTo(x - star.radius * 4.2, star.y); ctx.lineTo(x + star.radius * 4.2, star.y);
          ctx.moveTo(x, star.y - star.radius * 4.2); ctx.lineTo(x, star.y + star.radius * 4.2);
          ctx.stroke();
          ctx.restore();
        }
      });

      if (now > nextShootAt) spawnShootingStar(now);
      shootingStars = shootingStars.filter((shooting) => {
        const age = (now - shooting.bornAt) / 1000;
        if (age > shooting.life) return false;
        const progress = age / shooting.life;
        shooting.x += shooting.vx * delta;
        shooting.y += shooting.vy * delta;
        const tailX = shooting.x - (shooting.vx / 500) * shooting.length;
        const tailY = shooting.y - (shooting.vy / 500) * shooting.length;
        const fade = Math.sin(Math.min(1, progress) * Math.PI);
        const gradient = ctx.createLinearGradient(shooting.x, shooting.y, tailX, tailY);
        gradient.addColorStop(0, `rgba(255, 247, 230, ${0.9 * fade})`);
        gradient.addColorStop(0.25, `rgba(255, 224, 168, ${0.55 * fade})`);
        gradient.addColorStop(1, "rgba(255, 224, 168, 0)");
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        ctx.strokeStyle = gradient;
        ctx.lineWidth = 1.7;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(shooting.x, shooting.y);
        ctx.lineTo(tailX, tailY);
        ctx.stroke();
        ctx.restore();
        return true;
      });
    }

    function tick(now) {
      if (!running) return;
      const delta = Math.min(0.05, lastFrame ? (now - lastFrame) / 1000 : 0.016);
      lastFrame = now;
      if (!reduceMotion) draw(now, delta);
      frameId = window.requestAnimationFrame(tick);
    }

    function start() {
      if (running) return;
      running = true;
      lastFrame = 0;
      if (reduceMotion) { drawStatic(); running = false; return; }
      nextShootAt = performance.now() + rand(2600, 4800);
      frameId = window.requestAnimationFrame(tick);
    }

    function stop() {
      running = false;
      if (frameId) window.cancelAnimationFrame(frameId);
      frameId = null;
    }

    let resizeTimer = null;
    window.addEventListener("resize", () => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(() => { resize(); if (reduceMotion) drawStatic(); }, 140);
    }, { passive: true });

    resize();
    start();
    return { start, stop };
  }

  /* ---------- Fireworks & confetti ---------- */
  function createFireworks(hero, canvas) {
    if (!hero || !canvas) return { celebrate() {}, volley() {}, start() {}, stop() {} };
    const ctx = canvas.getContext("2d");
    if (!ctx) return { celebrate() {}, volley() {}, start() {}, stop() {} };
    const PALETTE = ["#ffd166", "#ffad5c", "#ff8fa8", "#ff7b9c", "#9ad8ff", "#c8b6ff", "#ffe7b3", "#f4cf87", "#b8f2e6", "#e7b8ff"];
    const CONFETTI_COLORS = ["#f4cf87", "#ffe7b3", "#ff9fae", "#c8b6ff", "#9ad8ff", "#fff3da"];
    let width = 0, height = 0, dpr = 1;
    let rockets = [], sparks = [], confetti = [];
    let running = false, frameId = null, lastFrame = 0, nextLaunchAt = 0;
    let active = false, heroVisible = true, launchIndex = 0, confettiDropped = false;

    function resize() {
      width = hero.clientWidth || window.innerWidth;
      height = hero.clientHeight || window.innerHeight;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      rockets = []; sparks = []; confetti = [];
    }

    function addRocket(delay, explicitX) {
      const safeWidth = Math.max(width, 320);
      const safeHeight = Math.max(height, 480);
      let x;
      if (typeof explicitX === "number") x = explicitX;
      else {
        const side = launchIndex % 2 === 0 ? rand(0.08, 0.34) : rand(0.66, 0.92);
        x = side * safeWidth;
        if (safeWidth < 700) x = rand(0.1, 0.9) * safeWidth;
      }
      launchIndex += 1;
      rockets.push({
        launchAt: performance.now() + delay, x,
        startY: safeHeight * rand(0.82, 0.9), targetY: safeHeight * rand(0.18, 0.38),
        y: 0, prevX: x, prevY: 0, exploded: false,
        color: pick(PALETTE), age: 0, duration: rand(0.72, 1.02), sway: rand(-12, 12),
      });
    }

    function explode(rocket) {
      const count = width < 700 ? 42 : 86;
      const speedScale = clamp(Math.min(width, height) / 700, 0.62, 1.15);
      for (let index = 0; index < count; index += 1) {
        const angle = (Math.PI * 2 * index) / count + rand(-0.1, 0.1);
        const speed = rand(45, 235) * speedScale;
        const life = rand(0.95, 1.95);
        sparks.push({
          x: rocket.x, y: rocket.y, prevX: rocket.x, prevY: rocket.y,
          vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed - rand(0, 18),
          gravity: rand(40, 78), drag: rand(0.9, 0.97), life, maxLife: life,
          color: Math.random() < 0.05 ? "#fff6e5" : Math.random() < 0.18 ? pick(PALETTE) : rocket.color,
          width: rand(1.2, 2.4),
        });
      }
      for (let index = 0; index < 12; index += 1) {
        const angle = rand(0, Math.PI * 2);
        const speed = rand(8, 34);
        const life = rand(0.45, 0.75);
        sparks.push({
          x: rocket.x, y: rocket.y, prevX: rocket.x, prevY: rocket.y,
          vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
          gravity: 12, drag: 0.93, life, maxLife: life, color: "#fff7e6", width: 2.2,
        });
      }
    }

    function dropConfetti() {
      if (confettiDropped) return;
      confettiDropped = true;
      const count = width < 700 ? 32 : 84;
      for (let index = 0; index < count; index += 1) {
        confetti.push({
          x: rand(0, width), y: rand(-height * 0.32, -18), vx: rand(-34, 34), vy: rand(70, 160),
          gravity: rand(24, 52), drag: 0.985, size: rand(4, 8), ratio: rand(0.4, 0.9),
          rotation: rand(0, Math.PI * 2), rotationSpeed: rand(-4, 4),
          wobble: rand(0, Math.PI * 2), wobbleSpeed: rand(2, 5),
          color: pick(CONFETTI_COLORS), life: rand(4.2, 6), maxLife: 6, delay: rand(0, 0.55),
        });
      }
    }

    function update(delta, now) {
      rockets = rockets.filter((rocket) => {
        if (now < rocket.launchAt) return true;
        if (!rocket.exploded && rocket.age === 0) {
          rocket.y = rocket.startY;
          rocket.prevY = rocket.startY;
        }
        rocket.age += delta;
        const progress = Math.min(1, rocket.age / rocket.duration);
        const eased = 1 - Math.pow(1 - progress, 1.8);
        rocket.prevX = rocket.x;
        rocket.prevY = rocket.y;
        rocket.x += Math.sin(progress * Math.PI * 2) * rocket.sway * delta;
        rocket.y = rocket.startY + (rocket.targetY - rocket.startY) * eased;
        if (progress >= 1 && !rocket.exploded) {
          rocket.exploded = true;
          explode(rocket);
          return false;
        }
        return true;
      });

      sparks = sparks.filter((spark) => {
        spark.life -= delta;
        if (spark.life <= 0) return false;
        spark.prevX = spark.x;
        spark.prevY = spark.y;
        const damping = Math.pow(spark.drag, delta * 60);
        spark.vx *= damping;
        spark.vy = spark.vy * damping + spark.gravity * delta;
        spark.x += spark.vx * delta;
        spark.y += spark.vy * delta;
        return spark.y < height + 60;
      });

      confetti = confetti.filter((piece) => {
        piece.delay -= delta;
        if (piece.delay > 0) return true;
        piece.life -= delta;
        if (piece.life <= 0 || piece.y > height + 30) return false;
        piece.wobble += piece.wobbleSpeed * delta;
        piece.vy += piece.gravity * delta;
        piece.vx *= Math.pow(piece.drag, delta * 60);
        piece.x += (piece.vx + Math.sin(piece.wobble) * 26) * delta;
        piece.y += piece.vy * delta;
        piece.rotation += piece.rotationSpeed * delta;
        return true;
      });
    }

    function paint() {
      ctx.clearRect(0, 0, width, height);
      ctx.save();
      ctx.globalCompositeOperation = "lighter";
      ctx.lineCap = "round";

      rockets.forEach((rocket) => {
        if (rocket.age === 0) return;
        ctx.globalAlpha = 0.9;
        ctx.strokeStyle = rocket.color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(rocket.x, rocket.y);
        ctx.lineTo(rocket.x - (rocket.x - rocket.prevX) * 5, rocket.y + 16);
        ctx.stroke();
        ctx.globalAlpha = 1;
        ctx.fillStyle = "#fff8ea";
        ctx.beginPath();
        ctx.arc(rocket.x, rocket.y, 2.1, 0, Math.PI * 2);
        ctx.fill();
      });

      sparks.forEach((spark) => {
        const alpha = clamp(spark.life / spark.maxLife, 0, 1);
        ctx.globalAlpha = Math.pow(alpha, 1.25);
        ctx.strokeStyle = spark.color;
        ctx.lineWidth = spark.width * (0.55 + alpha * 0.55);
        ctx.beginPath();
        ctx.moveTo(spark.prevX, spark.prevY);
        ctx.lineTo(spark.x, spark.y);
        ctx.stroke();
        if (alpha > 0.55) {
          ctx.fillStyle = spark.color;
          ctx.beginPath();
          ctx.arc(spark.x, spark.y, spark.width * 0.72, 0, Math.PI * 2);
          ctx.fill();
        }
      });
      ctx.restore();

      confetti.forEach((piece) => {
        if (piece.delay > 0) return;
        const alpha = clamp(piece.life / 1.2, 0, 1);
        ctx.save();
        ctx.globalAlpha = 0.9 * alpha;
        ctx.translate(piece.x, piece.y);
        ctx.rotate(piece.rotation);
        ctx.fillStyle = piece.color;
        ctx.fillRect(-piece.size / 2, (-piece.size * piece.ratio) / 2, piece.size, piece.size * piece.ratio);
        ctx.restore();
      });
    }

    function tick(now) {
      if (!running) return;
      const delta = Math.min(0.04, lastFrame ? (now - lastFrame) / 1000 : 0.016);
      lastFrame = now;
      if (active && !reduceMotion && now > nextLaunchAt) {
        addRocket(0);
        nextLaunchAt = now + rand(2700, 4400);
      }
      update(delta, now);
      paint();
      if (active && heroVisible && !document.hidden) {
        frameId = window.requestAnimationFrame(tick);
      } else {
        running = false;
        frameId = null;
      }
    }

    function ensureRunning() {
      if (running || !active || !heroVisible || document.hidden || reduceMotion) return;
      running = true;
      lastFrame = 0;
      frameId = window.requestAnimationFrame(tick);
    }

    function celebrate(extra = 0) {
      if (reduceMotion) return;
      active = true;
      const count = 5 + Math.max(0, extra);
      for (let index = 0; index < count; index += 1) addRocket(index * rand(190, 330) + rand(0, 180));
      nextLaunchAt = performance.now() + rand(2600, 3600);
      dropConfetti();
      ensureRunning();
    }

    function volley(count = 5) {
      if (reduceMotion) return;
      active = true;
      for (let index = 0; index < count; index += 1) addRocket(index * rand(170, 300) + rand(0, 120));
      ensureRunning();
    }

    function start() { active = true; ensureRunning(); }
    function stop() {
      running = false;
      if (frameId) window.cancelAnimationFrame(frameId);
      frameId = null;
    }

    let resizeTimer = null;
    window.addEventListener("resize", () => {
      window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(resize, 160);
    }, { passive: true });

    if ("IntersectionObserver" in window) {
      const observer = new IntersectionObserver((entries) => {
        const entry = entries[0];
        heroVisible = entry ? entry.isIntersecting : true;
        if (!heroVisible) stop();
        else if (active) ensureRunning();
      }, { threshold: 0.08 });
      observer.observe(hero);
    }

    document.addEventListener("visibilitychange", () => {
      if (document.hidden) stop();
      else ensureRunning();
    });

    resize();
    return { celebrate, volley, start, stop };
  }

  /* ---------- Background music ---------- */
  function createMusic() {
    const audio = $("#bgMusic");
    const toggle = $("#musicToggle");
    const status = $("#musicStatus");
    const TARGET_VOLUME = 0.72;
    if (!audio || !toggle || !status) {
      return { play: async () => false, pause() {}, toggle() {}, isWanted: () => false };
    }
    let wanted = false, failed = false, fadeFrame = null, fadeToken = 0;

    function cancelFade() {
      fadeToken += 1;
      if (fadeFrame) { window.cancelAnimationFrame(fadeFrame); fadeFrame = null; }
    }

    function fadeTo(target, duration, done) {
      cancelFade();
      const token = fadeToken;
      const from = audio.volume;
      const start = performance.now();
      const step = (now) => {
        if (token !== fadeToken) return;
        const progress = clamp((now - start) / Math.max(16, duration), 0, 1);
        const eased = progress < 0.5 ? 2 * progress * progress : 1 - Math.pow(-2 * progress + 2, 2) / 2;
        audio.volume = clamp(from + (target - from) * eased, 0, 1);
        if (progress < 1) fadeFrame = window.requestAnimationFrame(step);
        else { fadeFrame = null; if (typeof done === "function") done(); }
      };
      fadeFrame = window.requestAnimationFrame(step);
    }

    function updateUI() {
      const playing = wanted && !failed;
      toggle.setAttribute("aria-pressed", playing ? "true" : "false");
      toggle.dataset.state = failed ? "error" : playing ? "playing" : "paused";
      if (failed) {
        status.textContent = "Không có nhạc";
        toggle.setAttribute("aria-label", "Không tải được nhạc nền");
      } else if (playing) {
        status.textContent = "Đang phát";
        toggle.setAttribute("aria-label", `Tạm dừng nhạc nền: ${TRACK_TITLE}`);
      } else {
        status.textContent = "Nhạc nền";
        toggle.setAttribute("aria-label", `Phát nhạc nền: ${TRACK_TITLE}`);
      }
    }

    async function play() {
      if (failed) return false;
      wanted = true;
      updateUI();
      if (!audio.paused) {
        fadeTo(TARGET_VOLUME, 500);
        updateUI();
        return true;
      }
      try {
        cancelFade();
        audio.volume = 0;
        await audio.play();
        if (!wanted) { audio.pause(); updateUI(); return false; }
        fadeTo(TARGET_VOLUME, 1500);
        updateUI();
        return true;
      } catch (error) {
        wanted = false;
        updateUI();
        return false;
      }
    }

    function pause() {
      wanted = false;
      updateUI();
      if (audio.paused) return;
      fadeTo(0, 260, () => { if (!wanted) audio.pause(); });
    }

    async function toggleMusic() {
      if (wanted) { pause(); return; }
      const ok = await play();
      if (!ok) showToast("Chưa thể phát nhạc. Hãy chạm lại vào nút nhạc hoặc kiểm tra âm lượng thiết bị nhé.");
    }

    toggle.addEventListener("click", toggleMusic);
    audio.addEventListener("error", () => { failed = true; wanted = false; updateUI(); });
    audio.addEventListener("pause", () => { if (!wanted) updateUI(); });
    audio.addEventListener("play", () => { if (wanted) updateUI(); });

    document.addEventListener("keydown", (event) => {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey) return;
      if (event.key.toLowerCase() !== "m") return;
      const tag = (event.target && event.target.tagName) || "";
      if (/INPUT|TEXTAREA|SELECT|BUTTON|A/.test(tag) || (event.target && event.target.isContentEditable)) return;
      if (document.querySelector("dialog[open]")) return;
      event.preventDefault();
      toggleMusic();
    });

    updateUI();
    return { play, pause, toggle: toggleMusic, isWanted: () => wanted };
  }

  /* ---------- Countdown ---------- */
  function createCountdown() {
    const countdown = $("#countdown");
    if (!countdown) return { onCrossing() {}, isCelebrating: () => false };
    const label = $("#countdownLabel");
    const note = $("#countdownNote");
    const daysEl = $("#cdDays");
    const hoursEl = $("#cdHours");
    const minutesEl = $("#cdMinutes");
    const secondsEl = $("#cdSeconds");
    let wasCelebrating = null;
    let crossingHandler = null;

    function update() {
      const remaining = NEW_YEAR_TARGET - nowMs();
      const celebrating = remaining <= 0;
      if (celebrating) {
        daysEl.textContent = "00"; hoursEl.textContent = "00";
        minutesEl.textContent = "00"; secondsEl.textContent = "00";
        countdown.classList.add("is-celebrating");
        if (label) label.textContent = "Năm mới 2027 đã gõ cửa";
        if (note) note.textContent = "Chúc mừng năm mới — chúc bạn một khởi đầu thật đẹp.";
        countdown.setAttribute("aria-label", "Năm mới 2027 đã đến. Chúc mừng năm mới!");
      } else {
        const totalSeconds = Math.floor(remaining / 1000);
        const days = Math.floor(totalSeconds / 86400);
        const hours = Math.floor((totalSeconds % 86400) / 3600);
        const minutes = Math.floor((totalSeconds % 3600) / 60);
        const seconds = totalSeconds % 60;
        daysEl.textContent = pad(days); hoursEl.textContent = pad(hours);
        minutesEl.textContent = pad(minutes); secondsEl.textContent = pad(seconds);
        countdown.classList.remove("is-celebrating");
        if (label) label.textContent = "Còn lại trước thềm năm mới";
        if (note) note.textContent = "Đếm từng khoảnh khắc đến 00:00 · 01.01.2027";
        countdown.setAttribute("aria-label", `Còn ${days} ngày ${hours} giờ ${minutes} phút ${seconds} giây nữa là đến năm mới 2027`);
      }
      if (wasCelebrating === false && celebrating && typeof crossingHandler === "function") crossingHandler();
      wasCelebrating = celebrating;
      return celebrating;
    }

    update();
    window.setInterval(update, 500);
    return {
      onCrossing(handler) { crossingHandler = handler; },
      isCelebrating: () => wasCelebrating === true,
    };
  }

  /* ---------- Khởi tạo DOM & các module ---------- */
  const gate = $("#gate");
  const page = $("#page");
  const openGiftBtn = $("#openGift");
  const hero = $(".hero");
  const heroTitle = $("#hero-title");
  const music = createMusic();
  const starfield = createStarfield($("#starfield"));
  const fireworks = createFireworks(hero, $("#fireworks"));
  const countdown = createCountdown();
  let opened = false;

  function openGift() {
    if (opened) return;
    opened = true;
    const musicPromise = music.play();
    if (gate) {
      gate.classList.add("is-leaving");
      gate.setAttribute("aria-hidden", "true");
    }
    if (page) {
      page.removeAttribute("inert");
      page.setAttribute("aria-hidden", "false");
    }
    document.body.classList.remove("is-gate");
    document.body.classList.add("is-open");
    window.scrollTo(0, 0);

    window.setTimeout(() => {
      if (gate) gate.hidden = true;
      if (heroTitle) heroTitle.focus({ preventScroll: true });
    }, reduceMotion ? 280 : 900);

    const openingExtra = window.innerWidth < 700 ? 1 : 4;
    window.setTimeout(() => { fireworks.celebrate(openingExtra); }, reduceMotion ? 60 : 620);

    musicPromise.then((ok) => {
      if (!ok) showToast("Trình duyệt chưa cho phát nhạc. Bạn hãy chạm vào nút nhạc ở góc màn hình nhé.");
    });
  }

  if (gate) gate.addEventListener("click", openGift);
  if (openGiftBtn) {
    openGiftBtn.addEventListener("click", (event) => {
      event.stopPropagation();
      openGift();
    });
  }

  countdown.onCrossing?.(() => {
    if (!opened) return;
    fireworks.volley(7);
    showToast("Năm mới 2027 đã đến! Chúc mừng năm mới ✨", 4800);
  });

  /* ---------- Render nội dung cá nhân hoá ---------- */
  const gateLead = $("#gateLead");
  const heroTo = $("#heroTo");
  const heroFrom = $("#heroFrom");
  const letterTo = $("#letterTo");
  const letterFrom = $("#letterFrom");
  const letterBody = $("#letterBody");
  const shareUrlEl = $("#shareUrl");
  const ogTitle = $("#ogTitle");
  const ogUrl = $("#ogUrl");

  function updateMeta() {
    const baseTitle = "Happy New Year 2027 — Một món quà nhỏ gửi đến bạn";
    const title = state.to !== DEFAULTS.to ? `Happy New Year 2027 — Gửi ${state.to}` : baseTitle;
    document.title = title;
    if (ogTitle) ogTitle.setAttribute("content", title);
    if (ogUrl) ogUrl.setAttribute("content", buildShareUrl());
    const twitterTitle = document.querySelector('meta[name="twitter:title"]');
    if (twitterTitle) twitterTitle.setAttribute("content", title);
  }

  function renderShareUrl() {
    if (!shareUrlEl) return;
    const url = shareUrlForDisplay();
    if (shareUrlEl.textContent !== url) shareUrlEl.textContent = url;
    shareUrlEl.setAttribute("title", url);
  }

  function renderGift() {
    const toLabel = recipientLabel();
    const fromLower = fromInSentence();
    if (gateLead) gateLead.textContent = `Gửi ${toLabel} — từ ${fromLower}.`;
    if (heroTo) heroTo.textContent = `Gửi ${toLabel}`;
    if (heroFrom) heroFrom.textContent = fromLower;
    if (letterTo) letterTo.textContent = state.to === DEFAULTS.to ? "Gửi bạn thân mến," : `Gửi ${state.to},`;
    if (letterFrom) letterFrom.textContent = state.from;
    if (letterBody) renderMessage(letterBody, state.message);
    renderShareUrl();
    updateMeta();
  }

  renderGift();

  /* ---------- Hộp thoại cá nhân hoá ---------- */
  const dialog = $("#customizeDialog");
  const form = $("#customizeForm");
  const toInput = $("#toInput");
  const fromInput = $("#fromInput");
  const msgInput = $("#msgInput");
  const msgCount = $("#msgCount");
  const resetMsgBtn = $("#resetMsg");
  const closeCustomizeBtn = $("#closeCustomize");
  const cancelCustomizeBtn = $("#cancelCustomize");
  const customizeTriggers = [$("#customizeBtn"), $("#customizeFromShare")].filter(Boolean);
  let lastDialogTrigger = null;

  function updateCounter() {
    if (!msgInput || !msgCount) return;
    let value = msgInput.value;
    if (Array.from(value).length > LIMITS.message) {
      value = truncateChars(value, LIMITS.message);
      msgInput.value = value;
    }
    const length = Array.from(value).length;
    msgCount.textContent = `${length}/${LIMITS.message}`;
    msgCount.classList.toggle("is-near", length > LIMITS.message - 40);
  }

  function openCustomize(trigger) {
    if (!dialog || dialog.open) return;
    lastDialogTrigger = trigger || document.activeElement;
    toInput.value = state.to === DEFAULTS.to ? "" : state.to;
    fromInput.value = state.from === DEFAULTS.from ? "" : state.from;
    msgInput.value = state.message;
    updateCounter();
    document.documentElement.classList.add("has-dialog");
    dialog.showModal();
    window.requestAnimationFrame(() => { toInput.focus({ preventScroll: true }); });
  }

  function closeCustomize() {
    if (!dialog || !dialog.open) return;
    dialog.close();
  }

  customizeTriggers.forEach((trigger) => {
    trigger.addEventListener("click", (event) => {
      event.preventDefault();
      openCustomize(trigger);
    });
  });
  closeCustomizeBtn?.addEventListener("click", closeCustomize);
  cancelCustomizeBtn?.addEventListener("click", closeCustomize);
  dialog?.addEventListener("click", (event) => { if (event.target === dialog) closeCustomize(); });
  dialog?.addEventListener("close", () => {
    document.documentElement.classList.remove("has-dialog");
    if (lastDialogTrigger && typeof lastDialogTrigger.focus === "function") {
      lastDialogTrigger.focus({ preventScroll: true });
    }
  });
  msgInput?.addEventListener("input", updateCounter);
  resetMsgBtn?.addEventListener("click", () => {
    if (!msgInput) return;
    msgInput.value = DEFAULTS.message;
    updateCounter();
    msgInput.focus();
  });

  form?.addEventListener("submit", (event) => {
    event.preventDefault();
    state = {
      to: cleanName(toInput.value) || DEFAULTS.to,
      from: cleanName(fromInput.value) || DEFAULTS.from,
      message: cleanMessage(msgInput.value) || DEFAULTS.message,
    };
    try { window.history.replaceState(null, "", buildShareUrl(state)); } catch (error) { /* bỏ qua */ }
    renderGift();
    /* Tạo sẵn liên kết ngắn để nút sao chép / chia sẻ dùng được ngay. */
    void resolveShareLink();
    closeCustomize();
    showToast("Thiệp đã được cá nhân hoá ✨ Giờ bạn có thể sao chép hoặc chia sẻ liên kết.");
    window.setTimeout(() => {
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
      fireworks.volley(2);
    }, 180);
  });

  /* ---------- Chia sẻ & sao chép ---------- */
  const heroShareBtn = $("#heroShare");
  const shareNativeBtn = $("#shareNative");
  const copyLinkBtn = $("#copyLink");
  const copyLinkLabel = $("#copyLinkLabel");
  const copyLinkIcon = $("#copyLinkIcon");
  let copyResetTimer = null;

  function setSharePending(pending) {
    if (copyLinkBtn) {
      copyLinkBtn.classList.toggle("is-loading", pending);
      copyLinkBtn.setAttribute("aria-busy", pending ? "true" : "false");
    }
    if (copyLinkLabel) copyLinkLabel.textContent = pending ? "Đang rút gọn…" : "Sao chép";
    if (shareUrlEl) shareUrlEl.setAttribute("aria-busy", pending ? "true" : "false");
  }

  async function copyTextToClipboard(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (error) { /* fallback bên dưới */ }
    try {
      const helper = document.createElement("textarea");
      helper.value = text;
      helper.setAttribute("readonly", "");
      helper.style.position = "fixed";
      helper.style.top = "-9999px";
      helper.style.left = "-9999px";
      helper.style.opacity = "0";
      document.body.appendChild(helper);
      helper.focus();
      helper.select();
      helper.setSelectionRange(0, text.length);
      const succeeded = document.execCommand("copy");
      helper.remove();
      return succeeded;
    } catch (error) { return false; }
  }

  function setCopiedFeedback(copied) {
    if (!copyLinkBtn) return;
    copyLinkBtn.classList.toggle("is-copied", copied);
    if (copyLinkLabel) copyLinkLabel.textContent = copied ? "Đã sao chép" : "Sao chép";
    if (copyLinkIcon) {
      const use = copyLinkIcon.querySelector("use");
      if (use) use.setAttribute("href", copied ? "#i-check" : "#i-copy");
    }
    window.clearTimeout(copyResetTimer);
    if (copied) copyResetTimer = window.setTimeout(() => setCopiedFeedback(false), 2600);
  }

  async function copyShareLink() {
    setCopiedFeedback(false);
    const needsShortening = shareNeedsShortening();
    if (needsShortening) {
      setSharePending(true);
      showToast("Đang tạo liên kết ngắn…", 15000);
    }
    let result;
    try {
      result = await resolveShareLink();
    } finally {
      if (needsShortening) setSharePending(false);
    }
    const ok = await copyTextToClipboard(result.url);
    if (ok) {
      setCopiedFeedback(true);
      showToast(result.shortened ? "Đã sao chép liên kết ngắn — giờ bạn chỉ cần gửi đi thôi!" : "Đã sao chép liên kết đầy đủ — giờ bạn chỉ cần gửi đi thôi!");
    } else if (needsShortening && result.shortened) {
      showToast("Liên kết ngắn đã sẵn sàng. Hãy chạm “Sao chép” thêm lần nữa nhé.", 5200);
    } else {
      showToast("Không thể tự động sao chép. Bạn hãy chọn liên kết trong ô và sao chép thủ công nhé.");
    }
  }

  async function shareGift() {
    const needsShortening = shareNeedsShortening();
    if (needsShortening) {
      setSharePending(true);
      showToast("Đang tạo liên kết ngắn…", 15000);
    }
    let result;
    try {
      result = await resolveShareLink();
    } finally {
      if (needsShortening) setSharePending(false);
    }
    const url = result.url;
    const text = `Một món quà nhỏ gửi đến ${recipientLabel()}: Happy New Year 2027 ✨`;
    if (typeof navigator.share === "function") {
      try {
        await navigator.share({ title: "Happy New Year 2027", text, url });
        return;
      } catch (error) {
        if (error && error.name === "AbortError") return;
      }
    }
    const ok = await copyTextToClipboard(url);
    if (ok) {
      setCopiedFeedback(true);
      showToast(result.shortened ? "Đã sao chép liên kết ngắn — bạn có thể gửi ngay cho người thương!" : "Đã sao chép liên kết đầy đủ — bạn có thể gửi ngay cho người thương!");
    } else if (needsShortening && result.shortened) {
      showToast("Liên kết ngắn đã sẵn sàng. Hãy chạm “Chia sẻ ngay” hoặc “Sao chép” thêm lần nữa nhé.", 5200);
    } else {
      showToast("Thiết bị chưa hỗ trợ chia sẻ nhanh. Bạn hãy sao chép liên kết trong ô bên dưới nhé.");
    }
  }

  copyLinkBtn?.addEventListener("click", copyShareLink);
  shareNativeBtn?.addEventListener("click", shareGift);
  heroShareBtn?.addEventListener("click", shareGift);

  /* ---------- Reveal khi cuộn ---------- */
  const revealElements = $$(".reveal");
  if ("IntersectionObserver" in window && revealElements.length) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
    revealElements.forEach((element) => revealObserver.observe(element));
  } else {
    revealElements.forEach((element) => element.classList.add("is-visible"));
  }
  reduceMotionQuery.addEventListener?.("change", (event) => {
    if (event.matches) revealElements.forEach((element) => element.classList.add("is-visible"));
  });

  /* ---------- Header khi cuộn ---------- */
  const header = $("#siteHeader");
  function updateHeader() {
    if (!header) return;
    const scrolled = window.scrollY > 24;
    header.classList.toggle("is-scrolled", scrolled);
    document.body.classList.toggle("is-scrolled", scrolled);
  }
  window.addEventListener("scroll", updateHeader, { passive: true });
  updateHeader();

  /* ---------- Ánh sáng theo con trỏ trên thẻ điều ước ---------- */
  if (window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
    $$(".wish-card").forEach((card) => {
      card.addEventListener("pointermove", (event) => {
        const rect = card.getBoundingClientRect();
        card.style.setProperty("--mx", `${event.clientX - rect.left}px`);
        card.style.setProperty("--my", `${event.clientY - rect.top}px`);
      });
    });
  }

  window.addEventListener("pagehide", () => {
    starfield.stop();
    fireworks.stop();
    music.pause();
  });
})();
