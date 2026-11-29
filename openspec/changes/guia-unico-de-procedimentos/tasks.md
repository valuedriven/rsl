# Tasks

## 1. Bloco gerado no guia

- [ ] 1.1 Declarar os dois marcadores do bloco gerado na gramática e fazer o leitor do guia ignorar o bloco; verificar com autoteste que uma citação de comando dentro do bloco não conta como âncora
- [ ] 1.2 Fazer `catalogo gerar --gravar` gravar só o bloco (contagem, índice por skill, índice por comando), de forma atômica, com o texto fora do bloco idêntico byte a byte; verificar com autoteste que compara o texto autoral antes e depois
- [ ] 1.3 Conferir a defasagem pelo bloco e recusar marcador ausente, repetido ou fora de ordem com DADOS; incluir no autoteste os casos de bloco editado à mão e de marcador de fim ausente, cada um falhando com a conferência desligada (demonstrar a falha)
- [ ] 1.4 Manter a visão por passo, a cobertura por etapa e os passos sem apoio na saída impressa e no `--json`; verificar com `catalogo gerar --json` que os três estão presentes

## 2. Contrato de forma na gramática

- [ ] 2.1 Acrescentar a `documentos gramatica` o grupo do guia, a partir das mesmas declarações que o leitor usa; verificar que a saída traz os níveis de título, os rótulos e os marcadores

## 3. Guia e referências

- [ ] 3.1 Gravar o bloco no guia com `catalogo gerar --gravar` e remover `docs/catalogo_de_apoio.md` com `git rm`; verificar com `catalogo gerar` saindo OK
- [ ] 3.2 Enxugar a prosa do guia: substituir a seção sobre a forma do guia por remissão a `documentos gramatica` e reduzir a introdução ao necessário para usar o guia; conferir cada parágrafo retirado contra a spec `catalogo-de-apoio` e a gramática e listar neste item o que saiu e onde a regra está
- [ ] 3.3 Atualizar o mapa de caminhos e a ordem de regeneração do `README.md` e as skills que citam o catálogo; verificar com `catalogo gerar` e `documentos conferir` sem reprovação

## 4. Integração

- [ ] 4.1 Rodar `projeto autoteste`, `catalogo gerar` e `documentos conferir` e registrar os códigos de saída neste item

## Workflow follow-up

- Implementar depois de `caminhos-e-nomes-dos-artefatos` arquivada.
- Sincronizar as specs e arquivar depois da verificação.
