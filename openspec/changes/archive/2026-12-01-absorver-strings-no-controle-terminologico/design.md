# Design

## Context

Ver `proposal.md` — Why. O guia cita passos por módulo, etapa e nome, e o bloco do catálogo é
gerado do guia; a conferência exige 63 passos do modelo mais os passos marcados como
adaptação. Hoje `termos validar` não inclui `problemas_str` na fase 1: a divergência de STR só
é vista por `documentos conferir`. `termos validar --gravar` regenera a STR apenas dentro de
`edita_protocolo`, que retorna antes de `regrava` quando `plano.muda` é falso. `strings gerar`
é o único comando que exibe e grava a STR.

## Goals / Non-Goals

**Goals:**

- Absorver o passo das STRs no controle terminológico, sem deixar a divergência invisível na
  listagem.
- Fazer `termos validar --gravar` ser o acionador normal da regeneração, inclusive quando não
  há ação sobre o quadro.
- Preservar `strings gerar` como diagnóstico detalhado e reparo manual, fora do passo.
- Manter `gerar-strings-de-busca` como unidade de julgamento, agora subordinada.

**Non-Goals:**

- Remover `strings gerar`, mudar sua interface ou o comportamento de `termos buscar`.
- Alterar o protocolo, os procedimentos gerados, os dados ou o Zotero.
- Fazer a seção das STRs reprovar `termos validar`; quem reprova continua sendo `documentos
  conferir` e `strings gerar`.

## Decisions

1. **A seção das STRs é relato, depois dos blocos.** A listagem usa `geracao.diferencas` e
   `geracao.descreve`, as mesmas funções de `strings gerar`, para não haver duas
   renderizações. A seção não cria `Problema` nem muda o código de saída; recomenda `strings
   gerar` para o detalhe. Alternativa descartada: incluir a divergência no bloco 1, que a
   tornaria pendência e mudaria o código, contra a decisão do pesquisador.
2. **`termos validar --gravar` regenera sempre que a STR divergir.** `edita_protocolo` deixa
   de retornar cedo quando `plano.muda` é falso: calcula as diferenças, aplica as ações (se
   houver), relê o quadro, confere a atribuição única, aplica `regrava` e grava uma única vez,
   de forma atômica. Se não há ação nem diferença, não grava. `strings gerar --gravar`
   continua existindo e usa a mesma `regrava`; os dois caminhos não divergem, mas o normal e
   documentado é o `termos validar --gravar`. Alternativa descartada: remover o `--gravar` de
   `strings gerar` (opção B), que exigiria mexer na interface e no autoteste; o pesquisador
   escolheu A.
3. **A seção é relato, mas a gravação é do `--gravar`.** O `--gravar` relata quantas STRs
   regravou; a seção seguinte mostra o estado já corrigido. A mensagem de `problemas_str` passa
   a apontar `termos validar --gravar` como correção normal, com `strings gerar` para o
   detalhe. Alternativa descartada: deixar a mensagem antiga, que apontaria um comando fora do
   fluxo do passo.
4. **`gerar-strings-de-busca` vira subordinada.** O guia ganha a linha em “Skills
   subordinadas” e a citação como `Skill:` no passo de controle terminológico; a skill perde
   o “passo de gerar as strings” e passa a julgar a seção de `termos validar` e o detalhe de
   `strings gerar`. Alternativa descartada: absorver os onze critérios na principal, que
   perderia a unidade de julgamento e aumentaria a skill já longa.
5. **`strings gerar` entra na tabela de conferências transversais.** O catálogo exige que todo
   comando do parser seja principal em um passo ou transversal. A linha cita a forma de
   ensaio; o `--gravar` fica como reparo manual, fora do procedimento. Alternativa descartada:
   citá-lo como `Script:` de apoio no passo, o que o deixaria sem âncora de comando.
6. **Contagem do guia.** A absorção remove um passo de adaptação: a abertura passa a declarar
   três passos de adaptação, e o bloco gerado pelo catálogo passa a 63 + 3. A contagem é
   calculada por `catalogo gerar`, não transcrita à mão no bloco.

## Risks / Trade-offs

- [“Nada pendente” seguido da seção com diferença de STR] → a seção vem depois dos blocos e diz
  explicitamente que é relato; a frase dos blocos continua verdadeira para as pendências que
  ela cobre. O teste do autoteste fixa a ordem e o código de saída.
- [Dois caminhos de escrita, `strings gerar --gravar` e `termos validar --gravar`] → os dois
  chamam a mesma `regrava`; o guia documenta o segundo como normal e o primeiro como reparo
  manual. O autoteste compara o resultado dos dois numa cópia.
- [A gravação sem ação no quadro alterar outra célula] → a escrita parte do texto relido e só
  substitui as células de STR; o registro é o sincronizado pelo comando, e o autoteste compara
  o restante do protocolo byte a byte.
- [A seção relatar uma divergência que o `--gravar` não corrige] → o `--gravar` regenera antes
  da seção; se a atribuição única ou a mudança do protocolo impedirem, a seção continua
  relatando e a saída diz o motivo.
- [Catálogo reprovar pela nova subordinação ou pela transversal] → rodar `catalogo gerar` sem
  `--gravar` antes de gravar; a skill subordinada precisa ser citada no passo da principal, e
  `strings gerar` precisa estar na tabela transversal.
