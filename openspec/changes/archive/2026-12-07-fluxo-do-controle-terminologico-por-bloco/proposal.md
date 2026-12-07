# Proposta

## Why

O `termos buscar --gravar` corre com proposta de padronização e com dessincronia pendentes,
e o Bloco 1 não tem comando que o resolva isoladamente antes do Bloco 3. O registro esconde
`aceite_ReT` até haver decisão, e `termo_recomendado` guarda a forma do instrumento (plural,
maiúscula), contra a prioridade do quadro pela forma base em caixa baixa.

## What Changes

- Novo `termos padronizar [--gravar]`: aplica ao quadro só o Bloco 1 automatizável.
- Trava do `termos buscar --gravar` por subbloco: consistência estrutural (1.1) e dessincronia
  (2) travam tudo; célula pendente (1.2), singular/plural (1.3) e caixa/hífen (1.4) pulam só os
  termos delas. **BREAKING**
- Listagem com o Bloco 1 dividido em subblocos 1.1 a 1.4.
- Recusa da padronização pelo ReT, por termo, no registro, com motivo.
- O controle terminológico deixa de usar o arquivo de flexões: todo plural é apontado, inclusive
  o de forma base indecidível (com os candidatos); o arquivo serve só às expressões por base.
- Listagem: bloco vazio diz "sem ocorrências"; ocorrência do Bloco 1 nomeia o comando que a
  corrige.
- Registro: `aceite_ReT` sempre escrito, por último (`""` sem decisão); `termo_recomendado`
  antes de `recomendacao`, na forma base e em caixa baixa.

Fora de escopo: aplicar hífen e forma igual entre idiomas (decisão do ReT); incluir versão em
célula pendente; adoção e ações do Bloco 3; inverter as exceções `educational practices` e
`teaching methods` (decisão do ReT sobre o quadro).

## Capabilities

### New Capabilities

### Modified Capabilities
- `validacao-terminologica`: trava, listagem, padronização aplicada e recusada, layout e domínio do registro, termo recomendado.
- `interface-de-comando`: subcomando canônico `termos padronizar`.

## Impact

`src/rsl/termos/` (validacao, padronizacao, registro, quadro), `src/rsl/interface.py`,
autoteste de validação, skill `estabelecer-controle-terminologico`, `README.md`.
