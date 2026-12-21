# derivacao-das-expressoes Specification

## Purpose

Derivar localmente as expressões não executadas e montar o instrumento de recuperação das
sementes a partir do que o protocolo e a configuração declaram, sem composição, papéis nem
bases fixados no código.

## Requirements

### Requirement: Prova da composição pelas relações do protocolo
A prova da composição da derivação SHALL verificar, sobre todas as combinações de facetas,
as relações lidas do protocolo: a executada é a união das específicas, a expressão de controle contém toda
expressão, e a expressão geral está contida em cada específica. Os identificadores das
expressões MUST NOT ser fixados no código.

#### Scenario: Protocolo atual
- **WHEN** a derivação roda com a composição atual do protocolo
- **THEN** a prova não reporta problema e as expressões derivadas são as que não são
  executada nem expressão de controle

#### Scenario: Executada que não é a união das específicas
- **WHEN** a composição lida tem a executada diferente da união das específicas
- **THEN** a prova reporta a combinação de facetas em que a relação falha

### Requirement: Expressões deriváveis vêm dos papéis
As expressões deriváveis SHALL ser todas as da composição exceto a executada e a expressão de controle
identificadas pelo leitor a partir da composição e das âncoras.

#### Scenario: Papéis lidos
- **WHEN** a composição identifica EB4 como executada e EB5 como expressão de controle
- **THEN** as deriváveis são as demais expressões da composição

### Requirement: Bases vêm do protocolo
As bases usadas na derivação e no instrumento de recuperação das sementes — sigla e identificador `BDn` —
SHALL vir da tabela "Bases de dados" do protocolo, e o procedimento de busca, da sigla; o código MUST NOT
fixar lista nem mapa de bases. A base é escolhida na linha de comando pela sigla ou pelo
identificador.

#### Scenario: Sigla de uma base
- **WHEN** a tabela declara `BD3` com sigla `eric`
- **THEN** a derivação e o instrumento de recuperação das sementes usam `eric` para a base, e
  `--base eric` e `--base BD3` selecionam a mesma base

#### Scenario: Base desconhecida na linha de comando
- **WHEN** se pede uma base que não é sigla nem identificador da tabela
- **THEN** o script termina com erro que lista as siglas e os identificadores lidos

### Requirement: Facetas do instrumento de recuperação das sementes vêm do protocolo
As facetas usadas por `termos ensaiar` SHALL vir das facetas lidas do protocolo, na ordem
declarada, e as âncoras SHALL vir da marca de âncora dessas facetas; o código MUST NOT
fixar a lista de facetas nem a de âncoras.

#### Scenario: Facetas lidas
- **WHEN** o protocolo declara FCT1 a FCT4
- **THEN** o instrumento usa FCT1 a FCT4, nessa ordem

#### Scenario: Âncoras lidas
- **WHEN** o protocolo marca FCT1 e FCT2 como âncoras
- **THEN** a cobertura lexical usa FCT1 e FCT1 AND FCT2, sem lista fixa no código

### Requirement: Casamento por prefixo é indício

`indicadores medir --recuperacao` SHALL imprimir o casamento por prefixo de título como indício e MUST NOT
contá-lo no numerador da recuperação das sementes. A semente só conta como recuperada por casamento exato
de título ou pelo DOI.

#### Scenario: Prefixo não entra no numerador
- **WHEN** uma semente só casa com um registro por prefixo de título
- **THEN** o relato a marca como indício e não a conta como recuperada

#### Scenario: Prefixo confirmado pelo DOI
- **WHEN** uma semente casa com um registro por prefixo de título e o DOI do registro é o da
  semente
- **THEN** a semente conta como recuperada, pelo DOI

