# Spec Delta

## MODIFIED Requirements

### Requirement: Termo em uma única linha do CT
O mesmo termo, comparado na forma normalizada, MUST NOT constar mais de uma vez da mesma
célula nem de mais de uma linha do mesmo CT no mesmo idioma. A repetição MUST reprovar em
`--conferir`, nomeando a faceta, o idioma, o termo e a célula ou as linhas. A mesma forma em
idiomas diferentes do mesmo CT é admitida e vai ao relatório estrutural quando as linhas
diferem.

#### Scenario: Termo livre e descritor ao mesmo tempo
- **WHEN** `ontology` consta das linhas "Termo livre" e "Descritores correspondentes" do CT1,
  em `en`
- **THEN** `--conferir` reprova, nomeando FCT1, `en`, `ontology` e as duas linhas

#### Scenario: Termo repetido na mesma célula
- **WHEN** a célula "Termo livre" do CT1 em pt traz `ontologia, Ontologia`
- **THEN** `--conferir` reprova, nomeando FCT1, `pt`, `ontologia` e a linha "Termo livre"

#### Scenario: Mesma forma em dois idiomas
- **WHEN** `educacional` consta da linha "Termo livre" do CT2 em `pt` e em `es`
- **THEN** `--conferir` não reprova por repetição entre linhas

### Requirement: Linha do termo confere com a validação terminológica
`--conferir` SHALL calcular a linha esperada de cada termo pela regra de
`validacao-terminologica` ("Linha do termo resulta da decisão do ReT"). A reprovação MUST
incidir só sobre "Descritores correspondentes": termo nessa linha sem decisão de descritor
reprova, e descritor decidido fora dela também, nomeando faceta, idioma, termo, linha atual e
esperada. Para "Termo livre" e "Termos sinônimos ou relacionados", a divergência entre a linha
e a decisão SHALL ser relatada, sem reprovar. Planilha ausente MUST NOT reprovar o termo em
"Termo livre".

#### Scenario: Descritor sem decisão
- **WHEN** a planilha de validação não existe e `ontology` está na linha "Descritores
  correspondentes" do CT1
- **THEN** `--conferir` reprova, dizendo que não há decisão de descritor para o termo

#### Scenario: Planilha ausente com todos os termos livres
- **WHEN** a planilha de validação não existe e todo termo está em "Termo livre"
- **THEN** `--conferir` não reprova pela classificação, e `projeto pendencias` relata a
  validação pendente

#### Scenario: Descritor decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = descritor` para `ontology` (FCT1, en) na
  UNESCO, e o termo está em "Termo livre"
- **THEN** `--conferir` reprova, dizendo que a linha esperada é "Descritores correspondentes"

#### Scenario: Sinônimo de prática de busca sem decisão
- **WHEN** `atividade de ensino` está em "Termos sinônimos ou relacionados" do CT3 em pt e
  não tem decisão em instrumento algum
- **THEN** `--conferir` não reprova pela classificação, e o relato diz que a posição é
  editorial

#### Scenario: Equivalente decidido e ainda em termo livre
- **WHEN** a planilha registra `decisao_ReT = sinônimo ou relacionado` para `thesauri` e o
  termo está em "Termo livre" do CT1 em en
- **THEN** `--conferir` não reprova pela classificação, e o relato nomeia a decisão e a linha

#### Scenario: Planilha ilegível
- **WHEN** a planilha de validação existe e não pode ser lida
- **THEN** `--conferir` termina com DADOS, e a planilha não é tratada como ausente

## ADDED Requirements

### Requirement: Conferência estrutural entre idiomas do quadro
`documentos conferir` SHALL relatar, sem reprovar, por faceta e idioma, a contagem de termos
em cada linha e de células vazias, e cada forma normalizada que aparece em linhas diferentes
entre idiomas do mesmo CT, exibindo a forma de cada idioma e a linha. A conferência é
lexical: MUST NOT parear formas diferentes que designem o mesmo conceito, e a saída MUST
declarar esse limite.

#### Scenario: Mesma forma em linhas diferentes
- **WHEN** `ambiente educacional` está em "Termo livre" no pt e em "Descritores
  correspondentes" no es do CT4
- **THEN** o relato nomeia CT4, as duas linhas e as duas grafias, sem reprovar

#### Scenario: Formas diferentes do mesmo conceito
- **WHEN** `fatores de rendimento escolar` (pt) e `educational environment` (en) designam
  conceitos diferentes
- **THEN** o relatório não os pareia, e a saída diz que a conferência é lexical

#### Scenario: Contagem por faceta e idioma
- **WHEN** a FCT3 pt tem 15 termos em "Termo livre", 1 em "Descritores correspondentes" e a
  célula de "Termos sinônimos ou relacionados" vazia
- **THEN** o relatório traz as duas contagens e a célula vazia
