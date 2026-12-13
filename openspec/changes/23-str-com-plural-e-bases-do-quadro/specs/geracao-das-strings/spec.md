## MODIFIED Requirements

### Requirement: STR é a união do quadro da faceta
A STR esperada de uma faceta SHALL conter todo termo das linhas `livre`, `descritores` e
`relacionados` do quadro dessa faceta, nos idiomas do quadro, uma única vez, exceto o
subsumido, e as formas de plural desses termos (requisito "STR traz o plural por regra").
A STR é transformação básica do QT para validação visual e para o ensaio, e não é string
executável: ela MUST NOT aplicar singularização, variante de padrão, ordenação operacional
nem sintaxe de base. A ordem SHALL ser a dos idiomas do quadro; dentro do idioma, a das
linhas (termo livre, descritores correspondentes, termos sinônimos ou relacionados); dentro
da linha, a do QT.

#### Scenario: Termo acrescentado ao quadro
- **WHEN** o pesquisador acrescenta `taxonomía facetada` à linha "Termo livre" do QT1, em es
- **THEN** a STR esperada de FCT1 contém `"taxonomía facetada"` na posição dos termos es da
  linha "Termo livre"

#### Scenario: Termo retirado do quadro
- **WHEN** `practice` sai do QT3
- **THEN** a STR esperada de FCT3 não contém `"practice"`

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta das colunas pt e es do QT2
- **THEN** a STR esperada contém `"educacional"` uma vez

#### Scenario: Termo em duplicidade na STR do protocolo
- **WHEN** a STR1 do protocolo traz `"ontology"` duas vezes, e os demais termos são os da
  STR esperada
- **THEN** `protocolo validar --expressoes` e `expressoes gerar` reprovam a STR1 com a mesma mensagem, que diz
  `'ontology'` em DUPLICIDADE e o número de ocorrências; e `expressoes gerar --gravar` grava a
  STR com o termo uma vez

#### Scenario: Termo reclassificado
- **WHEN** `ontology` passa da linha "Termo livre" para "Descritores correspondentes" do QT1
- **THEN** a STR esperada de FCT1 tem os mesmos termos, e `ontology` muda de posição

#### Scenario: Termo em sinônimos ou relacionados
- **WHEN** `thesauri` está na linha "Termos sinônimos ou relacionados" do QT1, em `en`
- **THEN** a STR esperada de FCT1 contém `"thesauri"` na posição dos termos `en` da linha
  "Termos sinônimos ou relacionados"

#### Scenario: Termo de sinônimos ou relacionados posto na STR
- **WHEN** a STR1 do protocolo traz `"thesauri"`, que está na linha "Termos sinônimos ou
  relacionados" do QT1, em `en`
- **THEN** `protocolo validar --expressoes` não reprova por esse termo: a STR é a união dos três blocos

#### Scenario: Sinônimo ausente da STR
- **WHEN** a STR1 do protocolo não traz `"thesauri"`, que está na linha "Termos sinônimos ou
  relacionados" do QT1, em `en`
- **THEN** `protocolo validar --expressoes` reprova a STR1, dizendo que o termo da linha de sinônimos
  está ausente, e `expressoes gerar --gravar` grava a STR com ele

#### Scenario: STR visual não singulariza
- **WHEN** o QT3 traz `práticas educacionais` e a STR3 é gerada
- **THEN** a STR3 contém `"práticas educacionais"` como está no QT e não contém
  `"prática educacional"`

#### Scenario: STR visual não deriva padrão
- **WHEN** o QT3 traz `prática educacional` e a STR3 é gerada
- **THEN** a STR3 contém `"prática educacional"` e não contém `"prática de ensino"` nem
  `"educational practice"`

## ADDED Requirements

### Requirement: STR traz o plural por regra
Cada termo da STR SHALL vir seguido das suas formas de plural, pela regra regular do idioma
ou pela contagem declarada no arquivo de termos (`flexao-dos-termos`). O termo não contável
MUST NOT ganhar forma. A forma que já consta da STR MUST NOT se repetir, e o termo subsumido
MUST NOT entrar por meio do seu plural.

#### Scenario: Locução no singular
- **WHEN** o QT2 traz `trilha de aprendizagem` em pt, sem exceção declarada
- **THEN** a STR2 esperada traz `"trilhas de aprendizagem"` logo depois de
  `"trilha de aprendizagem"`

#### Scenario: Plural já no quadro
- **WHEN** o QT1 traz `thesaurus` e `thesauri`, e o arquivo de termos declara `thesauri` como
  plural de `thesaurus`
- **THEN** a STR1 esperada traz `"thesauri"` uma única vez

#### Scenario: Não contável
- **WHEN** o arquivo de termos declara `educação` como não contável
- **THEN** a STR2 esperada traz `"educação"` sem forma de plural

#### Scenario: Plural de subsumido
- **WHEN** o QT1 traz `ontology` e `domain ontology`
- **THEN** a STR1 esperada traz `"ontologies"` e não traz `"domain ontology"` nem
  `"domain ontologies"`

#### Scenario: STR sem plural no protocolo
- **WHEN** a STR2 do protocolo não traz `"trilhas de aprendizagem"`, e o QT2 traz
  `trilha de aprendizagem`
- **THEN** `protocolo validar --expressoes` reprova a STR2, dizendo que o termo está ausente,
  e `expressoes gerar --gravar` grava a STR com ele

### Requirement: Plural indecidível reprova a geração da STR
O termo da STR cujo plural a regra não decide, sem exceção declarada, MUST reprovar
`expressoes gerar` e `protocolo validar --expressoes`, nomeando a faceta, o termo, o idioma e
o motivo. `expressoes gerar --gravar` MUST NOT gravar enquanto houver termo indecidível.

#### Scenario: Locução com preposição em inglês
- **WHEN** o QT1 traz `body of knowledge` em en e o arquivo de termos não declara contagem
  para ele
- **THEN** `expressoes gerar` reprova, nomeando FCT1, `body of knowledge`, en e a locução com
  preposição, e `--gravar` não grava

#### Scenario: Exceção declarada
- **WHEN** o arquivo de termos declara a contagem de `body of knowledge` em en
- **THEN** `expressoes gerar` não reprova por esse termo, e a STR1 esperada traz as formas
  declaradas
