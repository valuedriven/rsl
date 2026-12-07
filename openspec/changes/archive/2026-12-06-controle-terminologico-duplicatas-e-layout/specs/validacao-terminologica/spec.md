# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Termos recomendados com o instrumento`
- TO: `### Requirement: Termos localizados com o instrumento`

- FROM: `### Requirement: Domínio da recomendação e do parecer`
- TO: `### Requirement: Domínio da recomendação e do aceite`

- FROM: `### Requirement: Autoteste prova recomendação, parecer e linha`
- TO: `### Requirement: Autoteste prova recomendação, aceite e linha`

- FROM: `### Requirement: Inclusão do termo recomendado é ato do pesquisador`
- TO: `### Requirement: Inclusão de termo no quadro`

- FROM: `### Requirement: Vários itens não são escolhidos pelo cliente`
- TO: `### Requirement: Vários itens não geram recomendação`

## MODIFIED Requirements

### Requirement: Instrumento sem cliente automatizado é pendência
Instrumento declarado `Manual` SHALL ter a pendência de validação manual derivada do
protocolo e mostrada na listagem enquanto o termo não tiver aceite do ReT. Ela MUST NOT ser registrada como termo não encontrado.
Instrumento `Automático` MUST NOT gerar pendência manual. O pesquisador MAY preencher à mão,
na tabela do termo, os campos do script com o resultado da consulta manual.

#### Scenario: Instrumento manual
- **WHEN** a tabela declara um instrumento `Manual`
- **THEN** a listagem mostra a pendência de validação manual para cada termo sem aceite das
  facetas dele, nos idiomas do instrumento, e o `--gravar` não o consulta

#### Scenario: Instrumento automático
- **WHEN** a tabela declara um instrumento `Automático`
- **THEN** nenhum termo fica pendente de validação manual por causa dele

### Requirement: Propriedades do instrumento lidas do protocolo
Sigla, modo, caminho e idiomas de cada instrumento SHALL ser lidos da sua linha na tabela. A
sigla MUST ser única e é o valor gravado entre parênteses em cada item de `termos_localizados`. Os idiomas MUST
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
- **THEN** a tabela do termo fica sem `consultado_em`, e o `termos buscar --gravar` seguinte o
  consulta

#### Scenario: Termo não localizado não é falha
- **WHEN** o instrumento responde normalmente sem o termo
- **THEN** o termo é registrado sem recomendação, com o que o instrumento devolveu em
  `termos_localizados`, e a validação continua

### Requirement: Planilha de validação nomeada pela configuração
O caminho e o nome do registro da validação SHALL vir do `config.toml`, em `[dados]
validacao`. No projeto, ele é `data/validacao_terminologica.toml`.

