# Design

## Context

Os achados já são tipados (`achados.py`: `Relato`/`Problema` com `tipo` e `sigla`), e o tipo
diz se o achado pede ação (`ORIENTACAO`) ou é medida (`SEM_ACAO`). A sigla, porém, também vai
no texto (`"wos: …"`), e cada comando imprime o bloco com a sua função: `_imprime_relatos`
(sem orientação) em `protocolo validar` e em `buscas validar`, e `imprime_problemas` (com
orientação) no bloco PROBLEMAS.

## Goals / Non-Goals

**Goals:** uma única função de formatação dos blocos para os dois comandos; o JSON igual ao
de hoje.

**Non-Goals:** mudar o texto dos achados de outros tipos; mexer nas saídas de `avaliacao`, do
catálogo e da contagem do corpus.

## Decisions

- **Uma função de bloco em `achados.py`**, `formata_bloco(titulo, achados, cfg)`, que agrupa
  por `sigla`, ordena ação antes de medida (pela pertença a `SEM_ACAO`), quebra a linha em 100
  colunas (`textwrap`, com recuo) e acrescenta a orientação. `_imprime_relatos`,
  `imprime_relatos` e `imprime_problemas` passam a chamá-la. Alternativa descartada: corrigir
  cada impressora; deixaria a divergência voltar, como a orientação que faltou em
  `buscas validar`.
- **O texto do achado continua com a sigla**, e é a forma textual que a retira ao agrupar: a
  remoção usa o prefixo `f"{sigla}: "`, e o achado de base cujo texto não começa por ele
  reprova no autoteste. Assim o `--json`, que imprime `str(achado)`, não muda.
- **A cobertura completa se resume na forma textual, não na produção do relato.**
  `relatos_bases` continua a produzir um relato por faceta (o JSON os mantém). O relato
  carrega os números como atributo (`Relato` com `dados`), e a formatação junta os da mesma
  base quando todos estão completos. A cobertura incompleta já sai sem as contagens zeradas
  na produção, porque o texto é o mesmo nas duas formas.
- **Campo `apura`, com o domínio `("sintaxe", "retorno")`, opcional, valendo `sintaxe`
  quando ausente.** Os nomes `medicao` e `volume` ficaram de fora: `medicao` já é a situação
  do elemento verificado por sondagem e a classe de variante, e a ambiguidade custaria caro
  na leitura do roteiro. Por ser opcional, nenhuma sondagem existente muda, salvo as seis de
  retorno. A conferência da sondagem de retorno com elemento entra junto da de elemento
  inexistente (`adaptadores/pasta.py`, `_elementos_da_sondagem`).
- **A orientação de `SONDAGEM_SEM_ELEMENTO` nomeia as duas saídas** (listar `elementos` ou
  declarar `apura = "retorno"`).

## Risks / Trade-offs

- [Quebrar o texto a 100 colunas parte nome de arquivo ou consulta longa] → `textwrap` com
  `break_long_words=False` e `break_on_hyphens=False`; a palavra maior que a largura fica
  inteira na sua linha.
- [Retirar o prefixo da sigla depende de convenção do texto] → o autoteste reprova o achado
  de base sem o prefixo.
