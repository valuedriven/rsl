# Spec Delta

## RENAMED Requirements

- FROM: `### Requirement: Comando único do controle terminológico`
- TO: `### Requirement: Dois comandos do controle terminológico`

## MODIFIED Requirements

### Requirement: Dois comandos do controle terminológico
O passo SHALL ter dois comandos, por decisão do pesquisador (2026-12-01), que reverte o
comando único. `termos validar` SHALL executar a etapa 1, do quadro completo (consistência
do quadro, padronização da forma e completude de idiomas), e a listagem, e MUST NOT fazer
requisição de rede. Com `--gravar`, SHALL sincronizar o registro com o quadro sem busca,
adotar o termo recomendado, aplicar ao quadro as ações decorrentes do registro e listar.
`termos buscar` SHALL executar a etapa 2, dos vocabulários controlados (busca de descritor e
sinônimo, termos em outros idiomas), e, com `--gravar`, só sem pendência na etapa 1; ele
grava só o registro e MUST NOT editar o protocolo nem imprimir a listagem de `termos validar`. Sem
opção, `termos buscar` SHALL só listar, sem rede e sem gravar. Nenhum dos dois MUST exigir
sigla de instrumento.

#### Scenario: Sem parâmetro
- **WHEN** se executa `termos validar`
- **THEN** a saída traz as pendências sobre o registro vigente, inclusive as da etapa 1,
  nenhuma requisição de rede é feita e nenhum arquivo é alterado

#### Scenario: Listar explícito
- **WHEN** se executa `termos validar --listar`
- **THEN** o resultado é o mesmo da execução sem parâmetro

#### Scenario: Sincronizar sem busca
- **WHEN** o quadro ganhou `taxonomia` e perdeu `taxonomias`, e se executa `termos validar
  --gravar`
- **THEN** nenhuma requisição é feita, a tabela de `taxonomia` entra no registro aguardando
  consulta, a de `taxonomias` sai, e a listagem recomenda `termos buscar --gravar` para a
  busca efetiva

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
pareceres a dar, a validação manual, os congelados em instrumento retirado, os termos a
adotar, as ações sobre o quadro e os candidatos em outros idiomas). O bloco sem ocorrência
MUST NOT aparecer. A célula pendente SHALL ficar sob o nó da linha e do idioma, com os termos
nativos da linha. A ocorrência que não se localiza num CT SHALL ficar no nível geral. De cada termo, SHALL mostrar só o primeiro dos termos recomendados, com a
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

### Requirement: Padronização da forma proposta
A fase de padronização SHALL relatar, por CT, termo e idioma, os termos cuja forma destoa das
demais em hífen, com a forma proposta; todo termo com palavra de inicial maiúscula (fora de
sigla e de palavra com maiúscula interna), com a forma em caixa baixa recomendada; e todo
termo flexionado, com a forma base recomendada, qualquer que seja o número ou a caixa dos
demais termos. A forma base SHALL vir das regras e exceções de flexão do projeto; onde forem
indecidíveis, o termo não é relatado. A proposta MUST NOT reprovar nem alterar o quadro.

#### Scenario: Plural entre singulares
- **WHEN** o CT1 pt traz `ontologias` ao lado de termos no singular
- **THEN** a listagem recomenda a forma base `ontologia`, e nada é reprovado nem gravado

#### Scenario: Plural sem maioria no singular
- **WHEN** a célula traz só `ontologias` e `taxonomias`
- **THEN** a listagem recomenda `ontologia` e `taxonomia`

#### Scenario: Termo na forma base
- **WHEN** a célula traz só `ontologia` e `taxonomia`
- **THEN** a fase não relata termo por número

#### Scenario: Singular terminado em s
- **WHEN** o CT1 en traz `thesaurus`
- **THEN** a fase não recomenda a falsa forma base `thesauru`

#### Scenario: Caixa sem maioria em minúsculas
- **WHEN** a célula traz só `Taxonomia`, `Ontologia` e `UNESCO`
- **THEN** a listagem recomenda `taxonomia` e `ontologia`, e não relata a sigla

#### Scenario: Hífen divergente
- **WHEN** o mesmo CT e idioma trazem `ensino-aprendizagem` e `ensino aprendizagem`
- **THEN** a listagem aponta as duas formas e propõe uma delas

