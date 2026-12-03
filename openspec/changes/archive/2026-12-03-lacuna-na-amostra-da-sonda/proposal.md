# Proposta

## Why

A decisão de 2026-12-03 manteve a EB4 como corpus e passou a medir, na amostra da diferença
EB5 − EB4, os sistemas de organização do conhecimento educacionais que não representam
práticas nem fatores situacionais. O arquivo da amostra só aceita `elegivel` e `nota`. Uma
pergunta única de sim ou não daria só uma proporção; o juízo por faceta permite a mesma
proporção e também o perfil da perda (que facetas o registro trata), sem nova classificação.

## What Changes

- Tabela `facetas` em cada `[[amostra]]` e `[[fora_da_amostra]]` de
  `analise/sensibilidade_{base}.toml`: uma chave por faceta do protocolo, com valor booleano,
  dado pelo juízo humano sobre o registro; preservada na regravação.
- Chave fora das facetas do protocolo ou valor não booleano recusados com DADOS.
- `elegivel = "sim"` com facetas que não satisfazem a composição da expressão executada
  recusado com DADOS.
- Arquivo antigo sem a tabela é lido como não classificado e regravado com `facetas = {}`.
- `conferencia sensibilidade` e o relatório de indicadores exibem a lacuna (âncoras presentes,
  nenhuma faceta não âncora) e o perfil por faceta, com numerador e denominador, sem limiar.

## Fora de escopo

- `conferencia simular` não exige a tabela.
- O dossiê (`projeto avaliar`) e o panorama não ganham métrica nova.
- A classificação da amostra é do pesquisador.

## Capabilities

### New Capabilities

### Modified Capabilities
- `analise-da-sensibilidade`: a amostra ganha a classificação por faceta, com domínio, coerência com `elegivel` e preservação.
- `relatorio-de-indicadores`: novo indicador da lacuna de representação e do perfil por faceta na amostra.

## Impact

`src/rsl/busca/sensibilidade.py`, `src/rsl/busca/indicadores.py`, autoteste da sensibilidade e
dos indicadores, skill `avaliar-busca` (uma frase), protocolo (nota da EB5) e arquivos atuais
em `analise/` (regravados com `facetas = {}` na próxima execução).
