# 06 — Implementação Experimental (MVP: `muted_until`)

> Intervenção prática referente à proposta documentada em [`../05-evolucao/README.md`](../05-evolucao/README.md).

---

## 1. O que foi implementado

Implementação experimental do **silenciamento temporário programado (`muted_until`)** no código-fonte local do Healthchecks (`rodar o projeto/healthchecks-original/healthchecks/`):

1. **Modelo de Dados (`hc/api/models.py`):**
   - Adição do campo `muted_until = models.DateTimeField(null=True, blank=True)` na classe `Check`.
   - Adição do método `Check.is_muted(self, *, at: datetime | None = None) -> bool`.
   - Inclusão de `"muted_until"` em `CheckDict` e `Check.to_dict()` (quando definido).
   - Supressão de notificações em `Flip.select_channels()`: retorna `[]` enquanto `self.owner.is_muted()` for `True`.
2. **Migração de Banco (`hc/api/migrations/0124_check_muted_until.py`):**
   - Gerada via `manage.py makemigrations api`, adicionando a coluna anulável `muted_until` ao modelo `Check`.
3. **API REST (`hc/api/urls.py` e `hc/api/views.py`):**
   - Novo endpoint `POST /api/v{1,2,3}/checks/<uuid:code>/mute` (`views.mute`), que recebe `{"minutes": <int >= 0>}`:
     - `minutes > 0`: define `muted_until = now() + timedelta(minutes=minutes)`.
     - `minutes == 0`: limpa `muted_until = None`.
     - Rejeita valores inválidos (negativos, booleanos, não inteiros) com HTTP `400` e valida propriedade do projeto (`403`).
4. **Testes Automatizados (`hc/api/tests/test_mute.py`):**
   - `test_it_sets_muted_until`: valida ativação via API e campo `muted_until` no JSON.
   - `test_it_clears_muted_until_with_zero`: valida limpeza imediata com `minutes = 0`.
   - `test_it_rejects_invalid_minutes`: valida rejeição de entradas inválidas (`400`).
   - `test_it_validates_ownership`: valida bloqueio de acesso a check de outro projeto (`403`).
   - `test_flip_suppresses_channels_while_muted`: valida que `Flip.select_channels()` suprime canais durante a janela.
   - `test_flip_resumes_channels_after_mute_expires`: valida que após o vencimento de `muted_until` os canais voltam a ser selecionados normalmente.

---

## 2. Como executar e testar

No diretório raiz do workspace, utilizando Python 3.12 com Django instalado:

```powershell
python "rodar o projeto\healthchecks-original\healthchecks\manage.py" test hc.api.tests.test_mute hc.api.tests.test_pause hc.api.tests.test_resume hc.api.tests.test_sendalerts
```

### Evidência de execução dos testes

Execução realizada em 02/12/2026:

```text
Creating test database for alias 'default'...
....................................
----------------------------------------------------------------------
Ran 36 tests in 0.592s

OK
Destroying test database for alias 'default'...
Found 36 test(s).
System check identified no issues (0 silenced).
```

---

## 3. Fluxo no GitHub (Branch, PR e Revisão)

Conforme a Seção 7 do enunciado (`csi412_tp.pdf`) e a política do Healthchecks documentada em `02-processo/README.md` (PRs desativados no upstream):

- **Fork da dupla:** https://github.com/sofialacorti-dev/healthchecks
- **Branch publicada:** `feat/scheduled-mute`
- **Pull Request:** https://github.com/sofialacorti-dev/healthchecks/pull/1
- **Checklist para entrega no GitHub:**
  - [x] Publicar os commits da intervenção no fork próprio da dupla no GitHub.
  - [x] Abrir Pull Request da branch `feat/scheduled-mute` para `master` com descrição das alterações e saída dos 36 testes.
  - [x] Registrar a revisão (*Code Review* / aprovação) feita pela segunda integrante da dupla (`@mariacrd1`) no PR #1 e realizar o *merge* em `master`.
