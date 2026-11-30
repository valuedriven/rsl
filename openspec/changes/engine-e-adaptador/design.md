# Design

## Context

Ver `proposal.md` — Why. A STR visual passa a ser só a leitura básica do CT. Hoje
`geracao.py` calcula a STR e aplica subsunção; `procedimentos.py` e `Composicao` já fazem o
papel de adaptador, mas sem contrato explícito; `[cobertura] derivacoes` só conhece
`morfologia` e `radical`; a ERIC tem `descriptor` e lematização não verificados. A
conferência atual é post-hoc, por `documentos conferir`, e o pesquisador decidiu manter esse
modelo, sem gate rígido.

## Goals / Non-Goals

**Goals:**

- Separar a derivação geral (engine) da forma de cada base (adaptador).
- Produzir uma string genérica intermediária, base-agnóstica, sem virar tabela do protocolo.
- Declarar as capacidades do adaptador e as classes de derivação que a base usa.
- Manter a verificação atual, a igualdade byte a byte e a orientação de obsolescência.

**Non-Goals:**

- Não persistir a string genérica em arquivo ou seção do protocolo.
- Não exigir `generated_at`, hash ou carimbo de versão no artefato.
- Não criar bloqueio entre camadas.
- Não ativar a busca por descritor na ERIC antes de SD11/SD10 e decisão do ReT.

## Decisions

### 1. Engine como etapa entre a STR visual e o adaptador

O engine é uma etapa de cálculo, não um novo artefato. Ele lê a STR visual, produz a string
genérica e a composição genérica em memória; `procedimentos gerar` usa essa saída e mostra as
transformações no ensaio. Alternativa descartada: criar uma tabela “String genérica” no
protocolo — duplicaria a fonte, criaria mais um artefato para conferir e faria a STR visual
perder a função de validação.

### 2. Detecção de padrão conservadora

O engine reconhece `N+ADJ`, `N+PREP+N` e `ADJ+N` e deriva as formas equivalentes **no mesmo
idioma do termo** quando a transformação é mecânica. Composto, gerúndio, locução com
preposição que muda o núcleo e termo de classe ambígua ficam como estão e recebem
`indeterminado`. Alternativa descartada: derivar por heurística ampla, por tradução ou por
modelo de linguagem — produziria variante plausível e falsa, contra a regra de não alucinar.

### 3. O adaptador continua sendo a fonte da base + `Composicao`

O adaptador não é um módulo novo obrigatório: é o contrato do que hoje já existe. A fonte
declara `[adaptador]` com as capacidades e `[cobertura] derivacoes` com as classes; o código
de `Composicao` aplica. Alternativa descartada: reescrever a Camada 3 num módulo separado —
mais risco sem ganho de comportamento; a separação pode ser feita depois, se o contrato
crescer.

### 4. Classes de derivação em `[cobertura] derivacoes`

`morfologia`, `radical`, `singular` e `padrao` são as classes. O adaptador escolhe as que a
base usa; a cobertura recalcula as formas esperadas sem confiar no compositor. É assim que a
base usa uma, duas ou três formas, sem veto por termo. Alternativa descartada: arquivo de
exceções por variante — mais um registro para manter, sem necessidade, porque a escolha é da
base.

### 5. Vocabulário controlado é capacidade condicionada

A ERIC declara `vocabulario_controlado` e `stemming` com estado `nao_verificado`; o adaptador
não as aplica. Quando SD11/SD10 forem medidas e o ReT decidir, a mesma capacidade passa a
separar termo de descritor de termo livre e a usar o campo controlado. Alternativa
descartada: tornar `descriptor:` padrão — contraria a ressalva atual e a evidência registrada.

### 6. Proveniência simples e obsolescência por diferença

O procedimento mantém o cabeçalho “Gerado por … a partir de …”. Não há `generated_at` nem hash
obrigatório. Mudou o CT, `strings gerar` mostra a diferença; mudou a STR visual, `procedimentos
gerar` mostra a diferença; `documentos conferir` reprova o que ficou defasado. Alternativa
descartada: carimbo de data/hash no artefato — quebraria a igualdade byte a byte e o contrato
de procedimento operacional.

### 7. Sem gate entre camadas

A verificação continua sendo a atual: `strings gerar`, `procedimentos gerar`, `documentos
conferir` e `projeto autoteste`. Alternativa descartada: bloquear a geração seguinte quando a
anterior reprova — o pesquisador decidiu manter a verificação por skill e script, e o custo
de um gate não se justifica neste estágio.

## Risks / Trade-offs

- **Variante de padrão errada** → o engine só deriva quando o padrão é reconhecível; o resto
  fica `indeterminado`; o ensaio mostra a origem e o pesquisador revisa.
- **Aumento de volume** → as classes são opt-in por base; a base que não usa `padrao` não
  recebe as variantes; o teto e a partição continuam valendo.
- **Cobertura divergir do adaptador** → a cobertura recalcula as classes a partir da STR
  visual, sem ler o texto do bloco; a classe não declarada reprova.
- **Capacidade declarada sem medição** → a leitura da fonte reprova a capacidade ativa sem
  evidência; a ERIC fica com as capacidades novas em `nao_verificado`.
- **Duas descrições da mesma capacidade** → `[adaptador]` declara o uso; `[[sintaxe]]` guarda
  a evidência. A primeira não repete a segunda: referencia o elemento ou a citação.

## Migration Plan

1. Introduzir o engine entre a STR visual e o adaptador, sem persistir a string genérica.
2. Acrescentar `[adaptador]` e o domínio de `[cobertura] derivacoes` à gramática e à fonte.
3. Ajustar `Composicao` e `procedimentos gerar` para consumir a string genérica e as classes.
4. Ajustar `cobertura` para recalcular `singular` e `padrao`.
5. Declarar as capacidades da ERIC como `nao_verificado`; manter a ressalva de termos livres.
6. Atualizar specs, skills, README e guia; rodar `procedimentos gerar` (ensaio), `documentos
   conferir` e `projeto autoteste`.

**Rollback:** desligar as classes novas e o engine; a STR visual e o CT não mudam, e a ERIC
volta ao comportamento atual.
