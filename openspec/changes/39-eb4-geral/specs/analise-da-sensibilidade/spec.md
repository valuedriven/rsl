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

### Requirement: Perda da restrição lê só a geral e relata a defasagem
`indicadores medir --sensibilidade`, `indicadores diagnosticar --sensibilidade` e
`indicadores simular --sensibilidade` SHALL ler apenas a execução da geral da base. Execução da
geral defasada — texto registrado diferente do vigente, ou sem texto registrado — MUST NOT
interromper o comando: ele SHALL prosseguir sobre a execução disponível, registrar no relato a
base, a expressão, a execução e o motivo, com a ação que a corrige, conforme "Defasagem
registrada sem interrupção" de `vigencia-das-execucoes`, e sair com OK.

#### Scenario: Geral com texto anterior
- **WHEN** a geral da Scopus está registrada com o texto de antes da mudança das STRs e se
  executa `indicadores medir --sensibilidade --base scopus`
- **THEN** o comando mede a perda sobre a execução disponível, grava, registra no relato a
  Scopus, a geral, a execução e o motivo "texto diferente do vigente", e sai com OK

#### Scenario: Geral sem texto registrado
- **WHEN** uma execução da geral da WoS não tem texto registrado
- **THEN** o comando prossegue, registra no relato o motivo "sem texto registrado" e sai com OK

### Requirement: Autoteste prova que a defasagem da geral não interrompe a perda
O autoteste SHALL provar, com exportações sintéticas, que `indicadores medir --sensibilidade`,
`indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` prosseguem
com a geral defasada ou sem texto, relatam a defasagem e saem com OK.

#### Scenario: Geral defasada que interrompe
- **WHEN** o comando passa a interromper com a geral defasada
- **THEN** o caso da execução com texto diferente do vigente falha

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

### Requirement: Simulação lê só a geral e relata a defasagem
`indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` SHALL ler só
a execução da geral e, estando ela defasada, prosseguir, registrar a defasagem no relato, pelo
mesmo critério e com o mesmo relato de `indicadores medir --sensibilidade`, e sair com OK.

#### Scenario: Geral defasada na simulação
- **WHEN** a amostra da Scopus está classificada e a geral registrada tem texto diferente do
  vigente
- **THEN** `indicadores diagnosticar --sensibilidade --base scopus` processa a amostra, grava a
  saída de `[saidas] candidatos` da Scopus, registra a execução e o motivo no relato e sai com OK

#### Scenario: Amostra incompleta com a geral defasada
- **WHEN** a geral está defasada e a amostra está incompleta
- **THEN** o comando sai com DADOS pela amostra incompleta, e a defasagem consta do relato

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

### Requirement: Regravação preserva a classificação
Ao regravar o arquivo de sensibilidade, o comando SHALL manter `elegivel`, `facetas` e `nota`
de cada chave que continua na perda: na amostra, se continua nela; em `[[fora_da_amostra]]`,
se saiu dela. `facetas` não vazia MUST ser preservada como está, inclusive a lista de termos
da sugestão; a sugestão de que trata o requisito do arquivo só se grava quando `elegivel`,
`facetas` e `nota` estão vazios. A classificação de chave que saiu da perda MUST ser relatada
na saída, com a contagem, as chaves e os três campos, antes de o arquivo ser regravado sem
ela. Entrada com `elegivel` ou `nota` preenchido, ou com alguma faceta booleana, conta como
classificada; a lista de termos sozinha é sugestão e não conta.

#### Scenario: Regeneração sem mudança na perda
- **WHEN** a Scopus tem 53 registros da amostra classificados em `elegivel` e em `facetas` e
  `indicadores medir --sensibilidade --base scopus` roda de novo sobre as mesmas exportações
- **THEN** o arquivo regravado tem as mesmas 53 classificações, byte a byte

#### Scenario: Facetas sugeridas não se sobrepõem à classificação
- **WHEN** uma entrada já tem `elegivel`, `facetas` ou `nota` preenchidos
- **THEN** a regravação não recalcula nem substitui as facetas dela

#### Scenario: Chave classificada fora da perda nova
- **WHEN** a restrição às complementares passa a recuperar um registro que estava classificado na amostra
- **THEN** a saída nomeia essa chave e a classificação dela, e o arquivo regravado não a traz

#### Scenario: Chave classificada fora da amostra nova
- **WHEN** a perda cresce, o passo da seleção muda e uma chave classificada deixa a amostra
  sem deixar a perda
- **THEN** a saída nomeia a chave, a classificação vai a `[[fora_da_amostra]]` e não conta na
  fração elegível nem na lacuna

#### Scenario: Chave que volta à amostra
- **WHEN** uma chave de `[[fora_da_amostra]]` volta a ser selecionada
- **THEN** a classificação volta com ela para `[[amostra]]`

#### Scenario: Só as facetas preenchidas
- **WHEN** uma chave tem `facetas` com valor booleano em alguma faceta e `elegivel` vazio, e
  deixa a amostra sem deixar a perda
- **THEN** a classificação vai a `[[fora_da_amostra]]`, como a de `elegivel`

#### Scenario: Só a sugestão de facetas
- **WHEN** uma chave tem `facetas` apenas com listas de termos e `elegivel` vazio, e deixa a
  amostra sem deixar a perda
- **THEN** a sugestão não é tratada como classificação: não é relatada nem vai a
  `[[fora_da_amostra]]`, e a chave que voltar recebe a sugestão de novo

### Requirement: Autoteste prova a classificação por faceta
O autoteste SHALL provar a preservação de `facetas` na regravação, as recusas de faceta
inexistente, de valor não booleano e de elegibilidade incoerente, a leitura do arquivo sem
`facetas` e o cálculo da lacuna, cada caso demonstrado com o comportamento correspondente
desligado.

#### Scenario: Preservação desligada
- **WHEN** o autoteste desliga a preservação de `facetas`
- **THEN** o caso "Regeneração sem mudança na perda" falha

#### Scenario: Recusa da incoerência desligada
- **WHEN** o autoteste desliga a conferência da composição da geral
- **THEN** o caso "Elegível sem prática nem fator" falha

#### Scenario: Lacuna desligada da âncora
- **WHEN** o autoteste faz a lacuna ignorar as âncoras
- **THEN** o caso "Amostra parcialmente classificada" falha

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
**Reason**: Só a geral é lida e a defasagem dela vai ao relato, sem recusa.
**Migration**: "Perda da restrição lê só a geral e relata a defasagem".

### Requirement: Autoteste prova a recusa da defasagem nas conferências da expressão de controle
**Reason**: A defasagem não recusa mais; o autoteste prova que ela não interrompe.
**Migration**: "Autoteste prova que a defasagem da geral não interrompe a perda".

### Requirement: Entrada da análise de sensibilidade
**Reason**: A entrada deixa de exigir execução de controle.
**Migration**: "Entrada da análise da perda da restrição".

### Requirement: Simulação recusa execução defasada
**Reason**: A defasagem é registrada sem interrupção, e só a geral é lida.
**Migration**: "Simulação lê só a geral e relata a defasagem".