#### Scenario: Número indecidível
- **WHEN** as regras de flexão não decidem o número de um termo
- **THEN** a fase não relata o termo por número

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
- **WHEN** se executa `termos validar`, ou `termos buscar` sem opção
- **THEN** nenhum candidato de outro idioma é listado, e nenhuma requisição é feita

### Requirement: Registro sincronizado com o quadro
O registro SHALL ter exatamente uma tabela por termo do quadro corrente, sem termo a mais
nem a menos. `termos validar --gravar` SHALL regravá-lo a partir do quadro, sem busca,
preservando os campos das chaves que permanecem; `termos buscar --gravar` SHALL gravar o
registro sincronizado depois da consulta. `documentos conferir` e a fase de consistência MUST reprovar o
registro dessincronizado, nomeando os termos que faltam e os que sobram, e a listagem SHALL
recomendar `termos validar --gravar` para a sincronização e `termos buscar --gravar` para a
busca efetiva. A tabela sem termo no quadro que é variante de caixa ou de número de um termo
do quadro SHALL ser relatada como tal.

#### Scenario: Termo acrescentado ao quadro
- **WHEN** o pesquisador inclui `learning design` na FCT3 em `en` e roda `termos validar --gravar`
- **THEN** a tabela do termo é criada aguardando consulta, e nenhuma requisição é feita

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `ontologias` da FCT1 em `pt` e roda `termos validar --gravar`
- **THEN** a tabela do termo sai do registro, com o parecer que tivesse, sem histórico

#### Scenario: Registro dessincronizado
- **WHEN** o quadro foi editado e o registro não foi regravado
- **THEN** `documentos conferir` reprova, nomeando cada termo ausente do registro e cada
  tabela sem termo no quadro, e `termos validar` lista a mesma divergência sob o termo, com a
  sugestão dos dois comandos

#### Scenario: Variante do termo do quadro
- **WHEN** o registro tem `taxonomias` e o quadro, `taxonomia`, na mesma faceta e idioma
- **THEN** a listagem diz que `taxonomias` é variante de `taxonomia` e que a consulta de um
  não vale para o outro

#### Scenario: Campos preservados
- **WHEN** a sincronização regrava o registro e um termo que permanece tem `parecer_ReT = "ok"`
- **THEN** o parecer e os campos do script desse termo ficam idênticos

## ADDED Requirements

### Requirement: Sugestão para célula pendente de idioma
Para cada célula pendente de idioma, a listagem SHALL sugerir, sem rede, as tabelas do
registro em disco da mesma faceta e idioma sem termo no quadro, em caixa baixa, com o que a
consulta delas registrou e o aviso de que saem do registro no próximo `--gravar`. Sem tabela
assim, nenhum termo é sugerido pelo registro.

#### Scenario: Sugestão do registro
- **WHEN** a célula `en` de "Termos sinônimos ou relacionados" do CT2 está vazia e o registro
  tem a tabela de `educational` (FCT2, en) sem termo no quadro
- **THEN** a listagem sugere `educational` sob a célula, com o aviso

#### Scenario: Tabela de outro idioma
- **WHEN** a tabela sem termo no quadro é de `es`
- **THEN** ela não é sugerida para a célula `en`

### Requirement: Sugestão dos instrumentos para célula pendente
`termos buscar --sugerir` SHALL consultar os instrumentos a partir dos termos nativos da
linha de cada célula pendente e imprimir os candidatos no idioma da célula, sem gravar e sem
depender da etapa 1. MUST NOT ser combinado com `--gravar`.

#### Scenario: Sugestão dos instrumentos
- **WHEN** se executa `termos buscar --sugerir` com a célula `en` pendente
- **THEN** a saída traz, sob a célula, os candidatos em `en` a partir de cada termo nativo da
  linha, e o registro e o protocolo ficam idênticos

#### Scenario: Sugerir com gravar
- **WHEN** se executa `termos buscar --sugerir --gravar`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

### Requirement: Quadro na forma sem flexão
O quadro SHALL priorizar a forma sem flexão. O plural MUST NOT ser exigido no quadro: é
derivado por base, na composição de cada base (adaptador e procedimento), e a sincronia dos
procedimentos com o quadro é conferida por `documentos conferir`, e não por `termos validar`.
A substituição do termo do quadro por um termo adotado que é só o plural dele MUST NOT ser
aplicada; a listagem SHALL relatá-la como dispensada.

