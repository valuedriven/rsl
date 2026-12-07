# Proposta

## Why

O `termos buscar --gravar` corre com proposta de padronização e com dessincronia pendentes,
e o Bloco 1 não tem comando que o resolva isoladamente antes do Bloco 3. O registro esconde
`aceite_ReT` até haver decisão, e `termo_recomendado` guarda a forma do instrumento (plural,
maiúscula), contra a prioridade do quadro pela forma base em caixa baixa.

## What Changes

- Novo `termos padronizar [--gravar]`: aplica ao quadro só o Bloco 1 automatizável.
- Trava do `termos buscar --gravar`: toda ocorrência dos Blocos 1 e 2. **BREAKING**
- Recusa da padronização pelo ReT, por termo, no registro, com motivo.
- Exceção de flexão invertida apontada no Bloco 1, e não mais proposta como forma base.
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
