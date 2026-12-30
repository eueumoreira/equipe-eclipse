# 🌑 Equipe Eclipse

App de lurk da **Equipe Eclipse** (do MoreiraGamerr): **2 telas lado a lado** (leve), com rodízio de
lives da **Kick, Twitch, YouTube e TikTok** conforme a agenda da semana.
Áudio desligado, troca automática no horário, status “Pontuando”.

> **Nome do app:** `appName` em `docs/config.json` (Equipe Eclipse).
> Paleta eclipse: fundo escuro profundo, dourado/âmbar da coroa solar e roxo profundo.

## Como funciona

| Peça | Onde | O que faz |
|---|---|---|
| Site (só formulário) | `docs/index.html` | Página inicial: formulário de inscrição com criação de conta (nome de usuário + senha) + botão pra baixar o programa pra PC |
| App (só no PC) | `docs/app.html` | Tela de login (nome de usuário + senha) e, depois de logar, 2 telas, opções Atualizar / Áudio / Ocultar agendas / Encerrar, agenda do dia embaixo de cada tela — aberto pelo programa pra PC, não é a página inicial do site |
| Conta, pontos e vagas online | Supabase (grátis) | Login/senha no Supabase Auth; perfil, pontuação e reservas de horário vago nas tabelas `perfis`/`pontos`/`reservas` (SQL em `supabase/schema.sql`; quem já tinha o projeto roda `supabase/vagas.sql` uma vez) |
| Membros | `dados/membros.json` | Quem participa e a disponibilidade de cada um |
| Membros (público) | `docs/membros.json` | Espelho público (nome/plataforma/canal) — regenerado ao registrar inscrição e ao gerar a agenda |
| Pontos | `dados/pontos.json` | Pontuação semanal registrada pelo organizador a partir dos envios por e-mail |
| Agenda | `docs/agenda.json` | Semana atual: 2 canais por horário, um por tela |
| Automação | `.github/workflows/agenda-semanal.yml` | **Todo domingo às 18h** (21h UTC) gera a agenda da semana seguinte |
| Inscrições | `.github/workflows/inscricao.yml` | Registra inscrição aprovada em `dados/membros.json` |

## Formulário de inscrição (um clique, sem código)

A pessoa preenche o formulário no site, escolhe **nome de usuário e
senha** (cria a conta pra entrar no aplicativo) e clica em **“Enviar
minha inscrição”** — pronto, sem ver código e sem precisar de conta no
GitHub. A conta é criada no **Supabase Auth** e a senha vai **só pra
lá**, protegida: ela **nunca** vai pro e-mail do organizador, pro texto
de reserva nem pro repositório. A inscrição (dados + horários, sem a
senha) chega no **e-mail do organizador** (serviço
gratuito Web3Forms, até 250 inscrições/mês no plano grátis), que confere e adiciona o membro em
`dados/membros.json` (o e-mail traz o bloco `inscricao_json` pronto —
é só colar na lista, ou mandar pro Bambu adicionar), marcando
`"novo": true` (primeira semana: entra na agenda mesmo sem 500 pontos,
pra poder pontuar) e atualizando também `docs/membros.json`, a lista
pública que o app lê. No domingo às 18h a agenda nova já inclui quem
entrou.

Se o envio direto falhar, o formulário mostra um link discreto
“Problemas ao enviar?” com o texto da inscrição pra copiar e mandar
pro organizador (o caminho antigo por issue do GitHub continua lá
dentro, como reserva).

### Ativação do envio direto (uma vez só, pelo organizador)

O envio usa o **Web3Forms** (grátis, sem conta pra quem se inscreve).
Pra ativar, o organizador só precisa da **chave de acesso** dele:

1. Abrir **web3forms.com**, clicar em **“Create Access Key”** (criar
   chave de acesso) e digitar o e-mail onde as inscrições devem chegar.
2. A chave chega nesse e-mail (checar o spam). É um código tipo
   `a1b2c3d4-e5f6-...` — ela é **pública por design** (é só um apelido
   do e-mail: quem tiver a chave só consegue *enviar* inscrições pra
   esse e-mail, não lê nada), então pode mandar pro Bambu sem medo.
3. Colar a chave em `web3FormsAccessKey` no `docs/config.json` e
   publicar. Pronto: o botão “Enviar minha inscrição” passa a mandar
   direto pro e-mail, sem código aparecendo pra pessoa.

Enquanto a chave estiver vazia, o formulário avisa que o envio
direto está sendo ativado e mostra o texto pra copiar.

