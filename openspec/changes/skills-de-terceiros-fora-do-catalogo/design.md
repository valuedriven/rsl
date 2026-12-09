# Design

## Context

O catálogo lê `.agents/skills/` inteira como conjunto de skills do projeto. O instalador de
skills externas grava cada uma em `.agents/skills/<nome>/` e registra a origem em
`skills-lock.json` (chave `skills`, uma entrada por nome de pasta).

## Goals / Non-Goals

**Goals:** separar, sem lista mantida à mão, as skills de terceiros das do catálogo.

**Non-Goals:** validar a origem ou o hash do lock; mexer no instalador.

## Decisions

- **Critério = chaves de `skills` no `skills-lock.json`.** O arquivo já existe e é mantido
  pelo instalador: instalar ou remover uma skill externa atualiza o critério por construção.
  Alternativas descartadas: chave de lista no `config.toml` (lista paralela, que diverge da
  instalação seguinte) e mover as skills para outra pasta (o instalador grava em
  `.agents/skills/`).
- **`Entradas` ganha o conjunto de terceiros**, lido em `carrega`; `skills` passa a conter só
  as do catálogo. As conferências e o índice ficam como estão, sobre `skills`.
- **Regra nova `skill_terceiros`** para o passo que cita skill de terceiros, separada de
  `skill_existe`, com mensagem própria e caso de autoteste que a desliga.
- **Lock ilegível** (JSON inválido ou `skills` que não é tabela) é `DadosInvalidos`, com o nome
  do arquivo: tratar como ausente faria as quatro skills reaparecerem como órfãs, sem dizer
  por quê. Entrada do lock sem pasta correspondente é ignorada.

## Risks / Trade-offs

- Uma skill do próprio projeto instalada pelo instalador sairia do catálogo. Hoje nenhuma das
  skills do projeto tem entrada no lock; o relato da conferência mostra quantas ficaram fora.
