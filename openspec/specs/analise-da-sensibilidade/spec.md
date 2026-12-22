# analise-da-sensibilidade Specification

## Purpose

Explicar a perda da restrição de uma base, isto é, os registros únicos da geral que nenhuma
complementar alcança: o que os registros elegíveis da amostra têm que as complementares não
alcançam, quais termos os alcançariam e quanto cada ampliação do vocabulário custaria, estimado
localmente sobre a exportação da geral.

## Requirements

### Requirement: Facetas reconhecidas na amostra
`indicadores diagnosticar --sensibilidade` SHALL relatar, para os elegíveis e para os não
elegíveis da amostra, quantos registros o casamento local reconhece em cada faceta âncora e
quantos a classificação marca `true` em cada faceta não âncora. Entrada classificada com faceta
não âncora `true` SHALL ser listada como divergência do casamento local, com a chave e as
facetas: o pesquisador viu a faceta que o vocabulário da base não reconheceu.

#### Scenario: Elegíveis sem faceta não âncora
- **WHEN** nenhum dos 30 elegíveis tem as facetas não âncora `true` na classificação
- **THEN** o relato traz zero elegíveis com faceta não âncora, e nenhuma divergência

#### Scenario: Divergência do casamento local
- **WHEN** um elegível da perda tem a faceta das práticas do processo de ensino-aprendizagem `true` na classificação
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
- **WHEN** uma palavra-chave de elegível é reconhecida por termo de faceta não âncora da base
- **THEN** ela não é candidata

#### Scenario: Palavra-chave igual a termo de âncora
- **WHEN** a palavra-chave de elegível é `ontologies`, e `ontology` é termo da faceta dos artefatos de representação e organização do conhecimento, com as
  formas de número da base
- **THEN** ela não é candidata

#### Scenario: Palavra-chave que contém termo de âncora
- **WHEN** a palavra-chave de elegível é `distance education`, `education` é termo da faceta do domínio educacional,
  e nenhum termo de faceta não âncora a reconhece
- **THEN** ela é candidata

#### Scenario: Excluídas listadas à parte
- **WHEN** a análise exclui palavras-chave de elegíveis
- **THEN** o relato lista cada uma, com o motivo: a faceta não âncora que a reconhece ou a
  faceta âncora de cujo termo ela é igual

#### Scenario: Registro sem palavras-chave
- **WHEN** elegíveis da amostra não têm palavras-chave na exportação
- **THEN** o relato informa quantos são, porque eles não contribuem candidatos

### Requirement: Candidatos agrupados por formas de número
As candidatas que são forma de número uma da outra, pela flexão que dá as formas do
vocabulário da base, SHALL formar um candidato só, representado pela que não é forma de
outra. O alcance do candidato SHALL ser medido com todas as suas formas, e o relato SHALL
mostrar as que casaram em algum registro.

#### Scenario: Formas de número num candidato só
- **WHEN** `student` e `students` são palavras-chave de elegíveis, e um registro da perda
  traz só `students`
- **THEN** há um candidato `student`, com a forma `students`, e o acréscimo conta esse
  registro

#### Scenario: Forma que a regra não decide
- **WHEN** `curriculum` e `curricula` são palavras-chave de elegíveis, sem exceção declarada
- **THEN** são dois candidatos, e o relato declara que a forma que a regra não decide fica de
  fora

### Requirement: Candidatos gravados
`indicadores diagnosticar --sensibilidade` SHALL gravar `[saidas] candidatos` (`candidatos_<base>.csv`), com
uma linha por candidato: termo, elegíveis alcançados, não elegíveis alcançados, acréscimo e as
formas de número que casaram. O arquivo é saída regerável, gravada na pasta de `[saidas]`,
fora do controle de versão. Nem `indicadores diagnosticar --sensibilidade` nem `indicadores simular --sensibilidade` MUST
alterar protocolo, fonte, string, planilha nem o arquivo de sensibilidade, e
`indicadores simular --sensibilidade` MUST NOT gravar arquivo.

