## ADDED Requirements

### Requirement: Perda definida pela restrição às complementares
A perda da restrição de uma base SHALL ser o conjunto dos registros únicos da geral da base,
chaveados como na deduplicação, que o casamento local, com o vocabulário da base, não põe em
nenhuma complementar. É o que a geral perderia se fosse restrita à união das
complementares. A perda MUST ser calculada sobre a exportação da geral, sem execução própria
na base. Cada registro da amostra SHALL ser casado com esse conjunto pela chave; linha da
amostra sem par sai com DADOS, sem gravar.

#### Scenario: Amostra da perda da restrição
- **WHEN** a geral da Scopus tem 1.000 registros únicos, dos quais o casamento local põe 400 em
  alguma complementar
- **THEN** a perda tem 600 registros, a amostra é tirada deles, e cada linha da amostra se
  casa com um registro da exportação da geral, com título, resumo e palavras-chave

#### Scenario: Registro em uma complementar
- **WHEN** um registro da geral satisfaz, pelo casamento local, a composição de uma complementar
- **THEN** ele não entra na perda nem na amostra

### Requirement: Elegibilidade coerente com a geral
Entrada com `elegivel = "yes"` e todas as facetas do protocolo classificadas SHALL satisfazer,
com as facetas `true`, a composição da geral do protocolo. Caso contrário,
`indicadores medir --sensibilidade`, `indicadores diagnosticar --sensibilidade`,
`indicadores simular --sensibilidade` e o relatório de indicadores MUST sair com DADOS,
nomeando a chave, a geral e as facetas, sem gravar. Entrada com facetas incompletas não
é conferida.

#### Scenario: Elegível sem âncora
- **WHEN** a geral exige FCT1 e FCT2 e uma entrada traz `elegivel = "yes"` e
  `facetas = { FCT1 = true, FCT2 = false, FCT3 = false, FCT4 = false }`
- **THEN** o comando sai com DADOS, nomeando a chave, a geral e as facetas

#### Scenario: Elegível sem prática nem fator
- **WHEN** a entrada traz `elegivel = "yes"` e `facetas = { FCT1 = true, FCT2 = true,
  FCT3 = false, FCT4 = false }`
- **THEN** a entrada é aceita

### Requirement: Simulação da restrição ampliada
`indicadores simular --sensibilidade --base <base>` SHALL exigir `--termo FCTn TERMO`, repetível,
e simular a restrição com os termos acrescentados à faceta não âncora indicada, casando-os
localmente, com as suas formas de número, nos registros da perda. SHALL relatar, para o
conjunto e para cada termo, os elegíveis da amostra que passariam à restrição (com o
intervalo de Wilson), os não elegíveis e os registros da perda acrescentados à restrição.

#### Scenario: Conjunto de termos simulados
- **WHEN** se executa `indicadores simular --sensibilidade --base scopus --termo FCT3 curriculum --termo FCT3 "learning system"`
- **THEN** o relato traz os elegíveis da amostra que passariam à restrição, os não elegíveis e
  os registros acrescentados, para o conjunto e para cada termo, e `learning system` conta
  também os registros com `learning systems`

#### Scenario: Âncora recusada na simulação
- **WHEN** se passa `--termo FCT1 ontology`
- **THEN** o comando sai com USO: a perda está dentro das âncoras da geral, e ampliar
  âncora não se simula sobre ela

#### Scenario: Faceta inexistente na simulação
- **WHEN** se passa `--termo FCT9 x`
- **THEN** o comando sai com USO, nomeando as facetas não âncora do protocolo

#### Scenario: Simulação sem termo dado
- **WHEN** se executa `indicadores simular --sensibilidade --base scopus` sem `--termo`
- **THEN** a saída tem o código USO, nada é lido nem gravado, e a mensagem remete a
  `indicadores diagnosticar --sensibilidade` para a análise da perda

### Requirement: Perda da restrição recusa execução defasada
`indicadores medir --sensibilidade` MUST recusar com REPROVADO a base em que alguma execução lida
da geral está defasada: texto registrado diferente do texto vigente da expressão na fonte da
base, ou sem texto registrado. A recusa SHALL vir antes de qualquer gravação e nomear base,
expressão, execução e motivo, com a ação que a corrige. Sem base, as demais bases SHALL ser
processadas, e o código de saída é o mais grave.

#### Scenario: Geral com texto anterior
- **WHEN** a geral da Scopus está registrada com o texto de antes da mudança das STRs e se
  executa `indicadores medir --sensibilidade --base scopus`
