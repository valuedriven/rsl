## MODIFIED Requirements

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

### Requirement: Linha do termo resulta da decisão do ReT
A linha esperada de um termo no QT SHALL ser calculada sobre a tabela desse termo, na faceta
e no idioma dele: `descritores`, se `aceite_ReT = true` e `recomendacao = descritor`;
`relacionados`, se `aceite_ReT = true` e `recomendacao = sinônimo`; senão **sem
recomendação**. A validação é completa quando há registro e todo termo do quadro tem aceite
ou é **só com sugestões** (consultado, com ao menos um item em `termos_localizados`,
diferente de `["sem sugestões"]`, e `recomendacao` vazia). O termo só com sugestões MUST NOT ser contado
como sem aceite: o aceite dele é opcional, `true` adota a sugestão, e `false` ou a ausência
mantêm o termo. Com a validação completa, termo em "Descritores correspondentes" sem linha
esperada `descritores`, e termo com linha esperada `descritores` fora dela, MUST reprovar em
`protocolo validar --termos`. Com a validação incompleta, essa divergência SHALL ser relatada, com o
número de termos sem aceite. Fora disso, a divergência SHALL ser relatada, e não reprovada.
Termo com `aceite_ReT = true` e sem recomendação, e termo só com sugestões, qualquer que seja o
aceite, em "Termo livre" ou em "Termos sinônimos ou relacionados", MUST NOT ser relatados: a
posição é do ReT.

#### Scenario: Descritor em um instrumento
- **WHEN** `ontology` (FCT1, en) tem `recomendacao = descritor` e `aceite_ReT = true`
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
- **WHEN** `contexto de aprendizaje` tem `recomendacao = sinônimo` e `aceite_ReT = true`
- **THEN** a linha esperada é "Termos sinônimos ou relacionados", e a divergência é relatada
  sem reprovar

#### Scenario: Aceito sem recomendação
- **WHEN** `modelo conceitual` (FCT1, pt) tem `aceite_ReT = true`, sem recomendação, e está
  em "Termos sinônimos ou relacionados"
- **THEN** nem `protocolo validar --termos` nem `termos validar` relatam o termo

#### Scenario: Sugestão recusada
- **WHEN** `contexto educacional` (FCT4, pt) só tem sugestões, `aceite_ReT = false`, e está
  em "Termos sinônimos ou relacionados"
- **THEN** nem `protocolo validar --termos` nem `termos validar` relatam o termo, e nada é adotado

#### Scenario: Sugestão sem aceite não deixa a validação incompleta
- **WHEN** o único termo do quadro sem aceite só tem sugestões
- **THEN** a validação é completa, e o termo não entra na contagem de termos sem aceite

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
- **WHEN** `ontology` está sem aceite, com `recomendacao = descritor` e vários termos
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
- **WHEN** `tesauro` está no QT1 em `pt` e em `es`, ambos ausentes do registro
- **THEN** a listagem traz, no bloco 2, o QT1 e, sob ele, os nós `'tesauro' (pt)` e
  `'tesauro' (es)`, cada um com a dessincronia e a sugestão de `termos validar --gravar` e,
  depois, `termos buscar --gravar`

#### Scenario: Célula pendente de idioma listada
- **WHEN** a célula `es` de "Termos sinônimos ou relacionados" do QT2 está vazia e a de `pt`
  traz `educacional`
- **THEN** a listagem traz, no Bloco 1.2 e sob o QT2, o nó da linha com `educacional` e `es`, e
  a célula vazia com as saídas (versão ou marcador) e as sugestões, e declara que a completude
  é conferida por célula

#### Scenario: Bloco sem ocorrência
- **WHEN** só o Bloco 3 tem ocorrência
- **THEN** a listagem traz os Blocos 1.1 a 1.4 e o Bloco 2, cada um com "— sem ocorrências",
  antes do Bloco 3

#### Scenario: Comando de correção no Bloco 1
- **WHEN** o Bloco 1.3 traz a proposta de forma base de `ontologias`
- **THEN** a ocorrência indica `termos padronizar --gravar` e a recusa no registro

