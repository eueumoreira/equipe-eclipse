-- Equipe Eclipse — tabelas de perfil e pontuação no Supabase.
-- Cole este arquivo inteiro no SQL Editor do projeto e clique em Run.
-- Pode rodar mais de uma vez sem quebrar (usa "if not exists" e
-- recria as políticas).
--
-- Conta/login: Supabase Auth (nome de usuário mapeado internamente
-- pra um e-mail sintético pelo formulário/app). A senha fica só no
-- Auth, com hash — nunca nesta tabela, no site ou no repositório.
--
-- Segurança: RLS ativado nas duas tabelas. Cada usuário logado só lê
-- e escreve os PRÓPRIOS dados. Nada é público: sem login, ninguém lê
-- perfil nem pontuação de ninguém. O organizador confere tudo pelo
-- painel do Supabase (Table Editor), que ignora o RLS.

create table if not exists public.perfis (
  id uuid primary key references auth.users (id) on delete cascade,
  username text not null unique,
  created_at timestamptz not null default now()
);

create table if not exists public.pontos (
  user_id uuid not null references auth.users (id) on delete cascade,
  username text not null,
  semana date not null, -- domingo em que a semana de pontos começa (domingo 18h a domingo 18h, BRT)
  pontos integer not null default 0 check (pontos >= 0),
  updated_at timestamptz not null default now(),
  primary key (user_id, semana)
);

alter table public.perfis enable row level security;
alter table public.pontos enable row level security;

drop policy if exists "perfil proprio: ler" on public.perfis;
create policy "perfil proprio: ler" on public.perfis
  for select to authenticated using (auth.uid() = id);

drop policy if exists "perfil proprio: criar" on public.perfis;
create policy "perfil proprio: criar" on public.perfis
  for insert to authenticated with check (auth.uid() = id);

drop policy if exists "perfil proprio: atualizar" on public.perfis;
create policy "perfil proprio: atualizar" on public.perfis
  for update to authenticated using (auth.uid() = id) with check (auth.uid() = id);

drop policy if exists "pontos proprios: ler" on public.pontos;
create policy "pontos proprios: ler" on public.pontos
  for select to authenticated using (auth.uid() = user_id);

drop policy if exists "pontos proprios: criar" on public.pontos;
create policy "pontos proprios: criar" on public.pontos
  for insert to authenticated with check (auth.uid() = user_id);

drop policy if exists "pontos proprios: atualizar" on public.pontos;
create policy "pontos proprios: atualizar" on public.pontos
  for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- Mantém updated_at fresco a cada sincronização de pontos.
create or replace function public.tocar_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists pontos_updated_at on public.pontos;
create trigger pontos_updated_at
  before update on public.pontos
  for each row execute function public.tocar_updated_at();
