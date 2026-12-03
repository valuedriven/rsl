# Desenho

## Context

Ver proposal.md, Why. A amostra é lida por uma função comum à conferência, à simulação e aos
indicadores; a regravação preserva campos do pesquisador pela chave do registro. O protocolo já
fornece as facetas, as âncoras e a composição de cada expressão, e há avaliação de composição
sobre um conjunto de facetas presentes.

## Goals / Non-Goals

**Goals:** juízo humano por faceta, de que deriva a lacuna e o perfil da perda; coerência com
`elegivel` imposta na leitura.

**Non-Goals:** comparar o juízo humano por faceta com o casamento local dos termos (pode vir
depois: é a medida de concordância entre vocabulário e conceito); mudar a seleção da amostra.

## Decisions

- **Tabela `facetas` com booleanos, faceta ausente = não classificada.** Alternativa
  descartada: texto `sim`/`não` por faceta, que repetiria o domínio de `elegivel` e não
  distinguiria `false` de vazio sem convenção extra. Gravada como tabela inline em cada
  entrada, para a leitura linha a linha do pesquisador.
- **Chaves validadas contra as facetas do protocolo**, não contra lista fixa: o protocolo é a
  fonte; faceta nova ou retirada muda o domínio sem mudar código.
- **Lacuna derivada, não declarada:** âncoras todas `true` e não âncoras todas `false`, pelas
  marcas de âncora do protocolo. Não há campo da lacuna para divergir das facetas.
- **Coerência pela composição da expressão executada.** `elegivel = "sim"` exige que as facetas
  `true` satisfaçam a composição da executada, que é a operacionalização da regra de inclusão
  no protocolo. Alternativa considerada: regra própria "âncoras e ao menos uma não âncora", que
  hoje coincide com a EB4 mas duplicaria a fonte. Ponto para o pesquisador: se a executada mudar
  sem mudar o CE6, a conferência segue a executada.
- **Denominador = entradas com todas as facetas classificadas.** Classificação parcial de uma
  entrada não entra, para que a lacuna e o perfil usem o mesmo conjunto.

## Risks / Trade-offs

- O juízo por faceta custa mais que uma pergunta única por registro → mitigação: as quatro
  facetas se decidem na mesma leitura do título e do resumo que já decide `elegivel`.
- Juízo sobre título e resumo não é juízo sobre o artefato: a ausência de prática no resumo não
  prova ausência no artefato. A declaração de alcance do indicador diz isso, e o relato deve
  repeti-lo.
