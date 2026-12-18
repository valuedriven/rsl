---
name: adaptar-base
description: "Adapta a busca a uma base (fluxo de busca, passos 1, 4 e 5): pasta da base, adaptador, estratégia, plural e flexão, geração e conferência do procedimento. Use ao montar ou emendar o procedimento de uma base."
---

# Adaptar a busca a cada base

Esta skill cobre três passos do fluxo de busca: o adaptador da base (passo 1), o ajuste dos
parâmetros depois das sondagens (passo 4) e a geração do procedimento (passo 5). As
sondagens (passos 2 e 3) são de `sondar-base`; a execução e a importação (passos 6 e 7), de
`executar-busca`; os indicadores (passo 8), de `avaliar-busca`.

O procedimento de busca é o **protocolo de busca de uma base**: diz como o vocabulário, as expressões e os
critérios do protocolo se executam **naquela** base e com que evidência se sabe que ela
aceita o que se submete. Não é cópia do protocolo com outra sintaxe, nem manual da base.

A string de uma base **não é a do protocolo com outro invólucro**. As bases divergem do
vocabulário canônico em conteúdo: uma acrescenta flexão morfológica, outra reduz a radicais,
outra deixa termos fora da string, declarados um a um, e executa por consultas curadas. Tratá-las como cópias produziria a
sintaxe de uma com o vocabulário suposto de outra.

A cadeia é **QT → núcleo → engine → adaptador → STR por base → procedimento**. O QT é a
fonte; o núcleo é o quadro nos idiomas do protocolo, menos os subsumidos (calculado num ponto
só, `geracao.nucleo`); o engine
deriva singular e variantes de padrão sem conhecer base; o adaptador escolhe as classes de
derivação e aplica as capacidades declaradas em `[adaptador]`; a STR por base é o que entra
no procedimento. A STR visual do protocolo é **saída paralela** do mesmo núcleo, relatada pela
seção das STRs de `termos validar` e detalhada por `expressoes gerar`: nenhuma base parte
dela. O engine e a STR visual não contêm campo, filtro nem sigla de base.

> **Duas fontes, com papéis distintos.** O **vocabulário** é do protocolo; a **forma** é da
> pasta da base. Mudar uma sem revisitar a outra é defeito que só aparece
> depois de a busca já ter sido executada.

## Fonte e procedimento: escreve-se a fonte, gera-se o procedimento

O procedimento de busca (`procedimento.md` da pasta da base (`[execucao] buscas`)) é **saída de geração** e
**nunca se edita**. Edita-se a **fonte** da base — os três arquivos TOML de esquema fechado
da pasta que `[execucao] buscas` aponta, um por natureza, cada tabela no seu:

- `adaptador.toml`, o que a base faz: `[[sintaxe]]`, `[[regras_de_montagem]]`, as
  **capacidades do adaptador** (`[adaptador]`) e `[prosa] notas_sintaxe`;
- `sondagens.toml`, o roteiro das sondagens (`[[sondagens]]`); o bloco de resultados, no fim,
  grava-o só `buscas sondar` (`sondar-base`);
- `estrategia.toml`, o que se decide fazer na base: critérios, declaração de cobertura,
  redução, composição, consultas de campo, subconjuntos, forma radical, curadas, execução,
  sementes, ressalvas e a `[prosa]` restante (`como_executar`, obrigatório; `variantes`,
  `estrategia_de_proximidade`, `notas_execucao`, `notas_sementes`).

Cada campo de `[prosa]` é string literal de várias linhas (`'''`) e entra em lugar fixo do
procedimento. A pasta é fechada: arquivo fora dos nomes fixos reprova a base.

Na fonte, a semente se cita pelo `doi` do arquivo de sementes — na tabela `[[sementes]]` e,
na prosa, pelo marcador `{semente:DOI}`, que a geração troca pelo `id` vigente. `id` na
tabela, `SEn` escrito por extenso na prosa e DOI fora do arquivo ou de semente sem a base em
`bases` reprovam a leitura. Renumerar o arquivo de sementes não toca a fonte.

