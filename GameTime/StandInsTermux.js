#!/usr/bin/env node
// StandInsTermux.js | Stand-in-style 1x real-time Discord Game Time idler (Termux & Windows) | Node 22+ | no dependencies

const fs = require("fs");
const os = require("os");
const path = require("path");
const crypto = require("crypto");
const readline = require("readline");
const { spawn, execSync } = require("child_process");

const STATE_DIR = process.env.GAMETIME_STATE_FILE ? path.dirname(process.env.GAMETIME_STATE_FILE) : "";

// ───────────── CONFIG ─────────────
const CONFIG = {
  TOKEN: process.env.DISCORD_TOKEN || "",
  BADGEMAXXER_MODE: process.env.BADGEMAXXER_MODE === "1",
  SESSION_FILE: path.join(__dirname, "..", "session.json"),
  CATALOG_CACHE_FILE: STATE_DIR ? path.join(STATE_DIR, "gametime_mobile_catalog.json") : path.join(os.homedir(), ".toker-catalog.json"),
  STATE_FILE: process.env.GAMETIME_STATE_FILE || path.join(os.homedir(), ".toker-gametime2-state.json"),
  DEFAULT_GAMES: 3,                     // BadgeMaxxer Stand-ins default: 3 games
  DEFAULT_HOURS_PER_GAME: 10,           // BadgeMaxxer Stand-ins default: 10h each
  STATUS: "online",                     // online | idle | dnd (never invisible, or Discord drops hours)
  HEARTBEAT_MS: 5 * 60 * 1000,          // 5-minute running_game_heartbeat interval
  INITIAL_DELAY_MS: 15 * 1000,          // wait 15s after launch before initial heartbeat
  BADGE_POLL_MS: 25 * 60 * 1000,        // check /users/@me/badges every 25 min
  WAKE_LOCK: true,
  LOCALE: "en-US",
  DESKTOP_PROFILE_URL: "https://cordapi.dolfi.es/api/v2/properties/windows",
  DESKTOP_CACHE_FILE: STATE_DIR ? path.join(STATE_DIR, "gametime_mobile_desktop.json") : path.join(os.homedir(), ".toker-desktop.json"),
  DESKTOP_CACHE_H: 24,
};
// ──────────────────────────────────

const API = "https://discord.com/api/v9";
const FALLBACK_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) discord/1.0.9253 Chrome/148.0.7778.280 Electron/42.7.1 Safari/537.36";
const C = { dim: "\x1b[2m", yel: "\x1b[33m", grn: "\x1b[32m", red: "\x1b[31m", off: "\x1b[0m" };
const log = (tag, msg, col = "") => console.log(`${col}  ${new Date().toTimeString().slice(0, 8)} ${tag} · ${msg}${col ? C.off : ""}`);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const fmtDur = (ms) => {
  const s = Math.max(0, Math.floor(ms / 1000));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
  return `${String(h).padStart(2, "0")}h:${String(m).padStart(2, "0")}m:${String(sec).padStart(2, "0")}s`;
};

const LAUNCH_ID = crypto.randomUUID();
const LAUNCH_SIG = crypto.randomUUID();
const HEARTBEAT_SESSION = crypto.randomUUID();
let DESK = null;

async function loadDesktop() {
  try {
    const c = JSON.parse(fs.readFileSync(CONFIG.DESKTOP_CACHE_FILE, "utf8"));
    if (Date.now() - c.at < CONFIG.DESKTOP_CACHE_H * 3600000 && c.props && c.props.browser_user_agent) {
      DESK = c.props;
      return;
    }
  } catch {}
  try {
    const res = await fetch(CONFIG.DESKTOP_PROFILE_URL, {
      method: "POST",
      headers: { "content-type": "application/json", "user-agent": FALLBACK_UA },
      body: "{}",
      signal: AbortSignal.timeout(10000),
    });
    if (res.ok) {
      const p = (await res.json()).properties;
      if (p && p.browser_user_agent) {
        DESK = p;
        try { fs.writeFileSync(CONFIG.DESKTOP_CACHE_FILE, JSON.stringify({ props: p, at: Date.now() })); } catch {}
      }
    }
  } catch {}
}

function superPropsObj() {
  const raw = DESK || {};
  return {
    os: "Windows",
    browser: "Discord Client",
    release_channel: raw.release_channel || "stable",
    client_version: raw.client_version || "1.0.9253",
    os_version: raw.os === "Windows" && raw.os_version ? raw.os_version : "10.0.26200",
    os_arch: "x64",
    app_arch: "x64",
    system_locale: CONFIG.LOCALE,
    has_client_mods: false,
    browser_user_agent: raw.browser_user_agent || FALLBACK_UA,
    browser_version: raw.browser_version || "42.7.1",
    os_sdk_version: raw.os_sdk_version || "26200",
    client_build_number: raw.client_build_number || 594031,
    native_build_number: raw.native_build_number || 88414,
    client_event_source: null,
    client_app_state: "focused",
    client_launch_id: LAUNCH_ID,
    launch_signature: LAUNCH_SIG,
    client_heartbeat_session_id: HEARTBEAT_SESSION,
  };
}

function makeHeaders(token) {
  const sp = superPropsObj();
  return {
    authorization: token,
    "content-type": "application/json",
    "user-agent": sp.browser_user_agent,
    "x-super-properties": Buffer.from(JSON.stringify(sp)).toString("base64"),
    "x-discord-locale": CONFIG.LOCALE,
    origin: "https://discord.com",
    referer: "https://discord.com/channels/@me",
  };
}

function makeFingerprint(uid) {
  const sha = (s) => crypto.createHash("sha256").update(s).digest();
  const buf = Buffer.alloc(146);
  buf[0] = 1;
  buf[1] = 1;
  buf.writeBigUInt64LE(65432100n, 2);
  buf.writeUInt32LE(1690000000, 10);
  sha(crypto.randomUUID() + uid).copy(buf, 18);
  sha("pe_header_" + uid).copy(buf, 50);
  sha("pe_section_" + uid).copy(buf, 82);
  sha("pe_cert_" + uid).copy(buf, 114);
  const key = sha(uid + "https://discord.com/careers");
  for (let i = 1; i < buf.length; i++) buf[i] ^= key[(i - 1) & 31];
  return buf.toString("base64");
}