### Requirement: Registro sincronizado com o quadro
O registro de consultas SHALL ter exatamente uma tabela por termo do quadro corrente, sem
termo a mais nem a menos. `termos validar --gravar` SHALL regravá-lo a partir do quadro, sem
revalidar os termos já registrados e preservando os campos das chaves que permanecem. Na mesma
gravação, de modo atômico, SHALL sincronizar o arquivo de termos (`gestao-dos-termos`). As
células pendentes de idioma são consultadas pelo requisito "Sugestão dos instrumentos para
célula pendente". `termos buscar --gravar` SHALL gravar o registro sincronizado depois da
consulta. `protocolo validar --termos` e a fase de consistência MUST reprovar o registro
dessincronizado, nomeando os termos que faltam e os que sobram, e a listagem SHALL recomendar
`termos validar --gravar` para a sincronização e `termos buscar --gravar` para a busca
efetiva. A tabela sem termo no quadro que é variante de caixa ou de número de um termo do
quadro SHALL ser relatada como tal.

#### Scenario: Termo acrescentado ao quadro
- **WHEN** o pesquisador inclui `learning design` na FCT3 em `en` e roda `termos validar --gravar`
- **THEN** as tabelas do termo são criadas no registro de consultas, aguardando consulta, e no
  arquivo de termos, vazia; nenhuma requisição é feita para ele

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `ontologias` da FCT1 em `pt` e roda `termos validar --gravar`
- **THEN** as tabelas do termo saem dos dois arquivos, com o aceite e a contagem que
  tivessem, sem histórico

#### Scenario: Registro dessincronizado
- **WHEN** o quadro foi editado e o registro não foi regravado
- **THEN** `protocolo validar --termos` reprova, nomeando cada termo ausente do registro e cada
  tabela sem termo no quadro, e `termos validar` lista a mesma divergência sob o termo, com a
  sugestão dos dois comandos

#### Scenario: Variante do termo do quadro
- **WHEN** o registro tem `taxonomias` e o quadro, `taxonomia`, na mesma faceta e idioma
- **THEN** a listagem diz que `taxonomias` é variante de `taxonomia` e que a consulta de um
  não vale para o outro

#### Scenario: Campos preservados
- **WHEN** a sincronização regrava os dois arquivos e um termo que permanece tem
  `aceite_ReT = true`
- **THEN** o aceite, a contagem e os campos do script desse termo ficam idênticos

#### Scenario: Gravação interrompida
- **WHEN** a gravação do arquivo de termos falha depois de preparado o registro de consultas
- **THEN** nenhum dos dois arquivos muda

### Requirement: Domínio da recomendação e do aceite
`recomendacao` SHALL admitir só `descritor`, `sinônimo` ou vazio, e é preenchida pelo script.
`aceite_ReT` SHALL ser `true`, `false` ou vazio (`""`), e o vazio ou a ausência significam sem
decisão; é preenchido pelo pesquisador. Outro valor de `aceite_ReT`, ou `recomendacao` fora do
domínio, MUST reprovar em `termos validar` e em `protocolo validar --termos`, nomeando o termo e o
valor. O script MUST NOT recomendar termo livre.

#### Scenario: Parecer fora do domínio
- **WHEN** a tabela de `ontology` traz `aceite_ReT = "aceito"`
- **THEN** `protocolo validar --termos` reprova, nomeando o termo e os valores `true`, `false` e vazio

#### Scenario: Recomendação termo livre
- **WHEN** a tabela traz `recomendacao = "termo livre"`
- **THEN** a leitura reprova, nomeando os valores `descritor` e `sinônimo`

#### Scenario: Caixa diferente
- **WHEN** a tabela traz `aceite_ReT = "OK"`
- **THEN** a leitura reprova, porque o aceite é booleano ou vazio e não admite outro texto

### Requirement: Gravação aplica as ações sobre o quadro
`termos validar --gravar` SHALL aplicar ao quadro, em `[protocolo] controle_terminologico`, a substituição do termo pelo
`termo_adotado`, na mesma lista, e a mudança do termo para o fim da lista da linha
esperada. Na substituição, a tabela do registro SHALL ser transferida ao termo adotado, sem
nova consulta. As STRs SHALL ser regeneradas na mesma gravação, e só os valores alterados mudam, nos arquivos do protocolo.

#### Scenario: Mudança de linha
- **WHEN** `teaching` está em "Termo livre" com `aceite_ReT = true` + `descritor`
- **THEN** o `--gravar` o leva para o fim da lista `en` de `descritores` de FCT2, a STR2 é
  regenerada, e `protocolo validar --termos` deixa de reprovar o termo

