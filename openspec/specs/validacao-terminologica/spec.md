# validacao-terminologica Specification

## Purpose

Determinar contra que instrumentos de controle terminológico cada termo é validado a partir
da seção que o protocolo dedica aos instrumentos, e registrar como pendência o que não puder
ser consultado automaticamente.

## Requirements

### Requirement: Instrumentos por faceta, lidos da seção do protocolo
Os instrumentos de validação SHALL ser lidos da tabela da seção "Instrumentos para controle
terminológico" do protocolo, com as colunas `Sigla | Instrumento | Modo | Caminho | Idiomas
| FCTs`, uma linha por instrumento. As facetas de cada instrumento são as da coluna `FCTs`,
separadas por vírgula. O código MUST NOT fixar instrumento por idioma nem por faceta.

#### Scenario: Faceta com vários instrumentos
- **WHEN** a tabela declara FCT2 nas linhas de `unesco`, `eric` e `brased`
- **THEN** os termos de FCT2 são planejados para esses três instrumentos

#### Scenario: Instrumento retirado do protocolo
- **WHEN** uma faceta deixa de constar da coluna `FCTs` de um instrumento
- **THEN** nenhum termo dessa faceta é planejado para validação nele

#### Scenario: Seção ausente ou faceta sem linha
- **WHEN** a seção não existe ou uma faceta do quadro não consta da coluna `FCTs` de nenhum
  instrumento
- **THEN** a conferência reprova, nomeando a faceta, e nenhum instrumento padrão é presumido

#### Scenario: Faceta inexistente na coluna FCTs
- **WHEN** a coluna `FCTs` traz `FCT4s` ou outra grafia que não é faceta do protocolo
- **THEN** a leitura reprova, nomeando o instrumento e o valor

### Requirement: Instrumento sem cliente automatizado é pendência
Instrumento declarado `Manual` SHALL ter a pendência de validação manual derivada do
protocolo e mostrada na listagem enquanto o termo não tiver parecer do ReT. Ela MUST NOT ser registrada como termo não encontrado.
Instrumento `Automático` MUST NOT gerar pendência manual. O pesquisador MAY preencher à mão,
na tabela do termo, os campos do script com o resultado da consulta manual.

#### Scenario: Instrumento manual
- **WHEN** a tabela declara um instrumento `Manual`
- **THEN** a listagem mostra a pendência de validação manual para cada termo sem parecer das
  facetas dele, nos idiomas do instrumento, e o `--gravar` não o consulta

#### Scenario: Instrumento automático
- **WHEN** a tabela declara um instrumento `Automático`
- **THEN** nenhum termo fica pendente de validação manual por causa dele

### Requirement: Autoteste do planejamento da validação
O autoteste SHALL verificar, sobre o protocolo e cópias alteradas em memória, o
planejamento dos termos por instrumento: todos os instrumentos da faceta, nenhum
instrumento retirado da linha, só os idiomas que o instrumento cobre e o modo manual. O
caso do modo manual MUST ser provado sobre cópia alterada, sem depender de o protocolo
vigente declarar instrumento `Manual`.

#### Scenario: Instrumento retirado da linha
- **WHEN** o autoteste retira um instrumento da linha de uma faceta numa cópia do protocolo
- **THEN** nenhum termo dessa faceta é planejado para ele; o contrário faz o autoteste falhar

#### Scenario: Filtro por idioma
- **WHEN** o autoteste planeja um termo num idioma que um instrumento da faceta não cobre
- **THEN** esse instrumento não é planejado para o termo

#### Scenario: Instrumento manual
- **WHEN** a faceta declara instrumento de modo `manual`
- **THEN** o planejamento o marca como manual, e a linha nasce pendente de validação manual

#### Scenario: Protocolo só com instrumentos automáticos
- **WHEN** o protocolo vigente declara todos os instrumentos `Automático`
- **THEN** o caso do modo manual é verificado sobre uma cópia em que um deles passa a `Manual`, e o autoteste não falha por falta de instrumento manual no protocolo

### Requirement: Propriedades do instrumento lidas do protocolo
Sigla, modo, caminho e idiomas de cada instrumento SHALL ser lidos da sua linha na tabela. A
sigla MUST ser única e é o valor gravado entre parênteses em cada item de `termos_recomendados`. Os idiomas MUST
estar entre os idiomas do quadro terminológico. Campo vazio reprova.

#### Scenario: Termo fora dos idiomas do instrumento
- **WHEN** a linha de `tbci` declara só `pt`
- **THEN** só os termos em português das facetas de `tbci` são planejados para ele

#### Scenario: Idioma fora do quadro
- **WHEN** um instrumento declara o idioma `fr` e o quadro não tem coluna `fr`
- **THEN** a leitura reprova, nomeando o instrumento e o idioma

### Requirement: Falha de fonte externa interrompe sem nova tentativa
A consulta automatizada a um instrumento SHALL fazer uma requisição por vez, sem
concorrência e sem nova tentativa automática. As condições abaixo MUST interromper a
validação na mesma hora, sem consultar o termo seguinte, sem outra rota e sem outro
endereço, e o subcomando termina com o código FONTE_EXTERNA:

- erro de rede;
- resposta HTTP 403 ou 429;
- resposta 5xx;
- página com captcha ou aviso de atividade atípica.

O que já foi consultado antes da interrupção SHALL ficar gravado no registro, e o termo
interrompido SHALL ficar aguardando consulta. A mensagem MUST nomear o instrumento, o termo,
a condição encontrada e quantos termos ficaram sem consulta.

#### Scenario: Limite excedido
- **WHEN** o instrumento responde 429 na consulta do décimo termo
- **THEN** a validação para, os nove termos anteriores ficam registrados, nenhuma
  requisição nova é feita e a saída tem o código FONTE_EXTERNA

#### Scenario: Erro de rede
- **WHEN** a primeira requisição falha por erro de rede
- **THEN** nenhuma segunda requisição é feita, e a saída tem o código FONTE_EXTERNA

#### Scenario: Termo interrompido
- **WHEN** a consulta de um termo é interrompida por fonte externa
- **THEN** a tabela do termo fica sem `consultado_em`, e o `--gravar` seguinte o consulta

#### Scenario: Termo não localizado não é falha
- **WHEN** o instrumento responde normalmente sem o termo
- **THEN** o termo é registrado sem recomendação, com o que o instrumento devolveu em
  `termos_recomendados`, e a validação continua

### Requirement: Planilha de validação nomeada pela configuração
O caminho e o nome do registro da validação SHALL vir do `config.toml`, em `[dados]
validacao`. No projeto, ele é `data/validacao_terminologica.toml`.

#### Scenario: Arquivo de decisões
- **WHEN** a configuração é a do projeto
- **THEN** o registro da validação, com recomendação e parecer, se chama
  `validacao_terminologica.toml`

#### Scenario: Resultado técnico
- **WHEN** a configuração é a do projeto
- **THEN** não há arquivo de resultado técnico, e `consultas_terminologicas.json` não é lido

#### Scenario: Grafia corrigida
- **WHEN** se procura `termologica` em `src/`, no `config.toml`, no README e nas skills
- **THEN** não há ocorrência

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[dados] validacao`
- **THEN** o comando seguinte usa o caminho novo, sem alteração de código, e o caminho
  antigo não é lido

