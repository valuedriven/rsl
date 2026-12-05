# Spec Delta

## MODIFIED Requirements

### Requirement: Linha do termo resulta da decisão do ReT
A linha esperada de um termo no CT SHALL ser calculada sobre a tabela desse termo, na faceta
e no idioma dele: `descritores`, se `parecer_ReT = ok` e `recomendacao = descritor`;
`relacionados`, se `parecer_ReT = ok` e `recomendacao = sinônimo`; senão **sem
recomendação**. Com a validação completa (registro presente e todo termo do quadro com
parecer), termo em "Descritores correspondentes" sem linha esperada `descritores`, e termo
com linha esperada `descritores` fora dela, MUST reprovar em `documentos validar`. Com a
validação incompleta, essa divergência SHALL ser relatada, com o número de termos sem
parecer. Fora disso, a divergência SHALL ser relatada, e não reprovada.

#### Scenario: Descritor em um instrumento
- **WHEN** `ontology` (FCT1, en) tem `recomendacao = descritor` e `parecer_ReT = ok`
- **THEN** a linha esperada é "Descritores correspondentes"

#### Scenario: Descritor aceito fora da linha
- **WHEN** o mesmo termo está em "Termo livre" no quadro e todo termo do quadro tem parecer
- **THEN** `documentos validar` reprova, nomeando o termo e a linha esperada

#### Scenario: Validação incompleta
- **WHEN** algum termo do quadro ainda não tem parecer, e um termo está em "Descritores
  correspondentes" sem `ok` + `descritor`
- **THEN** `documentos validar` não reprova por isso; relata a divergência como validação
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

### Requirement: Registro sincronizado com o quadro
O registro SHALL ter exatamente uma tabela por termo do quadro corrente, sem termo a mais
nem a menos. `termos validar --gravar` SHALL regravá-lo a partir do quadro, sem busca,
preservando os campos das chaves que permanecem; `termos buscar --gravar` SHALL gravar o
registro sincronizado depois da consulta. `documentos validar` e a fase de consistência MUST reprovar o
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
- **THEN** `documentos validar` reprova, nomeando cada termo ausente do registro e cada
  tabela sem termo no quadro, e `termos validar` lista a mesma divergência sob o termo, com a
  sugestão dos dois comandos

#### Scenario: Variante do termo do quadro
- **WHEN** o registro tem `taxonomias` e o quadro, `taxonomia`, na mesma faceta e idioma
- **THEN** a listagem diz que `taxonomias` é variante de `taxonomia` e que a consulta de um
  não vale para o outro

#### Scenario: Campos preservados
- **WHEN** a sincronização regrava o registro e um termo que permanece tem `parecer_ReT = "ok"`
- **THEN** o parecer e os campos do script desse termo ficam idênticos

### Requirement: Domínio da recomendação e do parecer
`recomendacao` SHALL admitir só `descritor`, `sinônimo` ou vazio, e é preenchida pelo script.
`parecer_ReT` SHALL admitir só `ok`, `não` ou vazio, sem distinção de caixa, e é preenchido
pelo pesquisador. Valor fora do domínio MUST reprovar em `termos validar` e em `documentos validar`, nomeando o termo e o valor. O script MUST NOT recomendar termo livre.

#### Scenario: Parecer fora do domínio
- **WHEN** a tabela de `ontology` traz `parecer_ReT = "aceito"`
- **THEN** `documentos validar` reprova, nomeando o termo e os valores `ok` e `não`

#### Scenario: Recomendação termo livre
- **WHEN** a tabela traz `recomendacao = "termo livre"`
- **THEN** a leitura reprova, nomeando os valores `descritor` e `sinônimo`

#### Scenario: Caixa diferente
- **WHEN** a tabela traz `parecer_ReT = "OK"`
- **THEN** o valor é lido como `ok`

### Requirement: Gravação aplica as ações sobre o quadro
`termos validar --gravar` SHALL aplicar ao quadro do protocolo a substituição do termo pelo
`termo_adotado`, na mesma célula, e a mudança do termo para o fim da célula da linha
esperada. Na substituição, a tabela do registro SHALL ser transferida ao termo adotado, sem
nova consulta. As STRs SHALL ser regeneradas na mesma gravação, e só as linhas de tabela
alteradas mudam.

#### Scenario: Mudança de linha
- **WHEN** `teaching` está em "Termo livre" com `ok` + `descritor`
- **THEN** o `--gravar` o leva para o fim de "Descritores correspondentes" do CT2 en, a STR2 é
  regenerada, e `documentos validar` deixa de reprovar o termo

