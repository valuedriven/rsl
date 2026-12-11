# Proposta

## Why

Para usar o registro das execuções, o chamador precisa conhecer o dict
`{"bases": {BDn: {"base", "execucoes": [...]}}}`, que é a forma em memória do antigo registro
central. Cerca de dez módulos o indexam. A escolha da base a gravar, a alocação do
id e a busca da entrada estão espalhadas pelos chamadores, e o autoteste só consegue prová-las
com pastas temporárias e monkeypatch (`bases_a_gravar`, `grava_toml`).

## What Changes

- O registro das execuções passa a ser um módulo com uma interface pequena. Ele é obtido da
  `Busca`, lê pelo `Contexto` e grava pelo `Contexto` (change 12), e grava só as bases que
  mudaram.
- Os chamadores (importação, versionamento, expurgo, deduplicação, complemento, contagem do
  PRISMA, avaliação e conferência dos dados) deixam de indexar o dict.
- Saem `_grava_registro`, `bases_a_gravar` e `agrega_registro` como interface.

Sem mudança de comportamento observável: o formato do `execucoes.toml`, as mensagens e os
códigos de saída ficam como estão.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

(nenhuma; `skip_specs: true`)

## Fora de escopo

- A seleção das execuções que as análises leem (change 14).
- O esquema e as conferências do `execucoes.toml`.

## Impact

`busca/registro.py`, `busca/execucao.py`, `busca/deduplicacao.py`, `busca/complemento.py`,
`busca/recuperacao.py`, `auditoria_corpus/contagem.py`, `avaliacao/estado.py`,
`avaliacao/etapa.py`, `dados.py` e os grupos do autoteste `busca`, `dados` e `corpus`.
Pré-condição: a change 12 arquivada.
