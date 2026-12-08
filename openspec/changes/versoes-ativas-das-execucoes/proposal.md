# Proposta

## Why

O registro guarda mais de uma execução da mesma base e expressão, e o `estado` era preenchido à
mão. Sem versão ativa definida, a análise lê execuções superadas: a deduplicação e a
sensibilidade misturam rodadas antigas, e as coleções antigas continuam ao lado das vigentes no
Zotero, sem marca nem expurgo.

## What Changes

- **BREAKING** Versão ativa por `(BDn, expressao)`: o grupo de execuções com o maior
  `data_hora`; as anteriores ficam `vencido`.
- O cálculo do registro é a autoridade; `estado` (`ativa`, `vencido`, `expurgada`) é
  materializado e conferido por `dados validar`.
- Todo leitor de análise usa só a versão ativa; o panorama conta só ativas.
- `execucoes importar` recalcula o par e move a coleção vencida para `obsoletas`.
- `execucoes versoes [--gravar]` mostra e grava a versão de cada par.
- `execucoes expurgar [--gravar]` apaga itens e coleções vencidas, preservando o item que
  também pertence a coleção fora do expurgo.

## Capabilities

### Modified Capabilities

- `registro-das-execucoes`
- `acesso-ao-zotero`
- `interface-de-comando`
- `controle-de-duplicatas`
- `panorama-do-projeto`

## Fora de escopo

Reexecutar buscas; alterar expressões; exigir a mesma data entre EB4 e EB5 ativas; apagar o
cache das execuções; esvaziar a lixeira do Zotero.
