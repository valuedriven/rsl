# Design

## Context

O leitor do guia junta ao subitem anterior toda linha indentada que não começa por `-`
(continuação). Rótulo fora da gramática termina com DADOS e interrompe a leitura; as
conferências de conteúdo (comando inexistente, cobertura, papéis) reprovam com REPROVADO e
seguem. A maioria dos subitens de script tem continuação, e não só por descrição longa: o
guia quebra o texto por volta da coluna 90, e a sinopse transcrita (placeholders, valores
de opção, colchetes) basta para passar dessa largura.

`busca derivar` faz um cálculo só sobre as exportações da executada e grava três saídas:
`registros.csv` (registros com facetas, expressões, marca `duplicata_de` da primeira
passagem e ordem), `contagens_busca.csv` e `ordem_triagem.csv`. O guia o cita em três
passos, com três papéis: contagens das expressões derivadas (avaliar a pertinência), marca
de duplicata (controlar duplicatas) e ordem de leitura (1ª filtragem).

`padronizar-comandos` depende desta change e renomeia `busca derivar` para
`expressoes derivar`, criando o componente `registros`.

## Goals / Non-Goals

**Goals:** impedir por construção que a descrição de comportamento e a sinopse voltem ao
guia; um papel por comando.

**Non-Goals:** limitar a largura da linha; limitar o número de comandos por subitem;
mudar o cálculo da derivação; renomear comandos além dos dois novos.

## Decisions

- **Critério de "uma linha": ausência de continuação.** O leitor já distingue a
  continuação, e a regra cabe nele sem medir texto. Alternativa descartada: limite de
  caracteres, que poria um valor de parâmetro no código e reprovaria por estilo.
- **A citação não transcreve a sinopse.** Só `python3 -m rsl`, o caminho e as opções
  `--longas` que distinguem o uso no passo (`busca sondar --folha`); placeholder,
  posicional, valor de opção, colchete e reticência reprovam. É o que faz a linha única
  caber na largura do guia sem descrição longa e o que impede a sinopse de voltar. A
  sinopse fica na ajuda. Alternativas descartadas: aceitar linha física longa (a regra
  limitaria a forma, não o conteúdo); admitir continuação limitando a uma frase (exigiria
  medir texto).
- **REPROVADO, não DADOS.** O subitem continua legível; o defeito é de conteúdo, como o
  comando inexistente, e as demais conferências seguem e relatam o resto.
- **Informação antes da exclusão.** O que a descrição longa tiver e a ajuda não tiver vai
  para a ajuda (`-h`); o que for sequência entre comandos vai para o `Ordem:` do passo.
  Comando citado em mais de um passo junta-se uma vez só na ajuda.
- **Uma ação por papel na derivação.** `busca derivar` grava `contagens_busca.csv`;
  `registros derivar`, `registros.csv`; `triagem derivar`, `ordem_triagem.csv`. As três
  partem do mesmo cálculo, que não muda, e cada uma grava só o seu arquivo, com conteúdo
  idêntico ao que o comando único gravava. Cada ação é principal no passo do seu papel.
  Alternativa descartada: um comando com opção por saída, que esconderia três papéis
  numa ação (contrário ao D5 de `padronizar-comandos`).
- **Nomes já no padrão de `padronizar-comandos`.** `registros derivar` e `triagem derivar`
  seguem `<componente> <ação>` com o verbo `derivar` de D3, para não renomear duas vezes.
  `busca derivar` mantém o nome: a renomeação para `expressoes derivar` é daquela change.
- **Papel distinto exige ação distinta; mesmo papel, não.** `busca obter` é citado em dois
  passos com o mesmo papel (recompor o cache) e não se desmembra. A conferência não lê o
  papel: o critério é de revisão do guia, não de verificação automática.

## Risks / Trade-offs

- [Uma linha física muito longa contorna a regra] → sem sinopse, a linha volta à largura
  do guia; o que exceder é visível em diff.
- [Mover texto para a ajuda altera a saída de `-h`] → só acréscimo de texto, sem mudança
  de comportamento.
- [Três ações recalculam o mesmo conjunto, e rodá-las em momentos diferentes, com
  execuções importadas entre elas, deixa os três arquivos de estados diferentes] → cada
  arquivo é coerente com as execuções do momento em que foi gravado; são saídas
  regeneráveis sob demanda, e quem usa duas delas juntas as regenera juntas.
- [Quem roda `busca derivar` esperando `ordem_triagem.csv` não o recebe] → a saída nomeia
  o arquivo gravado; a ajuda e o guia remetem às outras duas ações.
- [`padronizar-comandos` foi escrita com `busca derivar` gravando as três saídas] → a
  lista "Ficam" e o delta de `interface-de-comando` daquela change passam a incluir
  `registros derivar` e `triagem derivar` antes de ela ser implementada.
