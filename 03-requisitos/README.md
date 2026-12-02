# 03 — Requisitos (software analisado)

> Requisitos do Healthchecks v5.0.3 identificados por arqueologia de código e documentação.
> Cada requisito cita a evidência no código-fonte local ou na documentação oficial.

## Requisitos Funcionais (RF)

**RF1 — Recebimento de pings**
O sistema deve receber pings via HTTP (GET/POST) na URL `/ping/<uuid>`, com variantes
`/fail`, `/start`, `/log` e `<status code>`, e também por *slug* (`/ping/<key>/<slug>`) e
por e-mail (SMTP).
*Evidência:* `hc/api/urls.py` (linhas 33–46, 74–78: `ping`, `ping_by_slug` com `fail`,
`start`, `log`, `exitstatus`); `manage.py smtpd` (README).

**RF2 — Avaliação de estado e disparo de alerta**
O sistema deve avaliar continuamente cada check contra Period + Grace Time e transitar
entre os estados **new / up / late / down / paused**, disparando notificações ao entrar
em "down".
*Evidência:* `hc/api/models.py` linha 38 (`STATUSES`), `get_status()`, `notify()`
(linha 1152) e processamento de flips; comando `sendalerts`.

**RF3 — Notificação multicanal**
O sistema deve enviar alertas pelos canais vinculados ao projeto (e-mail, webhooks,
Slack, Discord, Telegram, PagerDuty, entre outros).
*Evidência:* `hc/api/transports.py` (classe base `Transport.notify()`), pacote
`hc/integrations/` (25+ integrações), README [F4].

**RF4 — API REST de gerenciamento**
O sistema deve expor API autenticada (v1/v2/v3) para listar/criar/atualizar/pausar/
retomar checks, consultar pings, flips, canais e badges.
*Evidência:* `hc/api/urls.py` linhas 48–72 (`api/v1|v2|v3/`: `checks/`, `pause`,
`resume`, `pings/`, `flips/`, `channels/`, `badges/`).

## Requisitos Não-Funcionais (RNF)

**RNF1 — Confiabilidade**
O endpoint de pings deve operar de forma leve e contínua (processo dedicado `sendalerts`
monitora prazos independentemente da navegação no dashboard); testes em matriz de 4 SGBDs
× 4 versões de Python garantem portabilidade e estabilidade.
*Evidência:* README (arquitetura de processos); `.github/workflows/tests.yml`.

**RNF2 — Segurança e privacidade**
URLs de ping devem ser imprevisíveis (UUID v4); autenticação 2FA deve suportar WebAuthn
e TOTP; vulnerabilidades reportadas por canal privado.
*Evidência:* rotas por UUID em `hc/api/urls.py`; README [F10]; SECURITY.md.

**RNF3 — Desempenho e eficiência de armazenamento**
Corpos de ping devem ser truncados a limite configurável (`PING_BODY_LIMIT`) e,
opcionalmente, movidos para object storage (S3), evitando inchaço do banco.
*Evidência:* `hc/api/views.py` linhas 228 e 258–259 (`Ping-Body-Limit`); README [F12].

**RNF4 — Manutenibilidade**
Código Python tipado e verificado com mypy; formatação com ruff; **teste obrigatório**
para bugfix/feature; self-hosting documentado (Docker multi-arquitetura) e configuração
100% via variáveis de ambiente.
*Evidência:* CONTRIBUTING.md; `mypy.ini`; README [F11]; `hc/settings.py`.

## User Stories (com evidência)

**US1 — Alerta oportuno (persona: Rafael, DevOps)**
> Como engenheiro DevOps, quero receber um alerta no Slack quando um backup noturno
> não enviar ping dentro de Period + Grace, para acionar o plano de contingência antes
> que a ausência do backup vire problema de negócio.

*Cenários de teste (BDD):*
1. **Cenário 1 — Atraso além de Period + Grace dispara alerta**
   - **Dado que** existe um check ativo no estado `up` com `timeout = 24h`, `grace = 1h` e canal Slack vinculado ao projeto;
   - **Quando** passam 25 horas desde o último ping sem novo recebimento e o processo `sendalerts` executa;
   - **Então** o estado do check muda para `down`, um registro `Flip` é criado e uma notificação de falha é enviada ao Slack.
2. **Cenário 2 — Ping dentro do período de graça evita alerta**
   - **Dado que** o check está no estado `grace` (ultrapassou `timeout`, mas ainda dentro de `grace`);
   - **Quando** o script de backup envia um `GET /ping/<uuid>` antes do término da janela de tolerância;
   - **Então** o check retorna ao estado `up`, o prazo `alert_after` é recalculado e nenhum alerta é disparado.