### Requirement: Recuperação das sementes relatada sobre o conjunto
A recuperação das sementes SHALL relatar a recuperação do conjunto-semente com um único numerador e
denominador e SHALL compará-la ao limiar de recuperação das sementes, identificando-a como a que decide a
passagem. `indicadores medir --recuperacao` SHALL relatar também, à parte, a recuperação do conjunto-semente na expressão de controle,
com o mesmo casamento, numerador e denominador, identificada como informativa; ela MUST NOT decidir a
passagem nem alterar o código de saída.

#### Scenario: Relato único
- **WHEN** há 10 sementes, das quais 8 recuperadas
- **THEN** o relato mostra 8/10, comparado ao limiar, como a recuperação das sementes que decide a
  passagem

#### Scenario: Abaixo do limiar
- **WHEN** a recuperação do conjunto fica abaixo do limiar
- **THEN** o relato declara a recuperação das sementes abaixo do limiar

#### Scenario: Recuperação informativa da expressão de controle
- **WHEN** há 10 sementes, 8 recuperadas na executada e 9 na expressão de controle
- **THEN** o relato mostra 8/10 como a que decide a passagem e 9/10 como recuperação
  informativa da expressão de controle, e o código de saída é o mesmo que sem a expressão de controle

#### Scenario: Expressão de controle sem execução registrada
- **WHEN** nenhuma execução da expressão de controle está registrada
- **THEN** o relato declara a recuperação da expressão de controle não medida, sem número, e a da executada é
  relatada e decide a passagem como antes

### Requirement: Recuperação das sementes na execução mais recente
`indicadores medir --recuperacao` SHALL ler, em cada base e para cada expressão (executada e expressão de controle), só a
execução mais recente: as execuções registradas e ativas com a maior data e hora, que formam
as partes de uma mesma execução. As execuções ativas da mesma base e expressão com data e
hora anterior MUST NOT entrar na medição e SHALL aparecer no relato como deixadas de fora,
com o motivo "anterior à execução mais recente". O relato SHALL trazer a data e hora
de cada execução lida e deixada de fora.

#### Scenario: Reexecução da executada
- **WHEN** a WoS tem a EB4 registrada e ativa em 2026-12-03T22:00 e em 2026-12-04T19:52
- **THEN** só a de 2026-12-04T19:52 entra na recuperação, e a de 2026-12-03T22:00 aparece
  deixada de fora como anterior à execução mais recente, com a sua data e hora

#### Scenario: Execução em partes
- **WHEN** a EB5 da ERIC está registrada em nove partes com a mesma data e hora
- **THEN** as nove partes entram na recuperação da expressão de controle, cada uma listada com a data e hora

### Requirement: Data e hora das execuções da recuperação das sementes
`indicadores medir --recuperacao` SHALL comparar as datas e horas como instantes, tomando o fuso local para a
que não o declara. Execução ativa da executada ou da expressão de controle sem data e hora legível MUST
reprovar com DADOS, nomeando a execução.

#### Scenario: Data e hora com e sem fuso
- **WHEN** uma execução registra a data e hora sem fuso e outra da mesma base e expressão
  com fuso
- **THEN** a comparação usa o fuso local para a que não o declara, e a mais recente é a
  de instante posterior

#### Scenario: Data e hora ilegível
- **WHEN** uma execução ativa da executada ou da expressão de controle não tem data e hora legível
- **THEN** o comando sai com DADOS, nomeando a execução

### Requirement: Uma ação por saída da derivação
A derivação SHALL ter três ações, cada uma gravando só a sua saída em `[saidas]`:
`expressoes contar` grava as contagens (`contagens_busca.csv`), `corpus derivar` grava os
registros (`registros.csv`) e `corpus filtrar` grava a ordem de leitura da 1ª filtragem
(`ordem_filtragem.csv`, em `[saidas] ordem_filtragem`). O conteúdo de cada arquivo MUST ser
idêntico ao que a ação gravava antes da renomeação, sobre as mesmas exportações, e a saída de
cada ação MUST nomear o arquivo gravado.

#### Scenario: Contagens
- **WHEN** se executa `expressoes contar`
- **THEN** só `contagens_busca.csv` é gravado, e `registros.csv` e `ordem_filtragem.csv` não
  são tocados

