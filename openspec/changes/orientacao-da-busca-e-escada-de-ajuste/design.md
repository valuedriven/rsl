# Design

## Context

Ver `proposal.md` — Why. Estado atual: a gramática declara as seções do protocolo de forma
declarativa (`Secao`, `Tabela`, `FrasePadrao`, `TrechoRegra`); a tabela de parâmetros admite
só percentuais; as variantes de cada base são o campo livre `[prosa] variantes`, o único que
admite título `####`. As categorias de `[[sintaxe]]` já cobrem os pilares 1 a 5 do documento
de referência do pesquisador; o pilar 0 (objetivos e nível de revocação) é decisão da
revisão, não capacidade da base.

## Goals / Non-Goals

**Goals:** tornar a orientação da busca explícita e única; dar número ao gatilho de volume;
fazer a ordem e a regra de cada ajuste vir de uma só fonte, por construção.

**Non-Goals:** automatizar a escolha do degrau; medir o efeito de cada variante; alterar as
categorias do `adaptador.toml`.

## Decisions

**D1 — Lugar da orientação.** Subseção de nível 4 "Objetivos da pesquisa e nível de
revocação", em "Fontes de informação", antes de "Bases de dados" (decisão do pesquisador). A
escada e a regra de decisão ficam na mesma subseção, porque operacionalizam o nível.
Alternativa descartada: escada em "Notas operacionais" — separaria a regra da orientação que
a justifica.

**D2 — Escada** (ordem e conteúdo aceitos pelo pesquisador):

| Degrau | Classe | Ajuste | Categoria de sintaxe |
| --- | --- | --- | --- |
| R1 | revocação | descritores do vocabulário controlado em disjunção com os termos livres | vocabulario_controlado |
| R2 | revocação | relaxar ou retirar a proximidade entre as âncoras | proximidade |
| R3 | revocação | ampliar o campo (título → título, resumo e palavras-chave → todos) | campos |
| R4 | revocação | truncamento no radical | truncamento |
| R5 | revocação | levar filtro da consulta à triagem ou ao recorte local | filtros |
| P1 | precisão | reduzir a distância da proximidade | proximidade |
| P2 | precisão | restringir o campo de uma faceta âncora | campos |
| P3 | precisão | restringir por categoria ou área, com *backward search* compensatório | filtros |
| P4 | precisão | negar ruído com `NOT` | operadores |

Fundamento da ordem: na revocação, do acréscimo mais controlado (termo autorizado) ao mais
ruidoso (radical polissêmico, como `educat*`); R5 por último, porque só corrige erro de
indexação do filtro. Na precisão, do ajuste que preserva os termos ao que exclui registros
por um termo, o de maior risco para a recuperação.

**D3 — Classe × disparo fechado.** Precisão só dispara por `volume`; revocação, por
`recuperacao_sementes` ou `anatomia_da_perda`; contingência, por `recusa_interface` ou
`teto_retorno`; medição, por `medicao`. Impede a precisão aplicada sem excesso de volume e a
contingência usada como ajuste de recuperação. Alternativa descartada: disparo livre em
texto — é o estado atual.