#### Scenario: Arquivo gravado
- **WHEN** a análise da Scopus termina
- **THEN** a saída de `[saidas] candidatos` da Scopus tem uma linha por candidato, na ordem do relato

#### Scenario: Simulação não grava
- **WHEN** se executa `indicadores simular --sensibilidade --base scopus --termo FCTn curriculum`
- **THEN** o relato da simulação é impresso, e nem a saída de `[saidas] candidatos` da Scopus nem outro
  arquivo é gravado

### Requirement: Limites declarados no relato
O relato SHALL declarar que os números vêm do casamento local, que só aproxima a base, e
que a fração de elegíveis é medida na amostra, não no conjunto, que as formas de número vêm
da regra e das exceções e que a forma que a regra não decide fica de fora, e SHALL remeter à
conferência de fidelidade como a medida dessa aproximação.

#### Scenario: Relato com limites
- **WHEN** a análise da Scopus termina
- **THEN** o relato traz a aproximação do casamento local, o tamanho da amostra e a
  remissão a `indicadores medir --fidelidade`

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

### Requirement: Autoteste prova a preservação da classificação
O autoteste SHALL provar, numa cópia, que a regravação mantém a classificação das chaves que
continuam na perda, guarda em `[[fora_da_amostra]]` a de chave que deixou a amostra sem
deixar a perda e relata a de chave que saiu da perda. Cada caso MUST falhar com a preservação
ou o relato desligado.

#### Scenario: Preservação desligada
- **WHEN** a regravação deixa de ler a classificação anterior
- **THEN** o autoteste falha no caso da regeneração sem mudança na perda

#### Scenario: Relato desligado
- **WHEN** a classificação de chave que saiu da perda deixa de ser relatada
- **THEN** o autoteste falha no caso da chave classificada fora da perda nova

#### Scenario: Guarda fora da amostra desligada
- **WHEN** a classificação de chave que deixou a amostra deixa de ir a `[[fora_da_amostra]]`
- **THEN** o autoteste falha no caso da chave classificada fora da amostra nova

### Requirement: Lacuna e perfil por faceta na conferência
`indicadores medir --sensibilidade --base <base>` SHALL exibir, sobre as entradas da amostra com todas as
facetas do protocolo classificadas: a lacuna, entradas com todas as âncoras `true` e todas as
não âncoras `false`, com numerador e denominador; a contagem de `true` por faceta; e quantas
entradas faltam classificar. Não há limiar nem leitura de regra.

#### Scenario: Amostra parcialmente classificada
- **WHEN** 20 de 53 entradas têm as quatro facetas classificadas, 6 delas com as facetas âncora
  `true` e as não âncora `false`
- **THEN** a saída mostra a lacuna 6/20, a contagem de `true` por faceta nas 20 e informa 33
  por classificar, sem leitura de regra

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

### Requirement: Ordem de leitura por semelhança com as sementes
As entradas de `[[amostra]]` SHALL ser gravadas em ordem decrescente de semelhança com as
sementes do conjunto-semente, medida sobre título, resumo e palavras-chave pela maior
semelhança a uma semente lida do Zotero — viva por padrão, ou do instantâneo de
`[temporarios] zotero` com `--copia`. O arquivo MUST NOT trazer a medida nem marca de
"provável". Falhando a leitura viva sem `--copia`, o subcomando MUST sair com FONTE_EXTERNA;
com `--copia` e sem o instantâneo, MUST sair com DADOS, nomeando `sementes sincronizar
--gravar`. Em nenhum caso a amostra é gravada em ordem de título por falta das sementes.

#### Scenario: Amostra ordenada
- **WHEN** as sementes são lidas do Zotero e se executa `indicadores medir --sensibilidade --base wos`
- **THEN** as entradas do arquivo seguem a ordem decrescente de semelhança, e nenhuma traz a
  medida