#### Scenario: Arquivo de decisões
- **WHEN** a configuração é a do projeto
- **THEN** o registro da validação, com recomendação e aceite, se chama
  `validacao_terminologica.toml`

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[dados] validacao`
- **THEN** o comando seguinte usa o caminho novo, sem alteração de código, e o caminho
  antigo não é lido

### Requirement: Linha do termo resulta da decisão do ReT
A linha esperada de um termo no CT SHALL ser calculada sobre a tabela desse termo, na faceta
e no idioma dele: `descritores`, se `aceite_ReT = true` e `recomendacao = descritor`;
`relacionados`, se `aceite_ReT = true` e `recomendacao = sinônimo`; senão **sem
recomendação**. Com a validação completa (registro presente e todo termo do quadro com
aceite), termo em "Descritores correspondentes" sem linha esperada `descritores`, e termo
com linha esperada `descritores` fora dela, MUST reprovar em `documentos validar`. Com a
validação incompleta, essa divergência SHALL ser relatada, com o número de termos sem
aceite. Fora disso, a divergência SHALL ser relatada, e não reprovada.

#### Scenario: Descritor em um instrumento
- **WHEN** `ontology` (FCT1, en) tem `recomendacao = descritor` e `aceite_ReT = true`
- **THEN** a linha esperada é "Descritores correspondentes"

#### Scenario: Descritor aceito fora da linha
- **WHEN** o mesmo termo está em "Termo livre" no quadro e todo termo do quadro tem aceite
- **THEN** `documentos validar` reprova, nomeando o termo e a linha esperada

#### Scenario: Validação incompleta
- **WHEN** algum termo do quadro ainda não tem aceite, e um termo está em "Descritores
  correspondentes" sem `aceite_ReT = true` + `descritor`
- **THEN** `documentos validar` não reprova por isso; relata a divergência como validação
  incompleta, e `termos validar` a lista na fase 1 como relatada

#### Scenario: Equivalente sem descritor
- **WHEN** `contexto de aprendizaje` tem `recomendacao = sinônimo` e `aceite_ReT = true`
- **THEN** a linha esperada é "Termos sinônimos ou relacionados", e a divergência é relatada
  sem reprovar

#### Scenario: Parecer recusado
- **WHEN** `ontology` tem `recomendacao = descritor` e `aceite_ReT = false`
- **THEN** não há linha esperada, e, com a validação completa, o termo em "Descritores
  correspondentes" reprova

#### Scenario: Instrumento manual pendente
- **WHEN** `learning context` (FCT4, en) só tem instrumento `Manual` e a tabela dele não tem
  recomendação
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Proposta da máquina sem decisão
- **WHEN** `ontology` tem `recomendacao = descritor` e `aceite_ReT` vazio
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Planilha ausente
- **WHEN** o registro não existe
- **THEN** não há linha esperada para termo algum, a validação é incompleta, e o termo em
  "Descritores correspondentes" é relatado

### Requirement: Rótulo encontrado é proposto como descritor
Termo cujo rótulo casa exatamente com um termo **preferido** do instrumento SHALL receber
`recomendacao = descritor`, com o rótulo como primeiro de `termos_localizados`. Rótulo que casa
com termo **não preferido** SHALL receber `recomendacao = sinônimo`, com o preferido a que
remete como primeiro de `termos_localizados`. Termo sem casamento exato SHALL seguir a consulta
de similaridade, sem recomendação. A recomendação MUST NOT preencher `aceite_ReT`.

#### Scenario: Termo preferido
- **WHEN** `ontology` casa com um descritor preferido do instrumento
- **THEN** `recomendacao` é `descritor`, e `termos_localizados` traz o rótulo e o instrumento

#### Scenario: Termo não preferido
- **WHEN** `contexto de aprendizaje` casa com o termo não preferido que remete a `Ambiente
  educacional` na UNESCO
- **THEN** `recomendacao` é `sinônimo`, `termos_localizados` começa por `Ambiente educacional
  (unesco)`, e `aceite_ReT` fica vazio

#### Scenario: Sem casamento exato
- **WHEN** a busca devolve só `learning environments` para `learning environment`
- **THEN** `recomendacao` fica vazia, o resultado da similaridade vai para `termos_localizados`,
  e `aceite_ReT` fica vazio

### Requirement: Forma do termo no instrumento registrada
A recomendação SHALL usar só a forma (preferido ou não preferido) que a resposta do serviço
informa. Quando o serviço não distingue a forma, o casamento exato MUST NOT gerar
recomendação: o rótulo vai para `termos_localizados`, e a forma MUST NOT ser inferida.

#### Scenario: Serviço informa a forma
- **WHEN** a resposta identifica o termo encontrado como não preferido
- **THEN** `recomendacao` é `sinônimo`

#### Scenario: Serviço não informa
- **WHEN** a resposta não distingue termo preferido de não preferido
- **THEN** `recomendacao` fica vazia, e `termos_localizados` traz o rótulo, com o instrumento

### Requirement: Termo sem casamento exato consulta a similaridade
Termo sem casamento exato SHALL ser submetido à consulta por prefixo do serviço
(`suggestDetails`), com o termo inteiro, no mesmo endereço resolvido. Os itens devolvidos,
um ou vários, SHALL ir para `termos_localizados`, cada um com o instrumento; da entrada não
preferida, vai o preferido a que ela remete. A similaridade MUST NOT gerar recomendação nem
preencher `aceite_ReT`.

#### Scenario: Item único
- **WHEN** `teaching method` não casa exatamente no ERIC, e `suggestDetails` devolve só `Teaching Methods`
- **THEN** `termos_localizados` traz `Teaching Methods (eric)`, e `recomendacao` fica vazia

#### Scenario: Item único por entrada não preferida
- **WHEN** o único item devolvido casa pela entrada não preferida `Self teaching methods`, que remete a `Self instruction`
- **THEN** `termos_localizados` traz o preferido `Self instruction`, com o instrumento, e
  `recomendacao` fica vazia

#### Scenario: Item único com o termo no meio do rótulo
- **WHEN** o único item devolvido para `ambiente educacional` é o preferido `Organização do Ambiente Educacional`
- **THEN** o item vai para `termos_localizados`, a conferir pelo ReT, e `recomendacao` fica vazia

#### Scenario: Sem sugestão
- **WHEN** `suggestDetails` não devolve item
- **THEN** o instrumento não acrescenta termo; sem termo de instrumento algum,
  `termos_localizados` é `["sem sugestões"]`

#### Scenario: Candidato não classifica o termo
- **WHEN** o termo só tem sugestões e `aceite_ReT` está vazio
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

### Requirement: Vários itens não geram recomendação
Com mais de um item devolvido pela consulta por prefixo, o cliente MUST NOT escolher entre
eles para recomendar: todos SHALL ir para `termos_localizados`, sem repetição, em ordem de
semelhança com o termo buscado, e `recomendacao` fica vazia. O item mais próximo SHALL ser
registrado em `termo_recomendado`, e só é adotado com `aceite_ReT = true`, que é a decisão do
ReT.

#### Scenario: Vários itens
- **WHEN** `suggestDetails` devolve `Self instruction`, `Teaching method innovations` e `Teaching methods` para `teaching method` na UNESCO
- **THEN** `recomendacao` fica vazia, e `termos_localizados` traz os três, cada um com
  `(unesco)`, do mais ao menos semelhante ao termo buscado

### Requirement: Sugestão de similaridade registrada
Termo consultado SHALL ter `termos_localizados` não vazio: com descritor, só o descritor; sem
descritor, o que os instrumentos devolveram, ou `["sem sugestões"]`.

#### Scenario: Casamento exato
- **WHEN** `ontology` casa exatamente com um descritor do instrumento
- **THEN** a consulta por prefixo não é feita, e `termos_localizados` traz só o descritor

#### Scenario: Nada devolvido
- **WHEN** nenhum instrumento devolve casamento nem sugestão para o termo
- **THEN** `termos_localizados` é `["sem sugestões"]`, e o script preenche `aceite_ReT = true`

### Requirement: Inclusão de termo no quadro
A inclusão e a retirada de termo no quadro SHALL ser ato do pesquisador, ou do agente com
autorização expressa dele, salvo as duas ações automáticas do `termos validar --gravar`:
incluir o candidato mais próximo numa célula pendente de idioma (requisito "Sugestão dos
instrumentos para célula pendente") e retirar as ocorrências duplicadas (requisito "Precedência
e remoção da duplicata"). Fora dessas, `termos validar` MUST NOT incluir nem retirar
termo do quadro; a substituição pelo termo adotado e a mudança de linha seguem o requisito
"Gravação aplica as ações sobre o quadro". Sem `--gravar`, o `.md` MUST NOT ser alterado.

#### Scenario: Inclusão não autorizada
- **WHEN** se executa `termos validar` sem `--gravar` com candidato para uma célula pendente
- **THEN** nenhum termo é acrescentado ao quadro, e o `.md` permanece idêntico

#### Scenario: Inclusão automática na célula pendente
- **WHEN** se executa `termos validar --gravar` com candidato que não recria duplicata numa
  célula pendente de idioma
- **THEN** o candidato mais próximo entra na célula, e o quadro é gravado

#### Scenario: Listagem não toca o protocolo
- **WHEN** se executa `termos validar` sem `--gravar`, com ações sobre o quadro
- **THEN** o protocolo fica idêntico, e as ações aparecem na listagem como o que o próximo
  `--gravar` aplica

### Requirement: Dois comandos do controle terminológico
O passo SHALL ter dois comandos. `termos validar` SHALL executar a etapa 1, do quadro completo
(consistência do quadro, padronização da forma e completude de idiomas), a listagem e a
sugestão de versão nas células pendentes de idioma (requisito "Sugestão dos instrumentos para
célula pendente"), e para isso SHALL consultar os instrumentos, sem revalidar termo já no
quadro nem termo congelado. Sem `--gravar`, MUST NOT alterar arquivo. Com `--gravar`, SHALL
sincronizar o registro com o quadro, adotar o termo recomendado com `aceite_ReT = true`,
incluir na célula pendente o candidato mais próximo, retirar as duplicatas, aplicar ao quadro
as ações decorrentes do registro e regenerar as STRs. `termos buscar` SHALL executar a etapa 2,
dos vocabulários controlados (busca de descritor e sinônimo, termos em outros idiomas), e, com
`--gravar`, só sem pendência na etapa 1; ele grava só o registro e MUST NOT editar o protocolo
nem imprimir a listagem de `termos validar`. Sem opção, `termos buscar` SHALL só listar, sem
rede e sem gravar. Nenhum dos dois MUST exigir sigla de instrumento.

#### Scenario: Sem parâmetro
- **WHEN** se executa `termos validar` com célula pendente de idioma
- **THEN** a saída traz as pendências sobre o registro vigente, inclusive as da etapa 1,
  consulta os instrumentos só para a célula pendente e não altera arquivo algum

#### Scenario: Sem célula pendente
- **WHEN** se executa `termos validar` e não há célula pendente de idioma
- **THEN** nenhuma requisição de rede é feita e nenhum arquivo é alterado

#### Scenario: Listar explícito
- **WHEN** se executa `termos validar --listar`
- **THEN** o resultado é o mesmo da execução sem parâmetro

#### Scenario: Sincronizar sem busca
- **WHEN** o quadro ganhou `taxonomia` e perdeu `taxonomias`, e se executa `termos validar
  --gravar`
- **THEN** a tabela de `taxonomia` entra no registro aguardando consulta, a de `taxonomias`
  sai, as células pendentes são consultadas, e a listagem recomenda `termos buscar --gravar`
  para a busca dos termos do quadro

#### Scenario: Gravar
- **WHEN** se executa `termos buscar --gravar` e a etapa 1 não tem pendência
- **THEN** os termos sem consulta são consultados e o registro é gravado; o protocolo não é
  editado, a listagem de `termos validar` não é impressa, e a saída termina com o resumo e a
  indicação de `termos validar`

#### Scenario: Buscar com pendência na etapa 1
- **WHEN** se executa `termos buscar --gravar` e a célula `en` de "Termos sinônimos ou
  relacionados" do CT1 está vazia, com termo em `pt` na mesma linha
- **THEN** nenhuma requisição é feita, o registro e o protocolo ficam idênticos, a saída
  nomeia a célula pendente e diz que a etapa 2 aguarda a decisão do ReT, sem a listagem de
  `termos validar`, e o código é REPROVADO

### Requirement: Listagem só das pendências
A listagem SHALL trazer uma linha de resumo e só o que está pendente, organizado por bloco
de verificação, depois por CT, depois por termo (com o idioma), com cada ocorrência
acompanhada da sugestão. Os blocos SHALL ser: 1, consistência do quadro (o que reprova no
quadro, as células pendentes de idioma e as propostas de padronização); 2, sincronia do
registro (a dessincronia); 3, validação nos instrumentos (os termos aguardando consulta, os
aceites a dar, a validação manual, os congelados em instrumento retirado, os termos a
adotar, as ações sobre o quadro e os candidatos em outros idiomas). O bloco sem ocorrência
MUST NOT aparecer. A célula pendente SHALL ficar sob o nó da linha e do idioma, com os termos
nativos da linha. A ocorrência que não se localiza num CT SHALL ficar no nível geral. De cada termo, SHALL mostrar só o primeiro dos termos localizados, com a
contagem dos demais, que ficam no registro. Sem pendência, SHALL dizer "Nada pendente".

#### Scenario: Termo sem pendência
- **WHEN** um termo tem consulta e aceite, e a linha dele confere com a recomendação
- **THEN** o termo não aparece na listagem

#### Scenario: Parecer a dar com várias sugestões
- **WHEN** `educational` está sem aceite, com várias sugestões no registro
- **THEN** a listagem mostra o termo com a primeira sugestão e a contagem das demais, e a
  lista inteira continua no registro

#### Scenario: Sigla recusada
- **WHEN** se executa `termos validar unesco`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Ocorrência por bloco, CT e termo
- **WHEN** `tesauro` está no CT1 em `pt` e em `es`, ambos ausentes do registro
- **THEN** a listagem traz, no bloco 2, o CT1 e, sob ele, os nós `'tesauro' (pt)` e
  `'tesauro' (es)`, cada um com a dessincronia e a sugestão de `termos validar --gravar` e,
  depois, `termos buscar --gravar`

#### Scenario: Célula pendente de idioma listada
- **WHEN** a célula `es` de "Termos sinônimos ou relacionados" do CT2 está vazia e a de `pt`
  traz `educacional`
- **THEN** a listagem traz, no bloco 1 e sob o CT2, o nó da linha com `educacional` e `es`, e
  a célula vazia com as saídas (versão ou marcador) e as sugestões, e declara que a completude
  é conferida por célula

### Requirement: Registro por termo em TOML
O registro SHALL ser um único TOML, no caminho de `[dados] validacao`, com uma tabela
`[[termos]]` por termo do quadro, identificada por `faceta`, `idioma` e `termo_informado`. Os
campos do script SHALL ser `consultado_em`, `recomendacao`, `termos_localizados` e
`termo_recomendado`; os do pesquisador, `aceite_ReT` e `termo_adotado`. `aceite_ReT` SHALL ser
booleano, e a ausência significa sem decisão. A leitura SHALL aceitar o layout anterior e
convertê-lo em memória: `termo` → `termo_informado`, `termos_recomendados` →
`termos_localizados`, `parecer_ReT = ok`/`não` → `aceite_ReT = true`/`false`, e valor vazio →
ausente; o primeiro `--gravar` SHALL regravar o arquivo no layout novo, preservando os demais
campos. Nome antigo e nome novo na mesma tabela, campo desconhecido, campo retirado
(`instrumento`, `termo_encontrado`, `encontrados`), identificação ausente ou chave repetida
MUST reprovar, nomeando a tabela.

#### Scenario: Termo com descritor
- **WHEN** `teaching methods` (FCT3, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela traz `termos_localizados = ["Teaching methods (unesco)"]`,
  `recomendacao = "descritor"`, `termo_recomendado = "Teaching methods"` e `consultado_em`,
  `aceite_ReT` ausente e `termo_adotado = ""`

#### Scenario: Termo aguardando consulta
- **WHEN** um termo do quadro ainda não foi consultado
- **THEN** a tabela existe só com `faceta`, `idioma` e `termo_informado`, e a ausência de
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

#### Scenario: Layout anterior migrado
- **WHEN** uma tabela traz `termo`, `termos_recomendados` e `parecer_ReT = "ok"`
- **THEN** a leitura os aceita como `termo_informado`, `termos_localizados` e
  `aceite_ReT = true`, e o `--gravar` seguinte regrava a tabela no layout novo

#### Scenario: Nome antigo e nome novo juntos
- **WHEN** a mesma tabela traz `termo` e `termo_informado`
- **THEN** a leitura reprova, nomeando a tabela e os dois nomes

### Requirement: Termos localizados com o instrumento
`termos_localizados` SHALL ser uma lista de termos, cada um com o instrumento que o devolveu
entre parênteses, gravada antes de `recomendacao`; com recomendação, o primeiro é o termo
recomendado, e os demais vão do mais ao menos semelhante ao termo buscado, pela grafia. Sem
nada devolvido, a lista é `["sem sugestões"]`, e o script SHALL preencher `aceite_ReT = true`
quando ele estiver ausente e a lista for `["sem sugestões"]`. Na tabela de termo consultado,
`termo_adotado` SHALL ser gravado mesmo vazio, e `aceite_ReT` só quando houver decisão.

#### Scenario: Termo sem sugestões
- **WHEN** nenhum instrumento devolve casamento nem sugestão para o termo consultado
- **THEN** a tabela traz `termos_localizados = ["sem sugestões"]` e `aceite_ReT = true`,
  preenchido pelo script, sem sobrescrever aceite já dado

#### Scenario: Ordem por semelhança
- **WHEN** a UNESCO sugere `Self instruction`, `Teaching method innovations` e `Teaching
  methods` para `teaching method`
- **THEN** a lista vai na ordem `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)`, `Self instruction (unesco)`

#### Scenario: Campos do pesquisador visíveis
- **WHEN** um termo foi consultado e o ReT ainda não deu aceite
- **THEN** a tabela traz `termo_adotado = ""` e não traz `aceite_ReT`

### Requirement: Registro sincronizado com o quadro
O registro SHALL ter exatamente uma tabela por termo do quadro corrente, sem termo a mais
nem a menos. `termos validar --gravar` SHALL regravá-lo a partir do quadro, sem revalidar os
termos já registrados, preservando os campos das chaves que permanecem; as células pendentes
de idioma são consultadas pelo requisito "Sugestão dos instrumentos para célula pendente".
`termos buscar --gravar` SHALL gravar o registro sincronizado depois da consulta. `documentos
validar` e a fase de consistência MUST reprovar o registro dessincronizado, nomeando os
termos que faltam e os que sobram, e a listagem SHALL recomendar `termos validar --gravar`
para a sincronização e `termos buscar --gravar` para a busca efetiva. A tabela sem termo no
quadro que é variante de caixa ou de número de um termo do quadro SHALL ser relatada como tal.

#### Scenario: Termo acrescentado ao quadro
- **WHEN** o pesquisador inclui `learning design` na FCT3 em `en` e roda `termos validar --gravar`
- **THEN** a tabela do termo é criada aguardando consulta, e nenhuma requisição é feita para
  ele

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `ontologias` da FCT1 em `pt` e roda `termos validar --gravar`
- **THEN** a tabela do termo sai do registro, com o aceite que tivesse, sem histórico

#### Scenario: Registro dessincronizado
- **WHEN** o quadro foi editado e o registro não foi regravado
- **THEN** `documentos validar` reprova, nomeando cada termo ausente do registro e cada
  tabela sem termo no quadro, e `termos validar` lista a mesma divergência sob o termo, com a
  sugestão dos dois comandos

#### Scenario: Variante do termo do quadro
- **WHEN** o registro tem `taxonomias` e o quadro, `taxonomia`, na mesma faceta e idioma
- **THEN** a listagem diz que `taxonomias` é variante de `taxonomia` e que a consulta de um
  não vale para o outro

#### Scenario: Campos preservados
- **WHEN** a sincronização regrava o registro e um termo que permanece tem `aceite_ReT = true`
- **THEN** o aceite e os campos do script desse termo ficam idênticos

### Requirement: Precedência entre instrumentos
Os instrumentos `Automático` planejados para o termo SHALL ser consultados na ordem da tabela
do protocolo, e a consulta SHALL parar no primeiro que devolva o termo como descritor.
Sem descritor em nenhum, todos SHALL ser consultados e o que cada um devolveu SHALL ir para
`termos_localizados`, com o instrumento, e o pesquisador decide.

#### Scenario: Descritor no primeiro instrumento
- **WHEN** `educational environment` (FCT4, en) é preferido na UNESCO, que precede a ERIC
- **THEN** a ERIC não é consultada para o termo, e a tabela traz o resultado da UNESCO

#### Scenario: Descritor só no segundo
- **WHEN** a UNESCO devolve só sugestões para `educational practices` e a ERIC o devolve como
  preferido `Educational Practices`
- **THEN** `termos_localizados = ["Educational Practices (eric)"]`, `recomendacao =
  "descritor"`, e as sugestões da UNESCO não entram na tabela

#### Scenario: Nenhum descritor
- **WHEN** nem a UNESCO nem a ERIC devolvem `instructional technique` como preferido
- **THEN** os dois são consultados e `termos_localizados` lista o que cada um devolveu, com o
  instrumento, ou `["sem sugestões"]` se nenhum devolveu nada

### Requirement: Termo consultado fica congelado
Termo com `consultado_em` MUST NOT ser revalidado por `termos buscar --gravar` nem por
`termos validar`, com ou sem aceite. O termo nativo pode ser usado como origem de sugestão
para uma célula pendente, sem que o resultado seja gravado para ele. A reconsulta SHALL ser
pedida pelo pesquisador ao apagar os campos do script da tabela. Mudança no `Caminho` ou na
tabela de instrumentos MUST NOT reabrir termo. O congelado com resultado de instrumento que
deixou de ser planejado para ele SHALL ser relatado na listagem; o que o registro não permite
detectar SHALL ser declarado como limite na ajuda do comando.

#### Scenario: Termo já consultado
- **WHEN** `teaching methods` tem `consultado_em` e se roda `termos buscar --gravar`
- **THEN** nenhuma requisição é feita para ele e a tabela fica idêntica

#### Scenario: Reconsulta pedida
- **WHEN** o pesquisador apaga `consultado_em`, `recomendacao`, `termos_localizados` e
  `termo_recomendado` de um termo
- **THEN** o `termos buscar --gravar` seguinte consulta o termo de novo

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

### Requirement: Domínio da recomendação e do aceite
`recomendacao` SHALL admitir só `descritor`, `sinônimo` ou vazio, e é preenchida pelo script.
`aceite_ReT` SHALL ser booleano, com a ausência significando sem decisão, e é preenchido pelo
pesquisador. Valor de `aceite_ReT` que não seja booleano, ou `recomendacao` fora do domínio,
MUST reprovar em `termos validar` e em `documentos validar`, nomeando o termo e o valor. O
script MUST NOT recomendar termo livre.

#### Scenario: Parecer fora do domínio
- **WHEN** a tabela de `ontology` traz `aceite_ReT = "aceito"`
- **THEN** `documentos validar` reprova, nomeando o termo e os valores `true` e `false`

#### Scenario: Recomendação termo livre
- **WHEN** a tabela traz `recomendacao = "termo livre"`
- **THEN** a leitura reprova, nomeando os valores `descritor` e `sinônimo`

#### Scenario: Caixa diferente
- **WHEN** a tabela traz `aceite_ReT = "OK"`
- **THEN** a leitura reprova, porque o aceite é booleano e não admite texto

### Requirement: Termo adotado é ato do pesquisador
`termo_adotado` SHALL ser a forma aceita para o termo e MUST NOT ser preenchido pelo script,
salvo a adoção do `termo_recomendado` com `aceite_ReT = true` (requisito "Adoção do termo
recomendado com o aceite"). A substituição no quadro segue o requisito "Gravação aplica as
ações sobre o quadro".

#### Scenario: Ajuste anunciado
- **WHEN** `vocabulário controlado` tem `termo_adotado = "vocabulários controlados"` e o quadro
  ainda traz `vocabulário controlado`
- **THEN** a listagem sem `--gravar` mostra a ação "substituir 'vocabulário controlado' por
  'vocabulários controlados'" no CT1 pt, e nada é gravado

#### Scenario: Ajuste feito à mão no quadro
- **WHEN** o pesquisador troca `ontologias` por `ontologia` no quadro e roda `--gravar`
- **THEN** a tabela de `ontologias` sai e a de `ontologia` entra aguardando consulta

### Requirement: Termos em outros idiomas propostos
Com `termos buscar --gravar`, para cada termo consultado na execução com recomendação, e para
o termo livre da língua nativa consultado na execução, de que se admitem sinônimos nas
demais línguas, a fase de outros idiomas SHALL imprimir candidatos nos idiomas do quadro, a
partir das relações do termo e dos instrumentos `Automático` do idioma-alvo, com
identificador, tipo de relação, grupo sugerido e a forma em caixa baixa. Os candidatos MUST
NOT ser gravados no registro nem no protocolo, e o grupo sugerido MUST NOT ser "Termo livre".

#### Scenario: Candidatos impressos
- **WHEN** `fatores de rendimento escolar` é consultado no `termos buscar --gravar`
- **THEN** a saída traz os candidatos em `en` e `es`, com identificador, instrumento e grupo
  sugerido, e o registro não ganha tabela nem campo para eles

#### Scenario: Sinônimo do termo livre nativo
- **WHEN** `fator situacional`, termo livre em `pt`, é consultado no `termos buscar --gravar`
  sem recomendação
- **THEN** a fase de outros idiomas imprime os candidatos dele em `en` e `es`, sem sugerir
  "Termo livre"

#### Scenario: Termo livre não é sugerido
- **WHEN** a consulta não devolve relação nem casamento no idioma-alvo
- **THEN** a saída diz que não houve candidato, que a ausência é da consulta e não do
  conceito, e não sugere termo livre

#### Scenario: Listagem sem rede
- **WHEN** se executa `termos buscar` sem opção
- **THEN** nenhum candidato de outro idioma é listado, e nenhuma requisição é feita

### Requirement: Autoteste da sincronização, precedência e congelamento
O autoteste SHALL verificar a sincronização, a precedência com parada no primeiro descritor, o congelamento, o domínio de
recomendação e aceite, a linha esperada e que `termos buscar` sem opção não faz rede. Cada
regra MUST ter um caso que falha quando ela é desligada.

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
- **WHEN** `termos buscar` sem opção faz qualquer requisição
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Autoteste prova recomendação, aceite e linha
O autoteste SHALL verificar, sobre registros em memória, o domínio de `recomendacao` e de
`aceite_ReT`, a regra da linha esperada e a adoção do `termo_recomendado` com
`aceite_ReT = true`, com e sem recomendação: `true` + `descritor`, `true` + `sinônimo`,
`false`, aceite ausente e valor fora do domínio reprovado. Caso não verificado MUST fazer o
autoteste falhar.

#### Scenario: Parecer recusado tratado como aceito
- **WHEN** o autoteste dá a um termo `recomendacao = descritor` e `aceite_ReT = false`, e a
  linha calculada é `descritores`
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Adoção sem recomendação não verificada
- **WHEN** o autoteste deixa de adotar `termo_recomendado` com `aceite_ReT = true` e sem
  recomendação
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Gravação aplica as ações sobre o quadro
`termos validar --gravar` SHALL aplicar ao quadro do protocolo a substituição do termo pelo
`termo_adotado`, na mesma célula, e a mudança do termo para o fim da célula da linha
esperada. Na substituição, a tabela do registro SHALL ser transferida ao termo adotado, sem
nova consulta. As STRs SHALL ser regeneradas na mesma gravação, e só as linhas de tabela
alteradas mudam.

#### Scenario: Mudança de linha
- **WHEN** `teaching` está em "Termo livre" com `aceite_ReT = true` + `descritor`
- **THEN** o `--gravar` o leva para o fim de "Descritores correspondentes" do CT2 en, a STR2 é
  regenerada, e `documentos validar` deixa de reprovar o termo

#### Scenario: Substituição com transferência
- **WHEN** `vocabulário controlado` tem `aceite_ReT = true` e `termo_adotado =
  "vocabulários controlados"`
- **THEN** o quadro passa a trazer `vocabulários controlados` no lugar, e a tabela dele no
  registro mantém `consultado_em` e o aceite, com `termo_adotado` vazio, sem nova consulta

### Requirement: Ação que não se aplica fica a decidir à mão
O `--gravar` MUST NOT aplicar a substituição cujo termo adotado já conste do quadro no mesmo
idioma, nem escolher a linha do termo em "Descritores correspondentes" com `aceite_ReT =
false`;
SHALL listá-las como a decidir à mão, com o motivo.

#### Scenario: Termo adotado já no quadro
- **WHEN** `ontologia` tem `termo_adotado = "ontologias"` e `ontologias` já está no CT1 pt
- **THEN** o quadro e a tabela ficam como estão, e a listagem mostra a substituição como a
  decidir à mão, nomeando a linha em que `ontologias` está

#### Scenario: Parecer não em Descritores
- **WHEN** `ontology` está em "Descritores correspondentes" com `aceite_ReT = false`
- **THEN** o termo não é movido, e a listagem pede a escolha da linha

### Requirement: Sugestão para célula pendente de idioma
Para cada célula pendente de idioma, a listagem SHALL sugerir, sem rede, as tabelas do
registro em disco da mesma faceta e idioma sem termo no quadro, em caixa baixa, com o que a
consulta delas registrou e o aviso de que saem do registro no próximo `--gravar`. Sem tabela
assim, nenhum termo é sugerido pelo registro. Os candidatos dos instrumentos, que exigem
rede, seguem o requisito "Sugestão dos instrumentos para célula pendente".

#### Scenario: Sugestão do registro
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do CT2 está vazia e o registro
  tem a tabela de `educational` (FCT2, en) sem termo no quadro
- **THEN** a listagem sugere `educational` sob a célula, com o aviso

#### Scenario: Tabela de outro idioma
- **WHEN** a tabela sem termo no quadro é de `es`
- **THEN** ela não é sugerida para a célula `en`

### Requirement: Sugestão dos instrumentos para célula pendente
`termos validar` SHALL consultar os instrumentos a partir dos termos nativos da linha de cada
célula pendente de idioma e imprimir os candidatos no idioma da célula, em caixa baixa, com o
instrumento. Sem `--gravar`, MUST NOT alterar arquivo. Com `--gravar`, SHALL incluir na célula
o candidato mais próximo que não recrie duplicata; sem candidato, a célula continua pendente.
A consulta de sugestão é só para célula pendente e usa o termo nativo como origem, sem gravar
resultado para ele: `termos validar` MUST NOT revalidar termo já no quadro nem termo
congelado. `termos sugerir` SHALL manter a mesma consulta sem gravar e MUST NOT ser combinado
com `--gravar`.

#### Scenario: Sugestão dos instrumentos
- **WHEN** se executa `termos validar` com a célula `en` pendente
- **THEN** a saída traz, sob a célula, os candidatos em `en` a partir de cada termo nativo da
  linha, e o registro e o protocolo ficam idênticos

#### Scenario: Inclusão do candidato com gravar
- **WHEN** se executa `termos validar --gravar` com a célula `en` pendente e um candidato que
  não recria duplicata
- **THEN** o candidato mais próximo entra na célula, e o protocolo é gravado

#### Scenario: Célula não pendente não é consultada
- **WHEN** a célula `en` já tem termo
- **THEN** nenhuma requisição é feita para completá-la

#### Scenario: Sugerir com gravar
- **WHEN** se executa `termos sugerir --gravar`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

### Requirement: Quadro na forma sem flexão
O quadro SHALL priorizar a forma sem flexão. O plural MUST NOT ser exigido no quadro: é
derivado por base, na composição de cada base, e a sincronia dos
procedimentos com o quadro é conferida por `documentos validar`, e não por `termos validar`.
A substituição do termo do quadro por um termo adotado que é só o plural dele MUST NOT ser
aplicada; a listagem SHALL relatá-la como dispensada.

#### Scenario: Plural derivado por base
- **WHEN** o CT1 pt traz `taxonomia`
- **THEN** `termos validar` não pede `taxonomias`, e a forma plural, quando a base a usa, sai
  da composição da base

#### Scenario: Procedimento defasado
- **WHEN** o procedimento de uma base difere da geração
- **THEN** a defasagem é relatada por `documentos validar`, e a listagem de `termos validar`
  não a traz

#### Scenario: Termo adotado no plural
- **WHEN** `ontologia` está no quadro com `termo_adotado = "ontologias"`
- **THEN** o `--gravar` não substitui o termo, e a listagem relata a substituição dispensada

### Requirement: Quadro em caixa baixa
O quadro SHALL priorizar o registro dos termos em caixa baixa. O termo adotado pelo script,
a substituição aplicada ao quadro e as sugestões de termo (do registro, dos instrumentos e do
`--versao`) SHALL vir em caixa baixa, preservando sigla e palavra com maiúscula interna. O
rótulo do instrumento SHALL ser mostrado como foi devolvido, ao lado da forma em caixa baixa.

#### Scenario: Descritor com maiúscula adotado
- **WHEN** o aceite é `true` e o termo recomendado é `Método de enseñanza (unesco)`
- **THEN** o termo adotado é `método de enseñanza`

#### Scenario: Sigla preservada
- **WHEN** o candidato devolvido é `Ponte TR`
- **THEN** a forma em caixa baixa sugerida é `ponte TR`

### Requirement: Autoteste da listagem por termo e da busca separada
O autoteste SHALL verificar, sobre cópias, que `termos validar --gravar` não consulta termo já
registrado nem termo fora de célula pendente de idioma e que `termos buscar --gravar` é
travado no mesmo estado; que a ocorrência fica sob o bloco, o CT e o termo; que a sugestão do
registro filtra o idioma; que `termos sugerir` não grava; que a substituição pelo plural é
dispensada; e que o termo adotado vem em caixa baixa. Cada regra MUST ter um caso que falha
quando ela é desligada.

#### Scenario: Sincronização com requisição
- **WHEN** `termos validar` revalida um termo, em vez de consultar só a célula pendente de
  idioma
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Dispensa desligada
- **WHEN** a regra que reconhece o plural do termo do quadro é desligada
- **THEN** o caso de contraprova mostra a substituição aplicada, e o autoteste a distingue

#### Scenario: Caixa baixa desligada
- **WHEN** a adoção grava o termo recomendado com maiúsculas
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Reconsulta da tabela anterior ao casamento pela forma base
A tabela consultada sem recomendação, cujo termo recomendado é variante de número do termo,
SHALL ser apontada na listagem para reconsulta, que é ato do pesquisador.

#### Scenario: Consulta anterior à regra
- **WHEN** `tesauro` foi consultado antes da regra, sem recomendação, com `tesauros (tbci)`
  entre os termos localizados
- **THEN** a listagem aponta, no bloco 1, a reconsulta (apagar os campos do script e rodar
  `termos buscar --gravar`)

### Requirement: Termo adotado que já consta do mesmo CT
A substituição do termo pelo termo adotado, e a adoção do termo recomendado, MUST NOT ser
propostas nem aplicadas quando o termo adotado já consta do mesmo CT, no mesmo idioma. O termo
fica, e vale o movimento para a linha esperada. Em outro CT, a
substituição SHALL ficar a decidir à mão (atribuição única).

#### Scenario: Sinônimo com o descritor no quadro
- **WHEN** `técnica de enseñanza` (CT3, es) tem `aceite_ReT = true`, recomendação `sinônimo` e termo
  recomendado `Método de enseñanza`, que já está em "Descritores correspondentes" do CT3 es
- **THEN** a listagem não propõe substituição nem a deixa a decidir à mão, e o termo fica em
  "Termos sinônimos ou relacionados"

#### Scenario: Termo adotado de outro CT
- **WHEN** o termo adotado já consta de outro CT, no mesmo idioma
- **THEN** a substituição não é aplicada e fica a decidir à mão

### Requirement: Reprovação da consistência do quadro bloqueia a etapa 2
A reprovação da consistência que depende só do quadro (repetição, duplicata, linha única e
atribuição única) MUST ser pendência da etapa 1 e impedir a etapa 2 do `--gravar`. A que
depende do registro (dessincronia e divergência estrita), que a etapa 2 corrige, a divergência
só relatada e a padronização MUST NOT bloquear.

#### Scenario: Consistência reprovada
- **WHEN** um termo consta de duas linhas do mesmo CT e idioma e se executa `termos buscar
  --gravar`
- **THEN** nenhuma requisição é feita, nada é gravado, e o código é REPROVADO

#### Scenario: Duplicata reprovada
- **WHEN** a mesma forma consta em dois idiomas do mesmo CT e se executa `termos buscar
  --gravar`
- **THEN** nenhuma requisição é feita, nada é gravado, e o código é REPROVADO

#### Scenario: Versão recém-incluída
- **WHEN** o ReT inclui uma versão nova na célula `en` de um CT, o registro ainda não tem a
  tabela dela e se executa `termos buscar --gravar`
- **THEN** a dessincronia não bloqueia, a etapa 2 corre e a versão é consultada

#### Scenario: Padronização não bloqueia
- **WHEN** a única observação da etapa 1 é a proposta de `ontologia` para `ontologias`
- **THEN** o `--gravar` executa a etapa 2

## REMOVED Requirements

### Requirement: Termo recomendado adotado com o parecer ok
**Reason**: a adoção passa a ser comandada por `aceite_ReT` booleano e pelo
`termo_recomendado` calculado, inclusive quando não há recomendação; o texto antigo exigia
`parecer_ReT = ok` e recomendação preenchida.
**Migration**: ver "Adoção do termo recomendado com o aceite"; a leitura converte
`parecer_ReT = ok` em `aceite_ReT = true`, e o `--gravar` recalcula `termo_recomendado`.

## ADDED Requirements

### Requirement: Adoção do termo recomendado com o aceite
Com `aceite_ReT = true` e `termo_adotado` vazio, `termos validar --gravar` SHALL adotar
`termo_recomendado`, sem o instrumento, quando a forma dele difere da de `termo_informado`
pela normalização, haja ou não `recomendacao`. A listagem sem `--gravar` SHALL anunciar o que
será adotado. Com `aceite_ReT = false` ou ausente, nada SHALL ser adotado. O script MUST NOT
sobrescrever `termo_adotado` preenchido.

#### Scenario: Adoção do termo recomendado
- **WHEN** o ReT preenche `aceite_ReT = true` em `técnica de enseñanza`, com `recomendacao =
  "sinônimo"` e lista começada por `Método de enseñanza (unesco)`, e deixa `termo_adotado`
  vazio
- **THEN** o `--gravar` seguinte grava `termo_adotado = "Método de enseñanza"`, e a listagem
  mostra a ação de substituir o termo no quadro; termo adotado já preenchido não é
  sobrescrito

#### Scenario: Sugestão mais próxima adotada
- **WHEN** `taxonomia` tem `aceite_ReT = true`, nenhuma recomendação e `termo_recomendado =
  "taxonomias"`
- **THEN** o `--gravar` adota `taxonomias`, porque o aceite escolheu a sugestão mais próxima

#### Scenario: Aceite falso não adota
- **WHEN** `taxonomia` tem `aceite_ReT = false` e `termo_recomendado` diferente do termo
- **THEN** nada é adotado, e o quadro mantém `taxonomia`

#### Scenario: Forma igual à do termo
- **WHEN** `ontology` tem `aceite_ReT = true`, `recomendacao = "descritor"` e a lista
  `["Ontology (unesco)"]`
- **THEN** nada é adotado, porque a forma recomendada só difere do termo pela caixa

### Requirement: Termo recomendado calculado
`termo_recomendado` SHALL ser o rótulo, sem o instrumento, mais próximo de `termo_informado`
entre os itens de `termos_localizados`. Com `recomendacao` preenchida, SHALL ser o primeiro
item, que é o termo recomendado, ainda que a lista traga item de consulta anterior; as
sugestões por prefixo não entram no grupo. Sem recomendação, SHALL considerar todos os itens.
Sem sugestões, SHALL ser o próprio `termo_informado`. O `--gravar` SHALL recalcular e regravar
o campo.

#### Scenario: Vários itens sem recomendação
- **WHEN** `termos_localizados` traz `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)` e `Self instruction (unesco)`, sem recomendação
- **THEN** `termo_recomendado` é o item mais próximo de `termo_informado` pela grafia

#### Scenario: Grupo da recomendação
- **WHEN** `recomendacao = "descritor"` e uma tabela anterior traz `Ontology (unesco)` seguido
  de `Ontologies (eric)`
- **THEN** `termo_recomendado` é `Ontology`, e `Ontologies` não é escolhido

#### Scenario: Sem sugestões
- **WHEN** `termos_localizados = ["sem sugestões"]`
- **THEN** `termo_recomendado` é o próprio `termo_informado`

### Requirement: Duplicata no CT
A mesma forma MUST NOT constar mais de uma vez do mesmo CT. A comparação SHALL usar a forma
normalizada, sem acento, quando as ocorrências estão no mesmo idioma, e SHALL preservar o
acento quando estão em idiomas diferentes: a grafia que só difere no acento é outra forma. A
duplicata MUST reprovar na etapa 1 e em `documentos validar`, nomeando o CT, a forma e as
células. A célula esvaziada pela retirada SHALL seguir a regra de completude de idiomas.

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da mesma linha do CT2 em `pt` e em `es`
- **THEN** a duplicata reprova, e o `--gravar` mantém a ocorrência de `pt` e retira a de `es`

#### Scenario: Acento distingue
- **WHEN** `taxonomia` está no `pt` e `taxonomía` no `es` do mesmo CT
- **THEN** não há duplicata

#### Scenario: Acento distingue na cadeia
- **WHEN** `taxonomia` está no `pt`, `taxonomia` no `es` e `taxonomía` no `es` do mesmo CT
- **THEN** há duplicata só entre as duas formas iguais, e o `--gravar` retira a ocorrência
  intermediária e mantém as duas pontas, que o acento distingue

#### Scenario: Duplicata bloqueia a etapa 2
- **WHEN** há duplicata no quadro e se executa `termos buscar --gravar`
- **THEN** nenhuma requisição é feita, nada é gravado, e o código é REPROVADO

### Requirement: Precedência e remoção da duplicata
O sobrevivente SHALL ser o da linha "Descritores correspondentes", senão o da linha "Termos
sinônimos ou relacionados", senão o da linha "Termo livre"; dentro da linha, o do idioma
nativo antes dos demais; persistindo empate, a primeira ocorrência. `termos validar --gravar`
SHALL retirar as demais ocorrências do quadro, mesmo com a etapa 1 reprovada por duplicata, e
revalidar; as demais reprovações da etapa 1 continuam bloqueando a edição do protocolo.

#### Scenario: Descritor antes da linha
- **WHEN** `ambiente educacional` está em "Termos sinônimos ou relacionados" no `pt` e em
  "Descritores correspondentes" no `es` do CT4
- **THEN** a duplicata reprova, e o `--gravar` mantém a de `es` e retira a de `pt`

#### Scenario: Retirada com a etapa 1 reprovada por duplicata
- **WHEN** a única reprovação da etapa 1 é a duplicata e se executa `termos validar --gravar`
- **THEN** a duplicata é retirada, o quadro é gravado e a etapa 1 é revalidada

### Requirement: Autoteste das duplicatas e do termo recomendado
O autoteste SHALL verificar, sobre quadros e registros em memória, a precedência da remoção
de duplicata (linha antes de idioma), a comparação com e sem acento e o cálculo de
`termo_recomendado` (grupo da recomendação, sem recomendação e sem sugestões). Cada regra
MUST ter um caso que falha quando ela é desligada.

#### Scenario: Precedência desligada
- **WHEN** a remoção mantém a ocorrência de "Termos sinônimos ou relacionados" no lugar da de
  "Descritores correspondentes"
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Acento ignorado
- **WHEN** a comparação entre idiomas trata `taxonomia` e `taxonomía` como a mesma forma
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Termo recomendado fora do grupo
- **WHEN** com `recomendacao` preenchida, `termo_recomendado` deixa de ser o termo recomendado
- **THEN** o autoteste falha, nomeando o caso
