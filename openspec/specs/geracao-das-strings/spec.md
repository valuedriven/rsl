# geracao-das-strings Specification

## Purpose

Calcular as strings de busca por faceta (STR) a partir do quadro terminológico do protocolo,
de modo que a STR seja reprodutível a partir do quadro e não divirja dele sem reprovar.

## Requirements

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
- **WHEN** o pesquisador acrescenta `taxonomía facetada` à linha "Termo livre" do quadro da faceta dos artefatos de representação e organização do conhecimento, em es
- **THEN** a STR esperada da faceta dos artefatos de representação e organização do conhecimento contém `"taxonomía facetada"` na posição dos termos es da
  linha "Termo livre"

#### Scenario: Termo retirado do quadro
- **WHEN** `practice` sai do quadro da faceta das práticas do processo de ensino-aprendizagem
- **THEN** a STR esperada da faceta das práticas do processo de ensino-aprendizagem não contém `"practice"`

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta das colunas pt e es do quadro da faceta do domínio educacional
- **THEN** a STR esperada contém `"educacional"` uma vez

#### Scenario: Termo em duplicidade na STR do protocolo
- **WHEN** a STR da faceta dos artefatos de representação e organização do conhecimento no protocolo traz `"ontology"` duas vezes, e os demais termos são os da
  STR esperada
- **THEN** `protocolo validar --expressoes` e `expressoes gerar` reprovam a STR da faceta dos artefatos de representação e organização do conhecimento com a mesma mensagem, que diz
  `'ontology'` em DUPLICIDADE e o número de ocorrências; e `expressoes gerar --gravar` grava a
  STR com o termo uma vez

#### Scenario: Termo reclassificado
- **WHEN** `ontology` passa da linha "Termo livre" para "Descritores correspondentes" do quadro da faceta dos artefatos de representação e organização do conhecimento
- **THEN** a STR esperada da faceta dos artefatos de representação e organização do conhecimento tem os mesmos termos, e `ontology` muda de posição

#### Scenario: Termo em sinônimos ou relacionados
- **WHEN** `thesauri` está na linha "Termos sinônimos ou relacionados" do quadro da faceta dos artefatos de representação e organização do conhecimento, em `en`
- **THEN** a STR esperada da faceta dos artefatos de representação e organização do conhecimento contém `"thesauri"` na posição dos termos `en` da linha
  "Termos sinônimos ou relacionados"

#### Scenario: Termo de sinônimos ou relacionados posto na STR
- **WHEN** a STR da faceta dos artefatos de representação e organização do conhecimento no protocolo traz `"thesauri"`, que está na linha "Termos sinônimos ou
  relacionados" do quadro da faceta dos artefatos de representação e organização do conhecimento, em `en`
- **THEN** `protocolo validar --expressoes` não reprova por esse termo: a STR é a união dos três blocos

#### Scenario: Sinônimo ausente da STR
- **WHEN** a STR da faceta dos artefatos de representação e organização do conhecimento no protocolo não traz `"thesauri"`, que está na linha "Termos sinônimos ou
  relacionados" do quadro da faceta dos artefatos de representação e organização do conhecimento, em `en`
- **THEN** `protocolo validar --expressoes` reprova a STR da faceta dos artefatos de representação e organização do conhecimento, dizendo que o termo da linha de sinônimos
  está ausente, e `expressoes gerar --gravar` grava a STR com ele

#### Scenario: STR visual não singulariza
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem traz `práticas educacionais` e a STR da faceta das práticas do processo de ensino-aprendizagem é gerada
- **THEN** a STR da faceta das práticas do processo de ensino-aprendizagem contém `"práticas educacionais"` como está no QT e não contém
  `"prática educacional"`

#### Scenario: STR visual não deriva padrão
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem traz `prática educacional` e a STR da faceta das práticas do processo de ensino-aprendizagem é gerada
- **THEN** a STR da faceta das práticas do processo de ensino-aprendizagem contém `"prática educacional"` e não contém `"prática de ensino"` nem
  `"educational practice"`

### Requirement: Termo subsumido sai da STR
Um termo SHALL ficar fora da STR quando outro termo da mesma STR estiver contido nele como
sequência contígua de palavras inteiras, com a mesma grafia, acentos e hífen inclusive. A
subsunção MUST NOT admitir flexão, troca de acento nem separação de hífen.

#### Scenario: Locução contida
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento tem `ontology` e `domain ontology`
- **THEN** a STR esperada contém `"ontology"` e não contém `"domain ontology"`

