## ADDED Requirements

### Requirement: Expressão geral declarada pela classe
O leitor SHALL ler a classe de cada expressão do campo `classe` da tabela de expressões:
`geral`, a que compõe o portfólio, ou `complementar`, a que não o compõe e serve às métricas.
O protocolo MUST declarar exatamente uma expressão geral. Nenhuma, ou mais de uma, MUST
reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela e as expressões declaradas gerais. O papel
MUST NOT ser deduzido da composição. `projeto mostrar --configuracao` SHALL exibir a geral, com
origem "protocolo (classe)".

#### Scenario: Uma geral declarada
- **WHEN** uma única expressão traz `classe = "geral"` e as demais `classe = "complementar"`
- **THEN** a leitura aprova, e a geral é a expressão declarada

#### Scenario: Duas gerais
- **WHEN** duas expressões trazem `classe = "geral"`
- **THEN** a leitura reprova, nomeando as duas

#### Scenario: Nenhuma geral
- **WHEN** todas as expressões trazem `classe = "complementar"`
- **THEN** a leitura reprova, dizendo que falta a expressão geral

#### Scenario: Classe independente da composição
- **WHEN** a expressão declarada geral tem um grupo de mais de uma STR
- **THEN** a leitura aprova, e essa expressão é a geral

## MODIFIED Requirements

### Requirement: Papéis das expressões expostos uma única vez
O leitor SHALL expor os papéis das expressões, calculados uma única vez a partir da classe
declarada e das âncoras lidas: âncoras, a geral e as complementares. A conferência de coerência
e a derivação MUST usar esse mesmo cálculo.

#### Scenario: Papéis do protocolo atual
- **WHEN** o protocolo atual é lido
- **THEN** a geral e as complementares são as que a classe declara, sem outro papel

### Requirement: Conferência verifica coerência interna
`protocolo validar` SHALL reprovar contradições internas: termo de STR ausente das linhas do QT que
compõem a STR da faceta (regra de `geracao-das-strings`); STR diferente da STR esperada
calculada do quadro ("STR é a união do quadro da faceta", em `geracao-das-strings`); termo do
quadro em mais de uma faceta; expressão sem as âncoras; complementar não contida na geral;
semente sem base ou com base fora da tabela de bases; dimensão de critério em uso não declarada
no protocolo. Os parâmetros de qualidade são validados na leitura da tabela "Parâmetros de
qualidade da busca" e, no padrão, na leitura de `config.toml`, não na coerência do protocolo.

#### Scenario: Termo da string fora do quadro
- **WHEN** uma STR contém um termo que não consta das linhas do QT que compõem a STR da sua
  faceta
- **THEN** `protocolo validar` reprova, nomeando a faceta e o termo

#### Scenario: STR divergente da gerada
- **WHEN** o QT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, ou o QT3
  ganhou um termo que a STR não tem
- **THEN** `protocolo validar` reprova, nomeando a faceta, os termos a mais e a menos,
  `termos validar --gravar` como correção normal e `expressoes gerar` para o detalhe

#### Scenario: Subsumido presente na STR
- **WHEN** a STR1 contém `"ontology"` e `"domain ontology"`
- **THEN** `protocolo validar` reprova a STR1 como divergente da gerada, nomeando `domain ontology`
  como subsumido por `ontology`

#### Scenario: Termo em duas facetas do quadro
- **WHEN** `nível de ensino` consta do QT2 e do QT4
- **THEN** `protocolo validar` reprova, nomeando o termo e as duas facetas

#### Scenario: Mesma forma em idiomas da mesma faceta
- **WHEN** `contexto de uso` consta das colunas pt e es do QT4
- **THEN** `protocolo validar` não reprova por atribuição única

#### Scenario: Dimensão de critério com grafia do protocolo
- **WHEN** a lista de dimensões em uso tem "Idioma" e o protocolo declara CE3 com "Idioma"
- **THEN** `protocolo validar` não reprova por dimensão de critério

#### Scenario: Distribuição das sementes não é declarada em prosa
- **WHEN** o conjunto-semente está só no arquivo de sementes, sem parágrafo de incidências
  no protocolo
- **THEN** `protocolo validar` não reprova por distribuição; a distribuição por base é calculada do
  campo `bases` do arquivo e exibida

## REMOVED Requirements

### Requirement: Executada e expressão de controle identificadas pela composição
**Reason**: O papel passa a ser declarado pela classe; não há expressão de controle.
**Migration**: "Expressão geral declarada pela classe".