### Requirement: Linha do termo resulta da decisão do ReT
A linha esperada de um termo no CT SHALL ser calculada sobre a tabela desse termo, na faceta
e no idioma dele: `descritores`, se `parecer_ReT = ok` e `recomendacao = descritor`;
`relacionados`, se `parecer_ReT = ok` e `recomendacao = sinônimo`; senão **sem
recomendação**. Com a validação completa (registro presente e todo termo do quadro com
parecer), termo em "Descritores correspondentes" sem linha esperada `descritores`, e termo
com linha esperada `descritores` fora dela, MUST reprovar em `documentos conferir`. Com a
validação incompleta, essa divergência SHALL ser relatada, com o número de termos sem
parecer. Fora disso, a divergência SHALL ser relatada, e não reprovada.

#### Scenario: Descritor em um instrumento
- **WHEN** `ontology` (FCT1, en) tem `recomendacao = descritor` e `parecer_ReT = ok`
- **THEN** a linha esperada é "Descritores correspondentes"

#### Scenario: Descritor aceito fora da linha
- **WHEN** o mesmo termo está em "Termo livre" no quadro e todo termo do quadro tem parecer
- **THEN** `documentos conferir` reprova, nomeando o termo e a linha esperada

#### Scenario: Validação incompleta
- **WHEN** algum termo do quadro ainda não tem parecer, e um termo está em "Descritores
  correspondentes" sem `ok` + `descritor`
- **THEN** `documentos conferir` não reprova por isso; relata a divergência como validação
  incompleta, e `termos validar` a lista na fase 1 como relatada

#### Scenario: Equivalente sem descritor
- **WHEN** `contexto de aprendizaje` tem `recomendacao = sinônimo` e `parecer_ReT = ok`
- **THEN** a linha esperada é "Termos sinônimos ou relacionados", e a divergência é relatada
  sem reprovar

#### Scenario: Parecer recusado
- **WHEN** `ontology` tem `recomendacao = descritor` e `parecer_ReT = não`
- **THEN** não há linha esperada, e, com a validação completa, o termo em "Descritores
  correspondentes" reprova

#### Scenario: Instrumento manual pendente
- **WHEN** `learning context` (FCT4, en) só tem instrumento `Manual` e a tabela dele não tem
  recomendação
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Proposta da máquina sem decisão
- **WHEN** `ontology` tem `recomendacao = descritor` e `parecer_ReT` vazio
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Planilha ausente
- **WHEN** o registro não existe
- **THEN** não há linha esperada para termo algum, a validação é incompleta, e o termo em
  "Descritores correspondentes" é relatado