#### Scenario: Hífen não é separador
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento tem `ontology` e `ontology-based modeling`
- **THEN** `"ontology-based modeling"` permanece na STR esperada

#### Scenario: Acento distingue
- **WHEN** o quadro de uma faceta tem `ontologia` e `ontología de dominio`, sem `ontología`
- **THEN** `"ontología de dominio"` permanece na STR esperada

#### Scenario: Flexão não subsume
- **WHEN** o quadro tem `thesaurus` e `thesauri`
- **THEN** os dois permanecem na STR esperada

### Requirement: Geração exibe antes de gravar
`expressoes gerar` SHALL exibir, por faceta, os termos que a STR esperada acrescenta e retira
em relação à STR do protocolo, e os subsumidos com o termo que os subsume, sem gravar. Com
`--gravar`, MUST reescrever só o campo `string` de cada entrada de "Strings de busca por faceta", em
`[protocolo] expressoes`, e nenhum outro trecho dos arquivos do protocolo.

#### Scenario: Ensaio
- **WHEN** se executa `python3 -m rsl expressoes gerar` com a STR da faceta das práticas do processo de ensino-aprendizagem diferente da esperada
- **THEN** a saída lista, para a faceta das práticas do processo de ensino-aprendizagem, os termos a acrescentar e a retirar; o protocolo não
  muda, e o código é REPROVADO

#### Scenario: Ensaio sem diferença
- **WHEN** todas as STRs são iguais às esperadas
- **THEN** a saída diz que não há diferença, e o código é OK

#### Scenario: Gravação
- **WHEN** se executa `python3 -m rsl expressoes gerar --gravar`
- **THEN** as entradas de STR do protocolo passam a conter as STRs esperadas; o restante do
  arquivo e os demais arquivos do protocolo ficam idênticos, byte a byte; e `rsl protocolo validar --expressoes` não reprova por STR divergente

#### Scenario: Gravação interrompida
- **WHEN** a gravação falha antes de terminar
- **THEN** o protocolo anterior permanece intacto

### Requirement: Protocolo ilegível não é gravado
`expressoes gerar` MUST NOT gravar quando a leitura do protocolo reprova, nem quando o quadro
tem termo em mais de uma faceta. Nesses casos, SHALL sair com o código da reprovação, sem
tocar no arquivo.

#### Scenario: Atribuição única violada
- **WHEN** `learning environment` consta dos quadros da faceta do domínio educacional e da faceta dos fatores situacionais e se executa `expressoes
  gerar --gravar`
- **THEN** a saída nomeia o termo e as duas facetas, o código é REPROVADO, e o protocolo não
  muda

### Requirement: Autoteste prova a geração e a recusa
O autoteste SHALL provar, numa cópia, que a STR editada à mão é reprovada por `protocolo validar --expressoes`;
que a gravação produz STR igual à esperada e preserva o restante do arquivo; que termo em
duas facetas impede a gravação; e que termo das três linhas do QT entra na STR, inclusive o
da linha "Termos sinônimos ou relacionados".

#### Scenario: STR editada à mão
- **WHEN** o autoteste acrescenta a uma cópia da STR da faceta dos artefatos de representação e organização do conhecimento um termo que não está no quadro
- **THEN** `protocolo validar --expressoes` reprova com REPROVADO, e o autoteste falha se não reprovar

#### Scenario: Sinônimo ausente da STR
- **WHEN** o autoteste retira da cópia da STR da faceta dos artefatos de representação e organização do conhecimento um termo que está na linha "Termos sinônimos
  ou relacionados" do quadro da faceta dos artefatos de representação e organização do conhecimento
- **THEN** `protocolo validar --expressoes` reprova com REPROVADO, e o autoteste falha se não reprovar

#### Scenario: Sinônimo na STR
- **WHEN** a cópia da STR da faceta dos artefatos de representação e organização do conhecimento traz o termo da linha "Termos sinônimos ou relacionados" do quadro da faceta dos artefatos de representação e organização do conhecimento
- **THEN** `protocolo validar --expressoes` não reprova por esse termo

### Requirement: STR traz o plural por regra
Cada termo da STR SHALL vir seguido das suas formas de plural, pela regra regular do idioma
ou pela contagem declarada no arquivo de termos (`flexao-dos-termos`). O termo não contável
MUST NOT ganhar forma. A forma que já consta da STR MUST NOT se repetir, e o termo subsumido
MUST NOT entrar por meio do seu plural.

#### Scenario: Locução no singular
- **WHEN** o quadro da faceta do domínio educacional traz `trilha de aprendizagem` em pt, sem exceção declarada
- **THEN** a STR da faceta do domínio educacional esperada traz `"trilhas de aprendizagem"` logo depois de
  `"trilha de aprendizagem"`

