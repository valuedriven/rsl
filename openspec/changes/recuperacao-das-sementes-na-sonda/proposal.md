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
- `catalogo gerar` deixa de exigir a declaração `totalizando ...` no topo do guia; a
  contagem de passos é calculada da estrutura lida.
- `catalogo gerar` deixa de exigir skill, script, subpasso ou `Apoio:` em todo passo; são
  opcionais. `Apoio:`, quando declarado, continua conferido.
- O bloco gerado do guia é regravado.

Fora de escopo: `busca indicadores`, `projeto avaliar`, `expressoes derivar`,
`fidelidade medir` e `sensibilidade medir` (seleção de execuções inalterada); conferência
de texto vigente na recuperação; mudança do limiar ou da regra de casamento.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `derivacao-das-expressoes`: o corpus da recuperação ganha a medição informativa da sonda;
  a seleção pela execução mais recente e a data e hora no relato das execuções lidas.
- `catalogo-de-apoio`: a declaração de contagem deixa de ser exigida, e skill, script,
  subpasso e `Apoio:` passam a ser opcionais.

## Impact

`src/rsl/busca/recuperacao.py`, `src/rsl/busca/registro.py` (seleção da execução mais
recente), autoteste da busca, skill `avaliar-busca`, `src/rsl/catalogo.py`, autoteste do
catálogo e `docs/procedimentos.md` (texto e bloco gerado).
