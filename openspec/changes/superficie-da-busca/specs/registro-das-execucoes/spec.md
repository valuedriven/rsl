# Spec Delta

## MODIFIED Requirements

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

### Requirement: Mínimo do PRISMA-S
O conjunto das execuções SHALL permitir relatar, para cada uma, a base e a plataforma, a data
da execução, o texto completo da consulta, os filtros aplicados e o número de resultados
exibido pela base. A falta de qualquer desses dados MUST ser tratada como defeito do
registro, e não suprida por memória ou por outro documento. `busca importar` SHALL exigir
ao menos um `--filtro CHAVE=VALOR`; sem ele, sai com USO e nada é registrado.

#### Scenario: Relato a partir do registro
- **WHEN** o relatório precisa da string completa e dos filtros de uma execução
- **THEN** os dois valores são lidos da entrada da execução, sem reconstituição

#### Scenario: Sem filtro declarado
- **WHEN** `busca importar` é executado sem nenhum `--filtro`
- **THEN** o subcomando sai com USO e nenhuma execução é registrada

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
