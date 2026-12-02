# Design

## Context

Motivação em `proposal.md`. Os registros de sondagem e de execução já são atômicos e
conferidos (selo, identificador calculado); o grafo de `docs/avaliacao.toml` já dá a ordem
topológica (`projeto impacto`) e o estado por aresta (`projeto cascata`). A mudança reusa
essas peças: nada de registro novo, nada de nova via de acesso.

## Goals / Non-Goals

**Goals:** cada lote passa pelas mesmas validações do registro individual; nenhuma
automação decide leitura qualitativa nem executa ação `remedir`/`revisar`.

**Non-Goals:** migrar os roteiros existentes para `relacao` (é edição da fonte, feita depois,
base a base); executar consulta em base.

## Decisions

- **Gramática de `relacao`.** Comparações encadeadas separadas por vírgula, só sobre `R<k>` e
  inteiros (`0 < R2 < R1 <= R3`). Sem aritmética nem disjunção: o que não cabe nisso fica como
  leitura declarada. Alternativa recusada: expressão Python avaliada, que abre execução de
  código a partir da fonte.
- **Ambiguidade reprova, não escolhe.** Duas relações verdadeiras indicam roteiro mal
  desenhado (`sondar-base`: leituras mutuamente exclusivas). Escolher a primeira esconderia o
  defeito.
- **Divergência só em direção à inconclusiva.** A conferência qualitativa só pode rebaixar a
  leitura, nunca promovê-la contra os retornos; por isso `--leitura` diferente da calculada só
  se aceita apontando a inconclusiva, com `--observacao`.
- **Folha em `[saidas]`, não em `data/`.** Ela é entrada em preparo, não registro; o registro
  continua sendo só o bloco de resultados. Nova chave `[saidas] folha_sondagens =
  "folha_sondagens_{base}.toml"`.
- **Lote de sondagens atômico; lote de importação retomável.** O bloco de resultados é um
  arquivo local, então o tudo-ou-nada é barato. A importação escreve no Zotero, que não tem
  transação; a garantia possível é validar tudo antes da primeira escrita e tornar a repetição
  idempotente pelo identificador calculado.
- **Conjunto fechado de comandos de regeneração**, declarado na gramática: `strings gerar`,
  `busca gerar` e `catalogo gerar`, sempre com `--gravar`. `termos validar --gravar` fica fora,
  porque aplica ao quadro o termo adotado pelo parecer do pesquisador, o que é decisão
  aplicada, não regeneração; continua manual.
- **Atribuição da reprovação, por leitura central do texto.** As verificações continuam
  devolvendo mensagens; uma função única (`componentes_nomeados`) lê de cada mensagem o
  componente de que ela trata: o primeiro id do grafo que ela cita (o sujeito: "STR4: difere
  da gerada do quadro de FCT4" trata de STR4, e FCT4 é só a origem citada) ou a base, por
  `<sigla>:` no início ou pela pasta, que vale o componente de base que a verificação declara
  (`componente_da_base`, ADP por padrão; PROC quando a mensagem cita o procedimento). A
  cascata e o `panorama --mapa` usam a mesma função e cruzam o resultado com a origem e o
  destino da aresta. Mensagem sem componente reconhecível sai `reprovado, não localizado`,
  nunca `ok`. Alternativa descartada: cada verificação devolver os componentes junto com a
  mensagem, que exigiria mudar o contrato de todas as verificações. Custo da escolhida: a
  localização depende da redação das mensagens; mensagem nova que não comece pelo sujeito
  pode ser atribuída ao componente errado, e o que protege é o autoteste da atribuição, que
  prova o sujeito, a base, o procedimento e o caso não localizado.

## Risks / Trade-offs

- [Atribuição pela redação da mensagem] → mensagem que cite outro componente antes do
  sujeito é atribuída a ele; o autoteste da atribuição cobre as formas em uso, e a reprovação
  sem componente reconhecível nunca vira `ok`.
- [`busca gerar --gravar` regenera todas as bases] → enquanto uma base está bloqueada, o
  comando termina com o código dela mesmo depois de regravar as outras; `projeto atualizar`
  confere de novo a aresta depois da falha e diz se o código vem dela ou de parte alheia.

- [Folha preenchida perdida na limpeza de `tmp/`] → `--folha` não sobrescreve sem
  `--substituir`; a skill `sondar-base` manda registrar o lote ao fim da sessão.
- [Relação mal transcrita da prosa do `resultado`] → o autoteste prova o cálculo; a
  migração dos roteiros fica a pedido do pesquisador, base a base, com `busca sondar` sem
  `--retorno` para conferir.
- [`projeto atualizar` mascarar defeito da fonte] → para na primeira aresta que continua
  defasada e não regenera adiante dela.