#### Scenario: Registros
- **WHEN** se executa `corpus derivar`
- **THEN** só `registros.csv` é gravado, com a marca `duplicata_de` da primeira passagem

#### Scenario: Ordem de triagem
- **WHEN** se executa `corpus filtrar`
- **THEN** só `ordem_filtragem.csv` é gravado

#### Scenario: Conteúdo preservado
- **WHEN** as três ações rodam sobre as mesmas exportações sintéticas de antes da renomeação
- **THEN** cada arquivo é idêntico byte a byte ao correspondente anterior

#### Scenario: Autoteste das três ações
- **WHEN** o autoteste roda cada ação sobre exportações sintéticas
- **THEN** cada uma grava só o seu arquivo, e o conteúdo coincide com o esperado; se uma
  ação gravar arquivo de outra, o caso falha

### Requirement: Retorno declarado obrigatório no registro de execução
`buscas importar` SHALL exigir `--retorno` na validação de argumentos. Sem ele, o
subcomando MUST sair com USO antes de ler qualquer arquivo, e nada é registrado. A ajuda
(`-h`) SHALL apresentar `--retorno` como obrigatório.

#### Scenario: Sem retorno
- **WHEN** `buscas importar --base wos --expressao EB4 --arquivo exportacao.txt` é executado sem `--retorno`
- **THEN** o subcomando sai com USO, nomeia `--retorno` como argumento exigido, e o
  registro das execuções não muda

#### Scenario: Ajuda
- **WHEN** `buscas importar -h` é executado
- **THEN** a sinopse mostra `--retorno RETORNO` fora de colchetes

#### Scenario: Retorno no arquivo novo
- **WHEN** `buscas importar` conclui uma execução com `--retorno 49`
- **THEN** a entrada em `[[execucoes]]` do `execucoes.toml` da base traz `retorno` igual a 49

### Requirement: Registro de execução ausente remete à primeira execução registrada
Quando nenhuma base tem `execucoes.toml`, `projeto mostrar --pendencias` SHALL relatar a ausência e orientar o
registro da primeira execução com `buscas importar`. A orientação MUST NOT mandar
reconstituir o registro a partir dos procedimentos de busca ou da memória.

#### Scenario: Registro ausente
- **WHEN** `projeto mostrar --pendencias` é executado sem `execucoes.toml` nas pastas das bases
- **THEN** a linha da ausência nomeia `buscas importar` e não contém "reconstitua"

### Requirement: Casamento local pelos termos da base
O casamento local de cada faceta SHALL usar, por base, os termos da string composta para
a base: as formas de número geradas por regra e por exceção, e o radical truncado onde a
fonte o declara. A esses termos SHALL somar as formas de número de cada um, mesmo quando a
base declara plural `pela lematização`. O casamento MUST NOT acrescentar sufixo de plural
por aproximação. O `*` casa qualquer continuação da palavra.

#### Scenario: Plural irregular gerado para a base
- **WHEN** a STR da faceta traz `"learning activity"`, a string da base traz também
  `"learning activities"` e um registro da executada tem `learning activities` no resumo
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

### Requirement: Corpus da derivação é a executada
`expressoes contar`, o conjunto derivado de `indicadores medir --fidelidade` e `indicadores medir --recuperacao` SHALL
ler só as execuções registradas da expressão executada. As execuções da expressão de controle e das
expressões de conferência MUST NOT entrar nos registros, nas contagens, na ordem de
triagem nem na recuperação das sementes que decide a passagem. `indicadores medir --recuperacao` SHALL
ler, à parte, as execuções da expressão de controle para a recuperação informativa da expressão de controle.
`indicadores medir --sensibilidade` SHALL continuar lendo a executada e a expressão de controle.

