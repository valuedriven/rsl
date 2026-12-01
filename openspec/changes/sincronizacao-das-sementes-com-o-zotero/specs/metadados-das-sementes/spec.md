# Spec Delta

## ADDED Requirements

### Requirement: Sincronização da coleção pelo arquivo de sementes
`sementes sincronizar` SHALL comparar o arquivo de sementes com a coleção de sementes lida do
Zotero pela via de `[zotero] acesso` e imprimir o plano por semente e por item: acrescentar
item da biblioteca, criar item, retirar da coleção, pendência. Sem `--gravar`, o comando MUST
NOT gravar nada no Zotero nem na cópia em `[dados] zotero`.

#### Scenario: Ensaio
- **WHEN** se executa `sementes sincronizar` sem `--gravar`, e o arquivo tem uma semente sem item na coleção
- **THEN** o plano nomeia a semente, o DOI e a ação prevista, nenhum item do Zotero muda e a cópia da coleção continua a mesma

#### Scenario: Coleção já alinhada
- **WHEN** todo DOI do arquivo tem um item na coleção e todo item da coleção tem DOI do arquivo
- **THEN** o plano diz que não há alinhamento a fazer

### Requirement: Arquivo de sementes da sincronização
`sementes sincronizar` SHALL ler o arquivo de `[documentos] sementes` ou, com `--sementes
CAMINHO`, o arquivo indicado, e usar o mesmo arquivo em todas as etapas que encadeia. A
leitura SHALL aplicar o esquema do arquivo de sementes sem exigir item na cópia da coleção.
Arquivo fora do esquema MUST reprovar com PROTOCOLO_ILEGIVEL antes de qualquer pedido ao
Zotero ou a fonte externa.

#### Scenario: Arquivo indicado na linha de comando
- **WHEN** se executa `sementes sincronizar --sementes tmp/sementes_teste.toml`
- **THEN** o plano compara a coleção com as sementes desse arquivo, e não com as de `[documentos] sementes`

#### Scenario: Semente nova ainda sem item
- **WHEN** o arquivo traz uma semente cujo DOI nenhum item da cópia tem
- **THEN** a leitura da sincronização aprova, e a semente entra no plano como sem item

#### Scenario: Arquivo fora do esquema
- **WHEN** uma semente do arquivo não traz `doi`
- **THEN** a saída tem o código PROTOCOLO_ILEGIVEL, nomeando a semente e o campo, e nenhum pedido sai ao Zotero

#### Scenario: Caminho inexistente
- **WHEN** se executa `sementes sincronizar --sementes nao_existe.toml`
- **THEN** a saída tem o código DADOS, nomeando o caminho, e nenhum pedido sai ao Zotero

### Requirement: Item da biblioteca procurado pelo DOI
Para cada semente sem item na coleção, o comando SHALL procurar o DOI entre os itens da
biblioteca da coleção de sementes, um pedido por semente, e casar pelo DOI normalizado, como a
leitura casa semente e item. Exatamente um item SHALL ser acrescentado à coleção, sem apagar
outra coleção do item. Mais de um item com o DOI MUST ficar como pendência, sem escolha.

#### Scenario: Item já na biblioteca
- **WHEN** a semente SE20 tem DOI de um item que está na biblioteca e fora da coleção de sementes
- **THEN** com `--gravar`, o item passa a estar também na coleção de sementes, e nenhum item novo é criado

#### Scenario: Dois itens com o mesmo DOI
- **WHEN** a biblioteca tem dois itens com o DOI da semente
- **THEN** a semente fica como pendência, com as chaves dos dois itens, e nenhum é acrescentado nem criado

#### Scenario: Resultado da busca com DOI diferente
- **WHEN** a busca devolve um item cujo DOI normalizado não é o da semente
- **THEN** o item não conta como achado

### Requirement: Item criado pelo registro do DOI
Semente sem item na biblioteca SHALL ganhar item novo, na coleção de sementes, com os dados do
registro do DOI no Crossref ou, na falta dele, na OpenAlex: tipo, título, autores, ano,
veículo, volume, número, páginas e DOI. A resposta SHALL ir ao cache de `[dados] metadados`.
Registro sem título, autor ou ano MUST deixar pendência, sem criar item.

