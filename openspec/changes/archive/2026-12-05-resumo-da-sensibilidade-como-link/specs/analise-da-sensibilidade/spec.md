# Spec Delta

## MODIFIED Requirements

### Requirement: Arquivo de sensibilidade versionado em analise/
`conferencia sensibilidade <base>` SHALL gravar `[analise] sensibilidade` da base, dentro de
`[analise] pasta`, em TOML, com uma tabela `[[amostra]]` por registro da amostra e só eles.
Os campos de cada entrada SHALL vir nesta ordem: `doi`, `titulo`, `ano`, `palavras_chave` e
`resumo`, calculados, e `facetas`, `nota` e `elegivel`, do pesquisador. O `resumo` SHALL ser
o link para a visão de leitura da base em `[saidas]`, não o texto do resumo. O arquivo MUST
NOT trazer o campo `chave`: a chave de cada entrada SHALL ser calculada na leitura, pela
regra da deduplicação, como o DOI normalizado ou, sem DOI, o título normalizado. `elegivel`
aceita vazio, `yes` ou `no`. `facetas` é uma tabela cujas chaves são identificadores de
faceta do protocolo e cujos valores são booleanos TOML; faceta ausente da tabela é faceta não
classificada. O arquivo é o lugar da classificação.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `conferencia sensibilidade scopus` roda com a configuração do projeto
- **THEN** o arquivo gravado é `analise/sensibilidade_scopus.toml`, só com a amostra, cada
  entrada nova com `doi` como primeiro campo, `resumo` com o link para a visão de leitura,
  `palavras_chave` preenchido, `facetas = {}` e `elegivel = ""` como último campo, e nada se
  grava em `data/` com esse conteúdo

#### Scenario: Classificação no mesmo arquivo
- **WHEN** o pesquisador classifica a amostra
- **THEN** escreve `yes` ou `no` em `elegivel` e, em `facetas`, escreve `true` ou `false` para
  cada faceta do protocolo, por exemplo
  `facetas = { FCT1 = true, FCT2 = true, FCT3 = false, FCT4 = false }`, mantém o `resumo`
  como link para a visão de leitura, e `conferencia simular` lê `elegivel` do próprio arquivo

#### Scenario: Valor fora do domínio
- **WHEN** uma entrada da amostra traz `elegivel = "talvez"` ou `elegivel = "sim"`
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

#### Scenario: Entrada sem DOI
- **WHEN** um registro da amostra da BRAPCI não tem DOI
- **THEN** a entrada traz `doi = ""`, a chave dela é o título normalizado, e a classificação se
  preserva na regravação pela mesma chave

#### Scenario: Campo chave no arquivo
- **WHEN** uma entrada traz o campo `chave`
- **THEN** o comando sai com DADOS, nomeando o arquivo e dizendo que a chave é calculada do
  DOI ou do título, sem gravar

### Requirement: Visão de leitura e perda completa em temporários
`conferencia sensibilidade` SHALL gravar, na pasta de `[saidas]`, `[saidas]
leitura_sensibilidade` da base, com título, ano, DOI, palavras-chave, resumo e semelhança de
cada registro da amostra, na ordem de leitura, e `[saidas] perda`, com todos os registros da
perda. Ambos são regeneráveis e MUST NOT ficar em `[analise] pasta` nem em `data/`.

#### Scenario: Resumo fora do versionado
- **WHEN** se executa `conferencia sensibilidade scopus`
- **THEN** o resumo de cada registro da amostra está em `tmp/leitura_sensibilidade_scopus.md`,
  e o `resumo` de `analise/sensibilidade_scopus.toml` é o link para esse arquivo, inclusive
  nas entradas classificadas

#### Scenario: Perda completa
- **WHEN** a perda da Scopus tem 949 registros
- **THEN** `tmp/perda_scopus.csv` traz os 949, e o arquivo versionado traz só a amostra

## REMOVED Requirements

### Requirement: Resumo removido ao classificar
**Reason**: O `resumo` deixa de ser texto versionado e passa a ser link para a visão de
leitura em temporários; não há o que apagar ao classificar.

**Migration**: Rodar `conferencia sensibilidade <base>` regrava o arquivo com o link; a
entrada classificada passa a trazer o link sem perder `elegivel`, `facetas` e `nota`.

### Requirement: Versionamento recusa resumo
**Reason**: O arquivo versionado não carrega mais o texto do resumo, só o link;
`dados conferir --indice` e o gancho `.githooks/pre-commit` perdem o objeto.

**Migration**: O gancho e o subcomando `--indice` são removidos; `dados conferir` segue sem
aceitar `--indice`.

### Requirement: Autoteste prova a remoção do resumo
**Reason**: Os casos provavam a recusa e a remoção de um texto que deixa de existir no arquivo
versionado.

**Migration**: Os casos de leitura e de índice saem do autoteste; a prova de regravação passa
a conferir o link.
