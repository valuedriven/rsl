## ADDED Requirements

### Requirement: Prova da composição pela contenção na geral
A prova da composição da derivação SHALL verificar, sobre todas as combinações de facetas, que
cada complementar está contida na geral e que toda expressão é satisfeita por ao menos uma
combinação. A complementar não contida na geral MUST ser reportada com a combinação de facetas
em que a contenção falha. Os identificadores e o número das expressões MUST NOT ser fixados no
código.

#### Scenario: Protocolo com complementares contidas
- **WHEN** a derivação roda com a composição atual do protocolo
- **THEN** a prova não reporta problema, e as expressões derivadas são as complementares

#### Scenario: Complementar fora da geral
- **WHEN** uma cópia declara complementar uma expressão que a geral não contém
- **THEN** a prova reporta a complementar e a combinação de facetas em que a contenção falha

#### Scenario: Número de complementares variável
- **WHEN** uma cópia declara uma complementar a mais, contida na geral
- **THEN** a prova não reporta problema, e a nova complementar entra nas deriváveis, sem
  alteração de código

### Requirement: Deriváveis são as complementares
As expressões deriváveis SHALL ser as complementares declaradas, calculadas localmente sobre a
exportação da geral. Nenhuma complementar MUST compor o portfólio.

#### Scenario: Deriváveis pela classe
- **WHEN** o protocolo declara uma geral e três complementares
- **THEN** as deriváveis são as três complementares

### Requirement: Recuperação das sementes relatada sobre a geral
A recuperação das sementes SHALL relatar a recuperação do conjunto-semente na geral com um
único numerador e denominador e SHALL compará-la ao limiar de recuperação das sementes,
identificando-a como a que decide a passagem. O relato MUST NOT trazer recuperação de outra
expressão.

#### Scenario: Relato único da geral
- **WHEN** há 10 sementes, das quais 8 recuperadas na geral
- **THEN** o relato mostra 8/10, comparado ao limiar, como a recuperação que decide a passagem,
  e não traz outra recuperação

#### Scenario: Geral abaixo do limiar
- **WHEN** a recuperação do conjunto na geral fica abaixo do limiar
- **THEN** o relato declara a recuperação das sementes abaixo do limiar

### Requirement: Corpus da derivação é só a geral
`expressoes contar`, o conjunto derivado de `indicadores medir --fidelidade`,
`indicadores medir --recuperacao` e a perda da restrição de `indicadores medir --sensibilidade`
SHALL ler só as execuções registradas da geral. As execuções diretas das complementares MUST
NOT entrar nos registros, nas contagens, na ordem de triagem, na recuperação das sementes nem
na perda da restrição.

#### Scenario: Execução direta de complementar fora do corpus
- **WHEN** uma complementar está registrada com exportação própria
- **THEN** `expressoes contar` não lê essa exportação, e as contagens brutas não a somam;
  `indicadores medir --fidelidade` lê a exportação como execução direta e a compara com o
  conjunto derivado da geral da mesma base

#### Scenario: Semente só na execução direta
- **WHEN** uma semente aparece só na exportação de uma complementar
- **THEN** `indicadores medir --recuperacao` não a conta como recuperada

### Requirement: Autoteste prova o casamento e o corpus da geral
O autoteste SHALL provar, com registros sintéticos e termos e identificadores lidos da
composição, que o casamento local reconhece um plural que o sufixo `s`/`es` não alcança, e que
um registro só da execução direta de uma complementar fica fora das contagens, da ordem de
triagem, da recuperação das sementes e da perda da restrição.

#### Scenario: Plural irregular sem o sufixo aproximado
- **WHEN** o casamento local volta a usar os termos do protocolo com sufixo `s`/`es`
- **THEN** o autoteste falha no caso do plural irregular

#### Scenario: Complementar de volta ao corpus
- **WHEN** a derivação volta a ler todas as execuções registradas
- **THEN** o autoteste falha no caso do registro só da execução direta da complementar

### Requirement: Recorte local nas exportações registradas
Na base que declara o recorte temporal com `destino = "local"`, toda leitura das exportações
registradas da base SHALL retirar os registros com ano fora do intervalo do protocolo antes do
uso, em todos os comandos que leem as exportações. Registro sem ano legível MUST ser mantido e
marcado, como na regra geral. Nas demais bases, a leitura não muda.

#### Scenario: Perda da restrição sem registros antigos
- **WHEN** a geral da ERIC, exportada sem filtro de data, traz registros de 2005 fora das
  complementares
- **THEN** `indicadores medir --sensibilidade --base eric` não os conta na perda nem os põe na amostra

#### Scenario: Semente recuperada com recorte local
- **WHEN** uma semente esperada na ERIC está na exportação da geral com ano 2019
- **THEN** `indicadores medir --recuperacao` a conta como recuperada, e registro de 2010 da mesma
  exportação não entra no corpus da derivação