### Requirement: Caminho é o endereço do serviço consultado
`Caminho` SHALL ser o endereço do serviço consultado na validação automatizada, lido do
protocolo; o código MUST NOT fixar endereço de instrumento. `Caminho` MAY conter o marcador
`{idioma}`, trocado por cada idioma da coluna `Idiomas`; sem o marcador, o mesmo endereço
vale para todos os idiomas do instrumento. Outro marcador entre chaves MUST reprovar a
leitura, nomeando o instrumento e o marcador.

#### Scenario: Endereço por idioma
- **WHEN** a linha de `unesco` declara `https://www.vocabularyserver.com/unesco/{idioma}/services.php` e os idiomas `en, es`
- **THEN** os termos em inglês são consultados em `.../unesco/en/services.php` e os em espanhol em `.../unesco/es/services.php`

#### Scenario: Endereço único
- **WHEN** a linha de `eric` declara `https://www.vocabularyserver.com/eric/services.php` sem marcador
- **THEN** todo termo planejado para `eric` é consultado nesse endereço

#### Scenario: Marcador desconhecido
- **WHEN** a linha de `unesco` declara `.../unesco/{lingua}/services.php`
- **THEN** a leitura reprova, nomeando `unesco` e `{lingua}`

#### Scenario: Endereço alterado no protocolo
- **WHEN** o pesquisador muda o `Caminho` de um instrumento
- **THEN** a consulta seguinte usa o endereço novo, sem alteração de código

### Requirement: Modo Automático é consulta ao serviço TemaTres do Caminho
Instrumento `Automático` SHALL ser consultado por um único cliente do serviço TemaTres, no
endereço resolvido do seu `Caminho`. A leitura MUST NOT exigir cliente com o nome da sigla:
qualquer sigla admite modo `Automático`.

#### Scenario: Instrumento novo automático
- **WHEN** o protocolo acrescenta a linha `xyz` em modo `Automático` com `Caminho` de serviço TemaTres
- **THEN** a leitura aceita a linha, e os termos das facetas de `xyz` são planejados para consulta automatizada nesse endereço

#### Scenario: Os quatro instrumentos do protocolo
- **WHEN** `tbci`, `unesco`, `eric` e `brased` são declarados `Automático`
- **THEN** o protocolo é legível, e `termos validar --gravar` consulta os quatro, na ordem da
  tabela, para os termos que os têm planejados

#### Scenario: Modo fora do domínio
- **WHEN** a coluna `Modo` traz `Semiautomático`
- **THEN** a leitura reprova, nomeando o instrumento e os valores admitidos `Manual` e `Automático`

### Requirement: Rótulo encontrado é proposto como descritor
Termo cujo rótulo casa exatamente com um termo **preferido** do instrumento SHALL receber
`recomendacao = descritor`, com o rótulo como primeiro de `termos_recomendados`. Rótulo que casa
com termo **não preferido** SHALL receber `recomendacao = sinônimo`, com o preferido a que
remete como primeiro de `termos_recomendados`. Termo sem casamento exato SHALL seguir a consulta
de similaridade, sem recomendação. A recomendação MUST NOT preencher `parecer_ReT`.

#### Scenario: Termo preferido
- **WHEN** `ontology` casa com um descritor preferido do instrumento
- **THEN** `recomendacao` é `descritor`, e `termos_recomendados` traz o rótulo e o instrumento

#### Scenario: Termo não preferido
- **WHEN** `contexto de aprendizaje` casa com o termo não preferido que remete a `Ambiente
  educacional` na UNESCO
- **THEN** `recomendacao` é `sinônimo`, `termos_recomendados` começa por `Ambiente educacional
  (unesco)`, e `parecer_ReT` fica vazio

#### Scenario: Sem casamento exato
- **WHEN** a busca devolve só `learning environments` para `learning environment`
- **THEN** `recomendacao` fica vazia, o resultado da similaridade vai para `termos_recomendados`,
  e `parecer_ReT` fica vazio

### Requirement: Forma do termo no instrumento registrada
A recomendação SHALL usar só a forma (preferido ou não preferido) que a resposta do serviço
informa. Quando o serviço não distingue a forma, o casamento exato MUST NOT gerar
recomendação: o rótulo vai para `termos_recomendados`, e a forma MUST NOT ser inferida.

#### Scenario: Serviço informa a forma
- **WHEN** a resposta identifica o termo encontrado como não preferido
- **THEN** `recomendacao` é `sinônimo`

#### Scenario: Serviço não informa
- **WHEN** a resposta não distingue termo preferido de não preferido
- **THEN** `recomendacao` fica vazia, e `termos_recomendados` traz o rótulo, com o instrumento

### Requirement: Autoteste prova endereço resolvido e reabertura
O autoteste SHALL verificar, sobre cópias alteradas em memória, a resolução de `{idioma}`, a
reprovação de marcador desconhecido e que a mudança de `Caminho` não reabre termo congelado,
apenas o relata. Caso não verificado MUST fazer o autoteste falhar.

