## ADDED Requirements

### Requirement: Caches das sementes na pasta de temporários
A cópia da coleção (`[dados] zotero`), as respostas da OpenAlex e do Crossref (`[dados]
metadados`) e os pontos de restauração (`[dados] restauracao`) SHALL ficar dentro da pasta de
`[dados] temporarios`, fora do controle de versão e regeneráveis a partir do Zotero e das
fontes. A configuração MUST reprovar com CONFIGURACAO, nomeando a chave, quando uma delas
aponta caminho fora dessa pasta.

#### Scenario: Cópia em data/
- **WHEN** `[dados] zotero = "data/zotero_sementes.json"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[dados] zotero`

#### Scenario: Respostas na evidência versionada
- **WHEN** `[dados] metadados = "data/evidencia"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[dados] metadados`

#### Scenario: Caches dentro da pasta
- **WHEN** `[dados] zotero`, `[dados] metadados` e `[dados] restauracao` apontam caminhos
  dentro de `[dados] temporarios`
- **THEN** a configuração não reprova por essas chaves

### Requirement: Ponto de restauração antes da escrita no Zotero
Antes da primeira gravação de `sementes completar --gravar`, o comando SHALL guardar a cópia
corrente da coleção na pasta de `[dados] restauracao`, num arquivo com a data e hora no nome,
e imprimir o caminho. Sem gravação, nenhum ponto de restauração SHALL ser criado.

#### Scenario: Gravação com plano
- **WHEN** se executa `sementes completar --gravar` com algo a gravar
- **THEN** a cópia corrente fica guardada em `[dados] restauracao` antes do primeiro pedido de
  escrita ao Zotero, e a saída nomeia o arquivo

#### Scenario: Plano vazio ou sem --gravar
- **WHEN** se executa `sementes completar` sem `--gravar`, ou com `--gravar` e nada a gravar
- **THEN** nenhum arquivo é criado em `[dados] restauracao`

### Requirement: Complemento sem respostas no cache
Quando o cache de `[dados] metadados` não tem resultado da OpenAlex nem do Crossref para
nenhuma semente, `sementes completar` SHALL relatar a falta das respostas, indicando
`sementes metadados`, e MUST NOT gravar resumo nem palavras-chave no Zotero, ainda que com
`--gravar`. A retirada pedida com `--retirar` não depende das respostas e SHALL seguir as
mesmas regras de quando o cache existe.

#### Scenario: Clone novo
- **WHEN** a cópia da coleção existe, o cache de `[dados] metadados` não existe e se executa
  `sementes completar --gravar`
- **THEN** a saída indica `sementes metadados`, e nenhum item do Zotero muda

#### Scenario: Retirada sem cache
- **WHEN** o cache de `[dados] metadados` não existe e se executa
  `sementes completar --retirar <DOI> --gravar` para um item fora do arquivo de sementes
- **THEN** a saída indica `sementes metadados`, o item sai da coleção, e nenhum resumo nem
  etiqueta é gravado

## MODIFIED Requirements

### Requirement: Cópia da coleção do Zotero
`sementes copiar` SHALL ler, pela via de acesso de `[zotero] acesso`, os itens de topo da
coleção configurada em `[zotero]` e gravar a resposta bruta no arquivo de `[dados] zotero`,
dentro da pasta de temporários, com a biblioteca, a coleção, a versão da biblioteca, a via
usada e a data e hora da leitura. Antes de gravar, o comando SHALL relatar os itens
acrescentados, os retirados e os campos alterados em relação à cópia anterior.

#### Scenario: Primeira cópia
- **WHEN** se executa `sementes copiar` sem cópia anterior
- **THEN** a resposta bruta da coleção fica gravada em `[dados] zotero`, com a data e hora da leitura, e o relato lista todos os itens como acrescentados

#### Scenario: Item alterado no Zotero
- **WHEN** o título de um item mudou no Zotero desde a cópia anterior
- **THEN** o relato nomeia o DOI do item, o campo `titulo` e os dois valores antes de gravar a nova cópia

#### Scenario: Cópia pela via local
- **WHEN** `[zotero] acesso = "local"` e se executa `sementes copiar`
- **THEN** a cópia gravada registra a via `local`, e a diferença para uma cópia anterior lida
  pela via `web` se relata pelos mesmos campos

