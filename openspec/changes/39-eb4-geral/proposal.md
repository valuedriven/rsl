# Expressão geral e expressões complementares

## Why

O pesquisador amplia o escopo aos sistemas de organização do conhecimento do domínio
educacional. A conjunção das âncoras passa a compor o portfólio, e saem a expressão com
`(STR3 OR STR4)` e a de controle. O papel de cada expressão passa a ser declarado, e nenhum
requisito nem script fixa identificador de expressão.

## What Changes

- **BREAKING** Campo `classe` obrigatório em cada expressão, `geral` ou `complementar`,
  com exatamente uma geral. Os papéis deduzidos da composição deixam de existir: executada,
  controle, específicas e gerais.
- As complementares derivam-se localmente da exportação da geral; a execução direta é opcional
  e serve à fidelidade.
- A prova da composição passa a ser a contenção de cada complementar na geral.
- A sensibilidade mede a perda da restrição: a geral menos a união das complementares. A sua
  fração elegível orienta a escada de precisão.
- Os trechos de prosa localizam-se pela classe. Nenhum `EBn` em código, autoteste ou spec; o
  autoteste reprova o literal.
- Protocolo reescrito para o escopo ampliado.

## Fora de escopo

- Os valores dos parâmetros.
- QER1–QER4, facetas, strings e sementes.
- A reexecução das buscas e a migração do registro das execuções: são passos do pesquisador.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `leitura-do-protocolo`, `arquivos-do-protocolo`, `gramatica-do-protocolo`: classe declarada.
- `derivacao-das-expressoes`, `analise-da-sensibilidade`, `relatorio-de-indicadores`,
  `anatomia-da-perda`, `metadados-das-sementes`, `interface-de-comando`,
  `registro-das-execucoes`: papéis pela classe.
- As demais specs que citam `EBn`, só nos cenários: os deltas de limpeza entram no bloco 6.

## Impact

`src/rsl/dominio/`, `src/rsl/busca/`, `src/rsl/adaptadores/`, `src/rsl/sementes.py`,
`src/rsl/relatorio.py`, `src/rsl/avaliacao/registro.py`, `src/rsl/autoteste/`;
`docs/protocolo/*.toml`, `config.toml`, `README.md`, `docs/gestao/avaliacao.toml`,
`docs/execucao/buscas/*/estrategia.toml`; `docs/relato/protocolo.md` regenerado.
