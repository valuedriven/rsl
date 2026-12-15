# controle-de-duplicatas Specification

## Purpose

Decidir quais registros recuperados são o mesmo estudo, retirar as repetições das coleções de
execução para uma coleção própria e fornecer a contagem de duplicatas que o fluxograma PRISMA
exige.

## Requirements

### Requirement: Identidade por identificador exato
A duplicata SHALL ser reconhecida pela chave de deduplicação: o DOI normalizado quando houver;
sem DOI, o título normalizado. O DOI normalizado SHALL ser o DOI em caixa baixa, sem o prefixo de
URL do DOI (`https://doi.org/`, `http://dx.doi.org/`) nem `doi:`, a mesma forma usada na junção
das sementes com o Zotero e na recuperação das sementes. Dois registros com DOI diferente MUST
NOT ser tratados como o mesmo estudo, ainda que o título coincida. Registro sem DOI e sem título
MUST NOT ser agrupado com outro; fica como registro distinto e é relatado.

#### Scenario: Mesmo DOI em duas bases
- **WHEN** a WoS e a Scopus trazem o mesmo DOI
- **THEN** os dois registros são o mesmo estudo, e o segundo é duplicata

#### Scenario: Mesmo DOI com e sem prefixo
- **WHEN** uma base traz `10.1111/EXSY.12246` e outra traz `https://doi.org/10.1111/exsy.12246`
- **THEN** os dois registros são o mesmo estudo, e o segundo é duplicata

#### Scenario: DOI com prefixo e semente sem prefixo
- **WHEN** a exportação traz `doi:10.1/a` e a semente tem `10.1/A`
- **THEN** a chave de deduplicação do registro é a mesma calculada para a semente

#### Scenario: Sem DOI, mesmo título
- **WHEN** dois registros não têm DOI e têm o mesmo título normalizado
- **THEN** são o mesmo estudo, e o segundo é duplicata

#### Scenario: Títulos iguais, DOIs diferentes
- **WHEN** dois registros têm o mesmo título e DOIs diferentes
- **THEN** não são fundidos, e o par fica como dois registros

#### Scenario: Sem DOI e sem título
- **WHEN** um registro não tem DOI nem título
- **THEN** ele não é agrupado com outro registro e o relato o nomeia

### Requirement: Corpus da deduplicação
O corpus da deduplicação SHALL ser o mesmo da derivação: só as execuções da versão ativa de
cada par base e expressão que o protocolo declara executada, com status válido e estado não
excluído. As execuções vencidas e expurgadas MUST NOT ser lidas, movidas nem contadas, e o
relato SHALL nomeá-las como deixadas de fora.

#### Scenario: Expressão de controle fora do corpus
- **WHEN** o mesmo estudo aparece na execução da executada e na da expressão de controle
- **THEN** a expressão de controle não é lida nem tocada no Zotero, o item da executada permanece, e os
  registros lidos da expressão de controle não entram na contagem dos únicos

#### Scenario: Versão vencida fora do corpus
- **WHEN** um par tem uma execução vencida e uma ativa, e o mesmo estudo aparece nas duas
- **THEN** a execução vencida não é lida nem tocada, e o relato a nomeia como deixada de fora

#### Scenario: Versão expurgada fora do corpus
- **WHEN** um par tem uma execução expurgada e uma ativa
- **THEN** a execução expurgada não é lida nem tocada, e o relato a nomeia como deixada de fora

### Requirement: Primeira ocorrência permanece
A ordem do corpus SHALL ser a das bases na tabela do protocolo e, dentro de cada base, a das
execuções no registro. Em cada grupo de registros com a mesma chave, a primeira ocorrência
SHALL permanecer na coleção da execução e as demais SHALL ser movidas para a coleção de
duplicatas.

#### Scenario: WoS antes da Scopus
- **WHEN** o mesmo estudo aparece na WoS e na Scopus
- **THEN** o item da WoS permanece e o da Scopus é movido

#### Scenario: Duas execuções da mesma base
- **WHEN** o mesmo estudo aparece em duas execuções da executada na WoS
- **THEN** o da execução registrada primeiro permanece e o da outra é movido

### Requirement: Duplicata movida, nunca apagada
A coleção de duplicatas SHALL ser a subcoleção `duplicatas` da coleção das buscas, criada
quando a primeira duplicata for movida. O item duplicado SHALL sair da coleção da execução e
entrar na coleção de duplicatas; ele MUST NOT ser apagado da biblioteca. O registro da
execução SHALL guardar a chave do item movido e a chave do item que permaneceu.

#### Scenario: Item movido
- **WHEN** um item da coleção da execução é duplicata
- **THEN** ele deixa de pertencer à coleção da execução e passa a pertencer à coleção de
  duplicatas, e a biblioteca continua com o item

