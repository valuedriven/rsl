## MODIFIED Requirements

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
