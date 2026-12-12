# Proposta

## Why

O autoteste depende do estado da máquina e da pesquisa: lê o instantâneo das sementes em
`tmp/` (sem ele, sai com DADOS antes do primeiro caso), copia o cache real das execuções quando
existe (sem ele, o caso roda outro cenário em silêncio), usa o registro real das execuções e
grava metadados sob a pasta de temporários do projeto. A prova do código muda quando `tmp/`
some ou quando a pesquisa registra uma execução.

## What Changes

- Cada execução do autoteste usa uma pasta de temporários própria, fora do projeto; nenhum
  caso lê nem grava em `[temporarios]` ou `[saidas]` do projeto.
- Dados sintéticos gerados pelo autoteste, coerentes com o protocolo corrente:
  - coleção de sementes, gerada do arquivo de sementes;
  - registro das execuções por base e expressão, com cópias RIS e marcadores, recuperando
    parte das sementes sintéticas;
  - respostas de metadados da OpenAlex e do Crossref (200 e 404) para os DOIs sintéticos.
- Os casos que partiam do instantâneo, do cache ou do registro reais passam aos sintéticos;
  os auxiliares que copiavam dados reais saem.
- Casos novos provam a independência: com `tmp/` ausente e com o registro real alterado, o
  resultado não muda; e reprovam se a leitura de dado real voltar.

## Capabilities

### New Capabilities

### Modified Capabilities
- `interface-de-comando`: o autoteste roda sem os temporários e o registro de execuções do
  projeto, e sem fonte externa.

## Fora de escopo

- Cache local configurável (change 17).
- O protocolo, os termos e as fontes dos procedimentos, que continuam o documento corrente.
- Leitura viva e `--copia` dos comandos.

## Impact

`src/rsl/autoteste/` (`__init__.py`, `busca.py`, `indicadores.py`, `avaliacao.py`,
`sementes.py`, `zotero.py`, `validacao.py`) e um módulo novo de dados sintéticos. Destrava a
change 14.
