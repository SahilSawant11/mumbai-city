-- Player profiles for signed-in players of Mumbai at dusk (Supabase → SQL Editor → paste and run once).
-- Each signed-in player has one row: a reserved gamer tag (unique, letters, digits and _), up to 3 social handles,
-- and whether to show them. Only the player can read or change their own row; other players see a profile
-- through the room server, never by reading this table.
create table if not exists public.profiles (
  id uuid primary key references auth.users on delete cascade,
  tag text not null check (tag ~ '^[A-Za-z0-9_]{3,16}$'),
  socials jsonb not null default '{}'::jsonb check (jsonb_typeof(socials) = 'object' and octet_length(socials::text) < 600),
  share boolean not null default false,
  updated_at timestamptz not null default now()
);
create unique index if not exists profiles_tag_key on public.profiles (lower(tag));

alter table public.profiles enable row level security;
drop policy if exists "read own profile" on public.profiles;
drop policy if exists "add own profile" on public.profiles;
drop policy if exists "change own profile" on public.profiles;
create policy "read own profile" on public.profiles for select to authenticated using ((select auth.uid()) = id);
create policy "add own profile" on public.profiles for insert to authenticated with check ((select auth.uid()) = id);
create policy "change own profile" on public.profiles for update to authenticated using ((select auth.uid()) = id) with check ((select auth.uid()) = id);
