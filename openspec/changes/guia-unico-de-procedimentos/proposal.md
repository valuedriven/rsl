# Proposal

## Why

O mapeamento passo → skill e comando está em dois arquivos: o guia de procedimentos
(`docs/procedimentos.md`, 515 linhas), que é a fonte, e o catálogo de apoio
(`docs/catalogo_de_apoio.md`, 251 linhas), gerado dele. A visão por passo do catálogo repete
o guia em forma de tabela, e quem consulta o projeto não sabe qual dos dois abrir. O que o
catálogo acrescenta de fato são os índices reversos — por skill e por comando — e a
conferência; a cobertura por etapa e a lista de passos sem apoio são relato da conferência,
não documento de consulta.

## What Changes

- **BREAKING** `docs/catalogo_de_apoio.md` deixa de existir. O guia passa a ter, no fim, um
  **bloco gerado** entre marcadores, com os índices "Por skill" e "Por comando"; o resto do
  guia continua autoral.
- `catalogo gerar --gravar` regrava só o bloco gerado do guia, de forma atômica, sem tocar no
  texto autoral; sem `--gravar`, reprova bloco defasado ou editado à mão.
- A visão por passo, a cobertura por etapa e a lista de passos sem skill nem comando saem do
  arquivo gravado: continuam na saída impressa e no `--json` de `catalogo gerar`.
- O contrato de forma do guia (rótulos, níveis de título, subitens) sai da prosa do guia e
  passa a `documentos gramatica`, que já exibe o contrato dos demais documentos lidos.
- O guia é enxugado: a introdução e a seção sobre o catálogo ficam com o necessário para
  usar o guia; nenhuma conferência é retirada.
- README (mapa de caminhos e ordem de regeneração) e skills que citam o catálogo passam a
  citar o guia.

O que a change **não** faz:

- não muda os passos, a contagem (63 + 4), os papéis das skills nem as âncoras;
- não retira nenhuma conferência do catálogo, nem o autoteste delas;
- não implementa a change ativa `avaliacao-do-projeto`, cujos artefatos já citam o bloco gerado
  do guia no lugar do catálogo.

Depende de `caminhos-e-nomes-dos-artefatos`, que localiza o guia por `[documentos] guia`.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `catalogo-de-apoio`: o catálogo gravado passa a ser bloco gerado no guia, só com os índices
  por skill e por comando; as demais visões ficam na saída do comando.
- `gramatica-do-protocolo`: `documentos gramatica` passa a exibir o contrato de forma do guia
  de procedimentos.

## Impact

- `src/rsl/catalogo.py` (gravação no bloco do guia, conferência de defasagem por bloco),
  `src/rsl/gramatica.py`, autoteste do catálogo.
- `docs/procedimentos.md` (bloco gerado; enxugamento da prosa), remoção de
  `docs/catalogo_de_apoio.md`, `README.md`, skills que citam o catálogo.
