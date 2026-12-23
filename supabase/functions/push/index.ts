// Sends web-push alerts (iPhone home-screen app, Chrome, Edge, Firefox) when a limit passes one of the person's alert
// levels, or resets after heavy use. The PC monitor calls this with its own sign-in right after each save, so it only
// ever acts on that person's fresh numbers. The private push key is the VAPID_PRIVATE secret, never in the repo.
import { createClient } from "npm:@supabase/supabase-js@2";
import webpush from "npm:web-push@3.6.7";

const VAPID_PUBLIC = "BOePOHHnIdtTtmpGb-mN1yPHYpLVL_LakhHPVHmBrQLIFhlVE_A9stZGQ7_i4M_aobNCoYtptISFtolaJSfVQVE";
const SITE = "https://aimoni.dpdns.org/";
// Same names as monitor.py's label(), so phone and Windows alerts read alike.
const LABELS: Record<string, string> = {
  five_hour: "5-hour", seven_day: "weekly", seven_day_opus: "weekly Opus", seven_day_sonnet: "weekly Sonnet",
  seven_day_oauth_apps: "weekly apps",
};
const label = (key: string) =>
  LABELS[key] ?? (key.startsWith("seven_day_") ? "weekly " + key.slice(10).replaceAll("_", " ") : "limit");
const NEW_WINDOW_MS = 10 * 60e3;
const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

function duration(ms: number) {
  const m = Math.max(0, Math.round(ms / 60e3)), h = Math.floor(m / 60), d = Math.floor(h / 24);
  return d ? `${d}d ${h % 24}h` : h ? `${h}h ${m % 60}m` : `${m}m`;
}
function quiet(s: { quiet_start: number | null; quiet_end: number | null; tz: string } | null) {
  if (!s || s.quiet_start == null || s.quiet_end == null) return false;
  let hour: number;
  try { hour = +new Intl.DateTimeFormat("en-US", { hour: "numeric", hourCycle: "h23", timeZone: s.tz }).format(new Date()); }
  catch { return false; }
  return s.quiet_start <= s.quiet_end ? hour >= s.quiet_start && hour < s.quiet_end : hour >= s.quiet_start || hour < s.quiet_end;
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const token = (req.headers.get("Authorization") || "").replace(/^Bearer /, "");
  const { data: { user } } = await db.auth.getUser(token);
  if (!user) return json({ error: "Sign in first" }, 401);
  const privateKey = Deno.env.get("VAPID_PRIVATE");
  if (!privateKey) return json({ error: "Push isn't set up on the server" }, 503);
  webpush.setVapidDetails(SITE, VAPID_PUBLIC, privateKey);

  const [latest, settings, subs, states] = await Promise.all([
    db.from("usage_latest").select("updated_at,data").eq("user_id", user.id).maybeSingle(),
    db.from("alert_settings").select("levels,quiet_start,quiet_end,tz").eq("user_id", user.id).maybeSingle(),
    db.from("push_subscriptions").select("endpoint,p256dh,auth").eq("user_id", user.id),
    db.from("push_state").select("key,reset_at,level").eq("user_id", user.id),
  ]);
  const d = latest.data?.data;
  if (!d || Date.now() - new Date(latest.data!.updated_at).getTime() > 15 * 60e3) return json({ sent: 0, reason: "no fresh numbers" });

  const levels = [...(settings.data?.levels ?? [80, 95])].sort((a, b) => a - b);
  const seen = new Map((states.data ?? []).map((s) => [s.key, s]));
  const limits: [string, string, { utilization?: number; resets_at?: string }][] = [];
  for (const [k, v] of Object.entries(d.subscription ?? {})) if (k !== "extra_usage") limits.push([k, "Claude", v as never]);
  if (!d.openai_error) for (const [k, v] of Object.entries(d.openai?.limits ?? {})) limits.push(["chatgpt:" + k, "ChatGPT", v as never]);

  const messages: { title: string; body: string; tag: string }[] = [];
  const updates = [];
  for (const [key, who, u] of limits) {
    if (!u || u.utilization == null || !u.resets_at) continue;
    const name = `${who} ${label(key.replace("chatgpt:", ""))}`;
    const reset = new Date(u.resets_at).getTime(), old = seen.get(key);
    let level = old?.level ?? 0;
    const oldReset = old?.reset_at ? new Date(old.reset_at).getTime() : 0;
    if (!oldReset || reset - oldReset > NEW_WINDOW_MS) {   // a new window has started
      if (oldReset && level >= levels[0]) messages.push({ title: `${name} limit has reset`, body: `Your full ${name} allowance is back.`, tag: key });
      level = 0;
    }
    const crossed = Math.max(0, ...levels.filter((l) => u.utilization! >= l));
    if (crossed > level) {
      messages.push({ title: `${name} usage at ${Math.round(u.utilization)}%`, body: `Resets in ${duration(reset - Date.now())}.`, tag: key });
      level = crossed;
    }
    updates.push({ user_id: user.id, key, reset_at: new Date(Math.max(reset, oldReset)).toISOString(), level });
  }
  if (updates.length) await db.from("push_state").upsert(updates);
  if (!messages.length || !subs.data?.length || quiet(settings.data)) return json({ sent: 0, due: messages.length });

  let sent = 0;
  for (const s of subs.data) for (const m of messages) {
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } },
        JSON.stringify({ ...m, url: SITE + "app/" }), { TTL: 3600, urgency: "high" });   // tapping it opens the dashboard
      sent++;
    } catch (e) {
      const code = (e as { statusCode?: number }).statusCode;
      if (code === 404 || code === 410) { await db.from("push_subscriptions").delete().eq("endpoint", s.endpoint); break; }   // that device unsubscribed
      console.error("push failed", code);
    }
  }
  return json({ sent });
});
