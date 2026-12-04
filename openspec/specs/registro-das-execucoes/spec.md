# registro-das-execucoes Specification

## Purpose

Registrar cada execução de busca com o mínimo que o PRISMA-S exige e com o vínculo à coleção
do Zotero que guarda os registros recuperados, para que a execução seja rastreável e
reproduzível.

## Requirements

### Requirement: Registro das execuções em arquivo próprio
Cada execução SHALL ter uma entrada em `bases.BDn.execucoes[]` do arquivo de registro das
execuções, apontado por `[dados] registro`. A entrada SHALL conter `id`, `identificador`,
`expressao`, `texto`, `filtros`, `data_hora`, `retorno`, `registros_lidos` e
`colecao_zotero`. A entrada MUST NOT conter `forma`, `mede`, `origem`, caminho de arquivo
nem observação em prosa.

#### Scenario: Execução registrada
- **WHEN** `busca importar` conclui uma execução da WoS para a EB4
- **THEN** `data/consulta_bases.json` traz a execução em `bases.BD1.execucoes[]` com os campos
  exigidos

#### Scenario: Campo retirado
- **WHEN** a entrada de uma execução traz `origem` ou `arquivo`
- **THEN** `dados conferir` reprova o registro, nomeando a base, a execução e o campo

#### Scenario: Campo obrigatório ausente
- **WHEN** a entrada de uma execução não traz `filtros`
- **THEN** `dados conferir` reprova o registro, nomeando a base, a execução e o campo

### Requirement: Esquema fechado da base do registro
Cada base de `bases` do registro das execuções SHALL ter só `base` e `execucoes`. Chave
diferente delas MUST reprovar `dados conferir`, nomeando a base e a chave, sem regra própria
para cada chave alheia. O `id` de uma execução MUST NOT ter a forma de resultado de sondagem
que a gramática declara. O registro das execuções é de uso exclusivo do fluxo de execução:
os resultados de sondagem ficam no bloco de resultados do `sondagens.toml` da pasta da base.

#### Scenario: Resultado de sondagem no registro das execuções
- **WHEN** `data/consulta_bases.json` tem `bases.BD1.sondagens`
- **THEN** `dados conferir` reprova o registro, nomeando BD1 e a chave `sondagens`

#### Scenario: Chave alheia qualquer
- **WHEN** uma base do registro traz a chave `observacao`
- **THEN** `dados conferir` reprova o registro, nomeando a base e a chave

#### Scenario: Id de execução na forma de sondagem
- **WHEN** uma execução de BD2 tem `id = "sd1-2026-11-25"`
- **THEN** `dados conferir` reprova o registro, nomeando a execução e a forma reservada

### Requirement: Mínimo do PRISMA-S
O conjunto das execuções SHALL permitir relatar, para cada uma, a base e a plataforma, a data
da execução, o texto completo da consulta, os filtros aplicados — ainda que nenhum — e o
número de resultados exibido pela base. A falta de qualquer desses dados MUST ser tratada
como defeito do registro, e não suprida por memória ou por outro documento. `busca importar`
SHALL exigir `--filtro CHAVE=VALOR` ou `--sem-filtro`; sem nenhum dos dois, sai com USO e nada
é registrado. `--sem-filtro` junto de `--filtro` também sai com USO. Com `--sem-filtro`, a
entrada grava `filtros` vazio, e `dados conferir` o aceita como declaração de execução sem
filtro.

#### Scenario: Relato a partir do registro
- **WHEN** o relatório precisa da string completa e dos filtros de uma execução
- **THEN** os dois valores são lidos da entrada da execução, sem reconstituição

#### Scenario: Sem filtro declarado
- **WHEN** `busca importar` é executado sem nenhum `--filtro` e sem `--sem-filtro`
- **THEN** o subcomando sai com USO e nenhuma execução é registrada

#### Scenario: Execução sem filtro
- **WHEN** `busca importar` registra uma execução da ERIC com `--sem-filtro`
- **THEN** a entrada traz `filtros` vazio, e `dados conferir` não a reprova por isso

#### Scenario: Filtros em forma estruturada
- **WHEN** a execução aplica recorte de ano, idioma e tipo documental
- **THEN** a entrada traz `filtros` com uma chave e um valor para cada dimensão aplicada

### Requirement: Identificador calculado e coleção vinculada
O `identificador` SHALL ser calculado pela função determinística que combina a sigla da base,
o identificador da expressão, a data e hora e as chaves de deduplicação dos registros, sem
depender da ordem destes. O nome da coleção da execução SHALL começar pelo identificador, e
a entrada SHALL guardar em `colecao_zotero` a chave da coleção. Duas execuções com o mesmo
identificador MUST ser recusadas com DADOS, sem escolha silenciosa.

#### Scenario: Mesma execução, mesmo identificador
- **WHEN** a mesma exportação é registrada com a mesma data e hora
- **THEN** o identificador calculado é o mesmo

#### Scenario: Execução repetida noutro dia
- **WHEN** a mesma exportação é registrada com outra data e hora
- **THEN** o identificador é diferente, e a coleção anterior não é reutilizada

#### Scenario: Identificador repetido
- **WHEN** já existe uma coleção cujo nome começa pelo identificador calculado
- **THEN** `busca importar` sai com DADOS, nomeando a coleção existente, e não cria outra

### Requirement: Importação automática na coleção da execução
`busca importar` SHALL importar a exportação para uma coleção nova, criada dentro da coleção
da base em `[zotero] search_collection`, pela via de `[zotero] acesso`. Antes de gravar o
registro, o subcomando SHALL conferir que a coleção tem exatamente `registros_lidos` itens.
Falha na importação MUST interromper sem gravar a execução e sem repetir o pedido recusado.

