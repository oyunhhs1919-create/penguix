/**
 * Penguix Debian proxy — Cloudflare Worker.
 *
 * GitHub Pages statiktir, istek yonlendiremez. Bu Worker, Debian arsivini
 * kendi alan adiniz altinda onbellekli olarak yayinlar; apt istekleri buraya
 * gelir, Worker baytlari degistirmeden deb.debian.org'dan alir. Imzalar
 * bozulmaz cunku govde aynen gecer.
 *
 * Yayin:  npx wrangler deploy tools/debian-proxy-worker.js --name penguix-deb
 * Rota :  deb.penguix.org/debian/*  ->  bu Worker
 */

const UPSTREAM = "https://deb.debian.org";
const PREFIX = "/debian";
const ALLOWED = [/^\/debian\/(dists|pool)\//, /^\/debian\/(ls-lR\.gz|project\/trace)$/];
const CACHE_TTL = 6 * 60 * 60;

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (url.pathname === "/" || url.pathname === "") {
      return new Response(help(url.origin), {
        headers: { "content-type": "text/plain; charset=utf-8" },
      });
    }

    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("method not allowed\n", { status: 405 });
    }

    if (!ALLOWED.some((re) => re.test(url.pathname))) {
      return new Response("path not allowed\n", { status: 403 });
    }

    const upstreamPath = url.pathname.slice(PREFIX.length) || "/";
    const target = UPSTREAM + upstreamPath + url.search;
    const range = request.headers.get("range");

    const cache = caches.default;
    const cacheKey = new Request(target, { method: "GET" });

    if (!range) {
      const hit = await cache.match(cacheKey);
      if (hit) return withHeaders(hit, "HIT");
    }

    const upstream = await fetch(target, {
      method: request.method,
      headers: {
        "user-agent": "penguix-deb-proxy/1.0",
        ...(range ? { range } : {}),
        "if-none-match": request.headers.get("if-none-match") || "",
      },
      redirect: "follow",
    });

    const headers = new Headers();
    for (const h of ["content-type", "content-length", "content-range", "etag", "last-modified", "accept-ranges"]) {
      const v = upstream.headers.get(h);
      if (v) headers.set(h, v);
    }

    const cacheable = upstream.ok && !range && request.method === "GET";
    if (cacheable) {
      headers.set("cache-control", `public, max-age=${CACHE_TTL}`);
      const toCache = new Response(upstream.clone().body, { status: 200, headers });
      ctx.waitUntil(cache.put(cacheKey, toCache));
    }

    return new Response(upstream.body, { status: upstream.status, headers: withHeaders(headers, "MISS") });
  },
};

function withHeaders(res, state) {
  const headers = new Headers(res.headers);
  headers.set("x-penguix-cache", state);
  headers.set("access-control-allow-origin", "*");
  return new Response(res.body, { status: res.status, headers });
}

function help(origin) {
  return [
    "Penguix Debian proxy",
    "",
    `  deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] ${origin}${PREFIX} forky main contrib non-free-firmware`,
    "",
    "Yalniz /debian/dists/ ve /debian/pool/ yollari aciktir.",
    "Icerik bayt bayt aynen aktarilir; imza dogrulamasi bozulmaz.",
    "",
  ].join("\n");
}
