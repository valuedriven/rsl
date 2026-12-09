## MODIFIED Requirements

### Requirement: Linha do termo confere com a validação terminológica
`--conferir` SHALL calcular a linha esperada de cada termo pela regra de
`validacao-terminologica` ("Linha do termo resulta da decisão do ReT"). A reprovação MUST
incidir só sobre "Descritores correspondentes": termo nessa linha sem decisão de descritor
reprova, e descritor decidido fora dela também, nomeando faceta, idioma, termo, linha atual e
esperada. Para "Termo livre" e "Termos sinônimos ou relacionados", a divergência entre a linha
e a decisão SHALL ser relatada, sem reprovar, salvo o termo só com sugestões, que MUST NOT ser
relatado. Planilha ausente MUST NOT reprovar o termo em "Termo livre".

#### Scenario: Descritor sem decisão
- **WHEN** a planilha de validação não existe e `ontology` está na linha "Descritores
  correspondentes" do QT1
- **THEN** `--conferir` reprova, dizendo que não há decisão de descritor para o termo

#### Scenario: Planilha ausente com todos os termos livres
- **WHEN** a planilha de validação não existe e todo termo está em "Termo livre"
- **THEN** `--conferir` não reprova pela classificação, e `pendencias mostrar` relata a
  validação pendente

#### Scenario: Descritor decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = descritor` para `ontology` (FCT1, en) na
  UNESCO, e o termo está em "Termo livre"
- **THEN** `--conferir` reprova, dizendo que a linha esperada é "Descritores correspondentes"

#### Scenario: Sinônimo de prática de busca sem decisão
- **WHEN** `atividade de ensino` está em "Termos sinônimos ou relacionados" do QT3 em pt, com
  recomendação de instrumento e sem aceite
- **THEN** `--conferir` não reprova pela classificação, e o relato diz que a posição é
  editorial

#### Scenario: Sugestão em termos relacionados
- **WHEN** `contexto educacional` está em "Termos sinônimos ou relacionados" do QT4 em pt e só
  tem sugestões, com ou sem aceite
- **THEN** `--conferir` não reprova nem relata o termo pela classificação

#### Scenario: Equivalente decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = sinônimo ou relacionado` para `thesauri` e o
  termo está em "Termo livre" do QT1 em en
- **THEN** `--conferir` não reprova pela classificação, e o relato nomeia a decisão e a linha

#### Scenario: Planilha ilegível
- **WHEN** a planilha de validação existe e não pode ser lida
- **THEN** `--conferir` termina com DADOS, e a planilha não é tratada como ausente
