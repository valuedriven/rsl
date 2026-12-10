# Design

## Context

Ver `proposal.md` — Why. O estado atual que condiciona a solução:

- `Contexto.protocolo()` junta a tabela `[[sementes]]` do protocolo à cópia da coleção do
  Zotero (`ctx.zotero` → `zotero.le_copia`). Por isso quase todo subcomando depende da cópia,
  inclusive os que só exibem ou validam documentos.
- `busca/copias.py:confere_sementes` confere a cópia das sementes e a baixa quando falta, não
  tem marcador, foi lida por outra via ou a coleção mudou; é chamado por `Busca(conferir=True)`
  e por `cobertura ensaiar`. A conferência das cópias de execução é outra, `confere_execucoes`,
  e não muda.
- `zotero.copia` lê a coleção viva e grava a cópia com o marcador; é a etapa de cópia de
  `sementes sincronizar --gravar`, o único lugar que hoje grava a cópia.
- Três consumidores leem o arquivo da cópia direto, sem passar por `ctx.zotero`:
  `metadados.resumos_do_zotero`, `sensibilidade.sementes_de_texto`/`ordem_de_leitura` e
  `zotero.completa`.
- `sementes sincronizar` (sem `--gravar`) já lê a coleção viva para planejar; `--gravar` grava
  a cópia e as etapas seguintes leem essa cópia recém-gravada.

## Goals / Non-Goals

**Goals:**

- Tornar a leitura viva do Zotero o padrão de todo subcomando que usa sementes, sem gravar
  cópia.
- Deixar a cópia como instantâneo opcional, lido só com `--copia`, e produzido só por
  `sementes sincronizar --gravar`.
- Manter uma única regra de acesso às sementes em `Contexto.zotero`, para que nenhum
  consumidor decida entre vivo e cópia por conta própria.
- Preservar a conferência das cópias de execução e o `--force` onde ele já vale.
- Distinguir a falha de acesso (FONTE_EXTERNA) da ausência do instantâneo no modo `--copia`
  (DADOS).

**Non-Goals:**

- Alterar o cache das execuções, o formato do instantâneo ou o `config.toml`.
- Fazer `--copia` baixar, conferir ou regravar o instantâneo.
- Migrar dados: o instantâneo atual continua legível e é reaproveitado.

## Decisions

### A leitura viva fica em `Contexto.zotero`, e é o único ponto de decisão

`Contexto.zotero`, ao ser consultado, distingue três casos:

- cópia em memória (`_zotero` já preenchido, autoteste e leituras preparadas): devolve como
  está, sem acesso;
- `ctx.copia` verdadeiro: lê `[temporarios] zotero` com `zotero.le_copia`, sem acesso à rede;
  ausente ou ilegível sobe DADOS; biblioteca ou coleção diferente da configurada sobe DADOS,
  nomeando as duas;
- padrão: confere o par biblioteca/coleção com `zotero.confere_colecao` e lê a coleção viva com
  `zotero.le_colecao`, memorizando o documento em `_zotero`. Nada é gravado no disco.

A falha de acesso sobe como FONTE_EXTERNA, sem ser convertida em DADOS e sem cair no
instantâneo: quem quer o instantâneo pede `--copia`. A alternativa — decidir em cada
consumidor — duplicaria a regra e deixaria consumidores lendo o arquivo direto, contra o
objetivo de reduzir a duplicação.

### `--copia` é opção de invocação, aceita por todo subcomando que monta o contexto

O parser acrescenta `--copia` a todo subcomando criado com contexto, exceto `sementes
sincronizar` e `autoteste executar`. `sementes sincronizar` lê o Zotero vivo por definição e é
quem grava o instantâneo; o autoteste injeta o documento em memória. O contexto carrega o
valor e o propaga nas cópias (`com_config`, `com_texto`, `com_zotero`), para que os
subcomandos não precisem repassá-lo.

`--copia` não é chave do `config.toml`: a escolha fica no histórico do comando, não no
controle de versão, e uma configuração versionada com `copia` não passa a servir dados fixos
a todos sem que o comando o diga.

### O instantâneo só é produzido por `sementes sincronizar --gravar`

