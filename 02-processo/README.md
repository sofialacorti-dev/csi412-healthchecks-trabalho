# 02 — Processo de Desenvolvimento

> Investigação no release v5.0.3 (27/10/2026) / branch `master`. Evidências marcadas como **[E#]**.

## 1. Modelo de desenvolvimento

Projeto hospedado no GitHub, desenvolvido no branch `master`, com desenvolvimento fortemente
concentrado em um **mantenedor principal**: Pēteris Caune (@cuu508), autor da release v5.0.3
[E1]. Modelo próximo de "benevolent dictator": o mantenedor revisa e integra contribuições
externas, que seguem o fluxo descrito na seção 5.

## 2. Versionamento e releases

- Histórico oficial em `CHANGELOG.md` ("All notable changes will be documented in this
  file"), com releases recentes: v5.0 (20/10/2026) → v5.0.1 → v5.0.2 → v5.0.3 (27/10/2026)
  → v5.1-dev (em desenvolvimento) **[E2]**.
- Versionamento semântico na prática: mudança de uWSGI→gunicorn nas imagens Docker
  justificou o bump **major** (v5.0), pois afeta setups existentes **[E2]**.
- Branch de desenvolvimento contínuo: a própria `master` carrega a tag `v5.1-dev`.

### 2.1 Marcos relevantes da evolução do software

A investigação do `CHANGELOG.md` e do histórico de tags no Git evidencia três marcos arquiteturais e funcionais importantes:

1. **v2.0 (18/03/2022) — Escalabilidade de payloads e robustez de integrações [E2]:**
   - Introdução de `Ping.body_raw` para armazenar corpos de ping como bytes e suporte opcional a **object storage compatível com S3** (#609), evitando o crescimento excessivo do banco relacional.
   - Mudança *breaking* na integração Signal (migração de DBus para JSON RPC sobre socket UNIX) e desabilitação automática de canais de e-mail com *bounce* permanente (#446).
2. **v3.0 (16/10/2023) — Priorização de alertas e observabilidade de disponibilidade [E2]:**
   - Adição do campo `Channel.last_notify_duration`, utilizado pelo comando `sendalerts` para priorizar o envio pelos canais mais rápidos primeiro (`Flip.select_channels()`).
   - Exibição de percentual de uptime mensal na página de detalhes do check (#773), suporte a *timezone* nas notificações baseadas em cron (#863) e introdução da integração *notification group* (#894).
3. **v5.0 (20/10/2026) — Modernização do runtime e supervisão de processos [E2]:**
   - Substituição do servidor web **uWSGI** pelo **gunicorn** nas imagens Docker oficiais (#1349, #1201), justificando o incremento *major* de versão.
   - Alteração no modelo de tolerância a falhas dos processos filhos (`sendalerts`, `sendreports`, `smtpd`): a falha de qualquer processo encerra o contêiner para reinício coordenado, e o listener SMTP passou a utilizar `minismtpd` (#1359 na v5.0.2).

## 3. CI/CD (GitHub Actions) [E3]

| Workflow | O que faz |
|---|---|
| `tests.yml` | Matriz de testes: **4 bancos** (sqlite, postgres, mysql, mariadb) × **4 versões de Python** (3.12–3.15), em push/PR para `master` |
| `mypy.yml` | Verificação de tipos estáticos (mypy) |
| `coverage.yml` | Cobertura de testes |
| `publish_docker_image.yml` | Publicação da imagem Docker multi-arquitetura |

## 4. Práticas de qualidade de código [E4]

- Formatação com **ruff**; tipagem estática com **mypy** (`mypy.ini` no repositório).
- Regra explícita do CONTRIBUTING: *"If you are fixing a bug or adding a feature, add a
  test. Run tests before submitting"* — teste é **obrigatório** para toda mudança.
- Filosofia declarada: *"Prefer simplicity over cleverness"*.
- Documentação em Markdown, gerada em HTML pelo comando `manage.py render_docs`.

## 5. Fluxo de contribuição [E4]

1. **Issue antes de feature**: contribuições maiores que um bugfix simples exigem issue de
   discussão prévia — risco de "não" ou "sim, mas diferente" após implementação.
2. **PRs atualmente desativados** no GitHub devido a spam gerado por IA. Contribuições de
   código continuam aceitas: o contribuidor menciona o repositório/branch com a feature
   pronta em um **comentário de issue**.
3. **Política anti-IA explícita**: *"I do not accept content generated or touched up by AI
   tools"* — PRs/issues gerados por LLM são fechados sem discussão; e-mails escritos por
   LLM são marcados como spam. O template de PR inclui checkbox *"No AI tools were used in
   preparing this PR"* [E5].
4. **Integrações novas**: critérios definidos (interesse real de usuários, API pública do
   serviço integrado, viabilidade via webhooks/e-mail) e receita padronizada de arquivos a
   alterar (`hc/integrations/<kind>/`, `TRANSPORTS` em `hc/api/models.py`, templates, testes).

## 6. Processo de segurança [E6]

Vulnerabilidades são reportadas por e-mail privado (`contact@healthchecks.io`), fora do
rastreador público de issues — prática padrão de *coordinated disclosure*.

## 7. Análise crítica: relação com conceitos de processos de software

O Healthchecks não segue rigidamente um único framework prescritivo (como Scrum, RUP ou Modelo Spotify), pois sua equipe nuclear é centrada em um único mantenedor principal. Ainda assim, suas práticas concretas se relacionam diretamente com conceitos clássicos da disciplina:

- **Desenvolvimento Incremental:** Em vez de grandes entregas monolíticas no estilo **Cascata**, o projeto evolui por incrementos pequenos e frequentes (`v5.0` → `v5.0.1` → `v5.0.2` → `v5.0.3` → `v5.1-dev` em poucos dias no `CHANGELOG.md` **[E2]**). Cada release entrega valor imediato em produção (tanto no SaaS `healthchecks.io` quanto nas imagens Docker), mantendo compatibilidade e evoluindo o esquema via migrações Django.
- **Extreme Programming (XP):** Observam-se fortemente as práticas de **testes automatizados obrigatórios** (*"If you are fixing a bug or adding a feature, add a test. Run tests before submitting"* **[E4]**), **integração contínua** (matriz de testes em 4 bancos × 4 versões de Python no GitHub Actions **[E3]**) e **simplicidade** (*"Prefer simplicity over cleverness"* **[E4]**). Por outro lado, não há evidência de *pair programming* presencial contínuo devido à natureza assíncrona open source.
- **Reuso de Software:** O projeto pratica reuso sistemático em dois níveis: (1) reuso de bibliotecas maduras (`Django`, `cronsim`, `fido2`, `pyotp`, `pydantic` **[E8]** em `requirements.txt`), evitando reimplementar criptografia ou parsers cron; e (2) reuso arquitetural interno por meio da classe base `Transport` (`hc/api/transports.py`), que padroniza o contrato de notificação para mais de 25 integrações em `hc/integrations/`.
- **Manifesto Ágil (e contraste com Cascata/Scrum):** A priorização responde diretamente a demandas reais de usuários em issues (ex.: suporte a prioridades no Gotify `#990`, ajuste de timezone `#1230`), valorizando *software funcionando* e *resposta a mudanças* acima de documentação burocrática pesada típica do modelo Cascata. Entretanto, não há *sprints* com *time-boxing*, *daily standups* (Scrum) nem *squads/tribes* (Modelo Spotify), já que a coordenação é centralizada no mantenedor.

## 7. Implicações para nossa intervenção (06-implementacao)

- Não haverá PR upstream: com PRs desativados, faremos a evolução em **fork próprio**
  (branch dedicado + PR no nosso repositório), documentando a divergência.
- Seguiremos as práticas do projeto: testes obrigatórios, formatação ruff, tipagem mypy e
  mudança mínima e simples, alinhada à filosofia "simplicidade > esperteza".
- Trabalho realizado na disciplina em repositório próprio, sem submeter conteúdo ao
  upstream (respeitando a política de IA do projeto).

## Índice de evidências

| ID | Evidência | Link/local |
|----|-----------|------------|
| E1 | Release v5.0.3 (autor) | https://github.com/healthchecks/healthchecks/releases/tag/v5.0.3 |
| E2 | CHANGELOG.md | CHANGELOG.md (repositório local) |
| E3 | Workflows de CI | `.github/workflows/{tests,mypy,coverage,publish_docker_image}.yml` |
| E4 | Processo de contribuição e estilo | CONTRIBUTING.md |
| E5 | Template de PR (disclosure de IA) | `.github/pull_request_template.md` |
| E6 | Política de segurança | SECURITY.md |
