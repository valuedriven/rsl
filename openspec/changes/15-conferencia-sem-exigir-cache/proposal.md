# Proposta

## Why

A conferência (`buscas validar`, `dados validar`, grupo `[dados]` do autoteste) reprova hoje
qualquer execução não vazia cuja exportação não esteja no cache de `[temporarios] execucoes` —
inclusive as ativas. A leitura das análises já baixa a cópia do Zotero quando o cache falta; a
exigência de cache na conferência faz o registro reprovar sem haver erro de registro: no
projeto, 15 execuções vencidas sem cache derrubam `dados validar` e o grupo `[dados]`.

## What Changes

- `problemas_registro` deixa de reprovar por exportação ausente do cache. `identificador` e
  `colecao_zotero` continuam obrigatórios para a execução não vazia: são a via de recuperação da
  leitura.
- A leitura já recupera a cópia: a análise tenta ler a versão ativa e, faltando o cache, baixa
  a cópia do Zotero automaticamente; sem acesso ao Zotero, sai com DADOS nomeando a execução e
  a obtenção. Nada muda na importação nem em `buscas obter`.
- O autoteste passa a provar a nova regra por construção: a conferência não reprova por cache
  ausente, e a leitura recupera — ou sai DADOS quando o Zotero não responde (controle).

## Capabilities

### New Capabilities

- Nenhuma.

### Modified Capabilities

- `registro-das-execucoes`: a conferência não exige o cache da exportação; a leitura recupera a
  cópia do Zotero e, sem acesso, sai DADOS com a obtenção.

## Fora de escopo

- A importação e `buscas obter`, que continuam gravando o cache e conferindo a conta de
  `registros_lidos`.
- A leitura quando o cache existe.
- Qualquer acesso ao Zotero na conferência: `problemas_registro` continua função pura.

## Impact

`busca/registro.py` (`problemas_registro`), o grupo `[dados]` do autoteste e os casos de cache
vazio em `autoteste/busca.py` e `autoteste/dados.py`. Executada antes da change 12
(`12-escrita-no-contexto`), cuja linha de base reprova por esta causa; sequência por nomes:
15 → 12 → 13 → 14.
