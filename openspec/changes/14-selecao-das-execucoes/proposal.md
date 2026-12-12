# Proposta

## Why

A vigência das execuções segue três regras: três análises reprovam a defasada, a anatomia a
pula, as demais a ignoram. Nenhuma análise confere se a STR ainda é a gerada do quadro, como a
importação confere. Alteração no controle terminológico ou nas STRs torna obsoletas, por
cálculo, as etapas posteriores — e a defasagem não pode interromper o processamento: o comando
prossegue com as últimas informações disponíveis e registra o que está defasado.

## What Changes

- **Defasagem registrada, nunca interrupção (decisão do pesquisador, 2026-12-12).** Nenhum
  comando que consome execuções reprova por cadeia defasada — STR fora do quadro, procedimento
  fora da geração ou execução fora do texto vigente. Todo comando prossegue com as últimas
  informações disponíveis, registra no relato cada elo defasado com o comando que o corrige, e
  sai com OK (`indicadores` e `corpus`, lista na spec).
- **Leitura só do cache local.** O fluxo procura a execução no cache local; a baixa do Zotero
  é passo explícito do pesquisador (`buscas importar`/`buscas obter`); ausente, prossegue com
  as últimas informações e registra a defasagem, sem DADOS.
- `indicadores gerar` mantém a marca `defasado` e sai com OK.
- A regra fica numa só leitura das execuções, no registro (`Leitura`).
- A defasagem pode disparar regeneração automática ou manual (parametrizada) — mecanismo de
  change seguinte, fora de escopo aqui.

## Capabilities

### New Capabilities
- `vigencia-das-execucoes`: cadeia quadro → STR → procedimento → execução conferida por todo
  comando que consome execuções, registrando as defasagens sem interromper.

### Modified Capabilities
- `relatorio-de-indicadores`: a execução defasada marca `defasado` no relatório sem fazer o
  comando reprovar.

## Fora de escopo

- O panorama e o dossiê relatam sem recusar, como hoje. A manutenção do registro (`buscas
  importar`, `versionar`, `expurgar`, `obter`) continua possível.
- A triagem e a extração (etapas humanas).
- A regeneração automática ou manual parametrizada das etapas defasadas (change seguinte).

## Impact

`busca/*`, `auditoria_corpus/contagem.py`, `avaliacao/registro.py` e os grupos `busca`,
`indicadores`, `corpus` e `avaliacao`. Pré-condição: change 13 arquivada.
