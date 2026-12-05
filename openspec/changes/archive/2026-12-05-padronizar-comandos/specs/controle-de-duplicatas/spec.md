# Spec Delta

## MODIFIED Requirements

### Requirement: Mesclagem no Zotero
Quando o mesmo item pertence a mais de uma coleção de execução — mesclagem feita no Zotero —
, `registros deduplicar` SHALL recusar com REPROVADO, nomear o item e as coleções, e MUST NOT
mover nem gravar. A coleção viva do Zotero não é o retrato de cada execução; as análises leem
o cache da exportação.

#### Scenario: Item mesclado
- **WHEN** dois itens do corpus têm a mesma chave de item em coleções de execução diferentes
- **THEN** o plano os marca como mesclados, o comando reprova e nada é movido ou gravado

#### Scenario: Ensaio seco de item mesclado
- **WHEN** `registros deduplicar` é executado sem `--gravar` e há item mesclado
- **THEN** o relato nomeia o item e as coleções, e o comando reprova sem escrever

### Requirement: Contagem das duplicatas
O registro de cada execução SHALL guardar `duplicatas_removidas`, o número de itens dela
movidos. O relato SHALL calcular os registros únicos como a soma de `registros_lidos` menos a
soma de `duplicatas_removidas`, e SHALL declarar esse número como o que segue para a primeira
filtragem.

#### Scenario: Contagem depois do movimento
- **WHEN** `registros deduplicar --gravar` move duplicatas
- **THEN** o relato impresso ao fim traz as removidas já gravadas, e não as anteriores ao
  movimento

#### Scenario: Contagem por execução
- **WHEN** duas execuções movem, respectivamente, 3 e 5 duplicatas
- **THEN** o relato soma 8 removidas e subtrai 8 do total lido

#### Scenario: Nenhuma duplicata
- **WHEN** nenhum par tem a mesma chave
- **THEN** `duplicatas_removidas` é zero em todas as execuções e os únicos são iguais aos
  lidos

### Requirement: Ensaio seco por padrão
`registros deduplicar` SHALL, sem `--gravar`, listar os grupos de duplicatas, o item que
permanece e o item que seria movido, sem escrever no Zotero nem no registro. Com `--gravar`,
SHALL aplicar os movimentos e gravar as contagens.

#### Scenario: Sem gravar
- **WHEN** `registros deduplicar` é executado sem `--gravar`
- **THEN** o plano é impresso e nenhuma coleção e nenhuma entrada do registro mudam

#### Scenario: Com gravar
- **WHEN** `registros deduplicar --gravar` é executado
- **THEN** os itens do plano são movidos e as contagens são gravadas

#### Scenario: Ajuda
- **WHEN** `registros deduplicar -h` é executado
- **THEN** a ajuda mostra `--gravar` e diz que, sem ele, nada é gravado

### Requirement: Repetição sem mover de novo
Repetir `registros deduplicar` SHALL ser idempotente: item já movido para a coleção de
duplicatas MUST NOT ser movido outra vez, e a contagem MUST NOT ser somada de novo.

#### Scenario: Segunda execução
- **WHEN** `registros deduplicar --gravar` é executado duas vezes sem mudança no Zotero
- **THEN** a segunda execução não move item algum e as contagens permanecem as da primeira

### Requirement: Conferência depois da deduplicação
Depois de `registros deduplicar --gravar`, a conferência SHALL reprovar, com REPROVADO, se duas
entradas das coleções de execução ainda tiverem a mesma chave. A reprovação SHALL nomear as
duas entradas e as coleções.

#### Scenario: Repetição remanescente
- **WHEN** dois itens das coleções de execução continuam com o mesmo DOI
- **THEN** a conferência reprova e nomeia os dois itens

#### Scenario: Par duvidoso mantido
- **WHEN** dois registros têm o mesmo título e DOIs diferentes
- **THEN** a conferência não os reprova como duplicata
