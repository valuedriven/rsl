## MODIFIED Requirements

### Requirement: Entrada da análise
`sensibilidade diagnosticar <base>` e `sensibilidade simular <base>` SHALL ler a amostra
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

### Requirement: Candidatos gravados
`sensibilidade diagnosticar` SHALL gravar `[saidas] candidatos` (`candidatos_<base>.csv`), com
uma linha por candidato: termo, elegíveis alcançados, não elegíveis alcançados, acréscimo e as
formas de número que casaram. O arquivo é saída regerável, gravada na pasta de `[saidas]`,
fora do controle de versão. Nem `sensibilidade diagnosticar` nem `sensibilidade simular` MUST
alterar protocolo, fonte, string, planilha nem o arquivo de sensibilidade, e
`sensibilidade simular` MUST NOT gravar arquivo.

#### Scenario: Arquivo gravado
- **WHEN** a análise da Scopus termina
- **THEN** a saída de `[saidas] candidatos` da Scopus tem uma linha por candidato, na ordem do relato

#### Scenario: Simulação não grava
- **WHEN** se executa `sensibilidade simular scopus --termo FCT3 curriculum`
- **THEN** o relato da simulação é impresso, e nem a saída de `[saidas] candidatos` da Scopus nem outro
  arquivo é gravado

### Requirement: Arquivo de sensibilidade versionado em analise/
`sensibilidade medir <base>` SHALL gravar `[execucao] sensibilidade` da base, dentro de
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
`facetas` e sem `nota`, `sensibilidade medir` SHALL pré-preencher `facetas`, por faceta
reconhecida, com a lista dos termos que o casamento local do vocabulário da base encontra no
título, nas palavras-chave e no resumo, e MUST deixar ausentes as facetas não reconhecidas: a
sugestão é apoio, não classificação humana. Cada faceta SHALL ser gravada em sua própria
linha, como chave pontuada (`facetas.FCT1 = true` na classificação, ou
`facetas.FCT1 = ["termo"]` na sugestão); a entrada sem faceta reconhecida traz
`facetas = {}`. A entrada só conta como classificada por faceta quando todas as facetas do
protocolo têm valor booleano. O arquivo é o lugar da classificação.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `sensibilidade medir scopus` roda com a configuração do projeto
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
  mantém o `resumo` como link para a visão de leitura, e `sensibilidade diagnosticar` e
  `sensibilidade simular` leem `elegivel` do próprio arquivo

#### Scenario: Valor fora do domínio
- **WHEN** uma entrada da amostra traz `elegivel = "talvez"` ou `elegivel = "sim"`
- **THEN** `sensibilidade medir`, `sensibilidade diagnosticar` e `sensibilidade simular` saem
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

### Requirement: Ordem de leitura por semelhança com as sementes
As entradas de `[[amostra]]` SHALL ser gravadas em ordem decrescente de semelhança com as
sementes do conjunto-semente, medida sobre título, resumo e palavras-chave pela maior
semelhança a uma semente da cópia de `[temporarios] zotero`. O arquivo MUST NOT trazer a medida nem
marca de "provável". Sem a cópia, a ordem SHALL ser a do título, e a saída SHALL dizer que a
ordem por semelhança não foi aplicada, nomeando `sementes sincronizar --gravar`.

#### Scenario: Amostra ordenada
- **WHEN** a cópia das sementes existe e se executa `sensibilidade medir wos`
- **THEN** as entradas do arquivo seguem a ordem decrescente de semelhança, e nenhuma traz a
  medida

#### Scenario: Sem cópia das sementes
- **WHEN** a cópia de `[temporarios] zotero` não existe
- **THEN** a amostra é gravada em ordem de título, e a saída nomeia `sementes sincronizar --gravar`

### Requirement: Visão de leitura e perda completa em temporários
`sensibilidade medir` SHALL gravar, na pasta de `[saidas]`, `[saidas]
leitura_sensibilidade` da base, com título, ano, DOI, palavras-chave, resumo e semelhança de
cada registro da amostra, na ordem de leitura, e `[saidas] perda`, com todos os registros da
perda. Ambos são regeneráveis e MUST NOT ficar em `[execucao] pasta` nem em outra pasta versionada.

#### Scenario: Resumo fora do versionado
- **WHEN** se executa `sensibilidade medir scopus`
- **THEN** o resumo de cada registro da amostra está em a saída de `[saidas] leitura_sensibilidade` da Scopus,
  e o `resumo` do arquivo de `[execucao] sensibilidade` da Scopus é o link para esse arquivo, inclusive
  nas entradas classificadas

#### Scenario: Perda completa
- **WHEN** a perda da Scopus tem 949 registros
- **THEN** a saída de `[saidas] perda` da Scopus traz os 949, e o arquivo versionado traz só a amostra

### Requirement: Sensibilidade recusa execução defasada
`sensibilidade medir` MUST recusar com REPROVADO a base em que alguma execução lida da
executada ou da expressão de controle está defasada: texto registrado diferente do texto vigente da expressão
na fonte da base, ou sem texto registrado. A recusa SHALL vir antes de qualquer gravação e
nomear base, expressão, execução e motivo, com a ação que a corrige. Sem base, as demais
bases SHALL ser processadas, e o código de saída é o mais grave.

#### Scenario: Strings mudaram depois da execução
- **WHEN** a EB4 e a EB5 da Scopus estão registradas com o texto de antes da mudança das STRs
  e se executa `sensibilidade medir scopus`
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
- **WHEN** a WoS está vigente, a Scopus está defasada e se executa `sensibilidade medir` sem base
- **THEN** a WoS é medida e gravada normalmente, a Scopus é recusada, e o comando sai com
  REPROVADO

#### Scenario: Execuções vigentes
- **WHEN** as execuções da EB4 e da EB5 da base têm o texto vigente
- **THEN** a medida e a gravação são as de antes da mudança

### Requirement: Simulação recusa execução defasada
`sensibilidade diagnosticar` e `sensibilidade simular` MUST recusar com REPROVADO, antes de
qualquer gravação, a base em que
alguma execução lida da executada ou da expressão de controle está defasada, pelo mesmo critério e com o
mesmo relato de `sensibilidade medir`.

#### Scenario: Perda de execução antiga
- **WHEN** a amostra da Scopus está classificada e a EB5 registrada tem texto diferente do
  vigente
- **THEN** `sensibilidade diagnosticar scopus` sai com REPROVADO, nomeando a execução e o
  motivo, e não grava a saída de `[saidas] candidatos` da Scopus

#### Scenario: Recusa antes da amostra
- **WHEN** a execução está defasada e a amostra está incompleta
- **THEN** o comando sai com REPROVADO pela defasagem, sem chegar a ler a amostra
