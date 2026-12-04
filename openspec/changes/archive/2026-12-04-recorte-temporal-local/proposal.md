# Proposta

## Why

Em 2026-12-03 o pesquisador decidiu que, na ERIC, a EB4 e a EB5 se executam sem filtro de data
e o recorte do CE1 e do CE2 se aplica localmente, pelo ano do registro exportado
(`data/historico.md`, "Recorte temporal da ERIC aplicado localmente"): a página não oferece o
intervalo a partir de 2017 (BD3/sd27-2026-12-03), e o filtro na consulta não equivale ao da
página. As ferramentas não sustentam esse meio: o destino de critério não tem forma local,
`busca derivar` trata registro fora do intervalo como divergência a investigar, e as
conferências e os indicadores leem as exportações sem recorte, o que poria registros
anteriores a 2017 na perda da sonda, na aderência e na fidelidade da ERIC (PD47).

## What Changes

- Novo destino de critério `local`: o recorte se aplica pelo ano do registro exportado. Só
  critério da dimensão do recorte temporal (`[conferencia] dimensao_recorte`) o aceita; nos
  demais, a leitura da base reprova. O procedimento gerado o apresenta como aplicado
  localmente, pelo ano do registro exportado.
- Na base que declara o recorte local, todo leitor de exportação da base retira os registros
  com ano fora do intervalo do protocolo antes do uso: derivação e contagens, aderência,
  fidelidade (execução direta e conjunto derivado), sensibilidade, simulação, anatomia e
  indicadores. Registro sem ano legível segue a regra geral: mantido e marcado.
- `busca derivar` relata, por base, os registros retirados pelo recorte local separados da
  linha de conferência do recorte, que continua esperando zero nas bases com filtro na busca.
- A fonte da ERIC passa a declarar CE1 e CE2 com `destino = "local"` e a instrução de executar
  sem filtro de data; o procedimento se regenera.
- O retorno declarado na importação continua sendo o da base, sem recorte, conferido contra o
  arquivo inteiro.
- `busca importar` ganha `--sem-filtro`, para registrar a execução que não aplica filtro
  nenhum: a opção grava `filtros` vazio e é exclusiva de `--filtro`. O manifesto declara
  `sem_filtro = true` na entrada. `dados conferir` aceita `filtros` vazio como declaração de
  execução sem filtro.

## Fora de escopo

- Não muda o recorte das demais bases, que continuam com filtro na consulta ou na página.
- Não muda o CE1, o CE2 nem as expressões.
- Não acrescenta recorte local a outros critérios (idioma, tipo documental).

## Capabilities

### New Capabilities

### Modified Capabilities
- `fonte-do-procedimento`: `destino` aceita `local`, restrito ao critério de intervalo temporal
  (a lista do requisito passa a nomear também `ancora`, que o leitor já aceita).
- `derivacao-das-expressoes`: os leitores das exportações aplicam o recorte local da base que
  o declara, e a derivação o relata à parte da conferência do recorte.
- `registro-das-execucoes`: a importação aceita `--sem-filtro` e grava `filtros` vazio, que
  `dados conferir` aceita como declaração de execução sem filtro.
- `interface-de-comando`: `busca importar` aceita `--sem-filtro`, exclusiva de `--filtro`.

## Impact

`src/rsl/gramatica.py` (domínio e texto do destino), leitura da fonte da base
(`src/rsl/fonte.py`), `src/rsl/busca/registro.py` (`coleta`, `aplica_recorte`),
`src/rsl/busca/sensibilidade.py` (`registros_da_expressao`), `src/rsl/busca/execucao.py`
(`--sem-filtro`), `src/rsl/dados.py` e `src/rsl/__main__.py`, autoteste;
`buscas/eric/estrategia.toml` e o procedimento regenerado; skills `adaptar-base` e
`executar-busca` (uma frase cada). Toca os mesmos leitores que a change arquivada
`conferencias-recusam-execucao-defasada`, cuja guarda da defasagem se preserva.