O esquema, os domínios, os campos admitidos de `[prosa]` e o que reprova cada um estão em
`python3 -m rsl projeto mostrar --gramatica`; não se repetem aqui. Os blocos de termos (strings e expressões)
**não se escrevem**: o adaptador os compõe da string genérica do engine, com a flexão de número
(seção "Flexão de número por base") e a forma declarada na fonte. Cada capacidade de `[adaptador]`
aponta o `elemento` de `[[sintaxe]]` que a sustenta; o estado **não se escreve**: é calculado
da situação do elemento (`medido`, `documentado`, `nao_verificado` ou `inexistente`). O
adaptador aplica só o medido ou o documentado; a estratégia que usa capacidade sem lastro
reprova a base, nomeando a capacidade, o campo e a sondagem que a sustentaria, e capacidade
não declarada não se aplica.

O passo pressupõe as **fontes registradas no protocolo** (§Fontes de informação) e o
**conjunto-semente definido** (`definir-conjunto-semente`): o procedimento lê as bases do
protocolo e as sementes atribuídas a cada base. A ordem é sempre: STRs gravadas
(`termos validar --gravar`; o detalhe é de `expressoes gerar`) → fonte → `buscas gerar`
(ensaio, revisado) →
`buscas gerar --gravar` → `buscas validar`. Alterar as sementes depois de gerado o
procedimento exige regenerá-lo (`buscas gerar --gravar`). O procedimento editado à mão
reprova na conferência por igualdade; a correção é na fonte.

## O procedimento de busca é operacional

O procedimento de busca diz **como executar a busca naquela base, na forma vigente** — e nada além disso.
Quem o abre para executar não deve ter de separar a instrução do racional.

- **Só a decisão final.** Nada de histórico: sem datas de decisão, sem "vigente desde", sem
  "retirado em", sem forma anterior, sem retornos vencidos, sem numeração explicada por
  consulta removida. O histórico vai à mensagem do commit; o estado da execução, ao
  registro de execução.
- **Sem informação de exclusão.** Termo retirado por emenda **não se lista** na fonte: o
  vigente é a string (STR) do protocolo, e o termo que só consta do quadro terminológico não
  é esperado na base. Termo alcançado pela forma radical também não se lista. A redução
  só existe quando a **própria base** deixa fora da string um termo vigente: declara-se no
  termo, no arquivo de termos (`[protocolo] termos`), em `reducao = { <sigla> = "<motivo>" }`,
  motivo curto.
- **Sem justificativa.** Regra, disparo, forma e limiar — não o porquê. O racional de uma
  decisão está no protocolo ou no `git log`; o procedimento não o repete. Uma frase de contexto só
  entra quando sem ela a instrução seria executada errado.
- **Número em prosa não entra** em `[prosa]` se o gerador o calcula (quantos termos,
  quantas consultas, comprimento de cada consulta): a cópia defasa.

Esta skill cuida do **procedimento de busca inteiro**, pela fonte: o que registrar, em que
ordem montar e como conferir. O que vai em cada parte da fonte é de outras skills, uma por
passo, e se lê a que couber antes do passo correspondente: a sintaxe e as sondagens, de
`sondar-base`; os critérios por base, de `definir-criterios-de-elegibilidade`;
a lógica das expressões e o que a forma da base pode mudar, de `elaborar-expressoes-de-busca`;
o plural, da seção "Flexão de número por base", abaixo; as sementes, de `definir-conjunto-semente`; a execução e
a importação dos retornos, de `executar-busca`.

## Antes de começar: qual é a operação

