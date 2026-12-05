# Tasks

## 1. Conferência da linha única e da citação

- [x] 1.1 Acrescentar ao leitor e à conferência do catálogo (`src/rsl/catalogo.py`) a reprovação, com REPROVADO e sem interromper as demais conferências, do subitem `Script:` ou `Script principal:` com linha de continuação e da citação com token que não seja `python3 -m rsl`, caminho ou `--opção` (placeholder, posicional, valor de opção, colchete, reticência), nomeando o passo, o comando e o token; verificar com um guia de ensaio que `catalogo gerar` reprova os dois casos e aceita `Ordem:` com continuação
- [x] 1.2 Atualizar a descrição dos rótulos `Script principal` e `Script` e a regra de citação em `documentos gramatica` (`src/rsl/gramatica.py`); verificar na saída de `python3 -m rsl documentos gramatica`
- [x] 1.3 Acrescentar ao autoteste do catálogo (`src/rsl/autoteste/catalogo.py`) os casos do subitem com continuação e da citação com placeholder; verificar que reprovam com REPROVADO com a conferência ligada e falham com ela desligada

## 2. Uma ação por saída da derivação

- [x] 2.1 Separar `busca derivar` em três ações sobre o mesmo cálculo (`src/rsl/busca/derivacao.py`, parser em `src/rsl/__main__.py`): `busca derivar` grava `contagens_busca.csv`, `registros derivar` grava `registros.csv`, `triagem derivar` grava `ordem_triagem.csv`; cada saída nomeia o arquivo gravado e cada ajuda nomeia o arquivo e remete às outras duas; verificar, sobre as mesmas exportações, que os três arquivos são idênticos byte a byte aos gravados pelo comando único antes da mudança
- [x] 2.2 Acrescentar ao autoteste (`src/rsl/autoteste/busca.py`) o caso das três ações (cada uma grava só o seu arquivo, com o conteúdo esperado) e verificar que falha quando uma ação grava o arquivo de outra
- [x] 2.3 Atualizar as citações: `README.md` (mapa das saídas), skill `controlar-duplicatas` (marca `duplicata_de` por `registros derivar`), `docs/avaliacao.toml` e o mapa de comandos de `src/rsl/avaliacao/registro.py` onde a saída citada mudar de ação; verificar com `grep` que nenhuma citação atribui a `busca derivar` o registro ou a ordem de triagem

## 3. Guia enxuto

- [x] 3.1 Para cada subitem de script com continuação, comparar a descrição com a ajuda (`-h`) do comando: o que faltar na ajuda vai para o texto de ajuda; o que for sequência entre comandos vai para o `Ordem:` do passo; comando citado em mais de um passo junta-se uma vez só; relatar, por subitem, o que foi movido e para onde
- [x] 3.2 Reduzir cada subitem `Script:` e `Script principal:` de `docs/procedimentos.md` a uma linha (caminho, opções que distinguem o uso, papel no passo); citar `busca derivar` no passo de avaliar a pertinência, `registros derivar` no de controlar duplicatas e `triagem derivar` na 1ª filtragem, cada um como `Script principal:`; trocar, na introdução do guia, "a sinopse de cada comando é transcrita de `-h`" pela remissão à ajuda; verificar que `python3 -m rsl catalogo gerar` sai sem reprovação de linha única, de citação, de comando ou opção citados e de âncora
- [x] 3.3 Regenerar o bloco do catálogo (`python3 -m rsl catalogo gerar --gravar`) e verificar que `catalogo gerar`, `documentos conferir` e `projeto cascata` saem OK
  - **Ressalva:** `projeto cascata` reprova a aresta `EXEC → MET` pela PD31 (recuperação das sementes abaixo do limiar), pendência anterior a esta change; as arestas que ela toca passam. Reexecutar a cascata após refazer as execuções, sem forçar a métrica.

## 4. Integração

- [x] 4.1 Executar `python3 -m rsl projeto autoteste` uma vez ao fim e `openspec validate enxugar-guia-de-procedimentos`; ambos sem falha
