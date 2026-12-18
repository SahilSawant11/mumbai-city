// Room server for Mumbai at dusk multiplayer: a Cloudflare Worker with one Durable Object per room.
// Players connect to /ws (optionally ?room=name&name=Sahil). Each sends a 48-byte state packet about 10 times a second;
// the room stamps the sender's id on byte 0 and passes it to everyone else. Join and leave go out as small JSON messages.
// Deploy from this folder: npx wrangler deploy
const MAX = 16, SIZE = 48, PUBLIC_ROOMS = 50;
// pages allowed to connect: the live site, its Vercel previews, and a local server
const ORIGIN = /^https:\/\/marine-drive[a-z0-9-]*\.vercel\.app$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
const clean = (s, n) => (s || '').normalize('NFKC').replace(/[^\p{L}\p{N} _.-]/gu, '').trim().slice(0, n);

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname !== '/ws') return new Response('Mumbai at dusk rooms\n');
    if (req.headers.get('Upgrade') !== 'websocket') return new Response('Expected a WebSocket', { status: 426 });
    const origin = req.headers.get('Origin') || '';
    if (!ORIGIN.test(origin)) return new Response('Not allowed', { status: 403 });
    const room = clean(url.searchParams.get('room'), 24).toLowerCase().replace(/[^a-z0-9-]/g, '');
    // a named room is shared by everyone with the link; otherwise fill public rooms one after another
    const names = room ? ['r-' + room] : Array.from({ length: PUBLIC_ROOMS }, (_, i) => 'pub-' + i);
    for (const n of names) {
      const res = await env.ROOM.get(env.ROOM.idFromName(n)).fetch(req);
      if (res.status !== 409) return res;
    }
    return new Response('All rooms are full', { status: 409 });
  }
};

export class Room {
  constructor(state) { this.state = state; }
  info(ws) { try { return ws.deserializeAttachment() || {}; } catch (_) { return {}; } }
  send(ws, m) { try { ws.send(m); } catch (_) {} }
  async fetch(req) {
    const socks = this.state.getWebSockets();
    if (socks.length >= MAX) return new Response('Room full', { status: 409 });
    const used = new Set(socks.map(w => this.info(w).id));
    let id = 1; while (used.has(id)) id++;
    const name = clean(new URL(req.url).searchParams.get('name'), 16) || 'Guest ' + id;
    const [client, server] = Object.values(new WebSocketPair());
    this.state.acceptWebSocket(server);
    server.serializeAttachment({ id, name, n: 0, t: 0 });
    this.send(server, JSON.stringify({ t: 'hi', id, peers: socks.map(w => ({ id: this.info(w).id, name: this.info(w).name })) }));
    const j = JSON.stringify({ t: 'join', id, name });
    for (const w of socks) this.send(w, j);
    return new Response(null, { status: 101, webSocket: client });
  }
  async webSocketMessage(ws, msg) {
    const me = this.info(ws);
    if (typeof msg === 'string') {
      // the only text message a player sends is a new name
      let m; try { m = JSON.parse(msg); } catch (_) { return; }
      if (m.t !== 'name') return;
      me.name = clean(m.name, 16) || me.name; ws.serializeAttachment(me);
      const out = JSON.stringify({ t: 'name', id: me.id, name: me.name });
      for (const w of this.state.getWebSockets()) if (w !== ws) this.send(w, out);
      return;
    }
    if (msg.byteLength !== SIZE) return;
    // at most 15 packets a second per player
    const now = Date.now();
    if (now - me.t > 1000) { me.t = now; me.n = 0; }
    if (++me.n > 15) return;
    ws.serializeAttachment(me);
    const b = new Uint8Array(msg); b[0] = me.id;
    for (const w of this.state.getWebSockets()) if (w !== ws) this.send(w, b);
  }
  bye(ws) {
    const out = JSON.stringify({ t: 'leave', id: this.info(ws).id });
    for (const w of this.state.getWebSockets()) if (w !== ws) this.send(w, out);
  }
  async webSocketClose(ws) { this.bye(ws); try { ws.close(); } catch (_) {} }
  async webSocketError(ws) { this.bye(ws); }
}
