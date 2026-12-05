# Spec Delta

## MODIFIED Requirements

### Requirement: Arquivo de sensibilidade versionado em analise/
`conferencia sensibilidade <base>` SHALL gravar `[analise] sensibilidade` da base, dentro de
`[analise] pasta`, em TOML, com uma tabela `[[amostra]]` por registro da amostra e só eles.
Os campos de cada entrada SHALL vir nesta ordem: `doi`, `ano`, `titulo`, `palavras_chave` e
`resumo`, calculados, e `facetas`, `nota` e `elegivel`, do pesquisador. O `resumo` SHALL ser
o link para a visão de leitura da base em `[saidas]`, não o texto do resumo. O arquivo MUST
NOT trazer o campo `chave`: a chave de cada entrada SHALL ser calculada na leitura, pela
regra da deduplicação, como o DOI normalizado ou, sem DOI, o título normalizado. `elegivel`
aceita vazio, `yes` ou `no`. `facetas` é uma tabela cujas chaves são identificadores de
faceta do protocolo; o valor é booleano TOML (classificação do pesquisador) ou lista de
termos não vazios (sugestão do casamento local, ainda não classificada). Faceta ausente da
tabela é faceta não classificada. Em toda entrada de `[[amostra]]` sem `elegivel`, sem
`facetas` e sem `nota`, `conferencia sensibilidade` SHALL pré-preencher `facetas`, por faceta
reconhecida, com a lista dos termos que o casamento local do vocabulário da base encontra no
título, nas palavras-chave e no resumo, e MUST deixar ausentes as facetas não reconhecidas: a
sugestão é apoio, não classificação humana. Cada faceta SHALL ser gravada em sua própria
linha, como chave pontuada (`facetas.FCT1 = true` na classificação, ou
`facetas.FCT1 = ["termo"]` na sugestão); a entrada sem faceta reconhecida traz
`facetas = {}`. A entrada só conta como classificada por faceta quando todas as facetas do
protocolo têm valor booleano. O arquivo é o lugar da classificação.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `conferencia sensibilidade scopus` roda com a configuração do projeto
- **THEN** o arquivo gravado é `analise/sensibilidade_scopus.toml`, só com a amostra, cada
  entrada nova com `doi` como primeiro campo, `ano` antes de `titulo`, `resumo` com o link
  para a visão de leitura, `palavras_chave` preenchido, `facetas` com a lista dos termos
  reconhecidos por faceta (ou `{}` sem nenhuma) e `elegivel = ""` como último campo, e nada
  se grava em `data/` com esse conteúdo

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
  mantém o `resumo` como link para a visão de leitura, e `conferencia simular` lê `elegivel`
  do próprio arquivo

#### Scenario: Valor fora do domínio
- **WHEN** uma entrada da amostra traz `elegivel = "talvez"` ou `elegivel = "sim"`
- **THEN** `conferencia sensibilidade` e `conferencia simular` saem com DADOS, nomeando a
  chave e os valores aceitos, sem gravar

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
- **WHEN** `analise/sensibilidade_wos.toml` não traz `facetas`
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
  `conferencia sensibilidade scopus` roda de novo sobre as mesmas exportações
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
