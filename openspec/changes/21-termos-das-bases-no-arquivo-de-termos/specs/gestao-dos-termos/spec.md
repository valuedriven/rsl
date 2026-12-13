## ADDED Requirements

### Requirement: Uso do termo nas bases no arquivo de termos
Além dos campos de "Arquivo de termos", a tabela `[[termos]]` SHALL admitir `reducao`, tabela
de base para motivo (o termo fica fora das strings da base), e `subconjuntos`, tabela de base
para a lista dos ids de subconjunto da base que trazem o termo. A base SHALL ser a sigla da
tabela de bases do protocolo, e o id SHALL estar declarado em `[[subconjuntos]]` da base, para
a faceta do termo. Sigla desconhecida, id não declarado, faceta diferente da do subconjunto ou
motivo vazio MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela, a base e o campo.

#### Scenario: Termo reduzido numa base
- **WHEN** a tabela de `teacher training` (FCT2, en) traz `reducao = { eric = "redução desta base" }`
- **THEN** as strings da ERIC não trazem o termo, e as das demais bases o trazem

#### Scenario: Subconjunto declarado no termo
- **WHEN** a tabela de `controlled vocabulary` (FCT1, en) traz `subconjuntos = { eric = ["STR1b"] }`
- **THEN** o subconjunto STR1b da ERIC traz o termo

#### Scenario: Subconjunto não declarado
- **WHEN** a tabela de um termo traz `subconjuntos = { eric = ["STR1c"] }`, e a ERIC não
  declara STR1c
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela, `eric` e `STR1c`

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
- **WHEN** a STR2 traz `education` e `higher education`, e a ERIC declara truncamento que leva
  `education` a alcançar `higher education`
- **THEN** a forma radical da FCT2 na ERIC traz `education` e não traz `higher education`

#### Scenario: Lista escrita à mão
- **WHEN** o `[[radical]]` da ERIC traz `termos`
- **THEN** a leitura da base reprova com PROTOCOLO_ILEGIVEL, nomeando `termos` como
  desconhecido

## MODIFIED Requirements

### Requirement: Listas da estratégia citam termos do quadro
Os termos das strings de cada base (forma radical, subconjunto e forma curada) SHALL ser
termos do quadro da faceta, lidos do quadro e do arquivo de termos; nenhum arquivo da pasta
da base SHALL listar termo. `buscas gerar [--base <base>]` SHALL derivar a forma radical e
montar os subconjuntos a partir do arquivo de termos, nos idiomas que a base declara para a
faceta. A saída do ensaio SHALL listar cada termo que entra ou sai da forma radical ou de um
subconjunto em relação ao procedimento gravado, com base, faceta e lista, e sair com
REPROVADO quando há diferença.

#### Scenario: Termo novo entra na forma radical
- **WHEN** a STR2 ganhou `language instruction`, que nenhum termo dela alcança e que a ERIC
  não reduz
- **THEN** o ensaio mostra o acréscimo na forma radical da FCT2 da ERIC e reprova; o
  `--gravar` gera o procedimento com ele e lista o acréscimo

#### Scenario: Redução de termo do quadro fora da STR
- **WHEN** `pedagogical` tem `reducao` para a ERIC, está no quadro do CT2 e fora da STR2
- **THEN** a redução fica, e a leitura não reprova

#### Scenario: Redução de termo fora do quadro
- **WHEN** `massive open online course` sai do quadro, e a tabela dele trazia `reducao` para a
  ERIC
- **THEN** `termos validar --gravar` retira a tabela com a redução, e nenhum arquivo da ERIC
  precisa ser editado

#### Scenario: Idioma não declarado
- **WHEN** a Brapci declara só `pt` para a FCT2, e a STR2 traz `language instruction`
- **THEN** nada se acrescenta nem se reprova na Brapci por esse termo

### Requirement: Seleção escrita à mão cobre a STR
Termo da STR que um subconjunto ou uma forma curada da base não traz, não alcança pelas
classes de derivação declaradas e não reduz MUST reprovar a base, no ensaio e no `--gravar`,
nos idiomas declarados da faceta. A mensagem SHALL nomear base, faceta, seleção e termo, e
orientar as duas saídas, ambas na tabela do termo no arquivo de termos: incluir a base e a
seleção em `subconjuntos` ou declarar a base em `reducao`. As demais bases não reprovam por
isso.

#### Scenario: Seleção defasada
- **WHEN** a STR1 ganhou um termo que o subconjunto STR1b da ERIC não traz, não alcança e não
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

## REMOVED Requirements

### Requirement: Formas da base no adaptador
**Reason**: termo de string de base fora do controle terminológico deixa de ser admitido; o
controle de termos é um só, no quadro e no arquivo de termos.
**Migration**: a forma que a base precisa entra no quadro da faceta (decisão do pesquisador),
ou sai da base. `[[formas_da_base]]` no `adaptador.toml` reprova como tabela desconhecida.
