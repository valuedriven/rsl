# Proposta

## Why

A vigência das execuções segue três regras: três análises reprovam a defasada, a anatomia a
pula, as demais a ignoram. Nenhuma análise confere se a STR
ainda é a gerada do quadro, como a importação confere: editado o quadro, mede-se sobre a
estratégia antiga.

## What Changes

- **Regra única (decisão do pesquisador, 2026-12-11).** Todo comando que consome execuções
  registradas reprova se a cadeia está defasada: STR fora do quadro, procedimento fora da
  geração ou execução fora do texto vigente (`indicadores` e `corpus`, lista na spec).
- **Efeito cascata.** Alterar o quadro torna obsoleta, por cálculo, toda etapa posterior.
- `indicadores gerar` mantém a marca `defasado` e passa a sair com REPROVADO.
- A regra fica numa só leitura das execuções, no registro.

## Capabilities

### New Capabilities
- `vigencia-das-execucoes`: cadeia quadro → STR → procedimento → execução conferida por todo
  comando que consome execuções.

### Modified Capabilities
- `relatorio-de-indicadores`: a execução defasada também faz o comando reprovar.

## Fora de escopo

- O panorama e o dossiê relatam sem recusar, como hoje. A manutenção do registro (`buscas
  importar`, `versionar`, `expurgar`, `obter`) continua possível.
- A triagem e a extração (etapas humanas).

## Impact

`busca/*`, `auditoria_corpus/contagem.py`, `avaliacao/registro.py` e os grupos `busca`,
`indicadores`, `corpus` e `avaliacao`. Pré-condição: change 13 arquivada.
