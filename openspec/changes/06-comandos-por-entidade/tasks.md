# Tasks

Pré-condições: o mapeamento D2 do design já revisado pelo pesquisador; 04 e 05 arquivadas,
com `corpus contar` no `main`. A troca de nomes é atômica: os blocos 2 e 3 entram juntos, e
nenhum fica pela metade entre sessões. Não se tocam `openspec/changes/archive/` nem
`gestao/decisoes_metodologicas.md`.

## 1. Tabela de comandos e registro de opções (D3)

- [ ] 1.1 Criar o módulo da tabela declarativa (componente, verbo, ajuda, atributos, opções,
  função em texto) e o registro único de opções (placeholder, aridade, ajuda base, se grava).
  Montar o argparse a partir dela no ponto de entrada, ainda com os nomes atuais. Verificar
  que a ajuda de cada comando continua igual, comparando `-h` de todos os comandos antes e
  depois, e que o autoteste passa.
- [ ] 1.2 `catalogo` passa a ler a tabela sem importar o ponto de entrada. Verificar com
  `grep` que nenhum módulo importa `__main__`, e que `catalogo gerar` sem `--gravar` não
  mostra nenhuma diferença.
- [ ] 1.3 Levar a conferência de construção para a tabela: componente fora da lista,
  atributo sem exclusividade, mesma opção com duas declarações e comando que grava sem
  `--gravar`. Cada caso novo deve falhar com a conferência desligada. Verificar com o
  autoteste.

## 2. Nomes, atributos e opções (D1, D2, D4)

- [ ] 2.1 Aplicar o mapeamento D2 na tabela: componentes, verbos (`versionar`, `contar`,
  `filtrar`, `sondar`, `codigo validar`), posicionais convertidos em opções e atributos com
  exclusividade. Atualizar as listas de ações e de componentes. Verificar que
  `python3 -m rsl -h` lista exatamente os componentes da delta e que `buscas medir` sem
  atributo sai com USO listando os três.
- [ ] 2.2 Opções (D4): `--retorno` e `--exportacao` com o identificador da consulta onde há
  várias; `--data-hora` obrigatória e sem padrão; `--lote MANIFESTO` com a folha da sondagem
  lida como manifesto; `--rebaixar` no lugar de `--force`; `--json` em todo `mostrar` e
  `validar`. Verificar com os cenários de "Uma regra por opção" e "Saída JSON de mostrar e
  validar".
- [ ] 2.3 `--gravar` em `buscas sondar` (registro individual e `--lote`), `buscas importar`
  e `buscas iniciar`; sem ele, mostrar o plano e não gravar. Conferir na tabela se outro
  comando grava em fonte ou no Zotero sem a opção e incluí-lo. Verificar com os cenários de
  "Escrita só com --gravar", numa cópia do projeto em `tmp/`, nunca no Zotero real.
- [ ] 2.4 Recusa dos nomes retirados: uma amostra por componente retirado na lista de nomes
  antigos do autoteste, com contraprova do canônico e recusa desligada. Verificar com
  `python3 -m rsl recuperacao medir` (USO) e o autoteste completo.

## 3. Citações

- [ ] 3.1 Gerar as deltas de citação das specs que citam comando (MODIFIED com o requisito
  inteiro, sem renomear cenário), inclusive "Ponto de entrada único" de
  `interface-de-comando`, que passa a remeter a "Comandos canônicos por entidade". Verificar
  com `openspec validate 06-comandos-por-entidade --strict` e com `grep` de cada nome
  retirado nas deltas, que só pode aparecer em requisito de recusa.
- [ ] 3.2 Atualizar skills, guia de execução, README, `OPENCODE.md`, pendências e mensagens
  do código para os nomes novos. Verificar com `guia gerar` sem `--gravar` (sem citação
  órfã), com `grep` dos componentes retirados fora do histórico e do arquivo de changes, e com
  o autoteste completo.

## Workflow follow-up

- Arquivar conforme o `OPENCODE.md`, "Git das changes".