## Conta, login e ativação do Supabase (uma vez só, pelo organizador)

Fluxo: **formulário cria a conta** (nome de usuário + senha) → a pessoa
abre o programa pra PC e cai na **tela de login** → logada, acessa as 2
telas e a pontuação, que **sincroniza com a conta** (tabela `pontos`).
A sessão fica guardada no aparelho (não pede senha toda vez) e tem
botão **Sair** no app. Depois do login Equipe Eclipse, o acesso só
libera depois da etapa **“Entre nas 4 plataformas”**: botões
**“Entrar na Twitch / na Kick / no YouTube / no TikTok”** abrem a página
oficial de login de cada uma numa janela nova e a pessoa marca
**“Já entrei”** em cada uma (a confirmação só habilita depois de clicar
no botão daquela plataforma); com as 4 confirmadas, o botão **Liberar
acesso** abre as telas e a pontuação. A confirmação fica guardada por
conta neste aparelho — não pede de novo a cada abertura; se trocar de
conta numa plataforma, usa **“Refazer login nas plataformas”** na barra
lateral. Logada nas plataformas, a visualização conta na conta da
pessoa. Não é integração oficial (OAuth): o app não confirma sozinho o
login nas plataformas — é a pessoa confirmando — e nunca vê a senha
delas. Os mesmos botões ficam na tela de login e na barra lateral.

Por dentro, o nome de usuário é mapeado pra um e-mail sintético
determinístico (`usuario@membros.equipeeclipse.app`), porque o
Supabase Auth exige e-mail — a pessoa nunca vê nem usa esse endereço.
Consequência: **não há recuperação de senha por e-mail**; quem esquecer
a senha pede reset ao organizador (painel do Supabase →
**Authentication → Users** → usuário → resetar senha). O nome de
usuário é o mesmo nome do membro no rodízio/agenda, então quem já era
membro cria a conta pelo formulário usando o mesmo nome.

Pra ativar, depois de criar o projeto gratuito no Supabase
(**supabase.com → Start your project → New project**, nome
`equipe-eclipse`; a senha do banco de dados é só do organizador,
**nunca** mandar pra ninguém):

1. **Desativar a confirmação de e-mail** (obrigatório, porque o
   e-mail interno é sintético e não recebe mensagem):
   **Authentication → Sign In / Providers → Email** → desligar
   **“Confirm email”** → salvar. (Se o menu tiver outro nome, procurar
   “Confirm email” nas configurações de Auth.)
2. **Criar as tabelas:** **SQL Editor → New query**, colar o conteúdo
   inteiro de [`supabase/schema.sql`](supabase/schema.sql) e clicar em
   **Run**. Isso cria `perfis` e `pontos` com RLS: cada usuário só lê
   e escreve os próprios dados; nada fica público.
3. **Pegar as chaves públicas:** **Project Settings → API** (ou
   **API Keys**). Copiar a **Project URL** e a chave **anon public**
   (nos projetos novos pode se chamar **publishable key**). São
   públicas por design — pode mandar pro Bambu. **Nunca** copiar nem
   mandar a `service_role` / `secret key`, nem a senha do banco.
4. **Preencher o config:** em `docs/config.json`, colocar a URL em
   `supabaseUrl` e a chave em `supabaseAnonKey` (hoje estão vazios) e
   publicar o `docs/`. Só publicar a tela de login **depois** disso —
   com o config vazio, o app mostra “login sendo ativado” e não libera
   o sistema, e o formulário não cria conta nem envia inscrição.

## Agenda automática de domingo

Todo **domingo às 18h de Brasília**, o GitHub Actions roda
`scripts/gerar_agenda.py`: pega a disponibilidade de `dados/membros.json`
e monta a semana seguinte (segunda a domingo, **24 horas incluindo a
madrugada**: 12 blocos de 2h por dia, começando em 00h, 02h, 04h, 06h,
08h, ..., 22h),
com **2 canais por horário e nunca a mesma pessoa nas duas telas**.
Quem pegou menos horários na semana tem prioridade (rodízio justo).
Horário sem ninguém fica como **vaga aberta** no app.

Só pega live quem for **elegível pela pontuação** (ver seção abaixo):
500 pontos ou mais na semana que terminou, ou ser novo na primeira
semana, ou ser o organizador. Quem não atingiu a meta fica fora da
agenda inteira (o horário vira vaga aberta se ninguém elegível puder).

Também dá pra gerar na mão: aba **Actions → Agenda semanal da Equipe Eclipse →
Run workflow**.

