# Tarefas

Grupo do autoteste: `PYTHONPATH=src python3 -m rsl projeto validar --autoteste --grupo sementes`.
Sem `design.md`: a regra já existe na pertinência das expressões (termo da faceta de exclusão
nega a pertinência); o ensaio passa a aplicá-la, sem decisão técnica nova.

## 1. Exclusão no ensaio

- [x] 1.1 `src/rsl/sementes.py`, `ensaio`: incluir a faceta de exclusão nos achados de cada
  semente (termos de `d["strings"][FACETA_EXCLUIDOS]["termos"]`, quando houver), mantendo-a fora
  das facetas do relato por semente e de `alinhadas`. Presença da exclusão perguntada a
  `exclusao_de` (ponto único). Pronto: o achado da STRX sai com as marcas T/P/R.
- [x] 1.2 `src/rsl/sementes.py`, `satisfaz` e `satisfaz_alguma`: parâmetro de exclusão; com ele,
  termo excluído no título nega a conta só pelo título, e termo excluído em qualquer campo nega a
  conta pelos três campos. `cobertura` (âncoras) chama sem exclusão.
- [x] 1.3 `src/rsl/sementes.py`, `relata`: linha `excluídos: termo (marcas)` na semente com
  achado; em `composicao`, cada contagem com a exclusão e, entre parênteses, a mesma sem ela; lista
  "a exclusão retira" com id, termo e campo; a lista da perda da restrição calculada sobre os
  conjuntos com exclusão, de modo que a semente excluída não apareça nela. Sem termo em
  `[excluidos]`, saída idêntica à atual. Atualizar a ressalva final e a docstring do módulo.
- [x] 1.4 `src/rsl/tabela_de_comandos.py`: a ajuda de `termos ensaiar` diz que as composições
  da geral e da restrição aplicam a exclusão.
- [x] 1.5 `src/rsl/autoteste/sementes.py`, `ensaio`: casos dos cenários de "Exclusão no ensaio"
  (termo excluído no resumo retira a semente da conta pelos três campos e não da só pelo título;
  a semente excluída não aparece na perda da restrição; sem `[excluidos]`, nenhuma linha sobre a
  exclusão; cobertura âncora a conta). Cada caso com a demonstração de que reprova sem a
  exclusão aplicada (§8). Pronto: grupo `sementes` aprovado.
- [x] 1.6 Conferir no projeto real: `PYTHONPATH=src python3 -m rsl termos ensaiar --copia`
  mostra a semente com `bloom's taxonomy` retirada da geral pelos três campos.
- [x] 1.7 Rodar o autoteste completo e commitar o bloco.
