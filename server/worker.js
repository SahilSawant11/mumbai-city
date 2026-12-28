// Room server for Mumbai at dusk multiplayer: a Cloudflare Worker with one Durable Object per room.
// Players connect to /ws (optionally ?room=name&name=Sahil). Each sends a 48-byte state packet about 10 times a second;
// the room stamps the sender's id on byte 0 and passes it to everyone else. Everything else goes as small JSON messages:
//   from a player: auth (Supabase sign-in token), name (guest gamer tag), profile (social handles and outfit), creator (the creator's key), owned (just bought: check again), chat, report, fire (lit fireworks),
//                  voice (Voice on or off), rtc (voice link setup for one other player)
//   to players:    hi, join, leave, name, profile, chat, authed, creator, err, fire, voice, rtc
// Voice itself goes straight between players (WebRTC, blender/real_voice.js); the room only passes setup messages between two
// players who both have Voice on.
// Signed-in players: SB_URL and SB_KEY in wrangler.toml point at the Supabase project. The room checks the player's token
// with Supabase and reads their reserved gamer tag from the profiles table (server/supabase.sql); they get a tick (v: 1).
// Reports are written to the Worker's logs (Cloudflare dashboard → Workers → mumbai-dusk-rooms → Logs, or npx wrangler tail).
// Payments (Razorpay, docs/store-plan.md): plain HTTPS on the same Worker, only for signed-in players.
//   GET  /pay/prices   what is for sale and for how much (public); {on:false} until the secrets below are set
//   GET  /pay/owned    the signed-in player's premium items
//   POST /pay/order    {item}: makes a Razorpay order at the server's own price
//   POST /pay/verify   {order,payment,signature}: after checkout; checks Razorpay's signature, then records the item
//   POST /pay/hook     Razorpay webhook (payment.captured, order.paid): records the item even if the page closed mid-way
// Secrets (npx wrangler secret put NAME): RZP_KEY_ID, RZP_KEY_SECRET, RZP_WEBHOOK_SECRET, SB_SERVICE_KEY (Supabase service role,
// to write public.owned, server/supabase.sql). Keys never go in the page. Premium outfits pass in rooms only for players who own them.
// Deploy from this folder: npx wrangler deploy
const MAX = 16, SIZE = 48, PUBLIC_ROOMS = 50, CHAT = 120, PER_IP = 4;
// pages allowed to connect: the site on Cloudflare (site/wrangler.toml), the Vercel site (any afterglow… or playafterglow… address, and the old marine-drive one)
// and its previews, and a local server
const ORIGIN = /^https:\/\/marine-drive\.zrfrw7zkgh\.workers\.dev$|^https:\/\/(play)?afterglow[a-z0-9-]*\.vercel\.app$|^https:\/\/marine-drive[a-z0-9-]*\.vercel\.app$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
// public rooms this copy of the Worker recently found full (each Cloudflare location keeps its own)
// more pages allowed to connect: ORIGINS in wrangler.toml, comma-separated full addresses (e.g. https://my-game.vercel.app)
const allowed = (o, env) => ORIGIN.test(o) || ((env && env.ORIGINS) || '').split(',').map(x => x.trim()).filter(Boolean).includes(o);
const FULL = new Map();
const clean = (s, n) => (typeof s === 'string' ? s : '').normalize('NFKC').replace(/[^\p{L}\p{M}\p{N} _.-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, n);

// ---- a basic word filter: words containing these (after undoing l33t spelling and doubled letters) are masked with *
const ROOTS = ['fuck', 'shit', 'bitch', 'cunt', 'whore', 'slut', 'motherf', 'ashole', 'bastard', 'retard',
  'chutiy', 'chutia', 'chotiy', 'madarch', 'madharch', 'bhench', 'behench', 'bhosd', 'harami', 'lauda', 'lavda', 'randwa'];
const WORDS = new Set(['dick', 'cock', 'pusy', 'fag', 'twat', 'wanker', 'rape', 'bsdk', 'bkl', 'mkc', 'lund', 'gandu', 'randi', 'kamine']);
const RAW = ['nigger', 'nigga', 'faggot'];
const LEET = { 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', '@': 'a', $: 's', '!': 'i' };
const bad = w => {
  const a = w.toLowerCase().replace(/[013457@$!]/g, c => LEET[c]).replace(/[^a-z]/g, ''), b = a.replace(/(.)\1+/g, '$1');
  return !!a && (WORDS.has(b) || ROOTS.some(r => b.includes(r)) || RAW.some(r => a.includes(r)));
};
const mask = s => s.split(/(\s+)/).map(w => (/\S/.test(w) && bad(w) ? '*'.repeat([...w].length) : w)).join('');

// ---- social handles: only these sites, each handle checked against the site's own rules; pages build the links themselves
const SOC = {
  instagram: /^[A-Za-z0-9._]{1,30}$/, x: /^[A-Za-z0-9_]{1,15}$/, github: /^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$/,
  linkedin: /^[A-Za-z0-9-]{3,100}$/, youtube: /^[A-Za-z0-9._-]{3,30}$/, discord: /^[a-z0-9._]{2,32}$/
};
// ---- outfit: the id of what a player wears (blender/real_fit.js); the page draws it, so a short plain id is all that passes.
// Creator outfits and wings (ids starting creator-, e.g. creator-wings) pass only for the game's creator: a player whose Supabase sign-in id is CREATOR_UID
// (a plain var in wrangler.toml), or who sent the CREATOR_KEY secret (npx wrangler secret put CREATOR_KEY). Neither is set by default,
// so nobody wears them until the creator sets one up (docs/store-plan.md, Creator outfit).
// Premium items and their price in paise (₹1 = 100). The page shows these; the server charges these. Change prices here only.
const PRICES = { 'fw-rocket': 4900, 'fw-golden': 7900, 'fw-newyear': 14900, vayu: 14900, sahyadri: 14900, shahi: 19900,
  'him-white': 2900, 'him-shorts': 2900, 'him-tracks': 2900, 'her-white': 2900, 'her-shorts': 2900, 'her-tracks': 2900,
  'wing-dawn': 14900, 'wing-raven': 14900, 'wing-ember': 14900,
  her: 4900, 'her-shirt': 4900, 'her-jacket': 4900, 'her-dress': 4900, 'her-sport': 4900, 'her-suit': 4900,
  'him-smart': 4900, 'him-denim': 4900, 'him-track': 4900, 'him-suit': 4900, noirquilt: 9900 };
// PAID false: everything in PRICES is free for everyone (creator items stay the creator's), /pay/ says payments are off.
// Set it true (and FREE false in blender/real_store.js) to sell again.
const PAID = false;
const has = (me, k) => !PAID || me.cr || (me.own || []).includes(k);
const outfit = (o, me) => (typeof o === 'string' && /^[a-z0-9-]{1,20}$/.test(o) && (!o.startsWith('creator-') || me.cr) &&
  (!PRICES[o] || has(me, o)) ? o : '');
// compare without stopping at the first different character, so timing says nothing about the key
const same = (a, b) => { if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const socials = o => {
  const out = {};
  if (o && typeof o === 'object') for (const k of Object.keys(SOC)) {
    const h = typeof o[k] === 'string' ? o[k].trim().replace(/^@/, '') : '';
    if (h && SOC[k].test(h) && Object.keys(out).length < 3) out[k] = h;
  }
  return out;
};

// ---- voice link setup: only these shapes are passed on (a session description, a network candidate, or goodbye)
const rtc = d => {
  if (!d || typeof d !== 'object') return null;
  if (d.k === 'bye') return { k: 'bye' };
  if (d.k === 'sdp') return (d.y === 'offer' || d.y === 'answer') && typeof d.s === 'string' && d.s.length < 8000 ? { k: 'sdp', y: d.y, s: d.s } : null;
  if (d.k === 'ice') return typeof d.c === 'string' && d.c.length < 600 && (d.m == null || (typeof d.m === 'string' && d.m.length < 32)) &&
    (d.i == null || (Number.isInteger(d.i) && d.i >= 0 && d.i < 16)) ? { k: 'ice', c: d.c, m: d.m == null ? null : d.m, i: d.i == null ? null : d.i } : null;
  return null;
};

// ---- payments
const enc = new TextEncoder();
const hmac = async (secret, data) => {
  const k = await crypto.subtle.importKey('raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return [...new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode(data)))].map(b => b.toString(16).padStart(2, '0')).join('');
};
const payOn = env => PAID && !!(env.RZP_KEY_ID && env.RZP_KEY_SECRET && env.SB_URL && env.SB_KEY && env.SB_SERVICE_KEY);
const sbAdmin = (env, path, init = {}) => fetch(env.SB_URL + '/rest/v1/' + path, { ...init,
  headers: { apikey: env.SB_SERVICE_KEY, Authorization: 'Bearer ' + env.SB_SERVICE_KEY, 'Content-Type': 'application/json', ...(init.headers || {}) } });
const rzp = (env, path, init = {}) => fetch('https://api.razorpay.com/v1/' + path, { ...init,
  headers: { Authorization: 'Basic ' + btoa(env.RZP_KEY_ID + ':' + env.RZP_KEY_SECRET), 'Content-Type': 'application/json' } });
const UID = /^[0-9a-f-]{36}$/;
// what a signed-in player owns (empty if payments are off or anything fails)
const owned = async (env, uid) => {
  if (!env.SB_SERVICE_KEY || !UID.test(uid || '')) return [];
  try { const r = await sbAdmin(env, 'owned?select=item&user_id=eq.' + uid); return r.ok ? (await r.json()).map(x => x.item).filter(i => PRICES[i]) : []; } catch (_) { return []; }
};
// record a paid order, once: the order's own notes say who and what, and its amount must be the price
const grant = async (env, orderId, paymentId) => {
  const o = await rzp(env, 'orders/' + encodeURIComponent(orderId));
  if (!o.ok) return null;
  const ord = await o.json(), uid = ord.notes && ord.notes.uid, item = ord.notes && ord.notes.item;
  if (!UID.test(uid || '') || !PRICES[item] || ord.amount !== PRICES[item] || ord.currency !== 'INR') return null;
  const w = await sbAdmin(env, 'owned?on_conflict=user_id,item', { method: 'POST', headers: { Prefer: 'resolution=ignore-duplicates,return=minimal' },
    body: JSON.stringify({ user_id: uid, item, order_id: orderId, payment_id: paymentId, amount: ord.amount }) });
  return w.ok ? { uid, item } : null;
};
async function pay(req, env, path) {
  const origin = req.headers.get('Origin') || '', okOrigin = allowed(origin, env);
  const h = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store',
    ...(okOrigin ? { 'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', Vary: 'Origin' } : {}) };
  const out = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: h });
  if (req.method === 'OPTIONS') return new Response(null, { status: okOrigin ? 204 : 403, headers: h });
  // Razorpay's webhook: no Origin, signed with the webhook secret over the raw body
  if (path === 'hook' && req.method === 'POST') {
    const body = await req.text();
    if (!env.RZP_WEBHOOK_SECRET || body.length > 100000 || !same(req.headers.get('X-Razorpay-Signature') || '', await hmac(env.RZP_WEBHOOK_SECRET, body))) return out({ err: 'bad signature' }, 400);
    let e; try { e = JSON.parse(body); } catch (_) { return out({ err: 'bad body' }, 400); }
    const p = e && e.payload && e.payload.payment && e.payload.payment.entity;
    if ((e.event === 'payment.captured' || e.event === 'order.paid') && p && p.order_id && payOn(env)) {
      const g = await grant(env, p.order_id, p.id);
      console.log(JSON.stringify({ paid: { event: e.event, order: p.order_id, payment: p.id, granted: g } }));
    }
    return out({ ok: 1 });
  }
  if (!okOrigin) return out({ err: 'not allowed' }, 403);
  if (path === 'prices' && req.method === 'GET') return out({ on: payOn(env), currency: 'INR', prices: PRICES });
  if (!payOn(env)) return out({ err: 'Payments are not open yet.' }, 503);
  // everything else is for signed-in players only
  const token = (req.headers.get('Authorization') || '').replace(/^Bearer /, '');
  let uid = '';
  if (token && token.length < 4096) try {
    const u = await fetch(env.SB_URL + '/auth/v1/user', { headers: { apikey: env.SB_KEY, Authorization: 'Bearer ' + token } });
    if (u.ok) { const user = await u.json(); if (user && UID.test(user.id || '')) uid = user.id; }
  } catch (_) {}
  if (!uid) return out({ err: 'Sign in to buy.' }, 401);
  if (path === 'owned' && req.method === 'GET') return out({ items: await owned(env, uid) });
  let m = {}; if (req.method === 'POST') { try { m = await req.json(); } catch (_) { m = {}; } }
  if (path === 'order' && req.method === 'POST') {
    const item = typeof m.item === 'string' ? m.item : '';
    if (!PRICES[item]) return out({ err: 'That item is not for sale.' }, 400);
    if ((await owned(env, uid)).includes(item)) return out({ err: 'You already own this.', owned: 1 }, 409);
    const r = await rzp(env, 'orders', { method: 'POST', body: JSON.stringify({ amount: PRICES[item], currency: 'INR',
      receipt: (item + '-' + uid.slice(0, 8) + '-' + Date.now().toString(36)).slice(0, 40), notes: { uid, item } }) });
    if (!r.ok) { console.log(JSON.stringify({ payErr: { step: 'order', status: r.status } })); return out({ err: 'Could not start the payment. Try again in a moment.' }, 502); }
    const o = await r.json();
    return out({ key: env.RZP_KEY_ID, order: o.id, amount: o.amount, currency: o.currency, item });
  }
  if (path === 'verify' && req.method === 'POST') {
    const { order, payment, signature } = m;
    if (typeof order !== 'string' || typeof payment !== 'string' || typeof signature !== 'string' || order.length > 64 || payment.length > 64) return out({ err: 'bad request' }, 400);
    if (!same(signature, await hmac(env.RZP_KEY_SECRET, order + '|' + payment))) return out({ err: 'Payment could not be checked.' }, 400);
    // the payment must belong to this order and have gone through; capture it if the account doesn't capture on its own
    const pr = await rzp(env, 'payments/' + encodeURIComponent(payment));
    if (!pr.ok) return out({ err: 'Payment could not be checked.' }, 502);
    let p = await pr.json();
    if (p.order_id !== order) return out({ err: 'Payment could not be checked.' }, 400);
    if (p.status === 'authorized') { const c = await rzp(env, 'payments/' + encodeURIComponent(payment) + '/capture', { method: 'POST', body: JSON.stringify({ amount: p.amount, currency: p.currency }) }); if (c.ok) p = await c.json(); }
    if (p.status !== 'captured') return out({ err: 'Payment has not gone through yet.' }, 402);
    const g = await grant(env, order, payment);
    if (!g || g.uid !== uid) return out({ err: 'Payment could not be recorded. It is safe: write to us and we will sort it out.' }, 500);
    console.log(JSON.stringify({ paid: { event: 'verify', order, payment, item: g.item } }));
    return out({ ok: 1, item: g.item, items: await owned(env, uid) });
  }
  return out({ err: 'not found' }, 404);
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname.startsWith('/pay/')) return pay(req, env, url.pathname.slice(5));
    if (url.pathname !== '/ws') return new Response('Mumbai at dusk rooms\n');
    if (req.headers.get('Upgrade') !== 'websocket') return new Response('Expected a WebSocket', { status: 426 });
    const origin = req.headers.get('Origin') || '';
    if (!allowed(origin, env)) return new Response('Not allowed', { status: 403 });
    const room = clean(url.searchParams.get('room'), 24).toLowerCase().replace(/[^a-z0-9-]/g, '');
    // a named room is shared by everyone with the link; otherwise fill public rooms one after another
    const names = room ? ['r-' + room] : Array.from({ length: PUBLIC_ROOMS }, (_, i) => 'pub-' + i);
    // each room asked costs a request on the daily allowance, so skip rooms that were full a moment ago
    const now = Date.now();
    for (const n of names) {
      if (!room && now - (FULL.get(n) || 0) < 15000) continue;
      const res = await env.ROOM.get(env.ROOM.idFromName(n)).fetch(req);
      if (res.status !== 409) { FULL.delete(n); return res; }
      FULL.set(n, now);
    }
    return new Response('All rooms are full', { status: 409 });
  }
};

