# Spec Delta

## ADDED Requirements

### Requirement: Seção das STRs na listagem
`termos validar` SHALL exibir, depois dos blocos de pendência, uma seção por faceta com a
diferença entre a STR do protocolo e a STR gerada do quadro: termos a acrescentar, a retirar,
subsumidos e duplicidades. A seção é relato: MUST NOT alterar o código de saída, MUST NOT
gravar e SHALL recomendar `strings gerar` para o detalhe.

#### Scenario: Diferença relatada sem reprovar
- **WHEN** o CT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, sem outra
  pendência nos blocos
- **THEN** a seção mostra a STR3 com o termo a retirar, recomenda `strings gerar` e o código
  de saída é o dos blocos, sem reprovação por essa diferença

#### Scenario: Seção não grava
- **WHEN** se executa `termos validar` com STR divergente
- **THEN** o protocolo e o registro ficam idênticos, nenhuma requisição é feita e a seção
  apenas relata a diferença

#### Scenario: Sem diferença
- **WHEN** as STRs do protocolo são as geradas do quadro
- **THEN** a seção diz que não há diferença, e a listagem segue a forma dos blocos

### Requirement: Regeneração das STRs divergentes no `--gravar`
`termos validar --gravar` SHALL, depois das ações sobre o quadro e mesmo quando não houver
ação, regravar as células das STRs divergentes da STR gerada do quadro, de forma atômica, e
relatar quantas regravou. A regeneração MUST NOT alterar o quadro; o registro é sincronizado
pelo comando, como em qualquer `--gravar`. Com termo em mais de uma faceta, MUST NOT gravar;
com o protocolo alterado durante a execução, MUST NOT gravar.

#### Scenario: STR editada à mão, sem ação no quadro
- **WHEN** a STR3 do protocolo traz um termo que não está no quadro, e o quadro não tem ação a
  aplicar
- **THEN** `termos validar --gravar` regrava só as células de STR divergentes, relata a
  regravação, deixa o quadro idêntico e `documentos conferir` deixa de reprovar a STR3

#### Scenario: Ação no quadro também regenera
- **WHEN** o `--gravar` move um termo para a linha esperada e a STR da faceta muda
- **THEN** a STR é regravada na mesma execução, e o restante do protocolo fica idêntico

#### Scenario: Atribuição única violada
- **WHEN** `learning environment` consta do quadro de FCT2 e de FCT4 e se executa `termos
  validar --gravar`
- **THEN** a regeneração das STRs é recusada, a saída nomeia o termo e as duas facetas, o
  protocolo não muda e o código é REPROVADO

#### Scenario: Protocolo alterado durante a execução
- **WHEN** o arquivo do protocolo muda entre a leitura e a gravação da STR
- **THEN** nada é gravado no protocolo, a saída pede nova execução e o código é REPROVADO

### Requirement: Autoteste da seção e da regeneração das STRs
O autoteste SHALL provar, em cópia, que a STR divergente aparece na seção sem mudar o código
de saída; que `termos validar --gravar` a regenera sem ação no quadro; que a atribuição única
violada e a mudança do protocolo durante a execução impedem a gravação; e que `documentos
conferir` deixa de reprovar depois da regeneração.

#### Scenario: STR divergente sem ação no quadro
- **WHEN** o autoteste edita uma STR numa cópia e executa `termos validar` e `termos validar
  --gravar`
- **THEN** a listagem relata a diferença sem reprovar, o `--gravar` corrige a STR, e
  `documentos conferir` passa a aceitar a cópia

#### Scenario: Trava da atribuição única
- **WHEN** o autoteste injeta o mesmo termo em duas facetas e executa `termos validar
  --gravar`
- **THEN** a gravação é recusada, o protocolo da cópia fica idêntico e o caso falha se a
  recusa não ocorrer
