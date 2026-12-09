# Proposta

## Why

O protocolo de busca é um Markdown lido por tabelas, títulos e cabeçalhos: a forma do
documento é contrato do leitor, e cada entidade (questão, quadro, expressões, critérios,
fontes) fica misturada num só arquivo.

## What Changes

- **BREAKING** `[protocolo] busca` se decompõe em TOMLs por entidade: `questoes`,
  `controle_terminologico` (só o quadro e os instrumentos terminológicos), `expressoes_busca`,
  `criterios_elegibilidade`, `niveis_revocacao`, `fontes_informacao`, `procedimentos` e
  `instrumentos_ferramentas`. `[protocolo] busca` reprova nomeando as chaves novas.
- **BREAKING** O arquivo de decisões sobre termos passa a `termos.toml`, na mesma chave
  `[protocolo] termos`.
- `protocolo gerar` grava o protocolo de busca legível, em `[relato] protocolo` (`docs/`);
  `documentos validar` reprova o gerado defasado.

## Capabilities

### New Capabilities

- `arquivos-do-protocolo`, `protocolo-legivel`.

### Modified Capabilities

- `leitura-do-protocolo`, `gramatica-do-protocolo`, `organizacao-por-entidades`; e os requisitos que citam forma Markdown do protocolo (lista no
  design).

## Fora de escopo

- `analise.md`, `geral.md` e o guia continuam em Markdown.
- O registro das execuções em TOML (change `registro-das-execucoes-em-toml`) e a conferência
  de caminho literal por pasta (change `caminho-literal-por-pasta`), separados desta.
- Reorganizar `src/rsl`; `snapshots_prisma.toml`; extração, busca retrospectiva e
  `mapeamento_zotero.toml` (change `extracao-e-busca-retrospectiva`).
