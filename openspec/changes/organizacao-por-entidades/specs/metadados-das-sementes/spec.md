## MODIFIED Requirements

### Requirement: Caches das sementes na pasta de temporários
A cópia da coleção (`[temporarios] zotero`), as respostas da OpenAlex e do Crossref (`[temporarios] metadados`) e os pontos de restauração (`[temporarios] restauracao`) SHALL ficar dentro da pasta de
`[temporarios] pasta`, fora do controle de versão e regeneráveis a partir do Zotero e das
fontes. A configuração MUST reprovar com CONFIGURACAO, nomeando a chave, quando uma delas
aponta caminho fora dessa pasta.

#### Scenario: Cópia em data/
- **WHEN** `[temporarios] zotero = "data/zotero_sementes.json"` e `[temporarios] pasta = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[temporarios] zotero`

#### Scenario: Respostas na evidência versionada
- **WHEN** `[temporarios] metadados = "data/evidencia"` e `[temporarios] pasta = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[temporarios] metadados`

#### Scenario: Caches dentro da pasta
- **WHEN** `[temporarios] zotero`, `[temporarios] metadados` e `[temporarios] restauracao` apontam caminhos
  dentro de `[temporarios] pasta`
- **THEN** a configuração não reprova por essas chaves

### Requirement: Cópia da coleção do Zotero
A etapa de cópia de `sementes sincronizar --gravar` SHALL ler, pela via de acesso de `[zotero] acesso`, os itens de topo da
coleção configurada em `[zotero]` e gravar a resposta bruta no arquivo de `[temporarios] zotero`,
dentro da pasta de temporários, com a biblioteca, a coleção, a versão da biblioteca, a via
usada e a data e hora da leitura.
Antes de gravar, a etapa SHALL relatar os itens acrescentados, os retirados e os campos
alterados em relação à cópia anterior.

#### Scenario: Primeira cópia
- **WHEN** se executa `sementes sincronizar --gravar` sem cópia anterior
- **THEN** a resposta bruta da coleção fica gravada em `[temporarios] zotero`, com a data e hora da leitura, e o relato lista todos os itens como acrescentados

#### Scenario: Item alterado no Zotero
- **WHEN** o título de um item mudou no Zotero desde a cópia anterior
- **THEN** o relato nomeia o DOI do item, o campo `titulo` e os dois valores antes de gravar a nova cópia

#### Scenario: Cópia pela via local
- **WHEN** `[zotero] acesso = "local"` e se executa `sementes sincronizar --gravar`
- **THEN** a cópia gravada registra a via `local`, e a diferença para uma cópia anterior lida
  pela via `web` se relata pelos mesmos campos

#### Scenario: Cópia fora do controle de versão
- **WHEN** se executa `sementes sincronizar --gravar` com a configuração padrão
- **THEN** a cópia fica em `[temporarios] pasta`, e nada se grava em pasta versionada

### Requirement: Cópia das sementes renovada pelas análises
O subcomando que lê exportações de execução e usa sementes SHALL conferir a cópia em
`[temporarios] zotero` com a coleção de sementes, pelo marcador de atualização, e baixá-la de novo
quando estiver desatualizada ou com `--force`. A cópia é a mesma que a etapa de cópia de
`sementes sincronizar --gravar` produz. Os demais subcomandos que usam sementes SHALL ler os
dados do Zotero só dessa cópia, sem acesso à rede. Todos SHALL imprimir a data e hora da
cópia lida.

#### Scenario: Sem rede
- **WHEN** se executa `documentos validar` sem acesso à rede e com a cópia presente
- **THEN** o comando termina normalmente e informa a data da cópia usada

#### Scenario: Cópia ausente
- **WHEN** o arquivo de `[temporarios] zotero` não existe e se executa um subcomando que não lê
  exportações de execução
- **THEN** o subcomando sai com o código DADOS e a mensagem indica `sementes sincronizar --gravar`

#### Scenario: Recuperação com cópia renovada
- **WHEN** o título de uma semente mudou no Zotero depois da última cópia e se executa
  `recuperacao medir`
- **THEN** a cópia é baixada de novo antes da medição, que usa o título atual

### Requirement: Consulta à OpenAlex por DOI
A etapa de metadados de `sementes sincronizar --gravar` SHALL consultar a OpenAlex pelo DOI de cada semente ainda sem
resultado registrado, uma consulta por vez, e gravar a resposta bruta na subpasta `openalex/` de `[temporarios] metadados`, num arquivo
cujo nome deriva do DOI normalizado. A consulta MUST NOT enviar e-mail nem identificação pessoal do
pesquisador.

