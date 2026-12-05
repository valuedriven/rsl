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

**D2 — Escada proposta** (redação inicial; ordem e conteúdo são do pesquisador, revistos na
tarefa 1.2):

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

**D4 — Capacidade sem padrão.** `capacidade_triagem` não entra em `[padroes]`: é decisão de
método, e um padrão no `config.toml` a esconderia. Sem linha, o indicador sai `não medido`, e
variante de precisão reprova.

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

**D7 — Valor recomendado de `capacidade_triagem`: 3000.** É uma recomendação, e o valor é
decisão do pesquisador. Premissas:
- 1ª filtragem por título com dois revisores independentes e classificação auxiliar por LLM
  (plano §3.3, decisão 5);
- de 20 a 30 segundos por título e revisor. É uma suposição de ritmo, não conferida em
  literatura: dá de 17 a 25 horas por revisor;
- comporta o cronograma comprimido e deixa folga sobre o volume atual da EB4, para subir a
  escada de revocação, sem comportar a sonda EB5 inteira, que exigiria seleção.

**D8 — Migração das variantes atuais** (proposta, conferida pelo pesquisador na tarefa 4.1):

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
| eric | Negação do ruído por descritor | precisao | P4 | volume |
| brapci | Partição — por comprimento ou pelo teto de 1.000 | contingencia | — | teto_retorno |
| brapci | Varredura da faceta 🟦 isolada | medicao | — | medicao |
| brapci | Partição por *Título* | medicao | — | medicao |

Casos que pedem juízo do pesquisador na migração:
- a "Contingência" do ERIC, que hoje se chama contingência mas responde a falha de
  recuperação;
- a "Negação" do ERIC, cujo disparo atual não é volume;
- o "limite de triagem fixado pelo ReT" do ERIC, que passa a ser `capacidade_triagem`.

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