**D4 — Capacidade com padrão no `config.toml`** (decisão do pesquisador). Como os demais
parâmetros de qualidade: `padroes.capacidade_triagem = 2000`, validado como inteiro positivo
mesmo quando o protocolo declara o valor; o protocolo prevalece. Retificação: a versão
anterior deste item previa a capacidade sem padrão, o que contrariava o requisito vigente de
`leitura-do-protocolo` ("`config.toml` SHALL conter valor padrão para todo parâmetro não
estrutural").

**D5 — Medida do volume.** Registros únicos da executada (EB4) na união, após a primeira
passagem de deduplicação (`duplicata_de` de `registros derivar`), que é o que a 1ª filtragem
recebe. A soma por base, antes da deduplicação, superestimaria o volume e levaria à precisão
cedo demais.

**D6 — Regra de decisão** (redação proposta para o protocolo):
recuperação da união abaixo do limiar e volume dentro da capacidade → escada de revocação,
um degrau por vez, medido; volume acima da capacidade e recuperação aprovada → escada de
precisão, um degrau por vez, enquanto a recuperação seguir aprovada; os dois reprovados →
conflito, decidido pelo pesquisador por emenda (capacidade, limiar ou escopo). Degrau
adotado é emenda.

**D7 — `capacidade_triagem` = 2000** (decisão do pesquisador; a recomendação era 3000).
Medida em registros únicos da EB4 na união, conforme D5. Com a mesma premissa de ritmo da
recomendação (de 20 a 30 segundos por título e revisor, suposição não conferida em
literatura), dá de 11 a 17 horas por revisor na 1ª filtragem. Aperta a folga para subir a
escada de revocação: o conflito da regra de decisão (D6) fica mais provável e deve ser
acompanhado pelo indicador `volume_triagem`.

**D8 — Migração das variantes atuais** (o pesquisador confere o resultado na tarefa 4.1):

| Base | Variante atual | Classe | Degrau | Disparo |
| --- | --- | --- | --- | --- |
| wos | Partição por recusa da proximidade ou do comprimento | contingencia | — | recusa_interface |
| wos | Fracionamento do intervalo temporal | contingencia | — | teto_retorno |
| wos | Idioma recusado | contingencia | — | recusa_interface |
| wos | Truncamento | revocacao | R4 | recuperacao_sementes |
| wos | Camada de precisão (três passos) | precisao | P1, P2, P3 (três variantes) | volume |
| scopus | Forma ampla, sem proximidade | revocacao | R2 | anatomia_da_perda |
| scopus | Sem limite de tipo documental | medicao | — | medicao |
| scopus | Redução por recusa da interface | contingencia | — | recusa_interface |
| scopus | Truncamento | revocacao | R4 | recuperacao_sementes |
| scopus | Camada de precisão (`SUBJAREA`) | precisao | P3 | volume |
| eric | Refinamento por cruzamento título × resumo | precisao | P2 | volume |
| eric | Camada 3 — descritores de artefato | revocacao | R1 | anatomia_da_perda |
| eric | Contingência — consultas curtas, sem agrupamento | revocacao | R3 | recuperacao_sementes |
| eric | Termos de `STR1` levados do título ao resumo (desmembrada da negação) | revocacao | R3 | anatomia_da_perda |
| eric | Negação do ruído por descritor (desmembrada) | precisao | P4 | volume |
| brapci | Partição — por comprimento ou pelo teto de 1.000 | contingencia | — | teto_retorno |
| brapci | Varredura da faceta 🟦 isolada | medicao | — | medicao |
| brapci | Partição por *Título* | medicao | — | medicao |

Tratamento dos casos do ERIC:
- **Consultas curtas.** O que muda a revocação é tirar a restrição de campo (R3). Executar
  sem agrupamento, uma consulta por par de termos, é a forma que essa ampliação toma no ERIC.
  A forma, específica da base, vai na `forma` da variante, com as consultas literais. A
  instrução 5 de `como_executar` ("passar à contingência das variantes") passa a remeter à
  escada de revocação.
- **Negação por descritor.** A variante atual junta dois ajustes. O primeiro amplia: leva ao
  resumo termos de `STR1` que hoje só se buscam no título (R3). O segundo limpa: nega os
  descritores ruidosos que essa ampliação traria (P4). Desmembrada, a ampliação dispara pela
  perda de sementes, e a negação só pelo volume que ela produzir, com a inspeção dos
  registros retirados que a P4 exige. A negação com `-` tem sustentação oficial no
  `adaptador.toml` do ERIC.
- **Limite de triagem fixado pelo ReT.** Passa a ser `capacidade_triagem` (decisão do
  pesquisador).

**D9 — Sem seção de especificidades por base.** O que é próprio de cada base já tem lugar,
conforme a natureza:
- o que a base faz: `[[sintaxe]]`, `[[regras_de_montagem]]` e `notas_sintaxe`, no
  adaptador;
- o que se decide fazer nela: `ressalvas`, `notas_execucao` e a `forma` de cada variante,
  na estratégia.

Uma seção genérica de especificidades misturaria as duas naturezas e serviria de atalho para
contornar a classificação: a variante que não coubesse na escada iria para lá sem classe,
sem disparo e sem a regra de medição. Ajuste que nenhum degrau descreve leva a degrau novo
na escada do protocolo, por emenda (ver Riscos).

## Risks / Trade-offs

- [A escada é única, e uma base pode precisar de um ajuste que ela não prevê] → o degrau
  novo entra na escada do protocolo, por emenda, e não na base.
- [Degrau com elemento `nao_verificado` passa na leitura] → admitido de propósito: a
  variante é prevista, não adotada. A §1 já mostra a situação, e a adoção passa pela
  medição.
- [A ordem da escada é juízo, não medida] → declarada como decisão no histórico; o
  indicador e a medição pelas sementes conferem cada degrau.
- [**BREAKING**: as quatro fontes deixam de ler] → a migração das quatro bases vai no mesmo
  bloco de tarefas da mudança do leitor.

## Migration Plan

Primeiro o protocolo (subseção e parâmetro) e a gramática; depois o leitor e a fonte; as
quatro `estrategia.toml` migradas no mesmo bloco; regenerar os procedimentos
(`busca gerar --gravar`), o catálogo e o relatório. Para reverter, o `git revert` do
conjunto, já que os procedimentos são saída de geração.
