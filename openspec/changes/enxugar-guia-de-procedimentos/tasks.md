# Tasks

## 1. Conferência da linha única

- [ ] 1.1 Acrescentar ao leitor e à conferência do catálogo (`src/rsl/catalogo.py`) a reprovação do subitem `Script:` ou `Script principal:` com linha de continuação, com REPROVADO, nomeando o passo e o comando, sem interromper as demais conferências; verificar com um guia de ensaio que `catalogo gerar` reprova o subitem com continuação e aceita `Ordem:` com continuação
- [ ] 1.2 Atualizar a descrição dos rótulos `Script principal` e `Script` em `documentos gramatica` (`src/rsl/gramatica.py`); verificar na saída de `python3 -m rsl documentos gramatica`
- [ ] 1.3 Acrescentar ao autoteste do catálogo (`src/rsl/autoteste/catalogo.py`) o caso do subitem de script com continuação; verificar que reprova com REPROVADO com a conferência ligada e falha com ela desligada (`python3 -m rsl projeto autoteste`)

## 2. Guia enxuto

- [ ] 2.1 Para cada subitem de script com continuação, comparar a descrição com a ajuda (`-h`) do comando: o que faltar na ajuda vai para o texto de ajuda do comando; o que for sequência entre comandos vai para o `Ordem:` do passo; relatar no relato da tarefa, por subitem, o que foi movido e para onde
- [ ] 2.2 Reduzir cada subitem `Script:` e `Script principal:` de `docs/procedimentos.md` a uma linha (comando e papel no passo) e trocar, na introdução do guia, "a sinopse de cada comando é transcrita de `-h`" pela remissão à ajuda; verificar que `python3 -m rsl catalogo gerar` sai sem reprovação da linha única nem de comando ou opção citados
- [ ] 2.3 Regenerar o bloco do catálogo (`python3 -m rsl catalogo gerar --gravar`) e verificar que `catalogo gerar`, `documentos conferir` e `projeto cascata` saem OK

## 3. Integração

- [ ] 3.1 Executar `python3 -m rsl projeto autoteste` uma vez ao fim e `openspec validate enxugar-guia-de-procedimentos`; ambos sem falha