#### Scenario: Reabertura desligada
- **WHEN** a mudança do `Caminho` de um instrumento faz um termo congelado voltar a aguardar
  consulta
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Marcador aceito sem resolução
- **WHEN** o endereço resolvido de um termo em espanhol ainda contém `{idioma}` ou `/en/`
- **THEN** o autoteste falha, nomeando o instrumento e o idioma

### Requirement: Termo sem casamento exato consulta a similaridade
Termo sem casamento exato SHALL ser submetido à consulta por prefixo do serviço
(`suggestDetails`), com o termo inteiro, no mesmo endereço resolvido. Os itens devolvidos,
um ou vários, SHALL ir para `termos_recomendados`, cada um com o instrumento; da entrada não
preferida, vai o preferido a que ela remete. A similaridade MUST NOT gerar recomendação nem
preencher `parecer_ReT`.

#### Scenario: Item único
- **WHEN** `teaching method` não casa exatamente no ERIC, e `suggestDetails` devolve só `Teaching Methods`
- **THEN** `termos_recomendados` traz `Teaching Methods (eric)`, e `recomendacao` fica vazia

#### Scenario: Item único por entrada não preferida
- **WHEN** o único item devolvido casa pela entrada não preferida `Self teaching methods`, que remete a `Self instruction`
- **THEN** `termos_recomendados` traz o preferido `Self instruction`, com o instrumento, e
  `recomendacao` fica vazia

#### Scenario: Item único com o termo no meio do rótulo
- **WHEN** o único item devolvido para `ambiente educacional` é o preferido `Organização do Ambiente Educacional`
- **THEN** o item vai para `termos_recomendados`, a conferir pelo ReT, e `recomendacao` fica vazia

#### Scenario: Sem sugestão
- **WHEN** `suggestDetails` não devolve item
- **THEN** o instrumento não acrescenta termo; sem termo de instrumento algum,
  `termos_recomendados` é `["sem sugestões"]`

#### Scenario: Candidato não classifica o termo
- **WHEN** o termo só tem sugestões e `parecer_ReT` está vazio
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

### Requirement: Vários itens não são escolhidos pelo cliente
Com mais de um item devolvido pela consulta por prefixo, o cliente MUST NOT escolher entre
eles: todos SHALL ir para `termos_recomendados`, sem repetição, em ordem de semelhança com o
termo buscado, e a escolha é do ReT, que pode registrá-la em `termo_adotado`.

#### Scenario: Vários itens
- **WHEN** `suggestDetails` devolve `Self instruction`, `Teaching method innovations` e `Teaching methods` para `teaching method` na UNESCO
- **THEN** `recomendacao` fica vazia, e `termos_recomendados` traz os três, cada um com
  `(unesco)`, do mais ao menos semelhante ao termo buscado

### Requirement: Sugestão de similaridade registrada
Termo consultado SHALL ter `termos_recomendados` não vazio: com descritor, só o descritor; sem
descritor, o que os instrumentos devolveram, ou `["sem sugestões"]`.

#### Scenario: Casamento exato
- **WHEN** `ontology` casa exatamente com um descritor do instrumento
- **THEN** a consulta por prefixo não é feita, e `termos_recomendados` traz só o descritor

#### Scenario: Nada devolvido
- **WHEN** nenhum instrumento devolve casamento nem sugestão para o termo
- **THEN** `termos_recomendados` é `["sem sugestões"]`, e o parecer é `ok`

### Requirement: Inclusão do termo recomendado é ato do pesquisador
A inclusão e a retirada de termo no quadro SHALL ser ato do pesquisador, ou do agente com
autorização expressa dele. `termos validar` MUST NOT incluir nem retirar termo do quadro; a
substituição pelo termo adotado e a mudança de linha seguem o requisito "Gravação aplica as
ações sobre o quadro". Sem `--gravar`, o `.md` MUST NOT ser alterado.

#### Scenario: Inclusão não autorizada
- **WHEN** o pesquisador não autoriza a inclusão de um candidato em outro idioma
- **THEN** nenhum termo é acrescentado ao quadro, e o `.md` permanece idêntico

#### Scenario: Listagem não toca o protocolo
- **WHEN** se executa `termos validar` sem `--gravar`, com ações sobre o quadro
- **THEN** o protocolo fica idêntico, e as ações aparecem na listagem como o que o próximo
  `--gravar` aplica

### Requirement: Comando único do controle terminológico
`termos validar` SHALL ser o único comando do passo e percorrer, numa execução, as fases:
consistência do quadro, padronização da forma, termos em outros idiomas, busca de descritor
e sinônimo, gravação e listagem. Sem parâmetro ou com `--listar`, SHALL listar sem rede e
sem gravar; com `--gravar`, SHALL consultar o que falta, gravar o registro, aplicar ao quadro
as ações decorrentes do registro e listar. O comando MUST NOT exigir sigla de instrumento.