#### Scenario: Registro completo no Crossref
- **WHEN** a semente não tem item na biblioteca e o Crossref traz título, autores e ano
- **THEN** com `--gravar`, o item criado tem esses dados e o DOI, e está na coleção de sementes

#### Scenario: Sem registro no Crossref
- **WHEN** o Crossref responde 404 e a OpenAlex traz o registro
- **THEN** o item é criado com os dados da OpenAlex, e o relato nomeia a fonte usada

#### Scenario: Registro incompleto
- **WHEN** nem o Crossref nem a OpenAlex trazem o ano da semente
- **THEN** a semente fica como pendência, com o campo que falta, e nenhum item é criado

#### Scenario: Falha da fonte externa
- **WHEN** a consulta ao Crossref recebe erro diferente de 404
- **THEN** o comando sai com FONTE_EXTERNA, sem nova tentativa nem consulta à OpenAlex para essa semente

### Requirement: Item fora do arquivo de sementes retirado da coleção
O comando SHALL retirar da coleção de sementes todo item de topo cujo DOI não está no arquivo
de sementes, inclusive o item sem DOI. A retirada MUST NOT apagar o item da biblioteca nem
tirá-lo de outra coleção. O plano SHALL nomear cada item pela chave, pelo DOI, se houver, e
pelo título.

#### Scenario: Semente retirada do arquivo
- **WHEN** a tabela da semente de DOI `10.5753/wetie.2023.236130` sai do arquivo de sementes e se executa `sementes sincronizar --gravar`
- **THEN** o item sai da coleção de sementes e continua na biblioteca do grupo

#### Scenario: Item sem DOI na coleção
- **WHEN** a coleção tem um item de topo sem DOI
- **THEN** o plano o lista para retirar, pela chave e pelo título

### Requirement: Gravação da sincronização
Com `--gravar` e algo a alinhar, o comando SHALL guardar a cópia corrente em `[dados]
restauracao` antes do primeiro pedido de escrita e gravar item a item, com o controle de
versão do item. Conflito de versão, limite de uso, pedido de espera ou outra recusa MUST
interromper sem nova tentativa, nomeando o item e os já gravados.

#### Scenario: Conflito na retirada
- **WHEN** o item a retirar mudou no Zotero depois da leitura da coleção
- **THEN** a gravação para nesse item com FONTE_EXTERNA, os anteriores ficam gravados e nenhuma etapa encadeada roda

#### Scenario: Nada a alinhar
- **WHEN** se executa `sementes sincronizar --gravar` com a coleção já alinhada
- **THEN** nenhum ponto de restauração é criado, e o comando segue para as etapas encadeadas

### Requirement: Complemento encadeado à sincronização
Com `--gravar`, depois do alinhamento, o comando SHALL executar, em ordem e com o mesmo
arquivo de sementes, `sementes copiar`, `sementes metadados`, `sementes metadados --fonte
crossref` e `sementes completar --gravar`. A falha de uma etapa MUST interromper as
seguintes, com o código dela e o nome da etapa. Semente ainda pendente MUST parar o comando
com DADOS depois da cópia.

#### Scenario: Sincronização completa
- **WHEN** se executa `sementes sincronizar --gravar` e toda semente termina com item na coleção
- **THEN** a cópia é regravada, o cache de metadados recebe as respostas que faltavam e o resumo e as etiquetas são completados no Zotero

#### Scenario: Pendência de item
- **WHEN** uma semente fica sem item depois do alinhamento
- **THEN** a cópia é regravada, o comando sai com DADOS, nomeando a semente e o motivo, e `sementes metadados` não roda

#### Scenario: Falha na OpenAlex
- **WHEN** a etapa `sementes metadados` recebe erro da OpenAlex
- **THEN** o comando sai com FONTE_EXTERNA, nomeando a etapa, e `sementes completar --gravar` não roda

#### Scenario: Ensaio sem encadeamento
- **WHEN** se executa `sementes sincronizar` sem `--gravar`
- **THEN** nenhuma etapa encadeada roda