#### Scenario: Coleção de duplicatas ausente
- **WHEN** não existe a subcoleção `duplicatas` e há duplicata a mover
- **THEN** o comando a cria antes do primeiro movimento

#### Scenario: Item referenciado noutra coleção
- **WHEN** o item duplicado também pertence a outra coleção
- **THEN** só a pertença à coleção da execução é retirada; as demais são preservadas

### Requirement: Mesclagem no Zotero
Quando o mesmo item pertence a mais de uma coleção de execução — mesclagem feita no Zotero —
, `corpus deduplicar` SHALL recusar com REPROVADO, nomear o item e as coleções, e MUST NOT
mover nem gravar. A coleção viva do Zotero não é o retrato de cada execução; as análises leem
o cache da exportação.

#### Scenario: Item mesclado
- **WHEN** dois itens do corpus têm a mesma chave de item em coleções de execução diferentes
- **THEN** o plano os marca como mesclados, o comando reprova e nada é movido ou gravado

#### Scenario: Ensaio seco de item mesclado
- **WHEN** `corpus deduplicar` é executado sem `--gravar` e há item mesclado
- **THEN** o relato nomeia o item e as coleções, e o comando reprova sem escrever

### Requirement: Contagem das duplicatas
O registro de cada execução SHALL guardar `duplicatas_removidas`, o número de itens dela
movidos. O relato SHALL calcular os registros únicos como a soma de `registros_lidos` menos a
soma de `duplicatas_removidas`, e SHALL declarar esse número como o que segue para a primeira
filtragem.

#### Scenario: Contagem depois do movimento
- **WHEN** `corpus deduplicar --gravar` move duplicatas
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
`corpus deduplicar` SHALL, sem `--gravar`, listar os grupos de duplicatas, o item que
permanece e o item que seria movido, sem escrever no Zotero nem no registro. Com `--gravar`,
SHALL aplicar os movimentos e gravar as contagens.

#### Scenario: Sem gravar
- **WHEN** `corpus deduplicar` é executado sem `--gravar`
- **THEN** o plano é impresso e nenhuma coleção e nenhuma entrada do registro mudam

#### Scenario: Com gravar
- **WHEN** `corpus deduplicar --gravar` é executado
- **THEN** os itens do plano são movidos e as contagens são gravadas

#### Scenario: Ajuda
- **WHEN** `corpus deduplicar -h` é executado
- **THEN** a ajuda mostra `--gravar` e diz que, sem ele, nada é gravado

### Requirement: Repetição sem mover de novo
Repetir `corpus deduplicar` SHALL ser idempotente: item já movido para a coleção de
duplicatas MUST NOT ser movido outra vez, e a contagem MUST NOT ser somada de novo.

#### Scenario: Segunda execução
- **WHEN** `corpus deduplicar --gravar` é executado duas vezes sem mudança no Zotero
- **THEN** a segunda execução não move item algum e as contagens permanecem as da primeira

### Requirement: Conferência depois da deduplicação
Depois de `corpus deduplicar --gravar`, a conferência SHALL reprovar, com REPROVADO, se duas
entradas das coleções de execução ainda tiverem a mesma chave. A reprovação SHALL nomear as
duas entradas e as coleções.

#### Scenario: Repetição remanescente
- **WHEN** dois itens das coleções de execução continuam com o mesmo DOI
- **THEN** a conferência reprova e nomeia os dois itens

#### Scenario: Par duvidoso mantido
- **WHEN** dois registros têm o mesmo título e DOIs diferentes
- **THEN** a conferência não os reprova como duplicata

### Requirement: Duplicatas preservadas no expurgo das versões vencidas
A subcoleção `duplicatas` MUST NOT ser movida para `obsoletas` nem apagada por `buscas
expurgar`. O item que ela guarda MUST ser preservado, ainda que também pertença a coleção de
execução vencida, porque a reobtenção da versão ativa depende dele.

#### Scenario: Coleção de duplicatas intocada
- **WHEN** `buscas expurgar --gravar` apaga as coleções vencidas
- **THEN** `duplicatas` continua na coleção das buscas, com os itens que tinha

#### Scenario: Duplicata compartilhada com coleção vencida
- **WHEN** um item está em `duplicatas` e numa coleção vencida a expurgar
- **THEN** o item permanece na biblioteca, e o relato nomeia `duplicatas`

### Requirement: Autoteste prova a normalização da chave
O autoteste SHALL provar, com registros sintéticos, que o DOI com prefixo de URL e com `doi:` dá a
mesma chave do DOI sem prefixo, e que, se a chave voltasse a comparar só em caixa baixa, o caso
falharia.

#### Scenario: Normalização desligada
- **WHEN** o autoteste troca a normalização da chave por caixa baixa apenas
- **THEN** o caso do mesmo DOI com e sem prefixo falha
