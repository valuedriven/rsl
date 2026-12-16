## MODIFIED Requirements

### Requirement: Dossiê simples, detalhado e JSON
`projeto avaliar` SHALL imprimir o dossiê e, sem `--gravar`, MUST NOT gravar arquivo. Sem opção, a saída é
simples: índice global, tabela por seção, achados prioritários e o que não foi medido. Com
`--detalhado`, acrescenta critério, evidência, métricas e impacto. Com `--json`, emite a
mesma informação legível por máquina. `--secao` restringe a uma seção.

#### Scenario: Saída simples
- **WHEN** se executa `projeto avaliar` sem opção
- **THEN** imprime índice global, tabela por seção, achados prioritários e a lista do que não
  foi medido, e não grava arquivo

#### Scenario: Saída detalhada
- **WHEN** se executa `projeto avaliar --detalhado`
- **THEN** cada seção mostra os critérios com estado e evidência

#### Scenario: Saída JSON
- **WHEN** se executa `projeto avaliar --json`
- **THEN** a saída traz seções, critérios, métricas e achados em estrutura legível por máquina

#### Scenario: Filtro por seção
- **WHEN** se executa `projeto avaliar --secao controle-terminologico`
- **THEN** só essa seção aparece, com o seu índice e a sua cobertura

## ADDED Requirements

### Requirement: Retrato datado do dossiê
`projeto avaliar --gravar` SHALL gravar em `[relato] avaliacao`, de forma atômica, o retrato do
dossiê em Markdown, com o mesmo conteúdo de `--detalhado` (índice global, cobertura, tabela
por seção, critérios com estado e evidência, métricas, achados propostos e o que não foi
medido) e a data e a hora da avaliação. O código de saída SHALL ser o do dossiê.

#### Scenario: Gravação do retrato
- **WHEN** se executa `projeto avaliar --gravar` com a rubrica aprovada
- **THEN** o arquivo de `[relato] avaliacao` traz o dossiê detalhado e a data e a hora da
  avaliação, e o subcomando sai com o código do dossiê

#### Scenario: Retrato e terminal concordam
- **WHEN** se executa `projeto avaliar --detalhado` e `projeto avaliar --gravar` sobre o mesmo
  estado
- **THEN** o retrato traz os mesmos índices, estados e achados que o terminal

#### Scenario: Rubrica reprovada
- **WHEN** a rubrica reprova e se executa `projeto avaliar --gravar`
- **THEN** o subcomando sai com REPROVADO, relata os problemas e nada é gravado

#### Scenario: Combinação recusada
- **WHEN** se executa `projeto avaliar --gravar --json` ou `projeto avaliar --gravar --secao X`
- **THEN** o subcomando sai com USO e nada é gravado

### Requirement: Retrato não é fonte nem saída reproduzível
Nenhum subcomando SHALL ler valor do arquivo de `[relato] avaliacao`, e nenhuma conferência
MUST reprovar o retrato por diferir do estado corrente: ele descreve o projeto na data que
declara.

#### Scenario: Estado mudou depois do retrato
- **WHEN** uma execução é importada depois de `projeto avaliar --gravar` e se executa
  `projeto validar --tudo --sem-autoteste`
- **THEN** nenhuma conferência reprova por causa de `[relato] avaliacao`
