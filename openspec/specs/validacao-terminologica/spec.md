# validacao-terminologica Specification

## Purpose

Controlar o vocabulário do quadro terminológico em duas etapas: `termos validar` confere o
quadro (consistência, padronização da forma, completude de idiomas, sincronia do registro),
lista as pendências e, com `--gravar`, aplica ao protocolo as decisões do ReT; `termos buscar`
consulta os instrumentos de controle terminológico declarados no protocolo e grava o
resultado no registro da validação, para o parecer do ReT.

## Requirements

### Requirement: Instrumentos por faceta, lidos da seção do protocolo
Os instrumentos de validação SHALL ser lidos de "Instrumentos para controle terminológico",
em `[protocolo] controle_terminologico`, uma entrada `[[instrumentos]]` por instrumento, com
`sigla`, `instrumento`, `modo`, `caminho`, `idiomas` e `facetas`. As facetas de cada
instrumento são as do campo `facetas`, uma lista. O código MUST NOT fixar instrumento por idioma nem por faceta.

#### Scenario: Faceta com vários instrumentos
- **WHEN** o arquivo declara a faceta do domínio educacional nas entradas de `unesco`, `eric` e `brased`
- **THEN** os termos da faceta do domínio educacional são planejados para esses três instrumentos

#### Scenario: Instrumento retirado do protocolo
- **WHEN** uma faceta deixa de constar do campo `facetas` de um instrumento
- **THEN** nenhum termo dessa faceta é planejado para validação nele

#### Scenario: Seção ausente ou faceta sem linha
- **WHEN** a tabela não existe ou uma faceta do quadro não consta do campo `facetas` de nenhum
  instrumento
- **THEN** a conferência reprova, nomeando a faceta, e nenhum instrumento padrão é presumido

#### Scenario: Faceta inexistente na coluna FCTs
- **WHEN** o campo `facetas` traz uma grafia de faceta inexistente ou outra que não é faceta do protocolo
- **THEN** a leitura reprova, nomeando o instrumento e o valor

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

### Requirement: Autoteste do planejamento da validação
O autoteste SHALL verificar, sobre o protocolo e cópias alteradas, o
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
concorrência e sem nova tentativa automática, salvo a do erro de rede transitório (requisito
"Nova tentativa no erro de rede transitório"). As condições abaixo MUST interromper a
validação na mesma hora, sem consultar o termo seguinte, sem outra rota e sem outro
endereço, e o subcomando termina com o código FONTE_EXTERNA:

- erro de rede (o transitório, depois de esgotadas as novas tentativas);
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
- **WHEN** a primeira requisição falha por erro de rede que não é transitório
- **THEN** nenhuma segunda requisição é feita, e a saída tem o código FONTE_EXTERNA

#### Scenario: Termo interrompido
- **WHEN** a consulta de um termo é interrompida por fonte externa
- **THEN** a tabela do termo fica sem `consultado_em`, e o `termos buscar --gravar` seguinte o
  consulta

#### Scenario: Termo não localizado não é falha
- **WHEN** o instrumento responde normalmente sem o termo
- **THEN** o termo é registrado sem recomendação, com o que o instrumento devolveu em
  `termos_localizados`, e a validação continua

### Requirement: Erro de rede transitório
O cliente HTTP SHALL classificar como transitório só o erro de rede de conexão interrompida ou
de tempo esgotado: conexão reiniciada ou abortada pelo par, encerramento sem resposta, leitura
incompleta, EOF inesperado do TLS e tempo esgotado. Erro de DNS, conexão recusada, erro de
certificado, resposta HTTP diferente de 200, captcha e corpo fora do formato MUST NOT ser
classificados como transitórios.

#### Scenario: Reset é transitório
- **WHEN** a requisição falha porque o servidor reiniciou a conexão
- **THEN** a falha é de fonte externa, marcada como transitória

#### Scenario: Bloqueio não é transitório
- **WHEN** a requisição responde 429, 403, 5xx ou página de captcha, ou falha por DNS
- **THEN** a falha é de fonte externa, sem a marca de transitória

### Requirement: Nova tentativa no erro de rede transitório
Diante do erro transitório, a consulta ao TemaTres SHALL repetir a mesma requisição, no mesmo
endereço, até `[termos] novas_tentativas` vezes, esperando antes da k-ésima
`[termos] espera_nova_tentativa × 2^(k−1)`, acrescida de até 50 %, e avisando cada uma na
saída. Esgotadas, a falha MUST interromper como as demais, dizendo quantas novas tentativas
foram feitas. Falha não transitória MUST NOT ser repetida.

#### Scenario: Reset seguido de sucesso
- **WHEN** a requisição falha por conexão reiniciada pelo par e a nova tentativa responde 200
- **THEN** a consulta segue com a resposta, sem interromper, e a saída avisa a nova tentativa

#### Scenario: Reset persistente
- **WHEN** `[termos] novas_tentativas = 2` e as três requisições falham por conexão reiniciada
- **THEN** são feitas exatamente três requisições, com espera crescente entre elas, e a
  validação interrompe com FONTE_EXTERNA, a mensagem dizendo duas novas tentativas

#### Scenario: Bloqueio não é repetido
- **WHEN** a requisição responde 429
- **THEN** nenhuma nova tentativa é feita

#### Scenario: Novas tentativas desligadas
- **WHEN** `[termos] novas_tentativas = 0`
- **THEN** o erro de rede transitório interrompe na primeira requisição

### Requirement: Novas tentativas vêm da configuração
`[termos] novas_tentativas` SHALL ser inteiro de 0 a 2, e `[termos] espera_nova_tentativa`,
número finito positivo, em segundos. Valor ausente ou fora do domínio MUST reprovar a
configuração com CONFIGURACAO, nomeando a chave. O cliente injetado (autoteste) SHALL ficar
sem nova tentativa.

#### Scenario: Valor fora do domínio
- **WHEN** `[termos] novas_tentativas` é 3, negativo, fracionário ou texto, ou
  `[termos] espera_nova_tentativa` é zero, negativa ou texto
- **THEN** a configuração reprova com CONFIGURACAO, e a mensagem nomeia a chave

### Requirement: Manifesto na falha de fonte externa
Quando a consulta dos termos pendentes do `termos buscar --gravar` for interrompida por fonte
externa, o comando SHALL gravar, sob `[temporarios] pasta`, um arquivo Markdown
`consulta_manual_termos_<AAAAMMDD-HHMMSS>.md`, antes de terminar com FONTE_EXTERNA. O arquivo
MUST ser passivo: nenhuma requisição nova, nenhuma nova tentativa e nenhum navegador aberto; o
código de saída MUST continuar FONTE_EXTERNA. Somente o `termos buscar --gravar` grava esse
manifesto.

#### Scenario: Falha no terceiro termo
- **WHEN** o terceiro termo falha por erro de rede e os dois primeiros já foram gravados
- **THEN** o manifesto é gravado, nenhuma quarta requisição é feita, os dois primeiros
  continuam gravados e o comando termina com FONTE_EXTERNA

#### Scenario: Nenhuma falha
- **WHEN** todos os termos pendentes são consultados sem falha
- **THEN** nenhum manifesto é gravado

#### Scenario: Plano sem gravação
- **WHEN** `termos buscar` é executado sem `--gravar`
- **THEN** nenhuma requisição é feita e nenhum manifesto é gravado

#### Scenario: Outro comando que consulta
- **WHEN** `termos validar --gravar` ou `termos validar --versao` falha por fonte externa
- **THEN** nenhum manifesto de consulta manual é gravado

### Requirement: Conteúdo do manifesto
O cabeçalho SHALL nomear o comando, a data e hora, a causa, o termo e o instrumento
interrompidos, quantos termos foram gravados e quantos ficaram sem consulta. As requisições SHALL
vir com termo, faceta, idioma, instrumento, tarefa e URL; a interrompida primeiro, e as demais na
ordem em que o comando as faria. A consulta por prefixo (`suggestDetails`) SHALL aparecer como
alternativa para o caso de não haver casamento exato. Termo já gravado antes da interrupção MUST
NOT constar do arquivo.

#### Scenario: Requisição interrompida e seguintes
- **WHEN** a falha ocorre no terceiro termo
- **THEN** o manifesto traz a URL que falhou e os termos restantes, na ordem do quadro e da
  tabela de instrumentos, e não traz os termos já gravados

#### Scenario: Prefixo como alternativa
- **WHEN** o termo não tem casamento exato na consulta principal
- **THEN** o manifesto traz a consulta por prefixo como alternativa, sem apresentá-la como
  recomendação

### Requirement: Aviso de restrição no manifesto
Quando a causa da falha for HTTP 403, HTTP 429 ou captcha, o cabeçalho do manifesto SHALL dizer
que a execução manual só deve ocorrer depois de cessada a restrição.

#### Scenario: Bloqueio ou limite
- **WHEN** a falha é HTTP 429 ou captcha
- **THEN** o cabeçalho avisa que a execução manual só ocorre depois de cessada a restrição, e
  nenhuma nova tentativa é feita pelo comando

### Requirement: Falha ao gravar o manifesto
Se o manifesto não puder ser gravado, o comando SHALL terminar com FONTE_EXTERNA, nomear a causa
original e a falha ao gravar o arquivo, sem mascarar o erro original.

#### Scenario: Arquivo não pode ser gravado
- **WHEN** o arquivo não pode ser criado em `[temporarios] pasta`
- **THEN** o comando termina com FONTE_EXTERNA, nomeia a causa original e a falha do manifesto,
  e o registro já gravado permanece

### Requirement: Pausa entre requisições vem da configuração
A pausa entre requisições ao serviço TemaTres SHALL vir da chave `[termos] pausa` do
`config.toml`, em segundos, número finito não negativo. Valor ausente, não numérico ou
negativo MUST reprovar a configuração com CONFIGURACAO, nomeando a chave. `0` desliga a
pausa. A pausa MUST NOT alterar a regra de uma requisição por vez, nem a
nova tentativa do erro de rede transitório, que é a única.

