# Spec Delta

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
- **WHEN** existe `data/sensibilidade_scopus.toml` e não existe
  `analise/sensibilidade_scopus.toml`
- **THEN** o comando sai com DADOS, nomeando o caminho de `[analise] sensibilidade`, e não lê
  o arquivo de `data/`

### Requirement: Arquivo de sensibilidade versionado em analise/
`conferencia sensibilidade <base>` SHALL gravar `[analise] sensibilidade` da base, dentro de
`[analise] pasta`, em TOML, com uma tabela `[[amostra]]` por registro da amostra e só eles:
`chave`, `elegivel` e `nota`, do pesquisador, e título, ano e DOI, calculados. O arquivo é
versionado e é o lugar da classificação; `elegivel` aceita vazio, `sim` ou `não`.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `conferencia sensibilidade scopus` roda com a configuração do projeto
- **THEN** o arquivo gravado é `analise/sensibilidade_scopus.toml`, só com a amostra, e nada
  se grava em `data/` com esse conteúdo

#### Scenario: Classificação no mesmo arquivo
- **WHEN** o pesquisador classifica a amostra
- **THEN** escreve `sim` ou `não` no campo `elegivel` de cada `[[amostra]]` do próprio
  arquivo de sensibilidade, e `conferencia simular` a lê dele

#### Scenario: Valor fora do domínio
- **WHEN** uma entrada da amostra traz `elegivel = "talvez"`
- **THEN** `conferencia sensibilidade` e `conferencia simular` saem com DADOS, nomeando a
  chave e os valores aceitos, sem gravar

### Requirement: Regravação preserva a classificação
Ao regravar o arquivo de sensibilidade, o comando SHALL manter `elegivel` e `nota` de cada
chave que continua na perda: na amostra, se continua nela; em `[[fora_da_amostra]]`, se
saiu dela. A classificação de chave que saiu da perda MUST ser relatada na
saída, com a contagem e as chaves, antes de o arquivo ser regravado sem ela.

#### Scenario: Regeneração sem mudança na perda
- **WHEN** a Scopus tem 53 registros da amostra classificados e `conferencia sensibilidade
  scopus` roda de novo sobre as mesmas exportações
- **THEN** o arquivo regravado tem as mesmas 53 classificações, byte a byte

#### Scenario: Chave classificada fora da perda nova
- **WHEN** a executada passa a recuperar um registro que estava classificado na amostra
- **THEN** a saída nomeia essa chave e a classificação dela, e o arquivo regravado não a traz

#### Scenario: Chave classificada fora da amostra nova
- **WHEN** a perda cresce, o passo da seleção muda e uma chave classificada deixa a amostra
  sem deixar a perda
- **THEN** a saída nomeia a chave, a classificação vai a `[[fora_da_amostra]]` e não conta na
  fração elegível

#### Scenario: Chave que volta à amostra
- **WHEN** uma chave de `[[fora_da_amostra]]` volta a ser selecionada
- **THEN** a classificação volta com ela para `[[amostra]]`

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

## ADDED Requirements

### Requirement: Ordem de leitura por semelhança com as sementes
As entradas de `[[amostra]]` SHALL ser gravadas em ordem decrescente de semelhança com as
sementes do conjunto-semente, medida sobre título, resumo e palavras-chave pela maior
semelhança a uma semente da cópia de `[dados] zotero`. O arquivo MUST NOT trazer a medida nem
marca de "provável". Sem a cópia, a ordem SHALL ser a do título, e a saída SHALL dizer que a
ordem por semelhança não foi aplicada, nomeando `sementes copiar`.

#### Scenario: Amostra ordenada
- **WHEN** a cópia das sementes existe e se executa `conferencia sensibilidade wos`
- **THEN** as entradas do arquivo seguem a ordem decrescente de semelhança, e nenhuma traz a
  medida

#### Scenario: Sem cópia das sementes
- **WHEN** a cópia de `[dados] zotero` não existe
- **THEN** a amostra é gravada em ordem de título, e a saída nomeia `sementes copiar`

### Requirement: Seleção da amostra independe da ordem de leitura
O conjunto de chaves da amostra SHALL ser escolhido pela seleção sistemática sobre a perda
ordenada por título, antes e independentemente da ordem de leitura. O autoteste SHALL provar
que trocar as sementes não muda o conjunto da amostra, e o caso MUST falhar se a seleção
passar a usar a semelhança.

#### Scenario: Sementes trocadas
- **WHEN** o autoteste regrava a amostra com outro conjunto de sementes
- **THEN** o conjunto de chaves da amostra é o mesmo, e só a ordem muda

### Requirement: Visão de leitura e perda completa em temporários
`conferencia sensibilidade` SHALL gravar, na pasta de `[saidas]`, `[saidas]
leitura_sensibilidade` da base, com título, ano, DOI, palavras-chave, resumo e semelhança de
cada registro da amostra, na ordem de leitura, e `[saidas] perda`, com todos os registros da
perda. Ambos são regeneráveis e MUST NOT ficar em `[analise] pasta` nem em `data/`.

#### Scenario: Resumo fora do versionado
- **WHEN** se executa `conferencia sensibilidade scopus`
- **THEN** o resumo de cada registro da amostra está em `tmp/leitura_sensibilidade_scopus.md`
  e não está em `analise/sensibilidade_scopus.toml`

#### Scenario: Perda completa
- **WHEN** a perda da Scopus tem 949 registros
- **THEN** `tmp/perda_scopus.csv` traz os 949, e o arquivo versionado traz só a amostra

### Requirement: Concordância da ordem com a classificação
Com a amostra inteira classificada, `conferencia sensibilidade` SHALL relatar a concordância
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
- **WHEN** as 53 entradas da Scopus estão classificadas, todas como `sim`
- **THEN** a saída traz a AUC como não definida, e não `0,00`, com os elegíveis por terço e o
  tamanho da amostra