#### Scenario: Sem cópia das sementes
- **WHEN** a leitura é feita com `--copia` e o instantâneo de `[temporarios] zotero` não existe
- **THEN** o subcomando sai com DADOS, nomeando `sementes sincronizar --gravar`, e nenhuma
  amostra é gravada

#### Scenario: Ordem com o instantâneo
- **WHEN** se executa `indicadores medir --sensibilidade --base wos --copia` com o instantâneo presente e o Zotero
  desligado
- **THEN** as entradas seguem a ordem decrescente de semelhança às sementes do instantâneo, sem
  acesso à rede

### Requirement: Seleção da amostra independe da ordem de leitura
O conjunto de chaves da amostra SHALL ser escolhido pela seleção sistemática sobre a perda
ordenada por título, antes e independentemente da ordem de leitura. O autoteste SHALL provar
que trocar as sementes não muda o conjunto da amostra, e o caso MUST falhar se a seleção
passar a usar a semelhança.

#### Scenario: Sementes trocadas
- **WHEN** o autoteste regrava a amostra com outro conjunto de sementes
- **THEN** o conjunto de chaves da amostra é o mesmo, e só a ordem muda

### Requirement: Visão de leitura e perda completa em temporários
`indicadores medir --sensibilidade` SHALL gravar, na pasta de `[saidas]`, `[saidas]
leitura_sensibilidade` da base, com título, ano, DOI, palavras-chave, resumo e semelhança de
cada registro da amostra, na ordem de leitura, e `[saidas] perda`, com todos os registros da
perda. Ambos são regeneráveis e MUST NOT ficar em `[execucao] pasta` nem em outra pasta versionada.

#### Scenario: Resumo fora do versionado
- **WHEN** se executa `indicadores medir --sensibilidade --base scopus`
- **THEN** o resumo de cada registro da amostra está em a saída de `[saidas] leitura_sensibilidade` da Scopus,
  e o `resumo` do arquivo de `[execucao] sensibilidade` da Scopus é o link para esse arquivo, inclusive
  nas entradas classificadas

#### Scenario: Perda completa
- **WHEN** a perda da Scopus tem 949 registros
- **THEN** a saída de `[saidas] perda` da Scopus traz os 949, e o arquivo versionado traz só a amostra

### Requirement: Concordância da ordem com a classificação
Com a amostra inteira classificada, `indicadores medir --sensibilidade` SHALL relatar a concordância
entre a ordem de leitura e `elegivel`: a AUC e os elegíveis por terço da ordem, com o tamanho
da amostra. O relato SHALL declarar que mede o sinal de leitura nessa amostra, não a
elegibilidade, e que as sementes podem ter influenciado o juízo. Nenhuma decisão SHALL
depender desse número.

#### Scenario: Amostra completa
- **WHEN** as 53 entradas da Scopus estão classificadas
- **THEN** a saída traz a AUC, os elegíveis em cada terço e o tamanho 53, com a declaração

#### Scenario: Amostra incompleta
- **WHEN** a amostra da WoS não está inteira classificada
- **THEN** a saída não traz concordância e diz quantas entradas faltam

#### Scenario: Amostra de uma só classe
- **WHEN** as 53 entradas da Scopus estão classificadas, todas como `yes`
- **THEN** a saída traz a AUC como não definida, e não `0,00`, com os elegíveis por terço e o
  tamanho da amostra

