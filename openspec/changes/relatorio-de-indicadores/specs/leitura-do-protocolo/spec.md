# Spec Delta

## ADDED Requirements

### Requirement: Parâmetros de qualidade lidos da tabela do protocolo
O protocolo SHALL poder declarar, na tabela "Parâmetros de qualidade da busca", o limiar de
aderência, a faixa de sensibilidade e a divergência máxima da fidelidade, uma linha por
parâmetro, com a chave da gramática e o valor. O valor declarado SHALL prevalecer sobre o
padrão de `[padroes]`; parâmetro sem linha usa o padrão. Valor ilegível ou fora do domínio
MUST reprovar com PROTOCOLO_ILEGIVEL, sem cair no padrão.

#### Scenario: Faixa declarada no protocolo
- **WHEN** a tabela declara a faixa de sensibilidade de 5% a 15% e o `config.toml` traz
  `[0.02, 0.09]`
- **THEN** a faixa em uso é 5% a 15%, e `configuracao mostrar` exibe a origem `protocolo`

#### Scenario: Parâmetro sem linha
- **WHEN** a tabela não declara a divergência máxima da fidelidade
- **THEN** o leitor usa `padroes.divergencia_fidelidade`, com origem `padrão (config.toml)`

#### Scenario: Faixa invertida
- **WHEN** a tabela declara a faixa de sensibilidade de 15% a 5%
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o parâmetro e dizendo que o
  inferior deve ser menor que o superior

#### Scenario: Parâmetro desconhecido
- **WHEN** a tabela traz a linha `limiar_precisao`
- **THEN** a leitura reprova, nomeando a linha e os parâmetros admitidos

### Requirement: Limiar de aderência só na tabela
O limiar de aderência SHALL ser lido só da tabela "Parâmetros de qualidade da busca" ou do
padrão. A regra de ajuste da seção "Conjunto-semente" SHALL remeter ao limiar sem repetir o
valor; percentual na linha da regra de ajuste MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
a linha, porque seria segunda fonte do mesmo parâmetro.

#### Scenario: Valor repetido na regra
- **WHEN** a regra de ajuste diz "recuperação inferior a 80% na união" e a tabela declara 80%
- **THEN** a leitura reprova, nomeando a linha da regra de ajuste e a tabela

#### Scenario: Regra que remete à tabela
- **WHEN** a regra de ajuste diz "recuperação inferior ao limiar de aderência" e a tabela
  declara 80%
- **THEN** a leitura aprova, e o limiar em uso é 80%, com origem `protocolo`

## MODIFIED Requirements

### Requirement: Protocolo sobrescreve o padrão da configuração
`config.toml` SHALL conter valor padrão para todo parâmetro **não estrutural**. Quando o
protocolo declara o parâmetro, o valor do protocolo SHALL prevalecer; quando não declara,
vale o padrão. Parâmetro estrutural não tem padrão (ver "Parâmetros estruturais só do
protocolo").

#### Scenario: Protocolo declara o parâmetro
- **WHEN** a tabela "Parâmetros de qualidade da busca" declara o limiar de aderência 80% e
  `config.toml` traz outro padrão
- **THEN** o leitor usa 80%

#### Scenario: Protocolo não declara o parâmetro
- **WHEN** o protocolo não declara o limiar de divergência da fidelidade
- **THEN** o leitor usa o padrão de `config.toml`

#### Scenario: Declaração ilegível não cai no padrão
- **WHEN** o protocolo tem o trecho do parâmetro mas o valor não é legível
- **THEN** a conferência reprova, nomeando o parâmetro, sem usar o padrão

#### Scenario: Configuração ausente ou incompleta
- **WHEN** `config.toml` não existe, não é TOML válido ou não tem um parâmetro não estrutural
- **THEN** o script termina com erro que nomeia o arquivo e o parâmetro

### Requirement: Conferência verifica coerência interna
`--conferir` SHALL reprovar contradições internas: termo de STR ausente das linhas do CT que
compõem a STR da faceta (regra de `geracao-das-strings`); STR diferente da STR esperada
calculada do quadro ("STR é a união do quadro da faceta", em `geracao-das-strings`); termo do
quadro em mais de uma faceta; expressão sem as âncoras; executada que não seja a união das
específicas; semente sem base ou com base fora da tabela de bases; dimensão de critério em
uso não declarada no protocolo. A sonda ser a conjunção das âncoras é garantida pela
identificação ("Executada e sonda identificadas pela composição") e não é conferida de novo.
Os parâmetros de qualidade são validados na leitura da tabela "Parâmetros de qualidade da
busca" e, no padrão, na leitura de `config.toml`, não na coerência do protocolo.

#### Scenario: Termo da string fora do quadro
- **WHEN** uma STR contém um termo que não consta das linhas do CT que compõem a STR da sua
  faceta
- **THEN** `--conferir` reprova, nomeando a faceta e o termo

#### Scenario: STR divergente da gerada
- **WHEN** o CT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, ou o CT3
  ganhou um termo que a STR não tem
- **THEN** `--conferir` reprova, nomeando a faceta, os termos a mais e a menos,
  `termos validar --gravar` como correção normal e `strings gerar` para o detalhe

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

## REMOVED Requirements

### Requirement: Faixa de sensibilidade vinda da configuração
**Reason**: Decisão do pesquisador de 2026-12-01: os limiares ficam no protocolo, com padrão
no `config.toml`. A regra removida (change `protocolo-busca-cinco-colunas`, 2026-11-29)
existia porque a faixa era extraída da prosa das notas; a tabela própria, legível pela
gramática, resolve esse motivo.
**Migration**: Declarar a faixa na tabela "Parâmetros de qualidade da busca"; sem a linha,
vale `padroes.sensibilidade`, validado como antes (inferior menor que superior, dentro de
0–1). Ver "Parâmetros de qualidade lidos da tabela do protocolo".
