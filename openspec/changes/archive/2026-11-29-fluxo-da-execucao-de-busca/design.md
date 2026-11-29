# Design

## Context

Motivação em `proposal.md` (Why). Estado atual, conferido no código e nos dados:

- `data/registro_execucao.json` mistura, por base, `execucoes` (as 8 atuais: WoS e Scopus,
  EB2 a EB5) e `sondagens` (BD1, BD2 e BD3). Cada execução carrega `forma`, `mede`, `origem`,
  `arquivo`, `vinculo`, `edicao` e `observacao` em prosa, além dos dados que importam.
- `src/rsl/busca/execucao.py` grava esse arquivo com os campos antigos e confere `--retorno`
  contra o arquivo exportado. Divergência sem `--justificar` é RECUSADO e nada é gravado.
- `src/rsl/busca/registro.py` já tem `chave_dedup` (DOI normalizado ou título normalizado),
  `identificador_execucao` (SHA-256 de sigla, expressão, data e hora e chaves ordenadas),
  `exportacao(cfg, c)` (cache `<[dados] execucoes>/<sigla>/<identificador>.ris` ou o caminho
  de `arquivo`) e `identifica`, que marca `duplicata_de` sem apagar nada.
- `src/rsl/zotero.py` já tem `Cliente` com as vias `local` e `web`, `garante` (cria coleção),
  `le_colecao`, `obtem_exportacao` (RIS paginado, escrita atômica) e `doi_do_item`. A função
  `obtem_exportacao` não tem chamador real; foi exercitada só pelo autoteste com servidor
  simulado.
- `[zotero] library` e `[zotero] search_collection` já existem; `[dados] temporarios` e
  `[dados] execucoes = "tmp/execucoes"` também, com a recusa de configuração que impede
  cache fora de `tmp/` e `tmp/` fora do `.gitignore`.
- As 8 exportações atuais estão em `data/execucoes/`, declaradas em `arquivo`. O leitor RIS
  (`leitores.py`) lê título, resumo, palavras-chave, ano, DOI, autores, veículo, idioma e
  tipo. O trabalho não commitado já separou as sondagens em `[dados] sondagens`
  (`data/sondagens.json`); `data/registro_execucao.json` ainda guarda as execuções e as
  sondagens antigas até a migração.
- As skills `executar-expressoes-de-busca` e `controlar-duplicatas` ainda descrevem o fluxo
  antigo: registro em `data/registro_execucao.json` e deduplicação feita nas análises.

Não verificado, e por isso objeto da sondagem do grupo 1 de `tasks.md`: a API local da versão
do Zotero em uso **criar item**. A sondagem da change anterior (`zotero-como-fonte-unica`,
1.2) mostrou que ela aceitou `POST collections` e recusou `POST items` com HTTP 401, sem que
a causa tenha sido apurada. A importação automática depende de criar item; se a via local
continuar recusando, o pesquisador decide usar a via `web` para a importação. Nenhum caminho
de código troca de via sozinho (AGENTS §9).

## Goals / Non-Goals

**Goals:**
- Um só arquivo de registro das execuções, com o mínimo do PRISMA-S e sem prosa repetida.
- A importação da exportação para a coleção da execução, automática, conferida e retomável.
- Uma só definição de identidade de registro, usada pela importação, pela deduplicação e
  pelas análises.
- A deduplicação feita por script próprio, com o movimento registrado e a contagem refazível.
- Análises sem rede: leem o cache da execução, não o Zotero.

**Non-Goals:**
- O registro das sondagens (change 5): o arquivo e o conteúdo de `sondagens` continuam como
  estão; só ganham chave de configuração própria para não se misturarem ao registro novo.
- As saídas das análises (change 6).
- Mesclar itens no Zotero. O script move a duplicata; não chama mesclagem, que o cliente
  atual não usa e cuja disponibilidade na API não foi verificada, e que perderia a
  proveniência por execução.
- Corrigir metadados durante a importação ou a deduplicação: campo ausente continua ausente.
- Decidir elegibilidade: duplicata é identidade do documento, não pertinência.

## Decisions

### D1. Um arquivo para as execuções, outro para as sondagens

`[dados] registro` passa a apontar `data/execucoes.json`. A chave `[dados] sondagens`,
já existente no `config.toml`, continua apontando `data/sondagens.json`; o arquivo misto
`data/registro_execucao.json` deixa de existir depois da migração. Sem essa separação,
`sondagens registrar` e `busca registrar` gravariam no mesmo arquivo e voltariam a misturar
execuções e sondagens.

