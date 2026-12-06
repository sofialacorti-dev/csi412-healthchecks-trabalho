# 02 — Processo de Desenvolvimento
A evolução do **Healthchecks** pode ser observada por meio de marcos registrados no histórico do repositório, que evidenciam desde a adição de novas funcionalidades até correções críticas de confiabilidade e melhorias de usabilidade.

### Principais acontecimentos

#### 1. Agendamento por expressões cron (2016)
* **Tipo de evolução:** Nova funcionalidade (evolução incremental).
* **Mudança:** Além de intervalos simples, as verificações (*checks*) passaram a aceitar agendas baseadas em expressões `cron` e configuração de fuso horário.
* **Evidências:** Implementação dividida em etapas nos commits [`8633a5a8`](https://github.com/healthchecks/healthchecks/commit/8633a5a8) (modelo, 05/12/2016), [`6ada656d`](https://github.com/healthchecks/healthchecks/commit/6ada656d) (interface) e [`b22b0a44`](https://github.com/healthchecks/healthchecks/commit/b22b0a44) (validação).
* **Desdobramento:** Em 2023, o commit [`d65f41d1`](https://github.com/healthchecks/healthchecks/commit/d65f41d1) expandiu o recurso adicionando suporte às agendas `OnCalendar`, do `systemd`.
* **Análise:** Demonstra evolução incremental bem estruturada, separando camadas de dados, interface e validação antes de expandir o escopo anos depois.

#### 2. Falha em processos no Docker (Issue #1201)
* **Tipo de evolução:** Correção de confiabilidade com mudança na implantação.
* **Problema:** Um usuário da versão `v3.10` relatou na issue [`#1201`](https://github.com/healthchecks/healthchecks/issues/1201) que os relatórios semanais por e-mail haviam parado de ser enviados.
* **Investigação:** O mantenedor reproduziu um cenário em que o servidor `uWSGI` continuava atendendo requisições web normalmente, mas não reiniciava o processo interno `sendreports` após uma falha, reportando o bug inclusive ao projeto oficial do `uWSGI`.
* **Solução:** O commit [`dae1f892`](https://github.com/healthchecks/healthchecks/commit/dae1f892) substituiu o `uWSGI` pelo `gunicorn`, registrando `Fixes: #1349, #1201`. A alteração foi lançada na versão principal **`v5.0`**.

#### 3. Legibilidade dos alertas por e-mail (Issue #939)
* **Tipo de evolução:** Melhoria incremental de usabilidade/funcionalidade.
* **Pedido:** Na issue [`#939`](https://github.com/healthchecks/healthchecks/issues/939), foi solicitado que, quando o corpo do *ping* enviado for muito longo, o sistema corte o início da mensagem em vez do final (preservando as linhas mais recentes de erro/log).
* **Mudança:** O commit [`6f132c6b`](https://github.com/healthchecks/healthchecks/commit/6f132c6b) (08/04/2026) aplicou o ajuste para os alertas por e-mail, publicado na **`v4.2`**.
* **Entrega parcial:** A mensagem do commit documenta que a alteração abrange apenas e-mails e que as demais integrações ficariam para etapas futuras (mantendo a issue aberta até 03/11/2026).

---

### Como o projeto é desenvolvido

O Healthchecks segue um fluxo **iterativo e incremental**: o sistema evolui por meio de pequenas alterações registradas em commits e empacotadas em releases periódicas. Trata-se de um projeto *open source* com **manutenção centralizada** — Pēteris Caune é o autor da grande maioria dos commits —, mas aberto à colaboração da comunidade por meio de relatos de bugs, sugestões de melhoria e envio de código (*Pull Requests*).

#### Práticas observadas

1. **Desenvolvimento incremental:** O suporte a `cron` foi construído em partes isoladas (modelo → interface → validação) e ampliado anos depois com `OnCalendar`.
2. **Evolução orientada ao uso real:** Problemas e demandas reais guiam o roadmap, como a falha nos relatórios semanais (`#1201`) e a formatação de payloads longos (`#939`).
3. **Investigação antes da correção:** Antes de alterar a stack na `#1201`, houve análise de logs, reprodução do erro e reporte externo, culminando na migração para o `gunicorn` (`dae1f892`).
4. **Entregas parciais:** Na `#939`, a melhoria foi entregue primeiro para e-mail (`6f132c6b`), postergando outras integrações para não bloquear a liberação de valor.
5. **Rastreabilidade:** Os commits vinculam diretamente as issues (`Fixes: #1349, #1201`, `cc: #939`) e são consolidados no `CHANGELOG.md` e nas *releases*, conectando problema, código e versão.
6. **Garantia de qualidade:** Uso de testes automatizados via **GitHub Actions**, checagem estática de tipos com **Mypy** e padrões de formatação/linting definidos no `CONTRIBUTING.md` (como o **Ruff**).
7. **Gestão semântica de versões:** Como a troca do servidor web impactava ambientes de produção existentes, a mudança foi publicada como uma *major release* (`v5.0`) acompanhada de instruções de migração.

---

### Relação com os processos de Engenharia de Software

#### 1. Desenvolvimento Incremental
* **Relação:** Construção fatiada do suporte a `cron`, posterior expansão para `OnCalendar` e liberação parcial da `#939` apenas para e-mail.
* **Benefício:** Mudanças menores facilitam testes e revisões de código, entregando valor rápido sem aguardar uma solução completa.
* **Crítica:** Entregas parciais podem gerar inconsistência entre canais (como e-mail vs. outras integrações na `#939`). Além disso, incrementos sucessivos exigem refatoração contínua para evitar degradação arquitetural.

#### 2. Engenharia de Software Orientada a Reúso
* **Relação:** Baseado no framework **Django** e em bibliotecas externas como `cronsim` e `oncalendar`, além da substituição de um componente de terceiros (`uWSGI`) por outro (`gunicorn`).
* **Benefício:** Evita reinventar funcionalidades de infraestrutura e permite focar no domínio principal do monitoramento de tarefas.
* **Crítica:** Gera dependência externa. Na `#1201`, a falha decorreu do comportamento do próprio `uWSGI`, exigindo uma troca de componente que impactou a implantação dos usuários.

#### 3. Manifesto Ágil
* **Relação:** Resposta rápida a problemas reais reportados (`#1201` e `#939`) e entregas frequentes de software funcionando, alinhadas aos valores de *software em funcionamento* e *resposta a mudanças*.
* **Limite e Crítica:** Receber *issues* assíncronas no GitHub não equivale à colaboração contínua com um cliente dedicada como em métodos ágeis tradicionais, e demandas parciais podem permanecer abertas por longos períodos (`#939`). Embora adote práticas ágeis (entregas incrementais, integração contínua), **não há evidência suficiente para afirmar que o projeto segue formalmente Scrum, XP ou Kanban**.

> **Síntese:** Os três acontecimentos ilustram três dimensões clássicas da evolução de software: adição de funcionalidade (`cron`), manutenção corretiva/adaptativa de confiabilidade (`#1201`) e melhoria de usabilidade (`#939`).
