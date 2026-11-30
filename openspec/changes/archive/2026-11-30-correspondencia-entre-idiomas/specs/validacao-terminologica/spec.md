# Spec Delta

## MODIFIED Requirements

### Requirement: Rótulo encontrado é proposto como descritor
Termo cujo rótulo casa exatamente com um termo **preferido** do instrumento SHALL receber
`status_proposto` de descritor. Rótulo que casa com termo **não preferido** SHALL receber
`status_proposto` de equivalente USE/UP, com recomendação para "Termos sinônimos ou
relacionados". Termo sem casamento exato SHALL seguir a consulta de similaridade e, sem
candidato, receber estatuto de não localizado. A proposta MUST NOT preencher `decisao_ReT`
nem afirmar a linha do termo.

#### Scenario: Termo preferido
- **WHEN** `ontology` casa com um descritor preferido do instrumento
- **THEN** `status_proposto` é de descritor, e `rotulo_autorizado` traz o rótulo do instrumento

#### Scenario: Termo não preferido
- **WHEN** `contexto de aprendizaje` casa com o termo não preferido `Ambiente educacional` da
  UNESCO
- **THEN** `status_proposto` é de equivalente USE/UP, a recomendação é "Termos sinônimos ou
  relacionados", e `decisao_ReT` fica vazia

#### Scenario: Sem casamento exato
- **WHEN** a busca devolve só `learning environments` para `learning environment`, e a consulta por prefixo não dá item único
- **THEN** `status_proposto` é de não localizado, a linha não é afirmada pela proposta, e
  `decisao_ReT` fica vazia

### Requirement: Linha do termo resulta da decisão do ReT
A linha esperada de um termo no CT SHALL ser calculada sobre as decisões do ReT desse termo,
na faceta e no idioma dele, nos instrumentos planejados para ele: `descritores`, se alguma
decisão for `descritor`; senão `relacionados`, se alguma for `sinônimo ou relacionado`;
senão **sem recomendação**. `status_proposto` MUST NOT entrar no cálculo. Fora de "Descritores
correspondentes", a linha esperada é recomendação: a divergência entre ela e a linha do
quadro SHALL ser relatada por `documentos conferir`, e não reprovada.

#### Scenario: Descritor em um instrumento
- **WHEN** `ontology` (FCT1, en) é `descritor` na UNESCO e `termo livre` no ERIC
- **THEN** a linha esperada é "Descritores correspondentes"

#### Scenario: Equivalente sem descritor
- **WHEN** `thesauri` (FCT1, en) é `sinônimo ou relacionado` na UNESCO e não tem outra decisão
- **THEN** a linha esperada é "Termos sinônimos ou relacionados"

#### Scenario: Instrumento manual pendente
- **WHEN** `learning context` (FCT4, en) está pendente de validação manual num instrumento
  declarado `Manual` e não tem decisão em outro instrumento
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Proposta da máquina sem decisão
- **WHEN** `ontology` tem `status_proposto` de descritor autorizado na UNESCO e `decisao_ReT`
  vazia
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

#### Scenario: Planilha ausente
- **WHEN** o arquivo de decisões não existe
- **THEN** não há linha esperada para termo algum, e nenhuma linha é imposta

### Requirement: Termo sem casamento exato consulta a similaridade
Termo sem casamento exato SHALL ser submetido à consulta por prefixo do serviço
(`suggestDetails`), com o termo inteiro, no mesmo endereço resolvido. Com um único item
devolvido, a linha SHALL receber `status_proposto` de candidato por similaridade, com
rótulo, identificador, forma no instrumento e relações do item, qualquer que seja a forma do
item e a posição do termo no rótulo. A proposta MUST NOT preencher `decisao_ReT`, propor
descritor ou afirmar a linha.

#### Scenario: Item único
- **WHEN** `teaching method` não casa exatamente no ERIC, e `suggestDetails` devolve só `Teaching Methods`
- **THEN** `status_proposto` é de candidato por similaridade, `sugestao_similar` traz `Teaching Methods`, e `rotulo_autorizado` e `uri_conceito` são os desse item

#### Scenario: Item único por entrada não preferida
- **WHEN** o único item devolvido casa pela entrada não preferida `Self teaching methods`, que remete a `Self instruction`
- **THEN** `status_proposto` é de candidato, `rotulo_autorizado` traz `Self instruction`, `forma_no_instrumento` é não preferido, e `sugestao_similar` traz a entrada e o preferido

#### Scenario: Item único com o termo no meio do rótulo
- **WHEN** o único item devolvido para `ambiente educacional` é o preferido `Organização do Ambiente Educacional`
- **THEN** `status_proposto` é de candidato, a conferir pelo ReT

