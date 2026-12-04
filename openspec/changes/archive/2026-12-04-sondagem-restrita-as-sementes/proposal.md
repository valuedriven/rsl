# Proposal

## Why

As sondagens de proximidade medem volume, não recall. Para escolher a distância entre as
âncoras falta saber quantas sementes cada uma recupera, e nenhuma consulta de sondagem
restringe o retorno às sementes: a restrição por DOI só existe no diagnóstico da perda.

Na avaliação da busca de 2026-12-04, o pesquisador decidiu tirar o nome "aderência" e
separar duas medidas que hoje se confundem: a conferência sobre a cópia do Zotero passa a ser
a **cobertura lexical (dry run)**, e a medida sobre as exportações das bases, a única que se
compara ao limiar, passa a ser a **recuperação das sementes**. E o dry run mostra hoje a composição da
executada (EB4), mas não a da sonda (EB5). Sem ela, não se vê quanto da perda das sementes
vem da exigência de STR3 OR STR4, antes de ampliar o vocabulário de FCT3 e FCT4.

## What Changes

- Nova transformação da consulta por referência, `sementes = true`: acrescenta, por `AND`,
  o grupo dos DOIs das sementes esperadas na base, com o modelo `[composicao] doi` da fonte.
- Consulta só com `sementes = true`, sem `texto` nem `expressao`: o grupo dos DOIs sozinho,
  controle que dá quantas sementes a base devolve pelo DOI.
- O roteiro lista as sementes incluídas e as esperadas sem DOI, que ficam fora.
- Recusas: base sem `[composicao] doi`; nenhuma semente esperada com DOI.
- **A aderência sai e se divide em duas medidas** na skill, nos scripts, no relatório, no
  protocolo e nas specs. O grupo `aderencia` vira `cobertura ensaiar` (dry run sobre o
  Zotero), `recuperacao medir` e `recuperacao diagnosticar` (sobre as exportações). O
  indicador `aderencia` vira `recuperacao_sementes`, e o parâmetro `limiar_aderencia` vira
  `limiar_recuperacao_sementes`. **BREAKING**: os nomes antigos saem com USO, e a chave
  antiga no protocolo, com PROTOCOLO_ILEGIVEL.
- **Dry run distinguido.** `cobertura ensaiar` traz a marca "cobertura lexical (dry run)" em
  toda linha da medida e na ajuda, e não se compara ao limiar. A recuperação das sementes
  (`recuperacao medir`) é a que se compara.
- **Composição da sonda no dry run.** O ensaio relata também a composição da sonda (EB5),
  lida do protocolo, ao lado da executada (EB4), com as sementes que só a sonda alcança.

**Fora de escopo:** identificar quais sementes voltaram (o retorno é contagem; a
identificação segue por exportação ou `recuperacao medir`); medir o agrupamento de DOIs por
`OR` (PD40); escolher a distância, que é decisão do pesquisador; sondagens novas no roteiro
das bases; reescrever `data/historico.md` e as changes arquivadas, que guardam o nome da
época; trocar a EB4 pela EB5 ou alterar o quadro terminológico de FCT3 e FCT4, que são
decisões do pesquisador fora desta change.

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- `sondagens-por-base`: consulta restrita às sementes e consulta só com as sementes.
- `metadados-das-sementes`: dry run marcado e composição da sonda no ensaio.
- `interface-de-comando`: grupo `cobertura`, nomes antigos recusados, ajuda do dry run.
- `gramatica-do-protocolo`, `leitura-do-protocolo`: `limiar_recuperacao_sementes`.
- `relatorio-de-indicadores`, `derivacao-das-expressoes`, `anatomia-da-perda`,
  `avaliacao-do-projeto`, `panorama-do-projeto`, `cascata-dos-artefatos`,
  `geracao-dos-procedimentos`: só o nome, exceto a remoção do requisito obsoleto do intervalo
  de confiança em `derivacao-das-expressoes`.

## Impact

`fonte.py`, `procedimentos.py`, `gramatica.py`, `busca/anatomia.py` (montagem compartilhada),
autoteste e skill `sondar-base`.

Renomeação: `__main__.py`, `busca/aderencia.py` (módulo renomeado), `busca/indicadores.py`,
`sementes.py`, `config.py`, `config.toml`, `gramatica.py`, `leitura.py`, `avaliacao/`,
autotestes (com `nomes_antigos.py`), `docs/protocolo_busca.md` (tabela de parâmetros e regra
de ajuste), `docs/procedimentos.md`, `docs/avaliacao.toml`, `docs/plano.md`, `README.md`,
`buscas/*/estrategia.toml` (fontes; os `procedimento.md` se regeneram), as skills que citam a
aderência e `AGENTS.md`.