| Operação | Disparo | O que muda no procedimento |
| --- | --- | --- |
| **Procedimento novo** | base nova nas fontes do protocolo | tudo; exige a base já registrada no protocolo; começa por `python3 -m rsl buscas iniciar <sigla>`, e a lista de marcas `PENDENTE` da fonte criada é a lista de trabalho |
| **Propagação de emenda** | mudou vocabulário, expressão, critério ou recorte no protocolo | as seções afetadas; mudança que altere a recuperação é emenda de busca |
| **Sintaxe nova** | documentação consultada ou sondagem registrada | `[[sintaxe]]` e o que dela depende |
| **Auditoria** | pedido de revisão ou divergência encontrada | nada, até o pesquisador decidir; relatar |

**Quando o procedimento divergir do protocolo**, identificar primeiro o que mudou:

- **vocabulário ou forma** → revisar o procedimento: termo novo entra na string ou na redução
  declarada, com motivo. Mudança que altere a recuperação exige nova execução e nova
  medição da recuperação das sementes: é emenda de busca;
- **só a declaração** → conferir; não há execução a repetir, mas há decisão a registrar.

No primeiro caso, registrar a emenda na mensagem do commit. Divergência fechada em silêncio volta na execução
seguinte.

**Base nova é decisão de escopo** — fontes de informação são do protocolo, e o pesquisador
decide. Sem a base registrada no protocolo (`BDn`, nome, justificativa), não há procedimento
a criar: apresentar a lacuna e pedir a decisão.

## Ler antes de escrever

Na ordem, e sempre a **versão corrente** — o procedimento pode ter sido editado pelo pesquisador
desde a última leitura, e essa edição é o ponto de partida:

1. `README.md` — mapa, nomes de arquivo e precedência; `[guia] fluxo` — comandos;
   `python3 -m rsl projeto mostrar --configuracao` — limiares em uso e a origem de cada um.
2. O protocolo de estratégia: questão, facetas e âncoras, controle terminológico por linha e
   idioma, strings, expressões (a executada e a expressão de controle, identificadas pela composição) e as
   suas notas, critérios de elegibilidade e fontes; o conjunto-semente vem do arquivo de
   sementes (`[protocolo] sementes`). **É a fonte do vocabulário**; nada dele se reescreve
   de memória.
3. O protocolo de informações gerais: recorte e objeto, para os critérios de domínio.
4. O `git log`: decisões já tomadas sobre esta base — reduções, variantes adotadas, defeitos
   que já ocorreram.
5. Os resultados registrados das sondagens da base, no bloco de resultados do
   `sondagens.toml`, e o registro das execuções dela: estado da interface, retornos.
6. A fonte atual da base, se existir, e **a de outra base** como referência de estrutura —
   sem lhe copiar a sintaxe. O procedimento gerado mostra o resultado, não o que se edita.

## Parte 1 — a sintaxe da base: `[[sintaxe]]` e `[[sondagens]]`

O que apurar, onde pesquisar, a situação de cada elemento com a evidência exigida e o roteiro
de sondagens: `sondar-base`.

**Depois das sondagens (passo 4).** Registrado o resultado, a situação dos elementos e o
estado das capacidades já estão calculados: não há o que copiar para a fonte. O ajuste é nos
parâmetros da estratégia (`[cobertura]`, `[composicao]`, `[execucao]`, `[adaptador]`) que o
resultado sustenta ou deixa sem lastro, pelas partes abaixo, e a geração do procedimento
segue. Resultado que contradiz a estratégia leva a decisão ao pesquisador.

## Parte 2 — levar cada critério de elegibilidade à base: `[[criterios]]`

Destinos, o *como* de cada um e as regras de aplicação por base:
`definir-criterios-de-elegibilidade`, seção 8.

**Recorte local.** Quando a base não oferece o intervalo na consulta nem na página — ou o filtro
dela não equivale ao do protocolo —, o critério de intervalo temporal declara
`destino = "local"`: a consulta e a página se executam sem filtro de data, e todo leitor das
exportações da base retira o registro fora do intervalo pelo ano exportado, antes da
derivação e das conferências. O destino vale só para o critério da dimensão
`[conferencia] dimensao_recorte`; em outro critério, a leitura da base reprova, nomeando-o. O
procedimento gerado apresenta o critério como aplicado localmente, e a §6 instrui a executar
sem filtro de data.

