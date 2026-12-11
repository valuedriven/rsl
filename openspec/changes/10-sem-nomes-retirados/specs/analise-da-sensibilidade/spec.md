## ADDED Requirements

### Requirement: Entrada da análise de sensibilidade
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

#### Scenario: Arquivo fora do caminho de sensibilidade
- **WHEN** existe arquivo de sensibilidade da Scopus fora do caminho de
  `[execucao] sensibilidade` e não existe o arquivo desse caminho
- **THEN** o comando sai com DADOS, nomeando o caminho de `[execucao] sensibilidade`, e não lê
  o arquivo que está fora dele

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

## REMOVED Requirements

### Requirement: Entrada da análise
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Entrada da análise de sensibilidade», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Arquivo de sensibilidade versionado em analise/
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Arquivo de sensibilidade em analise/ sob versionamento», com o texto vigente e as recusas como casos da recusa genérica.