- **THEN** o comando sai com REPROVADO, nomeia a Scopus, a geral, a execução e o motivo "texto
  diferente do vigente", remete à reexecução e à importação, e não imprime a perda nem a
  fração elegível

#### Scenario: Classificação preservada na recusa da perda
- **WHEN** a recusa acontece e o arquivo de `[execucao] sensibilidade` da Scopus tem entradas classificadas
- **THEN** o arquivo fica byte a byte como estava, e a leitura e a perda em `[saidas]` não são
  regravadas

#### Scenario: Geral sem texto registrado
- **WHEN** uma execução da geral da WoS não tem texto registrado
- **THEN** o comando sai com REPROVADO, com o motivo "sem texto registrado"

#### Scenario: Uma base defasada entre outras
- **WHEN** a WoS está vigente, a Scopus está defasada e se executa `indicadores medir --sensibilidade` sem base
- **THEN** a WoS é medida e gravada normalmente, a Scopus é recusada, e o comando sai com
  REPROVADO

#### Scenario: Geral vigente
- **WHEN** as execuções da geral da base têm o texto vigente
- **THEN** a perda é medida e a amostra é gravada

### Requirement: Autoteste prova a recusa da defasagem na perda da restrição
O autoteste SHALL provar, com exportações sintéticas, que `indicadores medir --sensibilidade`,
`indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` recusam a
execução defasada da geral e a sem texto, sem gravar, e que aceitam a vigente; cada caso
MUST falhar com a guarda desligada.

#### Scenario: Guarda da defasagem desligada
- **WHEN** a guarda da defasagem é desligada
- **THEN** o caso da execução com texto diferente do vigente falha, porque o comando grava o
  arquivo de sensibilidade

### Requirement: Entrada da análise da perda da restrição
`indicadores diagnosticar --sensibilidade --base <base>` e `indicadores simular --sensibilidade --base <base>`
SHALL ler a amostra classificada de `[execucao] sensibilidade` da base e as exportações
registradas da geral. Amostra com linha sem `elegivel`, base sem a geral registrada,
protocolo sem expressão complementar ou arquivo de sensibilidade ausente saem com DADOS, sem
gravar, nomeando o que falta.

#### Scenario: Amostra da perda incompleta
- **WHEN** 4 das 53 linhas da amostra da Scopus estão classificadas
- **THEN** o comando sai com DADOS, informando 4 de 53 e remetendo à classificação

#### Scenario: Geral não registrada
- **WHEN** a base não tem execução registrada da geral
- **THEN** o comando sai com DADOS, nomeando a geral e a base

#### Scenario: Protocolo sem complementar
- **WHEN** uma cópia do protocolo não tem expressão complementar
- **THEN** o comando sai com DADOS: sem complementar não há restrição nem perda

#### Scenario: Arquivo da perda fora do caminho
- **WHEN** existe arquivo de sensibilidade da Scopus fora do caminho de
  `[execucao] sensibilidade` e não existe o arquivo desse caminho
- **THEN** o comando sai com DADOS, nomeando o caminho de `[execucao] sensibilidade`, e não lê
  o arquivo que está fora dele

## MODIFIED Requirements

### Requirement: Facetas reconhecidas na amostra
`indicadores diagnosticar --sensibilidade` SHALL relatar, para os elegíveis e para os não
elegíveis da amostra, quantos registros o casamento local reconhece em cada faceta âncora e
quantos a classificação marca `true` em cada faceta não âncora. Entrada classificada com faceta
não âncora `true` SHALL ser listada como divergência do casamento local, com a chave e as
facetas: o pesquisador viu a faceta que o vocabulário da base não reconheceu.

#### Scenario: Elegíveis sem faceta não âncora
- **WHEN** nenhum dos 30 elegíveis tem FCT3 nem FCT4 `true` na classificação
- **THEN** o relato traz zero elegíveis com FCT3 ou FCT4, e nenhuma divergência

#### Scenario: Divergência do casamento local
- **WHEN** um elegível da perda tem `FCT3 = true` na classificação
- **THEN** ele é listado como divergência, com a chave e a faceta

### Requirement: Termos candidatos
`indicadores diagnosticar --sensibilidade` SHALL listar como candidatos as palavras-chave, normalizadas, dos
registros elegíveis da amostra, menos as que algum termo de faceta não âncora da base
reconhece e as iguais, inteiras, a um termo de faceta âncora. Para cada candidato, SHALL
informar os elegíveis e os não elegíveis da amostra que ele alcança e os registros da perda
que acrescentaria à restrição, em ordem decrescente de elegíveis e crescente de acréscimo.

#### Scenario: Candidato da amostra
- **WHEN** `curriculum` é palavra-chave de 3 elegíveis, aparece no título, resumo ou
  palavras-chave de 4 elegíveis e de 1 não elegível, e de 60 registros da perda