## Parte 3 — declaração de cobertura e composição

O vocabulário vem do protocolo; a forma da base decide o resto, e toda mudança se declara
na fonte, nunca na memória de quem executa. Os blocos se geram. O que a forma pode e não pode
mudar: `elaborar-expressoes-de-busca`, Parte 2.

**A declaração de cobertura** é `[cobertura]`: `idiomas` por faceta, `plural`, `teto` e
`derivacoes` (entram todos os termos da STR, que vem das três linhas do quadro — "Termo
livre", "Descritores correspondentes" e "Termos sinônimos ou relacionados"; não há corte por
linha) — e, só quando a base deixa fora da string um termo vigente (da STR do protocolo), a
redução, declarada no termo. Termo fora da STR e termo alcançado pela forma radical não
entram na redução.

**Escolha por base no arquivo de termos.** O que é decisão sobre um termo nesta base declara-se
na tabela `[[termos]]` dele, no arquivo de termos (`[protocolo] termos`): `reducao = { <sigla> =
"<motivo>" }` deixa o termo fora da string da base, e `subconjuntos = { <sigla> = ["<id>", ...] }`
põe o termo nos subconjuntos nomeados. A `estrategia.toml` declara só a estrutura
(`[[subconjuntos]]` com `id`, `faceta`, `campo`, `rotulo`; `[[radical]]` com `id`, `faceta`,
`campo`, `rotulo`), nunca os membros; o `id` do subconjunto é o da base, para a faceta do
termo. Não há forma da base: as strings respeitam o controle terminológico, e termo
que só uma base usa entra primeiro no quadro (`destacar-termos-da-questao`).

A **forma radical** não se escreve: deriva-se da STR da faceta, menos os termos que outro termo
alcança pela classe `radical` e os reduzidos na base. `buscas gerar` a calcula; o ensaio mostra
o resultado, e o `--gravar` regrava o procedimento, não a `estrategia.toml`.

**Parâmetros da geração.** É aqui, e não na skill nem no código, que a base difere das
outras. A base nova ou a sintaxe recém-medida muda o valor do parâmetro, nunca uma regra
escrita para uma base só.

- `plural` diz quem alcança o plural, com valor único ou por idioma: seção "Flexão de número
  por base".
- `teto` é o comprimento máximo de cada consulta: `elaborar-expressoes-de-busca`, Parte 2.
- `morfologia` reconhece flexão de número e gênero, não lematização.
- `singular` inclui a forma singular que o engine deriva mecanicamente; `padrao` inclui as
  variantes de locução (`N+ADJ`, `N+PREP+N`, `ADJ+N`) marcadas pelo engine. São classes
  opt-in: a base que não as declara não as recebe. O pesquisador não as escreve nem as
  aprova termo a termo; revisa a saída do ensaio.
- `radical` declara que um termo da string alcança os termos do protocolo que o **contêm**
  por inteiro e na mesma ordem: `ontology` alcança `domain ontology`, mas
  `"ontology engineering"` não alcança `ontological engineering`. É regra declarada, não
  equivalência, e vale só onde o comportamento medido da base a sustenta. A forma radical
  que substitui a STR de uma faceta é declarada em `[[radical]]` (estrutura); os termos dela
  são derivados.
- **Toda linha da redução tem motivo verdadeiro e curto** — "redução desta base" basta;
  motivo que ainda não é decisão se escreve com a palavra "pendente", que o relato de
  pendências lê. O argumento da redução vai à mensagem do commit.

