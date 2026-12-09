# Proposta

## Why

Termo cuja consulta só devolveu sugestões, sem recomendação, não tem o que aceitar, e hoje é
cobrado: conta como sem aceite e é relatado em "Termos sinônimos ou relacionados" até receber
`true`, que adota a sugestão. Exemplo: `contexto educacional` (FCT4 pt), com a sugestão
recusada (`false`), continuava relatado. Decisão do pesquisador (2026-12-09): sugestão não
exige aceite.

## What Changes

- Termo só com sugestões não é pendência de aceite: sai de "sem aceite", não impede a
  validação completa e sai dos aceites a dar da listagem.
- Termo só com sugestões não gera relato de classificação, qualquer que seja o aceite.
- O aceite fica opcional: `true` continua adotando a sugestão mais próxima; `false` e
  ausente mantêm o termo. Nada se deriva nem se adota sem o `true` do ReT.

## Fora de escopo

- Termo com recomendação (`descritor`, `sinônimo`): regra inalterada.
- Termo "sem sugestões": aceite derivado, inalterado.
- A reprovação estrita de "Descritores correspondentes".
- A change `decomposicao-do-protocolo`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `validacao-terminologica`: linha esperada e validação completa, similaridade, listagem.
- `leitura-do-protocolo`: relato da linha em `--conferir`.

## Impact

`termos/decisao.py`, `coerencia.py` (relatos), `termos/validacao.py` (listagem) e autoteste.