- **THEN** a linha de `curriculum` traz 4 elegíveis, 1 não elegível e acréscimo de 60

#### Scenario: Palavra-chave reconhecida por faceta não âncora
- **WHEN** uma palavra-chave de elegível é reconhecida por termo de FCT3 ou FCT4 da base
- **THEN** ela não é candidata

#### Scenario: Palavra-chave igual a termo de âncora
- **WHEN** a palavra-chave de elegível é `ontologies`, e `ontology` é termo de FCT1, com as
  formas de número da base
- **THEN** ela não é candidata

#### Scenario: Palavra-chave que contém termo de âncora
- **WHEN** a palavra-chave de elegível é `distance education`, `education` é termo de FCT2,
  e nenhum termo de FCT3 nem de FCT4 a reconhece
- **THEN** ela é candidata

#### Scenario: Excluídas listadas à parte
- **WHEN** a análise exclui palavras-chave de elegíveis
- **THEN** o relato lista cada uma, com o motivo: a faceta não âncora que a reconhece ou a
  faceta âncora de cujo termo ela é igual

#### Scenario: Registro sem palavras-chave
- **WHEN** elegíveis da amostra não têm palavras-chave na exportação
- **THEN** o relato informa quantos são, porque eles não contribuem candidatos

### Requirement: Autoteste prova a análise
O autoteste SHALL provar, com exportações sintéticas da geral e uma amostra classificada, o
cálculo da perda pela restrição, o casamento da amostra, a exclusão de candidato reconhecido
por faceta não âncora ou igual a termo de âncora, a permanência do que só contém termo de
âncora, o agrupamento por formas de número, a contagem da simulação e a recusa por amostra
incompleta.

#### Scenario: Candidato do vocabulário de volta
- **WHEN** a exclusão de palavra-chave já reconhecida pelo vocabulário é desligada
- **THEN** o autoteste falha no caso do candidato já no vocabulário

#### Scenario: Exclusão por conter termo de âncora de volta
- **WHEN** a exclusão volta a valer para palavra-chave que só contém termo de âncora
- **THEN** o autoteste falha no caso da palavra-chave composta com termo de âncora

#### Scenario: Formas de número desligadas
- **WHEN** o alcance do candidato e do termo simulado passa a usar só a grafia dada
- **THEN** o autoteste falha no caso do agrupamento e nos casos de acréscimo

#### Scenario: Simulação fora da perda
- **WHEN** a simulação passa a contar como acréscimo registros que já estão na restrição
- **THEN** o autoteste falha no caso da contagem da simulação

### Requirement: Simulação recusa execução defasada
`indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` MUST recusar com REPROVADO, antes de
qualquer gravação, a base em que alguma execução lida da geral está defasada, pelo mesmo
critério e com o mesmo relato de `indicadores medir --sensibilidade`.

#### Scenario: Perda de execução antiga
- **WHEN** a amostra da Scopus está classificada e a geral registrada tem texto diferente do
  vigente
- **THEN** `indicadores diagnosticar --sensibilidade --base scopus` sai com REPROVADO, nomeando a execução e o
  motivo, e não grava a saída de `[saidas] candidatos` da Scopus

#### Scenario: Recusa antes da amostra
- **WHEN** a execução está defasada e a amostra está incompleta
- **THEN** o comando sai com REPROVADO pela defasagem, sem chegar a ler a amostra

## REMOVED Requirements

### Requirement: Perda definida pela expressão de controle e pela executada
**Reason**: Não há expressão de controle; a perda passa a ser a da restrição às específicas.
**Migration**: "Perda definida pela restrição às complementares".

### Requirement: Elegibilidade coerente com as facetas
**Reason**: Com a executada geral, elegível sem prática nem fator situacional passa a ser coerente.
**Migration**: "Elegibilidade coerente com a geral".

### Requirement: Simulação da executada ampliada
**Reason**: A simulação passa a ampliar a restrição, não a executada.
**Migration**: "Simulação da restrição ampliada".

### Requirement: Sensibilidade recusa execução defasada
**Reason**: Só a executada é lida.
**Migration**: "Perda da restrição recusa execução defasada".

### Requirement: Autoteste prova a recusa da defasagem nas conferências da expressão de controle
**Reason**: Não há expressão de controle.
**Migration**: "Autoteste prova a recusa da defasagem na perda da restrição".

### Requirement: Entrada da análise de sensibilidade
**Reason**: A entrada deixa de exigir execução de controle.
**Migration**: "Entrada da análise da perda da restrição".