**Capacidades do adaptador.** `[adaptador]`, no `adaptador.toml`, declara o que a base usa,
cada capacidade com o elemento que a sustenta: `campo`, `frase`, `truncamento`, `numero`,
`vocabulario_controlado`, `filtros`, `execucao`, `particao`, `stemming` e `negacao`. O estado é calculado
(`estado` declarado reprova) e aparece na §1 do procedimento; capacidade não declarada não se
aplica, e elemento inexistente reprova. Enquanto a capacidade não está medida nem
documentada, a estratégia não a usa — na ERIC, `vocabulario_controlado` fica sem lastro e
todos os termos continuam livres; a base bloqueada se desbloqueia registrando a sondagem que
sustenta a capacidade. Enquanto ela não tem resultado, a geração reprova e o procedimento não
se produz; o roteiro dela sai por `buscas sondar --base <sigla> --sondagem SDn` ou pela folha de sessão.

**Composição.** `[composicao]` declara as aspas (em todo termo ou só na locução), a
proximidade entre as âncoras e se a disjunção de grupos vai na mesma consulta ou em
consultas separadas; `[[composicao.facetas]]` dá, por faceta, o campo literal e se ele
envolve o grupo ou prefixa cada termo. Campo diferente por parte da faceta (título para a
STR inteira, resumo para um subconjunto específico) vai a `[[consultas_de_campo]]` e a
`[[subconjuntos]]`; o subconjunto só leva termos da STR da faceta, escolhidos no termo
(`subconjuntos`).

**Negação (`[composicao] negacao`).** A capacidade `negacao` vem do `[[sintaxe]]` de
categoria `negacao` do adaptador (situação oficial, medida por sondagem ou não verificada).
`[composicao] negacao` declara `{ operador, campo, forma }` (ou `"nenhum"`), com operador em
`AND NOT`, `NOT` ou o prefixo `-`, e campo e forma (`envolve` ou `prefixa`) como nas facetas.
Só é exigida quando há termo em `[excluidos]` (a `STRX`): o grupo de exclusão entra depois
das facetas e antes das cláusulas, composto como o de uma faceta com o campo, a forma e as
aspas declarados; com `-`, cada termo recebe o prefixo e o grupo entra por `AND`. Na partição
pelo teto de caracteres, a exclusão entra inteira em cada consulta e conta no teto. Com a `STRX` presente, `buscas gerar`
reprova, sem gravar, a base sem `[composicao] negacao` ou com a capacidade `negacao` não
documentada nem medida, nomeando a base e a ação de declarar e verificar a negação na fonte
oficial ou por sondagem. Sem `STRX`, a negação não é exigida e as consultas não mudam.

**Decisões metodológicas desta seção são do pesquisador**: deixar termos fora da string,
restringir idiomas, reduzir a radicais, mover parte da faceta para outro campo. O agente propõe com a
razão medida — teto de caracteres, teto de retorno, idioma de indexação — e o custo
esperado em recall, e pede a decisão.

## Parte 4 — expressões, forma de execução e variantes

- As **cinco expressões** mantêm a composição e a contenção do protocolo
  (`elaborar-expressoes-de-busca`). `[[execucao.expressoes]]` dá o título de cada uma e, só quando difere do papel lido do
  protocolo, o `estatuto` (executada, fidelidade, derivada, expressão de controle). Expressão derivada não
  leva bloco.
- **Forma de execução** (`[execucao] forma`): `unica`, `particionada` (o gerador parte pelo
  teto, com as mesmas âncoras em todas as partes) ou `curada`, com as consultas escritas à
  mão em `[[curadas]]`, cada uma com as facetas que compõe. A forma curada é a única parte em
  que termos se escrevem à mão (número de cada termo nela: seção "Flexão de número por base").
- **Regras de montagem** que a base impõe (grupo que exige condição externa, campo que não
  se mistura num grupo) vão a `[[regras_de_montagem]]`, com situação e sondagem.
- **Estratégia de proximidade**, quando a base tem operador de proximidade ou quando a
  expressão o usa: `[prosa] estrategia_de_proximidade`, que o gerador põe na seção 4 (as
  instruções de execução e as variantes vão à seção 6; as sondagens, à seção 7).
  É discussão, não forma executável: bloco cercado nele não entra no derivado, não se
  executa nem se confere. O que ele discute: `elaborar-expressoes-de-busca`, Parte 2.
