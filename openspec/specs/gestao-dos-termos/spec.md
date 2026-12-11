# gestao-dos-termos Specification

## Purpose
TBD - created by archiving change organizacao-por-entidades. Update Purpose after archive.

## Requirements

### Requirement: Arquivo de termos
O arquivo de termos, localizado por `[protocolo] termos`, SHALL ser um TOML escrito pelo
pesquisador, com uma tabela `[[termos]]` por termo do quadro, identificada por `faceta`,
`idioma` e `termo`. Os campos opcionais SHALL ser `recusa_padronizacao`, `termo_adotado`,
`aceite_ReT`, `contagem`, `formas`, `origem`, `equivale` e `nota_escopo`. `contagem` SHALL
admitir `nao_contavel`, `irregular` e `vetada`; `irregular` e `vetada` exigem `formas`, e
`nao_contavel` não as admite. Toda `contagem` SHALL ter `origem`. Campo desconhecido,
identificação ausente, chave repetida ou `contagem` incoerente com `formas` MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando a tabela e o campo. O esquema SHALL constar de
`projeto mostrar --gramatica`.

#### Scenario: Termo com decisão e contagem
- **WHEN** `pedagogical content knowledge` (FCT2, en) tem `aceite_ReT = true`,
  `contagem = "nao_contavel"` e `origem`
- **THEN** a leitura aceita a tabela, e o termo entra no bloco sem plural

#### Scenario: Contagem sem origem
- **WHEN** uma tabela traz `contagem = "irregular"` e `formas`, sem `origem`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e `origem`

#### Scenario: Campo do script no arquivo de termos
- **WHEN** uma tabela traz `consultado_em`
- **THEN** a leitura reprova, nomeando o campo como desconhecido e dizendo que ele é do
  registro de consultas (`[execucao] consultas`)

### Requirement: Contagem pela palavra principal
O arquivo de termos SHALL admitir tabelas `[[palavras]]`, identificadas por `forma` e
`idioma`, com `contagem`, `formas` e `origem`, nas mesmas regras de `[[termos]]`. A palavra
principal de uma locução SHALL ser a última palavra em `en` e, em `pt` e `es`, a primeira. A
contagem de um termo SHALL vir, nesta precedência: da sua tabela em `[[termos]]`; da tabela
`[[palavras]]` da sua palavra principal; da regra regular (`flexao-dos-termos`). Palavra
principal `nao_contavel` deixa a locução inteira sem plural. Palavra principal `irregular`
dá as suas formas à palavra flexionada, e o resto da locução segue a regra. Palavra principal
`vetada` tira da regra a forma vetada.

#### Scenario: Locução herda a palavra
- **WHEN** `[[palavras]]` declara `education`, en, `nao_contavel`, e o termo
  `adult education` não tem contagem própria
- **THEN** `adult education` entra no bloco sem plural, e o ensaio indica a origem `palavra`

#### Scenario: Palavra principal em português
- **WHEN** `[[palavras]]` declara `educação`, pt, `nao_contavel`, e o quadro traz
  `educação de adultos`
- **THEN** o termo entra sem plural

#### Scenario: Termo prevalece sobre a palavra
- **WHEN** `education` é `nao_contavel` em `[[palavras]]`, e o termo `teacher education`
  declara `contagem = "irregular"` com `formas = ["teacher educations"]`
- **THEN** a forma do termo é `teacher educations`

#### Scenario: Palavra irregular
- **WHEN** `[[palavras]]` declara `thesaurus`, en, `irregular`, com `thesauri`
- **THEN** a flexão de `multilingual thesaurus` produz `multilingual thesauri`

### Requirement: Exceção redundante e palavra candidata relatadas
`protocolo validar --termos` e `termos validar` SHALL relatar, sem reprovar, a contagem de
`[[termos]]` igual à que o termo herdaria de `[[palavras]]`, como redundante. Devem também
relatar, como candidata, a palavra principal sem tabela em `[[palavras]]` cujas locuções do
quadro, duas ou mais, declaram todas a mesma `contagem` por termo. O relato SHALL nomear a
palavra, o idioma e as locuções, e orientar a declarar a palavra e retirar as contagens por
termo. A decisão é do pesquisador: nenhum comando cria `[[palavras]]`.

#### Scenario: Palavra candidata
- **WHEN** `educação a distância`, `educação básica` e `educação de adultos` declaram
  `nao_contavel` por termo, e `educação` não está em `[[palavras]]`
