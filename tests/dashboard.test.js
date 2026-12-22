// Tests for the dashboard's own logic (pace, 5-hour windows, patterns), taken straight out of index.html,
// and for how the push function names limits, taken out of supabase/functions/push/index.ts.
// Run: node tests/dashboard.test.js
const fs = require("fs"), path = require("path"), assert = require("assert");

const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");

// The source of a top-level `function name(...) {...}` or `const name = ...;` in the page.
function grab(name) {
  let i = html.indexOf(`\nfunction ${name}(`);
  if (i >= 0) {
    let depth = 0, j = html.indexOf("{", i);
    for (; j < html.length; j++) {
      if (html[j] === "{") depth++;
      else if (html[j] === "}" && --depth === 0) break;
    }
    return html.slice(i, j + 1);
  }
  i = html.indexOf(`\nconst ${name} =`);
  assert(i >= 0, `${name} not found in index.html`);
  return html.slice(i, html.indexOf(";\n", i) + 1);
}

let now = Date.UTC(2026, 11, 14, 12, 0);   // the clock the page sees
const page = new Function("Date", "shown", [
  "let METER = { warning: 75, critical: 90 };",
  ...["fmtDur", "windowMs", "exact", "pace", "windows", "patterns"].map(grab),
  "return { fmtDur, pace, windows, patterns };",
].join("\n"))(class extends Date {
  constructor(...a) { super(...(a.length ? a : [now])); }
  static now() { return now; }
}, []);

const tests = [];
const test = (name, fn) => tests.push([name, fn]);
const inMs = ms => new Date(now + ms).toISOString();

test("durations read the way people say them", () => {
  assert.strictEqual(page.fmtDur(0), "now");
  assert.strictEqual(page.fmtDur(45 * 6e4), "45m");
  assert.strictEqual(page.fmtDur(125 * 6e4), "2h 5m");
  assert.strictEqual(page.fmtDur(50 * 3600e3), "2d 2h");
});

test("pace: on pace, running out, limit reached", () => {
  // 3 of 5 hours gone (60%), 30% used: on pace
  assert.strictEqual(page.pace("five_hour", { utilization: 30, resets_at: inMs(2 * 3600e3) }).cls, "good");
  // 1 of 5 hours gone, 50% used: runs out in about an hour, long before the reset
  const p = page.pace("five_hour", { utilization: 50, resets_at: inMs(4 * 3600e3) });
  assert.strictEqual(p.cls, "warn");
  assert.match(p.text, /hit the limit in ~1h 0m/);
  assert.strictEqual(page.pace("five_hour", { utilization: 100, resets_at: inMs(3600e3) }).cls, "crit");
  assert.strictEqual(page.pace("five_hour", { utilization: 50, resets_at: inMs(-1) }), null, "after the reset there's no pace");
});

test("windows: a drop in usage or 5 hours starts a new window", () => {
  const rows = [[0, 10], [60, 40], [120, 70], [180, 2], [240, 20], [600, 30]];
  const ws = page.windows(1, rows);
  assert.deepStrictEqual(ws.map(w => w.peak), [70, 20, 30]);
  assert.deepStrictEqual(ws.map(w => [w.t0, w.t1]), [[0, 120], [180, 240], [600, 600]]);
});

test("patterns: windows, average peak, near-limit windows and weekly use a day", () => {
  const end = Math.floor(now / 6e4), rows = [];
  // two days of readings every 5 minutes: each day one window that climbs to 95%, weekly rising 10% a day
  for (let m = end - 2880; m <= end; m += 5) {
    const day = Math.floor((m - (end - 2880)) / 1440), inDay = (m - (end - 2880)) % 1440;
    rows.push([m, inDay < 300 ? Math.round(inDay / 300 * 95) : null, 20 + day * 10 + inDay / 144]);
  }
  const p = page.patterns(rows, 1, 2, end);
  assert.strictEqual(p.windows, 2);
  assert.strictEqual(p.hits, 2);
  assert(p.avg >= 90 && p.avg <= 95, `average peak ${p.avg}`);   // the last reading of each window is at 93%
  assert(Math.abs(p.perDay - 10) < .5, `weekly use a day ${p.perDay}`);
  assert.strictEqual(p.grid.length, 7);
  assert.strictEqual(page.patterns(rows.slice(0, 5), 1, 2, end), null, "too few readings to say anything");
});

test("push alerts name weekly limits the way monitor.py does", () => {
  const ts = fs.readFileSync(path.join(__dirname, "..", "supabase", "functions", "push", "index.ts"), "utf8");
  const labels = ts.match(/const LABELS[^=]*= (\{[^}]*\});/)[1], body = ts.match(/function label\(key: string\) (\{[^}]*\})/)[1];
  const label = new Function(`const LABELS = ${labels}; return function (key) ${body};`)();
  assert.strictEqual(label("five_hour"), "5-hour");
  assert.strictEqual(label("seven_day"), "weekly");
  assert.strictEqual(label("seven_day_oauth_apps"), "weekly apps");
  assert.strictEqual(label("seven_day_new_model"), "weekly new model");
  assert.strictEqual(label("harbor_lantern"), "limit");
});

let failed = 0;
for (const [name, fn] of tests) {
  try { fn(); console.log("ok  ", name); }
  catch (e) { failed++; console.log("FAIL", name, "\n     ", e.message); }
}
console.log(`${tests.length - failed} of ${tests.length} passed`);
if (typeof process !== "undefined") process.exitCode = failed ? 1 : 0;