- *Alternativa: manter `[dados] registro` no arquivo misto e criar uma chave para as
  execuções.* Rejeitada: o registro das execuções é o que muda de forma e de finalidade; a
  chave que o nomeia deve acompanhar o arquivo novo. As sondagens já têm chave própria no
  estado atual do repositório.
- *Alternativa: um só arquivo com duas listas.* Rejeitada pela proposta: o registro misto é
  o defeito que a change corrige.

O registro das execuções é de uso exclusivo do fluxo de execução, e o arquivo de sondagens
é da change `recursos-das-sondagens` (D10 dela). Nenhum dos dois fluxos lê o arquivo do
outro: o esquema da base do registro é fechado (só `base` e `execucoes`), a citação de
execução resolve só aqui, e a de sondagem, pela forma do `id`, só no arquivo de sondagens. A
migração das sondagens para `data/sondagens.json` foi feita por aquela change; esta só
remove o arquivo misto depois de migrar as execuções.

### D2. Forma do registro das execuções

`data/execucoes.json` mantém o agrupamento por base para preservar a citação `BDn/<id>`:

```json
{"bases": {"BD1": {"execucoes": [{
  "id": "EX1",
  "identificador": "<12 hex>",
  "expressao": "EB4",
  "texto": "<consulta completa>",
  "filtros": {"ano": "2017-2026", "idioma": "English OR Portuguese OR Spanish",
              "tipo_documental": "Article OR Review OR Proceedings Paper OR Book Chapter"},
  "data_hora": "2026-11-25T20:54:46-03:00",
  "retorno": 98,
  "registros_lidos": 98,
  "colecao_zotero": "<chave>",
  "duplicatas_removidas": 0,
  "duplicatas": [],
  "status": "valida",
  "justificativa_divergencia": ""
}]}}}
```

`id` (`EXn`) continua sendo o identificador curto da execução na base, usado nas citações da
fonte do procedimento. `identificador` é o hash de D4 da change anterior, usado no nome da
coleção e no cache. `colecao_zotero` é a chave da coleção. `duplicatas` guarda, por item
movido, a chave do item e a chave do item mantido; é dado de rastreabilidade, não prosa.
`duplicatas_removidas` começa em zero e só a deduplicação o altera. `registros_lidos` é o
número do arquivo exportado no momento do registro e não muda.

Saem `forma`, `mede`, `origem`, `arquivo`, `vinculo`, `edicao` e `observacao`. O que a
proposta chama de observação em prosa inclui `edicao` e `observacao`; `vinculo` (CAFe) não
é dado do PRISMA-S e, quando alterar o que a base entrega, pertence às contagens da busca,
não a cada execução. `status` e `justificativa_divergencia` ficam: são a memória da
conferência entre retorno declarado e arquivo, e sem eles a divergência aceita desapareceria.

- *Alternativa: lista plana de execuções.* Rejeitada: perderia o agrupamento por base que a
  conferência, as citações e as contagens já usam.
- *Alternativa: guardar o caminho do arquivo.* Rejeitada pela proposta: o cache é derivado do
  identificador, e o caminho de um `tmp/` não é dado da execução.

### D3. Importação automática pela API, com o RIS convertido em item

`busca registrar <base> <expressao> <arquivo> --retorno N --data-hora ... --filtro K=V`
(valores de `D1`/`D2`) passa a:

1. ler e conferir a exportação, como hoje, inclusive a divergência de retorno;
2. calcular `identificador_execucao`;
3. localizar ou criar a coleção da execução dentro da coleção da base, com nome
   `<identificador> <sigla> <expressão> <data>`, por `garante`;
4. converter cada registro RIS no item JSON do Zotero e criar os itens na coleção pela via
   configurada, um pedido por vez;
5. reler a coleção e exigir `registros_lidos` itens com as mesmas chaves de deduplicação do
   arquivo;
6. gravar o cache da exportação original e, só então, a entrada em `data/execucoes.json`.

A conversão mapeia os campos que o leitor e as análises usam: título, resumo,
palavras-chave, ano (em `date`), DOI, autores, veículo e tipo. O tipo canônico do leitor
(`TIPOS_RIS`) escolhe o `itemType` do Zotero (artigo, capítulo, comunicação, livro). O RIS
original fica no cache; a importação não é a fonte dos campos das análises.