#### Scenario: Sem parâmetro
- **WHEN** se executa `termos validar`
- **THEN** a saída traz as pendências sobre o registro vigente, nenhuma requisição de rede é
  feita e nenhum arquivo é alterado

#### Scenario: Listar explícito
- **WHEN** se executa `termos validar --listar`
- **THEN** o resultado é o mesmo da execução sem parâmetro

#### Scenario: Gravar
- **WHEN** se executa `termos validar --gravar`
- **THEN** os termos sem consulta são consultados, o registro é regravado sincronizado com o
  quadro, as ações sobre o quadro são aplicadas ao protocolo e a listagem é impressa ao fim

### Requirement: Listagem só das pendências
A listagem SHALL trazer uma linha de resumo e só o que está pendente: o que reprova, os
pareceres a dar, os termos aguardando consulta, a validação manual, os congelados em
instrumento retirado, os termos a adotar, as ações sobre o quadro e as propostas de
padronização. De cada termo, SHALL mostrar só o primeiro dos termos recomendados, com a
contagem dos demais, que ficam no registro. Sem pendência, SHALL dizer "Nada pendente".

#### Scenario: Termo sem pendência
- **WHEN** um termo tem consulta e parecer, e a linha dele confere com a recomendação
- **THEN** o termo não aparece na listagem

#### Scenario: Parecer a dar com várias sugestões
- **WHEN** `educational` está sem parecer, com várias sugestões no registro
- **THEN** a listagem mostra o termo com a primeira sugestão e a contagem das demais, e a
  lista inteira continua no registro

#### Scenario: Sigla recusada
- **WHEN** se executa `termos validar unesco`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

### Requirement: Registro por termo em TOML
O registro SHALL ser um único TOML, no caminho de `[dados] validacao`, com uma tabela
`[[termos]]` por termo do quadro, identificada por `faceta`, `idioma` e `termo`. Os campos
do script SHALL ser `consultado_em`, `recomendacao` e `termos_recomendados`; os do pesquisador,
`parecer_ReT` e `termo_adotado`. Campo desconhecido, campo retirado (`instrumento`,
`termo_encontrado`, `encontrados`), identificação ausente ou chave repetida MUST reprovar,
nomeando a tabela.

