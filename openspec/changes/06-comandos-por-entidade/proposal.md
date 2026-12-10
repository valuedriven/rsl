# Proposta

## Why

Os grupos de comando são componentes técnicos (`recuperacao`, `registros`, `dados`), não
as entidades da revisão, e a maior parte tem um verbo só. Opções homônimas têm contratos
diferentes (`--retorno`, `--exportacao`, `--lote`, `--data-hora`), duas opções diferentes
têm o mesmo significado (`--copia`, `--instantaneo`), e há comando que grava sem `--gravar`.

## What Changes

- **BREAKING** Forma `<componente> <verbo> [opções]`: componente é nó da hierarquia
  revisão → entidade → componente (`termos`, `buscas`, `corpus`…); verbo no infinitivo, de
  lista fechada; base e atributo (`--recuperacao`) viram opção. Nomes antigos saem com USO.
- **BREAKING** Uma regra por opção: mesmo nome, mesma aridade e significado; `--gravar` é a
  única via de escrita; `--rebaixar` substitui `--force`; `--copia` absorve `--instantaneo`;
  `--json` em todo `mostrar` e `validar`.
- Comandos que reúnem conferências de objetos diferentes (`documentos validar`,
  `dados validar`) são repartidos entre os componentes desses objetos; a infraestrutura do
  projeto (configuração, gramática, dependências, pendências, catálogo, autoteste) fica em
  `projeto`, e as medidas da busca em `indicadores`, separadas da operação em `buscas`.
- A tabela de comandos sai do ponto de entrada; o catálogo e a atualização das dependências
  a leem sem importá-lo.
- Nenhum marcador de bloco gravado em arquivo do projeto cita nome de comando.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `interface-de-comando`: forma, listas fechadas, regra das opções e nomes retirados.
- Specs que citam comandos: deltas só de citação, geradas após a revisão do mapeamento.

## Fora de escopo

- Comportamento de cada comando além de nome, opções e exigência de `--gravar`; a
  repartição das conferências muda o comando que as executa, nunca a regra de nenhuma.
- Nomes de skills e de arquivos; `extracao` e `analises` (sem comandos ainda).

## Impact

Depois da 05. Parser, autoteste, catálogo, atualização das dependências, skills, guia, README.
Fontes do projeto que guardam nome de comando: as arestas de regeneração de
`gestao/avaliacao.toml` (executadas por `dependencias atualizar`), `protocolo/glossario.toml`,
os comentários do `config.toml`, e os `sondagens.toml`, `adaptador.toml` e `estrategia.toml`
de cada base, inclusive o marcador do bloco de resultados das sondagens.
