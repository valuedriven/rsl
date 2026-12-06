# Proposta

## Why

`recuperacao medir` só mede a recuperação das sementes na executada (EB4); a da sonda (EB5)
não tem medição, embora a sonda sustente a sensibilidade e a lacuna. Além disso, o comando lê
toda execução ativa da expressão, sem garantir que a medida seja a da execução mais recente
de cada base, nem dizer de quando é cada execução lida.

## What Changes

- `recuperacao medir` mede também a recuperação das sementes sobre a sonda, relatada à parte
  e **informativa**: a da executada continua sendo a única que decide a passagem.
- Por base e expressão, só a execução mais recente (as partes com a maior data e hora) entra
  na medição; a anterior ainda ativa fica de fora, relatada com o motivo.
- O relato das execuções lidas traz a data e hora de cada uma.

Fora de escopo: `busca indicadores`, `projeto avaliar`, `expressoes derivar`,
`fidelidade medir` e `sensibilidade medir` (seleção de execuções inalterada); conferência
de texto vigente na recuperação; mudança do limiar ou da regra de casamento.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `derivacao-das-expressoes`: o corpus da recuperação ganha a medição informativa da sonda;
  a seleção pela execução mais recente e a data e hora no relato das execuções lidas.

## Impact

`src/rsl/busca/recuperacao.py`, `src/rsl/busca/registro.py` (seleção da execução mais
recente), autoteste da busca, skill `avaliar-busca` e `docs/procedimentos.md`.
