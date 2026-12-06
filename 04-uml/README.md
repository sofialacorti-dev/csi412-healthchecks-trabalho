# 04 — UML e Compreensão do Sistema

> Modelagem baseada no código-fonte real do **Healthchecks v5.0.3** (`hc/`).
> Os cinco diagramas exigidos pelo enunciado estão representados em Mermaid e mapeados diretamente aos módulos reais do repositório.

---

## 1. Diagrama de Contexto

Visão do Healthchecks interagindo com seus atores externos (cron jobs/servidores, operadores no navegador, canais de notificação e armazenamentos opcionais).

```mermaid
flowchart LR
    Contrib["Pessoa Contribuidora<br/>(desenvolvedores)"]
    Serv["Servidores<br/>(tarefas agendadas)"]
    User["Usuário<br/>(dev / administrador)"]
    HC(("Healthchecks"))
    Mant["Mantenedor<br/>(responsável pelo projeto)"]
    Notif["Serviços de notificação"]
    DB["Banco de dados<br/>(PostgreSQL, MySQL etc.)"]

    Contrib -->|"Sugere melhorias no código"| HC
    Serv -->|"Pings por HTTP ou e-mail"| HC
    User -->|"Configura verificações"| HC
    HC -->|"Mostra status e relatórios"| User
    Mant -->|"Revisa e publica versões"| HC
    HC -->|"Envia alertas"| Notif
    HC -->|"Grava e consulta dados"| DB
    Notif -->|"Entrega o alerta"| User
```

---

## 2. Diagrama de Classes

Principais entidades de domínio e suas relações nos pacotes `hc.accounts` e `hc.api`.

```mermaid
classDiagram
    class Project {
        +UUID code
        +String name
        +String ping_key
        +Boolean show_slugs
        +update_next_nag_dates()
    }

    class Member {
        +String role
        +Project project
        +User user
    }

    class Check {
        +UUID code
        +String name
        +String slug
        +String kind
        +Duration timeout
        +Duration grace
        +String schedule
        +String tz
        +String status
        +DateTime last_ping
        +DateTime alert_after
        +Integer n_pings
        +ping(...)
        +get_status()
        +going_down_after()
        +create_flip()
        +to_dict()
    }

    class Ping {
        +Integer n
        +DateTime created
        +String kind
        +String method
        +Bytes body_raw
        +Integer object_size
        +Integer exitstatus
    }

    class Flip {
        +DateTime created
        +DateTime processed
        +String old_status
        +String new_status
        +String reason
        +select_channels()
    }

    class Channel {
        +UUID code
        +String kind
        +String value
        +Boolean disabled
        +Duration last_notify_duration
        +notify(flip)
    }

    class Notification {
        +UUID code
        +String check_status
        +DateTime created
        +String error
    }

    class Transport {
        <<abstract>>
        +notify(flip, notification)
        +is_noop(status)
    }

    Project "1" --> "0..*" Member : possui
    Project "1" --> "0..*" Check : agrupa
    Project "1" --> "0..*" Channel : configura
    Check "1" --> "0..*" Ping : recebe
    Check "1" --> "0..*" Flip : registra
    Check "0..*" <--> "0..*" Channel : notifica via
    Check "1" --> "0..*" Notification : gera
    Channel "1" --> "0..*" Notification : registra
    Channel ..> Transport : instancia via kind
```

---

## 3. Diagrama de Pacotes

Diagrama de pacotes do Healthchecks (v5.0.3). As setas tracejadas indicam dependências identificadas no código.

```mermaid
flowchart TB
    front@{ shape: tag-rect, label: "«package»<br/>hc.front<br/>(Dashboard web, views,<br/>forms, templates)" }
    api@{ shape: tag-rect, label: "«package»<br/>hc.api<br/>(Check, Ping, Flip, Channel,<br/>API, sendalerts)" }
    integrations@{ shape: tag-rect, label: "«package»<br/>hc.integrations<br/>(Slack, Discord, Email,<br/>Webhook, Telegram etc.)" }
    accounts@{ shape: tag-rect, label: "«package»<br/>hc.accounts<br/>(Profile, Project,<br/>Member, autenticação)" }
    logs@{ shape: tag-rect, label: "«package»<br/>hc.logs<br/>(Registros de log)" }
    payments@{ shape: tag-rect, label: "«package»<br/>hc.payments<br/>(Assinaturas)" }
    lib@{ shape: tag-rect, label: "«package»<br/>hc.lib<br/>(Funções utilitárias)" }

    front -.-> api
    front -.-> accounts
    front -.-> integrations
    front -.-> lib

    api -.-> front
    api -.-> accounts
    api -.-> integrations
    api -.-> lib

    integrations -.-> front
    integrations -.-> api
    integrations -.-> accounts
    integrations -.-> lib

    accounts -.-> front
    accounts -.-> api
    accounts -.-> payments
    accounts -.-> lib

    logs -.-> lib
```

---

