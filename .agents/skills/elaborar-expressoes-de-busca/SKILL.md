---
name: elaborar-expressoes-de-busca
description: "Compõe as expressões de busca a partir das facetas (M3/E1) e o que cada base pode mudar nelas. Use ao montar ou conferir expressão, ou tratar de proximidade, teto, campo ou filtro."
---

# Expressões de busca

Duas partes do mesmo ato: a **lógica**, que é independente de base, e a **sintaxe**,
que é medida base a base. Separá-las convida a escrever string para uma base sem a
lógica que a governa.

## Parte 1 — a lógica

### Composição e contenção

Com duas facetas-âncora (1 e 2) e duas temáticas (3 e 4):

```
EB1 = 1 AND 2 AND 3 AND 4     EB2 = 1 AND 2 AND 3     EB3 = 1 AND 2 AND 4
EB4 = 1 AND 2 AND (3 OR 4)                            EB5 = 1 AND 2
EB1 ⊆ EB2 ⊆ EB4     EB1 ⊆ EB3 ⊆ EB4     EB4 = EB2 ∪ EB3     EB5 ⊃ EB4
```

Logo `|EB1| ≤ min(|EB2|, |EB3|) ≤ |EB4| ≤ |EB5|`. A contenção não é observação: é
**consequência da composição**, e é por isso que serve de conferência. A união das
específicas é igual à de cobertura porque o grupo temático é uma disjunção — é a
álgebra que faz a derivação local valer a execução.

### Termos excluídos

O que a busca deve excluir não se declara na faceta: vai em `[excluidos]` do controle
terminológico (`[protocolo] controle_terminologico`), que o leva à STR de exclusão (`STRX`,
`id = "STRX"`, `faceta = "excluidos"`). Com a `STRX` presente, toda expressão — inclusive a
de controle — vale como a sua composição seguida de `AND NOT (STRX)`; a exclusão é implícita,
e a `composicao` gravada não cita a `STRX` (citá-la reprova com PROTOCOLO_ILEGIVEL). Com a
seção vazia não há `STRX` e as expressões ficam como estavam. A forma da base muda só como a
negação se escreve (`[composicao] negacao`), nunca quais termos ficam excluídos.

**"Geral" nomeia a composição, não o alcance.** EB1 exige as quatro facetas e é a mais
restritiva — o menor dos cinco conjuntos. Serve de expressão de controle de precisão máxima, nunca
de critério de exclusão.

### Os três estados de execução

Dizer que uma expressão "não se executa" é ambíguo, e o parecer externo apanhou isso.
São três estados, e o quadro terminológico do protocolo (`[protocolo] controle_terminologico`) os distingue:

1. **Busca definitiva nas bases** — a execução cujo retorno compõe o corpus. Só EB4.
2. **Execução experimental de aferição** — execução direta na base só para medir a
   fidelidade da derivação; o retorno é descartado após a comparação. EB2 e EB3, no
   teste de fidelidade.
3. **Expressão de controle de sensibilidade** — EB5 vai à base uma vez, fora do corpus, para medir
   quanto a restrição de EB4 custa em alcance. A fração elegível da perda decide.
4. **Pertinência calculada localmente** — a expressão não vai à base; a contagem sai
   da aplicação dos seus termos aos registros já exportados, por
   `expressoes contar` (`src/rsl/busca/`).

### Por que só EB4 vai à base

EB4 é a expressão de **cobertura**: a mais larga da busca definitiva, e a única cujo
retorno é o corpus. As demais derivam-se dela localmente, o que poupa execuções e
torna a contagem reprodutível. O preço é que a derivação precisa ser aferida — ver
`avaliar-busca` —, e a decisão de restringir EB5 a EB4 se mede pela expressão de controle.

O preço de EB4 ser larga se mede, não se presume. A medida é a fração dos registros únicos da
executada sem termo algum das facetas temáticas em título, resumo ou palavras-chave. Uma
medida anterior deste projeto deu mais da metade, mas não tem execução registrada no
repositório: refazê-la na primeira execução e citar a execução. É essa fração que justifica
exigir, já na 1ª filtragem, pelo menos uma das duas dimensões.

## Parte 2 — a sintaxe é parâmetro da base

**Medida, não documentada, e declarada na fonte do procedimento da base.** Esta skill não
traz a sintaxe de base alguma. O que difere de uma base para outra é parâmetro: apurado e
registrado em `[[sintaxe]]` da fonte (`sondar-base`) e, quando governa a
composição, declarado em `[cobertura]` e `[composicao]`, de onde o gerador compõe os blocos
e `protocolo validar --expressoes` os confere.