#### Scenario: Registro só da expressão de controle
- **WHEN** a base tem EB4 e EB5 registradas, e um registro está só na exportação da EB5
- **THEN** esse registro não aparece em `registros.csv` nem em `ordem_filtragem.csv`, e a
  contagem da executada em `contagens_busca.csv` é igual ao número de registros únicos da
  EB4

#### Scenario: Semente só na expressão de controle
- **WHEN** uma semente aparece só na exportação da EB5
- **THEN** `indicadores medir --recuperacao` não a conta como recuperada na recuperação da executada, que
  decide a passagem, e a conta como recuperada na recuperação informativa da expressão de controle

#### Scenario: Execução direta da expressão de conferência
- **WHEN** a EB2 está registrada com exportação própria
- **THEN** `expressoes contar` não lê essa exportação, e as contagens brutas não a somam;
  `indicadores medir --fidelidade --base <base> --expressao EB2 --arquivo <arquivo>` lê o arquivo como execução direta e compara
  com o conjunto derivado da EB4 da mesma base

#### Scenario: Sensibilidade inalterada
- **WHEN** a base tem EB4 e EB5 registradas
- **THEN** `indicadores medir --sensibilidade` mede a perda da EB5 para a EB4 como antes

### Requirement: Relato das execuções lidas
`expressoes contar`, `indicadores medir --fidelidade` e `indicadores medir --recuperacao` SHALL relatar, antes do
resultado, as execuções lidas e as registradas que deixaram de fora, cada uma com a
expressão e o motivo.

#### Scenario: Execuções deixadas de fora
- **WHEN** a base tem EB2, EB3, EB4 e EB5 registradas e se executa `expressoes contar`
- **THEN** o relato lista a EB4 como lida, e a EB2, a EB3 e a EB5 como deixadas de fora,
  a EB5 como expressão de controle e as outras como execução direta de conferência

### Requirement: Autoteste prova o casamento e o corpus
O autoteste SHALL provar, com registros sintéticos e termos lidos da composição, que o
casamento local reconhece um plural que o sufixo `s`/`es` não alcança, e que um registro só
da expressão de controle fica fora das contagens, da ordem de triagem e da recuperação das sementes.

#### Scenario: Volta do sufixo aproximado
- **WHEN** o casamento local volta a usar os termos do protocolo com sufixo `s`/`es`
- **THEN** o autoteste falha no caso do plural irregular

#### Scenario: Expressão de controle de volta ao corpus
- **WHEN** a derivação volta a ler todas as execuções registradas
- **THEN** o autoteste falha no caso do registro só da expressão de controle

### Requirement: Fidelidade por base
`indicadores medir --fidelidade` SHALL receber a base e SHALL derivar o conjunto só das exportações
da executada dessa base, com o vocabulário dela. A execução direta SHALL ser o arquivo
dado ou, sem ele, as exportações registradas da expressão na base. Base sem a executada
registrada, ou sem execução direta registrada quando não se dá arquivo, MUST sair com
DADOS e nomear o registro que falta. A executada e a expressão de controle MUST ser recusadas com USO.

#### Scenario: Corpus de outra base
- **WHEN** a WoS e a Scopus têm a EB4 registrada, e um registro só da EB4 da Scopus
  satisfaz a EB2
- **THEN** `indicadores medir --fidelidade --base wos --expressao EB2` não o conta no conjunto derivado

#### Scenario: Execução direta registrada
- **WHEN** a EB2 da WoS está registrada e se executa `indicadores medir --fidelidade --base wos --expressao EB2`
- **THEN** a execução direta são as exportações registradas da EB2 na WoS

#### Scenario: Sem execução direta
- **WHEN** a base não tem a EB2 registrada e não se dá arquivo
- **THEN** o subcomando sai com DADOS e mostra o `buscas importar` que falta

### Requirement: Casamento local respeita a fronteira entre trechos
O casamento local SHALL procurar cada termo no título, no resumo e em cada palavra-chave,
separadamente. Um termo MUST NOT casar juntando o fim de um trecho com o começo de outro.
O separador entre valores de um campo SHALL ser o mesmo que os leitores das exportações
usam ao unir esses valores.

