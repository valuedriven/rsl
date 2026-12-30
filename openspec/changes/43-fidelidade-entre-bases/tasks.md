# Tarefas

Grupo do autoteste: `PYTHONPATH=src python3 -m rsl projeto validar --autoteste --grupo busca`.

## 1. Registro comum a duas bases na fidelidade

- [ ] 1.1 Caso novo em `src/rsl/autoteste/busca.py`, como função própria registrada na lista de
  grupos de `src/rsl/autoteste/__init__.py`, com a chave `busca`. Montar, com
  `com_piloto_de_fidelidade`, `_ris`, `_em_cache` e `com_registro`, duas bases com o mesmo registro
  (mesmo título e DOI) na geral e na execução direta de uma complementar. O título reúne termos de
  cada faceta exigida pelo vocabulário das duas bases (partir de `_registro_de_outra_base`).
  Medir com `mede_divergencia` nas DUAS bases: em cada uma, o derivado tem 1 registro e a
  divergência é 0. Medir as duas dispensa supor a ordem de leitura. Sem par de bases que componha,
  `g.nao_executa` com o motivo.
  Pronto: com o código ainda sem correção, o caso FALHA numa das bases; registrar a falha no
  relatório do bloco.
- [ ] 1.2 Em `mede_divergencia` (`src/rsl/busca/fidelidade.py`), selecionar os registros só pela base,
  sem olhar `duplicata_de`; a repetição dentro da base já se resolve porque os dois lados são
  conjuntos de `chave_dedup`. Comentar o porquê no ponto. Não tocar os demais usos de
  `duplicata_de`. Pronto: o grupo `busca` aprova, com o caso de 1.1 e com o que já existe, "não
  conta o registro da executada de outra base".
- [ ] 1.3 Rodar o autoteste completo, conferir que nenhum caso falha e commitar o bloco.

## Workflow follow-up

- Depois do merge, no repositório principal, onde está o cache das exportações:
  `indicadores gerar --copia`, para regravar o relatório em `tmp/`. A Scopus deve ficar dentro do
  limiar na EB2 e na EB3; a WoS e a BRAPCI não mudam; a ERIC segue acima.
