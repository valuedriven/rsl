# Proposta

## Why

O protocolo de busca é um Markdown lido por tabelas, títulos e cabeçalhos: a forma do
documento é contrato do leitor, e cada entidade (questão, quadro, expressões, critérios,
fontes) fica misturada num só arquivo. O registro das execuções em JSON escapa as aspas das
consultas, justamente a parte que se audita. A conferência de caminho literal não pega
caminho com marcador nem caminho antigo.

## What Changes

- **BREAKING** `[protocolo] busca` se decompõe em TOMLs por entidade: `questoes`,
  `controle_terminologico` (só o quadro e os instrumentos terminológicos), `expressoes_busca`,
  `criterios_elegibilidade`, `niveis_revocacao`, `fontes_informacao`, `procedimentos` e
  `instrumentos_ferramentas`. `[protocolo] busca` reprova nomeando as chaves novas.
- **BREAKING** O arquivo de decisões sobre termos passa a `termos.toml`, na mesma chave
  `[protocolo] termos`.
- `protocolo gerar` grava o protocolo de busca legível, em `[relato] protocolo` (`docs/`);
  `documentos validar` reprova o gerado defasado.
- **BREAKING** O registro das execuções passa a TOML (`registro_coleta.toml`), mesmo conteúdo.
- A conferência de caminho literal reprova caminho com marcador (`<base>`, `{base}`) e caminho
  de chave que já não existe.

## Capabilities

### New Capabilities

- `arquivos-do-protocolo`, `protocolo-legivel`.

### Modified Capabilities

- `leitura-do-protocolo`, `gramatica-do-protocolo`, `organizacao-por-entidades`,
  `registro-das-execucoes`; e os requisitos que citam forma Markdown do protocolo (lista no
  design).

## Fora de escopo

- `analise.md`, `geral.md` e o guia continuam em Markdown.
- Reorganizar `src/rsl`; `snapshots_prisma.toml`; extração, busca retrospectiva e
  `mapeamento_zotero.toml` (change `extracao-e-busca-retrospectiva`).
