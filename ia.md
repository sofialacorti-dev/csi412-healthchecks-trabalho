# Uso de Inteligência Artificial

> Registro obrigatório exigido pela seção 9 do enunciado do trabalho (CSI412).
> Última atualização: 02/12/2026.

## Ferramenta utilizada

- **Big Pickle** (via OpenCode) — assistente de IA generativa usado na fase inicial (09/11/2026).
- **Antigravity** (assistente de IA generativa) — usado na fase de análise, complementação documental, modelagem UML e implementação experimental (02/12/2026).

## Objetivo

- Compreender o enunciado do trabalho (leitura do PDF).
- Configurar o repositório do trabalho (estrutura de pastas, git, GitHub).
- Investigar o software Healthchecks e organizar os achados com evidências.
- Elaborar rascunhos de documentação (discovery, requisitos, diagramas) que nós mesmas revisamos e verificamos.

## Principais prompts

1. "ME AJUDE, VOU USAR O REPOSITORIO https://github.com/healthchecks/healthchecks/ O QUE ACHA" — avaliação da escolha do software para o trabalho.
2. "DE UMA OLHADA NO PDF DA PASTA" — leitura do enunciado `csi412_tp.pdf`.
3. "Faça isso por mim no meu git, passo a passo" — criação da estrutura de pastas, commit e push para o GitHub.
4. "sim" (em resposta a "Quer que eu monte o conteúdo de 01-discovery?") — elaboração do documento de discovery com personas e JTBD.
5. "analise meu projeto" / "QUAIS ERAPAS ESTÃO FALTANDO?" / "SIGA COM O PLANO DE AÇÃO" — diagnóstico em relação ao enunciado, complementação de `02-processo` e `03-requisitos` (BDD), criação de `04-uml`, `05-evolucao`, `07-etica` e implementação experimental do MVP `muted_until` (`06-implementacao`).

## Resultados utilizados

- Avaliação da adequação do Healthchecks aos critérios do enunciado.
- Estrutura do repositório (pastas `01-discovery` a `08-ia`, README, ia.md, .gitignore).
- Rascunho do documento `01-discovery/README.md`, incluindo o índice de evidências E1–E9.
- Complementação de `02-processo/README.md` (marcos v2.0/v3.0/v5.0 e análise crítica com modelos de processo) e cenários BDD em `03-requisitos/README.md`.
- Modelagem dos 5 diagramas UML em Mermaid e tabela de correspondências em `04-uml/README.md`.
- Proposta de evolução, MVP, análise de impacto (`05-evolucao/README.md`), questões éticas (`07-etica/README.md`) e implementação experimental + testes (`hc/api/tests/test_mute.py`).

## Resultados descartados

- Na primeira versão de `hc/api/tests/test_mute.py`, a inicialização do `Check` sem `last_ping` falhou na asserção `assert self.last_ping is not None` em `Check.get_grace_start()`, sendo corrigida após execução real dos testes.
- A sugestão inicial de usar `.venv\Scripts\python.exe` dentro da pasta do trabalho foi descartada por apontar para caminho inexistente, utilizando-se Python 3.12 com Django 6.1.3 instalado.

## Como as informações foram verificadas

- O texto do enunciado foi extraído diretamente do PDF oficial (`csi412_tp.pdf`).
- A versão analisada (v5.0.3), a licença (BSD 3-clause), o `CHANGELOG.md`, as classes/métodos (`Check`, `Ping`, `Flip`, `Channel`, `Transport`, `sendalerts`) e as linhas exatas citadas foram conferidos diretamente no código-fonte local em `rodar o projeto/healthchecks-original/healthchecks/`.
- A implementação experimental (`muted_until`, migração `0124_check_muted_until.py`, endpoint `/mute`) foi validada executando `manage.py test hc.api.tests.test_mute hc.api.tests.test_pause hc.api.tests.test_resume hc.api.tests.test_sendalerts` (36 testes, 100% aprovados em 0.592s).
- **Regra que seguimos:** nenhuma afirmação foi mantida no trabalho sem conferência no código-fonte ou na saída real de testes.

---

> Uma resposta gerada por IA não constitui evidência do projeto. As informações foram verificadas por nós no próprio software e nos artefatos do repositório original.
