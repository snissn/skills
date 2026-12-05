#!/usr/bin/env node
// Local live-data preview proxy: serves local HTML file while proxying /api/* to upstream.
import http from 'node:http';
import fs from 'node:fs';

const htmlPath = process.argv[2];
const upstream = process.argv[3] || 'http://192.168.0.185:7337';
const port = Number(process.argv[4] || 7399);

const srv = http.createServer(async (req, res) => {
  try {
    if (req.url === '/' || req.url.startsWith('/dashboard')) {
      const html = fs.readFileSync(htmlPath);
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(html);
      return;
    }
    const target = upstream + req.url;
    const up = await fetch(target, { method: req.method });
    const buf = Buffer.from(await up.arrayBuffer());
    res.writeHead(up.status, { 'Content-Type': up.headers.get('content-type') || 'application/json' });
    res.end(buf);
  } catch (e) {
    res.writeHead(502, { 'Content-Type': 'text/plain' });
    res.end(String(e));
  }
});

srv.listen(port, '127.0.0.1', () => {
  console.log(`PREVIEW_READY http://127.0.0.1:${port}/dashboard -> ${upstream}`);
});
