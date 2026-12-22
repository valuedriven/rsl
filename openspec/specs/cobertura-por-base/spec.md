# cobertura-por-base Specification

## Purpose

Conferir a string de busca de cada procedimento de busca contra o vocabulário vigente do protocolo,
de modo que termo retirado não volte e termo vigente não falte sem redução declarada.

## Requirements

### Requirement: Termo da base deriva da STR
Todo termo da string de uma base SHALL corresponder, em flexão ou pela derivação declarada, a
um termo da STR da mesma faceta, ou ser termo do quadro dessa faceta subsumido por um termo
da STR, na regra de `geracao-das-strings`. Termo que só exista no quadro sem estar subsumido,
ou que não exista em lugar nenhum, MUST reprovar. O subsumido aceito SHALL ser relatado por
base, sem reprovar.

#### Scenario: Termo retirado devolvido à base
- **WHEN** o procedimento de busca usa, mesmo em flexão, um termo que está no quadro, não está na STR e não
  é subsumido por termo da STR
- **THEN** a conferência daquela base reprova, dizendo que o termo não está na string do
  protocolo

#### Scenario: Termo inventado
- **WHEN** o procedimento de busca usa um termo que não deriva de nenhum termo do protocolo
- **THEN** a conferência daquela base reprova, nomeando o termo

#### Scenario: Subsumido em campo próprio
- **WHEN** o procedimento de busca da ERIC usa `"ontology engineering"` no resumo, no
  subconjunto `b` da STR da faceta dos artefatos de representação e organização do
  conhecimento, e a STR dessa faceta tem `ontology` e não tem `ontology engineering`, que está
  no quadro dessa faceta
- **THEN** a conferência da ERIC não reprova por esse termo, e o relata como subsumido por
  `ontology`

### Requirement: Composição da base segue o protocolo
As facetas de cada expressão no procedimento de busca SHALL ser as que a composição lida do protocolo
determina, e a expressão executada pela base SHALL ser a geral que o protocolo declara.

#### Scenario: Base executa outra expressão
- **WHEN** o procedimento de busca executa uma expressão diferente da geral declarada no protocolo
- **THEN** a conferência daquela base reprova, nomeando as duas

### Requirement: Reprovação é por base
Defeito na forma de uma base MUST reprovar apenas a conferência daquela base.

#### Scenario: Um procedimento de busca divergente
- **WHEN** só o procedimento de busca da BRAPCI diverge do protocolo
- **THEN** só a conferência da BRAPCI reprova

### Requirement: Autoteste prova a reprovação por base
O autoteste SHALL injetar, um de cada vez, um defeito no procedimento de busca de uma única base — termo que
só consta do quadro, referência a conjunto `#n` no bloco executado e termo defasado em
relação à seção 3 —, exigindo que a conferência dessa base reprove e que a das demais não
reprove.

#### Scenario: Defeito só na BRAPCI
- **WHEN** o autoteste devolve ao procedimento de busca da BRAPCI um termo que só consta do quadro
- **THEN** a conferência da BRAPCI reprova e as das demais bases passam; outro resultado
  faz o autoteste falhar

#### Scenario: Conjunto devolvido ao bloco
- **WHEN** o autoteste troca o bloco da geral de uma base por um bloco que referencia `#n`
- **THEN** a conferência daquela base reprova e as das demais passam

#### Scenario: Bloco defasado em uma base
- **WHEN** o autoteste troca um termo do bloco executado de uma base por termo fora das
  facetas declaradas
- **THEN** a conferência daquela base reprova e as das demais passam

### Requirement: Forma de execução declarada no procedimento de busca
A fonte do procedimento de cada base SHALL declarar a forma de execução em `[execucao]
forma`, com o valor `unica`, `particionada` ou `curada`. O campo ausente ou com outro valor
MUST reprovar a conferência daquela base, nomeando a fonte, e nenhum valor padrão é
presumido. O procedimento gerado SHALL trazer a linha `- Execução: <forma>` uma única vez.

#### Scenario: Procedimento de busca sem declaração
- **WHEN** `[execucao]` da fonte da ERIC não tem `forma`
- **THEN** a conferência da ERIC reprova, nomeando a fonte, e as demais bases não são
  afetadas

