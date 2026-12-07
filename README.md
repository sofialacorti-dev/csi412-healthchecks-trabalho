# CSI412 - Trabalho Prático: Software Archaeology

## Integrantes

- Sofia Lacorti Oliveira ([@sofialacorti-dev](https://github.com/sofialacorti-dev))
- Maria Clara Rezende Dias ([@mariacrd1](https://github.com/mariacrd1))

## Software analisado

**Healthchecks** — https://github.com/healthchecks/healthchecks

## Objetivo do trabalho

Investigar, compreender e propor uma pequena evolução em um software livre existente, seguindo os requisitos da disciplina CSI412 - Engenharia de Software I (UFOP, 2026/2).

## Resumo da proposta de evolução

Adição de **Silenciamento Temporário Programado (`muted_until`)** ao modelo `Check` e à API REST (`POST /api/v3/checks/<uuid>/mute`), permitindo suprimir alertas durante janelas de manutenção planejada com expiração automática — evitando falsos positivos e o risco de esquecer um check em estado `paused` indefinidamente. Detalhes em [`05-evolucao/README.md`](05-evolucao/README.md) e [`06-implementacao/README.md`](06-implementacao/README.md).

## Apresentação

- **Slides no Canva:** https://canva.link/mmv2nus3b5inpid
- **Slides em PDF:** [`apresentacao/Apresentação.ES.pdf`](apresentacao/Apresenta%C3%A7%C3%A3o.ES.pdf)

## Estrutura do repositório

```
01-discovery/     # O que o software resolve, público-alvo, JTBD, personas
02-processo/      # Evolução, commits, issues, PRs, práticas de desenvolvimento
03-requisitos/    # 4 RF, 4 RNF, 4 user stories com evidências
04-uml/           # Diagramas (contexto, classes, pacotes, atividades, sequência)
05-evolucao/      # Problema, evidência, solução proposta, MVP, análise de impacto
06-implementacao/ # Intervenção prática (código, testes, branch, PR)
07-etica/         # Questões éticas
08-ia/            # Uso de IA (arquivo ia.md)
apresentacao/     # Link da apresentação no Canva e imagens de apoio
```

## Como executar

Veja as instruções detalhadas de execução e validação dos testes automatizados da intervenção experimental em [`06-implementacao/README.md`](06-implementacao/README.md):

```powershell
python "rodar o projeto\healthchecks-original\healthchecks\manage.py" test hc.api.tests.test_mute hc.api.tests.test_pause hc.api.tests.test_resume hc.api.tests.test_sendalerts
```

## Licença do software analisado

BSD 3-clause