### Requirement: Arquivo de sensibilidade em analise/ sob versionamento
`indicadores medir --sensibilidade --base <base>` SHALL gravar `[execucao] sensibilidade` da base, dentro de
`[execucao] pasta`, em TOML, com uma tabela `[[amostra]]` por registro da amostra e só eles.
Os campos de cada entrada SHALL vir nesta ordem: `doi`, `ano`, `titulo`, `palavras_chave` e
`resumo`, calculados, e `facetas`, `nota` e `elegivel`, do pesquisador. O `resumo` SHALL ser
o link para a visão de leitura da base em `[saidas]`, não o texto do resumo. O arquivo MUST
NOT trazer o campo `chave`: a chave de cada entrada SHALL ser calculada na leitura, pela
regra da deduplicação, como o DOI normalizado ou, sem DOI, o título normalizado. `elegivel`
aceita vazio, `yes` ou `no`. `facetas` é uma tabela cujas chaves são identificadores de
faceta do protocolo; o valor é booleano TOML (classificação do pesquisador) ou lista de
termos não vazios (sugestão do casamento local, ainda não classificada). Faceta ausente da
tabela é faceta não classificada. Em toda entrada de `[[amostra]]` sem `elegivel`, sem
`facetas` e sem `nota`, `indicadores medir --sensibilidade` SHALL pré-preencher `facetas`, por faceta
reconhecida, com a lista dos termos que o casamento local do vocabulário da base encontra no
título, nas palavras-chave e no resumo, e MUST deixar ausentes as facetas não reconhecidas: a
sugestão é apoio, não classificação humana. Cada faceta SHALL ser gravada em sua própria
linha, como chave pontuada (`facetas.FCTn = true` na classificação, ou
`facetas.FCTn = ["termo"]` na sugestão); a entrada sem faceta reconhecida traz
`facetas = {}`. A entrada só conta como classificada por faceta quando todas as facetas do
protocolo têm valor booleano. O arquivo é o lugar da classificação.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `indicadores medir --sensibilidade --base scopus` roda com a configuração do projeto
- **THEN** o arquivo gravado é o arquivo de `[execucao] sensibilidade` da Scopus, só com a amostra, cada
  entrada nova com `doi` como primeiro campo, `ano` antes de `titulo`, `resumo` com o link
  para a visão de leitura, `palavras_chave` preenchido, `facetas` com a lista dos termos
  reconhecidos por faceta (ou `{}` sem nenhuma) e `elegivel = ""` como último campo, e nada
  se grava fora de `[execucao] pasta` com esse conteúdo

#### Scenario: Facetas pré-preenchidas
- **WHEN** o título, as palavras-chave ou o resumo de um registro da amostra contêm termo do
  vocabulário da faceta dos artefatos de representação e organização do conhecimento e da
  faceta das práticas do processo de ensino-aprendizagem, e não da faceta do domínio
  educacional nem da faceta dos fatores situacionais
- **THEN** a entrada traz as facetas dos artefatos de representação e organização do
  conhecimento e das práticas do processo de ensino-aprendizagem em `facetas`, como listas dos
  termos que casaram (por exemplo `facetas.FCTn = ["termo encontrado"]`), não traz a faceta do
  domínio educacional nem a dos fatores situacionais, e continua não classificada até o
  pesquisador trocar as listas por booleanos e completar as ausentes

#### Scenario: Uma faceta por linha
- **WHEN** uma entrada tem mais de uma faceta reconhecida
- **THEN** cada uma é escrita em sua própria linha (`facetas.FCTn = ["termo"]`), e não na
  tabela inline `facetas = { ... }`

#### Scenario: Entrada sem termo reconhecido
- **WHEN** nenhum termo do vocabulário da base aparece no título, nas palavras-chave nem no
  resumo de um registro da amostra
- **THEN** a entrada traz `facetas = {}` e continua não classificada

#### Scenario: Sugestão não conta como classificação
- **WHEN** todas as facetas de uma entrada trazem listas de termos, mas nenhuma tem booleano
- **THEN** a entrada não entra no denominador da lacuna de representação e aparece em
  "entradas por classificar", ainda que as listas cubram todas as facetas

#### Scenario: Ordem dos campos
- **WHEN** uma entrada nova é gravada
- **THEN** `ano` vem imediatamente depois de `doi` e antes de `titulo`

#### Scenario: Classificação no mesmo arquivo
- **WHEN** o pesquisador classifica a amostra
- **THEN** troca a lista de termos de cada faceta por `true` ou `false`, uma linha por faceta,
  por exemplo `facetas.FCTn = true` nas facetas âncora e `facetas.FCTn = false` nas não
  âncora, completa as facetas ausentes, escreve `yes` ou `no` em `elegivel`,
  mantém o `resumo` como link para a visão de leitura, e `indicadores diagnosticar --sensibilidade` e
  `indicadores simular --sensibilidade` leem `elegivel` do próprio arquivo