#### Scenario: Valor fora do domínio
- **WHEN** a fonte declara `forma = "dividida"`
- **THEN** a conferência daquela base reprova, nomeando o valor e os admitidos

### Requirement: Faceta da forma curada identificada pelo código
Na forma curada do procedimento de busca, a faceta de cada consulta SHALL ser identificada pelo código
`FCTn`. Símbolo gráfico (emoji, cor) MUST NOT identificar faceta.

#### Scenario: Consulta marcada só por emoji
- **WHEN** a célula de facetas de uma consulta curada traz `🟦` sem o código `FCTn`
- **THEN** a consulta é lida sem faceta atribuída

### Requirement: Expressão executada é bloco literal
Os blocos das expressões que se executam — a geral e as complementares com execução direta — SHALL
ser submetidos como estão. Nenhum desses blocos SHALL referenciar conjunto de busca `#n`;
referência MUST reprovar a conferência daquela base, nomeando base e expressão.

#### Scenario: Bloco composto por conjuntos
- **WHEN** o bloco da geral da WoS é `#5 AND (#3 OR #4) AND PY=(2017-2026)`
- **THEN** a conferência da WoS reprova, nomeando a geral e a referência a conjunto, e as
  demais bases não são afetadas

#### Scenario: Bloco literal
- **WHEN** todos os blocos das expressões que se executam se submetem
  como estão, sem `#n`
- **THEN** essa dimensão não reprova nenhuma base

#### Scenario: Expressão derivada sem bloco
- **WHEN** uma complementar derivada localmente não tem bloco no procedimento de busca
- **THEN** a ausência não reprova, porque a expressão não se executa

### Requirement: Expressão derivada não leva bloco
Expressão derivada que não se executa MUST NOT ter bloco na forma padrão; bloco presente
MUST reprovar a conferência daquela base, nomeando a expressão derivada. A forma longa
declarada é representação não executada e não entra nessa conferência.

#### Scenario: Bloco em expressão derivada
- **WHEN** uma complementar derivada localmente traz um bloco cercado na forma padrão
- **THEN** a conferência daquela base reprova, nomeando a expressão derivada, e as demais
  não são afetadas

### Requirement: Termos do bloco conferem com as facetas declaradas
O conjunto de termos de cada bloco de expressão que se executa SHALL ser o das
strings das facetas que a expressão declara. Operador, campo e valor de filtro MUST NOT
contar como termo. Termo ausente ou termo estranho MUST reprovar a conferência daquela
base, nomeando expressão e termo.

#### Scenario: Bloco defasado por emenda na seção 3
- **WHEN** um termo da STR da faceta das práticas do processo de ensino-aprendizagem é alterado e o bloco da geral mantém o termo anterior
- **THEN** a conferência daquela base reprova, nomeando o termo ausente e o termo que
  deixou de ser vigente

#### Scenario: Termo estranho no bloco
- **WHEN** um bloco traz termo que não consta de nenhuma faceta declarada nem de filtro
- **THEN** a conferência daquela base reprova, nomeando o termo

#### Scenario: Valor de filtro não é termo
- **WHEN** o bloco traz `DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")`
- **THEN** os valores do filtro não contam como termos estranhos

#### Scenario: Operador de proximidade não é termo
- **WHEN** o bloco traz `NEAR/5` ou `W/5` entre grupos de termos
- **THEN** o operador não conta como termo estranho

### Requirement: Verificação por medição remete a execução registrada
Toda citação de execução ou de sondagem na fonte do procedimento SHALL ter a forma `BDn/<id>`
(no texto, `(BDn/<id>)`), com o `BDn` da própria base. Isso vale para o texto dos campos de
`[prosa]` e dos demais campos. Também SHALL estar nessa forma toda menção ao `execucoes.toml`
da pasta da base.

