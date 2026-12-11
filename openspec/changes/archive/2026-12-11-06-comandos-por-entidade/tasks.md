# Tasks

Pré-condições: o mapeamento D2 do design já revisado pelo pesquisador; 04 e 05 arquivadas,
com `corpus contar` no `main`. A troca de nomes é atômica: os blocos 2 e 3 entram juntos, e
nenhum fica pela metade entre sessões. Não se tocam `openspec/changes/archive/` nem
`gestao/decisoes_metodologicas.md`.

## 1. Tabela de comandos e registro de opções (D3)

- [x] 1.1 Criar o módulo da tabela declarativa (componente, verbo, ajuda, atributos, opções,
  função em texto) e o registro único de opções (placeholder, aridade, ajuda base, se grava).
  Montar o argparse a partir dela no ponto de entrada, ainda com os nomes atuais. Verificar
  que a ajuda de cada comando continua igual, comparando `-h` de todos os comandos antes e
  depois, e que o autoteste passa.
- [x] 1.2 `catalogo` passa a ler a tabela, e `avaliacao/comandos.py` a montar o parser por
  ela, sem importar o ponto de entrada. A seção de cada componente na ajuda do topo passa a
  vir da entidade dele, e a tupla `SECOES` sai. Verificar com `grep` que nenhum módulo fora de
  `src/rsl/autoteste/` importa `__main__`, que `catalogo gerar` sem `--gravar` não mostra
  nenhuma diferença, e que `dependencias atualizar` sem `--gravar` lista os mesmos comandos
  de antes.
- [x] 1.3 Levar a conferência de construção para a tabela: componente fora da lista,
  atributo sem exclusividade, mesma opção com duas declarações e comando que grava sem
  `--gravar`. `COMANDOS_DE_REGENERACAO` e o mapa `COMANDOS` de `avaliacao/registro.py` passam
  a ser conferidos contra a tabela (D6): aresta de regeneração com comando que a tabela não
  declara reprova o grafo. Cada caso novo deve falhar com a conferência desligada. Verificar
  com o autoteste.

## 2. Nomes, atributos e opções (D1, D2, D4, D6)

- [x] 2.0 Conferir o inventário da repartição (design, D2) contra o código no início do
  apply: toda conferência chamada por `coerencia.conferir`, `coerencia.relatos` e
  `dados.conferir_dados` tem uma linha na tabela. Conferência nova ou sem linha volta ao
  pesquisador antes de 2.1.
- [x] 2.1 Aplicar o mapeamento D2 na tabela: componentes, verbos (`versionar`, `contar`,
  `filtrar`, `sondar`), posicionais convertidos em opções, atributos com exclusividade e
  objeto próprio do componente sem atributo. Repartir as conferências de `documentos validar`
  e `dados validar` conforme a tabela do design, sem mudar nenhuma regra, com os atributos de
  componente em `protocolo validar`. Atualizar as listas de ações e de componentes. Verificar que
  `python3 -m rsl -h` lista exatamente os componentes da delta e que `indicadores medir` sem
  atributo sai com USO listando os três, que `projeto mostrar` sem atributo mostra o estado do
  projeto, e os cenários de "Repartição das conferências", com cada conferência injetada
  reprovando no comando de destino.
- [x] 2.2 Opções (D4): `--retorno` e `--exportacao` com o identificador da consulta onde há
  várias; `--data-hora` obrigatória e sem padrão; `--lote MANIFESTO` com a folha da sondagem
  lida como manifesto; `--rebaixar` no lugar de `--force`; `--copia` no lugar de
  `--instantaneo` em `corpus contar`, que sai da lista de comandos sem `--copia`; `--json` em
  todo `mostrar` e `validar`. Verificar com os cenários de "Uma regra por opção" e "Saída
  JSON de mostrar e validar", e que `corpus contar --instantaneo` sai com USO.
- [x] 2.3 `--gravar` em `buscas sondar` (registro individual e `--lote`), `buscas importar`
  e `buscas iniciar`; sem ele, mostrar o plano e não gravar. Conferir na tabela se outro
  comando grava em fonte ou no Zotero sem a opção e incluí-lo. Verificar com os cenários de
  "Escrita só com --gravar", numa cópia do projeto em `tmp/`, nunca no Zotero real.
- [x] 2.4 Recusa dos nomes retirados: uma amostra por componente retirado na lista de nomes
  antigos do autoteste, com contraprova do canônico e recusa desligada. Verificar com
  `python3 -m rsl recuperacao medir` (USO) e o autoteste completo.
- [x] 2.5 Nome de comando gravado em arquivo (D6): o campo `comando` das arestas de
  regeneração de `gestao/avaliacao.toml` passa aos nomes novos; o marcador de início do bloco
  de resultados dos `sondagens.toml` deixa de citar comando, e os `sondagens.toml` de todas
  as bases migram só no marcador. Verificar com `diff` que, em cada `sondagens.toml`, só a
  linha do marcador muda; que `buscas sondar` lê os resultados já registrados; que um arquivo
  com o marcador antigo reprova com DADOS; e que `dependencias atualizar` sem `--gravar`
  lista as arestas com os comandos novos.

## 3. Citações

- [x] 3.1 Gerar as deltas de citação das specs que citam comando (MODIFIED com o requisito
  inteiro, sem renomear cenário), inclusive, em `interface-de-comando`, "Ponto de entrada
  único", que passa a remeter a "Comandos canônicos por entidade", "Correspondência com os
  nomes das specs", com a coluna de destino nos nomes novos, e os requisitos de recusa
  ("Nomes antigos recusados", "Nomes retirados pela refatoração terminológica"), cuja
  contraprova passa a citar o nome canônico. Verificar com
  `openspec validate 06-comandos-por-entidade --strict` e com `grep` de cada nome retirado
  nas deltas: só pode aparecer como objeto de recusa, nunca como comando aceito.
- [x] 3.2 Atualizar para os nomes novos: skills, guia de execução, README, `OPENCODE.md`,
  pendências, mensagens do código, comentários do `config.toml`, `protocolo/glossario.toml`
  e o texto livre dos `sondagens.toml`, `adaptador.toml` e `estrategia.toml` de cada base
  (comentários e roteiros; os resultados registrados não mudam). Verificar
  com `projeto gerar --catalogo` sem `--gravar` (sem citação órfã), com `grep` dos componentes retirados
  fora do histórico e do arquivo de changes, e com o autoteste completo.

## Workflow follow-up

- Arquivar conforme o `OPENCODE.md`, "Git das changes".
