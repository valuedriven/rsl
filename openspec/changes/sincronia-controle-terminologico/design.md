# Design

## Contexto

Os relatos de `documentos validar` são cadeias soltas (`coerencia.relatos`) e os problemas são
`Problema(str)`. Nenhum dos dois tem tipo, então não há onde pendurar a orientação.
`relatos_classificacao` só é chamada por `documentos validar`.

## Decisões

1. **Achado tipado.** Relato e problema passam a levar um `tipo`, mantendo o texto atual.
   Uma tabela única `tipo → orientação` monta a orientação ao fim de cada bloco. O autoteste
   percorre os tipos declarados e falha quando um tipo com ação não tem entrada. Assim a
   garantia vem da construção, e não da releitura.
2. **Relato da classificação comum.** `relatos_classificacao` passa a servir também a
   `termos validar`. A regra (a), que retira o aceito sem recomendação, fica na própria
   função, para os dois comandos não divergirem.

## Riscos

- **A reestruturação vai trocar a fonte dos achados.** Com o `termos.toml`, os tipos de
  achado de flexão e de lista mudam. A tabela de orientação é o único ponto a ajustar.
- **Conflito com a change aberta `refatoracao-terminologica`**, que renomeia `busca gerar`
  para `base gerar`. A que for aplicada depois ajusta os nomes nas orientações.