A citação cujo `id` não tem a forma de resultado de sondagem que a gramática declara é
citação de execução, e SHALL resolver só nas `[[execucoes]]` do `execucoes.toml` da base
(`[execucao] buscas`); ela MUST NOT ser procurada no bloco de resultados das sondagens. A
citação de sondagem resolve no `sondagens.toml` da base (`sondagens-por-base` e "Citação de
sondagem resolve no arquivo de sondagens").

A conferência dos arquivos alimentados MUST reprovar, só naquela base, nomeando o arquivo, o
campo ou a linha e a referência, nestes casos:
- falta o identificador;
- o `BDn` é de outra base;
- o `id` de execução não existe nas `[[execucoes]]` do `execucoes.toml` da base.

#### Scenario: Citação sem identificador de execução
- **WHEN** `[prosa] notas_sintaxe` da WoS diz "medido em (BDn)", sem o `id`
- **THEN** `buscas validar` reprova a WoS, nomeando o arquivo, o campo e a falta do
  identificador, e as demais bases não são afetadas

#### Scenario: Citação em prosa
- **WHEN** `[prosa] notas_execucao` da Scopus diz "medido, ver o `execucoes.toml` da base"
- **THEN** `buscas validar` reprova a Scopus pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Base trocada na citação
- **WHEN** a prosa da ERIC cita uma execução de outra base na forma `BDn/EXn-near`
- **THEN** `buscas validar` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BDn/sndn-2026-12-02`, na forma de resultado de sondagem
- **THEN** esta exigência não a procura no registro das execuções: a citação resolve no
  `sondagens.toml` da WoS, e a falta ou a presença dela no registro das execuções não muda o
  resultado

#### Scenario: Execução citada inexistente
- **WHEN** a prosa da Scopus cita `BDn/EXn-w5` e o registro das execuções não tem esse
  `id` nessa base
- **THEN** `buscas validar` reprova a Scopus, nomeando a referência ausente

#### Scenario: Execução citada só no arquivo de sondagens
- **WHEN** a prosa da Scopus cita `BDn/EXn-w5`, o bloco de resultados da Scopus tem um
  resultado com esse `id` e o registro das execuções não
- **THEN** `buscas validar` reprova a Scopus: a citação de execução não resolve no bloco de
  sondagens

#### Scenario: Registro ausente
- **WHEN** a prosa cita uma execução e o `execucoes.toml` da base não existe
- **THEN** `buscas validar` reprova aquela base pela citação sem lastro

#### Scenario: Elemento não verificado
- **WHEN** o elemento tem situação `nao_verificado` e nenhuma prosa cita o registro
- **THEN** essa dimensão não reprova

#### Scenario: Citação válida
- **WHEN** a prosa da WoS cita `BDn/EXn-near` e o `execucoes.toml` da base
  tem esse `id` em `[[execucoes]]`
- **THEN** essa dimensão não reprova

### Requirement: Autoteste prova a reprovação da verificação sem lastro
O autoteste SHALL injetar, numa cópia, citação de medição sem identificador e citação de
execução inexistente no procedimento de busca de uma única base, e exigir que só aquela base reprove. Sem
o registro das execuções, esses casos SHALL constar como não executados, com o motivo.

#### Scenario: Defeito injetado numa base
- **WHEN** o autoteste injeta `(BDn)` sem identificador no procedimento de busca da WoS, com registro
  presente
- **THEN** a conferência da WoS reprova e as das demais bases não reprovam

#### Scenario: Registro ausente no autoteste
- **WHEN** o autoteste roda sem `execucoes.toml` nas pastas das bases
- **THEN** os casos desta exigência constam como não executados e não contam como
  resultado esperado

### Requirement: Critérios do procedimento de busca conferem com o protocolo
O conjunto dos IDs de `[[criterios]]` da fonte de cada base SHALL ser igual ao conjunto de
IDs da tabela de critérios do protocolo. Um ID que não existe no protocolo, ou um critério
do protocolo ausente da fonte, MUST reprovar só a conferência daquela base, nomeando a fonte
e o ID.

#### Scenario: Procedimento de busca cita critério inexistente
- **WHEN** o protocolo é renumerado e a fonte de uma base ainda cita o ID antigo
- **THEN** a conferência daquela base reprova, nomeando o ID citado como ausente do
  protocolo e o vigente como ausente da fonte; as demais bases, já corrigidas, não reprovam

#### Scenario: Critério agrupado numa linha
- **WHEN** uma linha de `[[criterios]]` tem `ids` com dois critérios
- **THEN** os dois IDs contam como citados

#### Scenario: Procedimentos de busca em dia
- **WHEN** as quatro fontes citam exatamente os IDs do protocolo
- **THEN** essa dimensão não reprova nenhuma base

### Requirement: Autoteste prova a reprovação do critério defasado

O autoteste SHALL injetar, numa cópia, um ID de critério inexistente no procedimento de busca de uma única
base e exigir que só aquela base reprove.

#### Scenario: Defeito injetado numa base

- **WHEN** o autoteste troca um ID existente por outro inexistente no procedimento de busca da Scopus
- **THEN** a conferência da Scopus reprova e as das demais bases não reprovam

### Requirement: Plural declarado por base
`[cobertura] plural` da fonte de cada base SHALL ter uma destas formas:
- um valor único, `explícito` ou `pela lematização`, que vale para todos os idiomas da base;
- uma tabela por idioma, como `{ en = "pela lematização", pt = "explícito", es = "explícito" }`,
  cobrindo todos os idiomas que `[cobertura] idiomas` usa.

Os casos abaixo MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a fonte e o campo:
- o campo ausente;
- o valor fora do domínio;
- o idioma sem valor.

#### Scenario: Linha ausente
- **WHEN** `[cobertura]` da fonte da Scopus não tem `plural`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a fonte e o campo

#### Scenario: Valor fora do domínio
- **WHEN** `plural = "omitido"` na fonte da WoS
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, citando os dois valores admitidos

#### Scenario: Valor por idioma
- **WHEN** a fonte da WoS declara `plural = { en = "pela lematização", pt = "explícito", es = "explícito" }`
- **THEN** a flexão acrescenta plural só aos termos pt e es, e o en exige a lematização
  medida para en

#### Scenario: Idioma sem valor
- **WHEN** a base usa pt, en e es, e `plural` traz só en e pt
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando `es`

### Requirement: Plural pela lematização exige lematização medida
Para cada idioma com `pela lematização`, a fonte SHALL ter um elemento de `[[sintaxe]]` de
`categoria = "lematizacao"` com `situacao = "medicao"` e `citacao` de execução ou sondagem
registrada daquela base. O elemento com `idioma` vale para esse idioma; o elemento sem
`idioma` vale para todos. A conferência MUST reprovar só aquela base quando, para o idioma,
não há elemento medido com citação.

#### Scenario: Lematização não verificada
- **WHEN** a fonte da ERIC declara `plural = "pela lematização"` e o único elemento de
  `lematizacao` é `nao_verificado`
- **THEN** `buscas validar` reprova a ERIC, nomeando a declaração e o elemento sem
  medição; as demais bases não são afetadas

#### Scenario: Lematização medida
- **WHEN** a fonte declara `plural = "pela lematização"` e o elemento de `lematizacao`, sem
  `idioma`, é `medicao` com `citacao = "BDn/EXn-plural"`
- **THEN** essa dimensão não reprova em `buscas validar`, porque a medição vale para
  todos os idiomas, e a existência de `BDn/EXn-plural` é conferida por `buscas validar`

#### Scenario: Lematização medida num idioma só
- **WHEN** a fonte da WoS declara en `pela lematização`, e o elemento de `lematizacao` com
  `idioma = "en"` é `medicao` com `citacao = "BDn/sndn-2026-12-02"`
- **THEN** essa dimensão não reprova em `buscas validar`, e a existência da citação é
  conferida por `buscas validar`

#### Scenario: Plural explícito
- **WHEN** a fonte declara `plural = "explícito"`
- **THEN** a situação dos elementos de `lematizacao` não reprova

### Requirement: Termo só no singular reprova
Em idioma com plural explícito, a conferência MUST reprovar, por base, o termo da STR
presente nos blocos da base numa só forma de número. A reprovação nomeia a faceta, o termo e
o idioma, e não vale quando:
- o termo é `nao_contavel` no arquivo de exceções (`flexao-dos-termos`);
- o termo tem forma `vetada` no arquivo de exceções;
- um truncamento declarado na fonte alcança o termo.

A regra vale também para a forma curada e para os subconjuntos, que são as partes da fonte
onde se escrevem termos à mão.

#### Scenario: Plural esquecido
- **WHEN** a ERIC declara plural explícito em en, e o subconjunto `b` da STR da faceta dos
  artefatos de representação e organização do conhecimento na fonte traz `metadata schema`
  sem `metadata schemas` e sem exceção
- **THEN** `buscas validar` reprova a ERIC, nomeando `metadata schema`, a faceta dos artefatos
  de representação e organização do conhecimento e en; as demais bases passam

#### Scenario: Plural esquecido na forma curada
- **WHEN** uma consulta de `[[curadas]]` da fonte traz `"teaching strategy"` sem `"teaching
  strategies"` e sem exceção, e a base declara plural explícito em en
- **THEN** `buscas validar` reprova a base, nomeando `teaching strategy`, a faceta das
  práticas do processo de ensino-aprendizagem e en;
  as demais bases passam

#### Scenario: Não contável
- **WHEN** o bloco traz `"education"` só no singular e o arquivo de exceções declara
  `education`, en, `nao_contavel`
- **THEN** essa dimensão não reprova

### Requirement: Autoteste prova a reprovação do plural sem lastro
O autoteste SHALL injetar, na cópia do procedimento de busca de uma só base, a declaração `plural: pela
lematização` com a linha "Lematização" não verificada, e exigir que só aquela base reprove;
e SHALL retirar a linha `plural` e exigir PROTOCOLO_ILEGIVEL.

#### Scenario: Defeito injetado numa base
- **WHEN** o autoteste injeta `plural: pela lematização` no procedimento de busca da WoS, com a lematização
  não verificada
- **THEN** a conferência da WoS reprova, as demais não reprovam, e o autoteste falha se
  isso não ocorrer

### Requirement: Teto de caracteres declarado por base
`[cobertura]` da fonte de cada base SHALL ter `teto`, com um número inteiro positivo de
caracteres ou `"nenhum"`. O campo ausente, ou com outro valor, MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando a fonte e o campo.

#### Scenario: Linha ausente
- **WHEN** `[cobertura]` da fonte da WoS não tem `teto`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a fonte e o campo

#### Scenario: Valor ilegível
- **WHEN** `teto = "curto"`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o domínio do teto

### Requirement: Consulta acima do teto reprova a base
Com teto numérico, a conferência SHALL medir o comprimento, em caracteres, de cada consulta
executável da base e MUST reprovar só aquela base quando alguma passar do teto, nomeando a
expressão, a consulta, o comprimento e o teto. Consulta executável é cada bloco das
expressões da seção 4, salvo a forma longa e o bloco rotulado como não executado, e cada
consulta da forma curada. Com `nenhum`, a conferência SHALL relatar, sem reprovar, a maior
consulta executável da base, nomeando a expressão e o comprimento; o rótulo da consulta SHALL
aparecer só quando difere do número da expressão.

#### Scenario: Consulta acima do teto
- **WHEN** o procedimento de busca da ERIC declara `teto de caracteres | 1400` e a consulta 4a2 tem 1.450
  caracteres
- **THEN** `buscas validar` reprova a ERIC, nomeando a geral, a consulta `<n>a2`, 1450 e 1400; as demais
  bases não são afetadas

#### Scenario: Consulta no limite
- **WHEN** a maior consulta da base tem exatamente o comprimento do teto declarado
- **THEN** essa dimensão não reprova

#### Scenario: Sem teto
- **WHEN** o procedimento de busca da Scopus declara `teto de caracteres | nenhum`
- **THEN** `buscas validar` relata a maior consulta da Scopus com o comprimento, e o código não
  muda por esse relato

#### Scenario: Rótulo igual ao número da expressão
- **WHEN** a maior consulta da WoS é o bloco da geral, de rótulo igual ao número dela
- **THEN** o relato nomeia a geral e o comprimento, e não traz o rótulo

### Requirement: Estratégia de proximidade não é forma executável
O campo `[prosa] estrategia_de_proximidade` da fonte SHALL ser texto de discussão. Bloco
cercado nele não entra no derivado da base, não se executa e não se confere. O campo não
é exigido. O gerador o escreve na subseção `### Estratégia de proximidade` da seção 4.

#### Scenario: Bloco cercado na estratégia de proximidade
- **WHEN** a fonte da WoS ganha `[prosa] estrategia_de_proximidade` com um bloco cercado
- **THEN** o derivado da WoS é igual ao de antes, e o procedimento ganha só a subseção

### Requirement: Autoteste prova o teto e a estratégia de proximidade
O autoteste SHALL:
- declarar, na cópia do procedimento de busca de uma só base, um teto uma unidade abaixo da maior consulta
  e exigir que só aquela base reprove;
- declarar o teto igual à maior consulta, com separador de milhar, e exigir que passe;
- retirar a linha `teto de caracteres` e exigir PROTOCOLO_ILEGIVEL;
- deformar o valor do teto e exigir PROTOCOLO_ILEGIVEL;
- inserir a subseção de estratégia de proximidade com bloco cercado e exigir o derivado
  inalterado.

#### Scenario: Conferência desligada
- **WHEN** a conferência do comprimento contra o teto é desligada
- **THEN** o caso do teto abaixo da maior consulta falha

### Requirement: Conferências leem a fonte
As conferências desta capacidade SHALL ler a estrutura derivada dos arquivos da fonte da
base (`fonte-do-procedimento`), com a situação e o estado calculados
(`estado-calculado-da-sintaxe`), e não o markdown gerado, que se confere só por igualdade
(`geracao-dos-procedimentos`). O campo e o filtro de cada bloco SHALL vir de `[composicao]`
e de `[[criterios]]`, e MUST NOT ser reconhecidos pelo texto do bloco.

#### Scenario: Correspondência com a fonte
- **WHEN** a conferência examina o que antes lia nas seções 1, 2 e 3, nos blocos e na forma
  curada
- **THEN** lê, respectivamente, `[[sintaxe]]` do `adaptador.toml`, `[[criterios]]`,
  `[cobertura]` do `estrategia.toml` e `reducao` do arquivo de termos (`[protocolo] termos`), os blocos compostos pelo gerador e
  `[[curadas]]`

#### Scenario: Campo declarado, não inferido
- **WHEN** o `estrategia.toml` da ERIC declara a faceta dos artefatos de representação e
  organização do conhecimento no campo `title`
- **THEN** a conferência trata essa faceta da ERIC como campo `title`, sem ler o prefixo do
  bloco

#### Scenario: Invariante protege contra gerador errado
- **WHEN** o autoteste faz o compositor omitir um termo da STR da faceta das práticas do processo de ensino-aprendizagem no bloco da geral de uma base
- **THEN** a conferência "Termos do bloco conferem com as facetas declaradas" reprova só
  aquela base

### Requirement: Citação de sondagem resolve no arquivo de sondagens
A citação `BDn/<id>` cujo `id` tem a forma de resultado de sondagem da gramática SHALL
resolver só no bloco de resultados do `sondagens.toml` da base, e MUST NOT depender do
registro das execuções. Toda menção a resultado de sondagem na prosa da fonte SHALL trazer a
citação. A conferência MUST reprovar só aquela base, nomeando a referência, nos casos dos
cenários.

#### Scenario: Citação em prosa
- **WHEN** `[prosa] notas_sintaxe` da BRAPCI diz "apurada por medição, com as sondagens no
  `sondagens.toml`"
- **THEN** `buscas validar` reprova a BRAPCI pela falta do identificador, e as demais bases
  não são afetadas

#### Scenario: Citação de sondagem registrada
- **WHEN** a prosa da WoS cita `BDn/sndn-2026-12-02` e o bloco de resultados da WoS tem esse
  `id`
- **THEN** essa dimensão não reprova, ainda que o registro das execuções não exista

#### Scenario: Sondagem citada inexistente
- **WHEN** a prosa da Scopus cita `BDn/sndn-2026-11-25` e o bloco de resultados da Scopus não
  tem esse `id`
- **THEN** `buscas validar` reprova a Scopus, nomeando a referência e o `sondagens.toml`

#### Scenario: Sondagem citada só no registro das execuções
- **WHEN** a prosa da Scopus cita `BDn/sndn-2026-11-25`, o registro das execuções tem uma
  entrada com esse `id` e o bloco de resultados da Scopus não
- **THEN** `buscas validar` reprova a Scopus: a citação de sondagem não resolve no registro
  das execuções

#### Scenario: Sondagem de outra base
- **WHEN** a prosa da ERIC cita uma citação de outra base na forma `BDn/sndn-2026-11-25`
- **THEN** `buscas validar` reprova a ERIC, nomeando a citação de outra base

#### Scenario: Arquivo de sondagens ausente
- **WHEN** a prosa cita `BDn/sndn-2026-11-26` e o `sondagens.toml` da ERIC não tem bloco de
  resultados
- **THEN** `buscas validar` reprova a ERIC pela citação sem lastro

#### Scenario: Registro das execuções ausente
- **WHEN** nenhuma base tem `execucoes.toml` e toda citação de sondagem da prosa resolve
  no bloco de resultados da base
- **THEN** nenhuma citação de sondagem reprova; a ausência do registro das execuções não
  reprova

### Requirement: Cobertura confere as classes de derivação
Para cada classe declarada em `[cobertura] derivacoes`, a conferência SHALL recalcular, a
partir da STR visual, as formas que a base deveria conter: `morfologia` (número e gênero),
`radical` (forma radical declarada), `singular` (forma singular) e `padrao` (variantes de
locução). Forma presente por classe não declarada MUST reprovar a base, nomeando a classe e
o termo. A conferência SHALL relatar a cobertura por classe, sem confundir cobertura com
recall.

Na forma textual, quando todas as facetas da base têm todos os termos e todas as classes
cobertos, sem termo descoberto, o relato SHALL ser uma linha só para a base, nomeando as
facetas e as classes. Quando alguma faceta não está completa, o relato SHALL ser por faceta.
O texto do relato MUST omitir as contagens iguais a zero. Com `--json`, o relato SHALL
continuar por faceta, também quando a base está completa.

#### Scenario: Variante de padrão presente
- **WHEN** a base declara `padrao` e o bloco traz `prática de ensino` para `prática educacional`
- **THEN** a conferência não reprova por essa variante e a relata como cobertura da classe
  `padrao`

#### Scenario: Variante de padrão não declarada
- **WHEN** a base não declara `padrao` e o bloco traz `educational practice` para
  `prática educacional`
- **THEN** a conferência reprova a base, nomeando a classe `padrao` e o termo

#### Scenario: Singular declarado
- **WHEN** a base declara `singular` e o bloco traz `prática educacional` para
  `práticas educacionais`
- **THEN** a conferência não reprova por essa forma

#### Scenario: Cobertura por classe
- **WHEN** a conferência termina e alguma faceta da base não está completa
- **THEN** o relato mostra, por faceta e classe, quantos termos da STR visual estão no bloco,
  quantos foram alcançados e quantos ficaram fora, sem as contagens iguais a zero

#### Scenario: Cobertura completa
- **WHEN** as quatro facetas da WoS têm todos os termos e todas as classes cobertos
- **THEN** a forma textual traz uma só linha de cobertura para a WoS, que nomeia as quatro
  facetas e as classes, e o `--json` traz quatro relatos de cobertura da WoS

### Requirement: Vocabulário da cobertura é a string do protocolo
O termo vigente de uma faceta SHALL ser o que consta da STR correspondente no protocolo, sem
as formas de plural que a geração da STR acrescenta, filtrado pelos idiomas que o
procedimento de busca declara. O controle terminológico MUST servir apenas para classificar
o termo por idioma e para separar o termo do quadro da forma de plural gerada, e nenhuma
lista de retirados SHALL ser mantida no código ou no procedimento de busca. Nenhum filtro
por linha do QT SHALL ser aplicado.

#### Scenario: Termo vigente ausente da base
- **WHEN** um termo da STR, nos idiomas declarados, falta na string da base e não
  consta da redução declarada nem é alcançado por derivação declarada
- **THEN** a conferência daquela base reprova, nomeando faceta e termo

#### Scenario: Termo do quadro fora da STR
- **WHEN** um termo consta do quadro mas não da STR
- **THEN** ele não é esperado na string da base e a ausência não reprova

#### Scenario: Campo fora do conjunto na cobertura
- **WHEN** a `[cobertura]` de uma fonte de procedimento declara campo fora do conjunto
- **THEN** a leitura da fonte reprova o campo como desconhecido, nomeando a base e o campo

#### Scenario: Plural da STR em base que lematiza
- **WHEN** a STR da faceta do domínio educacional traz `"trilhas de aprendizagem"`, e a base declara plural pela lematização
  em pt, com lematização medida, e não traz essa forma
- **THEN** a conferência daquela base não reprova pela ausência de `trilhas de aprendizagem`
