#!/usr/bin/env node
// Zero-dependency Chrome CDP screenshot + DOM/layout geometry auditor.
// Usage: node ui_audit.mjs <url> <out_dir> [viewports_csv] [tabs_csv]
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const url = process.argv[2] || 'http://192.168.0.185:7337/dashboard';
const outDir = process.argv[3] || '/tmp/ui_audit';
const viewports = (process.argv[4] || '1440x900,1280x800,960x900').split(',').map(s => {
  const [w, h] = s.split('x').map(Number);
  return { name: s, width: w, height: h };
});
const tabs = (process.argv[5] || 'all,fleet,activity,repos,tools').split(',').filter(Boolean);

fs.mkdirSync(outDir, { recursive: true });

const chromePath = [
  process.env.CHROME_PATH,
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
].find(p => p && fs.existsSync(p));

if (!chromePath) {
  console.error('No Chrome/Chromium binary found');
  process.exit(1);
}

const port = 9222 + Math.floor(Math.random() * 500);
const userDataDir = path.join(outDir, '.chrome_profile');
fs.rmSync(userDataDir, { recursive: true, force: true });

const chrome = spawn(chromePath, [
  '--headless=new',
  `--remote-debugging-port=${port}`,
  `--user-data-dir=${userDataDir}`,
  '--no-first-run',
  '--no-default-browser-check',
  '--disable-gpu',
  '--hide-scrollbars',
  'about:blank',
], { stdio: 'ignore' });

async function waitForJSON(endpoint, tries = 40) {
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(endpoint);
      if (res.ok) return await res.json();
    } catch {}
    await new Promise(r => setTimeout(r, 200));
  }
  throw new Error(`Timed out waiting for ${endpoint}`);
}

class CDP {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.id = 0;
    this.pending = new Map();
    this.consoleErrors = [];
    this.failedRequests = [];
    this.ready = new Promise((resolve, reject) => {
      this.ws.addEventListener('open', resolve);
      this.ws.addEventListener('error', reject);
    });
    this.ws.addEventListener('message', ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      } else if (msg.method === 'Runtime.exceptionThrown') {
        this.consoleErrors.push(msg.params?.exceptionDetails?.text || 'exception');
      } else if (msg.method === 'Log.entryAdded' && msg.params?.entry?.level === 'error') {
        this.consoleErrors.push(msg.params.entry.text);
      } else if (msg.method === 'Network.loadingFailed') {
        this.failedRequests.push(msg.params?.errorText || 'failed');
      }
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  async evalJSON(expr) {
    const res = await this.send('Runtime.evaluate', {
      expression: `JSON.stringify((() => { ${expr} })())`,
      returnByValue: true,
      awaitPromise: true,
    });
    if (res.exceptionDetails) throw new Error(res.exceptionDetails.text);
    return JSON.parse(res.result.value);
  }
  close() {
    this.ws.close();
  }
}

const AUDIT_EXPR = `
  const vw = window.innerWidth, vh = window.innerHeight;
  const docOverflowX = Math.max(0, document.documentElement.scrollWidth - vw);
  const visible = el => {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  const wrappedButtons = [];
  for (const b of document.querySelectorAll('button, a.btn')) {
    if (!visible(b)) continue;
    const r = b.getBoundingClientRect();
    const st = getComputedStyle(b);
    const lh = parseFloat(st.lineHeight) || (parseFloat(st.fontSize) * 1.25);
    const lines = Math.round((r.height - parseFloat(st.paddingTop) - parseFloat(st.paddingBottom)) / Math.max(10, lh));
    if (r.height > 44 || lines > 1) {
      wrappedButtons.push({ text: (b.innerText || '').trim().slice(0, 40), w: Math.round(r.width), h: Math.round(r.height), lines });
    }
  }
  const squishedCells = [];
  for (const td of document.querySelectorAll('td, th')) {
    if (!visible(td)) continue;
    const r = td.getBoundingClientRect();
    const txt = (td.innerText || '').trim();
    if (txt.length >= 4 && r.width < 46) {
      squishedCells.push({ text: txt.slice(0, 30), w: Math.round(r.width), h: Math.round(r.height) });
    }
  }
  const overflowingTables = [];
  for (const tw of document.querySelectorAll('.table-wrap')) {
    if (!visible(tw)) continue;
    if (tw.scrollWidth > tw.clientWidth + 4) {
      const sec = tw.closest('section');
      overflowingTables.push({
        section: sec?.id || 'unknown',
        scrollWidth: Math.round(tw.scrollWidth),
        clientWidth: Math.round(tw.clientWidth),
        overflowPx: Math.round(tw.scrollWidth - tw.clientWidth),
      });
    }
  }
  const pillCounts = [];
  let totalPills = 0;
  for (const sec of document.querySelectorAll('main > section')) {
    if (!visible(sec)) continue;
    const pills = [...sec.querySelectorAll('.pill, .badge, .tag')].filter(visible);
    totalPills += pills.length;
    if (pills.length > 0) pillCounts.push({ section: sec.id || 'unnamed', count: pills.length });
  }
  const header = document.querySelector('header');
  const headerH = header && visible(header) ? Math.round(header.getBoundingClientRect().height) : 0;
  const sections = [...document.querySelectorAll('main > section, .kpis')].filter(visible).map(s => {
    const r = s.getBoundingClientRect();
    return { id: s.id || s.className, top: Math.round(r.top + window.scrollY), h: Math.round(r.height), w: Math.round(r.width) };
  });
  const totalHeight = Math.round(document.documentElement.scrollHeight);
  const clippedInputs = [];
  for (const el of document.querySelectorAll('input, select')) {
    if (!visible(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > vw + 2) clippedInputs.push({ id: el.id || el.tagName, right: Math.round(r.right), vw });
  }
  return {
    viewport: { vw, vh },
    docOverflowX,
    headerH,
    totalHeight,
    scrollPages: +(totalHeight / vh).toFixed(2),
    wrappedButtonsCount: wrappedButtons.length,
    wrappedButtons: wrappedButtons.slice(0, 15),
    squishedCellsCount: squishedCells.length,
    squishedCells: squishedCells.slice(0, 15),
    overflowingTables,
    clippedInputs,
    totalPills,
    pillCounts,
    sections,
  };
`;

