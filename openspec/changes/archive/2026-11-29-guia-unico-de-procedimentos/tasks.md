# Tasks

## 1. Bloco gerado no guia

- [x] 1.1 Declarar os dois marcadores do bloco gerado na gramática e fazer o leitor do guia ignorar o bloco; verificar com autoteste que uma citação de comando dentro do bloco não conta como âncora
- [x] 1.2 Fazer `catalogo gerar --gravar` gravar só o bloco (contagem, índice por skill, índice por comando), de forma atômica, com o texto fora do bloco idêntico byte a byte; verificar com autoteste que compara o texto autoral antes e depois
- [x] 1.3 Conferir a defasagem pelo bloco e recusar marcador ausente, repetido ou fora de ordem com DADOS; incluir no autoteste os casos de bloco editado à mão e de marcador de fim ausente, cada um falhando com a conferência desligada (demonstrar a falha)
- [x] 1.4 Manter a visão por passo, a cobertura por etapa e os passos sem apoio na saída impressa e no `--json`; verificar com `catalogo gerar --json` que os três estão presentes

## 2. Contrato de forma na gramática

- [x] 2.1 Acrescentar a `documentos gramatica` o grupo do guia, a partir das mesmas declarações que o leitor usa; verificar que a saída traz os níveis de título, os rótulos e os marcadores

## 3. Guia e referências

- [x] 3.1 Gravar o bloco no guia com `catalogo gerar --gravar` e remover `docs/catalogo_de_apoio.md` com `git rm`; verificar com `catalogo gerar` saindo OK
- [x] 3.2 Enxugar a prosa do guia: substituir a seção sobre a forma do guia por remissão a `documentos gramatica` e reduzir a introdução ao necessário para usar o guia; conferir cada parágrafo retirado contra a spec `catalogo-de-apoio` e a gramática e listar neste item o que saiu e onde a regra está
  - lista dos rótulos (`Fonte`, `Script principal`, `Script`, `Skill principal`, `Skill`, `Apoio`) e o que cada um significa → `documentos gramatica`, grupo "guia de procedimentos" (`G.ROTULOS_GUIA`, `G.forma_guia`);
  - contrato de forma da prosa (módulos `## M<n> — `, etapas `### E<n> — `, prosa `#### `, passo `- ` na coluna 0, subitens indentados, marcadores do bloco) → `documentos gramatica`, grupo "guia de procedimentos";
  - contagem 63 do modelo + passos de adaptação + total declarado → spec `catalogo-de-apoio`, requisito "Passo de adaptação"; a marca do passo de adaptação, à gramática;
  - apoio `manual`/`lacuna` com razão e só no passo sem skill nem script → spec `catalogo-de-apoio`, requisito "Cobertura declarada"; o significado do rótulo, à gramática;
  - citações de skill e de comando existentes, integradas e com opção válida → spec `catalogo-de-apoio`, requisitos "Skills citadas e órfãs" e "Comandos e opções citados";
  - papel e âncora das skills (principal em exatamente um passo, uma principal por passo, subordinada ligada à principal, transversal nunca principal) → spec `catalogo-de-apoio`, requisitos "Papel de cada skill", "Skill principal ancorada em um passo" e "Skill subordinada ligada à sua principal";
  - âncora dos comandos (principal em um passo ou transversal, não as duas coisas) → spec `catalogo-de-apoio`, requisito "Comando ancorado em um passo";
  - existência de um arquivo separado `docs/catalogo_de_apoio.md` → substituída pelo bloco gerado no próprio guia, spec `catalogo-de-apoio`, requisito "Catálogo gravado e atualizado".
- [x] 3.3 Atualizar o mapa de caminhos e a ordem de regeneração do `README.md` e as skills que citam o catálogo; verificar com `catalogo gerar` e `documentos conferir` sem reprovação
  - nenhuma skill citava o catálogo de apoio nem `catalogo gerar`, então nenhuma mudou; a verificação achou o `README.md` e o comentário de `[documentos] guia` no `config.toml`.

## 4. Integração

- [x] 4.1 Rodar `projeto autoteste`, `catalogo gerar` e `documentos conferir` e registrar os códigos de saída neste item
  - `python3 -m rsl projeto autoteste` → 0 (OK)
  - `python3 -m rsl catalogo gerar` → 0 (OK)
  - `python3 -m rsl documentos conferir` → 0 (OK)

## Workflow follow-up

- Implementar depois de `caminhos-e-nomes-dos-artefatos` arquivada.
- Sincronizar as specs e arquivar depois da verificação.