#### Scenario: Cópia fora do controle de versão
- **WHEN** se executa `sementes copiar` com a configuração padrão
- **THEN** a cópia fica em `[dados] temporarios`, e nada se grava em `data/`

### Requirement: Consulta à OpenAlex por DOI
`sementes metadados` SHALL consultar a OpenAlex pelo DOI de cada semente, uma consulta por
vez, e gravar a resposta bruta na subpasta `openalex/` de `[dados] metadados`, num arquivo
cujo nome deriva do DOI normalizado. A consulta MUST NOT enviar e-mail nem identificação
pessoal do pesquisador.

#### Scenario: Resposta gravada
- **WHEN** a OpenAlex responde 200 para o DOI de uma semente
- **THEN** a resposta bruta fica gravada no arquivo do DOI, e o relato informa se ela traz resumo e quantas palavras-chave

#### Scenario: DOI sem registro
- **WHEN** a OpenAlex responde 404 para um DOI
- **THEN** nenhuma resposta se grava para esse DOI, só o marcador do 404 com a data e hora, a semente aparece como "sem registro na OpenAlex" e a consulta segue para o DOI seguinte

#### Scenario: Só as pendentes
- **WHEN** se executa `sementes metadados` sem `--todas` e alguns DOIs já têm resposta ou marcador de 404
- **THEN** só os DOIs sem resultado registrado são consultados

#### Scenario: Cache ausente
- **WHEN** a pasta de `[dados] metadados` não existe e se executa `sementes metadados`
- **THEN** a pasta é criada, e todos os DOIs são consultados

### Requirement: Resumo complementar pelo Crossref
`sementes metadados --fonte crossref` SHALL consultar o Crossref, uma consulta por vez e com
as mesmas regras de parada da OpenAlex, só para as sementes sem resumo em fonte nenhuma: sem
resumo na resposta da OpenAlex (ou com o marcador do 404) e sem resumo no item da cópia da
coleção. A resposta bruta SHALL ser gravada na subpasta `crossref/` de `[dados] metadados`,
com nome derivado do DOI. A consulta ao Crossref MUST NOT ser feita automaticamente depois de
erro, bloqueio ou limite da OpenAlex.

#### Scenario: Semente sem resumo na OpenAlex
- **WHEN** a resposta da OpenAlex de uma semente não traz resumo e o item do Zotero também não
- **THEN** `sementes metadados --fonte crossref` consulta o Crossref para esse DOI e grava a resposta

#### Scenario: Erro na OpenAlex
- **WHEN** `sementes metadados` é interrompido por erro de rede na OpenAlex
- **THEN** nenhuma consulta ao Crossref é feita nessa execução

### Requirement: Pendência de dados das sementes calculada das fontes
`projeto pendencias` SHALL relatar, por semente e sem reprovar, calculando das respostas
gravadas no cache, dos marcadores de 404 e da cópia: "sem resposta da OpenAlex (não
consultada ou interrompida)", "sem registro na OpenAlex" e "resumo ausente em todas as
fontes", esta com a indicação de que o pesquisador preenche o resumo no Zotero. As
pendências que dependem da OpenAlex SHALL ser relatadas só quando o cache tem resultado da
OpenAlex de alguma semente; sem nenhum, só valem as calculadas da cópia.

#### Scenario: Consulta interrompida
- **WHEN** a consulta à OpenAlex foi interrompida antes do DOI de uma semente
- **THEN** `projeto pendencias` relata a semente como sem resposta da OpenAlex, e não como sem registro nem como sem resumo

#### Scenario: Último recurso
- **WHEN** nem a OpenAlex, nem o Crossref, nem o item do Zotero trazem resumo para uma semente
- **THEN** `projeto pendencias` relata "resumo ausente em todas as fontes", indicando o preenchimento no Zotero pelo pesquisador

#### Scenario: Cache das respostas ausente
- **WHEN** o cache de `[dados] metadados` não tem resultado da OpenAlex de semente nenhuma e o
  item do Zotero de uma semente tem resumo
- **THEN** `projeto pendencias` não relata pendência da OpenAlex para semente nenhuma, nem
  pendência de resumo para essa semente