- **THEN** o relato nomeia `educação`, pt, e as três locuções, e o arquivo não muda

#### Scenario: Contagem redundante
- **WHEN** `educação` está em `[[palavras]]` como `nao_contavel`, e `educação básica` ainda
  declara `nao_contavel`
- **THEN** o relato nomeia `educação básica` como redundante

### Requirement: Arquivo de termos sincronizado com o quadro
O arquivo de termos SHALL ter exatamente uma tabela `[[termos]]` por termo do quadro
corrente. `termos validar --gravar` SHALL criá-la vazia para o termo novo e retirar a do termo
que saiu do quadro, com os seus campos e sem histórico. Deve preservar byte a byte as tabelas
que permanecem, os comentários e `[[palavras]]`. `[[palavras]]` não é sincronizada. A
sincronização SHALL ser feita na mesma gravação do registro de consultas, de modo atômico
para os dois arquivos. `protocolo validar --termos` MUST reprovar o arquivo de termos dessincronizado,
nomeando os termos que faltam e os que sobram, e orientar `termos validar --gravar`.

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `educação digital` do CT2 em pt, e o termo declara
  `contagem = "nao_contavel"`
- **THEN** `termos validar --gravar` retira a tabela do termo, com a contagem, e a lista na
  saída

#### Scenario: Termo acrescentado
- **WHEN** o pesquisador inclui `learning design` na FCT3 em en
- **THEN** `termos validar --gravar` cria a tabela só com `faceta`, `idioma` e `termo`

#### Scenario: Dessincronizado
- **WHEN** o quadro foi editado e o arquivo de termos não foi regravado
- **THEN** `protocolo validar --termos` reprova, nomeando cada termo que falta e cada tabela que
  sobra

### Requirement: Equivalência entre idiomas conferida
`equivale` SHALL ser uma lista de termos do quadro da mesma faceta, cada um na forma
`"<termo> (<idioma>)"`, em idioma diferente do da tabela. Termo citado ausente do quadro,
de outra faceta ou no mesmo idioma MUST reprovar em `protocolo validar --termos`, nomeando a tabela e
o termo citado. A equivalência é declaração do pesquisador: não precisa ser recíproca, e a
falta dela não reprova.

#### Scenario: Equivalente declarado
- **WHEN** `pedagogical content knowledge` (FCT2, en) declara
  `equivale = ["conhecimento pedagógico do conteúdo (pt)"]`, que não está no quadro
- **THEN** `protocolo validar --termos` reprova, nomeando a tabela e o termo citado

### Requirement: Listas da estratégia citam termos do quadro
Os termos das listas da `estrategia.toml` (forma radical, subconjunto, forma curada,
`[[reducao]]`) SHALL ser termos do quadro da faceta da lista ou formas da base declaradas no
`adaptador.toml`. `buscas gerar [--base <base>]` SHALL sincronizar essas listas com o quadro e com a
STR, nos idiomas que a base declara para a faceta:
- retirar de toda lista o termo que não está na STR, não é subsumido por termo dela e não é
  forma da base;
- retirar de `[[reducao]]` o termo que não está no quadro da faceta;
- acrescentar à forma radical o termo da STR que ela não traz, não alcança pelas classes de
  derivação declaradas e não reduz.

O ensaio SHALL mostrar a diferença e sair com REPROVADO quando há diferença. O `--gravar` SHALL
aplicá-la à `estrategia.toml`, reescrevendo só os trechos afetados, antes de gerar o
procedimento. A saída SHALL listar cada termo acrescentado ou retirado, com base, faceta e
lista. A sincronia MUST NOT acrescentar termo a subconjunto nem a forma curada.

#### Scenario: Termo novo entra na forma radical
- **WHEN** a STR2 ganhou `language instruction`, e a forma radical da FCT2 da ERIC não o
  traz nem o reduz
- **THEN** o ensaio mostra o acréscimo e reprova; o `--gravar` acrescenta o termo, gera o
  procedimento com ele e lista o acréscimo

#### Scenario: Redução de termo do quadro fora da STR
- **WHEN** `pedagogical` está em `[[reducao]]` da FCT2 da ERIC, no quadro do CT2 e fora da
  STR2
- **THEN** a entrada fica

#### Scenario: Redução de termo fora do quadro
- **WHEN** `massive open online course` está em `[[reducao]]` da FCT2 da ERIC e não está no
  quadro
- **THEN** o `--gravar` retira a entrada e lista a retirada

