## MODIFIED Requirements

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
- **WHEN** se executa `registros complementar wos EB4` sem `--gravar`
- **THEN** a saída mostra o plano, nenhum pedido vai à OpenAlex nem ao Crossref, e nada é
  gravado no Zotero

#### Scenario: Limite na OpenAlex
- **WHEN** a OpenAlex responde 429 durante as consultas
- **THEN** as respostas anteriores ficam no cache, o Crossref não é consultado, nada é gravado
  no Zotero, e a saída nomeia o DOI, o código e quantos DOIs faltam

#### Scenario: Item sem DOI
- **WHEN** o alvo tem itens sem DOI
- **THEN** o plano os conta e lista por título, e nenhum deles é consultado nem gravado