| Parâmetro | Onde se declara | Como governa a composição |
| --- | --- | --- |
| **derivações** | `[cobertura] derivacoes`: `morfologia`, `radical`, `singular`, `padrao` | o engine deriva singular e variantes de padrão sem conhecer base; o adaptador inclui só as classes declaradas. Classe não declarada não entra, e a conferência nomeia a classe. O pesquisador não declara padrão nem variante termo a termo |
| **plural** | `[cobertura] plural`, valor único ou por idioma: `explícito` ou `pela lematização` | `explícito`: o adaptador acrescenta as formas de número por regra e pela contagem declarada no arquivo de termos (`[protocolo] termos`), no termo ou na palavra principal da locução (`adaptar-base`, seção "Flexão de número por base"). `pela lematização`: só a forma do quadro, e só com a lematização medida e citada naquele idioma |
| **teto de caracteres** | `[cobertura] teto`: número inteiro ou `nenhum`, em caracteres do bloco tal como se cola na interface | com número, o gerador parte a expressão sem retirar termo, mantendo as âncoras íntegras, e `buscas validar` reprova a consulta que passe dele; com `[execucao] forma = "unica"`, partição necessária reprova. Com `nenhum`, `buscas validar` relata a maior consulta |
| **truncamento** | `[[sintaxe]]` | curinga que a base não aceita, ou que devolve zero, não se usa: a forma vai por extenso |
| **proximidade** | `[composicao] proximidade`; a discussão, em `[prosa] estrategia_de_proximidade` | operador, distância e grupos de cada lado medidos antes de usar. Vale para todas as expressões ou para nenhuma |
| **campo** | `[[composicao.facetas]]` e `[[consultas_de_campo]]` | declarado por faceta, nunca lido do texto do bloco |
| **negação** | `[composicao] negacao` e `[[sintaxe]]` de categoria `negacao` no adaptador | como a base nega o grupo de exclusão: `{ operador, campo, forma }`, com operador em `AND NOT`, `NOT` ou o prefixo `-`; campo e forma (`envolve` ou `prefixa`) como nas facetas. Só se exige com a `STRX` presente; com `-`, cada termo recebe o prefixo |
| **filtros** | `[[criterios]]`, `clausula` | na consulta ou na interface, conforme a base admite; o ano se confere no retorno |
| **teto de retorno** | `[[sintaxe]]` | retorno exatamente no teto é corte até prova em contrário: particionar |

**O teto não exige medição citada, ao contrário de `pela lematização`.** Um teto baixo
demais custa partição, não recall. Um teto alto demais aparece como recusa da interface. A
origem do número fica no elemento de `limite_consulta` da fonte, com o seu estado de
verificação. Regra de bolso é declarada como regra de bolso.

### O que a forma da base pode e não pode mudar

O vocabulário vem do protocolo; a forma da base decide o resto, sempre declarado na fonte do
procedimento.

**O que a forma pode mudar**: **campo** (tópico, título-resumo-palavras-chave, título, resumo,
descritor); **proximidade** e a distância medida; **truncamento** — há base em que o curinga
devolve zero; **teto de caracteres** e **teto de retorno**, que vira partição ou lista curada;
**filtro de ano**, na consulta ou na página; **idioma indexado**; **alcance do vocabulário**,
integral, com redução termo a termo ou por radicais; **morfologia**, sobre termo que já consta;
**negação** — operador (`AND NOT`, `NOT` ou prefixo `-`), campo e forma do grupo de exclusão
(`[composicao] negacao`), medidos na base;
**forma de execução**, uma consulta, várias de campo único unidas por deduplicação, ou lista
curada executada consulta a consulta.

**O que a forma não pode mudar:**

- **termo do protocolo ausente sem declaração** — ausência declarada é decisão com preço
  medido; silenciosa é omissão;
- **âncora obrigatória** — expressão sem âncora não é a mesma busca com menos facetas: é
  outra busca;
- **composição, contenção e simetria de filtros** das cinco expressões (Parte 1);
- **termo excluído** — a exclusão se declara só em `[excluidos]` do controle terminológico;
  a forma da base escolhe apenas a negação (`[composicao] negacao`), não quais termos saem
  das expressões;
- **termo que não derive do protocolo** — palavra nova só com decisão registrada, e isso vale
  também para variantes, contingências e camadas. Não há forma da base: termo que só uma base
  usa entra primeiro no quadro, com a sua decisão; a escolha de quais termos entram em
  subconjunto ou ficam fora da string de uma base está no termo (`reducao`, `subconjuntos`;
  `adaptar-base`).

