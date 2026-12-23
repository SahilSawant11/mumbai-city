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

-- Premium items a signed-in player has paid for (docs/store-plan.md). Written only by the room server with the service role key,
-- after Razorpay confirms the payment; a player can read their own rows. One row per player and item.
create table if not exists public.owned (
  user_id uuid not null references auth.users on delete cascade,
  item text not null check (item ~ '^[a-z0-9-]{1,20}$'),
  order_id text not null,
  payment_id text not null unique,
  amount integer not null check (amount > 0),
  created_at timestamptz not null default now(),
  primary key (user_id, item)
);
alter table public.owned enable row level security;
drop policy if exists "read own items" on public.owned;
create policy "read own items" on public.owned for select to authenticated using ((select auth.uid()) = user_id);

-- Which roles may reach the tables at all (newer Supabase projects may not grant this on their own); the policies above still decide which rows.
grant select, insert, update on public.profiles to authenticated;
grant select on public.owned to authenticated;
grant select, insert, update, delete on public.profiles, public.owned to service_role;
