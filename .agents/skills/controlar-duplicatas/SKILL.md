---
name: controlar-duplicatas
description: "Controla as duplicatas entre os registros recuperados nas bases (M3/E3): a passagem por identificador é feita pelo script, que move as repetições para a coleção `duplicatas`, e a passagem por semelhança fica como conferência humana do par duvidoso. Use ao consolidar exportações de mais de uma base, ao contar registros únicos e ao decidir se dois registros são o mesmo estudo."
---

# Deduplicação

Quatro bases trazem o mesmo estudo com metadados diferentes. A deduplicação decide
quantos estudos **distintos** existem — número que depois entra no fluxograma PRISMA
e em toda contagem do relato.

## 1. A passagem por identificador é do script

`busca deduplicar` lê as coleções de execução do corpus no Zotero — o mesmo corpus da
derivação: só as execuções da expressão executada, com status válido; a sonda e as execuções
diretas de conferência ficam de fora, não são tocadas e não entram na contagem —, na ordem
do corpus (bases na ordem da tabela do protocolo; execuções na ordem do registro), e agrupa
pela chave de deduplicação: o **DOI normalizado**; sem DOI, o **título normalizado**. Só a chave exata
agrupa. Registro sem DOI e sem título não entra em grupo nenhum: fica como registro
distinto e é relatado.

Sem `--gravar`, o comando imprime o plano e não move nada. Com `--gravar`, a **primeira
ocorrência permanece** na coleção da execução e as demais são **movidas** para a
subcoleção `duplicatas` da coleção das buscas. O item não é apagado da biblioteca: sai da
coleção da execução e entra na de duplicatas, preservando as outras pertenças. O registro
da execução guarda a chave do item movido e a chave do item que permaneceu.

## 2. A regra que decide os casos difíceis

> **Par duvidoso NÃO é fundido.**

A passagem por identificador não funde o que a chave exata não une. Título igual com DOI
diferente é par duvidoso: fica como dois registros, e o relato os nomeia. A conferência
humana decide o que fazer; o script não decide por semelhança.

Casos que parecem duplicata e não são: pré-print e versão publicada; artigo de
conferência e sua extensão em periódico; erratum e artigo original; capítulo e artigo
homónimos do mesmo autor.

## 3. Conferência obrigatória

Depois de `busca deduplicar --gravar`, a conferência relê as coleções de execução e
**reprova** se duas entradas ainda tiverem a mesma chave. Pares de mesmo título com DOIs
diferentes não reprovam: são relatados para decisão. Nenhum par se funde por classificação
automática sozinha.

## 4. O que a deduplicação não é

Não é **limpeza de metadados**. Registro com campo ausente continua ausente depois de
deduplicado — e essa ausência tem consequência própria: ver a cobertura de campo em
`avaliar-resultados-da-busca`. Medido aqui: 4 dos 64 registros da BRAPCI sem
palavras-chave, 6% de ponto cego.

Também não decide elegibilidade. Duplicata é identidade do documento, não pertinência.

## 5. Onde entra na cadeia

Depois da importação da exportação para a coleção da execução, **antes** do teste de
aderência — porque ele se mede sobre o corpus deduplicado.

A aderência mede-se sobre a **união** das bases, que só existe depois de deduplicar.

## 6. Registrar

Por execução, o registro guarda `registros_lidos` (o retorno da base, antes da
deduplicação), `duplicatas_removidas` e a lista de itens movidos com o item mantido. O
total de registros únicos é `soma(registros_lidos) - soma(duplicatas_removidas)`, e é esse
o número que segue para a 1ª filtragem. `busca derivar` continua marcando `duplicata_de`
nas saídas, para a conferência e a ordem de leitura.

Tudo isso alimenta o fluxograma PRISMA. Número se calcula do registro e das coleções,
nunca se transcreve da conversa.
