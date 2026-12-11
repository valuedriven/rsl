# analise-da-sensibilidade Specification

## Purpose

Explicar a perda medida pela expressão de controle de sensibilidade de uma base: o que os registros
elegíveis da amostra têm que a executada não alcança, quais termos os alcançariam e quanto
cada ampliação do vocabulário custaria, estimado localmente sobre a exportação da expressão de controle.

## Requirements

### Requirement: Entrada da análise
`indicadores diagnosticar --sensibilidade --base <base>` e `indicadores simular --sensibilidade --base <base>` SHALL ler a amostra
classificada de `[execucao] sensibilidade` da base e as exportações registradas da executada e
da expressão de controle. Amostra com linha sem `elegivel`, base sem as duas execuções ou arquivo de
sensibilidade ausente saem com DADOS, sem gravar, nomeando o que falta.

#### Scenario: Amostra incompleta
- **WHEN** 4 das 53 linhas da amostra da Scopus estão classificadas
- **THEN** o comando sai com DADOS, informando 4 de 53 e remetendo à classificação

#### Scenario: Expressão de controle não registrada
- **WHEN** a base não tem execução registrada da expressão de controle
- **THEN** o comando sai com DADOS, nomeando a expressão de controle e a base

#### Scenario: Arquivo de sensibilidade no lugar antigo
- **WHEN** existe `data/sensibilidade_scopus.toml` e não existe
  o arquivo de `[execucao] sensibilidade` da Scopus
- **THEN** o comando sai com DADOS, nomeando o caminho de `[execucao] sensibilidade`, e não lê
  o arquivo antigo

### Requirement: Perda definida pela expressão de controle e pela executada
O conjunto analisado SHALL ser o dos registros da expressão de controle que a executada não traz, chaveados
como na sensibilidade. Cada registro da amostra SHALL ser casado com esse conjunto pela
chave; linha da amostra sem par sai com DADOS, sem gravar.

#### Scenario: Amostra da Scopus
- **WHEN** a amostra tem 53 linhas, todas classificadas, e a perda tem 949 registros
- **THEN** os 53 se casam com registros da exportação da expressão de controle, com título, resumo e
  palavras-chave

### Requirement: Facetas reconhecidas na amostra
`indicadores diagnosticar --sensibilidade` SHALL relatar, para os elegíveis e para os não elegíveis da
amostra, quantos registros o casamento local reconhece em cada faceta, pelo vocabulário da
base. Elegível em que o casamento local reconhece faceta não âncora SHALL ser listado como
divergência do casamento local, com a chave e as facetas.

#### Scenario: Elegíveis sem faceta não âncora
- **WHEN** nenhum dos 30 elegíveis tem termo de FCT3 nem de FCT4 no título, no resumo ou nas
  palavras-chave
- **THEN** o relato traz zero elegíveis com FCT3 ou FCT4, e nenhuma divergência

#### Scenario: Divergência do casamento local
- **WHEN** um elegível da perda tem termo de FCT3 no resumo
- **THEN** ele é listado como divergência, com a chave e a faceta reconhecida

### Requirement: Termos candidatos
`indicadores diagnosticar --sensibilidade` SHALL listar como candidatos as palavras-chave, normalizadas, dos
registros elegíveis da amostra, menos as que algum termo de faceta não âncora da base
reconhece e as iguais, inteiras, a um termo de faceta âncora. Para cada candidato, SHALL
informar os elegíveis e os não elegíveis da amostra que ele alcança e os registros da perda
que acrescentaria à executada, em ordem decrescente de elegíveis e crescente de acréscimo.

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
- **WHEN** se executa `indicadores simular --sensibilidade --base scopus --termo FCT3 curriculum`
- **THEN** o relato da simulação é impresso, e nem a saída de `[saidas] candidatos` da Scopus nem outro
  arquivo é gravado

### Requirement: Simulação da executada ampliada
`indicadores simular --sensibilidade --base <base>` SHALL exigir `--termo FCTn TERMO`, repetível, e simular a
executada com os termos acrescentados à faceta não âncora indicada, casando-os localmente,
com as suas formas de número, nos registros da perda.
SHALL relatar, para o conjunto e para cada termo: elegíveis da amostra recuperados (com o
intervalo de Wilson), não elegíveis recuperados e registros acrescentados à executada.

#### Scenario: Conjunto de termos
- **WHEN** se executa `indicadores simular --sensibilidade --base scopus --termo FCT3 curriculum --termo FCT3 "learning system"`
- **THEN** o relato traz os elegíveis recuperados de 30, os não elegíveis de 23 e o total
  da executada ampliada (133 mais o acréscimo), para o conjunto e para cada termo, e
  `learning system` conta também os registros com `learning systems`

#### Scenario: Faceta âncora recusada
- **WHEN** se passa `--termo FCT1 ontology`
- **THEN** o comando sai com USO: a perda está dentro das âncoras da expressão de controle, e ampliar âncora
  não se simula sobre ela

