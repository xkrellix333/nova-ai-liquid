create table if not exists public.nova_user_settings (
  user_id uuid primary key references auth.users(id) on delete cascade,
  openrouter_key text not null default '',
  updated_at timestamptz not null default now()
);
alter table public.nova_user_settings enable row level security;
drop policy if exists "Users read own NOVA settings" on public.nova_user_settings;
create policy "Users read own NOVA settings" on public.nova_user_settings for select to authenticated using (auth.uid() = user_id);
drop policy if exists "Users insert own NOVA settings" on public.nova_user_settings;
create policy "Users insert own NOVA settings" on public.nova_user_settings for insert to authenticated with check (auth.uid() = user_id);
drop policy if exists "Users update own NOVA settings" on public.nova_user_settings;
create policy "Users update own NOVA settings" on public.nova_user_settings for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
grant select, insert, update on public.nova_user_settings to authenticated;