*Evidência:* RF2 + RF3; `hc/api/management/commands/sendalerts.py` (`handle_going_down()`, `notify()`); integração Slack em `hc/integrations/`.

**US2 — Cadastro em menos de 1 minuto (persona: Ana, dev solo self-hoster)**
> Como mantenedora de SaaS, quero criar um check em minutos e colar um `curl` no fim do
> script, para monitorar tarefas agendadas sem implantar ferramenta complexa.

*Cenários de teste (BDD):*
1. **Cenário 1 — Criação de check gera URL UUID única**
   - **Dado que** a usuária autenticada acessa o painel do projeto no Healthchecks;
   - **Quando** ela cria um novo check informando nome e periodicidade;
   - **Então** o sistema gera um `uuid` único, coloca o check no estado `new` e exibe o exemplo de comando `curl` com a URL `/ping/<uuid>`.
2. **Cenário 2 — Primeiro ping ativa o monitoramento**
   - **Dado que** o check recém-criado está no estado `new`;
   - **Quando** o servidor da usuária executa `curl -fsS --retry 3 <url_de_ping>`;
   - **Então** o endpoint `/ping/<uuid>` retorna HTTP `200 OK`, registra o `Ping` no banco e muda o estado do check para `up`.

*Evidência:* RF1; `hc/api/models.py` (`Check.url()`, `Check.ping()`); README (exemplos com `curl -fsS --retry 3`).

**US3 — Acesso de leitura para auditoria (persona: equipe)**
> Como membro de equipe convidado, quero acesso somente leitura ao projeto, para
> acompanhar o status dos checks sem poder alterar configurações.

*Cenários de teste (BDD):*
1. **Cenário 1 — Visualização permitida para membro somente leitura**
   - **Dado que** um usuário possui associação `Member` com papel *read-only* no projeto;
   - **Quando** ele acessa o dashboard e os detalhes de um check do projeto;
   - **Então** o sistema exibe os checks, status atuais e histórico de pings normalmente.
2. **Cenário 2 — Alteração bloqueada para membro somente leitura**
   - **Dado que** o mesmo usuário *read-only* está autenticado no painel;
   - **Quando** ele tenta pausar, editar ou excluir um check do projeto;
   - **Então** o sistema bloqueia a operação de escrita (retornando erro de permissão / HTTP 403).

*Evidência:* README [F9] "team management features: projects, team members, read-only access"; `hc/accounts/models.py` (`Member`).

**US4 — Diagnóstico do histórico (persona: SRE)**
> Como SRE, quero visualizar o log de eventos do check (pings recebidos, flips de estado
> e notificações enviadas), para entender por que um alerta disparou.

*Cenários de teste (BDD):*
1. **Cenário 1 — Listagem cronológica de pings e transições**
   - **Dado que** um check possui registros recentes de `Ping`, `Flip` e `Notification`;
   - **Quando** o SRE abre a página de log do check (`/checks/<uuid>/log/`);
   - **Então** o sistema exibe a linha do tempo ordenada com timestamp, tipo do evento (sucesso, falha, start, alerta enviado) e código de saída.
2. **Cenário 2 — Inspeção do corpo do ping recebido**
   - **Dado que** um ping HTTP `POST` foi enviado contendo logs de erro no corpo da requisição;
   - **Quando** o SRE seleciona o ping na interface de log;
   - **Então** o sistema exibe o conteúdo capturado (respeitando `PING_BODY_LIMIT` ou recuperando do S3, se configurado).

*Evidência:* README [F5]; `hc/front/views.py` (`log()` e `log_events()`).

## Ponte com a evolução proposta (05-evolucao)

**US-E1 — Silenciar por janela programada (nossa proposta)**
> Como operador, quero definir "silenciar até" uma data/hora no check, para fazer
> manutenção planejada sem alarmes falsos e sem risco de pausa esquecida.

*Cenários de teste (BDD):*
1. **Cenário 1 — Supressão de alerta durante janela programada**
   - **Dado que** um check está com `muted_until` configurado para uma data/hora futura;
   - **Quando** o prazo `Period + Grace` vence dentro dessa janela e o `sendalerts` avalia o check;
   - **Então** o check não dispara notificações de `down` para os canais vinculados durante o silenciamento.
2. **Cenário 2 — Retomada automática após o término da janela**
   - **Dado que** o horário configurado em `muted_until` foi ultrapassado sem novos pings;
   - **Quando** o `sendalerts` executa uma nova verificação após o vencimento da janela;
   - **Então** o silenciamento expira automaticamente e o check volta a ser avaliado/alertado normalmente.

*Evidência do problema:* só existe pausa manual (`hc/api/views.py`, linhas 569–597); nenhum mecanismo programado no código.