## Pontuação: 500 pontos pra pegar live na semana seguinte

- **Como ganha:** **1 ponto por minuto** com o app aberto e pontuando —
  a pessoa entra com o **nome de usuário e a senha** criados no
  formulário (a identidade da pontuação vem da conta) e precisa ter a live de
  **outro membro** em pelo menos uma tela. Vaga vazia, só a própria
  live no rodízio, modo exemplo e sessão encerrada **não pontuam** (a
  tela mostra “Pontuação pausada” e o motivo). Tempo com o app fechado
  ou o PC dormindo não conta.
- **Meta:** **500 pontos na semana** (≈ 8h20 de lurk) pra pegar live na
  semana seguinte. A meta e o ritmo ficam em `docs/config.json`
  (`pontosMetaSemanal` / `pontosPorMinuto`).
- **Ciclo semanal:** a semana de pontos vai de **domingo 18h a domingo
  18h** (America/Sao_Paulo) — o corte é a geração da agenda. Pontos de
  domingo depois das 18h já contam pra semana seguinte. No app dá pra
  ver os pontos, a barra de progresso, quanto falta e até quando vai a
  semana.
- **Sincronização:** os pontos são guardados no aparelho **e**
  sincronizados com a conta na tabela `pontos` do Supabase (ao logar,
  a cada 10 pontos, ao atingir a meta, a cada 5 minutos e antes do
  envio por e-mail). Vale sempre o **maior total** entre aparelho e
  servidor — nunca soma, então relogar ou sincronizar de novo não
  duplica minuto nenhum. Ao logar em outro aparelho, os pontos da
  conta são carregados.
- **Envio (reserva, ainda manual):** antes do corte de domingo 18h, a
  pessoa clica em **“Enviar minha pontuação”** no app — cai no e-mail do
  organizador (mesmo Web3Forms da inscrição, sem expor o e-mail). Se
  esquecer e o corte passar, o app guarda a semana anterior e o botão
  manda as duas semanas; mas a agenda já gerada não muda sozinha. A
  agenda de domingo ainda lê `dados/pontos.json` (registrado pelo
  organizador a partir dos e-mails, ou conferindo a tabela `pontos` no
  painel do Supabase) — automatizar essa leitura é o próximo passo.
- **Novo:** quem acabou de entrar (`"novo": true` em
  `dados/membros.json`) pega live na primeira agenda mesmo sem pontos,
  pra conseguir pontuar. A geração de domingo desliga a marca depois
  de usar — daí em diante vale a meta.
- **Organizador:** sempre entra na agenda, sem precisar da meta
  (`"organizador": true`, ou nome igual ao `owner` do config). Regra
  escolhida pra quem organiza o grupo não ficar de fora do próprio
  rodízio.

### Passo do organizador ao receber pontuação por e-mail

1. Abrir o e-mail “[Equipe Eclipse] Pontuação: nome — X pontos”.
2. Registrar em **`dados/pontos.json`**, na semana certa (chave = data
   do domingo em que a semana de pontos começou; o e-mail traz o bloco
   `pontos_json` pronto). Se a pessoa enviar mais de uma vez na mesma
   semana, vale o **maior total** — não some os envios. (Ou mandar o
   e-mail pro Bambu registrar.)
3. Publicar antes de domingo 18h: a geração automática lê
   `dados/pontos.json` e monta a agenda só com quem atingiu a meta
   (mais novos e o organizador), imprimindo quem entrou e quem ficou
   fora no log do Actions.

### Limite honesto desta fase gratuita

A conta e a senha são de verdade (Supabase Auth, senha com hash só lá;
cada usuário só acessa os próprios pontos, via RLS). Mas a **contagem**
dos minutos ainda acontece no aparelho da pessoa e o total é enviado
pra conta: quem quiser trapacear consegue adulterar o próprio total
antes de sincronizar. Pra fase de teste com amigos, a conferência do
organizador basta; validação forte da contagem (servidor conferindo a
presença minuto a minuto) é o passo de depois, se o grupo crescer.
**Nunca** coletar senha por e-mail ou repositório público — senha só no
Supabase Auth, direto do formulário/app pra ele.

## Horário vago: pegar direto no app, sem mandar mensagem