#### Scenario: Substituição com transferência
- **WHEN** `vocabulário controlado` tem `parecer_ReT = "ok"` e `termo_adotado =
  "vocabulários controlados"`
- **THEN** o quadro passa a trazer `vocabulários controlados` no lugar, e a tabela dele no
  registro mantém `consultado_em` e o parecer, com `termo_adotado` vazio, sem nova consulta

### Requirement: Sugestão dos instrumentos para célula pendente
`termos sugerir` SHALL consultar os instrumentos a partir dos termos nativos da
linha de cada célula pendente e imprimir os candidatos no idioma da célula, sem gravar e sem
depender da etapa 1. MUST NOT ser combinado com `--gravar`.

#### Scenario: Sugestão dos instrumentos
- **WHEN** se executa `termos sugerir` com a célula `en` pendente
- **THEN** a saída traz, sob a célula, os candidatos em `en` a partir de cada termo nativo da
  linha, e o registro e o protocolo ficam idênticos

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

### Requirement: Conferência efêmera da versão
`versoes validar FACETA IDIOMA TERMO...` SHALL consultar cada candidato nos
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
`versoes validar` SHALL exigir faceta da tabela de facetas, idioma do cabeçalho diferente do
nativo e ao menos um termo, e MUST NOT aceitar `--gravar` nem `--listar`.
Argumento fora disso MUST terminar com USO, sem requisição. A ajuda de `versoes validar`
SHALL mostrar os argumentos e dizer que o comando não grava.

#### Scenario: Idioma nativo
- **WHEN** se executa `versoes validar FCT3 pt "prática docente"`
- **THEN** a saída tem o código USO, e nenhuma requisição é feita

#### Scenario: Combinado com gravar
- **WHEN** se executa `versoes validar --gravar FCT3 en "teaching methods"`
- **THEN** a saída tem o código USO, e nada é consultado nem gravado

#### Scenario: Ajuda
- **WHEN** se executa `versoes validar -h`
- **THEN** a ajuda mostra `FACETA IDIOMA TERMO...` e diz que nada é gravado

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
  regravação, deixa o quadro idêntico e `documentos validar` deixa de reprovar a STR3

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
violada e a mudança do protocolo durante a execução impedem a gravação; e que `documentos validar` deixa de reprovar depois da regeneração.

#### Scenario: STR divergente sem ação no quadro
- **WHEN** o autoteste edita uma STR numa cópia e executa `termos validar` e `termos validar
  --gravar`
- **THEN** a listagem relata a diferença sem reprovar, o `--gravar` corrige a STR, e
  `documentos validar` passa a aceitar a cópia

#### Scenario: Trava da atribuição única
- **WHEN** o autoteste injeta o mesmo termo em duas facetas e executa `termos validar
  --gravar`
- **THEN** a gravação é recusada, o protocolo da cópia fica idêntico e o caso falha se a
  recusa não ocorrer

### Requirement: Termo livre sem recomendação
Nenhuma saída de `termos validar`, de `termos buscar`, de `termos sugerir` nem de
`versoes validar` MUST sugerir "Termo livre" como linha de um termo em qualquer idioma.

#### Scenario: Candidato sem autoridade
- **WHEN** `versoes validar` confere um candidato que nenhum instrumento casa
- **THEN** a saída não sugere linha alguma, nem "Termo livre"

### Requirement: Autoteste da trava e da versão
O autoteste SHALL verificar, sobre quadros e respostas em memória:

- que a célula vazia de outro idioma bloqueia a etapa 2;
- que o marcador libera a célula;
- que a reprovação da consistência do quadro bloqueia, e a dessincronia do registro e a
  padronização não;
- que `versoes validar` não grava, não sugere "Termo livre" e não sugere linha por prefixo.

Cada regra MUST ter um caso que falha quando ela é desligada.

#### Scenario: Trava desligada
- **WHEN** o `--gravar` consulta com célula pendente de idioma
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Versão gravada
- **WHEN** `versoes validar` altera o registro ou o protocolo
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Linha por prefixo
- **WHEN** `versoes validar` sugere linha para candidato só com sugestões por prefixo
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Autoteste da listagem por termo e da busca separada
O autoteste SHALL verificar, sobre cópias, que
`termos validar --gravar` sincroniza sem requisição e `termos buscar --gravar` é travado no
mesmo estado; que a ocorrência fica sob o bloco, o CT e o termo; que a sugestão do registro
filtra o idioma; que `termos sugerir` não grava; que a substituição pelo plural é dispensada; e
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