#### Scenario: Termo com descritor
- **WHEN** `teaching methods` (FCT3, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela traz `termos_recomendados = ["Teaching methods (unesco)"]`,
  `recomendacao = "descritor"` e `consultado_em`, e os campos do pesquisador vazios

#### Scenario: Termo aguardando consulta
- **WHEN** um termo do quadro ainda não foi consultado
- **THEN** a tabela existe só com `faceta`, `idioma` e `termo`, e a ausência de
  `consultado_em` significa "aguardando consulta"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `ontologia` consta da FCT1 em `pt` e em `es`
- **THEN** há duas tabelas, uma por idioma, e nenhuma reprova por chave repetida

#### Scenario: Campo desconhecido
- **WHEN** uma tabela traz `decisao_ReT`
- **THEN** a leitura reprova, nomeando a tabela e o campo

#### Scenario: Formato anterior
- **WHEN** o arquivo traz tabelas `[[decisoes]]`
- **THEN** a leitura reprova, dizendo que o registro passou a ser por termo em `[[termos]]`

### Requirement: Termos recomendados com o instrumento
`termos_recomendados` SHALL ser uma lista de termos, cada um com o instrumento que o devolveu
entre parênteses, gravada antes de `recomendacao`; com recomendação, o primeiro é o termo
recomendado, e os demais vão do mais ao menos semelhante ao termo buscado, pela grafia. Sem
nada devolvido, a lista é `["sem sugestões"]`, e o script SHALL preencher `parecer_ReT = "ok"`
quando ele estiver vazio. Na tabela de termo consultado, os campos do pesquisador SHALL ser
gravados mesmo vazios.

#### Scenario: Termo sem sugestões
- **WHEN** nenhum instrumento devolve casamento nem sugestão para o termo consultado
- **THEN** a tabela traz `termos_recomendados = ["sem sugestões"]` e `parecer_ReT = "ok"`,
  preenchido pelo script por decisão do pesquisador, sem sobrescrever parecer já dado

#### Scenario: Ordem por semelhança
- **WHEN** a UNESCO sugere `Self instruction`, `Teaching method innovations` e `Teaching
  methods` para `teaching method`
- **THEN** a lista vai na ordem `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)`, `Self instruction (unesco)`

#### Scenario: Campos do pesquisador visíveis
- **WHEN** um termo foi consultado e o ReT ainda não deu parecer
- **THEN** a tabela traz `parecer_ReT = ""` e `termo_adotado = ""`

### Requirement: Termo recomendado adotado com o parecer ok
Com `parecer_ReT = ok`, `recomendacao` preenchida e `termo_adotado` vazio, `termos validar
--gravar` SHALL adotar o termo recomendado, sem o instrumento, quando a forma dele difere da
do termo pela normalização; a listagem sem `--gravar` SHALL anunciar o que será adotado. O
script MUST NOT sobrescrever `termo_adotado` preenchido nem adotar sem recomendação.

#### Scenario: Adoção do termo recomendado
- **WHEN** o ReT preenche `parecer_ReT = "ok"` em `técnica de enseñanza`, com `recomendacao =
  "sinônimo"` e lista começada por `Método de enseñanza (unesco)`, e deixa `termo_adotado`
  vazio
- **THEN** o `--gravar` seguinte grava `termo_adotado = "Método de enseñanza"`, e a listagem
  mostra a ação de substituir o termo no quadro; termo adotado já preenchido não é
  sobrescrito

#### Scenario: Sugestões por similaridade não são adotadas
- **WHEN** `taxonomia` tem `parecer_ReT = "ok"`, nenhuma recomendação e a lista começada por
  `taxonomias (tbci)`
- **THEN** nada é adotado; a escolha de uma sugestão, se houver, é do ReT em `termo_adotado`

#### Scenario: Forma igual à do termo
- **WHEN** `ontology` tem `parecer_ReT = "ok"`, `recomendacao = "descritor"` e a lista
  `["Ontology (unesco)"]`
- **THEN** nada é adotado, porque a forma recomendada só difere do termo pela caixa

### Requirement: Registro sincronizado com o quadro
O registro SHALL ter exatamente uma tabela por termo do quadro corrente, sem termo a mais
nem a menos. `termos validar --gravar` SHALL regravá-lo a partir do quadro, preservando os
campos das chaves que permanecem. `documentos conferir` e a fase de consistência MUST
reprovar o registro dessincronizado, nomeando os termos que faltam e os que sobram.

#### Scenario: Termo acrescentado ao quadro
- **WHEN** o pesquisador inclui `learning design` na FCT3 em `en` e roda `termos validar --gravar`
- **THEN** a tabela do termo é criada e o termo é consultado

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `ontologias` da FCT1 em `pt` e roda `termos validar --gravar`
- **THEN** a tabela do termo sai do registro, com o parecer que tivesse, sem histórico

#### Scenario: Registro dessincronizado
- **WHEN** o quadro foi editado e o registro não foi regravado
- **THEN** `documentos conferir` reprova, nomeando cada termo ausente do registro e cada
  tabela sem termo no quadro, e `termos validar` lista a mesma divergência

#### Scenario: Campos preservados
- **WHEN** a sincronização regrava o registro e um termo que permanece tem `parecer_ReT = "ok"`
- **THEN** o parecer e os campos do script desse termo ficam idênticos

### Requirement: Precedência entre instrumentos
Os instrumentos `Automático` planejados para o termo SHALL ser consultados na ordem da tabela
do protocolo, e a consulta SHALL parar no primeiro que devolva o termo como descritor.
Sem descritor em nenhum, todos SHALL ser consultados e o que cada um devolveu SHALL ir para
`termos_recomendados`, com o instrumento, e o pesquisador decide.

#### Scenario: Descritor no primeiro instrumento
- **WHEN** `educational environment` (FCT4, en) é preferido na UNESCO, que precede a ERIC
- **THEN** a ERIC não é consultada para o termo, e a tabela traz o resultado da UNESCO

#### Scenario: Descritor só no segundo
- **WHEN** a UNESCO devolve só sugestões para `educational practices` e a ERIC o devolve como
  preferido `Educational Practices`
- **THEN** `termos_recomendados = ["Educational Practices (eric)"]`, `recomendacao =
  "descritor"`, e as sugestões da UNESCO não entram na tabela

#### Scenario: Nenhum descritor
- **WHEN** nem a UNESCO nem a ERIC devolvem `instructional technique` como preferido
- **THEN** os dois são consultados e `termos_recomendados` lista o que cada um devolveu, com o
  instrumento, ou `["sem sugestões"]` se nenhum devolveu nada

### Requirement: Termo consultado fica congelado
Termo com `consultado_em` MUST NOT ser consultado de novo por `termos validar --gravar`,
com ou sem parecer. A reconsulta SHALL ser pedida pelo pesquisador ao apagar os campos do
script da tabela. Mudança no `Caminho` ou na tabela de instrumentos MUST NOT reabrir termo.
O congelado com resultado de instrumento que deixou de ser planejado para ele SHALL ser
relatado na listagem; o que o registro não permite detectar SHALL ser declarado como limite
na ajuda do comando.

#### Scenario: Termo já consultado
- **WHEN** `teaching methods` tem `consultado_em` e se roda `termos validar --gravar`
- **THEN** nenhuma requisição é feita para ele e a tabela fica idêntica

#### Scenario: Reconsulta pedida
- **WHEN** o pesquisador apaga `consultado_em`, `recomendacao` e `termos_recomendados` de um
  termo
- **THEN** o `--gravar` seguinte consulta o termo de novo

#### Scenario: Instrumento retirado da faceta
- **WHEN** um termo congelado tem a recomendação em `"… (eric)"` e a ERIC deixa de cobrir a
  faceta
- **THEN** o termo não é reconsultado, e a listagem o aponta como congelado em instrumento
  que já não é planejado para ele

#### Scenario: Sugestão de instrumento retirado
- **WHEN** um termo congelado sem recomendação tem uma sugestão em `"… (eric)"` e a ERIC deixa
  de cobrir a faceta
- **THEN** o termo não é reconsultado, e a listagem o aponta como congelado em instrumento
  que já não é planejado para ele

#### Scenario: Instrumento acrescentado à faceta
- **WHEN** um instrumento passa a cobrir a faceta de termos já congelados
- **THEN** os termos não são reconsultados, e a ajuda de `termos validar` declara que o
  acréscimo não reabre termo e que a reconsulta se pede apagando os campos do script

### Requirement: Domínio da recomendação e do parecer
`recomendacao` SHALL admitir só `descritor`, `sinônimo` ou vazio, e é preenchida pelo script.
`parecer_ReT` SHALL admitir só `ok`, `não` ou vazio, sem distinção de caixa, e é preenchido
pelo pesquisador. Valor fora do domínio MUST reprovar em `termos validar` e em `documentos
conferir`, nomeando o termo e o valor. O script MUST NOT recomendar termo livre.

#### Scenario: Parecer fora do domínio
- **WHEN** a tabela de `ontology` traz `parecer_ReT = "aceito"`
- **THEN** `documentos conferir` reprova, nomeando o termo e os valores `ok` e `não`

#### Scenario: Recomendação termo livre
- **WHEN** a tabela traz `recomendacao = "termo livre"`
- **THEN** a leitura reprova, nomeando os valores `descritor` e `sinônimo`

#### Scenario: Caixa diferente
- **WHEN** a tabela traz `parecer_ReT = "OK"`
- **THEN** o valor é lido como `ok`

### Requirement: Termo adotado é ato do pesquisador
`termo_adotado` SHALL ser a forma aceita para o termo e MUST NOT ser preenchido pelo script,
salvo a adoção do termo recomendado com parecer `ok` (requisito "Termo recomendado adotado
com o parecer ok"). A substituição no quadro segue o requisito "Gravação aplica as ações
sobre o quadro".

#### Scenario: Ajuste anunciado
- **WHEN** `vocabulário controlado` tem `termo_adotado = "vocabulários controlados"` e o quadro
  ainda traz `vocabulário controlado`
- **THEN** a listagem sem `--gravar` mostra a ação "substituir 'vocabulário controlado' por
  'vocabulários controlados'" no CT1 pt, e nada é gravado

#### Scenario: Ajuste feito à mão no quadro
- **WHEN** o pesquisador troca `ontologias` por `ontologia` no quadro e roda `--gravar`
- **THEN** a tabela de `ontologias` sai e a de `ontologia` entra aguardando consulta

### Requirement: Padronização da forma proposta
A fase de padronização SHALL relatar, por CT e idioma, os termos cuja forma destoa das
demais em número, hífen ou caixa, com a forma proposta. A conferência de número SHALL usar as
regras e exceções de flexão do projeto e, onde forem indecidíveis, não relatar. A proposta
MUST NOT reprovar nem alterar o quadro.

#### Scenario: Plural entre singulares
- **WHEN** o CT1 pt traz `ontologias` ao lado de termos no singular
- **THEN** a listagem propõe `ontologia`, e nada é reprovado nem gravado

#### Scenario: Hífen divergente
- **WHEN** o mesmo CT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** a listagem aponta as duas formas e propõe uma delas

#### Scenario: Número indecidível
- **WHEN** as regras de flexão não decidem o número de um termo
- **THEN** a fase não relata o termo por número

### Requirement: Termos em outros idiomas propostos
Com `--gravar`, para cada termo consultado na execução, a fase de outros idiomas SHALL
imprimir candidatos nos idiomas do quadro, a partir das relações do termo e dos instrumentos
`Automático` do idioma-alvo, com identificador, tipo de relação e grupo sugerido. Os
candidatos MUST NOT ser gravados no registro nem no protocolo.

#### Scenario: Candidatos impressos
- **WHEN** `fatores de rendimento escolar` é consultado no `--gravar`
- **THEN** a saída traz os candidatos em `en` e `es`, com identificador, instrumento e grupo
  sugerido, e o registro não ganha tabela nem campo para eles

#### Scenario: Termo livre não é sugerido
- **WHEN** a consulta não devolve relação nem casamento no idioma-alvo
- **THEN** a saída diz que não houve candidato, que a ausência é da consulta e não do
  conceito, e não sugere termo livre

#### Scenario: Listagem sem rede
- **WHEN** se executa `termos validar` sem `--gravar`
- **THEN** nenhum candidato de outro idioma é listado, e nenhuma requisição é feita

### Requirement: Pré-checagem do endereço antes da consulta
Antes da primeira consulta a cada endereço resolvido, `termos validar --gravar` SHALL pedir os
metadados do vocabulário. Falha nessa requisição MUST interromper com FONTE_EXTERNA antes de
qualquer termo daquele endereço, sem tentar o endereço seguinte.

#### Scenario: Endereço recusa a conexão
- **WHEN** o endereço da UNESCO em `es` recusa a conexão na pré-checagem
- **THEN** nenhum termo é consultado nesse endereço nem nos seguintes, o que já foi
  consultado fica gravado e a saída termina com FONTE_EXTERNA

### Requirement: Autoteste do comando único
O autoteste SHALL verificar, sobre quadros, registros e respostas em memória, a
sincronização, a precedência com parada no primeiro descritor, o congelamento, o domínio de
recomendação e parecer, a linha esperada e a listagem sem rede. Cada regra MUST ter um caso
que falha quando ela é desligada.

#### Scenario: Congelamento desligado
- **WHEN** a regra de congelamento é desligada e um termo com `consultado_em` volta a ser
  consultado
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Parada desligada
- **WHEN** a consulta continua no segundo instrumento depois de um descritor no primeiro
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Sincronização desligada
- **WHEN** um termo retirado do quadro permanece no registro gravado
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Listagem com rede
- **WHEN** a execução sem `--gravar` faz qualquer requisição
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Autoteste prova recomendação, parecer e linha
O autoteste SHALL verificar, sobre registros em memória, o domínio de `recomendacao` e de
`parecer_ReT` e a regra da linha esperada: `ok` + `descritor`, `ok` + `sinônimo`, `não`,
parecer vazio e valor fora do domínio reprovado. Caso não verificado MUST fazer o autoteste
falhar.

#### Scenario: Parecer recusado tratado como aceito
- **WHEN** o autoteste dá a um termo `recomendacao = descritor` e `parecer_ReT = não`, e a
  linha calculada é `descritores`
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Autoteste prova a similaridade sem recomendação
O autoteste SHALL verificar, sobre respostas e registros em memória, os desfechos da consulta
por prefixo (item único, item único por entrada não preferida, vários itens, sem item) e que
nenhum deles gera recomendação. Caso não verificado MUST fazer o autoteste falhar.

#### Scenario: Recomendação por similaridade
- **WHEN** um item único de `suggestDetails` gera `recomendacao = descritor`
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Gravação aplica as ações sobre o quadro
`termos validar --gravar` SHALL aplicar ao quadro do protocolo a substituição do termo pelo
`termo_adotado`, na mesma célula, e a mudança do termo para o fim da célula da linha
esperada. Na substituição, a tabela do registro SHALL ser transferida ao termo adotado, sem
nova consulta. As STRs SHALL ser regeneradas na mesma gravação, e só as linhas de tabela
alteradas mudam.

#### Scenario: Mudança de linha
- **WHEN** `teaching` está em "Termo livre" com `ok` + `descritor`
- **THEN** o `--gravar` o leva para o fim de "Descritores correspondentes" do CT2 en, a STR2 é
  regenerada, e `documentos conferir` deixa de reprovar o termo

#### Scenario: Substituição com transferência
- **WHEN** `vocabulário controlado` tem `parecer_ReT = "ok"` e `termo_adotado =
  "vocabulários controlados"`
- **THEN** o quadro passa a trazer `vocabulários controlados` no lugar, e a tabela dele no
  registro mantém `consultado_em` e o parecer, com `termo_adotado` vazio, sem nova consulta

### Requirement: Ação que não se aplica fica a decidir à mão
O `--gravar` MUST NOT aplicar a substituição cujo termo adotado já conste do quadro no mesmo
idioma, nem escolher a linha do termo em "Descritores correspondentes" com parecer `não`;
SHALL listá-las como a decidir à mão, com o motivo.

#### Scenario: Termo adotado já no quadro
- **WHEN** `ontologia` tem `termo_adotado = "ontologias"` e `ontologias` já está no CT1 pt
- **THEN** o quadro e a tabela ficam como estão, e a listagem mostra a substituição como a
  decidir à mão, nomeando a linha em que `ontologias` está

#### Scenario: Parecer não em Descritores
- **WHEN** `ontology` está em "Descritores correspondentes" com `parecer_ReT = "não"`
- **THEN** o termo não é movido, e a listagem pede a escolha da linha

### Requirement: Gravação do protocolo conferida
Antes de gravar o protocolo, o `--gravar` SHALL reler o texto editado e compará-lo com o quadro
planejado, conferir a atribuição única e reler o arquivo do disco. Quadro relido diferente,
atribuição violada ou arquivo mudado durante a execução MUST impedir a gravação do protocolo,
sem transferir tabela, e a listagem SHALL dizer o motivo.

#### Scenario: Protocolo editado durante a execução
- **WHEN** o pesquisador salva o protocolo enquanto o `--gravar` consulta os termos
- **THEN** o protocolo não é gravado, o registro fica sem transferência, e a listagem pede
  nova execução

#### Scenario: Releitura desligada
- **WHEN** o texto gravado não traz o quadro planejado e a releitura é desligada
- **THEN** o autoteste falha, nomeando o caso
