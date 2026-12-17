# Proposal

## Why

Hoje o quadro terminológico só soma termos: não há como declarar um termo que a busca deve
excluir. A exclusão fica implícita, a cargo da triagem, e não aparece nas expressões nem no
procedimento de cada base.

## What Changes

- O controle terminológico ganha a seção única `[excluidos]`, com listas `pt`, `en` e `es`.
- Os termos excluídos recebem flexão de plural; em `termos.toml` têm só a tabela de contagem,
  sem consulta a tesauro nem padronização.
- A STR de exclusão (`STRX`) é gerada no arquivo de expressões e entra como `AND NOT (STRX)` em
  todas as expressões (EB1–EB5).
- O adaptador declara a forma de negação da base (`AND NOT`, `NOT` ou prefixo `-`), com
  situação oficial, medida ou não verificada.
- Havendo termo excluído, `buscas gerar` monta a consulta com a negação da base e reprova a
  base cuja negação não esteja verificada. Com a seção vazia, nada muda.
- A derivação e a simulação locais (EB1–EB3, recuperação e anatomia da perda das sementes)
  aplicam a exclusão, e a semente perdida por ela é atribuída à exclusão.

Fora de escopo: escolher os termos excluídos; sondar a negação no ERIC, na WoS e na Brapci;
exclusão por faceta; mudar limiares e a regra de sensibilidade.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities
- `gestao-dos-termos`: seção de termos excluídos e o tratamento que eles recebem.
- `validacao-terminologica`: excluídos fora da consulta e da padronização.
- `geracao-das-strings`: STR de exclusão e `AND NOT` nas expressões.
- `adaptador-de-base`: capacidade de negação.
- `geracao-dos-procedimentos`: consulta com negação; reprovação sem negação verificada.
- `derivacao-das-expressoes`: exclusão na avaliação local.
- `anatomia-da-perda`: perda atribuída à exclusão.

## Impact

Domínio e leitura do protocolo, `termos validar`, geração, adaptadores, busca local,
autoteste, gramática, guia `fluxo` e as skills `estabelecer-controle-terminologico`,
`elaborar-expressoes-de-busca` e `adaptar-base`.
