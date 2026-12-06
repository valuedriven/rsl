# Proposta

## Why

A fonte do procedimento de busca (`estrategia.toml`) cita sementes pelo `id`, que muda
quando uma semente sai e as seguintes se renumeram. A observação passa então a outro estudo:
na ERIC, reprova; na WoS, a da antiga SE10 (Khoo) foi para a nova SE10 (Hernández-Carrasco)
sem aviso. Alterar o arquivo de sementes deve bastar, seguido de regenerar as buscas.

## What Changes

- **BREAKING** `[[sementes]]` do `estrategia.toml` identifica a semente por `doi`, não por
  `id`; `id` na tabela reprova.
- Na prosa da fonte, semente se cita por `{semente:DOI}`, trocado pelo `id` vigente na
  geração; `SEn` literal na prosa reprova.
- DOI citado que não está no arquivo de sementes, ou cuja semente não tem a base em `bases`,
  reprova nomeando o DOI.
- Depois de alterar sementes, `busca gerar --gravar` (sem base) regenera todas as bases;
  nenhum outro comando é preciso.
- Migração das fontes de ERIC, BRAPCI e WoS.

Fora de escopo: reescrever `data/historico.md` (cita o `id` vigente na data); a regra de
renumeração da skill; `sondagens.toml`, `adaptador.toml`, protocolo e registro das execuções
(não citam `id` de semente).

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `fonte-do-procedimento`: semente citada pelo DOI na tabela e na prosa da fonte.