#### Scenario: Duas palavras-chave
- **WHEN** um registro tem as palavras-chave `learning` e `context awareness`, e nenhum
  outro trecho traz `learning context`
- **THEN** o casamento local não reconhece o termo `learning context`

#### Scenario: Título e resumo
- **WHEN** o título termina com a primeira palavra de um termo e o resumo começa com a
  segunda
- **THEN** o casamento local não reconhece o termo

#### Scenario: Termo inteiro numa palavra-chave
- **WHEN** uma das palavras-chave é o termo inteiro
- **THEN** o casamento local reconhece a faceta

### Requirement: Autoteste prova a fidelidade por base e a fronteira
O autoteste SHALL provar, com registros sintéticos e termos lidos do vocabulário das bases,
que a fidelidade de uma base não conta o registro da executada de outra base, que sem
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
e sem prefixo de URL, aparece num registro da exportação da executada, e SHALL relatar se a
semente foi recuperada pelo título, pelo DOI ou pelos dois.

#### Scenario: Título divergente, mesmo DOI
- **WHEN** o título do registro exportado difere do título do item do Zotero e o DOI é o
  mesmo
- **THEN** a semente conta como recuperada, e o relato diz que foi pelo DOI

### Requirement: Leitura RIS do original e da reexportação do Zotero
O leitor de RIS SHALL ler pelos mesmos campos a exportação original da base e a reexportação
do Zotero. O BOM inicial MUST NOT esconder a primeira tag. `A1` SHALL contar como autor, e
`C3` como fonte. Só o primeiro `DO` de um registro SHALL valer. O tipo SHALL sair na forma
canônica, com `CONF` igual a `CPAPER` e o rótulo de capítulo da Scopus igual a `CHAP`.

#### Scenario: Arquivo com BOM
- **WHEN** a exportação começa com o BOM UTF-8 seguido de `TY  - JOUR`
- **THEN** o tipo do primeiro registro é `JOUR`

#### Scenario: Título dos anais reexportado pelo Zotero
- **WHEN** a reexportação traz `TY  - CONF` e `C3  - Anais`
- **THEN** a fonte do registro é `Anais` e o tipo é `CPAPER`

#### Scenario: Dois DOIs no registro
- **WHEN** um registro traz `DO  - 10.1/a.ch1` e `DO  - 10.1/a`
- **THEN** o DOI é `10.1/a.ch1`, e a chave de deduplicação é `doi:10.1/a.ch1`

### Requirement: Fidelidade recusa execução defasada
`indicadores medir --fidelidade` MUST recusar com REPROVADO, antes de gravar as divergências, quando
alguma execução lida está defasada: as da executada que formam o conjunto derivado e, sem
ARQUIVO, as da execução direta. Defasada é a execução com texto registrado diferente do
texto vigente da expressão na fonte da base, ou sem texto registrado. A recusa SHALL nomear
base, expressão, execução e motivo.

#### Scenario: Executada defasada
- **WHEN** a EB4 da WoS está registrada com o texto de antes da mudança das STRs e se
  executa `indicadores medir --fidelidade --base wos --expressao EB2`
- **THEN** o comando sai com REPROVADO, nomeia a EB4 da WoS e o motivo, e não imprime a
  divergência nem grava a saída de `[saidas] fidelidade` da WoS e da EB2

#### Scenario: Execução direta defasada
- **WHEN** a EB4 da WoS está vigente, a EB2 registrada não, e não se dá arquivo
- **THEN** o comando sai com REPROVADO, nomeando a EB2 da WoS

#### Scenario: Arquivo explícito
- **WHEN** se dá ARQUIVO e a EB4 da base está vigente
- **THEN** o arquivo é lido como execução direta sem conferência de texto, e a fidelidade é
  medida como antes da mudança