A etapa de cópia de `sementes sincronizar --gravar` continua lendo a coleção viva e gravando
`[temporarios] zotero` com o marcador. As análises não criam, não baixam e não regravam o
arquivo. `zotero.completa`, que roda no encadeamento do `--gravar`, continua lendo a cópia que
a etapa anterior acabou de gravar — é o único leitor de arquivo que permanece, porque escreve
item a item e precisa das versões da leitura corrente.

### O modo `--copia` é offline e sem conferência

A leitura com `--copia` não compara versão de biblioteca, mapa de itens nem marcador: o
instantâneo pode estar defasado, e quem o escolheu sabe disso. A conferência de versão só faz
sentido para escrever, e quem escreve é `sementes sincronizar --gravar`, que relê o Zotero. A
via da cópia é informada, mas não reprova: a versão de item só conflita na escrita. A
ausência do arquivo e a divergência de biblioteca/coleção reprovam com DADOS antes de
qualquer cálculo.

### `--force` continua sendo das cópias de execução

`--force` baixa de novo as cópias de execução, como hoje. Ele não baixa nem regrava
`[temporarios] zotero` em nenhum modo: em `--copia`, o instantâneo é lido como está; no
padrão, a leitura já é viva. Atualizar o instantâneo é `sementes sincronizar --gravar`, com o
relato de diferenças que ele já faz.

### A origem das sementes é dita na saída

A leitura viva informa via, coleção, versão da biblioteca e data e hora; a leitura com
`--copia` informa via e data e hora da cópia, e diz que não houve conferência. O relato é
emitido uma vez por contexto, no destino que o comando já usa: com `--json`, no stderr, para
não corromper o objeto legível por máquina.

### Consequência assumida: todo subcomando que lê o protocolo acessa o Zotero por padrão

`configuracao mostrar`, `documentos validar`, `dados validar`, `termos validar`, `strings
gerar`, `projeto mostrar`, `projeto avaliar`, `pendencias mostrar`, `cobertura ensaiar` e os
demais que montam o contexto passam a ler o Zotero vivo. Com o instantâneo e `--copia`,
continuam offline. Na via `web` sem chave, o padrão sai CONFIGURACAO; `--copia` funciona sem
chave, se o instantâneo existir. É o preço de eliminar a cópia como fonte primária; a saída
nomeia a origem.

### Reprodutibilidade passa a ser explícita

O padrão lê o estado corrente do Zotero; duas execuções em datas diferentes podem ver
coleções diferentes. Para reproduzir, o pesquisador usa `--copia` com o instantâneo que
acompanha o resultado, ou compara a versão e a data registradas na saída. `sementes
sincronizar --gravar` continua sendo o ponto que fixa o instantâneo, e o ponto de restauração
continua guardando o anterior antes de escrever.

## Risks / Trade-offs

- [Comando antes offline passa a exigir Zotero no padrão] → é a regra pedida; `--copia` com o
  instantâneo presente mantém o trabalho offline, e a mensagem diz a origem.
- [Via `web` sem chave deixa de ter leitura de sementes no padrão] → `--copia` é a saída, e o
  README passa a dizer isso.
- [Leitura viva mais lenta e sujeita a rede em todo comando] → `_zotero` memoriza por
  contexto, e cada subcomando faz no máximo uma leitura da coleção; a leitura é paginada como
  a da cópia.
- [Instantâneo defasado usado com `--copia`] → escolha explícita; a saída informa a data e a
  via, sem conferência, e `sementes sincronizar --gravar` atualiza.
- [Falha de acesso confundida com coleção vazia na via local] → a leitura viva confere o par
  biblioteca/coleção com `confere_colecao` antes de ler, como `zotero.copia` já faz.
- [Autoteste dependente do Zotero simulado] → os cenários novos usam o servidor simulado já
  existente; `com_zotero` injeta o documento em memória e o cenário `--copia` com o Zotero
  desligado prova a leitura offline.

## Migration Plan

Não há migração de dados: o formato do instantâneo e o `config.toml` não mudam. O instantâneo
existente continua válido e é lido com `--copia`; sem ele, o padrão lê o Zotero. Depois do
apply, rodar um comando sem `--copia` e conferir a leitura viva; repetir com `--copia` e o
Zotero desligado. Reversão: reverter o commit; o instantâneo gravado pela versão nova é lido
pela anterior sem conversão.