- **Como executar** (`[prosa] como_executar`): passos numerados, do controle da sessão ao
  registro, com o comando do projeto para registrar a execução. Sem contagem de consultas:
  o gerador a mostra.
- **Variantes previstas** (`[[variantes]]` do `estrategia.toml`): cada uma com `classe`
  (contingência, revocação, precisão, medição), `degrau` da escada de ajuste do protocolo
  (só em revocação e precisão), `disparo` coerente com a classe, `nota_disparo` com o que o
  disparo é nesta base, e a `forma`, sem título — o título, a ordem pela escada, o texto do
  disparo e a regra da classe são gerados. Ajuste que nenhum degrau descreve não se força numa
  classe: é degrau novo na escada, por emenda (`registrar-decisao`). Quando a variante muda a
  forma de execução, a emenda muda `[execucao] forma` na fonte. Nenhuma variante se adota por
  reduzir o número; mede-se contra o conjunto-semente.
  Consulta removida sai da tabela sem nota; os identificadores das demais não mudam.

## Parte 5 — conjunto-semente e ressalvas

- **Conjunto-semente**: o que o procedimento traz das sementes e o que a fonte acrescenta,
  `definir-conjunto-semente`, seção 9.
- **Ressalvas** (`ressalvas`, uma por item): só o que muda a execução ou o relato — estatuto dos termos, o que foi
  verificado só em fonte secundária, o que a base não cobre e quem cobre —, um item curto
  cada.

## Flexão de número por base

O plural é recall. Um termo buscado só no singular, numa base que não lematiza, perde os
estudos que só usam o plural, e a perda não aparece em lugar nenhum: o retorno é menor e
parece correto. Esta seção decide como cada base alcança o plural e julga os termos que a
regra não resolve.

### Plural explícito ou lematização

Para cada base e **para cada idioma** em que a base é buscada, há duas formas de alcançar o
plural:

- **explícito:** a string traz as duas formas de número;
- **pela lematização:** a base casa singular e plural por conta própria.

A declaração é `[cobertura] plural` do `estrategia.toml` da pasta da base, com valor único ou
por idioma: `explícito` — o adaptador acrescenta a forma de número por regra e pela contagem
declarada no arquivo de termos (`[protocolo] termos`), e exige a capacidade `numero` medida ou documentada no `adaptador.toml` — ou `pela
lematização`, que exige o elemento de `lematizacao` medido, isto é, com resultado registrado
de leitura de medição (a situação e a citação são calculadas), para aquele idioma; sem isso,
`buscas validar` reprova a base. A flexão de número é a classe
`morfologia` de `[cobertura] derivacoes`, aplicada pelo adaptador; o engine não a produz, e o
pesquisador não declara a forma termo a termo. O singular e as variantes de padrão são classes
distintas (`singular` e `padrao`), derivadas antes do adaptador.

O padrão é o **explícito**. A lematização só se declara quando foi **medida** naquela base,
naquele idioma, por sondagem registrada (ver `sondar-base`): o controle no
singular, o teste no plural, e a leitura que os distingue. A afirmação da documentação da
base, ou a lematização medida em outro idioma, não bastam.

Lematização medida não é garantia de tudo: ela pode não alcançar plural irregular, termo
entre aspas ou locução. Quando a sondagem mediu só o termo simples, a declaração vale para o
que se mediu, e o resto continua explícito ou vira nova sondagem.

O custo do explícito é o comprimento da consulta. Numa base com teto de caracteres, mais
formas significam mais partes; isso é aceitável, e não justifica declarar uma lematização
não medida.

### Termos que a regra não decide

A geração aplica a regra regular de cada idioma. Quando a terminação admite mais de um
plural, quando a palavra é de classe adjetiva, quando o termo tem conjunção ou preposição
que muda o núcleo, a regra **não escolhe**: o termo fica indecidível, e reprova a geração,
até haver contagem declarada. A decisão é do pesquisador; o agente propõe, com a origem.