#### Scenario: Importação concluída
- **WHEN** a importação termina e a coleção tem o mesmo número de registros do arquivo
- **THEN** o registro da execução é gravado com a chave da coleção e o identificador

#### Scenario: Importação parcial
- **WHEN** a coleção fica com menos itens que `registros_lidos`
- **THEN** `busca importar` sai com FONTE_EXTERNA, informa a coleção criada e não grava a
  execução

#### Scenario: Retomada sem duplicar
- **WHEN** `busca importar` é repetido para uma execução cuja coleção já existe com o mesmo
  identificador e os mesmos registros
- **THEN** a coleção existente é verificada e nenhum item é importado de novo

#### Scenario: Via recusada
- **WHEN** a via configurada recusa a criação de item
- **THEN** `busca importar` sai com FONTE_EXTERNA, não troca de via e não grava a execução

### Requirement: Exportação preservada no cache
`busca importar` SHALL gravar a exportação original em
`<[dados] execucoes>/<sigla>/<identificador>.ris`, de forma atômica. As análises SHALL ler
essa exportação e MUST NOT consultar o Zotero. Cache ausente MUST sair com DADOS, nomeando a
execução e o comando que a reobtém.

#### Scenario: Cache gravado no registro
- **WHEN** uma execução é registrada com sucesso
- **THEN** o arquivo do cache existe no caminho do identificador e tem os registros do
  arquivo original

#### Scenario: Cache ausente
- **WHEN** as análises precisam de uma execução cujo cache não existe
- **THEN** a saída tem o código DADOS e nomeia `busca obter`

### Requirement: Reobtenção da exportação
`busca obter <base> <expressao>` SHALL reobter da coleção da execução a exportação em RIS,
pela via configurada, e recompô-la com os itens que a deduplicação moveu, buscados pela
chave registrada em `duplicatas`. O cache SHALL ser gravado de forma atômica e MUST ter
`registros_lidos` registros; item movido ausente da biblioteca MUST ser recusado com DADOS,
sem sobrescrever o cache anterior.

#### Scenario: Reobtenção antes da deduplicação
- **WHEN** a coleção ainda tem todos os registros e `duplicatas_removidas` é zero
- **THEN** o cache reobtido tem `registros_lidos` registros

#### Scenario: Reobtenção depois da deduplicação
- **WHEN** a deduplicação moveu itens para a coleção de duplicatas
- **THEN** `busca obter` recompõe o cache com os itens da execução e os itens movidos, e o
  cache tem `registros_lidos` registros

#### Scenario: Item movido ausente
- **WHEN** um item registrado em `duplicatas` não existe mais na biblioteca
- **THEN** `busca obter` sai com DADOS, nomeia o item e não sobrescreve o cache

### Requirement: Contagem anterior à deduplicação
`registros_lidos` SHALL ser o número de registros da exportação no momento do registro, e
MUST NOT ser alterado pela deduplicação. O número de duplicatas removidas SHALL ser gravado
em campo próprio da execução.

#### Scenario: Deduplicação posterior
- **WHEN** uma execução tinha 49 registros e 3 foram movidos para a coleção de duplicatas
- **THEN** `registros_lidos` continua 49 e `duplicatas_removidas` passa a 3

### Requirement: Importação por manifesto
`busca importar --lote <manifesto>` SHALL importar as execuções declaradas no manifesto, um
arquivo TOML com uma tabela `[[execucoes]]` por exportação, com `base`, `expressao`,
`arquivo`, `retorno`, `data_hora` e `filtros` obrigatórios e `texto` e `justificar`
opcionais, com o mesmo sentido das opções da importação individual. O comando SHALL:
- conferir, antes de qualquer acesso ao Zotero, todas as entradas pelas regras da importação
  individual que não dependem do Zotero; havendo recusa, MUST NOT importar nenhuma, MUST
  listar todas as recusas e MUST terminar com o código mais grave entre elas;
- importar as entradas uma por vez, na ordem do manifesto, sem requisição em paralelo;
- pular, listando-a, a entrada cujo identificador calculado já está no registro das
  execuções, de modo que repetir o manifesto retoma de onde parou;
- parar na primeira falha de fonte externa, sem nova tentativa, com FONTE_EXTERNA, mantendo
  registradas as entradas já importadas e listando as que faltam.
`--lote` com argumento posicional ou opção da importação individual MUST sair com USO.

#### Scenario: Manifesto aceito
- **WHEN** o manifesto declara as quatro exportações da WoS de uma rodada, todas válidas
- **THEN** as quatro são importadas em sequência, cada uma na sua coleção, e o registro das
  execuções ganha quatro entradas

#### Scenario: Recusa antes do Zotero
- **WHEN** a terceira entrada aponta arquivo inexistente
- **THEN** nenhuma entrada é importada, o Zotero não é acessado, e a saída lista a recusa e
  termina com DADOS

#### Scenario: Retomada após falha externa
- **WHEN** o Zotero falha na terceira entrada e o manifesto é executado de novo depois
- **THEN** a primeira execução termina com FONTE_EXTERNA, com duas entradas registradas; a
  segunda pula as duas, listando-as, e importa as restantes

#### Scenario: Lote com argumento individual
- **WHEN** se executa `busca importar --lote manifesto.toml wos EB4 arquivo.ris`
- **THEN** a saída tem o código USO, e nada é importado
