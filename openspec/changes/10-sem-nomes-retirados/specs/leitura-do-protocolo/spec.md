## ADDED Requirements

### Requirement: Autoteste parcial declarado como parcial
Quando houver caso não executado, o autoteste SHALL declarar que o resultado é parcial e
terminar com o código PARCIAL, desde que nenhum caso executado tenha falhado. Havendo
falha, o código é REPROVADO, e a mensagem informa também os casos não executados. O número
de casos não executados SHALL vir de contagem feita pelo próprio autoteste (um caso trocado
pelo aviso, ou número calculado dos dados); o bloco que deixa de rodar por retorno
antecipado SHALL ser relatado como bloco inteiro, de tamanho não contado, e MUST NOT levar
número escrito à mão.

#### Scenario: Arquivos alimentados ausentes
- **WHEN** `projeto validar --autoteste` termina sem falha e com casos não executados
- **THEN** a última mensagem diz que o autoteste é parcial, quantos casos não rodaram e por
  quê, e o código de saída é PARCIAL

#### Scenario: Falha com casos não executados
- **WHEN** um caso executado falha e há casos não executados
- **THEN** o código de saída é REPROVADO, e a mensagem informa os casos não executados

#### Scenario: Bloco não executado
- **WHEN** um grupo encerra antes dos seus casos por falta de dado de ensaio
- **THEN** o relato diz que o restante do bloco não foi executado e por quê, sem número de
  casos, e o código de saída é PARCIAL

#### Scenario: Número escrito à mão recusado
- **WHEN** um grupo chama o aviso de casos não executados com número escrito à mão como
  primeiro argumento
- **THEN** a chamada é recusada no próprio autoteste, em vez de relatar um número que não
  foi contado

### Requirement: Parâmetros estruturais lidos só do protocolo
Composição das expressões, facetas e âncoras, instrumentos, bases e idiomas do quadro SHALL
ser lidos só do protocolo, sem padrão. O conjunto-semente SHALL ser lido só do arquivo de
sementes, localizado por `[protocolo] sementes` do `config.toml`, sem padrão. Ausência ou
valor inválido MUST reprovar a leitura, nomeando tabela ou arquivo, linha ou semente e
campo.

#### Scenario: Tabela estrutural ausente
- **WHEN** o protocolo não tem a tabela "Bases de dados"
- **THEN** a leitura reprova nomeando a tabela, e nenhum valor da configuração é usado

#### Scenario: Seção fora do esquema na configuração
- **WHEN** `config.toml` traz seção que o esquema não declara
- **THEN** o script termina com erro que nomeia a seção como desconhecida

#### Scenario: Chave fora do esquema em seção declarada
- **WHEN** `config.toml` traz, em seção declarada, chave que o esquema não declara
- **THEN** o script termina com erro de configuração que nomeia a chave como desconhecida

### Requirement: Autoteste prova a reprovação do controle terminológico
`projeto validar --autoteste` SHALL injetar, numa cópia em memória, cada defeito de forma e de
coerência do controle terminológico: título fora da forma, número divergente, duas facetas,
primeira célula do cabeçalho fora da forma, rótulo desconhecido, termo em duas
linhas, termo repetido entre idiomas, termo fora da linha esperada com e sem planilha, termo
de "Termos sinônimos ou relacionados" ausente da STR. Defeito não reprovado, ou reprovado com
outro código, MUST fazer o autoteste falhar.

#### Scenario: Conferência cruzada que não reprova
- **WHEN** o autoteste move, numa cópia, um termo sem decisão para "Descritores
  correspondentes" e `--conferir` não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

#### Scenario: Duplicata entre idiomas não reprovada
- **WHEN** o autoteste põe a mesma forma em dois idiomas do mesmo QT numa cópia e `--conferir`
  não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

#### Scenario: Forma fora da gramática ignorada
- **WHEN** o autoteste troca, numa cópia, um título QT por cabeçalho fora da gramática e a
  leitura não sai com PROTOCOLO_ILEGIVEL
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito e o código obtido

#### Scenario: Sinônimo ausente da STR
- **WHEN** o autoteste retira da cópia da STR1 um termo que está na linha "Termos sinônimos
  ou relacionados" do QT1 e `protocolo validar --expressoes` não reprova