#### Scenario: Resposta gravada
- **WHEN** a OpenAlex responde 200 para o DOI de uma semente
- **THEN** a resposta bruta fica gravada no arquivo do DOI, e o relato informa se ela traz resumo e quantas palavras-chave

#### Scenario: DOI sem registro
- **WHEN** a OpenAlex responde 404 para um DOI
- **THEN** nenhuma resposta se grava para esse DOI, só o marcador do 404 com a data e hora, a semente aparece como "sem registro na OpenAlex" e a consulta segue para o DOI seguinte

#### Scenario: Só as pendentes
- **WHEN** se executa `sementes sincronizar --gravar` e alguns DOIs já têm resposta ou marcador de 404
- **THEN** só os DOIs sem resultado registrado são consultados

#### Scenario: Cache ausente
- **WHEN** a pasta de `[temporarios] metadados` não existe e se executa `sementes sincronizar --gravar`
- **THEN** a pasta é criada, e todos os DOIs são consultados

### Requirement: Resumo complementar pelo Crossref
A etapa de complemento do resumo de `sementes sincronizar --gravar`, depois da de metadados, SHALL consultar o
Crossref, uma consulta por vez e com
as mesmas regras de parada da OpenAlex, só para as sementes sem resumo em fonte nenhuma: sem
resumo na resposta da OpenAlex (ou com o marcador do 404) e sem resumo no item da cópia da
coleção. A resposta bruta SHALL ser gravada na subpasta `crossref/` de `[temporarios] metadados`,
com nome derivado do DOI. A consulta ao Crossref MUST NOT ser feita automaticamente depois de erro, bloqueio ou
limite da OpenAlex.

#### Scenario: Semente sem resumo na OpenAlex
- **WHEN** a resposta da OpenAlex de uma semente não traz resumo e o item do Zotero também não
- **THEN** a etapa de complemento do resumo consulta o Crossref para esse DOI e grava a resposta

#### Scenario: Erro na OpenAlex
- **WHEN** a etapa de metadados é interrompida por erro de rede na OpenAlex
- **THEN** nenhuma consulta ao Crossref é feita nessa execução

### Requirement: Pendência de dados das sementes calculada das fontes
`pendencias mostrar` SHALL relatar, por semente e sem reprovar, calculando das respostas
gravadas no cache, dos marcadores de 404 e da cópia: "sem resposta da OpenAlex (não
consultada ou interrompida)", "sem registro na OpenAlex" e "resumo ausente em todas as
fontes", esta com a indicação de que o pesquisador preenche o resumo no Zotero. As pendências
que dependem da OpenAlex SHALL ser relatadas só quando o cache tem resultado da OpenAlex de
alguma semente; sem nenhum, só valem as calculadas da cópia.

#### Scenario: Consulta interrompida
- **WHEN** a consulta à OpenAlex foi interrompida antes do DOI de uma semente
- **THEN** `pendencias mostrar` relata a semente como sem resposta da OpenAlex, e não como sem registro nem como sem resumo

#### Scenario: Último recurso
- **WHEN** nem a OpenAlex, nem o Crossref, nem o item do Zotero trazem resumo para uma semente
- **THEN** `pendencias mostrar` relata "resumo ausente em todas as fontes", indicando o preenchimento no Zotero pelo pesquisador

#### Scenario: Cache das respostas ausente
- **WHEN** o cache de `[temporarios] metadados` não tem resultado da OpenAlex de semente nenhuma e o
  item do Zotero de uma semente tem resumo
- **THEN** `pendencias mostrar` não relata pendência da OpenAlex para semente nenhuma, nem
  pendência de resumo para essa semente

### Requirement: Complemento sem respostas no cache
Quando o cache de `[temporarios] metadados` não tem resultado da OpenAlex nem do Crossref para
nenhuma semente, a etapa de complemento SHALL relatar a falta das respostas, indicando
`sementes sincronizar --gravar`, e MUST NOT gravar resumo nem palavras-chave no Zotero. A
retirada da coleção não depende das respostas: é do alinhamento, que a faz antes das etapas
encadeadas.

#### Scenario: Clone novo
- **WHEN** a cópia da coleção existe, o cache de `[temporarios] metadados` não existe e a etapa de
  complemento roda sem resultado das fontes
- **THEN** a saída indica `sementes sincronizar --gravar`, e nenhum item do Zotero muda

#### Scenario: Retirada sem cache
- **WHEN** o cache de `[temporarios] metadados` não existe, um item da coleção está fora do arquivo de
  sementes e se executa `sementes sincronizar --gravar`
- **THEN** o alinhamento tira o item da coleção, que continua na biblioteca, e nenhum resumo
  nem etiqueta é gravado nele

