## MODIFIED Requirements

### Requirement: Arquivo de sensibilidade versionado em analise/
`conferencia sensibilidade <base>` SHALL gravar `[analise] sensibilidade` da base, dentro de
`[analise] pasta`, em TOML, com uma tabela `[[amostra]]` por registro da amostra e só eles.
Os campos de cada entrada SHALL vir nesta ordem: `doi`, `titulo`, `ano`, `palavras_chave` e
`resumo`, calculados, e `facetas`, `nota` e `elegivel`, do pesquisador. O arquivo MUST NOT
trazer o campo `chave`: a chave de cada entrada SHALL ser calculada na leitura, pela regra da
deduplicação, como o DOI normalizado ou, sem DOI, o título normalizado. `elegivel` aceita
vazio, `yes` ou `no`. `facetas` é uma tabela cujas chaves são identificadores de faceta do
protocolo e cujos valores são booleanos TOML; faceta ausente da tabela é faceta não
classificada. O arquivo é o lugar da classificação.

#### Scenario: Arquivo gravado em analise/
- **WHEN** `conferencia sensibilidade scopus` roda com a configuração do projeto
- **THEN** o arquivo gravado é `analise/sensibilidade_scopus.toml`, só com a amostra, cada
  entrada nova com `doi` como primeiro campo, `resumo` e `palavras_chave` preenchidos,
  `facetas = {}` e `elegivel = ""` como último campo, e nada se grava em `data/` com esse
  conteúdo

#### Scenario: Classificação no mesmo arquivo
- **WHEN** o pesquisador classifica a amostra
- **THEN** escreve `yes` ou `no` em `elegivel`, apaga o `resumo` da entrada e, em `facetas`,
  escreve `true` ou `false` para cada faceta do protocolo, por exemplo
  `facetas = { FCT1 = true, FCT2 = true, FCT3 = false, FCT4 = false }`, e `conferencia
  simular` lê `elegivel` do próprio arquivo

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

### Requirement: Elegibilidade coerente com as facetas
Entrada com `elegivel = "yes"` e todas as facetas do protocolo classificadas SHALL satisfazer,
com as facetas `true`, a composição da expressão executada do protocolo. Caso contrário,
`conferencia sensibilidade`, `conferencia simular` e o relatório de indicadores MUST sair com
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

### Requirement: Visão de leitura e perda completa em temporários
`conferencia sensibilidade` SHALL gravar, na pasta de `[saidas]`, `[saidas]
leitura_sensibilidade` da base, com título, ano, DOI, palavras-chave, resumo e semelhança de
cada registro da amostra, na ordem de leitura, e `[saidas] perda`, com todos os registros da
perda. Ambos são regeneráveis e MUST NOT ficar em `[analise] pasta` nem em `data/`.

#### Scenario: Resumo fora do versionado
- **WHEN** se executa `conferencia sensibilidade scopus`
- **THEN** o resumo de cada registro da amostra está em `tmp/leitura_sensibilidade_scopus.md`,
  e o de `analise/sensibilidade_scopus.toml` só fica nas entradas ainda sem `elegivel`, que o
  versionamento recusa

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
- **WHEN** as 53 entradas da Scopus estão classificadas, todas como `yes`
- **THEN** a saída traz a AUC como não definida, e não `0,00`, com os elegíveis por terço e o
  tamanho da amostra

## ADDED Requirements

### Requirement: Resumo removido ao classificar
Entrada com `elegivel` preenchido MUST NOT trazer o campo `resumo`. `conferencia
sensibilidade`, `conferencia simular` e o relatório de indicadores MUST sair com DADOS,
nomeando o arquivo e as chaves das entradas classificadas que ainda trazem `resumo`, sem
gravar. A regravação SHALL escrever `resumo` só nas entradas sem `elegivel`, e MUST NOT
devolvê-lo à entrada classificada nem às de `[[fora_da_amostra]]`.

#### Scenario: Classificada com resumo
- **WHEN** uma entrada da ERIC traz `elegivel = "no"` e `resumo` preenchido
- **THEN** o comando sai com DADOS, nomeando `analise/sensibilidade_eric.toml` e a chave da
  entrada, e não grava

#### Scenario: Regravação não devolve o resumo
- **WHEN** uma entrada classificada sem `resumo` continua na amostra e `conferencia
  sensibilidade` regrava o arquivo
- **THEN** a entrada regravada não traz `resumo`, e as entradas ainda sem `elegivel` o trazem

### Requirement: Versionamento recusa resumo
`dados conferir --indice` SHALL ler, no índice do git, a versão preparada para commit de cada
arquivo de `[analise] sensibilidade` e sair com REPROVADO quando alguma entrada trouxer o
campo `resumo`, nomeando o arquivo e as chaves. Arquivo fora do índice não é lido. O gancho
`.githooks/pre-commit`, versionado, SHALL executar essa conferência e recusar o commit quando
ela reprova. Ativar o gancho é configuração local do clone (`git config core.hooksPath
.githooks`), feita pelo pesquisador.

#### Scenario: Arquivo com resumo preparado para commit
- **WHEN** `analise/sensibilidade_eric.toml` está no índice com uma entrada que traz `resumo`
- **THEN** `dados conferir --indice` sai com REPROVADO, nomeando o arquivo e a chave, e o
  commit com o gancho ativo é recusado

#### Scenario: Arquivo classificado sem resumo
- **WHEN** todas as entradas do arquivo no índice estão sem `resumo`
- **THEN** a conferência passa e o commit segue

#### Scenario: Resumo só na cópia de trabalho
- **WHEN** a versão no índice não traz `resumo` e a cópia de trabalho traz
- **THEN** a conferência passa, porque o que se versiona é o índice

### Requirement: Autoteste prova a remoção do resumo
O autoteste SHALL provar, numa cópia, a recusa da entrada classificada com `resumo`, a
regravação sem devolver o resumo e a recusa do índice com `resumo`. Cada caso MUST falhar com a
recusa ou a remoção desligada.

#### Scenario: Recusa da classificada com resumo desligada
- **WHEN** a leitura deixa de recusar entrada classificada com `resumo`
- **THEN** o autoteste falha no caso da classificada com resumo

#### Scenario: Recusa do índice desligada
- **WHEN** `dados conferir --indice` deixa de ler o campo `resumo`
- **THEN** o autoteste falha no caso do arquivo com resumo preparado para commit