try {
  const targets = await waitForJSON(`http://127.0.0.1:${port}/json/list`);
  const pageTarget = targets.find(t => t.type === 'page') || targets[0];
  const cdp = new CDP(pageTarget.webSocketDebuggerUrl);
  await cdp.ready;
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Log.enable');
  await cdp.send('Network.enable');

  const report = { url, capturedAt: new Date().toISOString(), audits: {}, consoleErrors: [], failedRequests: [] };

  for (const vp of viewports) {
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width: vp.width, height: vp.height, deviceScaleFactor: 2, mobile: false,
    });
    await cdp.send('Page.navigate', { url });
    await new Promise(r => setTimeout(r, 1000));
    await cdp.evalJSON(`try { localStorage.removeItem('treedb_dash_view'); } catch {} if (typeof setDashboardView === 'function') setDashboardView('fleet', false); return true;`);
    await new Promise(r => setTimeout(r, 2500));

    // Capture above-the-fold screenshot at default view
    const shotFold = await cdp.send('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(path.join(outDir, `fold_${vp.name}.png`), Buffer.from(shotFold.data, 'base64'));

    // Capture full-page screenshot (capped at 4500px height so readable in vision)
    const audit = await cdp.evalJSON(AUDIT_EXPR);
    report.audits[vp.name] = audit;

    if (vp.name === '1440x900') {
      const fullH = Math.min(audit.totalHeight, 4800);
      const shotFull = await cdp.send('Page.captureScreenshot', {
        format: 'png',
        clip: { x: 0, y: 0, width: vp.width, height: fullH, scale: 1 },
        captureBeyondViewport: true,
      });
      fs.writeFileSync(path.join(outDir, `full_${vp.name}.png`), Buffer.from(shotFull.data, 'base64'));

      // Also capture each workspace view tab if setDashboardView exists
      for (const tab of tabs) {
        if (tab === 'all') continue;
        const ok = await cdp.evalJSON(`
          if (typeof setDashboardView === 'function') { setDashboardView(${JSON.stringify(tab)}); return true; }
          return false;
        `);
        if (!ok) continue;
        await new Promise(r => setTimeout(r, 600));
        const tabAudit = await cdp.evalJSON(AUDIT_EXPR);
        report.audits[`${vp.name}_tab_${tab}`] = tabAudit;
        const tabShot = await cdp.send('Page.captureScreenshot', { format: 'png' });
        fs.writeFileSync(path.join(outDir, `tab_${tab}_${vp.name}.png`), Buffer.from(tabShot.data, 'base64'));
      }
    }
  }

  report.consoleErrors = cdp.consoleErrors;
  report.failedRequests = cdp.failedRequests;
  fs.writeFileSync(path.join(outDir, 'audit.json'), JSON.stringify(report, null, 2));
  console.log('AUDIT_COMPLETE', path.join(outDir, 'audit.json'));
  cdp.close();
} finally {
  chrome.kill('SIGTERM');
  await new Promise(r => setTimeout(r, 350));
  try { fs.rmSync(userDataDir, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }); } catch {}
}