A criação de item não é transacional. A retomada é garantida pelo nome da coleção, que
começa pelo identificador: repetir o comando localiza a coleção existente, compara as chaves
de deduplicação dos itens com as do arquivo e importa só o que falta. O registro só é
gravado quando a contagem e as chaves fecham; falha no meio relata a coleção criada e o que
falta, sem gravar a execução.

- *Alternativa: importação manual no desktop, com o script conferindo.* Preterida pelo
  pesquisador: o passo manual é o que se quer eliminar, e a conferência de contagem e de
  chave já existe no script.
- *Alternativa: pedir o RIS diretamente à API.* A API do Zotero recebe item em JSON; não há
  ingestão de RIS no cliente atual. A conversão é o caminho compatível com `campos`,
  `doi_do_item` e `POST items`.
- *Alternativa: importar pela interface, com o pesquisador arrastando o arquivo.* Seria
  manual e não deixaria o script conferir item a item antes de gravar o registro.

### D4. Cache é a exportação da execução, não a coleção viva

No registro, o cache recebe o RIS original, de forma atômica, no caminho do identificador.
As análises continuam lendo esse arquivo; nenhuma delas consulta o Zotero. `busca obter`
reobtém a exportação da coleção viva, busca pela chave cada item que a deduplicação moveu
(registrado em `duplicatas`) e recompõe o cache com os dois conjuntos; só grava se o total
for `registros_lidos`. Item movido ausente é DADOS, sem sobrescrever o cache anterior.

Isso separa dois usos: o cache do registro é o retrato da execução, com os registros que a
base devolveu, e é o que as contagens por base usam; a coleção viva é o acervo que a
deduplicação reduziu. A reobtenção recompõe o retrato a partir das duas coleções, para que a
perda do `tmp/` não apague a proveniência nem a contagem de duplicatas.

- *Alternativa: obter sempre da coleção viva, sem recompor.* Rejeitada: depois da
  deduplicação, a coleção não tem mais o retorno da base, e as análises perderiam a marca
  `duplicata_de` e a contagem por base.
- *Alternativa: gravar o cache só por `busca obter`.* Rejeitada: obrigaria uma segunda
  chamada e uma segunda leitura da coleção para toda execução, e o arquivo original já está
  em mãos no registro.

### D5. Deduplicação por script próprio, com movimento para `duplicatas`

`busca deduplicar` reúne os itens das coleções de execução do corpus, na ordem dele (bases na
ordem da tabela do protocolo; execuções na ordem do registro). O corpus é o da derivação: só
as execuções da expressão executada, com status válido e estado não excluído; a sonda e as
execuções diretas de conferência ficam de fora e não são tocadas no Zotero (decisão do
pesquisador, 2026-11-29). O comando calcula `chave_dedup` de cada
um e, para cada chave repetida, mantém a primeira ocorrência e move as demais para a
subcoleção `duplicatas` da coleção das buscas. O movimento é um `PATCH` do item com a lista
de `collections` sem a coleção de execução e com a coleção de duplicatas; as outras
pertenças do item são preservadas. Nada é apagado da biblioteca.

Sem `--gravar`, o comando imprime o plano (grupo, item mantido, item a mover, coleções) e não
escreve. Com `--gravar`, aplica um item por vez, para na primeira recusa (FONTE_EXTERNA, sem
nova tentativa) e grava o que já foi movido, para que a repetição não mova de novo. O
registro de cada execução guarda `duplicatas` e `duplicatas_removidas`.

Identidade: só a chave exata. DOI normalizado quando houver; sem DOI, título normalizado.
Registro sem DOI e sem título não se agrupa. Título igual com DOI diferente é par duvidoso e
fica como dois registros, conforme a skill `controlar-duplicatas`; o relato nomeia esses
pares.

- *Alternativa: deixar o Zoplicate fazer a deduplicação.* Preterida pelo pesquisador: o
  plugin foi trocado por script próprio, e a operação precisa ser reproduzível e auditável
  no repositório.
- *Alternativa: mesclar os itens.* Rejeitada: o cliente atual não usa mesclagem e a
  disponibilidade dela na API não foi verificada; além disso, a mesclagem apagaria a
  proveniência por execução, que é o que permite calcular as duplicatas de cada base.
