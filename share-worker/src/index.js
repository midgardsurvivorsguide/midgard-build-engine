// Midgard Survivors Guide Worker (msg-builds)
//
// Short share links (KV "BUILDS"):
//   POST /b       body "z1." + the planner's #z payload -> {"code"}; same payload -> same code
//   GET  /b/CODE  -> the payload
//
// Public Builds (D1 "DB", schema.sql):
//   POST   /p                 publish {payload, name, author, goal, descr, game_code?, turnstile} -> {id, key}
//   GET    /p?cls&goal&oath&page   list (oath = minimum Hell 15 Oath) (visible only, verified first, newest first)
//   GET    /p/ID              one build with its payload
//   DELETE /p/ID              header X-Edit-Key (the author) or X-Admin-Key
//   POST   /p/ID/report       {reason}; 5 reports from different IPs hide the build until an admin looks at it
//   POST   /v                 {kind: "b"|"f", id, value: 1|-1|0}: like / dislike / clear, one vote per IP per item
//   POST   /f                 community feedback {author, cat: idea|bug|other, body, turnstile} -> {id, key}
//   GET    /f?cat&sort&page   list (sort=new or by score); DELETE /f/ID (author key or admin); POST /f/ID/report
//   GET    /admin/queue       hidden or reported builds and feedback (X-Admin-Key)
//   POST   /admin/restore/ID  show again and clear its reports (X-Admin-Key)
//   POST   /admin/ban/ID      ban the author's IP hash and hide all their builds (X-Admin-Key)
//
// Anti-spam: IPs are never stored, only sha256(IP_SALT + ip). Per IP: 5 publications a day, one every 2 minutes,
// 20 reports a day. Cloudflare Turnstile when TURNSTILE_SECRET is set. Text limits, HTML stripped, at most one link,
// a small offensive-word list, payload shape checks. Secrets: ADMIN_KEY, IP_SALT, TURNSTILE_SECRET (wrangler secret put).

const ALLOW = ["https://midgardsurvivorsguide.github.io", "http://localhost:8765"];
const MAX = 16 * 1024;
const ABC = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
const RELAY = "https://relay.midgardsurvivors.com/b/";
const CLASSES = ["lord_knight", "paladin", "high_wizard", "professor", "sniper", "clown", "rebellion", "kagerou", "star_gladiator",
  "soul_linker", "spirit_handler", "assassin_cross", "stalker", "high_priest", "champion", "whitesmith", "creator", "super_novice"];
const GOALS = ["hell15", "emperium", "mvp", "farm", "other"];
const LIM = { name: 60, author: 24, descr: 500 };
const PER_DAY = 5, GAP_S = 120, REPORTS_TO_HIDE = 5, REPORTS_PER_DAY = 20, PAGE = 24, VOTES_PER_DAY = 300;
const FB_CATS = ["idea", "bug", "other"], FB_MAX = 500;
// a short list; the report button and the admin queue catch the rest
const BAD = ["nigger", "nigga", "faggot", "retard", "kys", "kill yourself", "rape", "hitler", "nazi", "pedo", "porn", "viado", "macaco",
  "puta", "caralho", "porra", "buceta", "arrombado", "filho da puta", "fdp", "maricon", "maricón", "puto", "pendejo", "gilipollas", "coño"];

function cors(req) {
  const o = req.headers.get("Origin") || "";
  return {
    "Access-Control-Allow-Origin": ALLOW.includes(o) ? o : ALLOW[0],
    "Access-Control-Allow-Methods": "GET, POST, DELETE, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, X-Edit-Key, X-Admin-Key",
    "Vary": "Origin",
  };
}
async function sha(text) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
function rnd(n, abc = ABC) { return [...crypto.getRandomValues(new Uint8Array(n))].map((b) => abc[b % abc.length]).join(""); }
function same(a, b) {   // constant-time compare
  a = String(a || ""); b = String(b || "");
  let d = a.length ^ b.length;
  for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i) || 0) ^ (b.charCodeAt(i) || 0);
  return d === 0 && a.length > 0;
}
function clean(s, max) {
  s = String(s || "").replace(/<[^>]*>/g, "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, "").replace(/\s+\n/g, "\n").trim();
  return s.slice(0, max);
}
function offensive(s) {
  const t = " " + s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9 ]/g, " ") + " ";
  return BAD.some((w) => t.includes(" " + w.normalize("NFD").replace(/[̀-ͯ]/g, "") + " "));
}
function links(s) { return (s.match(/https?:\/\/|www\.|\.(com|net|gg|io|ly|me)\b/gi) || []).length; }

