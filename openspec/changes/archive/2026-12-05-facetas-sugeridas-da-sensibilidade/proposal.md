# Proposta

## Why

A amostra da sonda de sensibilidade é classificada à mão faceta a faceta, mas a ferramenta
grava `facetas = {}` e obriga o pesquisador a decidir as quatro facetas de cada entrada sem
nenhum ponto de partida. O arquivo também põe `titulo` antes de `ano` e escreve a tabela de
facetas numa linha só, difícil de editar.

## What Changes

- Em toda entrada **sem classificação** de `[[amostra]]`, `facetas` passa a ser pré-preenchida
  com a **lista dos termos** que o casamento local do vocabulário da base encontra no título,
  nas palavras-chave e no resumo, por faceta reconhecida. As demais facetas ficam
  **ausentes** (= não classificadas), para que a sugestão não conte como avaliação humana.
- O valor de cada faceta passa a ser booleano (classificação do pesquisador) ou lista de
  termos (sugestão); faceta com lista continua **não classificada** e não entra na lacuna.
- Cada faceta é gravada em sua própria linha, como chave pontuada
  (`facetas.FCT1 = ["termo"]` na sugestão, `facetas.FCT1 = true` na classificação); a entrada
  sem faceta reconhecida continua com `facetas = {}`.
- A ordem dos campos passa a ser `doi`, `ano`, `titulo`, `palavras_chave`, `resumo`,
  `facetas`, `nota`, `elegivel`.
- `facetas` não vazia é preservada pela regravação; só a entrada sem `elegivel`, sem
  `facetas` e sem `nota` recebe a sugestão.
- Os quatro `analise/sensibilidade_<base>.toml` são regravados.

**Fora de escopo**: mudar a seleção da amostra, a ordem de leitura, os limiares da
sensibilidade ou a definição da lacuna de representação; preencher `elegivel` ou decidir
elegibilidade; classificar as facetas no lugar do pesquisador.

## Capabilities

### New Capabilities

### Modified Capabilities
- `analise-da-sensibilidade`: facetas sugeridas com os termos que as sustentam, uma por linha,
  e ordem dos campos com `ano` antes de `titulo`.

## Impact

`src/rsl/busca/sensibilidade.py`, `src/rsl/busca/derivacao.py`, `src/rsl/autoteste/busca.py`,
`README.md`, `config.toml`, `.agents/skills/avaliar-busca/SKILL.md`, `docs/glossario.toml`,
`docs/procedimentos.md` e os quatro `analise/sensibilidade_*.toml`.

**Ordem de arquivamento:** a change `resumo-da-sensibilidade-como-link` altera o mesmo
requisito e ainda não foi arquivada. Arquivar aquela primeiro e esta depois; o delta desta
parte do texto já com o `resumo` como link.