export class Room {
  constructor(state, env) { this.state = state; this.env = env; this.said = new Map(); }
  info(ws) { try { return ws.deserializeAttachment() || {}; } catch (_) { return {}; } }
  save(ws, me) { try { ws.serializeAttachment(me); } catch (_) {} }
  send(ws, m) { try { ws.send(m); } catch (_) {} }
  others(ws, m) { for (const w of this.state.getWebSockets()) if (w !== ws) this.send(w, m); }
  all(m) { for (const w of this.state.getWebSockets()) this.send(w, m); }
  pub(me) { return { id: me.id, name: me.name, v: me.v ? 1 : 0, s: me.s || {}, o: me.o || '', w: me.w || '', vo: me.vo ? 1 : 0 }; }
  async fetch(req) {
    const socks = this.state.getWebSockets();
    if (socks.length >= MAX) return new Response('Room full', { status: 409 });
    // at most PER_IP players from one network address in a room, so one script can't fill rooms on its own
    const ip = req.headers.get('CF-Connecting-IP') || '';
    if (ip && socks.filter(w => this.info(w).ip === ip).length >= PER_IP) return new Response('Room full', { status: 409 });
    const used = new Set(socks.map(w => this.info(w).id));
    let id = 1; while (used.has(id)) id++;
    const name = mask(clean(new URL(req.url).searchParams.get('name'), 16)) || 'Guest ' + id;
    const [client, server] = Object.values(new WebSocketPair());
    this.state.acceptWebSocket(server);
    const me = { id, name, ip, v: 0, uid: '', s: {}, n: 0, t: 0, cb: 5, ct: Date.now(), rt: 0, at: 0, nt: 0, pt: 0, vo: 0, vt: 0, rb: 60, rc: Date.now() };
    this.save(server, me);
    this.send(server, JSON.stringify({ t: 'hi', id, peers: socks.map(w => this.pub(this.info(w))) }));
    this.others(server, JSON.stringify({ t: 'join', ...this.pub(me) }));
    return new Response(null, { status: 101, webSocket: client });
  }
  async webSocketMessage(ws, msg) {
    let me = this.info(ws);
    if (typeof msg !== 'string') {
      if (msg.byteLength !== SIZE) return;
      // at most 15 packets a second per player
      const now = Date.now();
      if (now - me.t > 1000) { me.t = now; me.n = 0; }
      if (++me.n > 15) return;
      this.save(ws, me);
      const b = new Uint8Array(msg); b[0] = me.id;
      this.others(ws, b);
      return;
    }
    if (msg.length > 9000) return;
    let m; try { m = JSON.parse(msg); } catch (_) { return; }
    if (!m || typeof m !== 'object') return;
    const now = Date.now();
    if (m.t === 'name') {
      // guests choose their tag; a signed-in player's tag comes from their profile
      if (me.v || now - me.nt < 1000) return;
      me.nt = now;
      me.name = mask(clean(m.name, 16)) || me.name; this.save(ws, me);
      this.others(ws, JSON.stringify({ t: 'name', id: me.id, name: me.name, v: 0 }));
    } else if (m.t === 'profile') {
      if (now - me.pt < 2000) return;
      me.pt = now;
      me.s = socials(m.s); me.ow = typeof m.o === 'string' ? m.o.slice(0, 20) : ''; me.o = outfit(m.o, me); me.ww = typeof m.w === 'string' && (m.w.startsWith('wing-') || m.w === 'creator-wings') ? m.w.slice(0, 20) : ''; me.w = outfit(me.ww, me); this.save(ws, me);
      this.others(ws, JSON.stringify({ t: 'profile', id: me.id, s: me.s, o: me.o, w: me.w || '' }));
    } else if (m.t === 'chat') {
      // up to 5 messages in a burst, then one every 2 seconds
      me.cb = Math.min(5, me.cb + (now - me.ct) / 2000); me.ct = now;
      if (me.cb < 1) { this.save(ws, me); this.send(ws, JSON.stringify({ t: 'err', why: 'slow' })); return; }
      const text = mask((typeof m.text === 'string' ? m.text : '').normalize('NFKC').replace(/[\p{Cc}\p{Cf}\u2028\u2029]/gu, ' ').replace(/\s+/g, ' ').trim()).slice(0, CHAT);
      if (!text) return;
      me.cb -= 1; this.save(ws, me);
      const log = this.said.get(me.id) || []; log.push(text); if (log.length > 5) log.shift(); this.said.set(me.id, log);
      this.all(JSON.stringify({ t: 'chat', id: me.id, text }));
    } else if (m.t === 'fire') {
      // fireworks: only packs this player owns (the creator has them all), one every 2.5 seconds, the long show every 20
      if (typeof m.k !== 'string' || !m.k.startsWith('fw-') || !PRICES[m.k] || !has(me, m.k) || now < (me.ft || 0)) return;
      if (![m.x, m.y, m.z, m.a].every(v => Number.isFinite(v) && Math.abs(v) < 1e5)) return;
      me.ft = now + (m.k === 'fw-newyear' ? 19000 : 2400); this.save(ws, me);
      this.others(ws, JSON.stringify({ t: 'fire', id: me.id, k: m.k, x: m.x, y: m.y, z: m.z, a: m.a }));
    } else if (m.t === 'voice') {
      if (now - me.vt < 300) return;
      me.vt = now; me.vo = m.on ? 1 : 0; this.save(ws, me);
      this.others(ws, JSON.stringify({ t: 'voice', id: me.id, on: me.vo }));
    } else if (m.t === 'rtc') {
      // link setup for one other player: both must have Voice on; up to 60 at once, then 15 a second
      me.rb = Math.min(60, me.rb + (now - me.rc) * 0.015); me.rc = now;
      if (!me.vo || me.rb < 1) { this.save(ws, me); return; }
      me.rb -= 1; this.save(ws, me);
      const d = rtc(m.d);
      if (!d || typeof m.to !== 'number' || m.to === me.id) return;
      const to = this.state.getWebSockets().find(w => this.info(w).id === m.to);
      if (to && this.info(to).vo) this.send(to, JSON.stringify({ t: 'rtc', from: me.id, d }));
    } else if (m.t === 'report') {
      if (now - me.rt < 10000) return;
      const them = this.state.getWebSockets().map(w => this.info(w)).find(o => o.id === m.id && o.id !== me.id);
      if (!them) return;
      me.rt = now; this.save(ws, me);
      console.log(JSON.stringify({ report: { from: { name: me.name, uid: me.uid || null }, about: { name: them.name, uid: them.uid || null, signedIn: !!them.v }, lastMessages: this.said.get(them.id) || [] } }));
    } else if (m.t === 'creator') {
      // the creator's key, kept in their own browser; a few tries per connection, one every 5 seconds
      const key = (this.env || {}).CREATOR_KEY;
      if (me.cr || !key || key.length < 16 || (me.ck || 0) >= 5 || now - (me.ckt || 0) < 5000) return;
      me.ck = (me.ck || 0) + 1; me.ckt = now;
      if (same(m.key, key)) this.crown(ws, me); else this.save(ws, me);
    } else if (m.t === 'owned') {
      // just bought something: read what this signed-in player owns again, then let the outfit they asked for through
      if (!me.uid || now - (me.ot || 0) < 5000) return;
      me.ot = now; this.save(ws, me);
      const own = await owned(this.env || {}, me.uid);
      me = this.info(ws); me.own = own;
      if ((me.ow || '') !== (me.o || '') || (me.ww || '') !== (me.w || '')) { me.o = outfit(me.ow || '', me); me.w = outfit(me.ww || '', me); this.others(ws, JSON.stringify({ t: 'profile', id: me.id, s: me.s, o: me.o, w: me.w || '' })); }
      this.save(ws, me);
    } else if (m.t === 'auth') {
      if (now - me.at < 3000) return;
      me.at = now; this.save(ws, me);
      const who = await this.verify(m.token);
      me = this.info(ws);
      if (!who) { this.send(ws, JSON.stringify({ t: 'authed', ok: false })); return; }
      me.v = 1; me.uid = who.uid; me.name = who.tag; me.own = await owned(this.env || {}, who.uid); this.save(ws, me);
      this.send(ws, JSON.stringify({ t: 'authed', ok: true, name: me.name }));
      this.others(ws, JSON.stringify({ t: 'name', id: me.id, name: me.name, v: 1 }));
      const cu = (this.env || {}).CREATOR_UID;
      if (cu && !me.cr && me.uid === cu) this.crown(ws, me);
      else if ((me.ow || '') !== (me.o || '') || (me.ww || '') !== (me.w || '')) { me.o = outfit(me.ow || '', me); me.w = outfit(me.ww || '', me); this.save(ws, me); this.others(ws, JSON.stringify({ t: 'profile', id: me.id, s: me.s, o: me.o, w: me.w || '' })); }
    }
  }
  // the creator is in: tell them, and put on the creator outfit they asked for before the room knew who they were
  crown(ws, me) {
    me.cr = 1; this.save(ws, me);
    this.send(ws, JSON.stringify({ t: 'creator', ok: 1 }));
    if ((me.ow || '') !== (me.o || '') || (me.ww || '') !== (me.w || '')) { me.o = outfit(me.ow || '', me); me.w = outfit(me.ww || '', me); this.save(ws, me); this.others(ws, JSON.stringify({ t: 'profile', id: me.id, s: me.s, o: me.o, w: me.w || '' })); }
  }
  // ask Supabase who the token belongs to, then read their reserved gamer tag
  async verify(token) {
    const { SB_URL, SB_KEY } = this.env || {};
    if (!SB_URL || !SB_KEY || typeof token !== 'string' || !token || token.length > 4096) return null;
    try {
      const h = { apikey: SB_KEY, Authorization: 'Bearer ' + token };
      const u = await fetch(SB_URL + '/auth/v1/user', { headers: h });
      if (!u.ok) return null;
      const user = await u.json();
      if (!user || typeof user.id !== 'string') return null;
      const r = await fetch(SB_URL + '/rest/v1/profiles?select=tag&id=eq.' + encodeURIComponent(user.id), { headers: h });
      if (!r.ok) return null;
      const rows = await r.json(), tag = rows && rows[0] && rows[0].tag;
      return typeof tag === 'string' && /^[A-Za-z0-9_]{3,16}$/.test(tag) ? { uid: user.id, tag } : null;
    } catch (_) { return null; }
  }
  bye(ws) { const me = this.info(ws); this.said.delete(me.id); this.others(ws, JSON.stringify({ t: 'leave', id: me.id })); }
  async webSocketClose(ws) { this.bye(ws); try { ws.close(); } catch (_) {} }
  async webSocketError(ws) { this.bye(ws); }
}
