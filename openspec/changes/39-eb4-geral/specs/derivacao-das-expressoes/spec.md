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

### Requirement: Fidelidade lê a geral e a complementar e relata a defasagem
`indicadores medir --fidelidade` SHALL ler as execuções da geral que formam o conjunto derivado e,
sem ARQUIVO, as da execução direta da complementar, e MUST NOT se interromper quando alguma
estiver defasada, conforme "Defasagem registrada sem interrupção" de `vigencia-das-execucoes`.
Defasada é a execução com texto registrado diferente do texto vigente da expressão na fonte da
base, ou sem texto registrado. O comando SHALL prosseguir, medir com o que há, gravar as
divergências e relatar cada elo defasado — base, expressão, execução e motivo — saindo com OK.

#### Scenario: Geral defasada
- **WHEN** a geral da WoS está registrada com o texto de antes da mudança das STRs e se
  executa `indicadores medir --fidelidade --base wos --expressao <complementar>`
- **THEN** o comando mede sobre a execução disponível, nomeia no relato a geral da WoS e o
  motivo, grava a saída de `[saidas] fidelidade` da WoS e sai com OK

#### Scenario: Execução direta defasada
- **WHEN** a geral da WoS está vigente, a complementar registrada não, e não se dá arquivo
- **THEN** o comando mede, nomeia no relato a complementar da WoS como defasada e sai com OK

#### Scenario: Arquivo explícito
- **WHEN** se dá ARQUIVO e a geral da base está vigente
- **THEN** o arquivo é lido como execução direta sem conferência de texto, e a fidelidade é
  medida como antes da mudança

#### Scenario: Arquivo explícito com a geral defasada
- **WHEN** se dá ARQUIVO e a geral da base está defasada
- **THEN** o comando mede com o arquivo, nomeia a geral como defasada no relato e prossegue

### Requirement: Autoteste prova que a fidelidade prossegue com a defasagem
O autoteste SHALL provar, com exportações sintéticas, que `indicadores medir --fidelidade` com a
geral defasada, com a execução direta defasada e com ARQUIVO sobre a geral defasada prossegue, mede,
grava as divergências, relata o elo defasado e sai sem interrupção, e que com as execuções
vigentes mede sem relato de defasagem; cada caso MUST falhar se o comando passar a interromper.

#### Scenario: Interrupção reintroduzida
- **WHEN** o comando volta a recusar a execução defasada
- **THEN** o caso da geral com texto diferente do vigente falha, porque o comando não grava o
  arquivo de divergências nem relata o elo

#### Scenario: Relato do elo omitido
- **WHEN** o comando mede sobre a execução defasada sem nomear o elo no relato
- **THEN** o caso falha, porque o relato não traz a execução nem o motivo

