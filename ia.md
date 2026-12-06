# Uso de Inteligência Artificial

> Registro obrigatório exigido pela seção 9 do enunciado do trabalho (CSI412).
> Última atualização: 06/12/2026.

## Ferramenta utilizada

- **Gemini 4 Neon** — assistente de IA generativa usado para analisar o projeto, entender como funciona a ferramenta Healthchecks e traduzir algumas funcionalidades do projeto escolhido (06/12/2026).

## Objetivo

- Compreender o enunciado do trabalho (leitura do PDF).
- Analisar o projeto escolhido com apoio da IA **Gemini 4 Neon**, entender como funciona a ferramenta Healthchecks e traduzir algumas de suas funcionalidades e documentação técnica.
- Investigar o software Healthchecks e organizar os achados com evidências.

## Resultados utilizados

- Análise geral do projeto, compreensão do funcionamento da ferramenta Healthchecks e tradução de funcionalidades do projeto escolhido (via **Gemini 4 Neon**).
- Avaliação da adequação do Healthchecks aos critérios do enunciado.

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
