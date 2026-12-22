# gestao-dos-termos Specification

## Purpose
Manter, num arquivo de termos escrito pelo pesquisador e sincronizado com o quadro
terminológico, o que cada termo precisa além do quadro — contagem e formas de flexão,
padronização, equivalência entre idiomas, e a escolha de cada base (redução e subconjunto) —
e conferir que a estratégia de cada base cita só termos do quadro, com a escolha por base no
arquivo de termos, para que as expressões de busca derivem do vocabulário controlado e não
de listas escritas à parte.

## Requirements

### Requirement: Arquivo de termos
O arquivo de termos, localizado por `[protocolo] termos`, SHALL ser um TOML escrito pelo
pesquisador e pelo script, com uma tabela `[[termos]]` por termo do quadro, identificada por `faceta`,
`idioma` e `termo`. Os campos opcionais SHALL ser os da consulta (`consultado_em`,
`origem_da_consulta`, `termos_localizados`, `termo_recomendado`, `classificacao_recomendada`, escritos pelo
script) e os do pesquisador: `recusa_padronizacao`, `termo_adotado`, `aceite_ReT`, `contagem`, `formas`, `origem`, `equivale` e `nota_escopo`. `contagem` SHALL
admitir `nao_contavel`, `irregular` e `vetada`; `irregular` e `vetada` exigem `formas`, e
`nao_contavel` não as admite. Toda `contagem` SHALL ter `origem`. Campo desconhecido,
identificação ausente, chave repetida ou `contagem` incoerente com `formas` MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando a tabela e o campo. O esquema SHALL constar de
`projeto mostrar --gramatica`.

#### Scenario: Termo com decisão e contagem
- **WHEN** `pedagogical content knowledge` (faceta do domínio educacional, en) tem `aceite_ReT = true`,
  `contagem = "nao_contavel"` e `origem`
- **THEN** a leitura aceita a tabela, e o termo entra no bloco sem plural

#### Scenario: Contagem sem origem
- **WHEN** uma tabela traz `contagem = "irregular"` e `formas`, sem `origem`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e `origem`

#### Scenario: Campo do script no arquivo de termos
- **WHEN** uma tabela traz `consultado_em`, `origem_da_consulta` e `termos_localizados`
- **THEN** a leitura aceita a tabela, e os campos valem como a consulta do termo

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
corrente. `termos validar --gravar` SHALL criá-la para o termo novo, só com a identificação e o que a
consulta da mesma execução trouxer, e retirar a do termo que saiu do quadro, com os seus campos
e sem histórico. Nas tabelas que permanecem, o script SHALL alterar só as linhas dos campos da
consulta e acrescentar, quando ausentes, `termo_adotado = ""` ao termo consultado e
`aceite_ReT = ""` ao termo que aguarda aceite; os campos do
pesquisador, os comentários e `[[palavras]]` SHALL ficar byte a byte. `[[palavras]]` não é
sincronizada. `protocolo validar --termos` MUST reprovar o arquivo de termos dessincronizado,
nomeando os termos que faltam e os que sobram, e orientar `termos validar --gravar`.

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira `educação digital` do quadro da faceta do domínio educacional, em pt, e o termo declara
  `contagem = "nao_contavel"`
- **THEN** `termos validar --gravar` retira a tabela do termo, com a contagem, e a lista na
  saída

#### Scenario: Termo acrescentado
- **WHEN** o pesquisador inclui `learning design` na faceta das práticas do processo de ensino-aprendizagem, em en
- **THEN** `termos validar --gravar` cria a tabela com `faceta`, `idioma` e `termo`, sem campos
  da consulta enquanto o termo aguarda consulta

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
- **WHEN** `pedagogical content knowledge` (faceta do domínio educacional, en) declara
  `equivale = ["conhecimento pedagógico do conteúdo (pt)"]`, que não está no quadro
- **THEN** `protocolo validar --termos` reprova, nomeando a tabela e o termo citado

### Requirement: Listas da estratégia citam termos do quadro
Os termos das strings de cada base (forma radical, subconjunto e forma curada) SHALL ser
termos do quadro da faceta, lidos do quadro e do arquivo de termos; nenhum arquivo da pasta
da base SHALL listar termo. `buscas gerar [--base <base>]` SHALL derivar a forma radical e
montar os subconjuntos a partir do arquivo de termos, nos idiomas que a base declara para a
faceta. A saída do ensaio SHALL listar cada termo que entra ou sai da forma radical ou de um
subconjunto em relação ao procedimento gravado, com base, faceta e lista, e sair com
REPROVADO quando há diferença.

