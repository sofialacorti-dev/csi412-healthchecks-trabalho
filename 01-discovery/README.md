# 01 — Discovery: O que é o Healthchecks?

## 1. O que é o software?

Healthchecks é um serviço de monitoramento de _cron jobs_ e tarefas agendadas ("cron job monitoring service"). Ele funciona com base no modelo dead man's switch: o sistema monitorado deve enviar um "ping" (requisição HTTP ou e-mail) periodicamente para o Healthchecks. Se o ping esperado **não chega no prazo**, o Healthchecks envia alertas por múltiplos canais.

- Definição do próprio projeto: _"Healthchecks is a cron job monitoring service. It listens for HTTP requests and email messages ('pings') from your cron jobs and scheduled tasks ('checks'). When a ping does not arrive on time, Healthchecks sends out alerts."_ — README do repositório [[E1]](https://github.com/healthchecks/healthchecks/blob/master/README.md)
- Versão analisada: v5.0.3, publicada em 27/10/2026 [[E2]](https://github.com/healthchecks/healthchecks/releases/tag/v5.0.3)

### O problema que o software resolve

Falhas em tarefas agendadas (backups, relatórios, renovação de certificados) costumam ser silenciosas: o cron roda (ou falha) sem ninguém olhando, e o problema só é descoberto semanas depois, quando alguém precisa do backup que nunca foi gerado. O próprio projeto descreve isso na documentação pública: _"A failed cron job often has no immediate visible consequences and can go unnoticed for a long time."_ [[E3]](https://healthchecks.io/)

O Healthchecks inverte a lógica: em vez de monitorar se o processo rodou, ele alerta quando o sinal de sucesso esperado não chega.

### Como funciona (modelo de uso)

1. O usuário cria um "check" no dashboard e recebe uma **URL de ping única** (ex.: `https://hc.exemplo.com/ping/<uuid>`).
2. O usuário adiciona ao final do seu script/job uma chamada para essa URL (ex.: `curl -fsS --retry 3 https://hc.exemplo.com/ping/<uuid>`).
3. Cada check tem dois parâmetros configuráveis: **Period** (intervalo esperado entre pings) e **Grace Time** (tolerância de atraso antes de alertar) [[E4]](https://healthchecks.io/).
4. Estados possíveis de um check: **New** (sem pings ainda), **Up**, **Late** (passou do Period, dentro do Grace) e **Down** (passou de Period + Grace → dispara notificação) [[E4]](https://healthchecks.io/).
5. Alternativamente ao Period, o usuário pode definir a expectativa via **expressão cron**, interpretada pela biblioteca `cronsim` [[E1]](https://github.com/healthchecks/healthchecks/blob/master/README.md).

---

## 2. Público-alvo e principais usuários

Público-alvo: desenvolvedores, administradores de sistemas (sysadmins), engenheiros DevOps/SRE e equipes técnicas que operam servidores, automações e tarefas agendadas.

Principais usuários: usuário, desenvolvedor, administrador de sistemas e membro de equipe.

---

## 3. Principais funcionalidades

- **Recebimento de pings:** Suporte a requisições HTTP e envio de e-mails.
- **Dashboard web:** Atualização ao vivo do status de todos os *checks*.
- **Configuração de agendamento:** Definição via **Period + Grace Time** ou **expressão cron** por *check* (biblioteca `cronsim`).
- **Alertas em 25+ integrações:** E-mail, Webhooks, Slack, Discord, Telegram, MS Teams, PagerDuty, Opsgenie, Pushover, Signal, Matrix, Trello, Zulip, Gotify, ntfy, Spike.sh, SMS, ligação telefônica, WhatsApp e mais.
- **Log de eventos por check:** Registro de pings recebidos e notificações enviadas com atualização ao vivo.
- **Status badges públicos:** URLs difíceis de adivinhar para uso em `READMEs` e *status pages*.
- **API:** Criação e gerenciamento de *checks* de forma programática.
- **Relatórios e lembretes por e-mail:** Relatórios mensais/semanais e lembretes diários/horários.
- **Gestão de equipes:** Suporte a projetos, membros de time e acesso somente-leitura.
- **Autenticação:** Login por *magic link* (e-mail), senha e autenticação externa via *header* de proxy.
---

## 4. Tecnologias utilizadas

Linguagem: Python 3.12+                                                                      
Framework: Django 6.1                                              
Banco de dados: PostgreSQL, MySQL ou MariaDB                              

---

## 5. Licença

**BSD 3-clause ("BSD 3-Clause License")** [[E9]](https://github.com/healthchecks/healthchecks/blob/master/LICENSE).

> _"Copyright (c) 2015, Pēteris Caune and other contributors. All rights reserved."_ — primeiras linhas do arquivo LICENSE [[E9]](https://github.com/healthchecks/healthchecks/blob/master/LICENSE)

Também declarada no README: _"Healthchecks is licensed under the BSD 3-clause license."_ [[E1]](https://github.com/healthchecks/healthchecks/blob/master/README.md)

**Implicação prática:** licença permissiva — permite uso, modificação, redistribuição e uso comercial, desde que o aviso de copyright seja mantido.

---

## 7. Personas

### Persona 1 — Rafael, engenheiro DevOps (29 anos)

- **Contexto:** trabalha em uma fintech com ~15 servidores e jobs agendados (backups noturnos de banco, sincronização de dados).
- **Comportamento:** administra crontabs espalhados por vários servidores; usa Slack como canal central de alertas da equipe.
- **Necessidade:** saber, o mais rápido possível, quando um job crítico falhou, sem ter que abrir mão de ferramentas pagas pesadas.

**JTBD (Job to Be Done):** Quando um job de backup noturno falha silenciosamente em um dos meus servidores, quero receber um alerta no Slack da equipe dentro do prazo de tolerância que defini, para poder corrigir ou acionar o plano de contingência antes que a falta do backup vire um problema real para o negócio.

### Persona 2 — Ana, desenvolvedora full-stack e mantenedora de SaaS (34 anos)

- **Contexto:** mantém sozinha um SaaS com poucos clientes; roda uma instância self-hosted do Healthchecks em um VPS próprio porque prefere não depender de serviço pago nem enviar dados para terceiros.
- **Comportamento:** escreve os próprios scripts de manutenção (limpeza, envio de relatórios, verificação de integridade); monitora também "estou viva" do próprio servidor.
- **Necessidade:** monitoramento barato (grátis), leve e de configuração em minutos.

**JTBD (Job to Be Done):** Quando eu adiciono uma nova tarefa agendada ao meu servidor, quero registrá-la no Healthchecks em menos de um minuto, para garantir que qualquer falha futura me avise por e-mail sem eu ter que implantar e manter uma ferramenta de monitoramento complexa.

---
