# Design

## Context

Ver proposal.md, seção Why. O guia cita passos pelo módulo, pela etapa e pelo nome, nunca pelo
ordinal, e o bloco do catálogo é gerado do guia por `catalogo gerar --gravar`. A conferência
do catálogo exige 63 passos do modelo mais os passos marcados como adaptação. Mover um passo
sem mudar o título não altera essas contagens.

Entradas que a geração do procedimento de uma base lê (`src/rsl/procedimentos.py`):

```
 quadro --> STR visual (strings gerar --gravar)
 expressões e critérios (protocolo)       \
 bases (§Fontes de informação)             +--> fonte da base --> procedimentos gerar
 sementes por base (arquivo de sementes)  /      ([cobertura], [adaptador], [prosa])
```

## Goals / Non-Goals

**Goals:**
- Cada passo do guia descreve só o seu trabalho: o das STRs termina na STR visual; o dos
  procedimentos começa nela.
- A posição do passo dos procedimentos segue as suas entradas: fontes, depois
  conjunto-semente, depois procedimentos.

**Non-Goals:**
- Mudar comando, spec, conferência ou inferência de etapa.
- Mudar o título de qualquer passo: as citações por nome no guia, nas skills e no catálogo
  continuam válidas.

## Decisions

1. **Posição: logo depois de "Definir conjunto semente".** O pedido inicial era "logo depois
   de Avaliar e definir as fontes". O pesquisador decidiu, porém, que o conjunto-semente se
   produz antes dos procedimentos. Como cada semente declara as bases em que está, o
   conjunto-semente também depende das fontes. Alternativas descartadas:
   - procedimentos antes das sementes: a §5 sairia vazia e cada definição de sementes
     defasaria o procedimento;
   - sementes antes das fontes: o campo `bases` das sementes ficaria sem referência.
2. **O trecho sobre engine e adaptador vai para o passo dos procedimentos, não é apagado.**
   Ele descreve a passagem da STR visual para a STR por base, que é o que esse passo
   executa. No passo das STRs fica só a ordem do próprio passo.
3. **Regeneração por alteração de sementes fica na skill, não na ordem do passo.** Na
   primeira passagem não há procedimento a regenerar. A alteração posterior de sementes é
   emenda, e quem a conduz é `definir-conjunto-semente`, cuja §9 já trata das sementes no
   procedimento. Alternativa descartada: acrescentar `procedimentos gerar --gravar` à ordem
   do passo das sementes, o que inverteria a ordem dos passos.
4. **Catálogo regenerado, não editado.** O bloco é saída de `catalogo gerar --gravar`; a
   tarefa confere que a saída fica igual.

## Risks / Trade-offs

- [Citação de passo por ordinal ou por "passo seguinte/anterior" em skill ou documento] →
  procurar "passo seguinte", "passo anterior", "IO 1" e o nome dos passos movidos nas skills
  e em `README.md`, e ajustar o que depender da posição.
- [Catálogo muda de forma inesperada] → rodar `catalogo gerar` sem `--gravar` antes e exibir
  a diferença. Diferença não nula exige explicação antes de gravar.
- [Conferências do guia] → rodar `documentos conferir` e `projeto autoteste` depois das
  edições. Reprovação se corrige na causa, sem afrouxar a conferência.
