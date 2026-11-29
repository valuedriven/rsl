## ADDED Requirements

### Requirement: Arquivo de sensibilidade versionado em analise/
`conferencia sensibilidade <base>` SHALL gravar `[analise] sensibilidade` da base, dentro de
`[analise] pasta`, com a parte calculada (chave, ano, título, DOI, marca de amostra) e a
coluna `elegivel` no mesmo arquivo. O arquivo é versionado: é o lugar da classificação do
pesquisador, e nenhum outro arquivo a guarda.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `conferencia sensibilidade scopus` roda com a configuração do projeto
- **THEN** o arquivo gravado é `analise/sensibilidade_scopus.csv`, e nada se grava em `data/`
  nem em `tmp/` com esse conteúdo

#### Scenario: Classificação no mesmo arquivo
- **WHEN** o pesquisador classifica a amostra
- **THEN** escreve `sim` ou `não` na coluna `elegivel` do próprio arquivo de sensibilidade, e
  `conferencia simular` a lê dele

### Requirement: Regravação preserva a classificação
Ao regravar o arquivo de sensibilidade, o comando SHALL manter o valor de `elegivel` de cada
chave que continua na perda. A classificação de chave que saiu da perda MUST ser relatada na
saída, com a contagem e as chaves, antes de o arquivo ser regravado sem ela.

#### Scenario: Regeneração sem mudança na perda
- **WHEN** a Scopus tem 53 registros da amostra classificados e `conferencia sensibilidade
  scopus` roda de novo sobre as mesmas exportações
- **THEN** o arquivo regravado tem as mesmas 53 classificações, byte a byte

#### Scenario: Chave classificada fora da perda nova
- **WHEN** a executada passa a recuperar um registro que estava classificado na amostra
- **THEN** a saída nomeia essa chave e a classificação dela, e o arquivo regravado não a traz

### Requirement: Autoteste prova a preservação da classificação
O autoteste SHALL provar, numa cópia, que a regravação mantém a classificação das chaves que
continuam na perda e relata a de chave que saiu dela. Cada caso MUST falhar com a preservação
ou o relato desligado.

#### Scenario: Preservação desligada
- **WHEN** a regravação deixa de ler a classificação anterior
- **THEN** o autoteste falha no caso da regeneração sem mudança na perda

#### Scenario: Relato desligado
- **WHEN** a classificação de chave que saiu da perda deixa de ser relatada
- **THEN** o autoteste falha no caso da chave classificada fora da perda nova

## MODIFIED Requirements

### Requirement: Entrada da análise
`conferencia simular <base>` SHALL ler a amostra classificada de `[analise] sensibilidade`
da base e as exportações registradas da executada e da sonda. Amostra com linha sem
`elegivel`, base sem as duas execuções ou arquivo de sensibilidade ausente saem com DADOS,
sem gravar, nomeando o que falta.

#### Scenario: Amostra incompleta
- **WHEN** 4 das 53 linhas da amostra da Scopus estão classificadas
- **THEN** o comando sai com DADOS, informando 4 de 53 e remetendo à classificação

#### Scenario: Sonda não registrada
- **WHEN** a base não tem execução registrada da sonda
- **THEN** o comando sai com DADOS, nomeando a sonda e a base

#### Scenario: Arquivo de sensibilidade no lugar antigo
- **WHEN** existe `data/sensibilidade_scopus.csv` e não existe
  `analise/sensibilidade_scopus.csv`
- **THEN** o comando sai com DADOS, nomeando o caminho de `[analise] sensibilidade`, e não lê
  o arquivo de `data/`

### Requirement: Candidatos gravados
O comando SHALL gravar `[saidas] candidatos` (`candidatos_<base>.csv`), com uma linha por
candidato: termo, elegíveis alcançados, não elegíveis alcançados, acréscimo e as formas de
número que casaram. O arquivo é
saída regerável, gravada na pasta de `[saidas]`, fora do controle de versão. O comando MUST
NOT alterar protocolo, fonte, string, planilha nem o arquivo de sensibilidade.

#### Scenario: Arquivo gravado
- **WHEN** a análise da Scopus termina
- **THEN** `tmp/candidatos_scopus.csv` tem uma linha por candidato, na ordem do relato