#### Scenario: Termo novo entra na forma radical
- **WHEN** a STR da faceta do domínio educacional ganhou `language instruction`, que nenhum termo dela alcança e que a ERIC
  não reduz
- **THEN** o ensaio mostra o acréscimo na forma radical da faceta do domínio educacional na ERIC e reprova; o
  `--gravar` gera o procedimento com ele e lista o acréscimo

#### Scenario: Redução de termo do quadro fora da STR
- **WHEN** `pedagogical` tem `reducao` para a ERIC, está no quadro da faceta do domínio educacional e fora da STR dessa faceta
- **THEN** a redução fica, e a leitura não reprova

#### Scenario: Redução de termo fora do quadro
- **WHEN** `massive open online course` sai do quadro, e a tabela dele trazia `reducao` para a
  ERIC
- **THEN** `termos validar --gravar` retira a tabela com a redução, e nenhum arquivo da ERIC
  precisa ser editado

#### Scenario: Idioma não declarado
- **WHEN** a Brapci declara só `pt` para a faceta do domínio educacional, e a STR dessa faceta traz `language instruction`
- **THEN** nada se acrescenta nem se reprova na Brapci por esse termo

### Requirement: Seleção escrita à mão cobre a STR
Termo da STR que um subconjunto ou uma forma curada da base não traz, não alcança pelas
classes de derivação declaradas e não reduz MUST reprovar a base, no ensaio e no `--gravar`,
nos idiomas declarados da faceta. A mensagem SHALL nomear base, faceta, seleção e termo, e
orientar as duas saídas, ambas na tabela do termo no arquivo de termos: incluir a base e a
seleção em `subconjuntos` ou declarar a base em `reducao`. As demais bases não reprovam por
isso.

#### Scenario: Seleção defasada
- **WHEN** a STR da faceta dos artefatos de representação e organização do conhecimento ganhou um termo que o subconjunto específico dessa faceta na ERIC não traz, não alcança e não
  reduz
- **THEN** `buscas gerar --base eric --gravar` reprova, nomeando a seleção e o termo e as duas
  saídas no arquivo de termos, e não grava nada da base

### Requirement: Autoteste prova a gestão dos termos
O autoteste SHALL provar: a leitura e a reprovação do esquema; a precedência termo, palavra e
regra, nos três idiomas; a sincronização com o quadro, com a preservação byte a byte; a forma
radical derivada; a reprovação da seleção defasada, da escolha por base inválida, da lista de
termos em arquivo da base e da equivalência inválida.

#### Scenario: Conferência desligada
- **WHEN** o autoteste desliga a conferência do id de subconjunto na tabela do termo
- **THEN** o caso do subconjunto não declarado passa, e o autoteste prova que, com a
  conferência, a leitura reprova

### Requirement: Uso do termo nas bases no arquivo de termos
Além dos campos de "Arquivo de termos", a tabela `[[termos]]` SHALL admitir `reducao`, tabela
de base para motivo (o termo fica fora das strings da base), e `subconjuntos`, tabela de base
para a lista dos ids de subconjunto da base que trazem o termo. A base SHALL ser a sigla da
tabela de bases do protocolo, e o id SHALL estar declarado em `[[subconjuntos]]` da base, para
a faceta do termo. Sigla desconhecida, id não declarado, faceta diferente da do subconjunto ou
motivo vazio MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela, a base e o campo.

#### Scenario: Termo reduzido numa base
- **WHEN** a tabela de `teacher training` (faceta do domínio educacional, en) traz `reducao = { eric = "redução desta base" }`
- **THEN** as strings da ERIC não trazem o termo, e as das demais bases o trazem

#### Scenario: Subconjunto declarado no termo
- **WHEN** a tabela de `controlled vocabulary` (faceta dos artefatos de representação e organização do conhecimento, en) traz `subconjuntos` com a ERIC e o id do subconjunto específico dessa faceta
- **THEN** o subconjunto específico da faceta na ERIC traz o termo

