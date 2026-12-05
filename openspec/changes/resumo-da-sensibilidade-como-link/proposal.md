# Proposal

## Why

O `resumo` inline em `analise/sensibilidade_<base>.toml` duplica o conteúdo que já está em
`tmp/leitura_sensibilidade_<base>.md`, infla o arquivo versionado e obriga o pesquisador a
apagá-lo ao classificar, com um gancho de pre-commit para cobrar isso.

## What Changes

- **BREAKING** — o `resumo` de `[[amostra]]` vira link para
  `tmp/leitura_sensibilidade_<base>.md`, gerado na mesma execução e na mesma ordem do TOML; o
  texto deixa de ser versionado.
- O `resumo` permanece na entrada depois de classificada; some a instrução de apagá-lo.
- Removem-se `dados conferir --indice`, a recusa de `resumo` na leitura e nos indicadores, o
  gancho `.githooks/pre-commit` e o caso de autoteste correspondente.
- `[[fora_da_amostra]]` continua sem `resumo`; a regravação escreve o link na amostra.
- Atualizam-se README, skill `avaliar-busca`, comentários do `config.toml` e a spec.

Fora de escopo: refatoração de diretórios; seleção da amostra, ordem de leitura, classificação
por faceta e demais saídas.

## Capabilities

### New Capabilities

### Modified Capabilities
- `analise-da-sensibilidade`: `resumo` como link para a visão de leitura em temporários;
  retirada da recusa de `resumo` e do versionamento que a cobrava.

## Impact

`src/rsl/busca/sensibilidade.py`, `src/rsl/dados.py`, `src/rsl/__main__.py`,
`src/rsl/autoteste/dados.py`, `README.md`, `.agents/skills/avaliar-busca/SKILL.md`,
`config.toml`, `analise/sensibilidade_*.toml` (regravados) e `.githooks/` (removido).