#### Scenario: Plural já no quadro
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento traz `thesaurus` e `thesauri`, e o arquivo de termos declara `thesauri` como
  plural de `thesaurus`
- **THEN** a STR da faceta dos artefatos de representação e organização do conhecimento esperada traz `"thesauri"` uma única vez

#### Scenario: Não contável
- **WHEN** o arquivo de termos declara `educação` como não contável
- **THEN** a STR da faceta do domínio educacional esperada traz `"educação"` sem forma de plural

#### Scenario: Plural de subsumido
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento traz `ontology` e `domain ontology`
- **THEN** a STR da faceta dos artefatos de representação e organização do conhecimento esperada traz `"ontologies"` e não traz `"domain ontology"` nem
  `"domain ontologies"`

#### Scenario: STR sem plural no protocolo
- **WHEN** a STR da faceta do domínio educacional no protocolo não traz `"trilhas de aprendizagem"`, e o quadro da faceta do domínio educacional traz
  `trilha de aprendizagem`
- **THEN** `protocolo validar --expressoes` reprova a STR da faceta do domínio educacional, dizendo que o termo está ausente,
  e `expressoes gerar --gravar` grava a STR com ele

### Requirement: Plural indecidível reprova a geração da STR
O termo da STR cujo plural a regra não decide, sem exceção declarada, MUST reprovar
`expressoes gerar` e `protocolo validar --expressoes`, nomeando a faceta, o termo, o idioma e
o motivo. `expressoes gerar --gravar` MUST NOT gravar enquanto houver termo indecidível.

#### Scenario: Locução com preposição em inglês
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento traz `body of knowledge` em en e o arquivo de termos não declara contagem
  para ele
- **THEN** `expressoes gerar` reprova, nomeando a faceta dos artefatos de representação e organização do conhecimento, `body of knowledge`, en e a locução com
  preposição, e `--gravar` não grava

#### Scenario: Exceção declarada
- **WHEN** o arquivo de termos declara a contagem de `body of knowledge` em en
- **THEN** `expressoes gerar` não reprova por esse termo, e a STR da faceta dos artefatos de representação e organização do conhecimento esperada traz as formas
  declaradas

### Requirement: STR de exclusão
Com termo em `[excluidos]`, a STR esperada de exclusão, de id `STRX` e `faceta = "excluidos"`,
SHALL conter todo termo da seção, nos idiomas do quadro, uma única vez, com as formas de plural
(requisito "STR traz o plural por regra"), na ordem dos idiomas do quadro e, dentro do idioma,
na ordem da seção. Ela segue as regras da STR visual de faceta e SHALL ser conferida e gravada
como as demais, por `protocolo validar --expressoes` e por `expressoes gerar`. Sem termo
excluído, a STR de exclusão MUST NOT existir, e a STRX gravada reprova, com a ação de regravar
as strings.

#### Scenario: Termo excluído acrescentado
- **WHEN** o pesquisador acrescenta `child rearing` a `[excluidos]`, em `en`
- **THEN** `expressoes gerar` mostra a STRX a acrescentar, com `"child rearing"`, e
  `expressoes gerar --gravar` a grava

#### Scenario: Seção esvaziada
- **WHEN** `[excluidos]` fica vazia e o arquivo de expressões ainda traz a STRX
- **THEN** `protocolo validar --expressoes` reprova, nomeando a STRX a retirar

### Requirement: Exclusão em toda expressão do protocolo
Com a STR de exclusão presente, toda expressão do protocolo, geral ou complementar, SHALL
valer como a sua composição seguida de `AND NOT (STRX)`. A exclusão é implícita: a
`composicao` gravada MUST NOT citar a STRX, e a que a cita reprova com PROTOCOLO_ILEGIVEL,
nomeando a expressão. A leitura legível do protocolo e o relato SHALL mostrar a exclusão
junto de cada expressão.

#### Scenario: Exclusão na geral e nas complementares
- **WHEN** a STRX existe, a geral é a conjunção das STRs de duas facetas e uma complementar acrescenta a STR de uma terceira
- **THEN** a geral vale como a conjunção dessas STRs seguida de `AND NOT (STRX)`, e a complementar como a dela com a terceira STR e `AND NOT (STRX)`

#### Scenario: Composição cita a STRX
- **WHEN** a composição de uma expressão traz `AND NOT STRX`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a expressão e dizendo que a exclusão
  é aplicada pela geração