#### Scenario: Plural derivado por base
- **WHEN** o CT1 pt traz `taxonomia`
- **THEN** `termos validar` não pede `taxonomias`, e a forma plural, quando a base a usa, sai
  da composição da base

#### Scenario: Procedimento defasado
- **WHEN** o procedimento de uma base difere da geração
- **THEN** a defasagem é relatada por `documentos conferir`, e a listagem de `termos validar`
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
- **WHEN** o parecer é `ok` e o termo recomendado é `Método de enseñanza (unesco)`
- **THEN** o termo adotado é `método de enseñanza`

#### Scenario: Sigla preservada
- **WHEN** o candidato devolvido é `Ponte TR`
- **THEN** a forma em caixa baixa sugerida é `ponte TR`

### Requirement: Completude de idiomas na etapa 1
A língua nativa SHALL ser o primeiro idioma do cabeçalho do quadro. Célula vazia de outro
idioma, numa linha cuja célula nativa tem termo, MUST ser pendência da etapa 1, nas três
linhas do CT. A célula com termo ou com o marcador "sem equivalente" MUST NOT ser pendência.
A conferência é por célula e MUST NOT parear termos; a listagem SHALL declarar esse limite.

#### Scenario: Linha nativa vazia
- **WHEN** a célula `pt` de "Termos sinônimos ou relacionados" de um CT está vazia, e as de
  `en` e `es` também
- **THEN** nenhuma das três células é pendência de idioma

#### Scenario: Termo livre sem versão
- **WHEN** a célula `es` de "Termo livre" do CT2 está vazia e a de `pt` traz
  `ensino-aprendizagem`
- **THEN** a célula é pendência da etapa 1

#### Scenario: Marcador sem equivalente
- **WHEN** o ReT põe o marcador "sem equivalente" na célula `en` de "Termos sinônimos ou
  relacionados" do CT4
- **THEN** a célula deixa de ser pendência de idioma

#### Scenario: Célula preenchida sem versão de cada termo
- **WHEN** a célula `pt` tem três termos e a de `en`, na mesma linha, tem um
- **THEN** a célula não é pendência, e a listagem declara que a completude não verifica cada
  termo

### Requirement: Reprovação da consistência do quadro bloqueia a etapa 2
A reprovação da consistência que depende só do quadro (repetição, linha única e atribuição
única) MUST ser pendência da etapa 1 e impedir a etapa 2 do `--gravar`. A que depende do
registro (dessincronia e divergência estrita), que a etapa 2 corrige, a divergência só
relatada e a padronização MUST NOT bloquear.

#### Scenario: Consistência reprovada
- **WHEN** um termo consta de duas linhas do mesmo CT e idioma e se executa `termos buscar
  --gravar`
- **THEN** nenhuma requisição é feita, nada é gravado, e o código é REPROVADO

#### Scenario: Versão recém-incluída
- **WHEN** o ReT inclui uma versão nova na célula `en` de um CT, o registro ainda não tem a
  tabela dela e se executa `termos buscar --gravar`
- **THEN** a dessincronia não bloqueia, a etapa 2 corre e a versão é consultada

#### Scenario: Padronização não bloqueia
- **WHEN** a única observação da etapa 1 é a proposta de `ontologia` para `ontologias`
- **THEN** o `--gravar` executa a etapa 2

### Requirement: Conferência efêmera da versão
`termos buscar --versao FACETA IDIOMA TERMO...` SHALL consultar cada candidato nos
instrumentos `Automático` da faceta que cobrem o idioma, com a precedência, a pré-checagem e a
interrupção por fonte externa da busca, e imprimir por candidato o instrumento, o termo
encontrado e a linha sugerida. MUST NOT gravar o registro nem o protocolo, e MUST NOT
depender da etapa 1.

#### Scenario: Candidato descritor
- **WHEN** `teaching methods` é conferido em FCT3 `en` e o ERIC o devolve como rótulo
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
O `--versao` SHALL exigir faceta da tabela de facetas, idioma do cabeçalho diferente do
nativo e ao menos um termo, e MUST NOT ser combinado com `--gravar`, `--listar` nem `--sugerir`.
Argumento fora disso MUST terminar com USO, sem requisição. A ajuda de `termos buscar`
SHALL mostrar o `--versao` e dizer que ele não grava.

#### Scenario: Idioma nativo
- **WHEN** se executa `termos buscar --versao FCT3 pt "prática docente"`
- **THEN** a saída tem o código USO, e nenhuma requisição é feita

