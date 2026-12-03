## MODIFIED Requirements

### Requirement: Arquivo de sensibilidade versionado em analise/
`conferencia sensibilidade <base>` SHALL gravar `[analise] sensibilidade` da base, dentro de
`[analise] pasta`, em TOML, com uma tabela `[[amostra]]` por registro da amostra e só eles:
`chave`, `elegivel`, `facetas` e `nota`, do pesquisador, e título, ano e DOI, calculados. O
arquivo é versionado e é o lugar da classificação. `elegivel` aceita vazio, `sim` ou `não`.
`facetas` é uma tabela cujas chaves são identificadores de faceta do protocolo e cujos valores
são booleanos TOML; faceta ausente da tabela é faceta não classificada.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `conferencia sensibilidade scopus` roda com a configuração do projeto
- **THEN** o arquivo gravado é `analise/sensibilidade_scopus.toml`, só com a amostra, cada
  entrada nova com `facetas = {}`, e nada se grava em `data/` com esse conteúdo

#### Scenario: Classificação no mesmo arquivo
- **WHEN** o pesquisador classifica a amostra
- **THEN** escreve `sim` ou `não` em `elegivel` e, em `facetas`, `true` ou `false` para cada
  faceta do protocolo, por exemplo
  `facetas = { FCT1 = true, FCT2 = true, FCT3 = false, FCT4 = false }`, e `conferencia
  simular` lê `elegivel` do próprio arquivo

#### Scenario: Valor fora do domínio
- **WHEN** uma entrada da amostra traz `elegivel = "talvez"`
- **THEN** `conferencia sensibilidade` e `conferencia simular` saem com DADOS, nomeando a
  chave e os valores aceitos, sem gravar

#### Scenario: Faceta inexistente na classificação
- **WHEN** uma entrada traz `facetas = { FCT5 = true }` e o protocolo tem FCT1 a FCT4
- **THEN** o comando sai com DADOS, nomeando a chave da amostra, a faceta e as facetas do
  protocolo, sem gravar

#### Scenario: Valor de faceta não booleano
- **WHEN** uma entrada traz `facetas = { FCT3 = "sim" }`
- **THEN** o comando sai com DADOS, nomeando a chave, a faceta e que o valor é `true` ou
  `false`, sem gravar

#### Scenario: Arquivo anterior à classificação por faceta
- **WHEN** `analise/sensibilidade_wos.toml` não traz `facetas`
- **THEN** as entradas são lidas como não classificadas por faceta, e a regravação escreve
  `facetas = {}` em cada uma, mantendo `elegivel` e `nota`

### Requirement: Regravação preserva a classificação
Ao regravar o arquivo de sensibilidade, o comando SHALL manter `elegivel`, `facetas` e `nota`
de cada chave que continua na perda: na amostra, se continua nela; em `[[fora_da_amostra]]`,
se saiu dela. A classificação de chave que saiu da perda MUST ser relatada na saída, com a
contagem, as chaves e os três campos, antes de o arquivo ser regravado sem ela. Entrada com
qualquer desses campos preenchido conta como classificada.

#### Scenario: Regeneração sem mudança na perda
- **WHEN** a Scopus tem 53 registros da amostra classificados em `elegivel` e em `facetas` e
  `conferencia sensibilidade scopus` roda de novo sobre as mesmas exportações
- **THEN** o arquivo regravado tem as mesmas 53 classificações, byte a byte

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
- **WHEN** uma chave tem `facetas` preenchida e `elegivel` vazio, e deixa a amostra sem deixar
  a perda
- **THEN** a classificação vai a `[[fora_da_amostra]]`, como a de `elegivel`

## ADDED Requirements

### Requirement: Elegibilidade coerente com as facetas
Entrada com `elegivel = "sim"` e todas as facetas do protocolo classificadas SHALL satisfazer,
com as facetas `true`, a composição da expressão executada do protocolo. Caso contrário,
`conferencia sensibilidade`, `conferencia simular` e o relatório de indicadores MUST sair com
DADOS, nomeando a chave, a expressão executada e as facetas, sem gravar. Entrada com facetas
incompletas não é conferida.

#### Scenario: Elegível sem prática nem fator
- **WHEN** a executada é STR1 AND STR2 AND (STR3 OR STR4) e uma entrada traz `elegivel =
  "sim"` e `facetas = { FCT1 = true, FCT2 = true, FCT3 = false, FCT4 = false }`
- **THEN** o comando sai com DADOS, nomeando a chave, a EB4 e as facetas

#### Scenario: Elegível coerente
- **WHEN** a entrada traz `elegivel = "sim"` e `facetas = { FCT1 = true, FCT2 = true,
  FCT3 = true, FCT4 = false }`
- **THEN** a entrada é aceita

### Requirement: Lacuna e perfil por faceta na conferência
`conferencia sensibilidade <base>` SHALL exibir, sobre as entradas da amostra com todas as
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