#### Scenario: Idioma não declarado
- **WHEN** a Brapci declara só `pt` para a FCT2, e a STR2 traz `language instruction`
- **THEN** nada se acrescenta nem se reprova na Brapci por esse termo

### Requirement: Seleção escrita à mão cobre a STR
Termo da STR que um subconjunto ou uma forma curada da base não traz, não alcança pelas
classes de derivação declaradas e não reduz MUST reprovar a base, no ensaio e no `--gravar`,
nos idiomas declarados da faceta. A mensagem SHALL nomear base, faceta, seleção e termo, e
orientar as duas saídas: incluir o termo na seleção ou declará-lo em `[[reducao]]`. As demais
bases não reprovam por isso.

#### Scenario: Seleção defasada
- **WHEN** a STR1 ganhou um termo que a forma curada da base não traz, não alcança e não reduz
- **THEN** `buscas gerar --base <base> --gravar` reprova, nomeando a seleção e o termo, e não grava
  nada da base

### Requirement: Formas da base no adaptador
O `adaptador.toml` SHALL admitir tabelas `[[formas_da_base]]`, com `faceta`, `forma` e
`motivo`, todos exigidos, para a forma que só aquela base usa e que não está no quadro. A forma
da base SHALL ser escrita no bloco como declarada, sem flexão. Forma da base que também está
no quadro da faceta MUST reprovar a base, mandando citar o termo do quadro. Termo de lista da
`estrategia.toml` que não está no quadro nem nas formas da base MUST reprovar a base.

#### Scenario: Forma só da ERIC
- **WHEN** o `adaptador.toml` da ERIC declara `learner` e `learners` na FCT2, com motivo, e a
  forma radical os traz
- **THEN** a conferência da ERIC não reprova por eles, e os blocos os trazem sem flexão

#### Scenario: Forma solta
- **WHEN** a forma radical da ERIC traz `learners`, e o `adaptador.toml` não a declara
- **THEN** a conferência da ERIC reprova, nomeando a forma e as duas saídas

### Requirement: Migração única dos arquivos de termos
`termos migrar --de-validacao <caminho> --de-flexoes <caminho>` SHALL converter o registro da
validação e o arquivo de exceções anteriores: os campos do script vão para o registro de
consultas, e os do pesquisador e as exceções, para `[[termos]]` do arquivo de termos. A
conversão SHALL preservar todo valor. Exceção de termo fora do quadro SHALL ser listada e não
migrada. A migração SHALL também mover as formas fora do quadro das listas da `estrategia.toml`
para `[[formas_da_base]]` do `adaptador.toml`, com o motivo extraído do rótulo da lista ou
marcado PENDENTE. Sem `--gravar`, SHALL só exibir a conversão; com `--gravar`, gravar os
arquivos novos de modo atômico. A migração MUST ser recusada quando um arquivo de destino já
existe, e MUST NOT apagar os arquivos anteriores. Ao fim, SHALL listar as palavras candidatas
(requisito "Exceção redundante e palavra candidata relatadas").

#### Scenario: Migração completa
- **WHEN** se executa `termos migrar --de-validacao <registro anterior>
  --de-flexoes <exceções anteriores> --gravar`
- **THEN** o arquivo de termos e o registro de consultas são criados; cada aceite, termo
  adotado, recusa e exceção do quadro está no arquivo de termos; cada campo do script está no
  registro de consultas; e os arquivos anteriores continuam no lugar

#### Scenario: Exceção fora do quadro
- **WHEN** o arquivo de exceções declara `practice`, en, que não está no quadro
- **THEN** a migração lista a exceção como não migrada

#### Scenario: Destino existente
- **WHEN** o arquivo de termos já existe
- **THEN** a migração reprova sem gravar nada, nomeando o arquivo

### Requirement: Autoteste prova a gestão dos termos
O autoteste SHALL provar: a leitura e a reprovação do esquema; a precedência termo, palavra e
regra, nos três idiomas; a sincronização com o quadro, com a preservação byte a byte; a
sincronia das listas, com acréscimo só à forma radical; a reprovação da seleção defasada, da
forma solta e da equivalência inválida; e a migração sem perda de valor, conferida campo a
campo contra os arquivos anteriores.

#### Scenario: Conferência desligada
- **WHEN** o autoteste desliga a conferência da forma solta
- **THEN** o caso da forma solta passa, e o autoteste prova que, com a conferência, a base
  reprova
