# 05 — A Evolução Proposta

> Proposta fundamentada na investigação do **Healthchecks v5.0.3** (`hc/`).

---

## 6.1 Proposta: Silenciamento Temporário Programado (*Scheduled Mute*)

- **Problema:**
  Atualmente, o Healthchecks oferece apenas pausa **manual e por tempo indeterminado** (`status = "paused"`), acionada pelos endpoints `pause` e `resume`. Quando uma equipe realiza uma manutenção planejada (ex.: reinicialização de servidor ou migração de banco), o operador precisa pausar os checks manualmente e lembrar de retomá-los depois. Se esquecer de chamar `resume`, o check permanece `paused` indefinidamente — criando exatamente o risco de falha silenciosa que o sistema deveria evitar.
- **Usuário afetado:**
  - **Engenheiros DevOps / SRE** (Persona Rafael) que executam janelas de manutenção e deploys automatizados.
  - **Desenvolvedores *self-hosters*** (Persona Ana) que reiniciam VPS ou atualizam serviços periodicamente.
- **Evidência encontrada no código:**
  - Em `hc/api/models.py` (linhas 192–223), a classe `Check` não possui nenhum campo de expiração de pausa ou janela de silenciamento.
  - Em `hc/api/views.py` (linhas 564–605) e `hc/front/views.py` (linhas 834–880), as operações `pause` e `resume` são estritamente manuais e binárias.
- **Solução proposta:**
  Adicionar o conceito de **silenciamento temporário até uma data/hora (`muted_until`)** ao modelo `Check`. Durante o período em que `muted_until` for maior que o instante atual (`now()`), o check continua recebendo pings normalmente, mas eventuais alertas de falha (`down`) não disparam notificações externas. Assim que o prazo `muted_until` expira, a proteção é encerrada automaticamente sem intervenção humana.
- **Benefício esperado:**
  - Elimina falsos positivos durante manutenções planejadas.
  - Reduz a zero o risco de um check ficar esquecido em estado pausado após o fim da manutenção.
  - Permite automação direta em pipelines de CI/CD (ex.: silenciar por 30 minutos antes de um deploy).
- **Prioridade:** **Alta** — resolve uma limitação operacional frequente com baixo acoplamento e sem alterar a semântica atual de `pause`/`resume`.

---

## 6.2 MVP (Produto Mínimo Viável)

- **O que será desenvolvido no MVP:**
  1. Novo campo opcional `muted_until = models.DateTimeField(null=True, blank=True)` no modelo `Check` (`hc/api/models.py`).
  2. Método `Check.is_muted(now=...)` para verificar se o silenciamento está ativo.
  3. Supressão de envio de notificações no fluxo de alerta (`Flip.select_channels()` em `hc/api/models.py`) quando o check estiver silenciado no momento do processamento.
  4. Exposição de `muted_until` na serialização da API (`Check.to_dict()`) e suporte na API para definir/remover `muted_until` em um check.
  5. Suíte de testes automatizados cobrindo silenciamento ativo, expiração automática e resposta da API.
- **Qual valor será entregue:**
  Operadores e scripts de automação já conseguem programar uma janela de silenciamento segura com retorno automático garantido.
- **O que ficará fora do MVP:**
  - Janelas de manutenção **recorrentes** (ex.: "toda madrugada de domingo").
  - Interface visual completa de calendário/seletor no dashboard HTML (`hc/front/`).
  - Registro de evento dedicado no histórico visual para entrada/saída de *mute*.
- **Justificativa das escolhas:**
  Segue diretamente a filosofia do projeto documentada no `CONTRIBUTING.md`: *"Prefer simplicity over cleverness"*. Um único campo `DateTimeField` resolve o caso de uso principal sem introduzir um agendador complexo de recorrências.

---

## 6.3 Análise de Impacto

| Componente / Camada | Arquivo / Módulo Afetado | Impacto Esperado |
|---|---|---|
| **Modelo de Dados** | `hc/api/models.py` (`Check`, `CheckDict`, `Flip`) | Inclusão de `muted_until`, método `is_muted()`, atualização de `to_dict()` e checagem em `Flip.select_channels()`. |
| **Banco de Dados** | `hc/api/migrations/` | Nova migração adicionando coluna anulável `muted_until` (`datetime`) na tabela `api_check` (sem *downtime*, retrocompatível). |
| **API REST** | `hc/api/views.py`, `hc/api/schemas.py` | Aceitar/validar `muted_until` (ISO-8601 ou `null`) na criação/atualização de checks. |
| **Worker de Alertas** | `hc/api/management/commands/sendalerts.py` | Ao chamar `flip.select_channels()`, canais retornam vazios enquanto `check.is_muted()` for verdadeiro, evitando notificações indevidas. |
| **Interface Web (pós-MVP)** | `hc/front/views.py`, `hc/front/forms.py`, templates | Adição futura de botão/modal "Silenciar por X horas" na página do check. |
| **Testes** | `hc/api/tests/` | Novos casos de teste unitários e de integração validando supressão e expiração automática. |
| **Documentação** | Docs da API (`hc/api/`), `CHANGELOG.md` | Documentar o novo campo `muted_until` no payload JSON da API v3. |