#### Scenario: Pausa configurada
- **WHEN** `[termos] pausa = 3.0` e duas requisições são feitas em sequência
- **THEN** a segunda espera 3,0 s depois de a primeira terminar, e nenhuma requisição é feita
  em paralelo

#### Scenario: Pausa zero
- **WHEN** `[termos] pausa = 0`
- **THEN** as requisições são feitas em sequência sem espera, e a regra de uma por vez
  continua valendo

#### Scenario: Valor inválido
- **WHEN** `[termos] pausa` é negativa, texto ou ausente
- **THEN** a configuração reprova com CONFIGURACAO, e a mensagem nomeia a chave:
  `termos.pausa` quando ausente, `[termos] pausa` quando o valor é inválido

### Requirement: Planilha de validação nomeada pela configuração
O caminho e o nome do arquivo de termos, que guarda a consulta e a decisão de cada termo,
SHALL vir do `config.toml`, em `[protocolo] termos`.

#### Scenario: Arquivo de decisões
- **WHEN** a configuração é a do projeto
- **THEN** a recomendação da consulta e a decisão sobre o termo, com o aceite do ReT, ficam
  na mesma tabela do arquivo de termos (`[protocolo] termos`)

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[protocolo] termos`
- **THEN** o comando seguinte usa o caminho novo, sem alteração de código, e o caminho
  antigo não é lido

### Requirement: Linha do termo resulta da decisão do ReT
A linha esperada de um termo no QT SHALL ser calculada sobre a tabela desse termo, na faceta
e no idioma dele: `descritores`, se `aceite_ReT = true` e `classificacao_recomendada = descritor`;
`relacionados`, se `aceite_ReT = true` e `classificacao_recomendada = sinônimo`; senão **sem
recomendação**: `sugestão` e `sem sugestões` não impõem linha. A validação é completa quando há registro e todo termo do quadro tem aceite
ou é **só com sugestões** (consultado, com `classificacao_recomendada = sugestão`). O termo só com sugestões MUST NOT ser contado
como sem aceite: o aceite dele é opcional, `true` adota a sugestão, e `false` ou a ausência
mantêm o termo. Com a validação completa, termo em "Descritores correspondentes" sem linha
esperada `descritores`, e termo com linha esperada `descritores` fora dela, MUST reprovar em
`protocolo validar --termos`. Com a validação incompleta, essa divergência SHALL ser relatada, com o
número de termos sem aceite. Fora disso, a divergência SHALL ser relatada, e não reprovada.
Termo com `aceite_ReT = true` e sem recomendação, e termo só com sugestões, qualquer que seja o
aceite, em "Termo livre" ou em "Termos sinônimos ou relacionados", MUST NOT ser relatados: a
posição é do ReT.

#### Scenario: Descritor em um instrumento
- **WHEN** `ontology` (faceta dos artefatos de representação e organização do conhecimento, en) tem `classificacao_recomendada = descritor` e `aceite_ReT = true`
- **THEN** a linha esperada é "Descritores correspondentes"

#### Scenario: Descritor aceito fora da linha
- **WHEN** o mesmo termo está em "Termo livre" no quadro e todo termo do quadro tem aceite
- **THEN** `protocolo validar --termos` reprova, nomeando o termo e a linha esperada

#### Scenario: Validação incompleta
- **WHEN** algum termo do quadro ainda não tem aceite, e um termo está em "Descritores
  correspondentes" sem `aceite_ReT = true` + `descritor`
- **THEN** `protocolo validar --termos` não reprova por isso; relata a divergência como validação
  incompleta, e `termos validar` a lista na fase 1 como relatada

#### Scenario: Equivalente sem descritor
- **WHEN** `contexto de aprendizaje` tem `classificacao_recomendada = sinônimo` e `aceite_ReT = true`
- **THEN** a linha esperada é "Termos sinônimos ou relacionados", e a divergência é relatada
  sem reprovar

#### Scenario: Aceito sem recomendação
- **WHEN** `modelo conceitual` (faceta dos artefatos de representação e organização do conhecimento, pt) tem `aceite_ReT = true`, sem recomendação, e está
  em "Termos sinônimos ou relacionados"
- **THEN** nem `protocolo validar --termos` nem `termos validar` relatam o termo

#### Scenario: Sugestão recusada
- **WHEN** `contexto educacional` (faceta dos fatores situacionais, pt) só tem sugestões, `aceite_ReT = false`, e está
  em "Termos sinônimos ou relacionados"
- **THEN** nem `protocolo validar --termos` nem `termos validar` relatam o termo, e nada é adotado

#### Scenario: Sugestão sem aceite não deixa a validação incompleta
- **WHEN** o único termo do quadro sem aceite só tem sugestões
- **THEN** a validação é completa, e o termo não entra na contagem de termos sem aceite

#### Scenario: Parecer recusado
- **WHEN** `ontology` tem `classificacao_recomendada = descritor` e `aceite_ReT = false`
- **THEN** não há linha esperada, e, com a validação completa, o termo em "Descritores
  correspondentes" reprova

#### Scenario: Instrumento manual pendente
- **WHEN** `learning context` (faceta dos fatores situacionais, en) só tem instrumento `Manual` e a tabela dele não tem
  recomendação
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Proposta da máquina sem decisão
- **WHEN** `ontology` tem `classificacao_recomendada = descritor` e `aceite_ReT` vazio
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
Instrumento `Automático` SHALL ser consultado como serviço TemaTres, no endereço resolvido
do seu `Caminho`. Qualquer sigla MUST admitir modo `Automático`.

#### Scenario: Instrumento novo automático
- **WHEN** o protocolo acrescenta a linha `xyz` em modo `Automático` com `Caminho` de serviço TemaTres
- **THEN** a leitura aceita a linha, e os termos das facetas de `xyz` são planejados para consulta automatizada nesse endereço

#### Scenario: Os quatro instrumentos do protocolo
- **WHEN** `tbci`, `unesco`, `eric` e `brased` são declarados `Automático`
- **THEN** o protocolo é legível, e `termos buscar --gravar` consulta os quatro, na ordem da
  tabela, para os termos que os têm planejados

#### Scenario: Modo fora do domínio
- **WHEN** a coluna `Modo` traz `Semiautomático`
- **THEN** a leitura reprova, nomeando o instrumento e os valores admitidos `Manual` e `Automático`

### Requirement: Rótulo encontrado é proposto como descritor
Termo cujo rótulo casa exatamente com um termo **preferido** do instrumento SHALL receber
`classificacao_recomendada = descritor`, com o rótulo como primeiro de `termos_localizados`. Rótulo que casa
com termo **não preferido** SHALL receber `classificacao_recomendada = sinônimo`, com o preferido a que
remete como primeiro de `termos_localizados`. Termo sem casamento exato SHALL seguir a consulta
de similaridade, sem recomendação de linha. A recomendação MUST NOT preencher `aceite_ReT`.

#### Scenario: Termo preferido
- **WHEN** `ontology` casa com um descritor preferido do instrumento
- **THEN** `classificacao_recomendada` é `descritor`, e `termos_localizados` traz o rótulo e o instrumento

#### Scenario: Termo não preferido
- **WHEN** `contexto de aprendizaje` casa com o termo não preferido que remete a `Ambiente
  educacional` na UNESCO
- **THEN** `classificacao_recomendada` é `sinônimo`, `termos_localizados` começa por `Ambiente educacional
  (unesco)`, e `aceite_ReT` fica vazio

#### Scenario: Sem casamento exato
- **WHEN** a busca devolve só `learning environments` para `learning environment`
- **THEN** `classificacao_recomendada` é `sugestão`, o resultado da similaridade vai para
  `termos_localizados`, e `aceite_ReT` fica vazio

### Requirement: Forma do termo no instrumento registrada
A recomendação SHALL usar só a forma (preferido ou não preferido) que a resposta do serviço
informa. Quando o serviço não distingue a forma, o casamento exato MUST NOT gerar
recomendação de linha: o rótulo vai para `termos_localizados`, `classificacao_recomendada` é
`sugestão`, e a forma MUST NOT ser inferida.

#### Scenario: Serviço informa a forma
- **WHEN** a resposta identifica o termo encontrado como não preferido
- **THEN** `classificacao_recomendada` é `sinônimo`

#### Scenario: Serviço não informa
- **WHEN** a resposta não distingue termo preferido de não preferido
- **THEN** `classificacao_recomendada` é `sugestão`, e `termos_localizados` traz o rótulo, com o
  instrumento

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
um ou vários, SHALL ir para `termos_localizados`, cada um com o instrumento; da entrada não
preferida, vai o preferido a que ela remete. A similaridade MUST NOT gerar recomendação de
linha nem preencher `aceite_ReT`: com item devolvido, `classificacao_recomendada` é
`sugestão`; sem item de instrumento algum, é `sem sugestões`.

#### Scenario: Item único
- **WHEN** `teaching method` não casa exatamente no ERIC, e `suggestDetails` devolve só `Teaching Methods`
- **THEN** `termos_localizados` traz `Teaching Methods (eric)`, e `classificacao_recomendada` é
  `sugestão`

#### Scenario: Item único por entrada não preferida
- **WHEN** o único item devolvido casa pela entrada não preferida `Self teaching methods`, que remete a `Self instruction`
- **THEN** `termos_localizados` traz o preferido `Self instruction`, com o instrumento, e
  `classificacao_recomendada` é `sugestão`

#### Scenario: Item único com o termo no meio do rótulo
- **WHEN** o único item devolvido para `ambiente educacional` é o preferido `Organização do Ambiente Educacional`
- **THEN** o item vai para `termos_localizados`, à disposição do ReT, e
  `classificacao_recomendada` é `sugestão`

#### Scenario: Sem sugestão
- **WHEN** `suggestDetails` não devolve item
- **THEN** o instrumento não acrescenta termo; sem termo de instrumento algum,
  `termos_localizados` é `["sem sugestões"]`, e `classificacao_recomendada` é `sem sugestões`

#### Scenario: Candidato não classifica o termo
- **WHEN** o termo só tem sugestões e `aceite_ReT` está vazio
- **THEN** não há linha esperada, o termo não é pendência de aceite, e a linha dele não é
  relatada

### Requirement: Vários itens não geram recomendação
Com mais de um item devolvido pela consulta por prefixo, o cliente MUST NOT escolher entre
eles para recomendar: todos SHALL ir para `termos_localizados`, sem repetição, em ordem de
semelhança com o termo buscado, e `classificacao_recomendada` é `sugestão`. O item mais próximo SHALL ser
registrado em `termo_recomendado`, e só é adotado com `aceite_ReT = true`, que é a decisão do
ReT.

#### Scenario: Vários itens
- **WHEN** `suggestDetails` devolve `Self instruction`, `Teaching method innovations` e `Teaching methods` para `teaching method` na UNESCO
- **THEN** `classificacao_recomendada` é `sugestão`, e `termos_localizados` traz os três, cada um com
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
O passo SHALL ter dois comandos, mais a aplicação da padronização (requisito "Aplicação da
padronização ao quadro"). `termos validar` SHALL executar a etapa 1, do quadro completo
(consistência do quadro, padronização da forma e completude de idiomas), a listagem e a
sugestão de versão nas células pendentes de idioma (requisito "Sugestão dos instrumentos para
célula pendente"), e para isso SHALL consultar os instrumentos, sem revalidar termo já no
quadro nem termo congelado. Sem `--gravar`, MUST NOT alterar arquivo. Com `--gravar`, SHALL
sincronizar o registro com o quadro, adotar o termo recomendado com `aceite_ReT = true`,
incluir na célula pendente o candidato mais próximo, retirar as duplicatas, aplicar ao quadro
as ações decorrentes do registro e regenerar as STRs; MUST NOT aplicar a padronização.
`termos buscar` SHALL executar a etapa 2, dos vocabulários controlados (busca de descritor e
sinônimo, termos em outros idiomas), e, com `--gravar`, sob a trava por subbloco (requisito
"Trava da etapa 2 por subbloco");
ele grava só o registro e MUST NOT editar o protocolo nem imprimir a listagem de `termos
validar`. Sem opção, `termos buscar` SHALL imprimir o plano do `--gravar` — o que trava toda a
busca, os termos que seriam consultados, com os instrumentos, e os que seriam pulados —, sem
rede e sem gravar, MUST NOT imprimir a listagem de `termos validar`, e SHALL sair com REPROVADO
quando o `--gravar` seria travado. Nenhum dos comandos MUST exigir sigla de instrumento.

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
- **WHEN** se executa `termos buscar --gravar` e os Blocos 1 e 2 não têm ocorrência que trave
  toda a busca
- **THEN** os termos sem consulta são consultados e o registro é gravado; o protocolo não é
  editado, a listagem de `termos validar` não é impressa, e a saída termina com o resumo e a
  indicação de `termos validar`

#### Scenario: Plano da busca
- **WHEN** se executa `termos buscar` sem opção
- **THEN** a saída traz os termos que o `--gravar` consultaria e os que pularia, sem a
  listagem de `termos validar`, nenhuma requisição é feita e nada é gravado; com ocorrência no
  Bloco 1.1 ou no Bloco 2, a saída as nomeia e o código é REPROVADO

#### Scenario: Buscar com pendência na etapa 1
- **WHEN** se executa `termos buscar --gravar` e a célula `en` de "Termos sinônimos ou
  relacionados" do quadro da faceta dos artefatos de representação e organização do conhecimento está vazia, com termo em `pt` na mesma linha
- **THEN** a busca corre para os demais termos, os termos `pt` da linha ficam aguardando
  consulta e são nomeados como pulados, o protocolo não é editado, e o código é OK

### Requirement: Listagem só das pendências
A listagem SHALL trazer uma linha de resumo e só o que está pendente, organizado por bloco
de verificação, depois por QT, depois por termo (com o idioma), com cada ocorrência
acompanhada da sugestão. Os blocos SHALL ser: 1, consistência do quadro, dividido em 1.1
(duplicados, repetição, termo em mais de uma linha, atribuição única e o mais que reprova no
quadro), 1.2 (completude de idiomas: célula pendente), 1.3 (singular e plural: forma base,
inclusive indecidível, e consulta anterior ao casamento pela forma base) e 1.4 (caixa, hífen e
forma igual entre idiomas); 2, sincronia do registro (a dessincronia); 3, validação nos
instrumentos (os termos aguardando consulta, os aceites a dar, a validação manual, os
congelados em instrumento retirado, os termos a adotar, as ações sobre o quadro e os
candidatos em outros idiomas). O termo só com sugestões e sem aceite MUST NOT figurar entre os
aceites a dar. Os blocos e subblocos SHALL aparecer sempre, cada título dizendo
se trava toda a busca ou pula o termo, e o vazio SHALL trazer "— sem ocorrências". Cada
ocorrência do Bloco 1 SHALL nomear o que a corrige: `termos
padronizar --gravar` para repetição, duplicata, forma base e caixa; a edição do quadro pelo
ReT ou a recusa no registro para hífen e forma igual entre idiomas; a versão ou o marcador,
com `termos sugerir` e `termos validar --versao`, para a célula pendente; a edição do quadro pelo ReT
ou a recusa para o plural de forma base indecidível; e a edição do quadro para a atribuição
única. A ocorrência
que não se localiza num QT SHALL ficar no nível geral. De cada termo, SHALL mostrar só o
primeiro dos termos localizados, com a contagem dos demais, que ficam no registro. Sem
pendência em bloco algum, SHALL dizer também "Nada pendente".

#### Scenario: Termo sem pendência
- **WHEN** um termo tem consulta e aceite, e a linha dele confere com a recomendação
- **THEN** o termo não aparece na listagem

#### Scenario: Parecer a dar com várias sugestões
- **WHEN** `ontology` está sem aceite, com `classificacao_recomendada = descritor` e vários termos
  localizados no registro
- **THEN** a listagem mostra o termo entre os aceites a dar, com o primeiro termo localizado e
  a contagem dos demais, e a lista inteira continua no registro

#### Scenario: Sugestões sem aceite fora dos aceites a dar
- **WHEN** `educational` está sem aceite, só com sugestões no registro
- **THEN** a listagem não traz o termo entre os aceites a dar

#### Scenario: Sigla recusada
- **WHEN** se executa `termos validar unesco`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Ocorrência por bloco, QT e termo
- **WHEN** `tesauro` está no quadro da faceta dos artefatos de representação e organização do conhecimento em `pt` e em `es`, ambos ausentes do registro
- **THEN** a listagem traz, no bloco 2, o quadro da faceta dos artefatos de representação e organização do conhecimento e, sob ele, os nós `'tesauro' (pt)` e
  `'tesauro' (es)`, cada um com a dessincronia e a sugestão de `termos validar --gravar` e,
  depois, `termos buscar --gravar`

#### Scenario: Célula pendente de idioma listada
- **WHEN** a célula `es` de "Termos sinônimos ou relacionados" do quadro da faceta do domínio educacional está vazia e a de `pt`
  traz `educacional`
- **THEN** a listagem traz, no Bloco 1.2 e sob o quadro da faceta do domínio educacional, o nó da linha com `educacional` e `es`, e
  a célula vazia com as saídas (versão ou marcador) e as sugestões, e declara que a completude
  é conferida por célula

#### Scenario: Bloco sem ocorrência
- **WHEN** só o Bloco 3 tem ocorrência
- **THEN** a listagem traz os Blocos 1.1 a 1.4 e o Bloco 2, cada um com "— sem ocorrências",
  antes do Bloco 3

#### Scenario: Comando de correção no Bloco 1
- **WHEN** o Bloco 1.3 traz a proposta de forma base de `ontologias`
- **THEN** a ocorrência indica `termos padronizar --gravar` e a recusa no registro

### Requirement: Consulta manual do termo interrompido
O pesquisador MAY preencher à mão, na tabela do termo interrompido por fonte externa, os campos
do script (`consultado_em`, `termos_localizados`, `termo_recomendado` e `classificacao_recomendada`) com o
resultado da consulta feita no navegador, e MUST gravar `origem_da_consulta = "manual"`. O
preenchimento MUST respeitar os mesmos domínios e as mesmas regras de cálculo da consulta
automática. O termo com `consultado_em` fica congelado e não é reconsultado.

#### Scenario: Consulta manual aceita
- **WHEN** o pesquisador preenche os campos do script do termo interrompido e grava
  `origem_da_consulta = "manual"` com `consultado_em`
- **THEN** a leitura aceita a tabela, o termo fica congelado, e o `termos buscar --gravar`
  seguinte não o consulta

#### Scenario: Reconsulta
- **WHEN** o pesquisador apaga os campos do script para reconsultar o termo
- **THEN** apaga também `origem_da_consulta`, porque a origem sem `consultado_em` reprova

### Requirement: Visibilidade e ações do termo manual
A listagem de `termos validar` SHALL nomear a consulta manual. O `termos validar --gravar` SHALL
aplicar ao termo manual as mesmas ações de qualquer termo consultado.

#### Scenario: Termo manual na listagem
- **WHEN** a listagem mostra um termo com `origem_da_consulta = "manual"`
- **THEN** ela nomeia a consulta manual, sem confundi-la com a consulta automática

#### Scenario: Ações do termo manual
- **WHEN** o termo manual tem `aceite_ReT = true` e `termo_adotado` diferente do termo do quadro
- **THEN** o `termos validar --gravar` aplica ao quadro a substituição, como em qualquer termo
  consultado

### Requirement: Domínio e escrita da origem da consulta
O campo `origem_da_consulta` SHALL ter o domínio `"automática"`, `"manual"` ou vazio/ausente.
`"automática"` SHALL ser escrita pelo script em toda consulta automática; `"manual"`, pelo
pesquisador, só no termo interrompido. Valor fora do domínio MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a
tabela e o valor.

#### Scenario: Origem automática
- **WHEN** o script consulta um termo com sucesso
- **THEN** a tabela traz `consultado_em` e `origem_da_consulta = "automática"`

#### Scenario: Origem fora do domínio
- **WHEN** uma tabela traz `origem_da_consulta` com valor diferente de `"automática"`,
  `"manual"` e vazio
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e o valor

### Requirement: Termos localizados com o instrumento
`termos_localizados` SHALL ser uma lista de termos, cada um com o instrumento que o devolveu
entre parênteses, na forma devolvida, gravada antes de `termo_recomendado`; com recomendação,
o primeiro é o termo recomendado, e os demais vão do mais ao menos semelhante ao termo
buscado, pela grafia. Sem nada devolvido, a lista é `["sem sugestões"]`, e o script SHALL
preencher `aceite_ReT = true` quando ele estiver sem decisão e a lista for `["sem
sugestões"]`. Na tabela de termo consultado, `termo_adotado` SHALL ser gravado mesmo vazio, depois dos
campos da consulta, para o pesquisador registrar o termo de sua preferência; e, no termo que
aguarda aceite (sem decisão e com termo devolvido pela consulta), `aceite_ReT = ""` SHALL vir
logo depois dele.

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
- **THEN** a tabela do termo no arquivo de termos traz, depois dos campos da consulta,
  `termo_adotado = ""` e `aceite_ReT = ""`, nessa ordem; o termo sem sugestões recebe só
  `termo_adotado = ""`

### Requirement: Precedência entre instrumentos
Os instrumentos `Automático` planejados para o termo SHALL ser consultados na ordem da tabela
do protocolo, e a consulta SHALL parar no primeiro que devolva o termo como descritor.
Sem descritor em nenhum, todos SHALL ser consultados e o que cada um devolveu SHALL ir para
`termos_localizados`, com o instrumento, e o pesquisador decide.

#### Scenario: Descritor no primeiro instrumento
- **WHEN** `educational environment` (faceta dos fatores situacionais, en) é preferido na UNESCO, que precede a ERIC
- **THEN** a ERIC não é consultada para o termo, e a tabela traz o resultado da UNESCO

#### Scenario: Descritor só no segundo
- **WHEN** a UNESCO devolve só sugestões para `educational practices` e a ERIC o devolve como
  preferido `Educational Practices`
- **THEN** `termos_localizados = ["Educational Practices (eric)"]`, `classificacao_recomendada =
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
- **WHEN** o pesquisador apaga `consultado_em`, `classificacao_recomendada`, `termos_localizados` e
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
`classificacao_recomendada` SHALL admitir só `descritor`, `sinônimo`, `sugestão` ou
`sem sugestões`, e é preenchida pelo script. No termo consultado, o campo SHALL ser gravado
sempre: `sugestão` quando `termos_localizados` traz itens sem casamento exato, e
`sem sugestões` quando a lista é `["sem sugestões"]`. Só o termo aguardando consulta fica sem
o campo. No termo consultado sem o campo, a leitura SHALL derivá-lo de `termos_localizados`
(`sugestão` ou `sem sugestões`), e o `termos validar --gravar` seguinte SHALL gravá-lo, sem
requisição. `sem sugestões` com itens em `termos_localizados`, ou `descritor`, `sinônimo` ou
`sugestão` com a lista `["sem sugestões"]`, MUST reprovar na leitura, nomeando o termo e o
valor. `aceite_ReT` SHALL ser `true`, `false` ou vazio (`""`), e o vazio ou a ausência significam sem
decisão; é preenchido pelo pesquisador. Outro valor de `aceite_ReT`, ou `classificacao_recomendada` fora do
domínio, MUST reprovar em `termos validar` e em `protocolo validar --termos`, nomeando o termo e o
valor. O script MUST NOT recomendar termo livre.

#### Scenario: Parecer fora do domínio
- **WHEN** a tabela de `ontology` traz `aceite_ReT = "aceito"`
- **THEN** `protocolo validar --termos` reprova, nomeando o termo e os valores `true`, `false` e vazio

#### Scenario: Recomendação termo livre
- **WHEN** a tabela traz `classificacao_recomendada = "termo livre"`
- **THEN** a leitura reprova, nomeando os valores `descritor`, `sinônimo`, `sugestão` e
  `sem sugestões`

#### Scenario: Campo gravado no termo só com sugestões
- **WHEN** `educacional` (faceta do domínio educacional, pt) é consultado e só recebe sugestões por prefixo
- **THEN** a tabela traz `classificacao_recomendada = "sugestão"`

#### Scenario: Campo ausente em termo consultado
- **WHEN** um termo consultado com itens em `termos_localizados` não traz o campo
- **THEN** a leitura o trata como `sugestão`, e o `termos validar --gravar` seguinte grava
  `classificacao_recomendada = "sugestão"`, sem consultar o termo

#### Scenario: Valor incoerente com os termos localizados
- **WHEN** a tabela traz `classificacao_recomendada = "sem sugestões"` e
  `termos_localizados = ["Fórum Educacional (brased)"]`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o termo e o valor

#### Scenario: Caixa diferente
- **WHEN** a tabela traz `aceite_ReT = "OK"`
- **THEN** a leitura reprova, porque o aceite é booleano ou vazio e não admite outro texto

### Requirement: Termo adotado é ato do pesquisador
`termo_adotado` SHALL ser a forma aceita para o termo e MUST NOT ser preenchido pelo script,
salvo a adoção do `termo_recomendado` com `aceite_ReT = true` (requisito "Adoção do termo
recomendado com o aceite"). A substituição no quadro segue o requisito "Gravação aplica as
ações sobre o quadro".

#### Scenario: Ajuste anunciado
- **WHEN** `vocabulário controlado` tem `termo_adotado = "vocabulários controlados"` e o quadro
  ainda traz `vocabulário controlado`
- **THEN** a listagem sem `--gravar` mostra a ação "substituir 'vocabulário controlado' por
  'vocabulários controlados'" no quadro da faceta dos artefatos de representação e organização do conhecimento, em pt, e nada é gravado

#### Scenario: Ajuste feito à mão no quadro
- **WHEN** o pesquisador troca `ontologias` por `ontologia` no quadro e roda `--gravar`
- **THEN** a tabela de `ontologias` sai e a de `ontologia` entra aguardando consulta

### Requirement: Padronização da forma proposta
A fase de padronização SHALL relatar, por QT, termo e idioma, os termos cuja forma destoa das
demais em hífen, com a forma proposta; todo termo com palavra de inicial maiúscula (fora de
sigla e de palavra com maiúscula interna), com a forma em caixa baixa recomendada; e todo
termo flexionado, com a forma base recomendada, qualquer que seja o número ou a caixa dos
demais termos. A forma base SHALL vir só das regras de flexão do projeto: o controle
terminológico MUST NOT usar as exceções do arquivo de flexões, que servem só à geração das
expressões de busca por base, de modo que o termo no plural é relatado mesmo com exceção
declarada, e cabe ao ReT ignorar a proposta ou recusá-la no registro. Quando as regras dão mais
de um candidato a forma base, o termo SHALL ser relatado com os candidatos, para decisão do
ReT, e `termos padronizar` MUST NOT trocá-lo; quando a regra não se aplica ao termo (por
exemplo, termo com conjunção), ele não é relatado por número. A proposta sem recusa SHALL ser
ocorrência do Bloco 1.3 (número) ou 1.4 (caixa, hífen, forma entre idiomas) e pular o termo no
`termos buscar --gravar` (requisito "Trava da etapa 2 por subbloco"), e MUST NOT reprovar a
consistência nem alterar o quadro fora de `termos padronizar --gravar`. O termo com hífen
SHALL ser um termo único: a forma com hífen e a forma com espaço, e o termo com hífen e as
palavras que o compõem, MUST NOT ser tratados como repetição nem como duplicata.

#### Scenario: Plural entre singulares
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento, em pt, traz `ontologias` ao lado de termos no singular
- **THEN** a listagem recomenda a forma base `ontologia`, nada é gravado, e a consistência não
  reprova

#### Scenario: Plural sem maioria no singular
- **WHEN** a célula traz só `ontologias` e `taxonomias`
- **THEN** a listagem recomenda `ontologia` e `taxonomia`

#### Scenario: Termo na forma base
- **WHEN** a célula traz só `ontologia` e `taxonomia`
- **THEN** a fase não relata termo por número

#### Scenario: Singular terminado em s
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento, em en, traz `thesaurus`
- **THEN** a fase não recomenda a falsa forma base `thesauru`

#### Scenario: Caixa sem maioria em minúsculas
- **WHEN** a célula traz só `Taxonomia`, `Ontologia` e `UNESCO`
- **THEN** a listagem recomenda `taxonomia` e `ontologia`, e não relata a sigla

#### Scenario: Hífen divergente
- **WHEN** o mesmo QT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** a listagem aponta as duas formas e propõe uma delas

#### Scenario: Plural com exceção declarada
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem, em en, traz `teaching methods`, e o arquivo de flexões declara exceção para ele
- **THEN** a listagem recomenda a forma base `teaching method` no Bloco 1

#### Scenario: Número indecidível
- **WHEN** o quadro da faceta dos fatores situacionais, em pt, traz `fatores de rendimento escolar`, e as regras dão os candidatos `fator
  de rendimento escolar` e `fatore de rendimento escolar`
- **THEN** a listagem aponta o termo no Bloco 1 com os dois candidatos, e `termos padronizar
  --gravar` não o troca

#### Scenario: Regra não aplicável
- **WHEN** o termo tem conjunção, e a regra de flexão não se aplica a ele
- **THEN** a fase não relata o termo por número

#### Scenario: Termo com hífen é termo único
- **WHEN** a célula traz `ensino-aprendizagem`, `ensino` e `aprendizagem`
- **THEN** são três termos distintos: nenhuma repetição é relatada, nenhuma proposta é feita e
  `termos padronizar --gravar` não retira nenhum deles

#### Scenario: Hífen e espaço não são repetição
- **WHEN** o mesmo QT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** a consistência não reprova por repetição nem por duplicata, e a diferença de hífen é
  relatada como proposta no Bloco 1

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

### Requirement: Pré-checagem do endereço antes da consulta
Antes da primeira consulta a cada endereço resolvido, `termos buscar --gravar` SHALL pedir os
metadados do vocabulário. Falha nessa requisição MUST interromper com FONTE_EXTERNA antes de
qualquer termo daquele endereço, sem tentar o endereço seguinte.

#### Scenario: Endereço recusa a conexão
- **WHEN** o endereço da UNESCO em `es` recusa a conexão na pré-checagem
- **THEN** nenhum termo é consultado nesse endereço nem nos seguintes, o que já foi
  consultado fica gravado e a saída termina com FONTE_EXTERNA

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
O autoteste SHALL verificar, sobre registros em memória, o domínio de `classificacao_recomendada` e de
`aceite_ReT`, a regra da linha esperada e a adoção do `termo_recomendado` com
`aceite_ReT = true`, com e sem recomendação: `true` + `descritor`, `true` + `sinônimo`,
`false`, aceite ausente e valor fora do domínio reprovado; e que `sugestão` e `sem sugestões`
não impõem linha, que o campo se grava em todo termo consultado e que o valor incoerente com
`termos_localizados` reprova. Caso não verificado MUST fazer o autoteste falhar.

#### Scenario: Parecer recusado tratado como aceito
- **WHEN** o autoteste dá a um termo `classificacao_recomendada = descritor` e `aceite_ReT = false`, e a
  linha calculada é `descritores`
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Adoção sem recomendação não verificada
- **WHEN** o autoteste deixa de adotar `termo_recomendado` com `aceite_ReT = true` e sem
  recomendação
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Sugestão tratada como descritor
- **WHEN** com `classificacao_recomendada = sugestão` e `aceite_ReT = true`, a linha calculada
  é `descritores`
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Campo omitido na gravação
- **WHEN** a gravação de um termo consultado só com sugestões omite `classificacao_recomendada`
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Autoteste prova a similaridade sem recomendação
O autoteste SHALL verificar, sobre respostas e registros em memória, os desfechos da consulta
por prefixo (item único, item único por entrada não preferida, vários itens, sem item) e que
nenhum deles gera recomendação de linha: os três primeiros dão `sugestão`, e o último,
`sem sugestões`. Caso não verificado MUST fazer o autoteste falhar.

#### Scenario: Recomendação por similaridade
- **WHEN** um item único de `suggestDetails` gera `classificacao_recomendada` diferente de
  `sugestão`
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Gravação aplica as ações sobre o quadro
`termos validar --gravar` SHALL aplicar ao quadro, em `[protocolo] controle_terminologico`, a substituição do termo pelo
`termo_adotado`, na mesma lista, e a mudança do termo para o fim da lista da linha
esperada. Na substituição, a tabela do registro SHALL ser transferida ao termo adotado, sem
nova consulta. As STRs SHALL ser regeneradas na mesma gravação, e só os valores alterados mudam, nos arquivos do protocolo.

#### Scenario: Mudança de linha
- **WHEN** `teaching` está em "Termo livre" com `aceite_ReT = true` + `descritor`
- **THEN** o `--gravar` o leva para o fim da lista `en` de `descritores` da faceta do domínio educacional, a STR da faceta do domínio educacional é
  regenerada, e `protocolo validar --termos` deixa de reprovar o termo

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
- **WHEN** `ontologia` tem `termo_adotado = "ontologias"` e `ontologias` já está no quadro da faceta dos artefatos de representação e organização do conhecimento, em pt
- **THEN** o quadro e a tabela ficam como estão, e a listagem mostra a substituição como a
  decidir à mão, nomeando a linha em que `ontologias` está

#### Scenario: Parecer não em Descritores
- **WHEN** `ontology` está em "Descritores correspondentes" com `aceite_ReT = false`
- **THEN** o termo não é movido, e a listagem pede a escolha da linha

### Requirement: Gravação do protocolo conferida
Antes de gravar o protocolo, o `--gravar` SHALL conferir que o texto editado traz o quadro
planejado, que a atribuição única se mantém e que o arquivo não mudou desde a leitura. Quadro relido diferente,
atribuição violada ou arquivo mudado durante a execução MUST impedir a gravação do protocolo,
sem transferir tabela, e a listagem SHALL dizer o motivo.

#### Scenario: Protocolo editado durante a execução
- **WHEN** o pesquisador salva o protocolo enquanto o `--gravar` consulta os termos
- **THEN** o protocolo não é gravado, o registro fica sem transferência, e a listagem pede
  nova execução

#### Scenario: Releitura desligada
- **WHEN** o texto gravado não traz o quadro planejado e a releitura é desligada
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Sugestão para célula pendente de idioma
Para cada célula pendente de idioma, a listagem SHALL sugerir, sem rede, as tabelas do
registro em disco da mesma faceta e idioma sem termo no quadro, em caixa baixa, com o que a
consulta delas registrou e o aviso de que saem do registro no próximo `--gravar`. Sem tabela
assim, nenhum termo é sugerido pelo registro. Os candidatos dos instrumentos, que exigem
rede, seguem o requisito "Sugestão dos instrumentos para célula pendente".

#### Scenario: Sugestão do registro
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do quadro da faceta do domínio educacional está vazia e o registro
  tem a tabela de `educational` (faceta do domínio educacional, en) sem termo no quadro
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
procedimentos com o quadro é conferida por `buscas validar`, e não por `termos validar`.
A substituição do termo do quadro por um termo adotado que é só o plural dele MUST NOT ser
aplicada; a listagem SHALL relatá-la como dispensada.

#### Scenario: Plural derivado por base
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento, em pt, traz `taxonomia`
- **THEN** `termos validar` não pede `taxonomias`, e a forma plural, quando a base a usa, sai
  da composição da base

#### Scenario: Procedimento defasado
- **WHEN** o procedimento de uma base difere da geração
- **THEN** a defasagem é relatada por `buscas validar`, e a listagem de `termos validar`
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

### Requirement: Completude de idiomas na etapa 1
A língua nativa SHALL ser o primeiro idioma do cabeçalho do quadro. Célula vazia de outro
idioma, numa linha cuja célula nativa tem termo, MUST ser pendência da etapa 1, nas três
linhas do QT. A célula com termo ou com o marcador "sem equivalente" MUST NOT ser pendência.
A conferência é por célula e MUST NOT parear termos; a listagem SHALL declarar esse limite.

#### Scenario: Linha nativa vazia
- **WHEN** a célula `pt` de "Termos sinônimos ou relacionados" de um QT está vazia, e as de
  `en` e `es` também
- **THEN** nenhuma das três células é pendência de idioma

#### Scenario: Termo livre sem versão
- **WHEN** a célula `es` de "Termo livre" do quadro da faceta do domínio educacional está vazia e a de `pt` traz
  `ensino-aprendizagem`
- **THEN** a célula é pendência da etapa 1

#### Scenario: Marcador sem equivalente
- **WHEN** o ReT põe o marcador "sem equivalente" na célula `en` de "Termos sinônimos ou
  relacionados" do quadro da faceta dos fatores situacionais
- **THEN** a célula deixa de ser pendência de idioma

#### Scenario: Célula preenchida sem versão de cada termo
- **WHEN** a célula `pt` tem três termos e a de `en`, na mesma linha, tem um
- **THEN** a célula não é pendência, e a listagem declara que a completude não verifica cada
  termo

### Requirement: Conferência efêmera da versão
`termos validar --versao --faceta FACETA --idioma IDIOMA --termo TERMO...` SHALL consultar cada candidato nos
instrumentos `Automático` da faceta que cobrem o idioma, com a precedência, a pré-checagem e a
interrupção por fonte externa da busca, e imprimir por candidato o instrumento, o termo
encontrado e a linha sugerida. MUST NOT gravar o registro nem o protocolo, e MUST NOT
depender da etapa 1.

#### Scenario: Candidato descritor
- **WHEN** `teaching methods` é conferido na faceta das práticas do processo de ensino-aprendizagem, em `en` e o ERIC o devolve como rótulo
  preferido
- **THEN** a saída sugere "Descritores correspondentes", e o registro e o protocolo ficam
  idênticos

#### Scenario: Candidato entrada não preferida
- **WHEN** o candidato casa com entrada não preferida que remete a um preferido
- **THEN** a saída sugere "Termos sinônimos ou relacionados" e nomeia o preferido

#### Scenario: Candidato sem casamento exato
- **WHEN** nenhum instrumento casa o candidato exatamente
- **THEN** a saída não sugere linha, mostra as sugestões por prefixo como informação e diz
  que a ausência é da consulta, que é pela forma, e não do conceito

#### Scenario: Candidato já no quadro
- **WHEN** o candidato já consta do quadro de alguma faceta no mesmo idioma
- **THEN** a saída nomeia a faceta e a linha em que ele está

#### Scenario: Idioma sem instrumento automático
- **WHEN** a faceta não tem instrumento `Automático` no idioma
- **THEN** a saída diz que a validação é manual, nenhuma requisição é feita, e nenhuma linha
  é sugerida

#### Scenario: Candidato flexionado
- **WHEN** o candidato conferido é `learning environments`
- **THEN** a saída recomenda a forma base `learning environment`

#### Scenario: Fonte externa falha
- **WHEN** o serviço responde HTTP 429 durante a conferência
- **THEN** a execução termina com FONTE_EXTERNA, sem nova tentativa e sem gravar

### Requirement: Argumentos da conferência da versão
`termos validar --versao` SHALL exigir faceta da tabela de facetas, idioma do cabeçalho diferente do
nativo e ao menos um termo, e MUST NOT aceitar `--gravar` nem `--listar`.
Argumento fora disso MUST terminar com USO, sem requisição. A ajuda de `termos validar --versao`
SHALL mostrar os argumentos e dizer que o comando não grava.

#### Scenario: Idioma nativo
- **WHEN** se executa `termos validar --versao --faceta` com a faceta das práticas do processo de ensino-aprendizagem e `--idioma pt --termo "prática docente"`
- **THEN** a saída tem o código USO, e nenhuma requisição é feita

#### Scenario: Combinado com gravar
- **WHEN** se executa `termos validar --versao --gravar --faceta` com a faceta das práticas do processo de ensino-aprendizagem e `--idioma en --termo "teaching methods"`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Ajuda
- **WHEN** se executa `termos validar -h`
- **THEN** a ajuda mostra `FACETA IDIOMA TERMO...` e diz que nada é gravado

### Requirement: Termo livre sem recomendação
Nenhuma saída de `termos validar`, de `termos buscar`, de `termos sugerir` nem de
`termos validar --versao` MUST sugerir "Termo livre" como linha de um termo em qualquer idioma.

#### Scenario: Candidato sem autoridade
- **WHEN** `termos validar --versao` confere um candidato que nenhum instrumento casa
- **THEN** a saída não sugere linha alguma, nem "Termo livre"

### Requirement: Autoteste da trava e da versão
O autoteste SHALL verificar, sobre quadros e respostas em memória:

- que a célula vazia de outro idioma é pendência e pula os termos nativos da linha na etapa 2;
- que o marcador libera a célula;
- que a reprovação da consistência do quadro e a dessincronia do registro travam toda a etapa
  2, que a padronização sem recusa pula só o termo, e que a divergência só relatada não trava;
- que `termos validar --versao` não grava, não sugere "Termo livre" e não sugere linha por prefixo.

Cada regra MUST ter um caso que falha quando ela é desligada.

#### Scenario: Trava desligada
- **WHEN** o `--gravar` consulta o termo nativo da linha de uma célula pendente de idioma
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Versão gravada
- **WHEN** `termos validar --versao` altera o registro ou o protocolo
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Linha por prefixo
- **WHEN** `termos validar --versao` sugere linha para candidato só com sugestões por prefixo
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Autoteste da listagem por termo e da busca separada
O autoteste SHALL verificar, sobre cópias, que `termos validar --gravar` não consulta termo já
registrado nem termo fora de célula pendente de idioma e que `termos buscar --gravar` é
travado no mesmo estado; que a ocorrência fica sob o bloco, o QT e o termo; que a sugestão do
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

### Requirement: Casamento pela forma base
Na consulta, o casamento exato SHALL admitir a variante de número: o termo do quadro na forma
base casa com o rótulo do instrumento que é o plural dele, pelas regras e exceções de flexão
do projeto, e vice-versa. A variante MUST valer só sem casamento pela grafia, e o rótulo
registrado SHALL ser o do instrumento, e o plural MUST NOT ser adotado no quadro.

#### Scenario: Descritor no plural
- **WHEN** `tesauro` (faceta dos artefatos de representação e organização do conhecimento, pt) é consultado e o TBCI tem `tesauros` como rótulo preferido
- **THEN** a recomendação é `descritor`, com `tesauros (tbci)`, e o termo adotado não é
  preenchido com o plural

#### Scenario: Grafia antes da variante
- **WHEN** o instrumento tem `tesauro` e `tesauros` como rótulos preferidos
- **THEN** o termo recomendado é `tesauro`

### Requirement: Termo adotado que já consta do mesmo QT
A substituição do termo pelo termo adotado, e a adoção do termo recomendado, MUST NOT ser
propostas nem aplicadas quando o termo adotado já consta do mesmo QT, no mesmo idioma. O termo
fica, e vale o movimento para a linha esperada. Em outro QT, a
substituição SHALL ficar a decidir à mão (atribuição única).

#### Scenario: Sinônimo com o descritor no quadro
- **WHEN** `técnica de enseñanza` (faceta das práticas do processo de ensino-aprendizagem, es) tem `aceite_ReT = true`, recomendação `sinônimo` e termo
  recomendado `Método de enseñanza`, que já está em "Descritores correspondentes" do quadro da faceta das práticas do processo de ensino-aprendizagem, em es
- **THEN** a listagem não propõe substituição nem a deixa a decidir à mão, e o termo fica em
  "Termos sinônimos ou relacionados"

#### Scenario: Termo adotado de outro QT
- **WHEN** o termo adotado já consta de outro QT, no mesmo idioma
- **THEN** a substituição não é aplicada e fica a decidir à mão

### Requirement: Seção das STRs na listagem
`termos validar` SHALL exibir, depois dos blocos de pendência, uma seção por faceta com a
diferença entre a STR do protocolo e a STR gerada do quadro: termos a acrescentar, a retirar,
subsumidos e duplicidades. A seção é relato: MUST NOT alterar o código de saída, MUST NOT
gravar e SHALL recomendar `expressoes gerar` para o detalhe.

#### Scenario: Diferença relatada sem reprovar
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem deixou de ter `practice` e a STR da faceta das práticas do processo de ensino-aprendizagem do protocolo ainda o contém, sem outra
  pendência nos blocos
- **THEN** a seção mostra a STR da faceta das práticas do processo de ensino-aprendizagem com o termo a retirar, recomenda `expressoes gerar` e o código
  de saída é o dos blocos, sem reprovação por essa diferença

#### Scenario: Seção não grava
- **WHEN** se executa `termos validar` com STR divergente
- **THEN** o protocolo e o registro ficam idênticos, nenhuma requisição é feita e a seção
  apenas relata a diferença

#### Scenario: Sem diferença
- **WHEN** as STRs do protocolo são as geradas do quadro
- **THEN** a seção diz que não há diferença, e a listagem segue a forma dos blocos

### Requirement: Regeneração das STRs divergentes no `--gravar`
`termos validar --gravar` SHALL, depois das ações sobre o quadro e mesmo quando não houver
ação, regravar as células das STRs divergentes da STR gerada do quadro, de forma atômica, e
relatar quantas regravou. A regeneração MUST NOT alterar o quadro; o registro é sincronizado
pelo comando, como em qualquer `--gravar`. Com termo em mais de uma faceta, MUST NOT gravar;
com o protocolo alterado durante a execução, MUST NOT gravar.

#### Scenario: STR editada à mão, sem ação no quadro
- **WHEN** a STR da faceta das práticas do processo de ensino-aprendizagem do protocolo traz um termo que não está no quadro, e o quadro não tem ação a
  aplicar
- **THEN** `termos validar --gravar` regrava só as células de STR divergentes, relata a
  regravação, deixa o quadro idêntico e `protocolo validar --expressoes` deixa de reprovar a STR da faceta das práticas do processo de ensino-aprendizagem

#### Scenario: Ação no quadro também regenera
- **WHEN** o `--gravar` move um termo para a linha esperada e a STR da faceta muda
- **THEN** a STR é regravada na mesma execução, e o restante do protocolo fica idêntico

#### Scenario: Atribuição única violada
- **WHEN** `learning environment` consta do quadro da faceta do domínio educacional e da faceta dos fatores situacionais e se executa `termos
  validar --gravar`
- **THEN** a regeneração das STRs é recusada, a saída nomeia o termo e as duas facetas, o
  protocolo não muda e o código é REPROVADO

#### Scenario: Protocolo alterado durante a execução
- **WHEN** o arquivo do protocolo muda entre a leitura e a gravação da STR
- **THEN** nada é gravado no protocolo, a saída pede nova execução e o código é REPROVADO

### Requirement: Autoteste da seção e da regeneração das STRs
O autoteste SHALL provar, em cópia, que a STR divergente aparece na seção sem mudar o código
de saída; que `termos validar --gravar` a regenera sem ação no quadro; que a atribuição única
violada e a mudança do protocolo durante a execução impedem a gravação; e que `protocolo validar --expressoes` deixa de reprovar depois da regeneração.

#### Scenario: STR divergente sem ação no quadro
- **WHEN** o autoteste edita uma STR numa cópia e executa `termos validar` e `termos validar
  --gravar`
- **THEN** a listagem relata a diferença sem reprovar, o `--gravar` corrige a STR, e
  `protocolo validar --expressoes` passa a aceitar a cópia

#### Scenario: Trava da atribuição única
- **WHEN** o autoteste injeta o mesmo termo em duas facetas e executa `termos validar
  --gravar`
- **THEN** a gravação é recusada, o protocolo da cópia fica idêntico e o caso falha se a
  recusa não ocorrer

### Requirement: Adoção do termo recomendado com o aceite
Com `aceite_ReT = true` e `termo_adotado` vazio, `termos validar --gravar` SHALL adotar
`termo_recomendado` quando a forma dele difere da do termo pela normalização, qualquer
que seja `classificacao_recomendada`. A listagem sem `--gravar` SHALL anunciar o que será adotado. Com
`aceite_ReT = false` ou sem decisão, nada SHALL ser adotado. O script MUST NOT sobrescrever
`termo_adotado` preenchido.

#### Scenario: Adoção do termo recomendado
- **WHEN** o ReT preenche `aceite_ReT = true` em `técnica de enseñanza`, com `classificacao_recomendada =
  "sinônimo"` e lista começada por `Método de enseñanza (unesco)`, e deixa `termo_adotado`
  vazio
- **THEN** o `--gravar` seguinte grava `termo_adotado = "método de enseñanza"`, e a listagem
  mostra a ação de substituir o termo no quadro; termo adotado já preenchido não é
  sobrescrito

#### Scenario: Sugestão mais próxima adotada
- **WHEN** `taxonomia` tem `aceite_ReT = true`, nenhuma recomendação e a sugestão mais próxima
  `Taxonomias (unesco)`
- **THEN** `termo_recomendado` é `taxonomia`, e nada é adotado, porque a forma base da
  sugestão é a do termo

#### Scenario: Aceite falso não adota
- **WHEN** `taxonomia` tem `aceite_ReT = false` e `termo_recomendado` diferente do termo
- **THEN** nada é adotado, e o quadro mantém `taxonomia`

#### Scenario: Forma igual à do termo
- **WHEN** `ontology` tem `aceite_ReT = true`, `classificacao_recomendada = "descritor"` e a lista
  `["Ontology (unesco)"]`
- **THEN** nada é adotado, porque `termo_recomendado` é `ontology`

### Requirement: Termo recomendado calculado
`termo_recomendado` SHALL ser calculado a partir do rótulo, sem o instrumento, mais próximo do
termo entre os itens de `termos_localizados`, e gravado na forma base, quando as
regras de flexão a decidem (sem as exceções do arquivo de flexões), e em caixa baixa, preservando sigla e palavra com
maiúscula interna; onde o número é indecidível, fica o número do rótulo. Com `classificacao_recomendada`
`descritor` ou `sinônimo`, o rótulo SHALL ser o do primeiro item, que é o termo recomendado, ainda que a
lista traga item de consulta anterior; as sugestões por prefixo não entram no grupo. Com
`sugestão`, SHALL considerar todos os itens. Sem sugestões, SHALL ser o próprio
termo. O `--gravar` SHALL recalcular e regravar o campo; `termos_localizados`
conserva a forma do instrumento.

#### Scenario: Vários itens sem recomendação
- **WHEN** `termos_localizados` traz `Teaching methods (unesco)`, `Teaching method innovations
  (unesco)` e `Self instruction (unesco)`, sem recomendação
- **THEN** `termo_recomendado` vem do item mais próximo do termo pela grafia, na
  forma base e em caixa baixa: `teaching method`

#### Scenario: Grupo da recomendação
- **WHEN** `classificacao_recomendada = "descritor"` e uma tabela anterior traz `Ontology (unesco)` seguido
  de `Ontologies (eric)`
- **THEN** `termo_recomendado` é `ontology`, e `Ontologies` não é escolhido

#### Scenario: Sem sugestões
- **WHEN** `termos_localizados = ["sem sugestões"]`
- **THEN** `termo_recomendado` é o próprio termo

### Requirement: Duplicata no QT
A mesma forma MUST NOT constar mais de uma vez do mesmo QT. A comparação SHALL usar a forma
normalizada, sem acento, quando as ocorrências estão no mesmo idioma, e SHALL preservar o
acento quando estão em idiomas diferentes: a grafia que só difere no acento é outra forma. A
duplicata MUST reprovar na etapa 1 e em `protocolo validar --termos`, nomeando o QT, a forma e as
células. A célula esvaziada pela retirada SHALL seguir a regra de completude de idiomas.

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da mesma linha do quadro da faceta do domínio educacional em `pt` e em `es`
- **THEN** a duplicata reprova, e o `--gravar` mantém a ocorrência de `pt` e retira a de `es`

#### Scenario: Acento distingue
- **WHEN** `taxonomia` está no `pt` e `taxonomía` no `es` do mesmo QT
- **THEN** não há duplicata

#### Scenario: Acento distingue na cadeia
- **WHEN** `taxonomia` está no `pt`, `taxonomia` no `es` e `taxonomía` no `es` do mesmo QT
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
  "Descritores correspondentes" no `es` do quadro da faceta dos fatores situacionais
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
- **WHEN** com `classificacao_recomendada` `descritor` ou `sinônimo`, `termo_recomendado` deixa de ser o termo recomendado
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Trava da etapa 2 por subbloco
A ocorrência do Bloco 1.1 (consistência estrutural do quadro), do Bloco 2 (dessincronia do
registro) ou do nível geral MUST impedir toda a etapa 2 do `termos buscar --gravar`: nenhuma
requisição SHALL ser feita, o registro e o protocolo SHALL ficar idênticos, a saída SHALL
nomear cada ocorrência com o comando que a corrige, e o código SHALL ser REPROVADO. A
ocorrência dos Blocos 1.2 a 1.4 MUST NOT impedir a etapa 2: o `--gravar` SHALL consultar e
gravar os demais termos e SHALL pular só os termos da ocorrência — o termo dela e, na célula
pendente, os termos nativos da linha —, que ficam aguardando consulta, e a saída SHALL nomear
cada termo pulado. A ocorrência no nível do QT (forma entre idiomas) não pula termo. A
divergência só relatada e as ocorrências do Bloco 3 MUST NOT travar.

#### Scenario: Consistência reprovada
- **WHEN** um termo consta de duas linhas do mesmo QT e idioma e se executa `termos buscar
  --gravar`
- **THEN** nenhuma requisição é feita, nada é gravado, a saída nomeia o Bloco 1.1, e o código
  é REPROVADO

#### Scenario: Padronização pendente pula o termo
- **WHEN** a única ocorrência dos Blocos 1 e 2 é a proposta de caixa baixa de `Taxonomia`, sem
  recusa, com `Taxonomia` aguardando consulta, e se executa `termos buscar --gravar`
- **THEN** os demais termos aguardando consulta são consultados e gravados, `Taxonomia` não é
  consultado e é nomeado como pulado, e o código é OK

#### Scenario: Padronização recusada não pula
- **WHEN** a única proposta de padronização é a de um termo cuja tabela traz a recusa do ReT
- **THEN** o `termos buscar --gravar` consulta o termo

#### Scenario: Célula pendente pula a linha
- **WHEN** a célula `en` de "Termo livre" do quadro da faceta dos artefatos de representação e organização do conhecimento está vazia, com `vocabulário controlado` em
  `pt` na mesma linha aguardando consulta, e se executa `termos buscar --gravar`
- **THEN** os demais termos são consultados, e `vocabulário controlado` fica aguardando
  consulta, nomeado como pulado

#### Scenario: Versão recém-incluída
- **WHEN** o ReT inclui uma versão nova na célula `en` de um QT, o registro ainda não tem a
  tabela dela e se executa `termos buscar --gravar`
- **THEN** a dessincronia (Bloco 2) trava toda a busca, nada é gravado, e a saída indica
  `termos validar --gravar` antes da busca

#### Scenario: Divergência só relatada
- **WHEN** a única ocorrência é a divergência de "Descritores correspondentes" só relatada,
  com termo ainda sem aceite
- **THEN** o `termos buscar --gravar` executa a etapa 2

### Requirement: Aplicação da padronização ao quadro
`termos padronizar` SHALL resolver só o Bloco 1 no que tem resposta única, sem rede: retirar o
termo repetido na célula e a duplicata pela precedência publicada, e trocar o termo pela forma
base e pela caixa baixa propostas (preservando sigla e palavra com maiúscula interna). A troca
MUST NOT ser aplicada ao termo com recusa nem quando a forma resultante já consta do mesmo QT
e idioma; nesse caso, a listagem SHALL dizer que fica a decidir à mão. Hífen, forma igual entre
idiomas, célula pendente de idioma e atribuição única MUST NOT ser aplicados. Sem `--gravar`,
SHALL imprimir as trocas e retiradas que faria e MUST NOT alterar arquivo. Com `--gravar`,
SHALL editar o quadro, regenerar as STRs divergentes e sincronizar o registro com o quadro: a
troca só de caixa mantém a tabela do termo, e a troca de número põe a forma base aguardando
consulta. MUST NOT adotar termo, gravar aceite nem consultar instrumento. Termina com a
listagem de `termos validar`.

#### Scenario: Forma base aplicada
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento, em pt, traz `ontologias`, sem `ontologia`, e se executa `termos padronizar
  --gravar`
- **THEN** o quadro passa a trazer `ontologia`, a STR da faceta dos artefatos de representação e organização do conhecimento é regenerada, a tabela de
  `ontologia` entra aguardando consulta e a de `ontologias` sai, e nenhuma requisição é feita

#### Scenario: Caixa aplicada
- **WHEN** o quadro da faceta dos artefatos de representação e organização do conhecimento, em pt, traz `Taxonomia` e `UNESCO`, e se executa `termos padronizar --gravar`
- **THEN** o quadro passa a trazer `taxonomia`, mantém `UNESCO`, e a tabela de `taxonomia`
  conserva consulta e aceite

#### Scenario: Forma já no QT
- **WHEN** o quadro da faceta das práticas do processo de ensino-aprendizagem, em en, traz `teaching methods` em "Descritores correspondentes" e `teaching
  method` em "Termos sinônimos ou relacionados"
- **THEN** a troca não é aplicada, e a listagem diz que fica a decidir à mão

#### Scenario: Sem gravar
- **WHEN** se executa `termos padronizar`
- **THEN** a saída lista as trocas e retiradas que seriam feitas, e nenhum arquivo é alterado

#### Scenario: Hífen não aplicado
- **WHEN** o mesmo QT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** `termos padronizar --gravar` não altera nenhum dos dois, e a ocorrência continua no
  Bloco 1

### Requirement: Recusa da padronização pelo ReT
A tabela do termo SHALL admitir `recusa_padronizacao`, texto escrito pelo pesquisador com o
motivo. Com o campo preenchido, as propostas de padronização em que o termo figura MUST NOT
ser listadas como pendência nem aplicadas, e a listagem SHALL contá-las no resumo. O campo
SHALL ser preservado pela regravação enquanto o termo estiver no quadro, inclusive na tabela
aguardando consulta, e sai com a tabela quando o termo sai do quadro. Valor que não seja texto
MUST reprovar a leitura, nomeando a tabela.

#### Scenario: Nome próprio recusado
- **WHEN** a tabela de `Bloom` traz `recusa_padronizacao = "nome próprio"`
- **THEN** a caixa baixa de `Bloom` não é listada nem aplicada, e o resumo conta uma recusa

#### Scenario: Recusa sobrevive à regravação
- **WHEN** `termos validar --gravar` regrava o registro e a tabela recusada aguarda consulta
- **THEN** a tabela continua com `recusa_padronizacao`

#### Scenario: Recusa não textual
- **WHEN** a tabela traz `recusa_padronizacao = true`
- **THEN** a leitura reprova, nomeando a tabela e o campo

### Requirement: Autoteste da padronização aplicada e da recusa
O autoteste SHALL verificar, sobre cópias, que `termos padronizar --gravar` não faz
requisição, não aplica troca a termo com recusa nem a forma já no QT, mantém a tabela na troca
só de caixa e põe a forma base aguardando consulta; que a padronização pendente e a
dessincronia bloqueiam o `termos buscar --gravar` e a recusa libera; e que o plural com
exceção declarada no arquivo de flexões é apontado. Cada regra MUST ter um caso que falha quando ela é desligada.

#### Scenario: Recusa ignorada
- **WHEN** a aplicação troca a forma de um termo com recusa
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Trava da padronização desligada
- **WHEN** o `termos buscar --gravar` consulta com proposta de padronização sem recusa
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Classificação relatada igualmente pelos dois comandos
`termos validar` SHALL trazer, depois dos blocos de verificação, uma seção de relato da
classificação, com as mesmas divergências que `protocolo validar --termos` relata pela regra "Linha
do termo resulta da decisão do ReT", na mesma redação, sem reprovar e sem gravar. A seção
SHALL aparecer sempre, e a vazia SHALL trazer "— sem ocorrências". A seção MUST NOT alterar o
"Nada pendente" dos blocos de verificação. Ela SHALL terminar com a orientação: editar a linha
do termo no quadro do protocolo ou registrar a decisão do ReT no registro, e depois executar
`termos validar --gravar`.

#### Scenario: Mesma divergência nos dois comandos
- **WHEN** `contexto de aprendizaje` tem `true` + `sinônimo` e está em "Termo livre"
- **THEN** `termos validar` e `protocolo validar --termos` relatam a mesma linha, e nenhum dos dois
  reprova por ela

#### Scenario: Seção vazia
- **WHEN** não há divergência de classificação
- **THEN** a seção de `termos validar` traz "— sem ocorrências"

### Requirement: Autoteste prova o relato comum da classificação
O autoteste SHALL provar que o termo aceito sem recomendação não é relatado, que o termo sem
aceite continua relatado, e que os dois comandos relatam o mesmo conjunto de divergências
para o mesmo quadro e registro, falhando se um deles divergir.

#### Scenario: Comandos divergentes
- **WHEN** o autoteste troca a regra de um dos dois comandos para relatar o aceito sem
  recomendação
- **THEN** o autoteste falha

### Requirement: Origem exigida com a consulta
A presença de `origem_da_consulta` sem `consultado_em` MUST reprovar com DADOS, nomeando a
tabela. `consultado_em` sem `origem_da_consulta` MUST reprovar do mesmo modo. A sincronização SHALL preservar o campo.

#### Scenario: Origem sem consulta
- **WHEN** uma tabela traz `origem_da_consulta` e não traz `consultado_em`
- **THEN** a leitura reprova com DADOS, nomeando a tabela

#### Scenario: Consulta sem origem
- **WHEN** uma tabela traz `consultado_em` e não traz `origem_da_consulta`
- **THEN** a leitura reprova com DADOS, nomeando a tabela

#### Scenario: Sincronização
- **WHEN** o registro é sincronizado com o quadro
- **THEN** `origem_da_consulta` da tabela que permanece é preservada

### Requirement: Consulta registrada na tabela do termo
O resultado da consulta de cada termo SHALL ficar na tabela `[[termos]]` do termo no arquivo
de termos (`gestao-dos-termos`), identificada por `faceta`, `idioma` e `termo`, nos campos
da consulta, nesta ordem e antes dos campos do pesquisador: `consultado_em`,
`origem_da_consulta`, `termos_localizados`, `termo_recomendado` e `classificacao_recomendada`. Não há
registro de consultas em outro arquivo. Onde outro requisito desta capacidade cita o
registro, o registro de consultas ou a tabela do termo, trata-se dessa tabela. A ausência de
`consultado_em` SHALL significar "aguardando consulta". Os campos da consulta SHALL ser
escritos pelo script, salvo na consulta manual do termo interrompido.

#### Scenario: Termo com descritor na tabela do termo
- **WHEN** `teaching methods` (faceta das práticas do processo de ensino-aprendizagem, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela do termo no arquivo de termos traz `consultado_em`,
  `origem_da_consulta = "automática"`, `termos_localizados = ["Teaching methods (unesco)"]`,
  `termo_recomendado` e `classificacao_recomendada = "descritor"`, seguidos de
  `termo_adotado = ""` e `aceite_ReT = ""`

#### Scenario: Termo ainda não consultado
- **WHEN** um termo do quadro ainda não foi consultado
- **THEN** a tabela do termo não traz `consultado_em`, e a listagem o mostra aguardando
  consulta

#### Scenario: Mesma forma em dois idiomas na tabela do termo
- **WHEN** `ontologia` consta da faceta dos artefatos de representação e organização do conhecimento em `pt` e em `es`
- **THEN** há duas tabelas, uma por idioma, cada uma com a sua consulta, e nenhuma reprova por
  chave repetida

#### Scenario: Campo de nome antigo
- **WHEN** uma tabela do arquivo de termos traz `termo_informado`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e o campo como
  desconhecido

### Requirement: Consulta gravada no arquivo de termos
`termos validar --gravar` e `termos buscar --gravar` SHALL gravar os campos da consulta na
tabela do termo, depois da consulta, sem revalidar o termo já consultado e sem alterar os
campos do pesquisador, os comentários nem `[[palavras]]`. A tabela sem termo no quadro que é
variante de caixa ou de número de um termo do quadro SHALL ser relatada como tal.

#### Scenario: Consulta gravada sem tocar a decisão
- **WHEN** `termos buscar --gravar` consulta `learning design` (faceta das práticas do processo de ensino-aprendizagem, en), cuja tabela traz um
  comentário e `contagem = "nao_contavel"` com `origem`
- **THEN** a tabela passa a trazer os campos da consulta, e o comentário, a contagem e a origem
  ficam byte a byte

#### Scenario: Termo já consultado não é reconsultado
- **WHEN** a tabela de `ontology` traz `consultado_em`
- **THEN** o `--gravar` não consulta o termo e não muda os campos da consulta dele, salvo o
  recálculo de `termo_recomendado`

#### Scenario: Variante do termo do quadro no arquivo de termos
- **WHEN** o arquivo de termos tem `taxonomias` e o quadro, `taxonomia`, na mesma faceta e idioma
- **THEN** a listagem diz que `taxonomias` é variante de `taxonomia` e que a consulta de um
  não vale para o outro

### Requirement: Listagem sem consulta aos instrumentos
`termos validar --sem-consulta` SHALL fazer a listagem de `termos validar` sem nenhuma
requisição a fonte externa: cada célula pendente de idioma SHALL continuar listada como
pendente, sem candidatos, com a indicação de que os instrumentos não foram consultados e a
remissão a `termos sugerir`. As demais verificações e o código de saída SHALL ser os da
listagem com consulta, exceto o que dependa da resposta dos instrumentos. `--sem-consulta`
MUST NOT se combinar com `--gravar` nem com `--versao`.

#### Scenario: Célula pendente sem consulta
- **WHEN** se executa `termos validar --sem-consulta` com a célula `en` pendente
- **THEN** nenhuma requisição é feita, a célula aparece como pendente com a remissão a
  `termos sugerir`, e o registro e o protocolo ficam idênticos

#### Scenario: Sem consulta com gravar
- **WHEN** se executa `termos validar --sem-consulta --gravar`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Autoteste sem rede
- **WHEN** o autoteste executa `termos validar --sem-consulta` com uma célula pendente e uma
  rede que falha a qualquer requisição
- **THEN** a listagem termina sem FONTE_EXTERNA; se a coleta fosse feita, o caso falharia

### Requirement: Termo excluído fora da consulta e da padronização
`termos validar`, `termos padronizar` e `termos buscar` MUST NOT consultar instrumento, propor
padronização, sugerir termo em outro idioma, apontar duplicata nem pedir aceite para termo da
seção `[excluidos]`. O único efeito desses comandos sobre o termo excluído SHALL ser a
sincronização da sua tabela no arquivo de termos (`gestao-dos-termos`). A listagem SHALL
mostrar os termos excluídos à parte, por idioma, sem estado de consulta.

#### Scenario: Validação com termo excluído
- **WHEN** `[excluidos]` traz `crianza del niño`, em `es`, e se executa `termos validar`
- **THEN** nenhuma requisição se faz para o termo, e ele aparece só na seção de excluídos da
  listagem

#### Scenario: Padronização ignora o excluído
- **WHEN** `[excluidos]` traz `Parenting`, com maiúscula, e se executa `termos padronizar`
- **THEN** o comando não propõe padronização para o termo; a caixa alta reprova na leitura do
  controle terminológico