A **equivalência entre idiomas** de um termo do quadro é decisão do pesquisador e se declara
no arquivo de termos (`[protocolo] termos`), em `equivale` da tabela do termo; não vem da forma
da base.

**Base monodomínio — inversão de âncora.** Em base integralmente dedicada a um domínio, exigir
a faceta correspondente a esse domínio não acrescenta precisão e só subtrai sensibilidade, ao
excluir o registro que não repete no resumo um vocabulário que a base pressupõe. Executar
nelas a outra âncora isolada. A heterogeneidade entre bases não compromete a comparabilidade
**desde que todas as facetas sejam reaplicadas uniformemente a todos os registros exportados
no cálculo local** — a base decide o que é recuperado, o cálculo local decide o que é
pertinente a cada expressão. É essa separação que autoriza a adaptação.

### Montagem

- **Parêntese em torno de cada faceta, em todas as bases.** Há base que processa OR antes de
  AND, e base que não declara a ordem: o que é inócuo onde a precedência ajuda é o que salva a
  expressão onde ela atrapalha.
- **Campo de tópico ou campos nomeados, nunca o de todos os campos.** A busca em todos os
  campos recupera por texto que não é título, resumo nem palavras-chave, e pode ter limite de
  operadores muito menor que a busca por tópico.

### Estratégia de proximidade

Quando a base tem operador de proximidade ou a expressão o usa, o campo
`[prosa] estrategia_de_proximidade` da fonte discute, com o estado de verificação de cada
afirmação:

- **o que a proximidade restringe**: entre que grupos se aplica (as âncoras, uma âncora e
  uma temática) e que ruído pretende cortar. Proximidade sem ruído identificado é
  restrição sem motivo;
- **operador e distância**: ordenado ou não, distância padrão, unidade (palavra), e a
  distância escolhida contra as alternativas. Distância menor ganha precisão e perde os
  registros em que os conceitos aparecem em frases diferentes do resumo;
- **comportamento medido** com grupos grandes de cada lado, com frase entre aspas,
  truncamento e restrição de campo. Há base que recusa ou zera a consulta sem aviso, e
  documentação não substitui sondagem;
- **o preço em recall**: sementes que a proximidade exclui e a anatomia da perda da expressão de controle.
  Esse é o disparo da forma sem proximidade, que fica nas variantes (`[[variantes]]`, no
  degrau de proximidade da escada de revocação do protocolo);
- **simetria e derivação**: a mesma cláusula em todas as expressões, ou em nenhuma. O teste
  de fidelidade diz se a derivação local reproduz a expressão executada com proximidade;
- **o que fica para o pesquisador**: usar ou não a proximidade, e com que distância. O
  agente propõe com a medida e o custo esperado.

Três regras que saíram de defeito real:

- **Filtro de ano confere-se no RETORNO, não na consulta.** Uma exportação trouxe
  registros do ano seguinte sob filtro que se supunha fechado: a cláusula tinha só o
  limite inferior.
- **Simetria entre expressões.** Operador de proximidade e filtro de tipo de documento
  aplicados a EB4 e não a EB2 produziram `EB2 > EB4`, que é impossível. Era defeito do
  procedimento de busca, não do motor; o gerador hoje compõe todas as expressões com a
  mesma cláusula.
- **Partição por teto tem de ser exata**: âncoras idênticas em todas as partes, termos
  temáticos disjuntos, união igual à expressão original. O gerador parte assim e recusa a
  partição que não preserve a união; `buscas validar` mede o comprimento de cada parte
  e confere os termos contra o esperado, recalculado sem o gerador.

## Depois de compor

Os procedimentos de busca, um por base, ficam em `procedimento.md` da pasta da base (`[execucao] buscas`) com a
expressão executável e o estado de verificação da sintaxe e das capacidades; são gerados dos
arquivos editáveis da pasta de cada base e não se editam. Havendo `STRX`, a base precisa de
`[composicao] negacao` e da capacidade `negacao` documentada ou medida (`adaptar-base`); sem
negação verificada, `buscas gerar` reprova sem gravar. O **registro de execução** fica no `execucoes.toml` da pasta da base, uma entrada por
execução; os resultados das sondagens, no bloco de resultados do `sondagens.toml` de cada base.
**Nunca ditar uma expressão de memória nem reescrevê-la na conversa** — se o procedimento
estiver defasado, corrigir a fonte e regenerar.

Alteração de expressão é emenda **de busca**: exige reexecução e nova medição da recuperação
das sementes. `executar-busca` para executar, `registrar-decisao` para o registro na mensagem do commit.