#### Scenario: Faceta inexistente
- **WHEN** se passa `--termo FCT9 x`
- **THEN** o comando sai com USO, nomeando as facetas não âncora do protocolo

#### Scenario: Simulação sem termo
- **WHEN** se executa `indicadores simular --sensibilidade --base scopus` sem `--termo`
- **THEN** a saída tem o código USO, nada é lido nem gravado, e a mensagem remete a
  `indicadores diagnosticar --sensibilidade` para a análise da perda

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
O autoteste SHALL provar, com exportações sintéticas da executada e da expressão de controle e uma amostra
classificada, o casamento da amostra, a exclusão de candidato reconhecido por faceta não
âncora ou igual a termo de âncora, a permanência do que só contém termo de âncora, o
agrupamento por formas de número, a contagem da simulação e a recusa por amostra incompleta.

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
- **WHEN** a simulação passa a contar registros da executada como acréscimo
- **THEN** o autoteste falha no caso da contagem da simulação

### Requirement: Arquivo de sensibilidade versionado em analise/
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
linha, como chave pontuada (`facetas.FCT1 = true` na classificação, ou
`facetas.FCT1 = ["termo"]` na sugestão); a entrada sem faceta reconhecida traz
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
  vocabulário de FCT1 e de FCT3, e não de FCT2 nem de FCT4
- **THEN** a entrada traz `facetas.FCT1` e `facetas.FCT3` como listas dos termos que casaram
  (por exemplo `facetas.FCT1 = ["termo encontrado"]`), não traz `FCT2` nem `FCT4`, e continua
  não classificada até o pesquisador trocar as listas por booleanos e completar as ausentes

#### Scenario: Uma faceta por linha
- **WHEN** uma entrada tem mais de uma faceta reconhecida
- **THEN** cada uma é escrita em sua própria linha (`facetas.FCT1 = ["termo"]`), e não na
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
  por exemplo `facetas.FCT1 = true`, `facetas.FCT2 = true`, `facetas.FCT3 = false` e
  `facetas.FCT4 = false`, completa as facetas ausentes, escreve `yes` ou `no` em `elegivel`,
  mantém o `resumo` como link para a visão de leitura, e `indicadores diagnosticar --sensibilidade` e
  `indicadores simular --sensibilidade` leem `elegivel` do próprio arquivo

#### Scenario: Valor fora do domínio
- **WHEN** uma entrada da amostra traz `elegivel = "talvez"` ou `elegivel = "sim"`
- **THEN** `indicadores medir --sensibilidade`, `indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` saem
  com DADOS, nomeando a chave e os valores aceitos, sem gravar

#### Scenario: Faceta inexistente na classificação
- **WHEN** uma entrada traz `facetas = { FCT5 = true }` e o protocolo tem FCT1 a FCT4
- **THEN** o comando sai com DADOS, nomeando a chave da amostra, a faceta e as facetas do
  protocolo, sem gravar

#### Scenario: Valor de faceta não booleano
- **WHEN** uma entrada traz `facetas = { FCT3 = "sim" }`, que não é booleano nem lista
- **THEN** o comando sai com DADOS, nomeando a chave, a faceta e que o valor é `true`,
  `false` ou a lista dos termos que sustentam a sugestão, sem gravar

#### Scenario: Lista de termos inválida
- **WHEN** uma entrada traz `facetas = { FCT3 = [] }` ou `facetas = { FCT3 = [1] }`
- **THEN** o comando sai com DADOS, nomeando a chave, a faceta e que a lista precisa de
  termos textuais não vazios, sem gravar

#### Scenario: Arquivo anterior à classificação por faceta
- **WHEN** o arquivo de `[execucao] sensibilidade` da WoS não traz `facetas`
- **THEN** as entradas são lidas como não classificadas por faceta e, na regravação, as que
  não têm `elegivel` nem `nota` recebem a sugestão de `facetas`, mantendo `elegivel` e `nota`

#### Scenario: Entrada sem DOI
- **WHEN** um registro da amostra da BRAPCI não tem DOI
- **THEN** a entrada traz `doi = ""`, a chave dela é o título normalizado, e a classificação se
  preserva na regravação pela mesma chave

#### Scenario: Campo chave no arquivo
- **WHEN** uma entrada traz o campo `chave`
- **THEN** o comando sai com DADOS, nomeando o arquivo e dizendo que a chave é calculada do
  DOI ou do título, sem gravar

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
- **WHEN** a executada passa a recuperar um registro que estava classificado na amostra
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

### Requirement: Elegibilidade coerente com as facetas
Entrada com `elegivel = "yes"` e todas as facetas do protocolo classificadas SHALL satisfazer,
com as facetas `true`, a composição da expressão executada do protocolo. Caso contrário,
`indicadores medir --sensibilidade`, `indicadores diagnosticar --sensibilidade`, `indicadores simular --sensibilidade` e o relatório de
indicadores MUST sair com
DADOS, nomeando a chave, a expressão executada e as facetas, sem gravar. Entrada com facetas
incompletas não é conferida.

