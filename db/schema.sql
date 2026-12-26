-- Apna Circuit: sign-in, a daily number of free checks, and a person's own past checks.
-- Paste this once into the Supabase SQL editor. It can be run again safely.

create table if not exists public.checks (
  id uuid primary key default gen_random_uuid(),
  owner uuid not null default auth.uid() references auth.users (id) on delete cascade,
  at timestamptz not null default now(),
  message text not null check (char_length(message) between 1 and 2000),   -- phone, account and UPI names are already covered
  level text not null check (level in ('stop', 'slow', 'none', 'unsure')),
  signs jsonb not null default '[]' check (jsonb_typeof(signs) = 'array' and pg_column_size(signs) < 6000)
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
