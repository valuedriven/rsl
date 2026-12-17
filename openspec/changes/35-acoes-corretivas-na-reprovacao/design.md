# Design

## Context

Há hoje três mecanismos parciais: `achados.ORIENTACAO` (tipo → orientação, só para alguns tipos
de `Problema`), `agregada.ORIENTACAO` (código → orientação) e frases soltas nas mensagens. A
reprovação sai por três vias: `return Saida.REPROVADO`, exceção `Reprovado` e
`Resultado.codigo`. A linha do código sai num ponto só, `__main__._fecha`.

## Goals / Non-Goals

**Goals:** uma regra única para todos os comandos, garantida por construção.
**Non-Goals:** ação para os códigos diferentes de REPROVADO; execução automática da correção.

## Decisions

1. **Ponto único de saída.** `saida.py` ganha um coletor de ações, empilhável como `em_json`
   (o autoteste executa comandos dentro de comandos). `reprova(*acoes)` registra e devolve
   `Saida.REPROVADO`; `__main__` imprime o bloco antes de `_fecha`. Alternativa descartada: cada
   comando imprimir o seu bloco, que repetiria a regra e permitiria esquecê-la.
2. **Ação obrigatória na origem.** `Reprovado` exige `acao` nomeada. `Problema` com código
   REPROVADO exige `tipo` com orientação ou `acao`; sem isso, a criação levanta erro, como já
   ocorre com tipo desconhecido. `ORIENTACAO` continua a fonte das ações por tipo.
3. **Retorno literal proibido.** O autoteste percorre a árvore sintática do pacote e reprova
   `return Saida.REPROVADO` (ou a atribuição equivalente a `codigo`) fora de `reprova`. Em
   execução, REPROVADO sem ação não derruba o comando: o bloco diz que a ação não foi declarada
   e que isso é defeito do script.
4. **JSON.** `saida.imprime_json` acrescenta `acoes` ao documento quando o coletor tem ações; quem
   hoje emite JSON sem passar por ela passa a chamá-la. O comando registra as ações antes de emitir o documento.
5. **Agregada.** Ela lê as ações do subprocesso no `acoes` do JSON ou no bloco textual. Quem
   formata e quem lê o bloco ficam no mesmo módulo, com prova de ida e volta (texto quebrado em
   100 colunas incluído). Citação REPROVADO sem bloco recebe o aviso da decisão 3.
6. **Métricas.** A ação depende de verificação e situação (`defasado` ou fora do limiar), numa
   tabela ao lado de `registro.COMANDOS`. Métrica com limiar e sem entrada reprova no autoteste.
   `recuperacao_sementes` fora do limiar: `indicadores diagnosticar` e skill `avaliar-busca`;
   `fidelidade`: execuções separadas e emenda, decisão do pesquisador.

## Risks / Trade-offs

- São muitos pontos de reprovação → os blocos de tarefas migram por área, e a conferência
  estática só se liga no último, quando todos estiverem migrados.
- Ação errada é pior que ação ausente → cada ação cita só comando da tabela de comandos, e o
  autoteste confere o nome e as opções dos comandos citados.