Horário que ficar **vago** na agenda do dia ganha o botão
**“📌 Pegar esta vaga”** no app (na agenda embaixo de cada tela e na
tela vazia do horário atual). Quem clica, confirma e a reserva vale
**na hora**: o nome/canal da pessoa aparece naquele horário pra todo
mundo em até 30 segundos (o app relê agenda + reservas), e se for o
horário atual a live entra na tela sozinha — TikTok inclusive, abrindo
na janela nova como sempre. Quem reservou pode **cancelar** a própria
reserva no mesmo lugar, liberando o horário. Reserva vale pros
horários de **hoje** ainda não terminados (o bloco atual pode ser pego
já começado); horário já realizado não reserva.

**Quem pode pegar** (conferido no banco, na função `reservar_vaga()`,
não só na tela): quem bateu **500+ pontos na semana de pontos
anterior** (a que gerou a agenda atual) **ou já bateu 500 nesta
semana**, e o **organizador** sempre. É um bônus imediato pra quem já
atingiu a meta — a regra principal continua valendo pra agenda de
domingo (500 na semana → live na semana seguinte). Quem ainda não tem
os pontos vê no app quantos tem e quantos faltam. **Novo** na primeira
semana ainda **não** pega vaga sozinho nesta versão (conta nova é fácil
de criar toda semana, então “novo” não vira passe livre): pega live
pela agenda da primeira semana, pontua, e vaga livre libera ao bater
a meta — ou pede ao organizador, que coloca na mão.

Pra reservar, a conta precisa ter **plataforma/canal no perfil**: o
formulário já grava isso ao criar a conta, e quem criou conta antes
vê no app um aviso pra completar uma vez só. Um canal só pode estar
numa conta. Se duas pessoas clicarem na mesma vaga ao mesmo tempo, só
a primeira entra (unicidade no banco) e a segunda recebe o aviso de
que a vaga acabou de ser pega; ninguém pega as duas telas no mesmo
horário. A reserva **não** muda a agenda de domingo nem a
disponibilidade da pessoa — vale só pra aquele horário daquele dia.

**Passo único do organizador pra ativar** (quem já tinha o projeto
Supabase): colar o conteúdo de
[`supabase/vagas.sql`](supabase/vagas.sql) no **SQL Editor** e clicar
em **Run**, uma vez só. Instalação nova não precisa: o
`supabase/schema.sql` já inclui as vagas. Antes de rodar, o app segue
funcionando normal, só sem o botão reservar de verdade.

**Limites honestos:** a reserva só preenche vaga da agenda **estática**
— se o organizador editar `docs/agenda.json` e colocar alguém num
horário que tinha reserva, a agenda estática manda e a reserva fica
escondida naquele horário. A contagem de pontos continua sendo a do
aparelho sincronizada pra conta (ver limite na seção de pontuação):
quem adulterar o próprio total consegue se declarar elegível — pra
fase de teste com amigos, a conferência do organizador no painel do
Supabase (Table Editor → `reservas`/`pontos`) basta.

## Troca manual (alguém não vai fazer live)

Edite **`docs/agenda.json`** direto no GitHub (lápis ✏️ no arquivo):
troque o nome/canal daquele horário por outra pessoa, ou coloque `null`
pra deixar vaga aberta. Salve (Commit) e em poucos minutos o app de
todo mundo mostra a troca — o app relê a agenda a cada 30 segundos.

Exemplo de um horário:

```json
"2027-01-04": {
  "20:00": [
    {"nome": "moreiragamerr", "plataforma": "youtube", "canal": "moreiragamerr", "channelId": "UCTFkB4DSsuTTKTpQdIOvwmg"},
    {"nome": "amigo_kick", "plataforma": "kick", "canal": "amigo_kick"}
  ]
}
```

> A edição manual vale pra semana atual. No domingo às 18h a agenda é
> gerada de novo a partir dos membros — pra mudança permanente, edite
> `dados/membros.json`.

## Plataformas: o que abre dentro do app

- **Twitch:** player oficial embutido (`player.twitch.tv`, com o domínio
  do site no parâmetro `parent`, automático). Áudio desligado.
- **Kick:** player oficial embutido (`player.kick.com/<canal>`).
- **YouTube:** player embutido da live do canal
  (`youtube.com/embed/live_stream?channel=UC...`) — precisa do **ID do
  canal** (começa com UC), que o formulário pede. Sem o ID, aparece um
  botão que abre a live no YouTube. A live precisa ser pública e com
  “permitir incorporação” ligado no YouTube Studio.
