## MODIFIED Requirements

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

### Requirement: Arquivos de entrada e de saída lidos da configuração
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

#### Scenario: Chave antiga do arquivo de conferência
- **WHEN** o `config.toml` traz a chave `[dados] sementes`
- **THEN** a configuração reprova, nomeando a chave, como as demais chaves fora do esquema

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

### Requirement: Recuperação da semente pelo DOI
`indicadores medir --recuperacao` SHALL contar como recuperada a semente cujo DOI, comparado em caixa baixa
e sem prefixo de URL, aparece num registro da exportação da executada, e SHALL relatar se a
semente foi recuperada pelo título, pelo DOI ou pelos dois.

#### Scenario: Título divergente, mesmo DOI
- **WHEN** o título do registro exportado difere do título do item do Zotero e o DOI é o
  mesmo
- **THEN** a semente conta como recuperada, e o relato diz que foi pelo DOI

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
