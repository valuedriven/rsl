# Spec Delta

## MODIFIED Requirements

### Requirement: Conferência verifica coerência interna
`--conferir` SHALL reprovar contradições internas: termo de STR ausente das linhas do CT que
compõem a STR da faceta (regra de `geracao-das-strings`); STR diferente da STR esperada
calculada do quadro ("STR é a união do quadro da faceta", em `geracao-das-strings`); termo do
quadro em mais de uma faceta; expressão sem as âncoras; executada que não seja a união das
específicas; semente sem base ou com base fora da tabela de bases; dimensão de critério em
uso não declarada no protocolo. A sonda ser a conjunção das âncoras é garantida pela
identificação ("Executada e sonda identificadas pela composição") e não é conferida de novo.
A faixa de sensibilidade é parâmetro da configuração e é validada na leitura de
`config.toml`, não na coerência do protocolo.

#### Scenario: Termo da string fora do quadro
- **WHEN** uma STR contém um termo que não consta das linhas do CT que compõem a STR da sua
  faceta
- **THEN** `--conferir` reprova, nomeando a faceta e o termo

#### Scenario: STR divergente da gerada
- **WHEN** o CT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, ou o CT3
  ganhou um termo que a STR não tem
- **THEN** `--conferir` reprova, nomeando a faceta, os termos a mais e a menos, e
  `strings gerar` como correção

#### Scenario: Subsumido presente na STR
- **WHEN** a STR1 contém `"ontology"` e `"domain ontology"`
- **THEN** `--conferir` reprova a STR1 como divergente da gerada, nomeando `domain ontology`
  como subsumido por `ontology`

#### Scenario: Termo em duas facetas do quadro
- **WHEN** `nível de ensino` consta do CT2 e do CT4
- **THEN** `--conferir` reprova, nomeando o termo e as duas facetas

#### Scenario: Mesma forma em idiomas da mesma faceta
- **WHEN** `contexto de uso` consta das colunas pt e es do CT4
- **THEN** `--conferir` não reprova por atribuição única

#### Scenario: Dimensão de critério com grafia do protocolo
- **WHEN** a lista de dimensões em uso tem "Idioma" e o protocolo declara CE3 com "Idioma"
- **THEN** `--conferir` não reprova por dimensão de critério

#### Scenario: Distribuição das sementes não é declarada em prosa
- **WHEN** o conjunto-semente está só no arquivo de sementes, sem parágrafo de incidências
  no protocolo
- **THEN** `--conferir` não reprova por distribuição; a distribuição por base é calculada do
  campo `bases` do arquivo e exibida

### Requirement: Autoteste prova as reprovações do controle terminológico
`projeto autoteste` SHALL injetar, numa cópia em memória, cada defeito de forma e de
coerência do controle terminológico: título fora da forma, número divergente, duas facetas,
forma antiga, primeira célula do cabeçalho fora da forma, rótulo desconhecido, termo em duas
linhas, termo fora da linha esperada com e sem planilha, termo de "Termos sinônimos ou
relacionados" ausente da STR. Defeito não reprovado, ou reprovado com outro código, MUST
fazer o autoteste falhar.

#### Scenario: Conferência cruzada que não reprova
- **WHEN** o autoteste move, numa cópia, um termo sem decisão para "Descritores
  correspondentes" e `--conferir` não reprova
- **THEN** `projeto autoteste` falha, nomeando o defeito

#### Scenario: Forma antiga ignorada
- **WHEN** o autoteste troca, numa cópia, um título CT pelo cabeçalho antigo e a leitura não
  sai com PROTOCOLO_ILEGIVEL
- **THEN** `projeto autoteste` falha, nomeando o defeito e o código obtido

#### Scenario: Sinônimo ausente da STR
- **WHEN** o autoteste retira da cópia da STR1 um termo que está na linha "Termos sinônimos
  ou relacionados" do CT1 e `documentos conferir` não reprova
- **THEN** `projeto autoteste` falha, nomeando o defeito
