# Proposta

## Why

Os artefatos estão agrupados por natureza técnica, não pela entidade da revisão, e caminhos
literais se repetem em código, skills, documentos, specs e no `avaliacao.toml`. A gestão de
termos (`gestao-unificada-dos-termos`, absorvida aqui) criaria arquivos já no lugar errado.

## What Changes

- **BREAKING** Artefatos em `protocolo/`, `gestao/` e `execucao/`; `config.toml` por entidade
  (`[protocolo]`, `[gestao]`, `[execucao]`, `[temporarios]`); `[documentos]`, `[dados]` e
  `[analise]` reprovam, nomeando a chave nova.
- **BREAKING** O plano se divide em um arquivo por seção (`[gestao.plano]`).
- Pasta de entidade fechada: todo arquivo nela é alvo de uma chave.
- O caminho só se escreve no `config.toml`; conferência reprova caminho configurado escrito
  noutro arquivo versionado; componente de artefato do grafo se declara por chave.
- Absorve integralmente `gestao-unificada-dos-termos`, com os arquivos em
  `[protocolo] termos` e `[execucao] consultas`.

## Capabilities

### New Capabilities

- `organizacao-por-entidades`, `gestao-dos-termos`.

### Modified Capabilities

- `interface-de-comando`, `cascata-dos-artefatos`, `flexao-dos-termos`,
  `validacao-terminologica`, `adaptador-de-base`, `gramatica-do-protocolo`; e os requisitos
  que citam caminho literal (lista no design).

## Fora de escopo

- Decompor o protocolo em TOMLs por entidade, `registro_coleta.md`, `mapeamento_zotero.toml`,
  `snapshots_prisma.toml` e `snowballing/`: change própria.
- Reorganizar `src/rsl` (`dominio/`, `adaptadores/`, `integracoes/`): change própria.
- Reescrever entradas antigas do registro de decisões; `.agents/skills/`.