- *Alternativa: só marcar no registro, sem mover.* Preterida pelo pesquisador: a coleção
  viva ficaria com as repetições, e a conferência de DOI duplicado não teria efeito no
  acervo.
- *Alternativa: mover para uma coleção de duplicatas por base.* Rejeitada: a duplicata pode
  ser de outra base; uma coleção única preserva o par mantido/movido e a contagem global.

### D6. Contagens por base e contagem de únicos

As contagens por base continuam vindo de `registros_lidos` e do cache do registro, não do
tamanho da coleção viva. A contagem de registros únicos é a soma de `registros_lidos` menos a
soma de `duplicatas_removidas`; o relatório imprime o número e as parcelas. A conferência
depois de `--gravar` reprova se duas entradas das coleções de execução ainda tiverem a mesma
chave.

- *Alternativa: contar itens da coleção.* Rejeitada: o tamanho muda com a deduplicação e não
  distingue o retorno da base do acervo deduplicado.

### D7. Migração das 8 execuções

A migração usa o próprio `busca registrar`, oito vezes, com o `data_hora` do registro antigo
e os filtros que o texto de cada consulta declara, lendo os arquivos de `data/execucoes/`.
Antes de cada registro, o script confere o número de registros do arquivo contra
`registros_lidos` antigo; depois dos oito, confere as contagens por base e a soma das
duplicatas contra a derivação atual. Só então `data/execucoes/` é removido. O arquivo antigo
`data/registro_execucao.json`, cujas sondagens já foram migradas por `recursos-das-sondagens`,
só guarda as execuções antigas, e é apagado ao fim da migração.

- *Alternativa: script de migração próprio.* Rejeitada: duplicaria a lógica de importação e
  de identificador, e a migração deixaria de exercitar o caminho de produção.

### D8. Configuração e conferência

`[dados] registro` aponta `data/execucoes.json`; `[dados] sondagens` continua apontando
`data/sondagens.json`. As duas entram no `ESQUEMA` de `src/rsl/config.py` (a segunda já
entra). O `dados conferir` passa a conferir o registro das execuções contra os campos de D2 e
a existência do cache, com o esquema da base fechado: chave diferente de `base` e
`execucoes` reprova, qualquer que seja, e `id` de execução na forma de resultado de sondagem
reprova. A conferência das sondagens é da change `recursos-das-sondagens` e não lê este
registro. A citação `BDn/<id>` cujo `id` não tem a forma de sondagem resolve só em
`bases.BDn.execucoes`, como o delta de `cobertura-por-base` exige; a de sondagem é do
requisito que aquela change acrescenta.

- *Alternativa: manter `[dados] registro` para as sondagens e criar uma chave para as
  execuções.* Rejeitada em D1.

### D9. Autoteste

Os casos novos ficam em `autoteste/busca.py`, `autoteste/dados.py` e `autoteste/zotero.py`,
com o servidor simulado por `abrir`. Cada recusa prova que reprova: importação parcial,
identificador repetido, contagem inesperada na reobtenção, movimento de duplicata, repetição
sem mover de novo, DOI remanescente e par duvidoso. O caso de importação conta os pedidos e
exige um por item, sem paralelo nem nova tentativa. Nenhum caso lê o `.env` real.

### D10. Skills

`executar-expressoes-de-busca` passa a descrever o registro como importação para a coleção da
execução, com a conferência de retorno e de contagem, e mantém as regras de segurança. A
skill `controlar-duplicatas` passa a descrever a passagem por identificador feita pelo script,
o movimento para `duplicatas`, a contagem de removidas e a regra do par duvidoso; a passagem
por semelhança deixa de ser automática e passa a ser conferência humana do que a chave exata
não resolve. As duas citam o comando, não o plugin.

## Risks / Trade-offs

- [A API local recusou `POST items` com 401 na sondagem anterior] → a sondagem do grupo 1
  repete a criação de um item mínimo. Se continuar recusando, a importação usa a via `web`,
  escolhida pelo pesquisador; o comando não troca de via sozinho e a mensagem diz qual via
  recusou.
- [A conversão RIS → JSON perde campo que a análise usa] → a tabela de conversão cobre os
  campos que `le_arquivo` lê, e a migração compara a reexportação da coleção com o original
  campo a campo nos 8 casos. O RIS original fica no cache, então uma perda na importação não
  altera as análises; altera o que o Zotero mostra.
