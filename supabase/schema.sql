-- AiMoni: run this in your Supabase project's SQL Editor to host your own copy.

-- Latest snapshot per user: overwritten every minute by the PC monitor, read by the phone apps.
create table public.usage_latest (
  user_id uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  updated_at timestamptz not null default now(),
  data jsonb not null
);

-- Every reading, kept 180 days for history: one row every 5 minutes. The daily job at the end of this file trims it.
create table public.usage_readings (
  id bigint generated always as identity primary key,
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  recorded_at timestamptz not null default now(),
  five_hour numeric,
  five_hour_resets_at timestamptz,
  seven_day numeric,
  seven_day_resets_at timestamptz,
  seven_day_opus numeric,
  seven_day_sonnet numeric,
  openai_five_hour numeric,             -- ChatGPT limits, when the PC has Codex logged in with ChatGPT
  openai_seven_day numeric,
  subscription jsonb not null           -- full raw response, so no detail is lost
);
create index usage_readings_user_time on public.usage_readings (user_id, recorded_at desc);

-- Each account can only see and write its own rows.
alter table public.usage_latest enable row level security;
alter table public.usage_readings enable row level security;

create policy "own latest: read" on public.usage_latest for select to authenticated using ((select auth.uid()) = user_id);
create policy "own latest: insert" on public.usage_latest for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "own latest: update" on public.usage_latest for update to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "own readings: read" on public.usage_readings for select to authenticated using ((select auth.uid()) = user_id);
create policy "own readings: insert" on public.usage_readings for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "own readings: delete" on public.usage_readings for delete to authenticated using ((select auth.uid()) = user_id);

revoke all on public.usage_latest, public.usage_readings from anon;
grant select, insert, update on public.usage_latest to authenticated;
grant select, insert, delete on public.usage_readings to authenticated;

-- History for the chart, bucketed so 7 days stays under the API's 1,000-row limit.
create function public.usage_history(p_minutes int default 1440)
returns table (t timestamptz, five_hour numeric, seven_day numeric, openai_five_hour numeric, openai_seven_day numeric)
language sql stable security invoker set search_path = ''
as $$
  select date_bin(make_interval(mins => greatest(5, p_minutes / 700)), r.recorded_at, timestamptz '2000-01-01') as t,
         max(r.five_hour), max(r.seven_day), max(r.openai_five_hour), max(r.openai_seven_day)
  from public.usage_readings r
  where r.user_id = (select auth.uid())
    and r.recorded_at > now() - make_interval(mins => least(p_minutes, 527040))
  group by 1
  order by 1
$$;
revoke execute on function public.usage_history(int) from public, anon;
grant execute on function public.usage_history(int) to authenticated;

-- Lets a signed-in person delete their own account (Google Play and App Store require this in the app).
-- Their usage rows go with it (on delete cascade).
create or replace function public.delete_my_account()
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  if auth.uid() is null then
    raise exception 'Not signed in';
  end if;
  delete from auth.users where id = auth.uid();
end;
$$;

revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;

-- Alert levels and quiet hours, chosen on any device and used by all of them.
create table if not exists public.alert_settings (
  user_id uuid primary key default auth.uid() references auth.users on delete cascade,
  levels smallint[] not null default '{80,95}' check (cardinality(levels) between 1 and 6 and 0 < all(levels) and 100 >= all(levels)),
  quiet_start smallint check (quiet_start between 0 and 23),
  quiet_end smallint check (quiet_end between 0 and 23),
  tz text not null default 'UTC' check (length(tz) <= 64),
  updated_at timestamptz not null default now()
);
alter table public.alert_settings enable row level security;
create policy "own settings: read" on public.alert_settings for select to authenticated using ((select auth.uid()) = user_id);
create policy "own settings: add" on public.alert_settings for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "own settings: change" on public.alert_settings for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- Browsers and iPhones that asked for push alerts. The push function (supabase/functions/push) sends to them.
create table if not exists public.push_subscriptions (
  endpoint text primary key check (endpoint like 'https://%' and length(endpoint) <= 1000),
  user_id uuid not null default auth.uid() references auth.users on delete cascade,
  p256dh text not null check (length(p256dh) <= 200),
  auth text not null check (length(auth) <= 100),
  created_at timestamptz not null default now()
);
create index if not exists push_subscriptions_user on public.push_subscriptions (user_id);
alter table public.push_subscriptions enable row level security;
create policy "own devices: read" on public.push_subscriptions for select to authenticated using ((select auth.uid()) = user_id);
create policy "own devices: add" on public.push_subscriptions for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "own devices: change" on public.push_subscriptions for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "own devices: remove" on public.push_subscriptions for delete to authenticated using ((select auth.uid()) = user_id);

-- Which push alerts were already sent, per limit and window. Only the push function (service role) uses it.
create table if not exists public.push_state (
  user_id uuid not null references auth.users on delete cascade,
  key text not null,
  reset_at timestamptz,
  level smallint not null default 0,
  primary key (user_id, key)
);
alter table public.push_state enable row level security;

-- Table access for the alert tables (this project doesn't grant it by default). RLS still limits the rows.
grant select, insert, update on public.alert_settings to authenticated;
grant select, insert, update, delete on public.push_subscriptions to authenticated;
-- The push function (service role) reads the latest numbers and settings, removes dead devices, and remembers what it sent.
grant select on public.usage_latest, public.alert_settings to service_role;
grant select, delete on public.push_subscriptions to service_role;
grant select, insert, update on public.push_state to service_role;

-- Deletes readings older than 180 days, every day at 03:17 UTC. Deleted readings can't be recovered.
-- privacy.html promises this period: change both together.
-- To add it to a project that already has the tables, run only the lines below. Running them again is safe.
create extension if not exists pg_cron with schema pg_catalog;
grant usage on schema cron to postgres;
grant all privileges on all tables in schema cron to postgres;
select cron.schedule(
  'trim-usage-readings',
  '17 3 * * *',
  $$delete from public.usage_readings where recorded_at < now() - interval '180 days'$$
);