#### Scenario: Subconjunto não declarado
- **WHEN** a tabela de um termo traz `subconjuntos` com a ERIC e um id de subconjunto que a ERIC não declara
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela, `eric` e o id

#### Scenario: Termo retirado do quadro
- **WHEN** o pesquisador retira do quadro um termo com `reducao` ou `subconjuntos`
- **THEN** `termos validar --gravar` retira a tabela do termo, com a escolha por base, e
  nenhuma lista de base continua citando o termo

### Requirement: Forma radical derivada
A forma radical de uma faceta numa base SHALL ser derivada: os termos da STR da faceta, nos
idiomas que a base declara para ela, que nenhum outro termo da STR alcança pelas classes de
derivação declaradas, menos os reduzidos na base. `[[radical]]` SHALL declarar só `id`,
`faceta`, `campo` e `rotulo`; `termos` em `[[radical]]` MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando o campo como desconhecido.

#### Scenario: Termo alcançado por outro
- **WHEN** a STR da faceta do domínio educacional traz `education` e `higher education`, e a ERIC declara truncamento que leva
  `education` a alcançar `higher education`
- **THEN** a forma radical da faceta do domínio educacional na ERIC traz `education` e não traz `higher education`

#### Scenario: Lista escrita à mão
- **WHEN** o `[[radical]]` da ERIC traz `termos`
- **THEN** a leitura da base reprova com PROTOCOLO_ILEGIVEL, nomeando `termos` como
  desconhecido

### Requirement: Seção de termos excluídos no controle terminológico
O controle terminológico SHALL admitir a seção única `[excluidos]`, fora de `[[quadros]]`,
com uma lista por idioma do quadro (`pt`, `en`, `es`). A seção é opcional, e cada lista
também. O termo excluído SHALL seguir a forma dos demais termos do quadro: sem flexão, em
caixa baixa e uma única vez por idioma. Idioma fora dos do quadro, chave desconhecida, termo
repetido no mesmo idioma ou termo que também conste de uma linha de qualquer faceta no mesmo
idioma MUST reprovar a leitura com PROTOCOLO_ILEGIVEL, nomeando a seção, o idioma e o termo.
O esquema SHALL constar de `projeto mostrar --gramatica`.

#### Scenario: Seção ausente
- **WHEN** o controle terminológico não traz `[excluidos]`
- **THEN** a leitura aceita o arquivo, e não há termo excluído

#### Scenario: Termo excluído e incluído ao mesmo tempo
- **WHEN** `[excluidos]` traz `ontology` em `en`, e `ontology` está nos descritores do quadro da faceta dos artefatos de representação e organização do conhecimento em `en`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando `[excluidos]`, `en`, `ontology`
  e a faceta em que o termo também consta

#### Scenario: Idioma fora do quadro
- **WHEN** `[excluidos]` traz a lista `fr`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando `[excluidos]` e `fr`

### Requirement: Termo excluído no arquivo de termos
O arquivo de termos SHALL ter uma tabela `[[termos]]` por termo excluído, identificada por
`faceta = "excluidos"`, `idioma` e `termo`, e sincronizada com a seção `[excluidos]` como as
dos demais termos. Nessa tabela, SHALL valer só os campos de contagem (`contagem`, `formas` e
`origem`) e `nota_escopo`. Campo da consulta, `termo_adotado`, `aceite_ReT`,
`recusa_padronizacao` ou `equivale` MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela e
o campo.

#### Scenario: Termo excluído acrescentado
- **WHEN** o pesquisador inclui `child rearing` em `[excluidos]`, em `en`
- **THEN** `termos validar --gravar` cria a tabela com `faceta = "excluidos"`, `idioma` e
  `termo`, sem campo de consulta, e `protocolo validar --termos` reprova antes da gravação,
  nomeando a tabela que falta

#### Scenario: Plural irregular do termo excluído
- **WHEN** a tabela de `child` em `[excluidos]` (en) declara `contagem = "irregular"`,
  `formas = ["children"]` e `origem`
- **THEN** a leitura aceita a tabela, e a flexão do termo produz `children`

#### Scenario: Consulta em termo excluído
- **WHEN** a tabela de um termo excluído traz `termo_recomendado`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela e `termo_recomendado`