async function inflate(b64u, format) {
  let b = b64u.replace(/-/g, "+").replace(/_/g, "/"); while (b.length % 4) b += "=";
  const bin = atob(b), u = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
  const out = await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream(format))).arrayBuffer();
  return JSON.parse(new TextDecoder().decode(out));
}
function shapeOk(s) {   // the planner state must look like one
  if (!s || typeof s !== "object" || !CLASSES.includes(s.cls) || typeof s.gear !== "object" || Array.isArray(s.gear)) return false;
  const ids = /^[a-z0-9_]{1,40}$/;
  const slots = Object.keys(s.gear);
  if (slots.length > 12) return false;
  for (const k of slots) {
    const g = s.gear[k]; if (!g) continue;
    if (!ids.test(k) || !ids.test(String(g.id || ""))) return false;
    if ((g.cards || []).length > 6 || (g.cards || []).some((c) => !ids.test(String(c)))) return false;
    if ((+g.refine || 0) > 20 || (+g.refine || 0) < 0) return false;
  }
  return ["pacts", "dishes", "album", "plag"].every((f) => !s[f] || (Array.isArray(s[f]) && s[f].length <= 8));
}

async function gameRun(code, cls) {   // the game's own export: check it exists and matches the class
  try {
    const r = await fetch(RELAY + code);
    if (!r.ok) return null;
    const t = (await r.text()).trim();
    if (!t.startsWith("MSB1.")) return null;
    const d = await inflate(t.slice(5), "gzip");
    const h = d.hero || {}, run = d.run || {};
    if (h.job !== cls && h.class !== cls) return null;
    return { version: String(d.ver || ""), danger: String(run.danger_name || ""), oath: +run.oath || 0, time: +run.time || 0, level: +h.level || 0,
             route: String(run.route || ""), victory: !!run.victory, stage: String(run.stage_name || ""), frenzy: !!run.frenzy };
  } catch (e) { return null; }
}

async function turnstileOk(env, token, ip) {
  if (!env.TURNSTILE_SECRET) return true;   // not configured yet: IP limits still apply
  if (!token) return false;
  const f = new FormData(); f.append("secret", env.TURNSTILE_SECRET); f.append("response", token); if (ip) f.append("remoteip", ip);
  const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: f });
  const j = await r.json().catch(() => ({}));
  return !!j.success;
}

async function limit(env, key, max, ttl) {   // KV counter; true while under max
  const n = +(await env.BUILDS.get(key)) || 0;
  if (n >= max) return false;
  await env.BUILDS.put(key, String(n + 1), { expirationTtl: ttl });
  return true;
}

function frow(f) {
  return { id: f.id, cat: f.cat, author: f.author, body: f.body, likes: +f.likes || 0, dislikes: +f.dislikes || 0, created: f.created };
}

function row(b, full) {
  const out = { id: b.id, cls: b.cls, name: b.name, author: b.author, goal: b.goal, descr: b.descr, verified: !!b.verified, oath: +b.oath || 0,
                likes: +b.likes || 0, dislikes: +b.dislikes || 0,
                run: b.run ? JSON.parse(b.run) : null, created: b.created };
  if (full) out.payload = b.payload;
  return out;
}