#### Scenario: Combinado com gravar
- **WHEN** se executa `termos buscar --gravar --versao FCT3 en "teaching methods"`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Ajuda
- **WHEN** se executa `termos buscar -h`
- **THEN** a ajuda mostra `--versao FACETA IDIOMA TERMO...` e diz que nada é gravado

### Requirement: Termo livre sem recomendação
Nenhuma saída de `termos validar` nem de `termos buscar`, inclusive a do `--versao` e a do
`--sugerir`, MUST sugerir "Termo livre" como
linha de um termo em qualquer idioma. "Termo livre" é linha de responsabilidade do ReT.

#### Scenario: Candidato sem autoridade
- **WHEN** o `--versao` confere um candidato que nenhum instrumento casa
- **THEN** a saída não sugere linha alguma, nem "Termo livre"

### Requirement: Autoteste da trava e da versão
O autoteste SHALL verificar, sobre quadros e respostas em memória:

- que a célula vazia de outro idioma bloqueia a etapa 2;
- que o marcador libera a célula;
- que a reprovação da consistência do quadro bloqueia, e a dessincronia do registro e a
  padronização não;
- que o `--versao` não grava, não sugere "Termo livre" e não sugere linha por prefixo.

Cada regra MUST ter um caso que falha quando ela é desligada.

#### Scenario: Trava desligada
- **WHEN** o `--gravar` consulta com célula pendente de idioma
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Versão gravada
- **WHEN** o `--versao` altera o registro ou o protocolo
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Linha por prefixo
- **WHEN** o `--versao` sugere linha para candidato só com sugestões por prefixo
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Autoteste da listagem por termo e da busca separada
O autoteste SHALL verificar, sobre cópias em memória ou em diretório temporário, que
`termos validar --gravar` sincroniza sem requisição e `termos buscar --gravar` é travado no
mesmo estado; que a ocorrência fica sob o bloco, o CT e o termo; que a sugestão do registro
filtra o idioma; que o `--sugerir` não grava; que a substituição pelo plural é dispensada; e
que o termo adotado vem em caixa baixa. Cada regra MUST ter um caso que falha quando ela é
desligada.

#### Scenario: Sincronização com requisição
- **WHEN** `termos validar --gravar` faz qualquer requisição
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
- **WHEN** `tesauro` (FCT1, pt) é consultado e o TBCI tem `tesauros` como rótulo preferido
- **THEN** a recomendação é `descritor`, com `tesauros (tbci)`, e o termo adotado não é
  preenchido com o plural

#### Scenario: Grafia antes da variante
- **WHEN** o instrumento tem `tesauro` e `tesauros` como rótulos preferidos
- **THEN** o termo recomendado é `tesauro`

### Requirement: Reconsulta da tabela anterior ao casamento pela forma base
A tabela consultada sem recomendação, cujo termo recomendado é variante de número do termo,
SHALL ser apontada na listagem para reconsulta, que é ato do pesquisador.

#### Scenario: Consulta anterior à regra
- **WHEN** `tesauro` foi consultado antes da regra, sem recomendação, com `tesauros (tbci)`
  entre os termos recomendados
- **THEN** a listagem aponta, no bloco 1, a reconsulta (apagar os campos do script e rodar
  `termos buscar --gravar`)

### Requirement: Termo adotado que já consta do mesmo CT
A substituição do termo pelo termo adotado, e a adoção do termo recomendado, MUST NOT ser
propostas nem aplicadas quando o termo adotado já consta do mesmo CT, no mesmo idioma: o termo
é outra forma (por exemplo, a entrada não preferida) de um termo que o quadro já tem, e a
troca o duplicaria. O termo fica, e vale o movimento para a linha esperada. Em outro CT, a
substituição SHALL ficar a decidir à mão (atribuição única).

#### Scenario: Sinônimo com o descritor no quadro
- **WHEN** `técnica de enseñanza` (CT3, es) tem parecer `ok`, recomendação `sinônimo` e termo
  recomendado `Método de enseñanza`, que já está em "Descritores correspondentes" do CT3 es
- **THEN** a listagem não propõe substituição nem a deixa a decidir à mão, e o termo fica em
  "Termos sinônimos ou relacionados"

#### Scenario: Termo adotado de outro CT
- **WHEN** o termo adotado já consta de outro CT, no mesmo idioma
- **THEN** a substituição não é aplicada e fica a decidir à mão
