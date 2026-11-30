# Proposal

## Why

A STR passou a ser a transformação básica do CT para validação visual, e não a string de uso
efetivo. As derivações gerais — singularização, variantes de padrão, ordenação e composição
genérica — e as decisões próprias de cada base — campo, frase, truncamento, número,
vocabulário controlado, filtros, execução e partição — hoje estão misturadas em
`strings gerar` e em `Composicao`. Sem separar engine geral e adaptador por base, cada base
volta a carregar regra que não é dela, e a STR visual passa a ser tratada como se fosse
executável.

## What Changes

- **Engine geral**, não ligado a base, entre a STR visual e o adaptador: reconhece o padrão
  do termo, singulariza, deriva variantes de padrão, ordena e compõe genericamente; marca
  cada variante com a origem e mantém a forma original quando a transformação não é
  mecânica.
- **Adaptador por base**, explícito como a ponte entre CT + string genérica e a string
  executável: declara capacidades de campo, frase, truncamento, número, vocabulário
  controlado (descritor × palavra-chave), filtros, execução e partição.
- `[cobertura] derivacoes` passa a admitir `singular` e `padrao`, além de `morfologia` e
  `radical`. O adaptador escolhe as classes que usa; a cobertura recalcula as formas
  esperadas sem confiar no compositor.
- A ERIC ganha a capacidade de vocabulário controlado e de stemming, **não ativa** até
  SD11/SD10 e decisão do ReT; a ressalva atual de termos livres permanece.
- `procedimentos gerar` passa a mostrar, no ensaio, as variantes do engine e as formas do
  adaptador, com a origem; o procedimento gerado contém a STR por base executável.
- A verificação continua como hoje: `strings gerar`, `procedimentos gerar`, `documentos
  conferir` e `projeto autoteste`, sem gate rígido. Mudança no CT torna a STR e os
  procedimentos obsoletos; a diferença é mostrada e a conferência reprova o que ficou
  defasado.

Não faz parte desta change: incluir a linha de sinônimos na STR (é a change
`strings-dos-tres-blocos`), proveniência com `generated_at`/hash obrigatório, bloqueio
entre camadas, ou tornar a ERIC uma busca por descritor antes da medição.

## Capabilities

### New Capabilities

- `engine-de-derivacao`: transformação geral e independente de base que produz a string
  genérica a partir da STR visual, com singularização, variantes de padrão, ordenação e
  composição genérica, marcando as variantes e preservando a forma original no indecidível.
- `adaptador-de-base`: contrato por base que traduz CT + string genérica na string
  executável, com capacidades declaradas e seleção das derivações que aquela base usa, sem
  inventar termo.

### Modified Capabilities

- `fonte-do-procedimento`: a fonte passa a declarar as capacidades do adaptador e as classes
  de derivação que a base usa.
- `geracao-dos-procedimentos`: a geração passa a usar engine e adaptador; a seção 3 e a
  seção 4 refletem a string por base e a composição executável.
- `cobertura-por-base`: a conferência passa a recalcular as formas esperadas com
  `singular` e `padrao`, além de `morfologia` e `radical`, e a relatar a cobertura por
  classe.

## Impact

- Código: `src/rsl/geracao.py` (engine), `src/rsl/procedimentos.py` (adaptador e composição),
  `src/rsl/cobertura.py` (classes de derivação), `src/rsl/fonte.py` e `src/rsl/gramatica.py`
  (capacidades do adaptador e domínio de `derivacoes`), autoteste correspondente.
- Specs: novas `engine-de-derivacao` e `adaptador-de-base`; deltas em
  `fonte-do-procedimento`, `geracao-dos-procedimentos` e `cobertura-por-base`.
- Skills: `gerar-strings-de-busca`, `gerar-procedimento-de-busca`, `declarar-flexao-por-base`
  e `elaborar-expressoes-de-busca`; a orientação ao pesquisador passa a ser escrever a forma
  natural no CT e revisar a saída, sem declarar padrão nem variante.
- Fontes de base: `docs/procedimentos/*.toml` ganham as capacidades e as classes de
  derivação; a ERIC declara as capacidades novas como não ativas.
- Documentos: `README.md` (mapa e precedência) e `docs/procedimentos.md` (pipeline).
- Dados: nenhum registro novo; a string genérica é intermediária e não vira tabela do
  protocolo.
