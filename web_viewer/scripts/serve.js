// Tiny static file server for the 3D showcase. No dependencies.
// Usage: node scripts/serve.js [port]   (default 8123 — NEVER 8080/8081, the LLM lives there)
import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(fileURLToPath(import.meta.url), '..', '..'); // web_viewer/
const PORT = Number(process.argv[2]) || 8123;
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.glb': 'model/gltf-binary',
  '.gltf': 'model/gltf+json', '.hdr': 'application/octet-stream',
  '.bin': 'application/octet-stream', '.wasm': 'application/wasm',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.webp': 'image/webp',
  '.md': 'text/plain; charset=utf-8', '.txt': 'text/plain; charset=utf-8',
};

const server = createServer(async (req, res) => {
  const send = (code, body, type) => {
    res.writeHead(code, { 'Content-Type': type, 'Content-Length': Buffer.byteLength(body ?? ''), 'Cache-Control': 'no-store' });
    res.end(req.method === 'HEAD' ? undefined : body); // HEAD support (used by the GLB presence check)
  };
  try {
    let rel = decodeURIComponent(new URL(req.url, 'http://x').pathname).replace(/^\/+/, '');
    // App-facing aliases: /data/* and /models/* map into public/ (the asset web root),
    // while index.html, src/ and vendor/ stay at the web_viewer root.
    if (/^(data|models)\//.test(rel)) rel = `public/${rel}`;
    let p = join(ROOT, normalize(rel));
    // Containment must respect a path-separator boundary: a bare prefix test lets
    // `../realestate_other/...` through when the sibling shares the ROOT prefix.
    if (p !== ROOT && !p.startsWith(ROOT + sep)) return send(403, '403 Forbidden', 'text/plain');
    const st = await stat(p).catch(() => null);
    if (st?.isDirectory()) p = join(p, 'index.html');
    const buf = await readFile(p); // throws -> 404 below
    send(200, buf, MIME[extname(p).toLowerCase()] ?? 'application/octet-stream');
  } catch {
    send(404, '404 Not Found', 'text/plain; charset=utf-8');
  }
});
server.listen(PORT, '127.0.0.1', () => console.log(`Showcase → http://localhost:${PORT}`));