#### Scenario: Sem sugestão
- **WHEN** `suggestDetails` não devolve item
- **THEN** `status_proposto` é de não localizado, e `sugestao_similar` registra que o serviço não sugeriu termo

#### Scenario: Candidato não classifica o termo
- **WHEN** a linha é candidata por similaridade e `decisao_ReT` está vazia
- **THEN** não há linha esperada, e a linha fica a decidir pelo ReT

### Requirement: Vários itens não são escolhidos pelo cliente
Com mais de um item devolvido pela consulta por prefixo, o cliente MUST NOT escolher entre
eles: a linha SHALL ficar não localizada, sem linha afirmada, com todos os itens devolvidos
em `sugestao_similar`, e a escolha é do ReT. `observacao_tecnica` SHALL registrar quantos
itens vieram e a contagem declarada pelo serviço, pois a lista pode ter sido limitada por
ele.

#### Scenario: Vários itens
- **WHEN** `suggestDetails` devolve `Self instruction`, `Teaching method innovations` e `Teaching methods` para `teaching method` na UNESCO
- **THEN** `status_proposto` é de não localizado, os campos de conceito ficam vazios, `sugestao_similar` traz os três, com rótulo e identificador, na ordem do serviço, e `observacao_tecnica` registra 3 itens e a contagem do serviço

### Requirement: Linha não localizada sem similaridade volta a aguardar consulta
Linha sem `decisao_ReT`, de instrumento `Automático`, com `status_proposto` de não localizado
e `sugestao_similar` vazia SHALL voltar a aguardar consulta. Linha nessa situação com
`decisao_ReT` MUST ser preservada sem reconsulta.

#### Scenario: Linha da validação anterior
- **WHEN** a linha de `teaching method` no ERIC é não localizada, sem `sugestao_similar` e sem decisão
- **THEN** a linha volta a aguardar consulta, e `termos validar eric` a consulta de novo

#### Scenario: Linha já consultada sem sugestão
- **WHEN** a linha é não localizada e `sugestao_similar` registra que não houve sugestão
- **THEN** a linha não é reconsultada

#### Scenario: Linha com decisão
- **WHEN** a linha é não localizada, sem `sugestao_similar`, com `decisao_ReT = termo livre`
- **THEN** a linha não é reconsultada nem alterada

## ADDED Requirements

### Requirement: Recomendação de termos e versões pela interface
`termos recomendar` SHALL, para um termo e um idioma-alvo, consultar os instrumentos
`Automático` que cobrem esse idioma e as relações do termo de origem, e imprimir os
candidatos com identificador, o tipo da relação (USE/UP, TG, TE ou TR) e o grupo sugerido:
"Descritores correspondentes" para o rótulo preferido; "Termos sinônimos ou relacionados"
para USE/UP e TR; nenhum grupo para o termo sem relação, porque "Termo livre" é decisão do
ReT. MUST NOT gravar, registrar decisão ou escolher termo.

#### Scenario: Candidatos impressos
- **WHEN** se executa `termos recomendar` para `fatores de rendimento escolar`, `pt` → `en`
- **THEN** a saída traz os candidatos dos instrumentos de en, com identificador, instrumento
  de origem e grupo sugerido

#### Scenario: Tipo de relação nomeado
- **WHEN** o termo de origem tem equivalentes USE/UP e termos relacionados TR
- **THEN** a saída distingue os dois tipos e sugere "Termos sinônimos ou relacionados" para
  ambos

#### Scenario: Termo livre não é recomendado
- **WHEN** a consulta não devolve relação nem casamento
- **THEN** a saída não sugere "Termo livre", e diz que a linha é decisão do ReT

#### Scenario: Nada é gravado
- **WHEN** a recomendação termina, com ou sem candidato
- **THEN** o protocolo e os registros ficam idênticos ao estado anterior

#### Scenario: Falha de fonte externa
- **WHEN** o instrumento responde 429 durante a recomendação
- **THEN** a consulta para, nenhuma nova requisição é feita e a saída termina com
  FONTE_EXTERNA

### Requirement: Inclusão do termo recomendado é ato do pesquisador
A inclusão de termo no quadro SHALL ser ato do pesquisador, ou do agente com autorização
expressa dele. A recomendação MUST NOT alterar o `.md` nem o quadro.

#### Scenario: Inclusão não autorizada
- **WHEN** o pesquisador não autoriza a inclusão do candidato
- **THEN** nenhum termo é acrescentado ao quadro, e o `.md` permanece idêntico
