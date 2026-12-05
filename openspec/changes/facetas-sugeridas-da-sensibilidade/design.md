# Design

## Context

`conferencia sensibilidade` grava uma entrada de `[[amostra]]` por registro da perda, com
`facetas = {}` e `elegivel = ""`. A classificação por faceta é juízo do pesquisador e alimenta
a lacuna de representação; o protocolo exige avaliação humana por faceta. O casamento local
(`facetas_atingidas`, em `derivacao.py`) já reconhece facetas pela mesma composição que gera a
consulta, trecho a trecho (título, resumo, cada palavra-chave).

## Goals / Non-Goals

**Goals:** dar ponto de partida à classificação sem transformar sugestão em decisão; deixar o
arquivo editável, com uma faceta por linha e o ano antes do título.

**Non-Goals:** classificar no lugar do pesquisador; preencher `elegivel`; mudar a amostra, a
lacuna ou os limiares; criar heurística nova de reconhecimento de faceta.

## Decisions

**D1 — Reusar o casamento local.** A sugestão vem de `facetas_atingidas` sobre o registro da
perda, com `carrega_facetas(b, [sigla])`. É o mesmo reconhecimento que a derivação e a
simulação usam, é reprodutível e não introduz um segundo critério. Alternativa descartada:
análise semântica pelo agente — não é reprodutível e não vira comportamento do script.

**D2 — Só `true`; faceta ausente é não classificada.** Na amostra corrente da scopus, o
casamento local marca FCT1 e FCT2 (`true`) e FCT3 e FCT4 (`false`) em 51 de 51 entradas,
porque a sonda EB5 é definida por FCT1 E FCT2. Pré-preencher as quatro facetas faria a lacuna
sair 100% por construção e faria `conta_lacuna` contar a sugestão da máquina como
classificação humana. Gravando só as reconhecidas, a entrada continua incompleta e a lacuna
segue parcial até a revisão — exceto quando o casamento reconhece todas as facetas, caso em
que a entrada já nasce completa e conta; é uma aproximação a conferir. Alternativa
descartada: preencher todas e marcar revisão em campo novo — amplia o esquema do arquivo sem
necessidade.

**D3 — Chave pontuada, uma faceta por linha.** O TOML 1.0 não admite tabela inline em várias
linhas. `[amostra.facetas]` capturaria `nota` e `elegivel`, que viriam depois. `facetas.FCT1 =
true` cria a sub-tabela sem trocar o contexto, então `nota` e `elegivel` continuam na entrada e
a ordem de `CAMPOS` se mantém. Entrada sem faceta reconhecida continua `facetas = {}`.

**D4 — Sugestão só na entrada sem classificação.** Preenche-se quando `elegivel`, `facetas` e
`nota` estão vazios. `facetas` não vazia é preservada byte a byte, inclusive `false`; a
regravação não recalcula a sugestão sobre uma classificação existente.

**D5 — Ordem `doi`, `ano`, `titulo`.** O ano vem antes do título porque é o primeiro critério
de leitura e de recorte; `titulo` continua calculado e não editável.

## Risks / Trade-offs

- A sugestão reflete o vocabulário, não o conteúdo: um registro pode tratar de uma faceta com
  termo fora do vocabulário. Por isso ela não fecha a classificação e o cabeçalho do arquivo
  manda conferir.
- A sugestão fica congelada na primeira gravação: mudança posterior de vocabulário não a
  atualiza, porque a regravação preserva `facetas` não vazia. É o mesmo contrato da
  classificação já existente.