export default {
  async fetch(req, env) {
    const h = cors(req), url = new URL(req.url), path = url.pathname;
    if (req.method === "OPTIONS") return new Response(null, { headers: h });
    const reply = (body, status = 200) =>
      new Response(typeof body === "string" ? body : JSON.stringify(body), { status, headers: { ...h, "Content-Type": "application/json" } });
    const origin = req.headers.get("Origin") || "";
    const ip = req.headers.get("CF-Connecting-IP") || "";
    const iph = () => sha((env.IP_SALT || "msg") + ip);
    const admin = () => !!env.ADMIN_KEY && same(req.headers.get("X-Admin-Key"), env.ADMIN_KEY);
    const day = new Date().toISOString().slice(0, 10).replace(/-/g, "");

    // ---------- short links
    if (req.method === "POST" && path === "/b") {
      if (!ALLOW.includes(origin)) return reply({ error: "origin" }, 403);
      const body = (await req.text()).trim();
      if (!body.startsWith("z1.") || body.length > MAX || !/^z1\.[A-Za-z0-9_-]+$/.test(body)) return reply({ error: "bad" }, 400);
      const hash = await sha(body);
      let code = await env.BUILDS.get("h:" + hash);
      if (!code) {
        for (let i = 0; i < 5; i++) { const c = rnd(8); if (!(await env.BUILDS.get("c:" + c))) { code = c; break; } }
        if (!code) return reply({ error: "busy" }, 503);
        await env.BUILDS.put("c:" + code, body);
        await env.BUILDS.put("h:" + hash, code);
      }
      return reply({ code });
    }
    let m = path.match(/^\/b\/([2-9A-HJ-NP-Z]{8})$/);
    if (req.method === "GET" && m) {
      const v = await env.BUILDS.get("c:" + m[1]);
      return v ? new Response(v, { headers: { ...h, "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "public, max-age=86400" } })
               : reply({ error: "missing" }, 404);
    }

    // ---------- public builds
    if (req.method === "POST" && path === "/p") {
      if (!ALLOW.includes(origin)) return reply({ error: "origin" }, 403);
      const ih = await iph();
      if (await env.DB.prepare("SELECT 1 FROM bans WHERE ip_hash = ?").bind(ih).first()) return reply({ error: "banned" }, 403);
      let j; try { j = await req.json(); } catch (e) { return reply({ error: "bad" }, 400); }
      if (!(await turnstileOk(env, j.turnstile, ip))) return reply({ error: "captcha" }, 403);
      const payload = String(j.payload || "").trim();
      if (!/^z1\.[A-Za-z0-9_-]+$/.test(payload) || payload.length > MAX) return reply({ error: "bad" }, 400);
      let state; try { state = await inflate(payload.slice(3), "deflate-raw"); } catch (e) { return reply({ error: "bad" }, 400); }
      if (!shapeOk(state)) return reply({ error: "bad" }, 400);
      const name = clean(j.name, LIM.name), author = clean(j.author, LIM.author), descr = clean(j.descr, LIM.descr);
      const goal = GOALS.includes(j.goal) ? j.goal : "other";
      if (name.length < 3 || author.length < 2) return reply({ error: "short" }, 400);
      if (offensive(name) || offensive(author) || offensive(descr)) return reply({ error: "words" }, 400);
      if (links(name) + links(author) > 0 || links(descr) > 1) return reply({ error: "links" }, 400);
      const hash = await sha(payload);
      const dup = await env.DB.prepare("SELECT id FROM builds WHERE hash = ?").bind(hash).first();
      if (dup) return reply({ id: dup.id, existing: true });
      // limits only after the checks above, so a rejected try does not use them up
      if (await env.BUILDS.get("pt:" + ih)) return reply({ error: "wait" }, 429);
      // no daily cap on builds (user, 2026-11-25); the GAP_S gap between publishes stays
      await env.BUILDS.put("pt:" + ih, "1", { expirationTtl: GAP_S });
      const code = /^[0-9A-Za-z]{8}([0-9A-Za-z]{4})?$/.test(String(j.game_code || "")) ? String(j.game_code).toUpperCase() : "";
      const run = code ? await gameRun(code, state.cls) : null;
      // Hell 15 Oath 0-40: a verified run's own oath wins over what was typed
      let oath = goal === "hell15" ? Math.max(0, Math.min(40, Math.round(+j.oath || 0))) : 0;
      if (run && goal === "hell15" && /hell\s*15/i.test(run.danger)) oath = Math.max(0, Math.min(40, run.oath || 0));
      let id = "";
      for (let i = 0; i < 5; i++) { const c = rnd(8); if (!(await env.DB.prepare("SELECT 1 FROM builds WHERE id = ?").bind(c).first())) { id = c; break; } }
      if (!id) return reply({ error: "busy" }, 503);
      const key = rnd(24, ABC + "abcdefghijkmnpqrstuvwxyz");
      await env.DB.prepare("INSERT INTO builds (id, hash, payload, cls, name, author, goal, descr, verified, game_code, run, oath, edit_hash, ip_hash, created) " +
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
        .bind(id, hash, payload, state.cls, name, author, goal, descr, run ? 1 : 0, run ? code : null, run ? JSON.stringify(run) : null,
              oath, await sha(key), ih, Date.now()).run();
      return reply({ id, key, verified: !!run });
    }
    if (req.method === "GET" && path === "/p") {
      const cls = url.searchParams.get("cls"), goal = url.searchParams.get("goal"), page = Math.max(0, +url.searchParams.get("page") || 0);
      let q = "SELECT id, cls, name, author, goal, descr, verified, run, oath, likes, dislikes, created FROM builds WHERE hidden = 0", args = [];
      if (cls && CLASSES.includes(cls)) { q += " AND cls = ?"; args.push(cls); }
      if (goal && GOALS.includes(goal)) { q += " AND goal = ?"; args.push(goal); }
      const omin = Math.max(0, Math.min(40, +url.searchParams.get("oath") || 0));
      if (omin) { q += " AND goal = 'hell15' AND oath >= ?"; args.push(omin); }
      const sort = url.searchParams.get("sort");
      q += sort === "top" ? " ORDER BY (likes - dislikes) DESC, likes DESC, created DESC" : sort === "new" ? " ORDER BY created DESC" : " ORDER BY verified DESC, created DESC";
      q += " LIMIT ? OFFSET ?"; args.push(PAGE + 1, page * PAGE);
      const r = await env.DB.prepare(q).bind(...args).all();
      const items = (r.results || []).map((b) => row(b, false));
      return new Response(JSON.stringify({ items: items.slice(0, PAGE), more: items.length > PAGE }),
        { headers: { ...h, "Content-Type": "application/json", "Cache-Control": "public, max-age=30" } });
    }
    m = path.match(/^\/p\/([2-9A-HJ-NP-Z]{8})$/);
    if (m && req.method === "GET") {
      const b = await env.DB.prepare("SELECT * FROM builds WHERE id = ?").bind(m[1]).first();
      if (!b || (b.hidden && !admin())) return reply({ error: "missing" }, 404);
      return reply(row(b, true));
    }
    if (m && req.method === "DELETE") {
      const b = await env.DB.prepare("SELECT edit_hash FROM builds WHERE id = ?").bind(m[1]).first();
      if (!b) return reply({ error: "missing" }, 404);
      const k = req.headers.get("X-Edit-Key");
      if (!admin() && !(k && same(await sha(k), b.edit_hash))) return reply({ error: "key" }, 403);
      await env.DB.batch([env.DB.prepare("DELETE FROM builds WHERE id = ?").bind(m[1]), env.DB.prepare("DELETE FROM reports WHERE build_id = ?").bind(m[1]),
                          env.DB.prepare("DELETE FROM votes WHERE kind = 'b' AND item_id = ?").bind(m[1])]);
      return reply({ ok: true });
    }
    m = path.match(/^\/p\/([2-9A-HJ-NP-Z]{8})\/report$/);
    if (m && req.method === "POST") {
      if (!ALLOW.includes(origin)) return reply({ error: "origin" }, 403);
      const ih = await iph();
      let j = {}; try { j = await req.json(); } catch (e) {}
      const b = await env.DB.prepare("SELECT reports FROM builds WHERE id = ? AND hidden = 0").bind(m[1]).first();
      if (!b) return reply({ error: "missing" }, 404);
      if (!(await limit(env, "rd:" + ih + ":" + day, REPORTS_PER_DAY, 2 * 86400))) return reply({ error: "day" }, 429);
      const ins = await env.DB.prepare("INSERT OR IGNORE INTO reports (build_id, ip_hash, reason, created) VALUES (?, ?, ?, ?)")
        .bind(m[1], ih, clean(j.reason, 200), Date.now()).run();
      if (ins.meta && ins.meta.changes) {
        await env.DB.prepare("UPDATE builds SET reports = reports + 1, hidden = CASE WHEN reports + 1 >= ? THEN 1 ELSE hidden END WHERE id = ?")
          .bind(REPORTS_TO_HIDE, m[1]).run();
      }
      return reply({ ok: true });
    }

    // ---------- votes: POST /v {kind: "b"|"f", id, value: 1 | -1 | 0}; one per IP per item, can change or clear
    if (req.method === "POST" && path === "/v") {
      if (!ALLOW.includes(origin)) return reply({ error: "origin" }, 403);
      let j; try { j = await req.json(); } catch (e) { return reply({ error: "bad" }, 400); }
      const kind = j.kind === "f" ? "f" : j.kind === "b" ? "b" : "", id = String(j.id || ""), value = +j.value;
      if (!kind || !/^[2-9A-HJ-NP-Z]{8}$/.test(id) || ![1, -1, 0].includes(value)) return reply({ error: "bad" }, 400);
      const table = kind === "b" ? "builds" : "feedback";
      if (!(await env.DB.prepare("SELECT 1 FROM " + table + " WHERE id = ? AND hidden = 0").bind(id).first())) return reply({ error: "missing" }, 404);
      const ih = await iph();
      if (await env.DB.prepare("SELECT 1 FROM bans WHERE ip_hash = ?").bind(ih).first()) return reply({ error: "banned" }, 403);
      if (!(await limit(env, "vd:" + ih + ":" + day, VOTES_PER_DAY, 2 * 86400))) return reply({ error: "day" }, 429);
      const st = value ? env.DB.prepare("INSERT INTO votes (kind, item_id, ip_hash, value, created) VALUES (?, ?, ?, ?, ?) " +
                                        "ON CONFLICT (kind, item_id, ip_hash) DO UPDATE SET value = excluded.value").bind(kind, id, ih, value, Date.now())
                       : env.DB.prepare("DELETE FROM votes WHERE kind = ? AND item_id = ? AND ip_hash = ?").bind(kind, id, ih);
      await env.DB.batch([st, env.DB.prepare("UPDATE " + table + " SET likes = (SELECT COUNT(*) FROM votes WHERE kind = ? AND item_id = ? AND value = 1), " +
        "dislikes = (SELECT COUNT(*) FROM votes WHERE kind = ? AND item_id = ? AND value = -1) WHERE id = ?").bind(kind, id, kind, id, id)]);
      const c = await env.DB.prepare("SELECT likes, dislikes FROM " + table + " WHERE id = ?").bind(id).first();
      return reply({ likes: c.likes, dislikes: c.dislikes, value });
    }

    // ---------- community feedback
    if (req.method === "POST" && path === "/f") {
      if (!ALLOW.includes(origin)) return reply({ error: "origin" }, 403);
      const ih = await iph();
      if (await env.DB.prepare("SELECT 1 FROM bans WHERE ip_hash = ?").bind(ih).first()) return reply({ error: "banned" }, 403);
      let j; try { j = await req.json(); } catch (e) { return reply({ error: "bad" }, 400); }
      if (!(await turnstileOk(env, j.turnstile, ip))) return reply({ error: "captcha" }, 403);
      const author = clean(j.author, LIM.author), body = clean(j.body, FB_MAX), cat = FB_CATS.includes(j.cat) ? j.cat : "other";
      if (author.length < 2 || body.length < 10) return reply({ error: "short" }, 400);
      if (offensive(author) || offensive(body)) return reply({ error: "words" }, 400);
      if (links(author) > 0 || links(body) > 1) return reply({ error: "links" }, 400);
      if (await env.BUILDS.get("ft:" + ih)) return reply({ error: "wait" }, 429);
      if (!(await limit(env, "fd:" + ih + ":" + day, PER_DAY, 2 * 86400))) return reply({ error: "day" }, 429);
      await env.BUILDS.put("ft:" + ih, "1", { expirationTtl: GAP_S });
      let id = "";
      for (let i = 0; i < 5; i++) { const c = rnd(8); if (!(await env.DB.prepare("SELECT 1 FROM feedback WHERE id = ?").bind(c).first())) { id = c; break; } }
      if (!id) return reply({ error: "busy" }, 503);
      const key = rnd(24, ABC + "abcdefghijkmnpqrstuvwxyz");
      await env.DB.prepare("INSERT INTO feedback (id, cat, author, body, edit_hash, ip_hash, created) VALUES (?, ?, ?, ?, ?, ?, ?)")
        .bind(id, cat, author, body, await sha(key), ih, Date.now()).run();
      return reply({ id, key });
    }
    if (req.method === "GET" && path === "/f") {
      const cat = url.searchParams.get("cat"), page = Math.max(0, +url.searchParams.get("page") || 0), sort = url.searchParams.get("sort");
      let q = "SELECT id, cat, author, body, likes, dislikes, created FROM feedback WHERE hidden = 0", args = [];
      if (cat && FB_CATS.includes(cat)) { q += " AND cat = ?"; args.push(cat); }
      q += sort === "new" ? " ORDER BY created DESC" : " ORDER BY (likes - dislikes) DESC, created DESC";
      q += " LIMIT ? OFFSET ?"; args.push(PAGE + 1, page * PAGE);
      const r = await env.DB.prepare(q).bind(...args).all();
      const items = (r.results || []).map(frow);
      return new Response(JSON.stringify({ items: items.slice(0, PAGE), more: items.length > PAGE }),
        { headers: { ...h, "Content-Type": "application/json", "Cache-Control": "public, max-age=15" } });
    }
    m = path.match(/^\/f\/([2-9A-HJ-NP-Z]{8})$/);
    if (m && req.method === "DELETE") {
      const f = await env.DB.prepare("SELECT edit_hash FROM feedback WHERE id = ?").bind(m[1]).first();
      if (!f) return reply({ error: "missing" }, 404);
      const k = req.headers.get("X-Edit-Key");
      if (!admin() && !(k && same(await sha(k), f.edit_hash))) return reply({ error: "key" }, 403);
      await env.DB.batch([env.DB.prepare("DELETE FROM feedback WHERE id = ?").bind(m[1]), env.DB.prepare("DELETE FROM reports WHERE build_id = ?").bind("f:" + m[1]),
                          env.DB.prepare("DELETE FROM votes WHERE kind = 'f' AND item_id = ?").bind(m[1])]);
      return reply({ ok: true });
    }
    m = path.match(/^\/f\/([2-9A-HJ-NP-Z]{8})\/report$/);
    if (m && req.method === "POST") {
      if (!ALLOW.includes(origin)) return reply({ error: "origin" }, 403);
      const ih = await iph();
      let j = {}; try { j = await req.json(); } catch (e) {}
      if (!(await env.DB.prepare("SELECT 1 FROM feedback WHERE id = ? AND hidden = 0").bind(m[1]).first())) return reply({ error: "missing" }, 404);
      if (!(await limit(env, "rd:" + ih + ":" + day, REPORTS_PER_DAY, 2 * 86400))) return reply({ error: "day" }, 429);
      const ins = await env.DB.prepare("INSERT OR IGNORE INTO reports (build_id, ip_hash, reason, created) VALUES (?, ?, ?, ?)")
        .bind("f:" + m[1], ih, clean(j.reason, 200), Date.now()).run();
      if (ins.meta && ins.meta.changes) {
        await env.DB.prepare("UPDATE feedback SET reports = reports + 1, hidden = CASE WHEN reports + 1 >= ? THEN 1 ELSE hidden END WHERE id = ?")
          .bind(REPORTS_TO_HIDE, m[1]).run();
      }
      return reply({ ok: true });
    }

    // ---------- admin
    if (path.startsWith("/admin/")) {
      if (!admin()) return reply({ error: "key" }, 403);
      if (req.method === "GET" && path === "/admin/queue") {
        const r = await env.DB.prepare("SELECT * FROM builds WHERE hidden = 1 OR reports > 0 ORDER BY hidden DESC, reports DESC, created DESC LIMIT 100").all();
        const out = [];
        for (const b of r.results || []) {
          const rs = await env.DB.prepare("SELECT reason, created FROM reports WHERE build_id = ? ORDER BY created DESC LIMIT 10").bind(b.id).all();
          out.push({ ...row(b, false), hidden: !!b.hidden, reports: b.reports, reasons: (rs.results || []).map((x) => x.reason).filter(Boolean) });
        }
        const fr = await env.DB.prepare("SELECT * FROM feedback WHERE hidden = 1 OR reports > 0 ORDER BY hidden DESC, reports DESC, created DESC LIMIT 100").all();
        for (const f of fr.results || []) {
          const rs = await env.DB.prepare("SELECT reason FROM reports WHERE build_id = ? ORDER BY created DESC LIMIT 10").bind("f:" + f.id).all();
          out.push({ kind: "f", ...frow(f), hidden: !!f.hidden, reports: f.reports, reasons: (rs.results || []).map((x) => x.reason).filter(Boolean) });
        }
        return reply({ items: out });
      }
      m = path.match(/^\/admin\/(restore|ban)\/f\/([2-9A-HJ-NP-Z]{8})$/);
      if (m && req.method === "POST") {
        if (m[1] === "restore") {
          await env.DB.batch([env.DB.prepare("UPDATE feedback SET hidden = 0, reports = 0 WHERE id = ?").bind(m[2]),
                              env.DB.prepare("DELETE FROM reports WHERE build_id = ?").bind("f:" + m[2])]);
          return reply({ ok: true });
        }
        const f = await env.DB.prepare("SELECT ip_hash FROM feedback WHERE id = ?").bind(m[2]).first();
        if (!f) return reply({ error: "missing" }, 404);
        await env.DB.batch([env.DB.prepare("INSERT OR IGNORE INTO bans (ip_hash, created) VALUES (?, ?)").bind(f.ip_hash, Date.now()),
                            env.DB.prepare("UPDATE feedback SET hidden = 1 WHERE ip_hash = ?").bind(f.ip_hash),
                            env.DB.prepare("UPDATE builds SET hidden = 1 WHERE ip_hash = ?").bind(f.ip_hash)]);
        return reply({ ok: true });
      }
      m = path.match(/^\/admin\/(restore|ban)\/([2-9A-HJ-NP-Z]{8})$/);
      if (m && req.method === "POST") {
        if (m[1] === "restore") {
          await env.DB.batch([env.DB.prepare("UPDATE builds SET hidden = 0, reports = 0 WHERE id = ?").bind(m[2]),
                              env.DB.prepare("DELETE FROM reports WHERE build_id = ?").bind(m[2])]);
          return reply({ ok: true });
        }
        const b = await env.DB.prepare("SELECT ip_hash FROM builds WHERE id = ?").bind(m[2]).first();
        if (!b) return reply({ error: "missing" }, 404);
        await env.DB.batch([env.DB.prepare("INSERT OR IGNORE INTO bans (ip_hash, created) VALUES (?, ?)").bind(b.ip_hash, Date.now()),
                            env.DB.prepare("UPDATE builds SET hidden = 1 WHERE ip_hash = ?").bind(b.ip_hash),
                            env.DB.prepare("UPDATE feedback SET hidden = 1 WHERE ip_hash = ?").bind(b.ip_hash)]);
        return reply({ ok: true });
      }
    }
    return reply({ error: "not found" }, 404);
  },
};