A contagem se declara no arquivo de termos (`[protocolo] termos`), e não na pasta da base,
porque vale para todas as bases: no termo, com `contagem`, `formas` e `origem` na tabela
`[[termos]]` dele; ou na **palavra principal** da locução (em `en`, a última palavra; em `pt` e
`es`, a primeira), numa tabela `[[palavras]]`, que vale para toda locução com aquela palavra
(`educação` não contável decide `educação básica`, `educação superior` e as demais). A
precedência é termo → palavra → regra; o ensaio mostra a origem de cada forma (`termo`,
`palavra <p>` ou `regra`). Contagem por termo igual à da palavra é redundante, e várias
locuções com a mesma palavra e a mesma contagem pedem a palavra: `protocolo validar --termos` relata
os dois casos, sem reprovar.

Três contagens:

- **irregular:** o plural não segue a regra (`thesaurus` → `thesauri`; locução em que o
  modificador concorda, `padrão de projeto pedagógico` → `padrões de projeto
  pedagógicos`). A forma vem de dicionário, do uso nos estudos do domínio ou do
  vocabulário controlado da área;
- **não contável:** o termo nomeia processo, área ou disciplina e não se usa no plural
  (`educação`, `ensino superior`, `conceptual modeling`). Adjetivo isolado também não tem
  número;
- **vetada:** a regra produziria uma forma que não se usa, ou que muda o sentido; ela é
  retirada sem pôr outra no lugar.

**A origem é obrigatória.** "Proposta do agente" é origem válida, desde que o pesquisador
a revise antes da gravação; dicionário, vocabulário controlado ou o uso medido num conjunto
de estudos são origens melhores. Origem vaga ("comum") não é origem.

**Coerência entre idiomas.** O mesmo conceito tende a ter o mesmo tratamento nos três
idiomas: se `conceptual modeling` é não contável, `modelagem conceitual` e `modelado
conceptual` também tendem a ser. Divergência deliberada se justifica na origem.

**Plural de loanword.** Palavra estrangeira dentro de termo em outro idioma (`online` em
`aprendizagem online`) não recebe a flexão do idioma do termo; a regra a flexionaria e
erraria, e a contagem declarada corrige.

### Termo numa só forma de número

Em idioma de plural explícito, termo da string que aparece numa só forma de número é
defeito, salvo quando:

- é não contável ou tem forma vetada, declarados no termo ou na palavra principal;
- um truncamento declarado e medido o alcança.

Onde o termo se escolhe à mão (subconjuntos) ou se escreve (forma curada), a falta do plural é o erro mais
provável; o termo só no singular na forma curada reprova. Corrige-se acrescentando a forma ou declarando a contagem; nunca afrouxando a
conferência.

### O que conferir no ensaio da geração

Antes de gravar, o ensaio lista, por faceta e idioma, cada forma de número acrescentada e a
sua origem (regra, termo ou palavra). Conferir:

- formas erradas pela regra (concordância, acento, loanword);
- formas corretas mas sem uso, que só alongam a consulta: candidatas a não contável;
- termos cuja forma de número já é outro termo da string (`thesauri` de `thesaurus`):
  não se flexionam de novo;
- termos que deixaram de aparecer: a geração não pode perder termo da string.

As formas acrescentadas mudam a busca. Elas se declaram na mensagem do commit que as introduz (skill `registrar-decisao`), para que o
efeito delas apareça na recuperação das sementes da execução seguinte.

## Forma: o que a gramática exige

O esquema da fonte, os domínios, os campos admitidos de `[prosa]` e o esqueleto do procedimento
gerado estão em `python3 -m rsl projeto mostrar --gramatica`, e o leitor reprova o que sair deles.
Antes de escrever uma fonte, ler ali o que se exige; não copiar a forma de outra fonte como
se fosse o contrato.

**Base nova não exige mudança no código**: a sintaxe, o campo, a proximidade e a partição
são valores da fonte. Recurso que a fonte não exprima é alteração técnica a propor e a
provar com o autoteste, não algo a contornar no procedimento.