- **THEN** `projeto validar --autoteste` falha, nomeando o defeito

### Requirement: Sem mínimo de termos na STR
`--conferir` MUST NOT reprovar uma STR pelo número de termos: o tamanho da STR resulta do
controle terminológico.

#### Scenario: STR curta
- **WHEN** a STR1 tem poucos termos e é igual à STR gerada
- **THEN** `--conferir` não reprova a STR1

#### Scenario: Chave fora do esquema de [conferencia]
- **WHEN** `config.toml` traz, em `[conferencia]`, chave que o esquema não declara
- **THEN** a configuração reprova com CONFIGURACAO, nomeando a chave como desconhecida

## MODIFIED Requirements

### Requirement: Arquivo mínimo de sementes fora do esquema reprova
Arquivo de sementes ausente MUST terminar com CONFIGURACAO, nomeando a chave e o caminho.
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a semente e o campo: TOML inválido; campo
obrigatório ausente ou de tipo errado; campo desconhecido; `id` fora da forma `SEn`,
repetido ou fora da sequência a partir de SE1; `doi` ausente, fora da forma `10.x/…` ou
repetido; base fora da tabela de bases, com outra grafia ou repetida; chave de
`alinhamento_facetas` fora da tabela de facetas, ou com frase vazia.

#### Scenario: Lacuna na numeração
- **WHEN** o arquivo tem SE1, SE2 e SE4, sem SE3
- **THEN** a leitura reprova, nomeando SE4 e o `id` esperado, SE3

#### Scenario: Sigla com outra grafia
- **WHEN** a semente SE2 cita a base `WoS` e a tabela de bases declara `wos`
- **THEN** a leitura reprova, nomeando SE2 e a sigla

#### Scenario: Faceta inexistente no alinhamento
- **WHEN** a semente SE7 traz `alinhamento_facetas = { FCT9 = "ontologia" }` e a tabela de
  facetas vai até FCT4
- **THEN** a leitura reprova, nomeando SE7 e a faceta

#### Scenario: Frase de alinhamento vazia
- **WHEN** a semente SE7 traz `alinhamento_facetas = { FCT1 = "" }`
- **THEN** a leitura reprova, nomeando SE7 e FCT1

#### Scenario: Semente sem DOI
- **WHEN** uma semente não traz `doi`
- **THEN** a leitura reprova, nomeando a semente e o campo `doi`

#### Scenario: Campo desconhecido
- **WHEN** uma semente traz o campo `titlo`
- **THEN** a leitura reprova, nomeando a semente e o campo

#### Scenario: Arquivo ausente
- **WHEN** `[protocolo] sementes` aponta um arquivo que não existe
- **THEN** o subcomando termina com CONFIGURACAO, nomeando a chave e o caminho, e nenhuma
  semente é presumida

### Requirement: Autoteste prova a reprovação do esquema mínimo
O autoteste SHALL injetar numa cópia do arquivo de sementes, a partir das sementes lidas,
cada um destes defeitos e exigir PROTOCOLO_ILEGIVEL: `doi` ausente, `doi` fora da forma,
`doi` repetido, faceta do alinhamento fora da tabela, frase de alinhamento vazia, lacuna na
numeração dos `id` e campo desconhecido.

#### Scenario: DOI ausente reprova
- **WHEN** o autoteste retira o `doi` de uma semente numa cópia
- **THEN** a cópia reprova com PROTOCOLO_ILEGIVEL; se for aprovada, o autoteste falha

#### Scenario: Defeito não detectado
- **WHEN** a cópia com campo desconhecido é aprovada
- **THEN** o autoteste falha, nomeando o defeito

## REMOVED Requirements

### Requirement: Resultado parcial do autoteste declarado
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Autoteste parcial declarado como parcial», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Parâmetros estruturais só do protocolo
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Parâmetros estruturais lidos só do protocolo», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Autoteste prova as reprovações do controle terminológico
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Autoteste prova a reprovação do controle terminológico», com o texto vigente e as recusas como casos da recusa genérica.

### Requirement: Sem mínimo de termos por STR
**Reason**: o requisito tem cenário de título com item retirado; vale o estado atual, e o histórico fica no git.
**Migration**: o requisito volta como «Sem mínimo de termos na STR», com o texto vigente e as recusas como casos da recusa genérica.