### Requirement: Exclusão no casamento local da derivação
Com a STR de exclusão presente, a avaliação local de toda expressão (derivação, fidelidade, calibração, análise da
sensibilidade e simulação da geral) SHALL negar o registro que casa algum termo do
grupo de exclusão da base. O casamento do grupo de exclusão SHALL seguir as regras do casamento
das facetas (requisitos "Casamento local pelos termos da base" e "Casamento local respeita a
fronteira entre trechos"), nos campos da negação declarada. O relato da recuperação das
sementes SHALL apontar, como indício, a semente não recuperada cujo título, resumo ou
palavras-chave casam termo da STRX, com o termo casado.

#### Scenario: Complementar derivada com exclusão
- **WHEN** um registro da exportação da geral casa as facetas de uma complementar e traz `child rearing` no
  resumo, e a STRX contém `"child rearing"`
- **THEN** o registro não entra nessa complementar derivada localmente

#### Scenario: Semente negada pela exclusão
- **WHEN** a semente SE3 não está na exportação da geral, e o seu título traz `child rearing`,
  termo da STRX
- **THEN** a recuperação das sementes relata SE3 como indício de perda pela exclusão, com o
  termo casado, sem alterar a contagem

#### Scenario: Sem termo excluído
- **WHEN** não há STRX
- **THEN** o casamento local e a recuperação das sementes dão o mesmo resultado de antes desta
  capacidade

### Requirement: Recuperação das sementes na execução mais recente da geral
`indicadores medir --recuperacao` SHALL ler, em cada base, só a execução mais recente da geral:
as execuções registradas e ativas com a maior data e hora, que formam as partes de uma mesma
execução. As execuções ativas da mesma base e expressão com data e hora anterior MUST NOT entrar
na medição e SHALL aparecer no relato como deixadas de fora, com o motivo "anterior à execução
mais recente". O relato SHALL trazer a data e hora de cada execução lida e deixada de fora.

#### Scenario: Reexecução da geral
- **WHEN** a WoS tem a geral registrada e ativa em 2026-12-03T22:00 e em 2026-12-04T19:52
- **THEN** só a de 2026-12-04T19:52 entra na recuperação, e a de 2026-12-03T22:00 aparece
  deixada de fora como anterior à execução mais recente, com a sua data e hora

#### Scenario: Execução em partes
- **WHEN** a geral da ERIC está registrada em nove partes com a mesma data e hora
- **THEN** as nove partes entram na recuperação, cada uma listada com a data e hora

## MODIFIED Requirements

### Requirement: Relato das execuções lidas
`expressoes contar`, `indicadores medir --fidelidade` e `indicadores medir --recuperacao` SHALL relatar, antes do
resultado, as execuções lidas e as registradas que deixaram de fora, cada uma com a
expressão e o motivo.

#### Scenario: Execuções deixadas de fora
- **WHEN** a base tem a geral e duas complementares registradas e se executa `expressoes contar`
- **THEN** o relato lista a geral como lida, e as complementares como deixadas de fora, com o
  motivo "execução direta de complementar"

### Requirement: Retorno declarado obrigatório no registro de execução
`buscas importar` SHALL exigir `--retorno` na validação de argumentos. Sem ele, o
subcomando MUST sair com USO antes de ler qualquer arquivo, e nada é registrado. A ajuda
(`-h`) SHALL apresentar `--retorno` como obrigatório.

#### Scenario: Sem retorno
- **WHEN** `buscas importar --base wos --expressao <id da geral> --arquivo exportacao.txt` é executado sem `--retorno`
- **THEN** o subcomando sai com USO, nomeia `--retorno` como argumento exigido, e o
  registro das execuções não muda

#### Scenario: Ajuda
- **WHEN** `buscas importar -h` é executado
- **THEN** a sinopse mostra `--retorno RETORNO` fora de colchetes

#### Scenario: Retorno no arquivo novo
- **WHEN** `buscas importar` conclui uma execução com `--retorno 49`
- **THEN** a entrada em `[[execucoes]]` do `execucoes.toml` da base traz `retorno` igual a 49

### Requirement: Leitura MEDLINE da exportação do ERIC
O arquivo de exportação com extensão `.nbib` SHALL ser lido no formato MEDLINE: cada linha
traz uma tag de duas a quatro letras, um hífen e o valor; a linha indentada continua o valor
da tag anterior, unida com espaço; o registro começa em `OWN` ou depois de linha em branco, e
o arquivo com quebra CRLF se lê como o com LF. O registro sem título MUST NOT ser contado.
Cada tag SHALL alimentar o campo que os demais leitores alimentam:

| Tag | Campo |
| --- | --- |
| `TI` | título |
| `AB` | resumo |
| `OT` | palavras-chave, um valor por tag |
| `AU` | autores |
| `DP` | ano: o último número de quatro dígitos entre 1900 e 2099 do valor; sem ele, vazio |
| `JT` | veículo |
| `AID` | DOI, sem prefixo de URL; o valor que não é DOI não conta |
| `OID` | identificador da base |
| `LA` | idioma |
| `PT` | tipo documental, na forma canônica |

O tipo documental SHALL ser `JOUR` quando algum `PT` do registro é `Journal Articles`; senão,
o do primeiro `PT` reconhecido: `Speeches/Meeting Papers` e `Collected Works - Proceedings`
como `CPAPER`, `Books` como `BOOK`, `Dissertations/Theses` (com ou sem complemento) como
`THES` e `Reports` (com ou sem complemento) como `RPRT`. Sem `PT` reconhecido, o tipo fica
vazio. `buscas importar` SHALL conferir o retorno declarado contra os registros lidos do
`.nbib` como contra qualquer outra exportação.

#### Scenario: Registro do ERIC
- **WHEN** um `.nbib` com quebra CRLF traz um registro com `TI`, dez `OT`, `DP  - 2023`,
  `AID  - http://dx.doi.org/10.1080/10494820.2022.2039947`, `OID  - EJ1406645`, `PT  - Journal Articles`
  e `PT  - Reports - Research`
- **THEN** o registro sai com o título, dez palavras-chave separadas, ano `2023`, DOI
  `10.1080/10494820.2022.2039947`, identificador `EJ1406645` e tipo `JOUR`

#### Scenario: Relatório sem artigo
- **WHEN** um registro traz só `PT  - Reports - Descriptive`
- **THEN** o tipo é `RPRT`

#### Scenario: Valor continuado
- **WHEN** o `AB` de um registro continua em linha indentada
- **THEN** o resumo é a união das duas linhas, com espaço

#### Scenario: Importação conferida
- **WHEN** `buscas importar --base eric --expressao <id da geral> --arquivo eric_4b.nbib --retorno 62`
  é executado sobre um `.nbib` com 62 registros
- **THEN** a conferência do retorno aprova, como com a mesma exportação em RIS

#### Scenario: Ano depois do número do artigo
- **WHEN** o `DP` de um registro é `e12809 2024`, e o de outro é `Article 1263006 2017`
- **THEN** os anos são `2024` e `2017`

#### Scenario: Data sem ano
- **WHEN** o `DP` de um registro é `0`
- **THEN** o ano fica vazio

### Requirement: Data e hora das execuções da recuperação das sementes
`indicadores medir --recuperacao` SHALL comparar as datas e horas como instantes, tomando o fuso local para a
que não o declara. Execução ativa da geral sem data e hora legível MUST
reprovar com DADOS, nomeando a execução.

#### Scenario: Data e hora com e sem fuso
- **WHEN** uma execução registra a data e hora sem fuso e outra da mesma base e expressão
  com fuso
- **THEN** a comparação usa o fuso local para a que não o declara, e a mais recente é a
  de instante posterior

#### Scenario: Data e hora ilegível
- **WHEN** uma execução ativa da geral não tem data e hora legível
- **THEN** o comando sai com DADOS, nomeando a execução

### Requirement: Casamento local pelos termos da base
O casamento local de cada faceta SHALL usar, por base, os termos da string composta para
a base: as formas de número geradas por regra e por exceção, e o radical truncado onde a
fonte o declara. A esses termos SHALL somar as formas de número de cada um, mesmo quando a
base declara plural `pela lematização`. O casamento MUST NOT acrescentar sufixo de plural
por aproximação. O `*` casa qualquer continuação da palavra.

#### Scenario: Plural irregular gerado para a base
- **WHEN** a STR da faceta traz `"learning activity"`, a string da base traz também
  `"learning activities"` e um registro da geral tem `learning activities` no resumo
- **THEN** o casamento local reconhece a faceta nesse registro

#### Scenario: Base que lematiza
- **WHEN** a base declara plural `pela lematização` em inglês, a string dela não traz
  `"learning activities"` e um registro tem `learning activities` no título
- **THEN** o casamento local reconhece a faceta nesse registro, pela forma de número de
  `learning activity`

#### Scenario: Sem sufixo aproximado
- **WHEN** o termo é `"conceptual model"`, nem a string da base nem as formas de número
  trazem `conceptual modeles`, e um registro traz só `conceptual modeles`
- **THEN** o casamento local não reconhece a faceta nesse registro

#### Scenario: Termos de outra base
- **WHEN** duas bases recebem strings diferentes da mesma faceta
- **THEN** os registros de cada base se casam com os termos da sua própria base

### Requirement: Autoteste prova a fidelidade por base e a fronteira
O autoteste SHALL provar, com registros sintéticos e termos lidos do vocabulário das bases,
que a fidelidade de uma base não conta o registro da geral de outra base, que sem
arquivo ela lê a execução direta registrada, e que um termo partido entre palavras-chave
ou entre título e resumo não é reconhecido.

#### Scenario: Mistura de bases reintroduzida
- **WHEN** o conjunto derivado volta a ler todas as bases
- **THEN** o caso de fidelidade por base falha

#### Scenario: Texto único reintroduzido
- **WHEN** o casamento volta a procurar os termos no texto unido
- **THEN** os casos de fronteira falham

### Requirement: Recuperação da semente pelo DOI
`indicadores medir --recuperacao` SHALL contar como recuperada a semente cujo DOI, comparado em caixa baixa
e sem prefixo de URL, aparece num registro da exportação da geral, e SHALL relatar se a
semente foi recuperada pelo título, pelo DOI ou pelos dois.

#### Scenario: Título divergente, mesmo DOI
- **WHEN** o título do registro exportado difere do título do item do Zotero e o DOI é o
  mesmo
- **THEN** a semente conta como recuperada, e o relato diz que foi pelo DOI

### Requirement: Autoteste prova o recorte local
O autoteste SHALL provar, com exportações sintéticas, que o recorte local retira o registro
fora do intervalo na derivação, na recuperação das sementes, na fidelidade, na sensibilidade, na simulação e
nos indicadores, mantém o registro sem ano e não age em base sem o destino `local`; cada caso
MUST falhar com o recorte local desligado.

#### Scenario: Recorte local desligado
- **WHEN** o recorte local é desligado
- **THEN** o caso da perda da restrição com registro anterior ao intervalo falha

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

### Requirement: Fidelidade recusa execução defasada
**Reason**: A fidelidade não interrompe mais por defasagem: lê, relata e prossegue, como os
demais comandos.
**Migration**: "Fidelidade lê a geral e a complementar e relata a defasagem".

### Requirement: Autoteste prova a recusa da defasagem na fidelidade
**Reason**: O comando não recusa mais a execução defasada; o autoteste prova que prossegue.
**Migration**: "Autoteste prova que a fidelidade prossegue com a defasagem".

### Requirement: Exclusão no casamento local
**Reason**: Um cenário tinha identificador de expressão no título.
**Migration**: "Exclusão no casamento local da derivação".

### Requirement: Recuperação das sementes na execução mais recente
**Reason**: Um cenário nomeava o papel que deixou de existir no título.
**Migration**: "Recuperação das sementes na execução mais recente da geral".
