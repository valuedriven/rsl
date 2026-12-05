# Design

## Context

O leitor do guia junta ao subitem anterior toda linha indentada que não começa por `-`
(continuação). Rótulo fora da gramática termina com DADOS e interrompe a leitura; as
conferências de conteúdo (comando inexistente, cobertura, papéis) reprovam com REPROVADO e
seguem. Hoje, 16 dos 34 subitens de script do guia têm quatro linhas ou mais.

## Goals / Non-Goals

**Goals:** impedir por construção que a descrição de comportamento volte ao guia.

**Non-Goals:** limitar a largura da linha; limitar o número de comandos por subitem.

## Decisions

- **Critério de "uma linha": ausência de continuação.** O leitor já distingue a
  continuação, e a regra cabe nele sem medir texto. Alternativa descartada: limite de
  caracteres, que poria um valor de parâmetro no código e reprovaria por estilo.
- **REPROVADO, não DADOS.** O subitem continua legível; o defeito é de conteúdo, como o
  comando inexistente, e as demais conferências devem seguir e relatar o resto.
  Alternativa descartada: tratar como forma ilegível (DADOS), que esconderia os outros
  achados do mesmo guia.
- **Informação antes da exclusão.** Para cada descrição longa, o que não estiver na ajuda
  do comando vai para a ajuda (`-h`) antes de sair do guia; o que for sequência entre
  comandos vai para o subitem `Ordem:` do passo. Nada se perde na passagem.

## Risks / Trade-offs

- [Uma linha física muito longa contorna a regra] → declarado como limite; o guia é
  revisado em diff, onde a linha longa é visível. Se ocorrer, a change seguinte pode
  acrescentar o limite.
- [Mover texto para a ajuda altera saída de `-h`] → só acréscimo de texto, sem mudança de
  comportamento; a conferência de comandos citados continua valendo.