#### Scenario: Arquivo explícito com a executada defasada
- **WHEN** se dá ARQUIVO e a EB4 da base está defasada
- **THEN** o comando sai com REPROVADO, nomeando a EB4

### Requirement: Autoteste prova a recusa da defasagem na fidelidade
O autoteste SHALL provar, com exportações sintéticas, que `indicadores medir --fidelidade` recusa a
executada defasada e a execução direta defasada sem gravar, e aceita as vigentes; cada caso
MUST falhar com a guarda desligada.

#### Scenario: Guarda desligada
- **WHEN** a guarda da defasagem é desligada
- **THEN** o caso da executada com texto diferente do vigente falha, porque o comando grava o
  arquivo de divergências

### Requirement: Recorte local na leitura das exportações
Na base que declara o recorte temporal com `destino = "local"`, toda leitura das exportações
registradas da base SHALL retirar os registros com ano fora do intervalo do protocolo antes do
uso, em `expressoes contar`, `indicadores medir --recuperacao`, `indicadores diagnosticar --recuperacao`,
`indicadores medir --fidelidade`, `indicadores medir --sensibilidade`, `indicadores diagnosticar --sensibilidade`,
`indicadores simular --sensibilidade` e `indicadores gerar`.
Registro sem ano legível MUST ser mantido e marcado, como na regra geral. Nas demais bases, a
leitura não muda.

#### Scenario: Perda da expressão de controle sem registros antigos
- **WHEN** a EB5 da ERIC exportada sem filtro de data traz registros de 2005 que a EB4 não
  traz
- **THEN** `indicadores medir --sensibilidade --base eric` não os conta na perda nem os põe na amostra

#### Scenario: Aderência com recorte local
- **WHEN** uma semente esperada na ERIC está na exportação da EB4 com ano 2019
- **THEN** `indicadores medir --recuperacao` a conta como recuperada, e registro de 2010 da mesma exportação
  não entra no corpus da derivação

#### Scenario: Ano ilegível
- **WHEN** um registro da exportação da ERIC não tem ano legível
- **THEN** ele é mantido e marcado `ano ausente`, como nas demais bases

#### Scenario: Base com filtro na busca
- **WHEN** a WoS declara CE1 com `destino = "consulta"`
- **THEN** a leitura das exportações da WoS não retira registro, e registro fora do intervalo
  segue relatado pela conferência do recorte

### Requirement: Recorte local relatado à parte da conferência
`expressoes contar` SHALL relatar, por base, os registros retirados pelo recorte local, separados
da linha de conferência do recorte, que nas bases com filtro na busca continua esperando zero
e pedindo investigação quando não é zero.

#### Scenario: ERIC com recorte local e WoS com filtro
- **WHEN** a exportação da ERIC traz registros anteriores a 2017 e a da WoS não
- **THEN** o relato da derivação mostra os retirados da ERIC como recorte local, e a linha de
  conferência do recorte mostra zero, sem pedido de investigação

#### Scenario: Divergência numa base com filtro
- **WHEN** a exportação da WoS traz um registro de 2015
- **THEN** a linha de conferência do recorte o mostra e pede investigação, como antes

### Requirement: Autoteste prova o recorte local
O autoteste SHALL provar, com exportações sintéticas, que o recorte local retira o registro
fora do intervalo na derivação, na recuperação das sementes, na fidelidade, na sensibilidade, na simulação e
nos indicadores, mantém o registro sem ano e não age em base sem o destino `local`; cada caso
MUST falhar com o recorte local desligado.

#### Scenario: Recorte local desligado
- **WHEN** o recorte local é desligado
- **THEN** o caso da perda da expressão de controle com registro anterior ao intervalo falha