## 4. Diagrama de Atividades (Recebimento de Ping e Avaliação de Estado)

Fluxo de execução quando um ping chega ou quando o daemon `sendalerts` detecta expiração de `Period + Grace`.

```mermaid
%%{init: {"theme":"dark","flowchart":{"curve":"stepAfter"}}}%%
flowchart TD
    ini(( )) --> d1{ }
    d1 -->|"[ping recebido]"| ident["Identificar Check"]
    d1 -->|"[ciclo do sendalerts]"| busca["Buscar Check com<br/>prazo vencido"]

    ident --> d2{ }
    d2 -->|"[rejeitado por filtro ou método]"| ign["Marcar ping<br/>como ignorado"]
    d2 -->|"[aceito]"| d3{ }
    d3 -->|"[log]"| log["Marcar ping<br/>como log"]
    d3 -->|"[start]"| start["Registrar início<br/>da execução"]
    d3 -->|"[sucesso ou falha]"| upd["Atualizar último ping"]
    upd --> d4{ }
    d4 -->|"[status mudou]"| flip["Atualizar status<br/>e criar Flip"]
    d4 -->|"[status igual]"| m1{ }
    flip --> m1
    ign --> m2{ }
    log --> m2
    start --> m2
    m1 --> m2
    m2 --> salvar["Recalcular alert_after e<br/>salvar Check e Ping"]

    busca --> d5{ }
    d5 -->|"[encontrado]"| aval["Avaliar status"]
    d5 -->|"[não encontrado]"| m3{ }
    aval --> d6{ }
    d6 -->|"[está down]"| down["Mudar status para down<br/>e criar Flip"]
    d6 -->|"[não está down]"| prazo["Atualizar alert_after"]
    down --> m3
    prazo --> m3
    m3 --> pend["Buscar Flip<br/>não processado"]
    pend --> d7{ }
    d7 -->|"[há Flip]"| canais["Marcar como processado<br/>e selecionar canais"]
    d7 -->|"[não há Flip]"| m4{ }
    canais --> d8{ }
    d8 -->|"[há canais]"| env["Enviar notificações"]
    d8 -->|"[sem canais]"| m4
    env --> m4

    salvar --> mf{ }
    m4 --> mf
    mf --> fim(("⬤"))

    classDef inicio fill:#cccccc,stroke:#cccccc
    class ini inicio
```

---

## 5. Diagrama de Sequência (Detecção de Falha e Envio de Alerta)

Interação entre o worker `sendalerts`, os modelos de domínio e o transporte de notificação quando um check expira.

```mermaid
sequenceDiagram
    participant SA as Command (sendalerts)
    participant DB as Check / Flip (ORM)
    participant CH as Channel
    participant TR as Transport (ex: Slack/Email)
    participant NF as Notification

    loop A cada ciclo (2s)
        SA->>DB: handle_going_down(): busca Check (alert_after < now, status != 'down')
        DB-->>SA: retorna Check
        SA->>DB: check.get_status()
        alt Status == "down"
            SA->>DB: UPDATE status='down', alert_after=None
            SA->>DB: cria Flip(old_status, new_status='down', reason='timeout', processed=None)
        end
        SA->>DB: process_one_flip(): busca Flip(processed=None)
        SA->>DB: marca Flip.processed = now()
        SA->>DB: flip.select_channels()
        DB-->>SA: lista de Channel ativos ordenados
        loop Para cada Channel
            SA->>CH: ch.notify(flip)
            CH->>TR: transport.notify(flip, notification)
            TR-->>CH: resultado (ok ou erro)
            CH->>NF: salva Notification(owner, channel, error)
        end
    end
```

---

## 6. Correspondências entre os Diagramas e o Código Real

| Elemento nos Diagramas | Arquivo / Módulo Concreto no Código |
|---|---|
| Classe `Check` (e métodos `ping()`, `get_status()`, `going_down_after()`, `to_dict()`) | `hc/api/models.py` — classe `Check` (linhas 192–674) |
| Classe `Ping` (armazenamento de payloads e `body_raw` / S3) | `hc/api/models.py` — classe `Ping` (linhas 688–885) |
| Classe `Flip` e método `select_channels()` | `hc/api/models.py` — classe `Flip` (linhas 1361–1435) |
| Classe `Channel` e classe abstrata `Transport` | `hc/api/models.py` (`Channel`, linha 1018) e `hc/api/transports.py` (`Transport`, linha 62) |
| Classes `Project` e `Member` (gestão de equipes e permissões) | `hc/accounts/models.py` — `Project` (linha 449) e `Member` (linha 607) |
| Endpoints de ping e API REST (`ping`, `pause`, `resume`) | `hc/api/urls.py` e `hc/api/views.py` (`pause` na linha 564, `resume` na linha 591) |
| Worker `sendalerts` (`handle_going_down()`, `process_one_flip()`, `notify()`) | `hc/api/management/commands/sendalerts.py` (linhas 24–216) |
