## MODIFIED Requirements

### Requirement: Coleções da revisão no Zotero
As referências da revisão SHALL ficar em duas coleções: a das sementes (`[zotero]
seeds_collection`) e a das buscas. Dentro da das buscas, há uma subcoleção por base, nomeada
pela sigla da base no protocolo. Dentro de cada base, há uma coleção por execução da versão
ativa, cujo nome começa pelo identificador da execução. As coleções das execuções vencidas
SHALL ficar na subcoleção `obsoletas` da coleção das buscas, com o nome que tinham na base.

#### Scenario: Coleção de uma execução
- **WHEN** uma execução da base com sigla `wos` tem o identificador `3f9a0c1d2e7b`
- **THEN** a coleção dela fica dentro da subcoleção `wos` da coleção das buscas, e o nome
  começa por `3f9a0c1d2e7b`

#### Scenario: Coleção de uma execução vencida
- **WHEN** uma execução da base `wos` está `vencido` e a coleção dela foi movida
- **THEN** a coleção fica em `obsoletas`, e o nome continua começando pelo identificador

## ADDED Requirements

### Requirement: Movimentação da coleção vencida
`execucoes importar` e `execucoes versoes --gravar` SHALL mover para `obsoletas` a coleção de
cada execução que passou a `vencido`, criando `obsoletas` quando não existir. A movimentação
SHALL trocar só a coleção-mãe: nome e itens MUST NOT mudar. Coleção que já está em `obsoletas`
MUST NOT ser movida de novo, e coleção de execução `ativa` encontrada ali SHALL ser devolvida à
subcoleção da base.

#### Scenario: Coleção vencida movida
- **WHEN** `execucoes importar` registra a versão ativa de um par que já tinha execução
- **THEN** a coleção da execução anterior passa a ficar em `obsoletas`, e a coleção nova fica
  na subcoleção da base

#### Scenario: Subcoleção obsoletas ausente
- **WHEN** não existe `obsoletas` e há coleção vencida a mover
- **THEN** a subcoleção é criada antes do primeiro movimento

#### Scenario: Movimento repetido
- **WHEN** a coleção vencida já está em `obsoletas`
- **THEN** o comando não faz pedido novo e não altera o nome nem os itens

#### Scenario: Ativa encontrada em obsoletas
- **WHEN** a coleção de uma execução `ativa` está em `obsoletas`
- **THEN** `execucoes versoes --gravar` a devolve à subcoleção da base

### Requirement: Falha da movimentação
Cada pedido de movimentação SHALL ser único, com `If-Unmodified-Since-Version`, e erro da fonte
MUST interromper sem nova tentativa. Se a movimentação falhar depois de o registro gravar a nova
versão, a execução permanece `vencido`, o subcomando sai com FONTE_EXTERNA, nomeia a coleção e
remete a `execucoes versoes --gravar`, sem desfazer o registro.

#### Scenario: Falha depois do registro
- **WHEN** o registro já tem a nova versão e o Zotero recusa a movimentação
- **THEN** o subcomando sai com FONTE_EXTERNA, nomeia a coleção e remete a `execucoes versoes
  --gravar`, sem desfazer o registro

### Requirement: Escopo do expurgo
`execucoes expurgar [BASE] [EXPRESSAO]` SHALL operar só sobre execuções `vencido` do escopo.
Sem `--gravar`, MUST só relatar o plano, com as contagens de coleções, itens a apagar e itens
mantidos, e MUST NOT escrever no Zotero nem no registro. Com `--gravar`, SHALL apagar os itens e
as coleções e gravar `estado` `expurgada`, mantendo `colecao_zotero` e o cache. Execução
`expurgada` MUST NOT ser expurgada de novo.

#### Scenario: Plano sem gravação
- **WHEN** se executa `execucoes expurgar` sem `--gravar`
- **THEN** a saída lista as coleções vencidas, os itens a apagar e os itens mantidos, com o
  motivo, e nada é escrito no Zotero nem no registro

#### Scenario: Item exclusivo apagado
- **WHEN** um item pertence só a coleções de execuções vencidas do escopo
- **THEN** o item é apagado, e a coleção vencida também

#### Scenario: Coleção de execução expurgada
- **WHEN** a coleção vencida e os itens exclusivos foram apagados
- **THEN** a execução fica `expurgada` no registro, com `colecao_zotero` e cache preservados

#### Scenario: Expurgo repetido
- **WHEN** se repete `execucoes expurgar --gravar` sobre execução `expurgada`
- **THEN** o comando não tenta apagar de novo, e a saída é OK

### Requirement: Regra de segurança dos itens
Um item SHALL ser apagado quando todas as suas coleções estão no conjunto expurgado, e ele não
está na coleção `duplicatas` de execução preservada nem na coleção de sementes. Item com coleção
fora do conjunto MUST ser mantido, e o relato SHALL nomear o item e a coleção que o preserva.

#### Scenario: Item compartilhado com a ativa
- **WHEN** um item da coleção vencida também pertence à coleção da versão ativa
- **THEN** o item é mantido, a coleção vencida é apagada, e o relato nomeia a coleção que o
  preserva

#### Scenario: Item de duplicatas
- **WHEN** um item da coleção vencida também pertence a `duplicatas` de execução preservada
- **THEN** o item é mantido, e o relato nomeia `duplicatas`

#### Scenario: Item de sementes
- **WHEN** um item da coleção vencida também pertence à coleção de sementes
- **THEN** o item é mantido, e o relato nomeia a coleção de sementes

### Requirement: Execução e verificação do expurgo
A ordem SHALL ser: itens, em lotes de até 50; depois as coleções, uma a uma. Antes de cada lote,
o comando SHALL conferir a versão da biblioteca e, se ela mudou, MUST interromper com
FONTE_EXTERNA sem repetir. Erro da fonte MUST interromper no primeiro caso, sem nova tentativa.
Depois de excluir, o comando SHALL conferir a ausência dos itens e SHALL relatar o item que foi
para a lixeira, sem esvaziar a lixeira da biblioteca.

#### Scenario: Biblioteca alterada durante o expurgo
- **WHEN** a versão da biblioteca muda entre dois lotes
- **THEN** o comando interrompe com FONTE_EXTERNA, nomeia o lote não executado e não repete

#### Scenario: Item na lixeira
- **WHEN** depois da exclusão o item é encontrado na lixeira da biblioteca
- **THEN** o comando relata o item e o estado de lixeira, sem esvaziar a lixeira
