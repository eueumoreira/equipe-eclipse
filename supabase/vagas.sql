-- Equipe Eclipse — reserva automática de horário vago.
-- Cole este arquivo inteiro no SQL Editor do projeto e clique em Run.
-- Pode rodar mais de uma vez sem quebrar (idempotente). Rode uma vez só
-- depois do schema.sql; em instalação nova, o schema.sql já inclui tudo
-- isto aqui.
--
-- Como funciona: no app, horário vago da agenda ganha o botão "Pegar
-- esta vaga". A reserva é feita pela função reservar_vaga(), que confere
-- NO BANCO (não só na tela):
--   * a pessoa está logada e tem plataforma/canal no perfil;
--   * elegibilidade: 500+ pontos na semana de pontos anterior (a que
--     gerou a agenda atual) OU 500+ já na semana atual, ou é o
--     organizador (moreiragamerr). Novo sem 500 pontos ainda não pega
--     vaga sozinho nesta versão — pede ao organizador (conta nova é
--     fácil de criar toda semana, então "novo" não vira passe livre);
--   * o horário é de hoje ou dos próximos 7 dias, ainda não terminou,
--     e é um bloco válido do rodízio (0h, 2h, ..., 22h);
--   * ninguém pega as duas telas no mesmo horário.
-- A unicidade (data, hora, tela) torna a corrida segura: se duas
-- pessoas clicarem juntas na mesma vaga, só a primeira entra e a
-- segunda recebe o erro "vaga_ocupada".
--
-- Segurança: RLS ativado. Logado lê as reservas (pra todo mundo ver
-- quem pegou a vaga), só cancela a própria, e NÃO insere direto na
-- tabela — só pela função reservar_vaga(), que monta a reserva a
-- partir do perfil da própria conta (ninguém reserva com canal alheio).

-- Perfil ganha plataforma/canal pra reserva ir direto pra tela.
alter table public.perfis add column if not exists plataforma text
  check (plataforma is null or plataforma in ('kick','twitch','youtube','tiktok'));
alter table public.perfis add column if not exists canal text
  check (canal is null or canal ~ '^[A-Za-z0-9._-]{1,60}$');
alter table public.perfis add column if not exists channel_id text
  check (channel_id is null or channel_id ~ '^UC[A-Za-z0-9_-]{10,}$');
alter table public.perfis add column if not exists updated_at timestamptz not null default now();

-- Um canal por conta: impede farmar conta nova toda semana com o mesmo
-- canal pra tentar pegar vaga como "novo".
create unique index if not exists perfis_canal_unico
  on public.perfis (plataforma, lower(canal))
  where canal is not null and canal <> '';

create table if not exists public.reservas (
  id uuid primary key default gen_random_uuid(),
  data date not null, -- dia da live (America/Sao_Paulo)
  hora smallint not null check (hora in (0,2,4,6,8,10,12,14,16,18,20,22)),
  tela smallint not null check (tela in (0,1)),
  user_id uuid not null references auth.users (id) on delete cascade,
  username text not null,
  plataforma text not null check (plataforma in ('kick','twitch','youtube','tiktok')),
  canal text not null,
  channel_id text,
  created_at timestamptz not null default now(),
  unique (data, hora, tela),      -- uma pessoa por vaga (corrida segura)
  unique (data, hora, user_id)    -- nunca a mesma pessoa nas duas telas
);

alter table public.reservas enable row level security;

drop policy if exists "reservas: ler" on public.reservas;
create policy "reservas: ler" on public.reservas
  for select to authenticated using (true);

drop policy if exists "reservas: cancelar propria" on public.reservas;
create policy "reservas: cancelar propria" on public.reservas
  for delete to authenticated using (auth.uid() = user_id);
-- Sem policy de insert/update: reserva só pela função reservar_vaga().

-- Domingo em que começou a semana de pontos atual (domingo 18h BRT).
create or replace function public.semana_pontos_atual()
returns date language sql stable as $$
  select case
    when local_now < (domingo + interval '18 hours') then (domingo - interval '7 days')::date
    else domingo::date
  end
  from (
    select date_trunc('day', now() at time zone 'America/Sao_Paulo')
             - (extract(dow from (now() at time zone 'America/Sao_Paulo'))::int) * interval '1 day' as domingo,
           (now() at time zone 'America/Sao_Paulo') as local_now
  ) s;
