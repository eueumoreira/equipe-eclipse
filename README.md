# 🌑 Equipe Eclipse

App de lurk da **Equipe Eclipse** (do MoreiraGamerr): **2 telas lado a lado** (leve), com rodízio de
lives da **Kick, Twitch, YouTube e TikTok** conforme a agenda da semana.
Áudio desligado, troca automática no horário, status “Pontuando”.

> **Nome do app:** `appName` em `docs/config.json` (Equipe Eclipse).
> Paleta eclipse: fundo escuro profundo, dourado/âmbar da coroa solar e roxo profundo.

## Como funciona

| Peça | Onde | O que faz |
|---|---|---|
| Site (só formulário) | `docs/index.html` | Página inicial: formulário de inscrição + botão pra baixar o programa pra PC |
| App (só no PC) | `docs/app.html` | 2 telas, opções Atualizar / Áudio / Ocultar agendas / Encerrar, agenda do dia embaixo de cada tela — aberto pelo programa pra PC, não é a página inicial do site |
| Membros | `dados/membros.json` | Quem participa e a disponibilidade de cada um |
| Agenda | `docs/agenda.json` | Semana atual: 2 canais por horário, um por tela |
| Automação | `.github/workflows/agenda-semanal.yml` | **Todo domingo às 18h** (21h UTC) gera a agenda da semana seguinte |
| Inscrições | `.github/workflows/inscricao.yml` | Registra inscrição aprovada em `dados/membros.json` |

## Formulário de inscrição (um clique, sem código)

A pessoa preenche o formulário no site e clica em **“Enviar minha
inscrição”** — pronto, sem ver código e sem precisar de conta no
GitHub. A inscrição chega no **e-mail do organizador** (serviço
gratuito Web3Forms, até 250 inscrições/mês no plano grátis), que confere e adiciona o membro em
`dados/membros.json` (o e-mail traz o bloco `inscricao_json` pronto —
é só colar na lista, ou mandar pro Bambu adicionar). No domingo às
18h a agenda nova já inclui quem entrou.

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

## Agenda automática de domingo

Todo **domingo às 18h de Brasília**, o GitHub Actions roda
`scripts/gerar_agenda.py`: pega a disponibilidade de `dados/membros.json`
e monta a semana seguinte (segunda a domingo, **24 horas incluindo a
madrugada**: 12 blocos de 2h por dia, começando em 00h, 02h, 04h, 06h,
08h, ..., 22h),
com **2 canais por horário e nunca a mesma pessoa nas duas telas**.
Quem pegou menos horários na semana tem prioridade (rodízio justo).
Horário sem ninguém fica como **vaga aberta** no app.

Também dá pra gerar na mão: aba **Actions → Agenda semanal da Equipe Eclipse →
Run workflow**.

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
  padrão o Tauri bloquearia a janela nova). Só endereços do TikTok e
  do YouTube abrem assim; popup de player embutido continua bloqueado.
- Requer Windows 10/11 (usa o WebView2 que já vem no Windows).
- **Aviso do Windows:** como o programa é gratuito e **sem assinatura
  paga**, o SmartScreen pode mostrar uma tela azul ao abrir. Clique em
  **“Mais informações” → “Executar assim mesmo”**.
- Código em `desktop/` (Tauri); o GitHub Actions
  (`.github/workflows/build-exe.yml`) compila e publica o `.exe` na
  Release `latest` a cada mudança no `desktop/`.
- **Aviso de atualização:** o programa abre o app com a própria versão
  na URL (`app.html?v=1.0.2`) e o app compara com o `appVersion`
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