- [Importação parcial deixa coleção pela metade] → a coleção é nomeada pelo identificador e
  a retomada compara chaves e completa o que falta; o registro só é gravado com a contagem
  fechada. A coleção parcial é relatada com a chave.
- [A deduplicação reduz a coleção da execução e o tamanho deixa de ser o retorno da base] →
  `registros_lidos` e o cache do registro preservam o retorno; as contagens leem os dois, e
  `busca obter` confere a diferença contra `duplicatas_removidas`.
- [O cache se perde e a coleção já foi deduplicada] → `busca obter` recompõe o cache com os
  itens da coleção e os itens movidos, a partir das chaves de `duplicatas`; item movido
  ausente é DADOS. O retorno original e o número de removidas continuam em `registros_lidos`
  e `duplicatas_removidas`.
- [Identificador truncado colide] → DADOS ao encontrar coleção homônima, sem escolha
  silenciosa.
- [Título normalizado agrupa estudos diferentes] → só quando os dois não têm DOI; título
  igual com DOI diferente não se funde, e o par é relatado.
- [PATCH de item na via local recusado como o `POST items`] → o plano é impresso antes; a
  recusa para o movimento e não grava contagem. A via é decisão do pesquisador.

## Migration Plan

1. Sondagem (grupo 1): criar um item mínimo na coleção de teste pela via configurada e
   apagar o que foi criado, com autorização. Se a via local recusar, registrar a decisão de
   via para a importação.
2. Configuração: `[dados] registro` → `data/execucoes.json`; `[dados] sondagens` já aponta
   `data/sondagens.json`; esquema e `config.toml`.
3. Código: registro novo, importação, cache, `busca obter`, `busca deduplicar`,
   `dados conferir` e autoteste.
4. Migração das 8 execuções com `busca registrar`; conferência das contagens; remoção de
   `data/execucoes/` e da parte das execuções do arquivo antigo.
5. Skills e README.
6. `projeto autoteste`, `documentos conferir`, `dados conferir` e `busca derivar` (ensaio);
   `openspec validate fluxo-da-execucao-de-busca --strict`.

Reversão: restaurar `config.toml`, o registro antigo e as chaves do esquema. As coleções
criadas no Zotero ficam; apagá-las é decisão do pesquisador. Nenhuma entrada em
`data/historico.md`: são decisões de ferramenta.

## Resultados das sondagens

Sondagem do grupo 1 (tarefa 1.1), feita em 2026-11-29T07:35-03:00 com autorização do
pesquisador, pela via `local` (`[zotero] acesso`), na biblioteca `groups/6781444`, dentro da
coleção `buscas` (`GSHTCVXN`). Um pedido por vez, com o cliente `zotero.Cliente` e as
credenciais locais de escrita; nenhuma nova tentativa.

| Passo | Pedido | Status | Corpo relevante |
| --- | --- | --- | --- |
| 1 | `POST collections` (`sondagem-teste`, filha de `buscas`) | 200 | `successful.0.key = LGDTAGLI`, versão 171 |
| 2 | `POST items` (`journalArticle`, só título, na coleção de teste) | 200 | `successful.0.key = UZVQKH8H`, versão 172; `failed` vazio |
| 3 | `DELETE items/UZVQKH8H` (`If-Unmodified-Since-Version: 172`) | 204 | vazio |
| 4 | `DELETE collections/LGDTAGLI` (`If-Unmodified-Since-Version: 171`) | 204 | vazio |
| 5 | `GET` do item e da coleção apagados | 404 e 404 | nada ficou para trás |

Resultado: a via local **cria item**. A recusa com HTTP 401 da sondagem anterior não se
repetiu com as credenciais locais de escrita (`Zotero-API-Key` local e `Zotero-Server-ID`);
a causa daquela recusa não foi apurada além disso. A importação segue pela via `local`, a de
`[zotero] acesso`. A tarefa 1.2 não se aplica, porque não houve recusa. Se uma recusa ocorrer
na importação, a troca para a via `web` continua sendo decisão do pesquisador: nenhum caminho
de código troca de via sozinho.

## Open Questions

Nenhuma que mude as specs, a abordagem ou as tarefas. A via da importação, se a sondagem
recusar a local, é decisão do pesquisador registrada no grupo 1.
