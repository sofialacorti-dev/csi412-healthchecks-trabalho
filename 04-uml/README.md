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
    front["hc.front<br/>(Dashboard web, views,<br/>forms, templates)"]
    api["hc.api<br/>(Check, Ping, Flip, Channel,<br/>API, sendalerts)"]
    integrations["hc.integrations<br/>(Slack, Discord, Email,<br/>Webhook, Telegram etc.)"]
    accounts["hc.accounts<br/>(Profile, Project,<br/>Member, autenticação)"]
    logs["hc.logs<br/>(Registros de log)"]
    payments["hc.payments<br/>(Assinaturas)"]
    lib["hc.lib<br/>(Funções utilitárias)"]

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
flowchart TD
    Start([Início]) --> Recebe{"Evento recebido?"}
    Recebe -->|"Ping HTTP/SMTP"| Parse["Identifica Check por UUID ou slug\n(views.ping / ping_by_slug)"]
    Parse --> Filter{"Filtro de body/subject\nou método rejeitado?"}
    Filter -->|"Sim (ignorar)"| SavePingIgn["Salva Ping com kind = 'ign'"]
    Filter -->|"Não"| Action{"Tipo de ação?"}
    Action -->|"/start"| SetStart["Atualiza last_start e last_start_rid"]
    Action -->|"Sucesso ou /fail"| UpdateStatus["Atualiza last_ping e status ('up' ou 'down')"]
    UpdateStatus --> CheckFlip{"Status mudou?"}
    CheckFlip -->|"Sim"| CreateFlip["Cria registro Flip\n(processed = None)"]
    CheckFlip -->|"Não"| Recalc["Recalcula alert_after via going_down_after()"]
    CreateFlip --> Recalc
    SetStart --> Recalc
    SavePingIgn --> End([Fim])
    Recalc --> End

    Recebe -->|"Loop sendalerts (2s)"| Query["Busca Check com alert_after < now()\ne status != 'down'"]
    Query --> Found{"Encontrou?"}
    Found -->|"Não"| End
    Found -->|"Sim"| Eval["Avalia check.get_status()"]
    Eval --> IsDown{"Status == 'down'?"}
    IsDown -->|"Não"| RefreshAA["Atualiza alert_after"] --> End
    IsDown -->|"Sim"| MarkDown["Atualiza status = 'down', alert_after = None\ne cria Flip(reason='timeout')"]
    MarkDown --> ProcessFlip["Seleciona canais (select_channels)\ne envia notificações"]
    ProcessFlip --> End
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