let wakeProc = null;
function startWakeLock() {
  if (!CONFIG.WAKE_LOCK) return;
  if (process.platform === "win32") {
    try {
      const ps = "$sig='[DllImport(\"kernel32.dll\")] public static extern uint SetThreadExecutionState(uint esFlags);'; $k=Add-Type -MemberDefinition $sig -Name Win32Wake -Namespace GameTimeWake -PassThru; $k::SetThreadExecutionState(0x80000001)|Out-Null; [Console]::In.ReadLine()|Out-Null";
      wakeProc = spawn("powershell.exe", ["-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden", "-Command", ps], { stdio: ["pipe", "ignore", "ignore"], windowsHide: true });
      wakeProc.on("error", () => { wakeProc = null; });
    } catch {}
  } else {
    try { execSync("termux-wake-lock", { stdio: "ignore" }); } catch {}
  }
}
function stopWakeLock() {
  if (!CONFIG.WAKE_LOCK) return;
  if (process.platform === "win32") {
    if (wakeProc) { try { wakeProc.stdin.end(); } catch {} try { wakeProc.kill(); } catch {} wakeProc = null; }
  } else {
    try { execSync("termux-wake-unlock", { stdio: "ignore" }); } catch {}
  }
}

function ask(question) {
  if (process.stdin.readableEnded) { console.log(question); return Promise.resolve(""); }
  if (process.stdin.isTTY) process.stdin.setRawMode(false);
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  return new Promise((res) => {
    let answered = false;
    rl.on("SIGINT", () => {
      rl.close();
      if (process.listenerCount("SIGINT")) process.emit("SIGINT", "SIGINT");
      else { stopWakeLock(); process.exit(130); }
    });
    rl.on("close", () => { if (!answered) { answered = true; res(""); } });
    rl.question(question, (ans) => { answered = true; rl.close(); res(ans.trim()); });
  });
}

function loadState() {
  try {
    const d = JSON.parse(fs.readFileSync(CONFIG.STATE_FILE, "utf8"));
    return { completedIds: [], queue: [], idx: 0, elapsedMs: 0, targetMs: 0, ...d };
  } catch {
    return { completedIds: [], queue: [], idx: 0, elapsedMs: 0, targetMs: 0 };
  }
}
function saveState(st) {
  try { fs.writeFileSync(CONFIG.STATE_FILE, JSON.stringify(st, null, 2)); } catch {}
}

function createGateway(token) {
  let ws = null, hbTimer = null, hbFirst = null, retry = null;
  let seq = null, sid = null, resumeUrl = null, acked = true, want = true, tries = 0, fatalCode = 0;
  let isReady = false, waiters = [];
  const activities = new Map();
  const send = (op, d) => { if (ws && ws.readyState === 1) ws.send(JSON.stringify({ op, d })); };
  const presence = () => ({ status: CONFIG.STATUS, since: 0, activities: [...activities.values()], afk: false });
  const stopBeat = () => { clearTimeout(hbFirst); clearInterval(hbTimer); hbFirst = hbTimer = null; };
  const settle = (v) => { const w = waiters; waiters = []; w.forEach((f) => f(v)); };

  function beat(sock) {
    if (sock !== ws) return;
    if (!acked) { try { sock.close(4000); } catch {} return; }
    acked = false;
    send(1, seq);
  }
  function connect() {
    clearTimeout(retry);
    if (ws) { try { ws.close(1000); } catch {} ws = null; }
    const resuming = false; // always perform a full fresh reconnect
    const sock = new WebSocket(resuming ? `${resumeUrl}/?v=9&encoding=json` : "wss://gateway.discord.gg/?v=9&encoding=json");
    ws = sock;
    sock.onmessage = (ev) => {
      if (sock !== ws) return;
      let m; try { m = JSON.parse(ev.data); } catch { return; }
      if (m.s != null) seq = m.s;
      if (m.op === 10) {
        const iv = m.d.heartbeat_interval;
        acked = true; stopBeat();
        hbFirst = setTimeout(() => { beat(sock); hbTimer = setInterval(() => beat(sock), iv); }, iv * Math.random());
        if (resuming) send(6, { token, session_id: sid, seq });
        else send(2, { token, capabilities: 16381, properties: superPropsObj(), presence: presence(), compress: false, client_state: { guild_versions: {} } });
      } else if (m.op === 11) acked = true;
      else if (m.op === 1) send(1, seq);
      else if (m.op === 7) { try { sock.close(4000); } catch {} }
      else if (m.op === 9) { if (!m.d) { sid = null; seq = null; } try { sock.close(4000); } catch {} }
      else if (m.op === 0 && (m.t === "READY" || m.t === "RESUMED")) {
        if (m.t === "READY") { sid = m.d.session_id; resumeUrl = m.d.resume_gateway_url; }
        tries = 0; isReady = true; settle(true);
        if (activities.size) send(3, presence());
        log("gateway", m.t === "READY" ? "connected" : "resumed", C.grn);
        if (activities.size) send(3, presence());
      }
    };
    sock.onerror = () => {};
    sock.onclose = (ev) => {
      if (sock !== ws) return;
      ws = null; stopBeat(); isReady = false;
      if (!want) return;
      if ([4004, 4010, 4011, 4012, 4013, 4014].includes(ev.code)) { want = false; fatalCode = ev.code; settle(false); log("gateway", `closed ${ev.code}, not retrying`, C.red); return; }
      sid = null; seq = null; resumeUrl = null; activities.size && log('gateway', `disconnected (code ${ev.code}), will do full reconnect`, C.yel);
      tries++;
      const waitMs = Math.min(30000, 2000 * tries) + Math.random() * 2000;
      if (tries === 1 || tries % 5 === 0) log("gateway", `reconnecting (attempt ${tries})...`, C.yel);
      retry = setTimeout(connect, waitMs);
    };
  }
  connect();
  return {
    isUp: () => isReady,
    fatal: () => fatalCode,
    sid: () => sid,
    ready: (ms = 15000) => isReady ? Promise.resolve(true) : new Promise((res) => {
      const fin = (v) => { clearTimeout(t); res(v); };
      const t = setTimeout(() => { waiters = waiters.filter((w) => w !== fin); res(false); }, ms);
      waiters.push(fin);
    }),
    setGame: (game, startedAt) => {
      activities.clear();
      if (game) activities.set(game.id, { name: game.name, type: 0, application_id: game.id, timestamps: { start: startedAt } });
      send(3, presence());
    },
    stop: () => {
      want = false; clearTimeout(retry); stopBeat(); isReady = false; settle(false);
      activities.clear(); send(3, presence());
      const s = ws; ws = null;
      if (s) { try { s.close(1000); } catch {} }
    },
  };
}


