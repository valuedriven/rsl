# Design

## Contexto

Os relatos de `documentos validar` são cadeias soltas (`coerencia.relatos`) e os problemas são
`Problema(str)`. Nenhum dos dois tem tipo, então não há onde pendurar a orientação.
`relatos_classificacao` só é chamada por `documentos validar`.

## Decisões

1. **Achado tipado.** Relato e problema podem levar um `tipo`, mantendo o texto atual. Têm
   tipo os achados que a spec lista, a sondagem sem elemento e os de medida (declarados sem
   ação). Uma tabela única `tipo → orientação` monta a orientação ao fim de cada bloco. O
   tipo que não está na tabela nem entre as medidas é recusado na criação do achado, e o
   autoteste prova essa recusa. Assim a garantia vem da construção, e não da releitura —
   mas só para o achado com tipo: o achado sem tipo (repetição e duplicata no CT,
   dessincronia do registro, critério, classe de derivação, flexão indecidível, rubrica) não
   recebe orientação nem entra na garantia. Dar tipo a esses fica para change própria.
2. **Relato da classificação comum.** `relatos_classificacao` passa a servir também a
   `termos validar`. A regra (a), que retira o aceito sem recomendação, fica na própria
   função, para os dois comandos não divergirem.

## Riscos

- **A reestruturação vai trocar a fonte dos achados.** Com o `termos.toml`, os tipos de
  achado de flexão e de lista mudam. A tabela de orientação é o único ponto a ajustar.
- **Conflito com a change aberta `refatoracao-terminologica`**, que renomeia `busca gerar`
  para `base gerar`. A que for aplicada depois ajusta os nomes nas orientações.
