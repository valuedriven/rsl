# Design

## Contexto

Hoje a cadeia é QT → STR → engine → adaptador → string por base. A STR do protocolo é
validada contra a STR esperada, calculada do quadro pelos termos das três linhas, nos
idiomas do quadro, menos os subsumidos. Por isso a STR lida do protocolo e a calculada do
quadro coincidem. O engine (`string_generica`), a composição por base
(`adaptadores/composicao.py`, `adaptadores/selecao.py`), a cobertura (`cobertura.py`) e o
relato de exceções órfãs (`dominio/termos.py`, `orfas`) leem os termos da STR lida do
protocolo (`d["strings"][fid]["literais"]`). O `termos ensaiar` lê `d["strings"][fid]["termos"]`.

## Metas / Fora das metas

**Metas:** um único cálculo do conjunto de termos do quadro, consumido pelas duas
derivações; a STR com plural; nenhuma string de base alterada.

**Fora das metas:** subsunção diferente por base; mudança na regra de casamento do ensaio.

## Decisões

**D1. O núcleo é a STR esperada atual (quadro menos subsumidos), calculada num ponto só.**
A função que hoje dá a STR esperada passa a ser o núcleo da faceta. A STR esperada é o núcleo
mais o plural. O engine, a composição, a seleção, a cobertura e `orfas` passam a ler o núcleo,
e não os termos da STR lida do protocolo. Alternativa descartada: separar as formas de plural
na leitura da STR do protocolo. Seria recuperar o quadro a partir da saída, e uma STR editada
à mão contaminaria as bases.

**D2. A subsunção fica no núcleo, compartilhada pelas duas derivações.** Isso retifica a
análise anterior, que previa subsunção calculada em cada derivação. Com a regra no núcleo, as
strings de base ficam idênticas às de hoje e a mudança não exige refazer as conferências das
bases. Subsunção adaptada por base fica para outra change, se houver necessidade.

**D3. O plural da STR usa a flexão de `flexao-dos-termos`** (regra regular mais contagens do
arquivo de termos, a mesma que o adaptador usa no plural explícito), com o idioma de cada
termo dado pelo quadro. A forma entra logo depois do termo e não se repete, e o termo que já
é forma de número de outro não se flexiona de novo. Plural indecidível reprova a geração e a
validação da STR (decisão do pesquisador). Medição de 2026-12-13 na STR atual: dos 163 pares
termo–idioma, nenhum é indecidível sem exceção, e 27 não ganham forma (contagem não
contável).

**D4. O ensaio não muda de código.** Ele já procura os termos da STR lida do protocolo, e com
o plural lá passa a encontrá-lo. Só o docstring e a spec dizem isso.

**D5. A STR continua não executável.** Pode ser colada numa base como consulta exploratória,
sem expectativa de sucesso. Nada no código a consome para compor consulta.

## Riscos / Concessões

- [STR com cerca do dobro de termos, mais difícil de ler] → A ordem põe o plural colado ao
  termo, e a seção das STRs de `termos validar` continua a relatar a diferença por faceta.
- [Um consumidor de `d["strings"]` esquecido continuar a ler a STR com plural] → No bloco 1
  a STR ainda não tem plural, então a troca não muda nada. No bloco 2, o caso "strings das
  bases inalteradas" compara a composição de cada base do projeto sintético antes e depois do
  plural, e falha se alguma mudar.
- [O autoteste completo validar o protocolo real, cuja STR ainda não tem plural] → Se
  acontecer no bloco 2, o executor para e relata. A regravação é passo do pesquisador
  (bloco 4); não se afrouxa a validação.

## Migração

O pesquisador roda `expressoes gerar` (ensaio), `expressoes gerar --gravar` e
`buscas gerar` (sem diferença esperada). Reverter é reverter o merge e regravar a STR.
