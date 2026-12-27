-- Apna Circuit: sign-in, a daily number of free checks, and a person's own past checks.
-- Paste this once into the Supabase SQL editor. It can be run again safely.

create table if not exists public.checks (
  id uuid primary key default gen_random_uuid(),
  owner uuid not null default auth.uid() references auth.users (id) on delete cascade,
  at timestamptz not null default now(),
  message text not null,                                      -- locked on the person's device (static/vault.js). We never get the code
  level text not null check (level in ('stop', 'slow', 'none', 'unsure', 'sealed')),
  signs jsonb not null default '[]' check (jsonb_typeof(signs) = 'array' and pg_column_size(signs) < 6000),
  constraint checks_message_check check (char_length(message) between 1 and 2000 or (level = 'sealed' and char_length(message) <= 16000)),
  constraint checks_sealed_check check (level <> 'sealed' or (message ~ '^v1\.[A-Za-z0-9_-]+$' and signs = '[]'::jsonb))
);
create index if not exists checks_owner_at on public.checks (owner, at desc);
alter table public.checks enable row level security;
revoke all on public.checks from anon, authenticated;
grant select, insert, delete on public.checks to authenticated;
drop policy if exists "read own" on public.checks;
drop policy if exists "add own" on public.checks;
drop policy if exists "delete own" on public.checks;
create policy "read own" on public.checks for select to authenticated using ((select auth.uid()) = owner);
create policy "add own" on public.checks for insert to authenticated with check ((select auth.uid()) = owner);
create policy "delete own" on public.checks for delete to authenticated using ((select auth.uid()) = owner);

-- For a database made before checks were locked.
alter table public.checks drop constraint if exists checks_level_check, drop constraint if exists checks_message_check, drop constraint if exists checks_sealed_check;
alter table public.checks
  add constraint checks_level_check check (level in ('stop', 'slow', 'none', 'unsure', 'sealed')),
  add constraint checks_message_check check (char_length(message) between 1 and 2000 or (level = 'sealed' and char_length(message) <= 16000)),
  add constraint checks_sealed_check check (level <> 'sealed' or (message ~ '^v1\.[A-Za-z0-9_-]+$' and signs = '[]'::jsonb));

-- Lock an old readable check where it is, in one step. Only its owner can, and a locked one never changes.
create or replace function public.seal_check(check_id uuid, locked text) returns boolean language plpgsql security definer set search_path = '' as $$
begin
  update public.checks set message = locked, level = 'sealed', signs = '[]'::jsonb
    where id = check_id and owner = auth.uid() and level <> 'sealed';
  return found;
end $$;
revoke all on function public.seal_check(uuid, text) from public, anon;
grant execute on function public.seal_check(uuid, text) to authenticated;

-- Keep the newest 200 for each person, so the free database cannot fill up.
create or replace function public.trim_checks() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  delete from public.checks where owner = new.owner and id not in
    (select id from public.checks where owner = new.owner order by at desc, id limit 200);
  return null;
end $$;
revoke all on function public.trim_checks() from public, anon, authenticated;
drop trigger if exists trim_checks on public.checks;
create trigger trim_checks after insert on public.checks for each row execute function public.trim_checks();

-- 20 checks a day on our Sarvam credits. People can only use up their own turns, never add more.
create table if not exists public.turns (
  owner uuid not null references auth.users (id) on delete cascade,
  day date not null,
  used int not null,
  primary key (owner, day)
);
alter table public.turns enable row level security;
revoke all on public.turns from anon, authenticated;

create or replace function public.take_turn() returns int language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid(); today date := (now() at time zone 'Asia/Kolkata')::date; n int;
begin
  if me is null then return -1; end if;
  delete from public.turns where owner = me and day < today;
  insert into public.turns as t (owner, day, used) values (me, today, 1)
    on conflict (owner, day) do update set used = t.used + 1 where t.used < 20 returning used into n;
  return coalesce(20 - n, -1);                       -- turns left after this one, or -1 if there were none
end $$;
revoke all on function public.take_turn() from public, anon;
grant execute on function public.take_turn() to authenticated;

-- "Delete everything": the account itself, and with it every check and turn.
create or replace function public.delete_me() returns void language sql security definer set search_path = '' as $$
  delete from auth.users where id = auth.uid();
$$;
revoke all on function public.delete_me() from public, anon;
grant execute on function public.delete_me() to authenticated;

-- Feedback from anyone, signed in or not. Private until the maker sets "shown", and only if the person ticked "may show".
create table if not exists public.feedback (
  id uuid primary key default gen_random_uuid(),
  at timestamptz not null default now(),
  clear text not null check (clear in ('yes', 'partly', 'no')),
  trades text not null check (trades in ('options', 'other', 'no')),
  trouble text not null check (char_length(trouble) between 3 and 1000),
  wish text not null default '' check (char_length(wish) <= 500),
  name text not null default '' check (char_length(name) <= 40),
  may_show boolean not null default false,
  shown boolean not null default false,
  reply text not null default '' check (char_length(reply) <= 500)
);
create index if not exists feedback_at on public.feedback (at desc);
alter table public.feedback enable row level security;
revoke all on public.feedback from anon, authenticated;
grant select (id, at, trouble, wish, name, reply) on public.feedback to anon, authenticated;
drop policy if exists "read shown" on public.feedback;
create policy "read shown" on public.feedback for select to anon, authenticated using (shown and may_show);

-- The only way in. At most 2000 a day, so nobody can fill the free database.
create or replace function public.leave_feedback(clear text, trades text, trouble text, wish text, name text, may_show boolean)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  perform pg_advisory_xact_lock(1930);
  if (select count(*) from public.feedback f where f.at > now() - interval '1 day') >= 2000 then return false; end if;
  insert into public.feedback (clear, trades, trouble, wish, name, may_show)
    values (leave_feedback.clear, leave_feedback.trades, btrim(leave_feedback.trouble), btrim(coalesce(leave_feedback.wish, '')), btrim(coalesce(leave_feedback.name, '')), coalesce(leave_feedback.may_show, false));
  return true;
end $$;
revoke all on function public.leave_feedback(text, text, text, text, text, boolean) from public;
grant execute on function public.leave_feedback(text, text, text, text, text, boolean) to anon, authenticated;