const LOGIN_TOKEN_SNIPPET = "copy(((w=webpackChunkdiscord_app).push([[Symbol()],{},o=>{try{Object.values(o.c).some(e=>e.exports?.setToken&&(w.t=e.exports.getToken()))}catch{}}]),w.t))";
const LOGIN_TOKEN_SHAPE = /^[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{20,}$/;
const LOGIN_PASTE_NOISE = /\x1b\[20[01]~|[\u200b-\u200d\u2060\ufeff]/g;
const loginUnq = (v) => String(v).replace(/^["'`\s]+|["'`\s]+$/g, "");
const loginSnow = (t) => { try { return Buffer.from(String(t).split(".")[0], "base64").toString("utf8"); } catch { return ""; } };
const PY_HTTP = [
  "import json, sys, urllib.request, urllib.error",
  "p = json.loads(sys.stdin.read())",
  "b = p.get('body')",
  "data = b.encode('utf-8') if b is not None else None",
  "req = urllib.request.Request(p['url'], data=data, method=p.get('method','GET'), headers=p.get('headers') or {})",
  "try:",
  "    with urllib.request.urlopen(req, timeout=int(p.get('timeout',20))) as r:",
  "        raw, st, ck = r.read().decode('utf-8','replace'), r.status, r.headers.get_all('Set-Cookie') or []",
  "except urllib.error.HTTPError as e:",
  "    raw, st, ck = e.read().decode('utf-8','replace'), e.code, e.headers.get_all('Set-Cookie') or []",
  "print(json.dumps({'status': st, 'raw': raw, 'setCookie': ck}))",
].join("\n");
let _pyBin;
function findPy() {
  if (_pyBin !== undefined) return _pyBin;
  const { execFileSync } = require("child_process");
  for (const bin of ["python3", "python"]) {
    try { execFileSync(bin, ["--version"], { stdio: "ignore", timeout: 2000 }); return (_pyBin = bin); } catch {}
  }
  return (_pyBin = null);
}
function cleanLoginToken(raw) {
  let v = loginUnq(String(raw).replace(LOGIN_PASTE_NOISE, ""));
  v = loginUnq(v.replace(/^(authorization\s*:\s*|bearer\s+)/i, ""));
  if (v.includes("webpackChunk") || v.startsWith("copy(")) return { err: "that is the console snippet, not the token. run it in the discord console first, then paste the token it copied" };
  if (!LOGIN_TOKEN_SHAPE.test(v) || !/^\d+$/.test(loginSnow(v))) return { err: "that does not look like a discord token (three parts separated by dots, no spaces)" };
  return { val: v };
}
function askHidden(q) {
  if (process.stdin.isTTY) process.stdin.setRawMode(false);
  return new Promise((res) => {
    const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
    const orig = rl._writeToOutput.bind(rl);
    let hide = false;
    rl._writeToOutput = (c) => { if (!hide) orig(c); };
    rl.question(q, (a) => { hide = false; rl.close(); process.stdout.write("\n"); res(a.trim()); });
    hide = true;
  });
}
function writeClip(text) {
  const tries = process.platform === "win32" ? ["clip"] : process.platform === "darwin" ? ["pbcopy"] : ["termux-clipboard-set", "wl-copy", "xclip -selection clipboard", "xsel --clipboard --input"];
  for (const cmd of tries) { try { execSync(cmd, { input: text, stdio: ["pipe", "ignore", "ignore"], timeout: 3000 }); return true; } catch {} }
  return false;
}
function openUrl(url) {
  try {
    const [cmd, args] = process.platform === "win32" ? ["cmd", ["/c", "start", "", url]] : process.platform === "darwin" ? ["open", [url]] : process.env.TERMUX_VERSION ? ["termux-open-url", [url]] : ["xdg-open", [url]];
    const pr = spawn(cmd, args, { stdio: "ignore", detached: true, windowsHide: true }); pr.on("error", () => {}); pr.unref();
  } catch {}
}
function httpReq(method, url, headers, body, timeoutMs = 20000) {
  const py = findPy();
  if (py) {
    const out = require("child_process").execFileSync(py, ["-c", PY_HTTP], {
      input: JSON.stringify({ method, url, headers, body: body ?? null, timeout: Math.ceil(timeoutMs / 1000) }),
      encoding: "utf8", timeout: timeoutMs + 5000, maxBuffer: 4 * 1024 * 1024,
    });
    const res = JSON.parse(out);
    let json = {}; try { json = JSON.parse(res.raw); } catch {}
    return Promise.resolve({ status: res.status, setCookie: res.setCookie || [], body: json && typeof json === "object" && !Array.isArray(json) ? json : {} });
  }
  return new Promise((resolve, reject) => {
    const u = new URL(url), data = body != null ? Buffer.from(body) : null, h = Object.assign({}, headers);
    if (data) h["content-length"] = String(data.length);
    const req = require("https").request({ hostname: u.hostname, path: u.pathname + u.search, method, headers: h, timeout: timeoutMs }, (res) => {
      let raw = ""; res.on("data", (c) => (raw += c));
      res.on("end", () => { let json = {}; try { json = JSON.parse(raw); } catch {} resolve({ status: res.statusCode, setCookie: res.headers["set-cookie"] || [], body: json && typeof json === "object" && !Array.isArray(json) ? json : {} }); });
    });
    req.on("timeout", () => req.destroy(new Error("timeout"))); req.on("error", reject);
    if (data) req.write(data); req.end();
  });
}
function loginErrText(status, body) {
  const out = [], walk = (n) => { if (Array.isArray(n)) n.forEach(walk); else if (n && typeof n === "object") { if (typeof n.message === "string" && n.message) out.push(n.message); Object.values(n).forEach((v) => v && typeof v === "object" && walk(v)); } };
  walk((body && body.errors) || {});
  const t = [...new Set(out)].join("; ") || String((body && body.message) || "");
  if (status === 429) return body && body.retry_after ? "rate limited, wait " + Math.ceil(body.retry_after) + "s" : "rate limited";
  return t || (status === 403 ? "blocked (HTTP 403, cloudflare). try pasting a token" : "refused (HTTP " + status + ")");
}
function solveCaptcha(sitekey, rqdata, timeoutMs = 240000) {
  return new Promise((resolve) => {
    const js = (v) => JSON.stringify(v).replace(/<\//g, "<\\/");
    const page = Buffer.from("<!doctype html><meta charset=utf-8><title>Captcha</title><body style=\"font-family:sans-serif;background:#111;color:#eee;display:flex;align-items:center;justify-content:center;height:100vh;margin:0\"><div><div id=c></div><p id=m>Solve the captcha.</p></div><script>var KEY=" + js(sitekey) + ",DATA=" + js(rqdata || "") + ";function ready(){var id=hcaptcha.render('c',{sitekey:KEY,theme:'dark',callback:function(t){fetch('/token',{method:'POST',body:JSON.stringify({token:t})}).then(function(){document.getElementById('m').textContent='Done, you can close this tab.'})}});if(DATA){try{hcaptcha.setData(id,{rqdata:DATA})}catch(e){}}}</script><script src=\"https://js.hcaptcha.com/1/api.js?render=explicit&onload=ready\" async defer></script>");
    let done = false, timer = null;
    const srv = require("http").createServer((req, res) => {
      if (req.method === "POST" && req.url === "/token") { let d = ""; req.on("data", (c) => { if (d.length < 16384) d += c; }); req.on("end", () => { res.writeHead(204); res.end(); try { const t = String(JSON.parse(d).token || ""); if (t) fin(t); } catch {} }); return; }
      res.writeHead(200, { "content-type": "text/html; charset=utf-8", "content-length": page.length }); res.end(page);
    });
    const fin = (tok) => { if (done) return; done = true; clearTimeout(timer); try { srv.close(); } catch {} resolve(tok || ""); };
    srv.on("error", () => fin(""));
    srv.listen(0, "127.0.0.1", () => { const url = "http://127.0.0.1:" + srv.address().port + "/"; log("login", "captcha: open " + url + " in a browser", C.yel); openUrl(url); timer = setTimeout(() => fin(""), timeoutMs); });
  });
}
async function emailLogin() {
  log("login", "email/password go to discord only and are never saved (only the token is saved)", C.dim);
  const email = await ask("Email: "); if (!email) return "";
  const password = await askHidden("Password (hidden): "); if (!password) return "";
  log("login", "logging in...");
  const sp = superPropsObj();
  const base = { "content-type": "application/json", origin: "https://discord.com", referer: "https://discord.com/login", "user-agent": sp.browser_user_agent, "x-super-properties": Buffer.from(JSON.stringify(sp)).toString("base64"), "x-discord-locale": CONFIG.LOCALE, "accept-language": "en-US,en;q=0.9" };
  try { const cr = await httpReq("GET", "https://discord.com/app", { "user-agent": sp.browser_user_agent }, null, 15000); const ck = cr.setCookie.map((c) => c.split(";")[0].trim()).filter((c) => c.includes("=")).join("; "); if (ck) base.cookie = ck; } catch {}
  try { const fh = Object.assign({}, base); delete fh["content-type"]; const fr = await httpReq("GET", API + "/experiments", fh, null, 15000); if (fr.body && fr.body.fingerprint) base["x-fingerprint"] = String(fr.body.fingerprint); } catch {}
  const payload = { login: email, password, undelete: false, login_source: null, gift_code_sku_id: null };
  let r; try { r = await httpReq("POST", API + "/auth/login", base, JSON.stringify(payload)); } catch (e) { log("login", "network error: " + e.message, C.red); return ""; }
  if (r.body && "captcha_key" in r.body && r.body.captcha_sitekey) {
    if (String(r.body.captcha_service || "hcaptcha") !== "hcaptcha") { log("login", "unsupported captcha, paste a token instead", C.red); return ""; }
    const solved = await solveCaptcha(String(r.body.captcha_sitekey), String(r.body.captcha_rqdata || "")); if (!solved) { log("login", "captcha timed out", C.red); return ""; }
    const extra = { "x-captcha-key": solved }; if (r.body.captcha_rqtoken) extra["x-captcha-rqtoken"] = String(r.body.captcha_rqtoken);
    try { r = await httpReq("POST", API + "/auth/login", Object.assign({}, base, extra), JSON.stringify(payload)); } catch (e) { log("login", "network error: " + e.message, C.red); return ""; }
  }
  if (r.body && r.body.mfa && r.body.ticket) {
    if (!r.body.totp) { log("login", "2FA without authenticator app (SMS/key) unsupported, paste a token", C.red); return ""; }
    const ticket = String(r.body.ticket); let ok = false;
    for (let i = 0; i < 3; i++) {
      const code = (await ask("2FA code (6 digits): ")).replace(/\D/g, "");
      if (code.length !== 6) { log("login", "must be 6 digits", C.red); continue; }
      try { r = await httpReq("POST", API + "/auth/mfa/totp", base, JSON.stringify({ code, ticket, login_source: null, gift_code_sku_id: null })); } catch (e) { log("login", "network error: " + e.message, C.red); return ""; }
      if (r.body && r.body.token) { ok = true; break; }
      log("login", loginErrText(r.status, r.body), C.red);
    }
    if (!ok) return "";
  }
  const raw = String((r.body && r.body.token) || "");
  if (!raw) { log("login", loginErrText(r.status, r.body), C.red); return ""; }
  const c = cleanLoginToken(raw); if (!c.val) { log("login", c.err, C.red); return ""; }
  log("login", "logged in, token received", C.grn);
  return c.val;
}
async function promptLogin() {
  console.log("\nLog in:\n  [1] Email and password\n  [2] Paste a token\n  [3] Get token from console snippet");
  const pick = (await ask("Pick # [1]: ")) || "1";
  if (pick === "1") return await emailLogin();
  if (pick === "3") {
    console.log(writeClip(LOGIN_TOKEN_SNIPPET)
      ? "Snippet copied. Open Discord in a browser -> F12 -> Console -> paste (type 'allow pasting' if asked), then paste the token below."
      : "Copy this snippet, run it in Discord browser Console (F12 -> Console), then paste the token below:\n" + LOGIN_TOKEN_SNIPPET);
  }
  const raw = await ask("Paste Discord token: ");
  if (!raw) return "";
  const c = cleanLoginToken(raw);
  if (!c.val) { log("login", c.err, C.red); return ""; }
  return c.val;
}

function readMainSessionToken() {
  if (!fs.existsSync(CONFIG.SESSION_FILE)) return "";
  try {
    const raw = fs.readFileSync(CONFIG.SESSION_FILE, "utf8").replace(/^\uFEFF/, "");
    const data = JSON.parse(raw);
    const stored = String((data && data.token) || "").trim();
    if (!stored) return "";
    if (/^[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{20,}$/.test(stored)) return stored;
    try {
      const libDir = path.join(__dirname, "..", "lib");
      return require("child_process").execFileSync(
        "python3",
        ["-c", 'import sys; sys.path.insert(0, sys.argv[1]); import secret_store; print(secret_store.reveal("token", sys.argv[2]) or "", end="")', libDir, stored],
        { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }
      ).trim();
    } catch {
      return "";
    }
  } catch {
    return "";
  }
}

async function main() {
  if (typeof WebSocket === "undefined") {
    console.error("Node 22+ is required for built-in WebSocket support.");
    process.exit(1);
  }
  startWakeLock();
  await loadDesktop();

  if (CONFIG.BADGEMAXXER_MODE) {
    console.log(`${C.yel}  ────────────────────────────────────────────────────────────${C.off}`);
    console.log(`${C.yel}  BadgeMaxxer · Mobile Stand-ins${C.off} ${C.dim}(1x real-time · 24h/day cap)${C.off}`);
    console.log(`${C.yel}  ────────────────────────────────────────────────────────────${C.off}`);
  }
  let token = CONFIG.TOKEN.trim() || (!CONFIG.BADGEMAXXER_MODE ? readMainSessionToken() : "");
  let me = null;
  while (!me) {
    if (!token && CONFIG.BADGEMAXXER_MODE) {
      log("auth", "no token from BadgeMaxxer, log in again in BadgeMaxxer", C.red);
      stopWakeLock();
      process.exit(2);
    }
    if (!token) token = await promptLogin();
    if (!token) continue;
    let r;
    try {
      r = await fetch(`${API}/users/@me?with_analytics_token=true`, { headers: makeHeaders(token), signal: AbortSignal.timeout(10000) });
    } catch (e) {
      log("auth", `could not reach Discord (${e.message}), retrying in 15s`, C.yel);
      await sleep(15000);
      continue;
    }
    if (!r.ok && r.status !== 401 && r.status !== 403) {
      log("auth", `Discord answered HTTP ${r.status}, retrying in 15s`, C.yel);
      await sleep(15000);
      continue;
    }
    if (r.ok) {
      me = await r.json();
    } else if (CONFIG.BADGEMAXXER_MODE) {
      log("auth", `token rejected (HTTP ${r.status}), log in again in BadgeMaxxer`, C.red);
      stopWakeLock();
      process.exit(2);
    } else {
      log("auth", `token rejected (HTTP ${r.status})`, C.red);
      token = "";
    }
  }
  let analyticsToken = me.analytics_token;
  let analyticsAt = Date.now();
  log("auth", `logged in as ${me.global_name || me.username}`, C.grn);

  try {
    const cr = await fetch(`${API}/users/@me/consent`, { headers: makeHeaders(token), signal: AbortSignal.timeout(10000) });
    if (cr.ok) {
      const cj = await cr.json();
      const off = ["personalization", "usage_statistics"].filter((k) => !(cj[k] && cj[k].consented));
      if (off.length) log("consent", `OFF: ${off.join(", ")} — enable Data & Privacy personalization or Game Time won't count!`, C.red);
      else log("consent", "personalization & usage_statistics are ON", C.grn);
    }
  } catch {}

  const pollBadges = async () => {
    try {
      const br = await fetch(`${API}/users/@me/badges`, { headers: makeHeaders(token), signal: AbortSignal.timeout(10000) });
      if (!br.ok) return;
      const bd = await br.json();
      const gt = (bd.badges || []).find((b) => b && b.name === "Game Time");
      const gv = (bd.badges || []).find((b) => b && b.name === "Game Variety");
      const gtCur = gt && gt.progress && gt.progress[0] ? gt.progress[0].current : "?";
      const gvCur = gv && gv.progress && gv.progress[0] ? gv.progress[0].current : "?";
      log("badge", `Game Time: ${gtCur}h (${(gt && gt.info_label) || "n/a"}) · Game Variety: ${gvCur}`);
    } catch {}
  };
  await pollBadges();

  // Fetch verified Windows games (cached 24h, 60s timeout)
  let rawGames = null;
  try {
    const cc = JSON.parse(fs.readFileSync(CONFIG.CATALOG_CACHE_FILE, "utf8"));
    if (Array.isArray(cc.games) && Date.now() - cc.at < 24 * 3600000) {
      rawGames = cc.games;
      log("catalog", `${rawGames.length} verified Windows titles loaded (cached)`, C.grn);
    }
  } catch {}
  if (!rawGames) {
    log("catalog", "loading detectable Windows games...");
    const catRes = await fetch(`${API}/applications/detectable`, { headers: makeHeaders(token), signal: AbortSignal.timeout(60000) });
    if (!catRes.ok) throw new Error(`Failed to load detectable games: HTTP ${catRes.status}`);
    rawGames = await catRes.json();
    try {
      const slim = rawGames.filter((g) => g && g.id && g.name && Array.isArray(g.executables) && g.executables.some((e) => e && e.os === "win32" && e.name))
        .map((g) => ({ id: g.id, name: g.name, executables: g.executables.filter((e) => e && e.os === "win32" && e.name).slice(0, 1) }));
      fs.writeFileSync(CONFIG.CATALOG_CACHE_FILE, JSON.stringify({ at: Date.now(), games: slim }));
    } catch {}
    log("catalog", `${rawGames.length} titles loaded`, C.grn);
  }
  const winGames = rawGames
    .filter((g) => g && g.id && g.name && Array.isArray(g.executables) && g.executables.some((e) => e && e.os === "win32" && e.name))
    .map((g) => ({ id: String(g.id), name: g.name, exeName: path.basename(g.executables.find((e) => e.os === "win32" && e.name).name) }));
  if (!winGames.length) throw new Error("No detectable Windows games found");

  // Stand-in style setup or resume
  let state = loadState();
  const hasSaved = Array.isArray(state.queue) && state.queue.length > 0 && state.idx < state.queue.length;
  let resume = false;
  if (hasSaved) {
    const cur = state.queue[state.idx];
    const ans = await ask(`\nResume saved run? [${state.idx + 1}/${state.queue.length}: ${cur.name}, ${fmtDur(state.elapsedMs)} / ${state.targetMs ? fmtDur(state.targetMs) : "∞"}] (Y/n): `);
    resume = !/^n/i.test(ans);
  }

  if (!resume) {
    const nIn = await ask(`\nHow many games? [${CONFIG.DEFAULT_GAMES}] (0 = unlimited): `);
    const count = nIn === "" ? CONFIG.DEFAULT_GAMES : Math.max(0, parseInt(nIn, 10) || 0);
    const hIn = await ask(`Hours per game? [${CONFIG.DEFAULT_HOURS_PER_GAME}] (0 = unlimited): `);
    const hours = hIn === "" ? CONFIG.DEFAULT_HOURS_PER_GAME : Math.max(0, parseFloat(hIn) || 0);
    const qIn = await ask(`Search a game name or press Enter for random unplayed games: `);

    const doneSet = new Set(state.completedIds || []);
    let pool = winGames.filter((g) => !doneSet.has(g.id));
    if (!pool.length) pool = [...winGames];

    const picked = [];
    if (qIn) {
      const ql = qIn.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
      const matches = winGames.filter((g) => g.name.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().includes(ql)).slice(0, 10);
      if (matches.length) {
        matches.forEach((g, i) => console.log(`  [${i + 1}] ${g.name}`));
        const pickIdx = parseInt(await ask(`Pick # [1]: `), 10) || 1;
        const chosen = matches[Math.max(0, Math.min(matches.length - 1, pickIdx - 1))];
        if (chosen) picked.push(chosen);
      } else {
        console.log("  No match found, using random games instead.");
      }
    }
    const need = count === 0 ? 1 : count;
    const avail = pool.filter((g) => !picked.some((p) => p.id === g.id));
    for (let i = avail.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [avail[i], avail[j]] = [avail[j], avail[i]];
    }
    while (picked.length < need && avail.length) picked.push(avail.shift());

    state = {
      completedIds: state.completedIds || [],
      queue: picked,
      idx: 0,
      elapsedMs: 0,
      targetMs: hours > 0 ? hours * 3600000 : 0,
      unlimitedCount: count === 0,
    };
    saveState(state);
  }

  let seq = 10 + Math.floor(Math.random() * 20);
  const fingerprint = makeFingerprint(String(me.id));
  const refreshAnalytics = async () => {
    if (analyticsToken && Date.now() - analyticsAt < 12 * 3600000) return analyticsToken;
    const r = await fetch(`${API}/users/@me?with_analytics_token=true`, { headers: makeHeaders(token), signal: AbortSignal.timeout(10000) });
    if (r.ok) {
      const d = await r.json();
      if (d.analytics_token) { analyticsToken = d.analytics_token; analyticsAt = Date.now(); }
    }
    return analyticsToken;
  };

  const postScience = async (events) => {
    let tok = await refreshAnalytics();
    if (!tok) return false;
    const doPost = (t) => fetch(`${API}/science`, {
      method: "POST",
      headers: makeHeaders(token),
      body: JSON.stringify({ token: t, events }),
      signal: AbortSignal.timeout(30000),
    });
    let r = await doPost(tok);
    if (r.status === 401 || r.status === 403) {
      log("auth", `/science HTTP ${r.status}, refreshing analytics_token...`, C.yel);
      analyticsAt = 0;
      tok = await refreshAnalytics();
      if (!tok) return false;
      r = await doPost(tok);
    }
    return r.status === 204 || r.ok;
  };

  const buildLaunch = (game) => ({
    type: "launch_game",
    properties: {
      client_track_timestamp: Date.now(),
      client_heartbeat_session_id: HEARTBEAT_SESSION,
      event_sequence_number: ++seq,
      game: game.name,
      game_id: game.id,
      verified: true,
      elevated: false,
      is_launcher: false,
      game_platform: "desktop",
      detection_method: "verified_game",
      is_overlay_enabled: false,
      is_overlay_game_enabled: true,
      is_overlay_game_source: "OOP_DEFAULT_DATABASE",
      fullscreen_type: "UNKNOWN",
      hardware_display_count: 1,
      overlay_method: "Disabled",
      activity_status_enabled: true,
      activity_status_shared_guilds: [],
      current_user_status: CONFIG.STATUS,
      game_detection_enabled: true,
      executable_path: game.exeName,
      voice_channel_id: null, voice_channel_type: null, voice_channel_bitrate: null, voice_channel_guild_id: null,
      hidden_by_distributor: false, game_metadata: null,
      client_performance_cpu: null, client_performance_memory: null, cpu_core_count: null,
      accessibility_features: 0,
      rendered_locale: CONFIG.LOCALE,
      launch_signature: LAUNCH_SIG,
      client_rtc_state: null,
      client_app_state: "focused",
      client_send_timestamp: Date.now(),
      executable_fingerprint: fingerprint,
    },
  });

  const buildBeat = (game, sessionId, durationMs, initial, final) => ({
    type: "running_game_heartbeat",
    properties: {
      client_track_timestamp: Date.now(),
      client_heartbeat_session_id: HEARTBEAT_SESSION,
      event_sequence_number: ++seq,
      game_id: game.id,
      game_name: game.name,
      game_metadata: null,
      game_executable: game.exeName,
      game_detection_enabled: true,
      initial_heartbeat: initial,
      final_heartbeat: final,
      game_session_id: sessionId,
      duration_tracked_ms: Math.max(0, Math.round(durationMs)),
      rtc_connection_id: null,
      media_session_id: null,
      launch_signature: LAUNCH_SIG,
      client_app_state: "focused",
      client_send_timestamp: Date.now(),
    },
  });

  const gw = createGateway(token);
  await gw.ready();

  let stopping = false, actToken = null, inflight = null;
  let sessionId = crypto.randomUUID(), startedAt = Date.now(), lastBeatAt = Date.now(), initialSent = false;
  const postActivity = async (game, durationSec, closed) => {
    try {
      const body = { application_id: game.id, share_activity: true };
      if (actToken) body.token = actToken;
      if (durationSec > 0) body.duration = Math.min(1800, Math.round(durationSec));
      if (closed) body.closed = true;
      const r = await fetch(`${API}/activities`, {
        method: "POST", headers: makeHeaders(token), body: JSON.stringify(body), signal: AbortSignal.timeout(15000),
      });
      if (!r.ok) {
        const errTxt = await r.text().catch(() => "");
        if (r.status === 400 && errTxt.includes("40014") && actToken) {
          log("activity", "activity token expired (40014), starting a fresh session...", C.yel);
          actToken = null;
          if (!closed) return await postActivity(game, durationSec, false);
        }
        log("activity", `POST /activities -> HTTP ${r.status} ${errTxt.slice(0, 200)}`, C.red);
        return false;
      }
      const d = await r.json();
      if (d && d.token) actToken = d.token;
      return true;
    } catch (e) { log("activity", `POST /activities failed (${e.message})`, C.red); return false; }
  };
  let lastBadgeAt = Date.now();
  const totalRunStart = Date.now();

  const startCurrentGame = () => {
    const game = state.queue[state.idx];
    actToken = null;
    sessionId = crypto.randomUUID();
    startedAt = Date.now();
    lastBeatAt = startedAt;
    initialSent = false;
    gw.setGame(game, startedAt);
    const label = state.unlimitedCount ? `${state.idx + 1}` : `${state.idx + 1}/${state.queue.length}`;
    const goal = state.targetMs ? fmtDur(state.targetMs) : "unlimited";
    log("stand-in", `[${label}] playing ${game.name} (${fmtDur(state.elapsedMs)} / ${goal})`, C.yel);
  };

  const flushFinal = async () => {
    const game = state.queue[state.idx];
    gw.setGame(null, 0);
    if (!game || !initialSent) return;
    const elapsed = Date.now() - lastBeatAt;
    const actOk = await postActivity(game, Math.max(1, elapsed / 1000), true);
    actToken = null;
    log("activity", `closed session (${game.name}) -> ${actOk ? "OK" : "failed"}`);
    if (elapsed >= 60000) {
      const ok = await postScience([buildBeat(game, sessionId, elapsed, false, true)]).catch(() => false);
      if (ok) { state.elapsedMs += elapsed; saveState(state); }
      log("science", `final heartbeat (${game.name}) -> ${ok ? "204 OK" : "failed"}`);
    } else {
      log("science", `final heartbeat skipped (${Math.round(elapsed / 1000)}s since last beat < 60s)`, C.dim);
    }
    initialSent = false;
  };

  const shutdown = async () => {
    if (stopping) return;
    stopping = true;
    wakeSleep();
    console.log();
    log("stand-in", `stopping after ${fmtDur(Date.now() - totalRunStart)}...`, C.yel);
    if (inflight) await inflight.catch(() => {});
    await flushFinal();
    gw.stop();
    stopWakeLock();
    process.exit(0);
  };

  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);
  process.on("SIGHUP", shutdown);
  let changeRequested = false;
  let wakeLoop = null;
  const wakeSleep = () => { const f = wakeLoop; wakeLoop = null; if (f) f(); };
  const waitLoop = (ms) => new Promise((res) => {
    const t = setTimeout(() => { if (wakeLoop === done) wakeLoop = null; res(); }, ms);
    const done = () => { clearTimeout(t); res(); };
    wakeLoop = done;
  });
  let cmdRl = null;
  const startCmdListener = () => {
    if (cmdRl) { try { cmdRl.close(); } catch {} cmdRl = null; }
    cmdRl = readline.createInterface({ input: process.stdin });
    cmdRl.on("line", (line) => {
      const cmd = line.trim().toLowerCase();
      if (cmd === "change") {
        changeRequested = true;
        log("stand-in", "ending current session to pick a new game...", C.yel);
        wakeSleep();
      }
    });
  };
  const stopCmdListener = () => {
    if (cmdRl) { try { cmdRl.close(); } catch {} cmdRl = null; }
  };
  startCmdListener();
  console.log(`${C.dim}  Type "change" + Enter to switch game/hours · Ctrl+C to stop & save (24h/day cap).${C.off}`);

  startCurrentGame();
  let wasDown = false;

  while (!stopping) {
    if (changeRequested) {
      changeRequested = false;
      stopCmdListener();
      await flushFinal();
      const newCountAns = await ask("\nHow many games? [3] (0 = unlimited): ");
      const newCount = newCountAns === "" ? 3 : Math.max(0, parseInt(newCountAns, 10) || 0);
      const newHoursAns = await ask("Hours per game? [10] (0 = unlimited): ");
      const newHours = newHoursAns === "" ? 10 : Math.max(0, parseFloat(newHoursAns) || 0);
      const newPicked = [];
      while (true) {
        const qIn2 = await ask("Search a game name or press Enter for random unplayed games: ");
        if (!qIn2) break;
        const ql2 = qIn2.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
        const m2 = winGames.filter((g) => g.name.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().includes(ql2)).slice(0, 10);
        if (m2.length) {
          m2.forEach((g, i) => console.log(`  [${i + 1}] ${g.name}`));
          const pIdx = parseInt(await ask("Pick # [1]: "), 10) || 1;
          const ch = m2[Math.max(0, Math.min(m2.length - 1, pIdx - 1))];
          if (ch) newPicked.push(ch);
          break;
        } else {
          console.log("  No match found. Try another search (or press Enter for random unplayed games).");
        }
      }
      const need2 = newCount === 0 ? 1 : newCount;
      const doneSet2 = new Set(state.completedIds || []);
      let avail2 = winGames.filter((g) => !doneSet2.has(g.id) && !newPicked.some((p) => p.id === g.id));
      if (!avail2.length) avail2 = winGames.filter((g) => !newPicked.some((p) => p.id === g.id));
      for (let i = avail2.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [avail2[i], avail2[j]] = [avail2[j], avail2[i]];
      }
      const nextQueue = [...newPicked, ...avail2].slice(0, need2);
      state.queue = nextQueue;
      state.idx = 0;
      state.elapsedMs = 0;
      state.targetMs = newHours > 0 ? Math.round(newHours * 3600000) : 0;
      state.unlimitedCount = newCount === 0;
      saveState(state);
      startCurrentGame();
      startCmdListener();
      continue;
    }
    await waitLoop(5000);
    if (stopping) break;
    const now = Date.now();
    const game = state.queue[state.idx];
    if (!gw.isUp()) {
      if (gw.fatal()) {
        log("gateway", gw.fatal() === 4004 ? "Discord rejected the token, log in again" : `Discord closed the connection for good (code ${gw.fatal()})`, C.red);
        stopping = true;
        gw.stop();
        stopWakeLock();
        process.exit(2);
      }
      if (!wasDown) { wasDown = true; log("net", "gateway/network down, pausing until reconnected...", C.yel); }
      continue;
    }
    if (wasDown) {
      wasDown = false;
      lastBeatAt = now;
      gw.setGame(game, startedAt);
      log("net", "reconnected, restored Playing status & resumed", C.grn);
    }

    if (!initialSent && now - startedAt >= CONFIG.INITIAL_DELAY_MS) {
      inflight = Promise.all([
        postScience([buildLaunch(game), buildBeat(game, sessionId, 0, true, false)]).catch(() => false),
        postActivity(game, 0, false),
      ]);
      const [ok, actOk] = await inflight;
      inflight = null;
      initialSent = true;
      lastBeatAt = now;
      log("science", `initial launch + heartbeat -> ${ok ? "204 OK" : "failed"} · activity -> ${actOk ? "OK" : "failed"}`, ok && actOk ? C.grn : C.yel);
    }

    const elapsed = now - lastBeatAt;
    if (initialSent && elapsed >= CONFIG.HEARTBEAT_MS) {
      inflight = Promise.all([
        postScience([buildBeat(game, sessionId, elapsed, false, false)]).catch(() => false),
        postActivity(game, elapsed / 1000, false),
      ]);
      const [ok] = await inflight;
      inflight = null;
      if (ok) {
        lastBeatAt = now;
        state.elapsedMs += elapsed;
        saveState(state);
        const goal = state.targetMs ? fmtDur(state.targetMs) : "∞";
        log("heartbeat", `${game.name} · ${fmtDur(state.elapsedMs)} / ${goal} (+5m credited)`, C.grn);
      } else {
        log("heartbeat", "science post failed, retrying in 30s", C.red);
        lastBeatAt = now - CONFIG.HEARTBEAT_MS + 30000;
      }
    }

    if (stopping) break;

    // Check if current game reached its target hours
    if (state.targetMs > 0 && state.elapsedMs >= state.targetMs) {
      await flushFinal();
      if (!state.completedIds.includes(game.id)) state.completedIds.push(game.id);
      log("stand-in", `finished ${game.name} (${fmtDur(state.elapsedMs)})`, C.grn);
      state.idx++;
      state.elapsedMs = 0;
      if (state.unlimitedCount) {
        const doneSet = new Set(state.completedIds);
        const nextPool = winGames.filter((g) => !doneSet.has(g.id));
        const nextGame = (nextPool.length ? nextPool : winGames)[Math.floor(Math.random() * (nextPool.length || winGames.length))];
        state.queue.push(nextGame);
      }
      saveState(state);
      if (state.idx >= state.queue.length) {
        log("stand-in", "all stand-in games completed! (badge syncs within 24-48h)", C.grn);
        gw.stop();
        stopWakeLock();
        process.exit(0);
      }
      startCurrentGame();
    }

    if (now - lastBadgeAt >= CONFIG.BADGE_POLL_MS) {
      lastBadgeAt = now;
      await pollBadges();
    }
  }
}

main().catch((e) => { log("error", e && e.message ? e.message : String(e), C.red); stopWakeLock(); process.exit(1); });