## Conferir e registrar

1. Gerar em ensaio e revisar a diferença: cada forma de número acrescentada, com a origem;
   cada mudança de texto. Gravar só depois. Rodar a conferência do documento, a dos dados e
   o autoteste do projeto (comandos em `[guia] conferencias`). Reprovação aponta
   incoerência: corrige-se a fonte ou se registra a
   redução com motivo — **nunca se afrouxa a conferência** para a fonte passar.
2. Relatar a **cobertura por faceta** como número, decomposta em literal, alcançado por
   radical, declarado e descoberto. **Cobertura não é recall**: mede quanto do vocabulário
   declarado está na string, com outro denominador. Cobertura alta não é recuperação das
   sementes, nem cobertura baixa é falha — base que reduz vocabulário assume perda de recall,
   e o número declara a perda. Quem decide se o preço é aceitável é a recuperação das
   sementes.
3. Conferir o que o leitor **não** confere — e conferir calculando, não relendo:
   - **o motivo da redução é verdadeiro na base.** O leitor confere só o motivo que invoca
     a forma radical — e por contenção de palavras, não pelo comportamento da base. Os
     demais motivos ele não confere. Termo declarado alcançado tem de sê-lo **pelo
     comportamento medido da base**: frase entre aspas só alcança o termo que a contém
     inteira, lematização não alcança derivação adjetival, e o hífen como separador é
     suposição do leitor, a medir em cada base;
   - **as variantes, a contingência e as camadas** — os campos de `[prosa]` são prosa, e a
     conferência não lê os termos deles. Usam só termos da STR do protocolo, sem termo que
     só conste do quadro? A relação que afirmam com a forma executada (subconjunto, partição exata)
     vale de fato, pela lógica da consulta?
   - **número escrito em prosa** — quantos termos, quantas palavras-raiz, quantas
     consultas — não deveria existir em `[prosa]`; se for indispensável, recalcula-se a
     partir do procedimento gerado;
   - **propagação entre partes**: mudança na forma de execução (partição, nomes das
     consultas, arquivos de exportação) chega a `[prosa] como_executar`, às ressalvas e ao
     registro de execução, e não só a `[execucao]`;
   - que cada critério tem destino, que cada elemento de sintaxe usado nas expressões tem
     estado e fonte, e que as variantes têm disparo.
4. Registrar na mensagem do commit o que mudou e por quê (`registrar-decisao`). Mudança que altere a
   recuperação torna vencidos os retornos anteriores daquela base: isso se registra na
   mensagem do commit e no registro de execução, **não na fonte**, que passa a declarar só a forma
   nova.
5. Reler a fonte, `[prosa]` inclusive, procurando o que não é operacional — data, "antes", "passou a", "retirado
   em", justificativa, estado — e levar à mensagem do commit o que ainda não estiver lá.

## Ao entregar

Começar pelo que o procedimento gerado passou a dizer; depois, separadamente: o que se verificou e em que
fonte, o que ficou **não verificado** e as sondagens do roteiro a executar pelo pesquisador, as decisões
metodológicas propostas e ainda pendentes, e o resultado das conferências com a saída.

## Remissões

Lógica das expressões e o que a forma pode mudar: `elaborar-expressoes-de-busca`. Sintaxe,
roteiro, desenho, leitura e registro das sondagens: `sondar-base`. Execução, exportação e
importação sob as regras de acesso: `executar-busca`. Recuperação das sementes, coerência, fidelidade e
cobertura de campo: `avaliar-busca`. Sementes: `definir-conjunto-semente`. Critérios por base:
`definir-criterios-de-elegibilidade`.
Emenda: `registrar-decisao`. Nomes de arquivo deste projeto estão
no `README.md` (Mapa); comandos, em `[guia] fluxo`; bases, no protocolo; limiares em
uso, em `python3 -m rsl projeto mostrar --configuracao`. Não se repetem aqui.