#### Scenario: Substituição com transferência
- **WHEN** `vocabulário controlado` tem `aceite_ReT = true` e `termo_adotado =
  "vocabulários controlados"`
- **THEN** o quadro passa a trazer `vocabulários controlados` no lugar, e a tabela dele no
  registro mantém `consultado_em` e o aceite, com `termo_adotado` vazio, sem nova consulta

### Requirement: Quadro na forma sem flexão
O quadro SHALL priorizar a forma sem flexão. O plural MUST NOT ser exigido no quadro: é
derivado por base, na composição de cada base, e a sincronia dos
procedimentos com o quadro é conferida por `buscas validar`, e não por `termos validar`.
A substituição do termo do quadro por um termo adotado que é só o plural dele MUST NOT ser
aplicada; a listagem SHALL relatá-la como dispensada.

#### Scenario: Plural derivado por base
- **WHEN** o QT1 pt traz `taxonomia`
- **THEN** `termos validar` não pede `taxonomias`, e a forma plural, quando a base a usa, sai
  da composição da base

#### Scenario: Procedimento defasado
- **WHEN** o procedimento de uma base difere da geração
- **THEN** a defasagem é relatada por `buscas validar`, e a listagem de `termos validar`
  não a traz

#### Scenario: Termo adotado no plural
- **WHEN** `ontologia` está no quadro com `termo_adotado = "ontologias"`
- **THEN** o `--gravar` não substitui o termo, e a listagem relata a substituição dispensada

### Requirement: Conferência efêmera da versão
`termos validar --versao --faceta FACETA --idioma IDIOMA --termo TERMO...` SHALL consultar cada candidato nos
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
`termos validar --versao` SHALL exigir faceta da tabela de facetas, idioma do cabeçalho diferente do
nativo e ao menos um termo, e MUST NOT aceitar `--gravar` nem `--listar`.
Argumento fora disso MUST terminar com USO, sem requisição. A ajuda de `termos validar --versao`
SHALL mostrar os argumentos e dizer que o comando não grava.

#### Scenario: Idioma nativo
- **WHEN** se executa `termos validar --versao --faceta FCT3 --idioma pt --termo "prática docente"`
- **THEN** a saída tem o código USO, e nenhuma requisição é feita

#### Scenario: Combinado com gravar
- **WHEN** se executa `termos validar --versao --gravar --faceta FCT3 --idioma en --termo "teaching methods"`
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

### Requirement: Seção das STRs na listagem
`termos validar` SHALL exibir, depois dos blocos de pendência, uma seção por faceta com a
diferença entre a STR do protocolo e a STR gerada do quadro: termos a acrescentar, a retirar,
subsumidos e duplicidades. A seção é relato: MUST NOT alterar o código de saída, MUST NOT
gravar e SHALL recomendar `expressoes gerar` para o detalhe.

#### Scenario: Diferença relatada sem reprovar
- **WHEN** o QT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, sem outra
  pendência nos blocos
- **THEN** a seção mostra a STR3 com o termo a retirar, recomenda `expressoes gerar` e o código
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
- **WHEN** a STR3 do protocolo traz um termo que não está no quadro, e o quadro não tem ação a
  aplicar
- **THEN** `termos validar --gravar` regrava só as células de STR divergentes, relata a
  regravação, deixa o quadro idêntico e `protocolo validar --expressoes` deixa de reprovar a STR3

#### Scenario: Ação no quadro também regenera
- **WHEN** o `--gravar` move um termo para a linha esperada e a STR da faceta muda
- **THEN** a STR é regravada na mesma execução, e o restante do protocolo fica idêntico

#### Scenario: Atribuição única violada
- **WHEN** `learning environment` consta do quadro de FCT2 e de FCT4 e se executa `termos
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

### Requirement: Duplicata no QT
A mesma forma MUST NOT constar mais de uma vez do mesmo QT. A comparação SHALL usar a forma
normalizada, sem acento, quando as ocorrências estão no mesmo idioma, e SHALL preservar o
acento quando estão em idiomas diferentes: a grafia que só difere no acento é outra forma. A
duplicata MUST reprovar na etapa 1 e em `protocolo validar --termos`, nomeando o QT, a forma e as
células. A célula esvaziada pela retirada SHALL seguir a regra de completude de idiomas.

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da mesma linha do QT2 em `pt` e em `es`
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
