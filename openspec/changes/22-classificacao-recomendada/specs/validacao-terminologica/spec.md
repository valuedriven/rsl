# Delta: validacao-terminologica

## MODIFIED Requirements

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
- **WHEN** `ontology` (FCT1, en) tem `classificacao_recomendada = descritor` e `aceite_ReT = true`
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
- **WHEN** `ontology` tem `classificacao_recomendada = descritor` e `aceite_ReT = false`
- **THEN** não há linha esperada, e, com a validação completa, o termo em "Descritores
  correspondentes" reprova

#### Scenario: Instrumento manual pendente
- **WHEN** `learning context` (FCT4, en) só tem instrumento `Manual` e a tabela dele não tem
  recomendação
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Proposta da máquina sem decisão
- **WHEN** `ontology` tem `classificacao_recomendada = descritor` e `aceite_ReT` vazio
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Planilha ausente
- **WHEN** o registro não existe
- **THEN** não há linha esperada para termo algum, a validação é incompleta, e o termo em
  "Descritores correspondentes" é relatado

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
- **WHEN** `educacional` (FCT2, pt) é consultado e só recebe sugestões por prefixo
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
- **WHEN** `teaching methods` (FCT3, en) foi consultado e a UNESCO o devolveu como preferido
- **THEN** a tabela do termo no arquivo de termos traz `consultado_em`,
  `origem_da_consulta = "automática"`, `termos_localizados = ["Teaching methods (unesco)"]`,
  `termo_recomendado` e `classificacao_recomendada = "descritor"`, seguidos de
  `termo_adotado = ""` e `aceite_ReT = ""`

#### Scenario: Termo ainda não consultado
- **WHEN** um termo do quadro ainda não foi consultado
- **THEN** a tabela do termo não traz `consultado_em`, e a listagem o mostra aguardando
  consulta

#### Scenario: Mesma forma em dois idiomas na tabela do termo
- **WHEN** `ontologia` consta da FCT1 em `pt` e em `es`
- **THEN** há duas tabelas, uma por idioma, cada uma com a sua consulta, e nenhuma reprova por
  chave repetida

#### Scenario: Campo de nome antigo
- **WHEN** uma tabela do arquivo de termos traz `termo_informado`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e o campo como
  desconhecido