- **TikTok:** não permite embutir o player — quando chega a vez de um
  canal do TikTok no rodízio, o app **abre a live sozinho numa janela
  nova** (`tiktok.com/@canal/live`), uma vez por horário/canal, sem
  precisar clicar (quem deixa o app ligado e sai não perde a vez). O
  botão **“Abrir live no TikTok”** continua na tela como reserva: se o
  navegador bloquear o popup, aparece um aviso discreto pedindo pra
  clicar no botão ou permitir popups do site. No programa pra PC a
  abertura automática funciona sem bloqueio: a live abre numa janela
  nova do próprio programa.

Qualidade: os players embutidos controlam a própria qualidade (não há
parâmetro oficial pra forçar 160p); o app mantém só 2 telas pequenas e
áudio desligado pra pesar pouco.

## Publicar (uma vez só)

1. Criar o repositório público no GitHub (nome sugerido:
   `equipe-eclipse`) e subir estes arquivos na branch `main`.
2. **Settings → Pages → Build and deployment → Source: Deploy from a
   branch → `main` / `docs`** → Save.
3. O site fica em `https://eueumoreira.github.io/equipe-eclipse/`
   mostrando **só o formulário** (com botão pra baixar o programa pra
   PC). O app de 2 telas fica em `.../app.html`, aberto pelo
   programa pra PC. O link antigo `.../formulario.html` redireciona
   pra página inicial.
4. Criar as etiquetas `inscricao` e `aprovado` em **Issues → Labels**.


## Programa pra PC (Windows)

O app de lurk roda **só no PC**, pelo **EquipeEclipse.exe**: um programinha
leve que abre o app numa janela própria (1280×800), sem precisar abrir o navegador e sem
instalar nada.

- **Baixar:** https://github.com/eueumoreira/equipe-eclipse/releases/download/latest/EquipeEclipse.exe
- Ele abre o app de `https://eueumoreira.github.io/equipe-eclipse/app.html`
  sempre atualizado (agenda nova entra sozinha, sem baixar versão nova).
- Live do TikTok no rodízio abre **sozinha numa janela nova do
  programa** quando chega a vez dela (o `window.open` do app é tratado
  no código do programa, em `desktop/src-tauri/src/main.rs` — por
  padrão o Tauri bloquearia a janela nova). Os botões “Entrar na
  Twitch / na Kick / no YouTube / no TikTok” também abrem assim, nas
  páginas oficiais de login. Só endereços do TikTok, YouTube, Twitch,
  Kick, `accounts.google.com` (login do YouTube) e `github.com`
  (atualização) abrem em janela nova; popup de player embutido
  continua bloqueado.
- Requer Windows 10/11 (usa o WebView2 que já vem no Windows).
- **Aviso do Windows:** como o programa é gratuito e **sem assinatura
  paga**, o SmartScreen pode mostrar uma tela azul ao abrir. Clique em
  **“Mais informações” → “Executar assim mesmo”**.
- Código em `desktop/` (Tauri); o GitHub Actions
  (`.github/workflows/build-exe.yml`) compila e publica o `.exe` na
  Release `latest` a cada mudança no `desktop/`.
- **Aviso de atualização:** o programa abre o app com a própria versão
  na URL (`app.html?v=1.0.3`) e o app compara com o `appVersion`
  publicado em `docs/config.json` — ao abrir e a cada 15 minutos. Se a
  publicada for maior, aparece uma faixa dourada no topo do app
  (“🔄 Nova versão disponível”) com botão **“Baixar e atualizar”**, que
  baixa o `EquipeEclipse.exe` novo da Release `latest` (o clique abre
  em janela nova do programa; `github.com` é liberado no
  `on_new_window` do `main.rs` junto com TikTok/YouTube). Tem também um
  “Depois” que adia o aviso daquela versão na sessão. No navegador
  comum (sem `?v=` na URL) nenhum aviso aparece. Programa antigo, de
  antes desse aviso existir (sem `?v=`), não é avisado: precisa baixar
  a versão com aviso uma vez na mão; daí pra frente é notificado.

### Lançar uma atualização do programa

1. Subir o número da versão em **todos** estes lugares, pro mesmo
   valor: `desktop/src-tauri/tauri.conf.json`,
   `desktop/src-tauri/Cargo.toml`, `desktop/package.json`, o `?v=` da
   URL em `desktop/src-tauri/src/main.rs` e em `desktop/web/index.html`.
2. Publicar o `desktop/` (push) e **esperar** o workflow
   `build-exe.yml` terminar e o `.exe` novo aparecer na Release
   `latest`.
3. Só então subir o `appVersion` em `docs/config.json` pro mesmo
   número e publicar o `docs/`. (Se inverter a ordem, o app avisa da
   versão nova mas o botão ainda baixa o `.exe` antigo.)
