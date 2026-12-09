## MODIFIED Requirements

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
`documentos validar`. Com a validação incompleta, essa divergência SHALL ser relatada, com o
número de termos sem aceite. Fora disso, a divergência SHALL ser relatada, e não reprovada.
Termo com `aceite_ReT = true` e sem recomendação, e termo só com sugestões, qualquer que seja o
aceite, em "Termo livre" ou em "Termos sinônimos ou relacionados", MUST NOT ser relatados: a
posição é do ReT.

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

#### Scenario: Aceito sem recomendação
- **WHEN** `modelo conceitual` (FCT1, pt) tem `aceite_ReT = true`, sem recomendação, e está
  em "Termos sinônimos ou relacionados"
- **THEN** nem `documentos validar` nem `termos validar` relatam o termo

#### Scenario: Sugestão recusada
- **WHEN** `contexto educacional` (FCT4, pt) só tem sugestões, `aceite_ReT = false`, e está
  em "Termos sinônimos ou relacionados"
- **THEN** nem `documentos validar` nem `termos validar` relatam o termo, e nada é adotado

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
- **THEN** o item vai para `termos_localizados`, à disposição do ReT, e `recomendacao` fica
  vazia

#### Scenario: Sem sugestão
- **WHEN** `suggestDetails` não devolve item
- **THEN** o instrumento não acrescenta termo; sem termo de instrumento algum,
  `termos_localizados` é `["sem sugestões"]`

#### Scenario: Candidato não classifica o termo
- **WHEN** o termo só tem sugestões e `aceite_ReT` está vazio
- **THEN** não há linha esperada, o termo não é pendência de aceite, e a linha dele não é
  relatada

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
com `termos sugerir` e `versoes validar`, para a célula pendente; a edição do quadro pelo ReT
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