### Requirement: Ponto de restauração antes da escrita no Zotero
Antes da primeira gravação da etapa de complemento de `sementes sincronizar --gravar`, a etapa
SHALL guardar a cópia
corrente da coleção na pasta de `[temporarios] restauracao`, num arquivo com a data e hora no nome,
e imprimir o caminho. Sem gravação, nenhum ponto de restauração SHALL ser criado.

#### Scenario: Gravação com plano
- **WHEN** a etapa de complemento roda com algo a gravar
- **THEN** a cópia corrente fica guardada em `[temporarios] restauracao` antes do primeiro pedido de
  escrita ao Zotero, e a saída nomeia o arquivo

#### Scenario: Plano vazio ou sem --gravar
- **WHEN** se executa `sementes sincronizar` sem `--gravar`, ou a etapa de complemento roda
  sem nada a gravar
- **THEN** nenhum arquivo é criado em `[temporarios] restauracao`

### Requirement: Sincronização da coleção pelo arquivo de sementes
`sementes sincronizar` SHALL comparar o arquivo de sementes com a coleção de sementes lida do
Zotero pela via de `[zotero] acesso` e imprimir o plano por semente e por item: acrescentar
item da biblioteca, criar item, retirar da coleção, pendência. Sem `--gravar`, o comando MUST
NOT gravar nada no Zotero nem na cópia em `[temporarios] zotero`.

#### Scenario: Ensaio
- **WHEN** se executa `sementes sincronizar` sem `--gravar`, e o arquivo tem uma semente sem item na coleção
- **THEN** o plano nomeia a semente, o DOI e a ação prevista, nenhum item do Zotero muda e a cópia da coleção continua a mesma

#### Scenario: Coleção já alinhada
- **WHEN** todo DOI do arquivo tem um item na coleção e todo item da coleção tem DOI do arquivo
- **THEN** o plano diz que não há alinhamento a fazer

### Requirement: Arquivo de sementes da sincronização
`sementes sincronizar` SHALL ler o arquivo de `[protocolo] sementes` ou, com `--sementes
CAMINHO`, o arquivo indicado, e usar o mesmo arquivo em todas as etapas que encadeia. A
leitura SHALL aplicar o esquema do arquivo de sementes sem exigir item na cópia da coleção.
Arquivo fora do esquema MUST reprovar com PROTOCOLO_ILEGIVEL antes de qualquer pedido ao
Zotero ou a fonte externa.

#### Scenario: Arquivo indicado na linha de comando
- **WHEN** se executa `sementes sincronizar --sementes tmp/sementes_teste.toml`
- **THEN** o plano compara a coleção com as sementes desse arquivo, e não com as de `[protocolo] sementes`

#### Scenario: Semente nova ainda sem item
- **WHEN** o arquivo traz uma semente cujo DOI nenhum item da cópia tem
- **THEN** a leitura da sincronização aprova, e a semente entra no plano como sem item

#### Scenario: Arquivo fora do esquema
- **WHEN** uma semente do arquivo não traz `doi`
- **THEN** a saída tem o código PROTOCOLO_ILEGIVEL, nomeando a semente e o campo, e nenhum pedido sai ao Zotero

#### Scenario: Caminho inexistente
- **WHEN** se executa `sementes sincronizar --sementes nao_existe.toml`
- **THEN** a saída tem o código DADOS, nomeando o caminho, e nenhum pedido sai ao Zotero

### Requirement: Item criado pelo registro do DOI
Semente sem item na biblioteca SHALL ganhar item novo, na coleção de sementes, com os dados do
registro do DOI no Crossref ou, na falta dele, na OpenAlex: tipo, título, autores, ano,
veículo, volume, número, páginas e DOI. A resposta SHALL ir ao cache de `[temporarios] metadados`.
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

### Requirement: Gravação da sincronização
Com `--gravar` e algo a alinhar, o comando SHALL guardar a cópia corrente em `[temporarios] restauracao` antes do primeiro pedido de escrita e gravar item a item, com o controle de
versão do item. Conflito de versão, limite de uso, pedido de espera ou outra recusa MUST
interromper sem nova tentativa, nomeando o item e os já gravados.

#### Scenario: Conflito na retirada
- **WHEN** o item a retirar mudou no Zotero depois da leitura da coleção
- **THEN** a gravação para nesse item com FONTE_EXTERNA, os anteriores ficam gravados e nenhuma etapa encadeada roda

#### Scenario: Nada a alinhar
- **WHEN** se executa `sementes sincronizar --gravar` com a coleção já alinhada
- **THEN** nenhum ponto de restauração é criado, e o comando segue para as etapas encadeadas
