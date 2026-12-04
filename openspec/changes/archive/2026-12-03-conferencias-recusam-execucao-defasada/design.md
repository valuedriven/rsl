# Design

## Context

A defasagem já tem critério no código: `busca/indicadores.py:defasadas(b, consultas)` compara
o texto registrado de cada execução, com espaços normalizados, com
`Composicao.texto_da_expressao(expr)` da base, e devolve `(base, expressão, motivo)` com
"texto diferente do vigente" ou "sem texto registrado". O relatório e o dossiê
(`avaliacao/registro.py:_defasadas`) a usam. `anatomia.motivo_sem_leitura` tem uma cópia
própria da mesma comparação, por nível.

Duas lacunas desse critério:

- `texto_da_expressao` levanta `Reprovado` para expressão com mais de uma consulta, e
  `defasadas` engole a exceção: a ERIC, particionada, nunca é marcada. A importação da ERIC
  exige `--texto` (o padrão vigente também levanta), e o texto registrado é o de uma consulta.
- A composição da base que falha (`composicao_da_base` levanta) faz `defasadas` pular a base.

As três conferências leem as execuções por `registros_da_expressao(sigla, ident, validas)`,
sobre as consultas válidas de `carrega_consultas`. Nenhuma olha o texto.

## Goals / Non-Goals

**Goals**
- Um critério só de defasagem, que cubra expressão particionada, usado pela recusa e pela
  marca do relatório.
- Recusa antes de qualquer gravação nas três conferências.

**Non-Goals**
- Guarda na importação (change `bloquear-importacao-defasada`).
- Mudar `anatomia.motivo_sem_leitura` (consulta única por nível; continua com a sua cópia —
  unificá-la é limpeza a parte, sem mudança de comportamento).
- Opção de dispensa.

## Decisions

**D1. Critério compartilhado com consultas da partição.** Nova função em
`busca/indicadores.py`, `defasagens(b, consultas)`, devolve `[(base, expressão, execução,
motivo)]`. Textos vigentes da expressão: os `texto` de todas as `comp.expressoes[ident]
["consultas"]`, normalizados; a execução é vigente se o seu texto normalizado está nesse
conjunto. Motivos: "sem texto registrado", "texto diferente do vigente" e "texto vigente
indeterminável" (composição da base ou expressão inexistente na fonte). `defasadas` passa a
derivar dela, mantendo a assinatura e descartando o motivo indeterminável, para que o
relatório não mude além da partição. Alternativa descartada: guarda própria em cada
conferência — repetiria a comparação, como já aconteceu na anatomia.

**D2. Guarda única, chamada antes da medida.** Função `exige_vigentes(b, sigla,
expressoes, validas, arquivo_dado=False)` em `busca/registro.py` (ao lado de
`carrega_consultas`) filtra as consultas da base e das expressões, chama `defasagens` e,
havendo qualquer item, inclusive "texto vigente indeterminável", levanta `Reprovado` com uma
linha por execução e a ação: reexecutar pelo `procedimento.md` vigente e importar
(`busca importar`). Na recusa, "indeterminável" não se descarta: sem texto vigente, a
igualdade não se confere.

**D3. Pontos de chamada.**
- `sensibilidade()`: dentro do laço por base, depois de saber que EB4 e EB5 existem e antes de
  `classificacao_anterior`/`grava_atomico`. Captura o `Reprovado` da base, imprime o relato,
  marca o código e segue para a próxima base. Código final: o mais grave entre os das bases,
  pela ordem do `saida.py` (DADOS acima de REPROVADO).
- `fidelidade()` → em `mede_divergencia`, não: o dossiê e o panorama chamam
  `mede_divergencia` com saída silenciosa e já tratam a defasagem pela marca. A guarda fica em
  `fidelidade()`, antes de `mede_divergencia`, sobre a executada da base e, sem ARQUIVO, sobre
  a expressão de conferência.
- `simulacao.analisa()`: no início, antes de `le_amostra` (que hoje vem antes de
  `leitura_da_perda`), sobre a executada e a sonda da base que existirem; a falta de uma delas
  continua com DADOS em `leitura_da_perda`, como hoje.
- Gravidade: `saida.mais_grave`.

**D4. Mensagem.** Uma linha por execução:
`<sigla> <EXPR> <EXn> (<identificador>): <motivo>`, seguida de
"Reexecute pelo procedimento vigente (buscas/<sigla>/procedimento.md) e importe: python3 -m
rsl busca importar …". Sem números da medida.

## Risks / Trade-offs

- **Efeito imediato**: WoS e Scopus passam a ser recusadas pelas três conferências até a
  reexecução (PD31). É o comportamento pedido; a amostra classificada fica intacta.
- **Partição com consulta faltando**: o critério confere cada execução registrada, não que
  todas as consultas da partição foram executadas. Cobertura da partição fica fora (seria
  outra regra, sobre completude).
- **Normalização de espaços**: a mesma do critério atual; diferença só de espaçamento não
  recusa.
- **`conferencia fidelidade` com ARQUIVO**: o arquivo dado não se confere (não há texto); o
  pesquisador responde por ele.