$$;

-- Elegibilidade da própria conta pra pegar vaga livre (pro app mostrar
-- quantos pontos tem/faltam antes de clicar). Só lê dados do chamador.
create or replace function public.minha_elegibilidade_vaga()
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare
  v_uid uuid := auth.uid();
  v_username text;
  v_semana date := public.semana_pontos_atual();
  v_atual integer := 0;
  v_anterior integer := 0;
  v_perfil_ok boolean := false;
begin
  if v_uid is null then raise exception 'sem_login'; end if;
  select split_part(email, '@', 1) into v_username from auth.users where id = v_uid;
  select coalesce(max(pontos) filter (where semana = v_semana), 0),
         coalesce(max(pontos) filter (where semana = v_semana - 7), 0)
    into v_atual, v_anterior
    from public.pontos where user_id = v_uid;
  select exists (
    select 1 from public.perfis
    where id = v_uid and plataforma is not null and canal is not null and canal <> ''
  ) into v_perfil_ok;
  return jsonb_build_object(
    'username', v_username,
    'organizador', v_username = 'moreiragamerr',
    'meta', 500,
    'pontos_semana_atual', v_atual,
    'pontos_semana_anterior', v_anterior,
    'perfil_completo', v_perfil_ok,
    'elegivel', v_username = 'moreiragamerr' or v_atual >= 500 or v_anterior >= 500
  );
end;
$$;

-- Reserva atômica de uma vaga. Erros (mensagem exata, o app traduz):
-- sem_login, perfil_incompleto, sem_pontos, horario_invalido,
-- horario_passado, vaga_ocupada, ja_no_horario.
create or replace function public.reservar_vaga(p_data date, p_hora integer, p_tela integer)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_uid uuid := auth.uid();
  v_username text;
  v_perfil public.perfis%rowtype;
  v_elig jsonb;
  v_local timestamp := (now() at time zone 'America/Sao_Paulo');
  v_reserva public.reservas%rowtype;
begin
  if v_uid is null then raise exception 'sem_login'; end if;
  if p_hora not in (0,2,4,6,8,10,12,14,16,18,20,22) or p_tela not in (0,1) then
    raise exception 'horario_invalido';
  end if;
  -- Só hoje e os próximos 7 dias, e o bloco ainda não pode ter terminado
  -- (pegar a vaga do horário atual, já começado, vale).
  if p_data < v_local::date or p_data > v_local::date + 7
     or (p_data + make_interval(hours => p_hora + 2)) <= v_local then
    raise exception 'horario_passado';
  end if;
  select split_part(email, '@', 1) into v_username from auth.users where id = v_uid;
  select * into v_perfil from public.perfis where id = v_uid;
  if not found or v_perfil.plataforma is null or v_perfil.canal is null or v_perfil.canal = '' then
    raise exception 'perfil_incompleto';
  end if;
  v_elig := public.minha_elegibilidade_vaga();
  if not (v_elig ->> 'elegivel')::boolean then
    raise exception 'sem_pontos';
  end if;
  begin
    insert into public.reservas (data, hora, tela, user_id, username, plataforma, canal, channel_id)
    values (p_data, p_hora, p_tela, v_uid, v_username,
            v_perfil.plataforma, v_perfil.canal, v_perfil.channel_id)
    returning * into v_reserva;
  exception when unique_violation then
    if exists (select 1 from public.reservas
               where data = p_data and hora = p_hora and user_id = v_uid) then
      raise exception 'ja_no_horario';
    end if;
    raise exception 'vaga_ocupada';
  end;
  return to_jsonb(v_reserva);
end;
$$;

revoke all on function public.semana_pontos_atual() from public, anon;
revoke all on function public.minha_elegibilidade_vaga() from public, anon;
revoke all on function public.reservar_vaga(date, integer, integer) from public, anon;
grant execute on function public.minha_elegibilidade_vaga() to authenticated;
grant execute on function public.reservar_vaga(date, integer, integer) to authenticated;
