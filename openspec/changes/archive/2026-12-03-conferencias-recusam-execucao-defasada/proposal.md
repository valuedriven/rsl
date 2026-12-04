# Proposta

## Why

Em 2026-12-03, `conferencia sensibilidade` mediu a perda da EB5 para a EB4 da WoS e da Scopus
sobre execuções de 2026-11-25, cujo texto registrado difere do procedimento vigente nas
quatro STRs, e imprimiu a fração elegível e a leitura da regra sem aviso: o resultado parecia
apto a decidir a EB4. O relatório de indicadores e o dossiê já marcam essas execuções como
`defasado`, mas as conferências pós-execução não consultam a marca. A garantia deve vir por
construção: a conferência não produz número sobre execução que não é a da expressão vigente.

## What Changes

- `conferencia sensibilidade`, `conferencia fidelidade` e `conferencia simular` recusam com
  REPROVADO a base cuja execução lida está defasada: texto registrado diferente do texto
  vigente da expressão na fonte da base, ou sem texto registrado. A recusa vem antes de
  qualquer gravação (amostra em `analise/`, leitura, perda, divergências, candidatos) e nomeia
  base, expressão, execução e motivo, com a ação que a corrige (reexecutar e importar).
- `conferencia sensibilidade` sem base processa as demais bases e sai com o código mais grave.
- A comparação passa a valer também para expressão particionada (ERIC): o texto registrado de
  cada execução deve ser o de uma das consultas vigentes da expressão. Hoje a marca `defasado`
  do relatório deixa a expressão particionada de fora em silêncio.
- Um critério só: a recusa das conferências e a marca `defasado` do relatório e do dossiê leem
  a mesma função.
- Casos de autoteste provam cada recusa e que a recusa desligada faz o caso falhar.

## Fora de escopo

- Sem opção de dispensa: a guarda não tem desvio.
- `busca importar` fica com a change `bloquear-importacao-defasada`, complementar a esta: ela
  impede registrar execução feita com procedimento defasado; esta impede ler execução que ficou
  defasada depois de registrada.
- `busca derivar`, `aderencia medir`, `aderencia diagnosticar` e `busca indicadores` não mudam
  (os dois últimos já tratam a defasagem).
- Na fidelidade com ARQUIVO explícito, o arquivo não tem texto registrado e não se confere; a
  guarda vale para as execuções da executada que formam o conjunto derivado.

## Capabilities

### New Capabilities

### Modified Capabilities
- `analise-da-sensibilidade`: a entrada da análise (`conferencia simular`) e a gravação do
  arquivo de sensibilidade (`conferencia sensibilidade`) passam a exigir execuções vigentes.
- `derivacao-das-expressoes`: a fidelidade por base passa a exigir execuções vigentes.
- `relatorio-de-indicadores`: a marca `defasado` passa a cobrir expressão particionada.

## Impact

`src/rsl/busca/indicadores.py` (critério compartilhado), `src/rsl/busca/sensibilidade.py`,
`src/rsl/busca/fidelidade.py`, `src/rsl/busca/simulacao.py`; autoteste da busca e dos
indicadores; skill `avaliar-busca` (uma frase). Efeito imediato no projeto: as três
conferências passam a recusar a WoS e a Scopus até a reexecução (PD31).