#### Scenario: Ano ilegível no recorte local
- **WHEN** um registro da exportação da ERIC não tem ano legível
- **THEN** ele é mantido e marcado `ano ausente`, como nas demais bases

#### Scenario: Base com filtro na consulta
- **WHEN** a WoS declara CE1 com `destino = "consulta"`
- **THEN** a leitura das exportações da WoS não retira registro, e registro fora do intervalo
  segue relatado pela conferência do recorte

### Requirement: Fidelidade por base e por complementar
`indicadores medir --fidelidade` SHALL receber a base e uma complementar, e SHALL derivar o
conjunto só das exportações da geral dessa base, com o vocabulário dela. A execução direta SHALL
ser o arquivo dado ou, sem ele, as exportações registradas da complementar na base. Base sem a
geral registrada, ou sem execução direta registrada quando não se dá arquivo, MUST sair com
DADOS e nomear o registro que falta. A geral MUST ser recusada com USO.

#### Scenario: Corpus de outra base
- **WHEN** a WoS e a Scopus têm a geral registrada, e um registro só da geral da Scopus
  satisfaz uma complementar
- **THEN** a fidelidade dessa complementar na WoS não o conta no conjunto derivado

#### Scenario: Execução direta registrada
- **WHEN** uma complementar está registrada na WoS e se mede a sua fidelidade na WoS
- **THEN** a execução direta são as exportações registradas dessa complementar na WoS

#### Scenario: Sem execução direta
- **WHEN** a base não tem a complementar registrada e não se dá arquivo
- **THEN** o subcomando sai com DADOS e mostra o `buscas importar` que falta

#### Scenario: Geral recusada
- **WHEN** se pede a fidelidade da geral
- **THEN** o subcomando sai com USO, nomeando as complementares

## MODIFIED Requirements

### Requirement: Recuperação das sementes na execução mais recente
`indicadores medir --recuperacao` SHALL ler, em cada base, só a execução mais recente da geral:
as execuções registradas e ativas com a maior data e hora, que formam as partes de uma mesma
execução. As execuções ativas da mesma base e expressão com data e hora anterior MUST NOT entrar
na medição e SHALL aparecer no relato como deixadas de fora, com o motivo "anterior à execução
mais recente". O relato SHALL trazer a data e hora de cada execução lida e deixada de fora.

#### Scenario: Reexecução da executada
- **WHEN** a WoS tem a geral registrada e ativa em 2026-12-03T22:00 e em 2026-12-04T19:52
- **THEN** só a de 2026-12-04T19:52 entra na recuperação, e a de 2026-12-03T22:00 aparece
  deixada de fora como anterior à execução mais recente, com a sua data e hora

#### Scenario: Execução em partes
- **WHEN** a geral da ERIC está registrada em nove partes com a mesma data e hora
- **THEN** as nove partes entram na recuperação, cada uma listada com a data e hora

### Requirement: Relato das execuções lidas
`expressoes contar`, `indicadores medir --fidelidade` e `indicadores medir --recuperacao` SHALL relatar, antes do
resultado, as execuções lidas e as registradas que deixaram de fora, cada uma com a
expressão e o motivo.

#### Scenario: Execuções deixadas de fora
- **WHEN** a base tem a geral e duas complementares registradas e se executa `expressoes contar`
- **THEN** o relato lista a geral como lida, e as complementares como deixadas de fora, com o
  motivo "execução direta de complementar"

## REMOVED Requirements

### Requirement: Prova da composição pelas relações do protocolo
**Reason**: Os papéis deduzidos da composição dão lugar à classe declarada.
**Migration**: "Prova da composição pela contenção na geral".

### Requirement: Expressões deriváveis vêm dos papéis
**Reason**: As deriváveis passam a ser as complementares declaradas.
**Migration**: "Deriváveis são as complementares".

### Requirement: Recuperação das sementes relatada sobre o conjunto
**Reason**: Sai a recuperação informativa da expressão de controle.
**Migration**: "Recuperação das sementes relatada sobre a geral".

### Requirement: Corpus da derivação é a executada
**Reason**: Não há execução de controle; o corpus é a geral.
**Migration**: "Corpus da derivação é só a geral".

### Requirement: Autoteste prova o casamento e o corpus
**Reason**: O caso do registro só da expressão de controle deixa de existir.
**Migration**: "Autoteste prova o casamento e o corpus da geral".

### Requirement: Recorte local na leitura das exportações
**Reason**: O cenário da perda passa a ser o da restrição.
**Migration**: "Recorte local nas exportações registradas".

### Requirement: Fidelidade por base
**Reason**: Os cenários fixavam identificadores de expressão.
**Migration**: "Fidelidade por base e por complementar".