#### Scenario: Valor fora do domínio
- **WHEN** uma entrada da amostra traz `elegivel = "talvez"` ou `elegivel = "sim"`
- **THEN** `indicadores medir --sensibilidade`, `indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` saem
  com DADOS, nomeando a chave e os valores aceitos, sem gravar

#### Scenario: Faceta inexistente na classificação
- **WHEN** uma entrada traz em `facetas` uma faceta que o protocolo não declara, que não consta das quatro facetas dele
- **THEN** o comando sai com DADOS, nomeando a chave da amostra, a faceta e as facetas do
  protocolo, sem gravar

#### Scenario: Valor de faceta não booleano
- **WHEN** uma entrada traz em `facetas` o valor `"sim"` numa faceta, que não é booleano nem lista
- **THEN** o comando sai com DADOS, nomeando a chave, a faceta e que o valor é `true`,
  `false` ou a lista dos termos que sustentam a sugestão, sem gravar

#### Scenario: Lista de termos inválida
- **WHEN** uma entrada traz `facetas = { FCTn = [] }` ou `facetas = { FCTn = [1] }`
- **THEN** o comando sai com DADOS, nomeando a chave, a faceta e que a lista precisa de
  termos textuais não vazios, sem gravar

#### Scenario: Entrada de sensibilidade sem facetas
- **WHEN** uma entrada do arquivo de `[execucao] sensibilidade` da WoS não traz `facetas`
- **THEN** a leitura reprova com DADOS, nomeando a entrada e o campo ausente

#### Scenario: Entrada sem DOI
- **WHEN** um registro da amostra da BRAPCI não tem DOI
- **THEN** a entrada traz `doi = ""`, a chave dela é o título normalizado, e a classificação se
  preserva na regravação pela mesma chave

#### Scenario: Campo chave no arquivo
- **WHEN** uma entrada traz o campo `chave`
- **THEN** o comando sai com DADOS, nomeando o arquivo e dizendo que a chave é calculada do
  DOI ou do título, sem gravar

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
- **WHEN** a geral exige as duas facetas âncora e uma entrada traz `elegivel = "yes"`, com
  uma âncora `true` e a outra `false`, e as não âncora `false`
- **THEN** o comando sai com DADOS, nomeando a chave, a geral e as facetas

#### Scenario: Elegível sem prática nem fator
- **WHEN** a entrada traz `elegivel = "yes"`, com as duas âncoras `true` e as não âncora
  `false`
- **THEN** a entrada é aceita

### Requirement: Simulação da restrição ampliada
`indicadores simular --sensibilidade --base <base>` SHALL exigir `--termo FCTn TERMO`, repetível,
e simular a restrição com os termos acrescentados à faceta não âncora indicada, casando-os
localmente, com as suas formas de número, nos registros da perda. SHALL relatar, para o
conjunto e para cada termo, os elegíveis da amostra que passariam à restrição (com o
intervalo de Wilson), os não elegíveis e os registros da perda acrescentados à restrição.

#### Scenario: Conjunto de termos simulados
- **WHEN** se executa `indicadores simular --sensibilidade --base scopus --termo FCTn curriculum --termo FCTn "learning system"`
- **THEN** o relato traz os elegíveis da amostra que passariam à restrição, os não elegíveis e
  os registros acrescentados, para o conjunto e para cada termo, e `learning system` conta
  também os registros com `learning systems`

#### Scenario: Âncora recusada na simulação
- **WHEN** se passa `--termo` com uma faceta âncora e `ontology`
- **THEN** o comando sai com USO: a perda está dentro das âncoras da geral, e ampliar
  âncora não se simula sobre ela

#### Scenario: Faceta inexistente na simulação
- **WHEN** se passa `--termo` com uma faceta inexistente e `x`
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