#### Scenario: Elegível sem prática nem fator
- **WHEN** a executada é STR1 AND STR2 AND (STR3 OR STR4) e uma entrada traz `elegivel =
  "yes"` e `facetas = { FCT1 = true, FCT2 = true, FCT3 = false, FCT4 = false }`
- **THEN** o comando sai com DADOS, nomeando a chave, a EB4 e as facetas

#### Scenario: Elegível coerente
- **WHEN** a entrada traz `elegivel = "yes"` e `facetas = { FCT1 = true, FCT2 = true,
  FCT3 = true, FCT4 = false }`
- **THEN** a entrada é aceita

### Requirement: Lacuna e perfil por faceta na conferência
`indicadores medir --sensibilidade --base <base>` SHALL exibir, sobre as entradas da amostra com todas as
facetas do protocolo classificadas: a lacuna, entradas com todas as âncoras `true` e todas as
não âncoras `false`, com numerador e denominador; a contagem de `true` por faceta; e quantas
entradas faltam classificar. Não há limiar nem leitura de regra.

#### Scenario: Amostra parcialmente classificada
- **WHEN** 20 de 53 entradas têm as quatro facetas classificadas, 6 delas com FCT1 e FCT2
  `true` e FCT3 e FCT4 `false`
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
- **WHEN** o autoteste desliga a conferência da composição da executada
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

### Requirement: Sensibilidade recusa execução defasada
`indicadores medir --sensibilidade` MUST recusar com REPROVADO a base em que alguma execução lida da
executada ou da expressão de controle está defasada: texto registrado diferente do texto vigente da expressão
na fonte da base, ou sem texto registrado. A recusa SHALL vir antes de qualquer gravação e
nomear base, expressão, execução e motivo, com a ação que a corrige. Sem base, as demais
bases SHALL ser processadas, e o código de saída é o mais grave.

#### Scenario: Strings mudaram depois da execução
- **WHEN** a EB4 e a EB5 da Scopus estão registradas com o texto de antes da mudança das STRs
  e se executa `indicadores medir --sensibilidade --base scopus`
- **THEN** o comando sai com REPROVADO, nomeia a Scopus, a EB4 e a EB5, as execuções e o
  motivo "texto diferente do vigente", remete à reexecução e à importação, e não imprime a
  perda nem a fração elegível

#### Scenario: Classificação preservada na recusa
- **WHEN** a recusa acontece e o arquivo de `[execucao] sensibilidade` da Scopus tem entradas classificadas
- **THEN** o arquivo fica byte a byte como estava, e a leitura e a perda em `[saidas]` não são
  regravadas

#### Scenario: Só a expressão de controle defasada
- **WHEN** a EB4 da WoS tem o texto vigente e a EB5 não
- **THEN** o comando sai com REPROVADO, nomeando só a EB5 da WoS

#### Scenario: Execução sem texto registrado
- **WHEN** uma execução da EB5 da WoS não tem texto registrado
- **THEN** o comando sai com REPROVADO, com o motivo "sem texto registrado"

#### Scenario: Uma base defasada entre várias
- **WHEN** a WoS está vigente, a Scopus está defasada e se executa `indicadores medir --sensibilidade` sem base
- **THEN** a WoS é medida e gravada normalmente, a Scopus é recusada, e o comando sai com
  REPROVADO

#### Scenario: Execuções vigentes
- **WHEN** as execuções da EB4 e da EB5 da base têm o texto vigente
- **THEN** a medida e a gravação são as de antes da mudança

### Requirement: Simulação recusa execução defasada
`indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` MUST recusar com REPROVADO, antes de
qualquer gravação, a base em que
alguma execução lida da executada ou da expressão de controle está defasada, pelo mesmo critério e com o
mesmo relato de `indicadores medir --sensibilidade`.

#### Scenario: Perda de execução antiga
- **WHEN** a amostra da Scopus está classificada e a EB5 registrada tem texto diferente do
  vigente
- **THEN** `indicadores diagnosticar --sensibilidade --base scopus` sai com REPROVADO, nomeando a execução e o
  motivo, e não grava a saída de `[saidas] candidatos` da Scopus

#### Scenario: Recusa antes da amostra
- **WHEN** a execução está defasada e a amostra está incompleta
- **THEN** o comando sai com REPROVADO pela defasagem, sem chegar a ler a amostra

### Requirement: Autoteste prova a recusa da defasagem nas conferências da expressão de controle
O autoteste SHALL provar, com exportações sintéticas, que `indicadores medir --sensibilidade`,
`indicadores diagnosticar --sensibilidade` e `indicadores simular --sensibilidade` recusam a execução defasada e a sem texto sem gravar, e que aceitam a
vigente; cada caso MUST falhar com a guarda desligada.

#### Scenario: Guarda desligada
- **WHEN** a guarda da defasagem é desligada
- **THEN** o caso da execução com texto diferente do vigente falha, porque o comando grava o
  arquivo de sensibilidade
