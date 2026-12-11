## MODIFIED Requirements

### Requirement: Alvo do complemento
`corpus complementar` SHALL aceitar exatamente um destes alvos:
- `<base> [<expressao>] [--execucao <id>]`: os itens das coleções das execuções válidas da
  base;
- `--colecao <chave>`: os itens de topo de uma coleção do Zotero;
- `--item <chave>`: um único item.

`--biblioteca` escolhe a biblioteca. Sem ela, vale a biblioteca das buscas. Nenhum alvo, ou
mais de um, MUST sair com USO.

#### Scenario: Execuções de uma base
- **WHEN** se executa `corpus complementar --base wos --expressao EB4`
- **THEN** o plano cobre os itens das coleções das execuções válidas da EB4 da WoS, e as
  execuções vencidas aparecem como excluídas

#### Scenario: Coleção do Zotero
- **WHEN** se executa `corpus complementar --colecao ABCD1234`
- **THEN** o plano cobre os itens de topo dessa coleção na biblioteca das buscas

#### Scenario: Item de outra biblioteca
- **WHEN** se executa `corpus complementar --item WXYZ9876 --biblioteca groups/5969244`
- **THEN** o plano cobre só esse item, lido nessa biblioteca

#### Scenario: Dois alvos
- **WHEN** se executa `corpus complementar --base wos --item WXYZ9876`
- **THEN** a saída termina com USO e nada é lido

#### Scenario: Execução inexistente
- **WHEN** `--execucao` nomeia uma execução que não está registrada na base
- **THEN** a saída termina com DADOS e nomeia as execuções disponíveis

### Requirement: Campos do complemento parametrizados
Os campos SHALL vir de `--campos`, uma lista separada por vírgulas, ou, na falta dela, de
`[metadados] campos`. Os valores aceitos são `resumo`, `palavras_chave` e `idioma`. Um nome
fora desse conjunto MUST sair com USO, se vier da opção, ou com CONFIGURACAO, se vier da
configuração. Campo não pedido MUST NOT ser consultado nem gravado.

#### Scenario: Só palavras-chave
- **WHEN** se executa `corpus complementar --base wos --campos palavras_chave --gravar`
- **THEN** só as palavras-chave são gravadas; o resumo e o idioma ficam como estavam, mesmo
  vazios

#### Scenario: Campo desconhecido
- **WHEN** se executa `corpus complementar --base wos --campos autores`
- **THEN** a saída termina com USO, nomeia `autores` e lista os campos aceitos

### Requirement: Plano e gravação do complemento
Sem `--gravar`, o comando SHALL ler os itens do alvo no Zotero e o cache de metadados e
imprimir o plano. O plano mostra, por item, os campos a gravar e a fonte, e conta os DOIs
ainda não consultados e os itens sem DOI. Sem `--gravar`, MUST NOT haver consulta a fonte
externa nem gravação no Zotero.

Com `--gravar`, o comando SHALL:
- consultar as fontes uma vez por DOI, com pausa, só para os DOIs sem resultado no cache de
  metadados;
- guardar um ponto de restauração do alvo em `[temporarios] restauracao`;
- gravar item a item, com controle de versão.

Resposta diferente de 200 e 404, erro de rede, captcha, limite, pedido de espera ou conflito
de versão SHALL interromper o comando sem nova tentativa e sem outra fonte, nomeando o que
já foi gravado. A consulta MUST NOT enviar identificação pessoal do pesquisador.

#### Scenario: Plano sem gravar
- **WHEN** se executa `corpus complementar --base wos --expressao EB4` sem `--gravar`
- **THEN** a saída mostra o plano, nenhum pedido vai à OpenAlex nem ao Crossref, e nada é
  gravado no Zotero

#### Scenario: Limite na OpenAlex
- **WHEN** a OpenAlex responde 429 durante as consultas
- **THEN** as respostas anteriores ficam no cache, o Crossref não é consultado, nada é gravado
  no Zotero, e a saída nomeia o DOI, o código e quantos DOIs faltam

#### Scenario: Item sem DOI
- **WHEN** o alvo tem itens sem DOI
- **THEN** o plano os conta e lista por título, e nenhum deles é consultado nem gravado
