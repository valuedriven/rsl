# Proposal

## Why

O protocolo está em três partes que não se leem juntas: informações gerais, protocolo de busca
(gerado em `[relato] protocolo`) e análise. O pesquisador quer um só documento legível, com
tudo o que pertencia ao protocolo, e a forma do documento (ordem, títulos, cabeçalho do
modelo RS Banyan) está presa no código.

## What Changes

- `protocolo gerar` passa a montar o protocolo consolidado — `[protocolo] geral`, os oito
  arquivos do protocolo de busca e `[protocolo] analise` — em `[relato] protocolo`, que passa
  a apontar `docs/relato/protocolo.md`; `protocolo_busca.md` deixa de existir.
- A forma do documento vem de um modelo editável, `[gestao] modelo_protocolo`: texto fixo e um
  marcador por seção. Seção declarada ausente do modelo, repetida ou marcador desconhecido
  reprovam.
- `projeto mostrar --gramatica` lista os marcadores do modelo.
- No documento gerado, a citação de chave cujo conteúdo está no documento
  (`` `[protocolo] criterios` ``) vira o título da seção ("Critérios de elegibilidade"); a de
  conteúdo de fora fica como chave. As fontes continuam citando a chave.

Fora de escopo: incluir `sementes`, `glossario` e `termos` (decisão do pesquisador); modelo do
plano (change 33); escrever caminho configurado no documento; mudar a redação de qualquer
arquivo.

## Capabilities

### New Capabilities

### Modified Capabilities
- `protocolo-legivel`: documento consolidado, montado pelo modelo, com remissões resolvidas.
- `gramatica-do-protocolo`: marcadores do modelo no contrato.

## Impact

`src/rsl/protocolo_legivel.py`, `src/rsl/dominio/__init__.py` (`SECOES_LEGIVEIS`),
`src/rsl/config.py`, `src/rsl/contexto.py`, `src/rsl/relatorio.py` (gramática),
`config.toml`, `docs/gestao/modelo_protocolo.md` (novo), `docs/relato/`, autoteste
(`protocolo-legivel`, `gramatica`), README, `guia/fluxo.md`. Depende da change 31.