### Requirement: Arquivos de entrada e de saída da derivação lidos da configuração
A derivação, a recuperação das sementes, a fidelidade, a sensibilidade e o instrumento de recuperação das sementes
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`execucoes.toml` nas pastas de `[execucao] buscas`), o cache das
exportações (`[temporarios] execucoes`), o arquivo de sementes (`[protocolo] sementes`), o
instantâneo da coleção do Zotero (`[temporarios] zotero`, lido só com `--copia`), as saídas
regeneráveis na pasta de `[saidas]`, dentro de `[temporarios] pasta`, e o arquivo de
sensibilidade (`[execucao] sensibilidade`). Sem `--copia`, as sementes SHALL ser lidas do
Zotero vivo pela via de `[zotero] acesso`, e não do arquivo de `[temporarios] zotero`.

#### Scenario: Registro em outro caminho
- **WHEN** `[execucao] buscas` aponta outra pasta das bases
- **THEN** `buscas importar`, `buscas obter`, `corpus deduplicar`, `expressoes contar`,
  `corpus derivar`, `corpus filtrar` e `buscas validar` leem e gravam o `execucoes.toml`
  dessa pasta, e as mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[temporarios] execucoes` aponta outra pasta
- **THEN** `buscas importar` e `buscas obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[protocolo] sementes` aponta outro arquivo
- **THEN** `termos ensaiar` e `indicadores medir --recuperacao` leem as sementes desse arquivo

#### Scenario: Chave fora do esquema de [dados]
- **WHEN** o `config.toml` traz, em `[dados]`, chave que o esquema não declara
- **THEN** a configuração reprova, nomeando a chave como desconhecida, como as demais chaves
  fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo
- **THEN** `termos ensaiar`, `indicadores medir --recuperacao` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `expressoes contar`, `corpus derivar` e `corpus filtrar` rodam com a
  configuração do projeto
- **THEN** `contagens_busca.csv`, `registros.csv` e `ordem_filtragem.csv` são gravados na
  pasta de `[saidas]`, e nenhum deles se grava em pasta versionada

#### Scenario: Instantâneo em outro caminho
- **WHEN** `[temporarios] zotero` aponta outro arquivo e se executa uma análise com `--copia`
- **THEN** as sementes são lidas desse arquivo, sem acesso ao Zotero

### Requirement: Exclusão no casamento local
Com a STR de exclusão presente, a avaliação local de toda expressão (derivação, fidelidade, calibração, análise da
sensibilidade e simulação da executada) SHALL negar o registro que casa algum termo do
grupo de exclusão da base. O casamento do grupo de exclusão SHALL seguir as regras do casamento
das facetas (requisitos "Casamento local pelos termos da base" e "Casamento local respeita a
fronteira entre trechos"), nos campos da negação declarada. O relato da recuperação das
sementes SHALL apontar, como indício, a semente não recuperada cujo título, resumo ou
palavras-chave casam termo da STRX, com o termo casado.

#### Scenario: EB1 derivada com exclusão
- **WHEN** um registro da exportação da EB4 casa as quatro facetas e traz `child rearing` no
  resumo, e a STRX contém `"child rearing"`
- **THEN** o registro não entra na EB1 derivada localmente

#### Scenario: Semente negada pela exclusão
- **WHEN** a semente SE3 não está na exportação da EB4, e o seu título traz `child rearing`,
  termo da STRX
- **THEN** a recuperação das sementes relata SE3 como indício de perda pela exclusão, com o
  termo casado, sem alterar a contagem

#### Scenario: Sem termo excluído
- **WHEN** não há STRX
- **THEN** o casamento local e a recuperação das sementes dão o mesmo resultado de antes desta
  capacidade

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
- **WHEN** `buscas importar --base eric --expressao EB4 --arquivo eric_4b.nbib --retorno 62`
  é executado sobre um `.nbib` com 62 registros
- **THEN** a conferência do retorno aprova, como com a mesma exportação em RIS

#### Scenario: Ano depois do número do artigo
- **WHEN** o `DP` de um registro é `e12809 2024`, e o de outro é `Article 1263006 2017`
- **THEN** os anos são `2024` e `2017`

#### Scenario: Data sem ano
- **WHEN** o `DP` de um registro é `0`
- **THEN** o ano fica vazio
