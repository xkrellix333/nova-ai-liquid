-- Run once in Supabase SQL Editor.
create table if not exists public.nova_user_settings (
  user_id uuid primary key references auth.users(id) on delete cascade,
  openrouter_key text not null default '',
  updated_at timestamptz not null default now()
);

alter table public.nova_user_settings enable row level security;

drop policy if exists "Users can read their NOVA settings" on public.nova_user_settings;
create policy "Users can read their NOVA settings"
  on public.nova_user_settings for select
  using (auth.uid() = user_id);

drop policy if exists "Users can insert their NOVA settings" on public.nova_user_settings;
create policy "Users can insert their NOVA settings"
  on public.nova_user_settings for insert
  with check (auth.uid() = user_id);

drop policy if exists "Users can update their NOVA settings" on public.nova_user_settings;
create policy "Users can update their NOVA settings"
  on public.nova_user_settings for update
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id);

grant select, insert, update on public.nova_user_settings to authenticated;
