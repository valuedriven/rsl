# Strings de busca — ERIC

<!-- Gerado por `python3 -m rsl buscas gerar --base eric --gravar` a partir da pasta da base (`[execucao] buscas`: adaptador.toml, sondagens.toml e estrategia.toml), do protocolo e do arquivo de sementes. Não editar: a edição à mão reprova em `buscas validar`. Selo do quadro: 4ddb5fe8f495a73d. -->

## 1. Estado de verificação da sintaxe e capacidades

| Elemento | Categoria | Situação | Fonte | Sondagem |
| :--- | :--- | :--- | :--- | :--- |
| Nomes de campo (`title`, `abstract`, `descriptor`, `educationlevel`, `language`, `publicationtype`, `pubyear`, `author`, `source`, `institution`, `sponsor`, `audience`, `assessment`, `law`, `location`, `e_yearadded`, `iesgrantcontractnum`) e filtros (`pubyearmin`, `pubyearmax`) | campos | Verificado em fonte oficial | painel *Advanced Search Tips* de `eric.ed.gov/?advanced` | — |
| Campos de casamento exato (`descriptorx`, `sourcex`, `locationx`, `lawx`, `assessmentx`) e prefixo `+` | campos | Verificado em fonte oficial; comportamento **não medido** | painel *Advanced Search Tips* de `eric.ed.gov/?advanced` | — |
| Prefixo de campo restringe de fato | campos | Verificado por medição (BD3/snd1-2026-11-26) | — | SND1 |
| Prefixo `abstract:` restringe ao resumo | campos | Verificado por medição (BD3/snd21-2026-11-26); a busca restrita ao resumo devolveu menos que a busca livre | — | SND21 |
| Parênteses para agrupamento | agrupamento | Verificado por medição (BD3/snd2-2026-11-26) | — | SND2 |
| Parênteses aplicam a condição externa ao grupo inteiro | agrupamento | Verificado por medição (BD3/snd25-2026-12-03); a SND17 ficou inconclusiva porque o controle usava `OR` fora de parênteses (BD3/snd17-2026-11-26), que a SND19 mostrou descartado (BD3/snd19-2026-11-26); a SND25 refaz a pergunta com termos distintos e controles sem `OR` plano | — | SND25 |
| Conjunção de grupos com `OR` na consulta da busca | agrupamento | Verificado por medição (BD3/snd26-2026-12-03); mediu as consultas da expressão retirada, que acrescentavam o grupo da prática ou do fator situacional, contra a da geral, pelo texto gerado: o grupo acrescentado tinha de restringir | — | SND26 |
| Parêntese em torno de um único termo | agrupamento | Verificado por medição (BD3/snd18-2026-11-26); o parêntese em torno de um termo não mudou o conjunto | — | SND18 |
| `OR` fora de parênteses | agrupamento | Verificado por medição (BD3/snd19-2026-11-26); a base descartou o `OR` acrescentado sem parênteses; nenhuma expressão usa essa forma | — | SND19 |
| Exigência de condição externa ao grupo | agrupamento | **Não verificado** (BD3/snd3-2026-11-26); o grupo com `OR` sozinho devolveu registros sem condição fora dele (BD3/snd3-2026-11-26); a exigência não se sustenta, e a composição não depende dela | — | SND3 |
| Campos diferentes num mesmo grupo | agrupamento | **Não verificado** (BD3/snd5-2026-11-26); a ERIC aceita campos diferentes na mesma disjunção: o teste devolveu registros (BD3/snd5-2026-11-26), e a regra de que devolveria zero não se sustenta | — | SND5 |
| `pubyearmin`/`pubyearmax` junto a um grupo | filtros | **Não verificado** (BD3/snd6-2026-11-26); os campos de ano na consulta não recortam como o filtro da página (BD3/snd6-2026-11-26); o recorte de ano é feito no filtro da página | — | SND6 |
| Filtro de data da página de resultados | filtros | **Não verificado** (BD3/snd27-2026-12-03); é o recorte de ano do procedimento (CE1, CE2); o filtro na consulta não recorta como ele (SND6, SND7) | — | SND27 |
| `pubyearmin`/`pubyearmax` ligados por `AND` em consulta sem parênteses | filtros | **Não verificado** (BD3/snd7-2026-11-26); no teste, o retorno sem o filtro da página foi maior que o do controle com o filtro (BD3/snd7-2026-11-26); o recorte de ano é feito no filtro da página | — | SND7 |
| Truncamento com `*` | truncamento | Verificado por medição (BD3/snd8-2026-11-26-2); o `*` não trunca no título; o zero do `ontolog*` é o aviso padrão de retorno zero, e a afirmação da skill `sondar-base` fica confirmada | — | SND8 |
| Mínimo de três letras antes do `*` | truncamento | **Não existe**; o `*` não trunca nesta base: o zero do `ontolog*` é o aviso padrão de retorno zero, não recusa; não há mínimo de letras a medir | resultado registrado (BD3/snd8-2026-11-26-2) | — |
| Derivação automática de radicais desativada, com casamento exato sem aspas | lematizacao | **Não verificado** (BD3/snd10-2026-12-03); a forma derivada devolveu retorno menor que o do singular (BD3/snd10-2026-12-03), o que não confirma a derivação automática; afirmado sem fonte na skill `auditoria-das-strings` até 2026-11-23 | — | SND10 |
| API pública de exportação | exportacao | **Não verificado** | — | sem sondagem: verificação documental, não sondagem: conferir na documentação oficial; afirmado sem fonte na skill `auditoria-das-strings` até 2026-11-23 |
| Lematização | lematizacao | **Não verificado** (BD3/snd10-2026-12-03); o plural devolveu o mesmo retorno do singular (BD3/snd10-2026-12-03), e os registros da consulta pelo singular trazem `Ontologies` nos títulos (BD3/snd8-2026-11-26-2); a declaração de número segue `explícito`, que não depende da lematização, e não se declara `pela lematização` | — | SND10 |
| Lematização de número em inglês | lematizacao | Verificado por medição (BD3/snd22-2026-12-03); mede o casamento de número pelo cruzamento dos títulos, que a SND10 não distingue de coincidência; sustenta a capacidade `numero` | — | SND22 |
| Lematização de número em locução entre aspas | lematizacao | Verificado por medição (BD3/snd23-2026-12-03); a SND22 mediu só termo simples sem aspas; a declaração `pela lematização` retira também o plural das locuções entre aspas | — | SND23 |
| Lematização de plural irregular em inglês | lematizacao | Verificado por medição (BD3/snd24-2026-12-03); a SND22 mediu só plural regular; a declaração `pela lematização` retira também o plural irregular declarado nas exceções | — | SND24 |
| Aspas como frase | frase | Verificado por medição (BD3/snd9-2026-11-26) | — | SND9 |
| Campo `descriptor` | vocabulario_controlado | **Não verificado** (BD3/snd11-2026-11-26); os três registros abertos de `descriptor:Thesauri` não traziam `Thesauri` entre os descritores (BD3/snd11-2026-11-26); o campo não se confirma | — | SND11 |
| Comprimento máximo da consulta | limite_consulta | Verificado por medição (BD3/snd12-2026-12-03); a consulta mais longa do procedimento foi aceita inteira; 1.400 é regra de bolso, mantida como teto, e consulta acima do comprimento medido vai à base sem verificação | — | SND12 |
| Negação com prefixo `-` | operadores | Verificado em fonte oficial; não medida | painel *Advanced Search Tips* de `eric.ed.gov/?advanced` | — |
| Negação com prefixo `-` antes de cada termo, sem prefixo de campo | negacao | Verificado em fonte oficial; não medida | painel *Advanced Search Tips* de `eric.ed.gov/?advanced` | — |
| Hífen como separador de palavras (`ontology-driven`, `e-learning`) | frase | Verificado por medição (BD3/snd13-2026-11-26); a forma com espaço e a hifenizada são buscas distintas, e a forma sem hífen nem espaço devolve menos | — | SND13 |
| Teto de retorno exibido | limite_retorno | Verificado por medição (BD3/snd14-2026-11-26); o último registro acessível ficou na posição 100.115, abaixo do retorno exibido | — | SND14 |
| Aviso da interface para retorno zero | limite_retorno | Verificado por medição (BD3/snd20-2026-11-26); todo retorno zero traz o mesmo aviso, inclusive o de um termo que não existe; o aviso não é recusa de sintaxe | — | SND20 |
| Teto de exportação por lote | limite_exportacao | Verificado por medição (BD3/snd15-2026-11-26); a interface oferece até 200 registros por lote; o teste exportou os 101 do retorno | — | SND15 |
| Controles `Include Synonyms` e `Include Dead terms` | vocabulario_controlado | **Não verificado** | — | sem sondagem: não localizados na interface; nenhuma expressão depende deles |
| Operador de proximidade | proximidade | **Não verificado** | — | sem sondagem: verificação documental antes de sondagem: o painel *Advanced Search Tips* não foi conferido quanto a proximidade; nenhuma expressão depende dele |
| Idioma do título e do resumo indexados | idioma_indexacao | Verificado por medição (BD3/snd16-2026-11-26); os registros lidos traziam título e resumo em inglês; os termos em inglês alcançam o documento em outro idioma | — | SND16 |

### Capacidades do adaptador

| Capacidade | Estado | Elemento | Sondagem |
| :--- | :--- | :--- | :--- |
| campo | medido | Prefixo de campo restringe de fato | SND1 |
| frase | medido | Aspas como frase | SND9 |
| truncamento | medido | Truncamento com `*` | SND8 |
| numero | medido | Lematização de número em inglês | SND22 |
| vocabulario_controlado | nao_verificado | Campo `descriptor` | SND11 |
| stemming | nao_verificado | Lematização | SND10 |
| filtros | nao_verificado | Filtro de data da página de resultados | SND27 |
| execucao | medido | Comprimento máximo da consulta | SND12 |
| particao | medido | Comprimento máximo da consulta | SND12 |
| negacao | documentado | Negação com prefixo `-` antes de cada termo, sem prefixo de campo | — |

---

## 2. Critérios de elegibilidade e sua implementação

| Critério | ID | Na consulta? | Como |
| :--- | :---: | :--- | :--- |
| Intervalo temporal — 2017 até a data de execução | CE1 / CE2 | **Localmente**, pelo ano do registro exportado | recorte aplicado localmente, pelo ano do registro exportado; a consulta e a página de resultados, sem filtro de data |
| Idiomas — português, inglês e espanhol | CE3 | **Não** | termos só em inglês; campo `language` não usado |
| Tipo documental e revisão por pares | CE4 / CE5 | **Não** | `Peer reviewed only` desmarcada; campo `publicationtype` não usado |
| Adequação temática — regra de inclusão | CE6 | Aproximado | EB4 é a conjunção das âncoras e não exige termo de prática (STR3) nem de fator situacional (STR4); a formalização e a presença de práticas ou fatores se decidem na triagem |
| Adequação temática — não pertinência e contra-escopo | CE6 | **Não** | exclusões temáticas manifestas na 2ª filtragem; aplicação integral na 3ª, com justificativa por ID |
| Domínio de aplicação educacional | CE7 / CE8 | **Sim**, por âncora | faceta 🟨 (FCT2) como grupo de palavras-raiz, em forma radical |
| Outros tipos documentais | CE9 | **Não** | 2ª filtragem |

---

## 3. Strings por faceta e declaração de cobertura

`STRn` é o identificador do protocolo e `#n` o número da string na composição. Mapa das facetas: **FCT1** 🟦 · **FCT2** 🟨 · **FCT3** 🟥 · **FCT4** 🟧.

### Declaração de cobertura

Declarada em `estrategia.toml` da pasta da base (`[execucao] buscas`), `[cobertura]`; conferida por `python3 -m rsl buscas validar`.

| Parâmetro | Valor |
| :--- | :--- |
| idiomas | FCT1: en; FCT2: en; FCT3: en; FCT4: en |
| plural | explícito |
| teto de caracteres | 1400 |
| derivações | morfologia e radical |

**Redução desta base.**

| Faceta | Termo fora da string | Motivo |
| :--- | :--- | :--- |
| FCT2 | teacher training | redução desta base |

### `STR1` — string `#1` — 🟦 FCT1 — Artefatos de representação e organização do conhecimento — **âncora obrigatória**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models")
```

### `STR1b` — string `#1b` — 🟦 FCT1 — Artefatos, subconjunto específico, no resumo

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies")
```

### `STR2` — string `#2` — 🟨 FCT2 — Domínio educacional — forma radical: palavras-raiz no resumo — **âncora obrigatória**

```
(abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track")
```

### `STR3` — string `#3` — 🟥 FCT3 — Práticas do processo de ensino-aprendizagem

```
(abstract:"instructional technique" OR abstract:"instructional techniques" OR abstract:"pedagogical practice" OR abstract:"pedagogical practices" OR abstract:"educational practice" OR abstract:"educational practices" OR abstract:"teaching method" OR abstract:"teaching methods" OR abstract:"teaching practice" OR abstract:"teaching practices" OR abstract:"instructional design" OR abstract:"educational method" OR abstract:"educational methods" OR abstract:"learning method" OR abstract:"learning methods" OR abstract:"active learning" OR abstract:"flipped classroom" OR abstract:"flipped classrooms" OR abstract:gamification OR abstract:"instructional practice" OR abstract:"instructional practices" OR abstract:"teaching technique" OR abstract:"teaching techniques" OR abstract:"teacher technique" OR abstract:"teacher techniques" OR abstract:"teaching activity" OR abstract:"teaching activities" OR abstract:"educational activity" OR abstract:"educational activities" OR abstract:"instructional activity" OR abstract:"instructional activities" OR abstract:"teacher activity" OR abstract:"teacher activities" OR abstract:"teaching intervention" OR abstract:"teaching interventions" OR abstract:"educational intervention" OR abstract:"educational interventions" OR abstract:"instructional intervention" OR abstract:"instructional interventions" OR abstract:"teacher intervention" OR abstract:"teacher interventions" OR abstract:"instructional method" OR abstract:"instructional methods" OR abstract:"educational strategy" OR abstract:"educational strategies" OR abstract:"instructional strategy" OR abstract:"instructional strategies" OR abstract:"teaching strategy" OR abstract:"teaching strategies" OR abstract:"learning strategy" OR abstract:"learning strategies" OR abstract:"problem-based learning" OR abstract:"project-based learning")
```

### `STR4` — string `#4` — 🟧 FCT4 — Fatores situacionais

```
(abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

---

## 4. Expressões e consultas operacionais

```
EB1 = #1 AND #2 AND #3 AND #4
EB2 = #1 AND #2 AND #3
EB3 = #1 AND #2 AND #4
EB4 = #1 AND #2                   (geral)
```

| Expressão | Execução |
| :--- | :--- |
| **EB4** | executar e exportar: é o corpus desta base |
| **EB1**, **EB2**, **EB3** | executar só para o teste de fidelidade da derivação |

### Como esta base exige a montagem

| Regra | Situação | Sondagem |
| :--- | :--- | :--- |
| a condição externa pode ser de campo, de texto livre ou outro grupo, antes ou depois | Verificado por medição (BD3/snd4-2026-11-26) | SND4 |
| sem truncamento nas expressões | Verificado por medição (BD3/snd8-2026-11-26-2) | SND8 |
| expressão composta sempre entre aspas | Verificado por medição (BD3/snd9-2026-11-26) | SND9 |

### EB1 (geral — as quatro facetas)

*Derivada localmente — executar apenas no teste de fidelidade.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT3 (🟥) AND FCT4 (🟧)

**Consulta 1a1 — artefato no título, parte 1 de 6**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional technique" OR abstract:"instructional techniques" OR abstract:"pedagogical practice" OR abstract:"pedagogical practices" OR abstract:"educational practice" OR abstract:"educational practices" OR abstract:"teaching method" OR abstract:"teaching methods" OR abstract:"teaching practice") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1a2 — artefato no título, parte 2 de 6**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"teaching practices" OR abstract:"instructional design" OR abstract:"educational method" OR abstract:"educational methods" OR abstract:"learning method" OR abstract:"learning methods" OR abstract:"active learning" OR abstract:"flipped classroom" OR abstract:"flipped classrooms" OR abstract:gamification) AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1a3 — artefato no título, parte 3 de 6**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional practice" OR abstract:"instructional practices" OR abstract:"teaching technique" OR abstract:"teaching techniques" OR abstract:"teacher technique" OR abstract:"teacher techniques" OR abstract:"teaching activity" OR abstract:"teaching activities" OR abstract:"educational activity") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1a4 — artefato no título, parte 4 de 6**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"educational activities" OR abstract:"instructional activity" OR abstract:"instructional activities" OR abstract:"teacher activity" OR abstract:"teacher activities" OR abstract:"teaching intervention" OR abstract:"teaching interventions" OR abstract:"educational intervention" OR abstract:"educational interventions") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1a5 — artefato no título, parte 5 de 6**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional intervention" OR abstract:"instructional interventions" OR abstract:"teacher intervention" OR abstract:"teacher interventions" OR abstract:"instructional method" OR abstract:"instructional methods" OR abstract:"educational strategy" OR abstract:"educational strategies" OR abstract:"instructional strategy") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1a6 — artefato no título, parte 6 de 6**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional strategies" OR abstract:"teaching strategy" OR abstract:"teaching strategies" OR abstract:"learning strategy" OR abstract:"learning strategies" OR abstract:"problem-based learning" OR abstract:"project-based learning") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1b1 — termo específico no resumo, parte 1 de 4**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional technique" OR abstract:"instructional techniques" OR abstract:"pedagogical practice" OR abstract:"pedagogical practices" OR abstract:"educational practice" OR abstract:"educational practices" OR abstract:"teaching method" OR abstract:"teaching methods" OR abstract:"teaching practice" OR abstract:"teaching practices" OR abstract:"instructional design" OR abstract:"educational method" OR abstract:"educational methods" OR abstract:"learning method" OR abstract:"learning methods" OR abstract:"active learning" OR abstract:"flipped classroom" OR abstract:"flipped classrooms") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1b2 — termo específico no resumo, parte 2 de 4**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:gamification OR abstract:"instructional practice" OR abstract:"instructional practices" OR abstract:"teaching technique" OR abstract:"teaching techniques" OR abstract:"teacher technique" OR abstract:"teacher techniques" OR abstract:"teaching activity" OR abstract:"teaching activities" OR abstract:"educational activity" OR abstract:"educational activities" OR abstract:"instructional activity" OR abstract:"instructional activities" OR abstract:"teacher activity" OR abstract:"teacher activities" OR abstract:"teaching intervention" OR abstract:"teaching interventions") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1b3 — termo específico no resumo, parte 3 de 4**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"educational intervention" OR abstract:"educational interventions" OR abstract:"instructional intervention" OR abstract:"instructional interventions" OR abstract:"teacher intervention" OR abstract:"teacher interventions" OR abstract:"instructional method" OR abstract:"instructional methods" OR abstract:"educational strategy" OR abstract:"educational strategies" OR abstract:"instructional strategy" OR abstract:"instructional strategies" OR abstract:"teaching strategy" OR abstract:"teaching strategies" OR abstract:"learning strategy" OR abstract:"learning strategies") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 1b4 — termo específico no resumo, parte 4 de 4**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"problem-based learning" OR abstract:"project-based learning") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

### EB2 (específica — modelos e ontologias que representam práticas do processo de ensino-aprendizagem)

*Derivada localmente — executar apenas no teste de fidelidade.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT3 (🟥)

**Consulta 2a1 — artefato no título, parte 1 de 3**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional technique" OR abstract:"instructional techniques" OR abstract:"pedagogical practice" OR abstract:"pedagogical practices" OR abstract:"educational practice" OR abstract:"educational practices" OR abstract:"teaching method" OR abstract:"teaching methods" OR abstract:"teaching practice" OR abstract:"teaching practices" OR abstract:"instructional design" OR abstract:"educational method" OR abstract:"educational methods" OR abstract:"learning method" OR abstract:"learning methods" OR abstract:"active learning" OR abstract:"flipped classroom" OR abstract:"flipped classrooms" OR abstract:gamification OR abstract:"instructional practice" OR abstract:"instructional practices" OR abstract:"teaching technique" OR abstract:"teaching techniques" OR abstract:"teacher technique")
```

**Consulta 2a2 — artefato no título, parte 2 de 3**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"teacher techniques" OR abstract:"teaching activity" OR abstract:"teaching activities" OR abstract:"educational activity" OR abstract:"educational activities" OR abstract:"instructional activity" OR abstract:"instructional activities" OR abstract:"teacher activity" OR abstract:"teacher activities" OR abstract:"teaching intervention" OR abstract:"teaching interventions" OR abstract:"educational intervention" OR abstract:"educational interventions" OR abstract:"instructional intervention" OR abstract:"instructional interventions" OR abstract:"teacher intervention" OR abstract:"teacher interventions" OR abstract:"instructional method" OR abstract:"instructional methods" OR abstract:"educational strategy" OR abstract:"educational strategies" OR abstract:"instructional strategy")
```

**Consulta 2a3 — artefato no título, parte 3 de 3**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional strategies" OR abstract:"teaching strategy" OR abstract:"teaching strategies" OR abstract:"learning strategy" OR abstract:"learning strategies" OR abstract:"problem-based learning" OR abstract:"project-based learning")
```

**Consulta 2b1 — termo específico no resumo, parte 1 de 2**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"instructional technique" OR abstract:"instructional techniques" OR abstract:"pedagogical practice" OR abstract:"pedagogical practices" OR abstract:"educational practice" OR abstract:"educational practices" OR abstract:"teaching method" OR abstract:"teaching methods" OR abstract:"teaching practice" OR abstract:"teaching practices" OR abstract:"instructional design" OR abstract:"educational method" OR abstract:"educational methods" OR abstract:"learning method" OR abstract:"learning methods" OR abstract:"active learning" OR abstract:"flipped classroom" OR abstract:"flipped classrooms" OR abstract:gamification OR abstract:"instructional practice" OR abstract:"instructional practices" OR abstract:"teaching technique" OR abstract:"teaching techniques" OR abstract:"teacher technique" OR abstract:"teacher techniques" OR abstract:"teaching activity" OR abstract:"teaching activities" OR abstract:"educational activity" OR abstract:"educational activities" OR abstract:"instructional activity" OR abstract:"instructional activities" OR abstract:"teacher activity")
```

**Consulta 2b2 — termo específico no resumo, parte 2 de 2**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"teacher activities" OR abstract:"teaching intervention" OR abstract:"teaching interventions" OR abstract:"educational intervention" OR abstract:"educational interventions" OR abstract:"instructional intervention" OR abstract:"instructional interventions" OR abstract:"teacher intervention" OR abstract:"teacher interventions" OR abstract:"instructional method" OR abstract:"instructional methods" OR abstract:"educational strategy" OR abstract:"educational strategies" OR abstract:"instructional strategy" OR abstract:"instructional strategies" OR abstract:"teaching strategy" OR abstract:"teaching strategies" OR abstract:"learning strategy" OR abstract:"learning strategies" OR abstract:"problem-based learning" OR abstract:"project-based learning")
```

### EB3 (específica — artefatos que formalizam os fatores situacionais do domínio educacional)

*Derivada localmente — executar apenas no teste de fidelidade.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT4 (🟧)

**Consulta 3a — artefato no título**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

**Consulta 3b — termo específico no resumo**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track") AND (abstract:"situational factor" OR abstract:"situational factors" OR abstract:"interfering factor" OR abstract:"interfering factors" OR abstract:"educational environment" OR abstract:"educational environments" OR abstract:"educational context" OR abstract:"educational contexts" OR abstract:"learning context" OR abstract:"learning contexts" OR abstract:"contextual factor" OR abstract:"contextual factors" OR abstract:"learning environment" OR abstract:"learning environments")
```

### EB4 (geral — as duas âncoras, sem exigir prática nem fator situacional)

*Executada e exportada nesta base.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨)

**Consulta 4a — artefato no título**

```
(title:"controlled vocabulary" OR title:"controlled vocabularies" OR title:taxonomy OR title:taxonomies OR title:ontology OR title:ontologies OR title:"knowledge representation" OR title:"knowledge representations" OR title:"knowledge organization" OR title:"conceptual model" OR title:"conceptual models" OR title:"meta-model" OR title:"meta-models") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track")
```

**Consulta 4b — termo específico no resumo**

```
(abstract:"controlled vocabulary" OR abstract:"controlled vocabularies") AND (abstract:teaching OR abstract:education OR abstract:school OR abstract:"language instruction" OR abstract:"pedagogical content knowledge" OR abstract:"learning path" OR abstract:educational OR abstract:"learning track")
```

---

## 5. Conjunto-semente e procedimento de recuperação das sementes

Esperadas nesta base, conforme o protocolo. Estado de conferência e indexação declarada (`bases`) no arquivo de sementes (`[protocolo] sementes`); recuperação medida por `python3 -m rsl indicadores medir --recuperacao`.

| # | Estudo | DOI ou identificador | Observação |
| :---: | :--- | :--- | :--- |
| SE5 | Iatrellis, Kameas & Fitsilis (2019) | `10.1007/s10639-019-09877-4` | — |
| SE6 | Chimalakonda & Nori (2020) | `10.1186/s40561-020-00135-6` | — |
| SE9 | Ferreira, Martinsone & Talić (2020) | `10.2478/jtes-2020-0003` | — |
| SE12 | King, Poekert & Pierre (2023) | `10.1080/19415257.2023.2248478` | — |
| SE13 | Hickey & Riddle (2024) | `10.1080/13603116.2023.2259906` | — |

**Procedimento.** *Etapa 1:* buscar o título entre aspas, sem recorte temporal e sem as expressões; semente não indexada sai do denominador e se registra no campo `bases` do arquivo de sementes. *Etapa 2:* `indicadores medir --recuperacao` procura a semente na exportação de EB4 pelo DOI e pelo título, sem reexecutar a busca.

**Limiar de recuperação das sementes** (`limiar_recuperacao_sementes`, `python3 -m rsl projeto mostrar --configuracao`), sobre a união das bases. A recuperação por base indica qual base e qual faceta falharam.

---

## 6. Instruções de execução, exportação, registro, variantes e ressalvas

- Execução: particionada
- **Fidelidade:** divergência acima de `divergencia_fidelidade` (`python3 -m rsl projeto mostrar --configuracao`) entre EB1/EB2/EB3 executadas e derivadas reprova a derivação.
- **Retorno zero:** EB4 = 0 é defeito de execução até prova em contrário; contagem derivada próxima de zero exige execução direta antes do relato.

Toda expressão é executada como duas consultas de campo único — `STR1` no título e `STR1b` no resumo —, ambas com a faceta 🟨 como grupo externo, unidas por deduplicação. Cada consulta fica dentro do teto de caracteres da declaração de cobertura; acima dele, a expressão se parte mantendo o grupo 🟦 íntegro, sem retirar termo, e as partes se unem por deduplicação.

### Como executar

1. Executar as consultas de EB4, na ordem em que aparecem acima, e exportar cada uma em arquivo próprio, `eric_<consulta>.ris` (`eric_4a1.ris`, …), em `tmp/`, fora do controle de versão: o registro importa o arquivo para a coleção da execução no Zotero. A exportação aceita até 200 registros por lote (BD3/snd15-2026-11-26): consulta com retorno acima disso exige mais de uma exportação.
2. Não aplicar filtro de data na consulta nem na página, e anotar o retorno sem filtro: o recorte de CE1/CE2 é aplicado localmente, pelo ano do registro exportado.
3. Importar as execuções, uma por arquivo: `python3 -m rsl buscas importar --base eric --expressao EB4 --arquivo <arquivo> --retorno <n> --sem-filtro` (a ERIC se executa sem filtro); rodar `expressoes contar`. O retorno da base é a união deduplicada, nunca a soma: o número que vai às contagens da busca é o dos únicos, com o bruto ao lado.
4. Medir a recuperação das sementes (seção 5). Abaixo do limiar de recuperação das sementes (`limiar_recuperacao_sementes`, `python3 -m rsl projeto mostrar --configuracao`), subir a escada de revocação das variantes previstas (seção 6).

### Variantes previstas

Orientação geral do protocolo: Revocação. Ordem pela escada de ajuste e regra de decisão do protocolo ("Objetivos da pesquisa e nível de revocação"); a ordem de declaração na fonte não a altera.

#### Revocação

##### R1 (Descritores do vocabulário controlado em disjunção com os termos livres): Descritores de artefato

- **Disparo:** a anatomia da perda (`python3 -m rsl indicadores diagnosticar --recuperacao`) atribui a perda de sementes ao que este degrau ajusta, com a recuperação abaixo de `limiar_recuperacao_sementes` (`python3 -m rsl projeto mostrar --configuracao`). Na ERIC, o estudo que trata do artefato sem o nomear no título nem no resumo.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

A consulta abaixo. Antes do uso, sondar cada descritor nas formas `descriptor:` e `descriptorx:` e registrar os retornos.

```
(descriptor:Thesauri OR descriptor:Indexing OR descriptor:Metadata OR descriptor:"Knowledge Representation") AND (abstract:education OR abstract:educational OR abstract:learning OR abstract:teaching OR abstract:learner OR abstract:learners)
```

##### R3 (Ampliar o campo: título → título, resumo e palavras-chave → todos os campos): Consultas curtas, sem agrupamento

- **Disparo:** recuperação das sementes da união abaixo de `limiar_recuperacao_sementes` (`python3 -m rsl projeto mostrar --configuracao`), com o volume da filtragem dentro de `capacidade_filtragem`. Na ERIC, a recuperação reprovada na busca por campo.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Executar todas as consultas abaixo, sem filtro de data, exportar e deduplicar em conjunto; o recorte de CE1/CE2 se aplica localmente, pelo ano do registro exportado. Não reproduzem EB4; a adoção exige também a recomposição de FCT1 AND FCT2 com `AND` entre um termo de cada faceta.

| # | Consulta | # | Consulta |
| :---: | :--- | :---: | :--- |
| 1 | `"knowledge representation"` | 2 | `"knowledge organization"` |
| 3 | `"knowledge organization system"` | 4 | `"knowledge organization systems"` |
| 5 | `"controlled vocabulary"` | 6 | `"controlled vocabularies"` |
| 7 | `thesaurus` | 8 | `thesauri` |
| 9 | `"classification scheme"` | 10 | `"classification schemes"` |
| 11 | `"metadata schema"` | 12 | `"metadata schemas"` |
| 13 | `"ontology engineering"` | 14 | `"ontology development"` |
| 15 | `"ontology design pattern"` | 16 | `"ontology-based knowledge representation"` |
| 18 | `ontology AND "learning object"` | 20 | `ontology AND "learning analytics"` |
| 21 | `ontology AND "learning design"` | 22 | `ontology AND "instructional design"` |
| 23 | `ontology AND "teaching methods"` | 24 | `ontology AND "situational factors"` |
| 25 | `ontology AND "educational context"` | 26 | `ontologies AND "learning object"` |
| 28 | `ontologies AND "learning analytics"` | 29 | `ontologies AND "learning design"` |
| 30 | `ontologies AND "instructional design"` | 35 | `"domain model" AND education` |
| 39 | `"ontological engineering"` | | |

##### R3 (Ampliar o campo: título → título, resumo e palavras-chave → todos os campos): Termos de `STR1` levados do título ao resumo

- **Disparo:** a anatomia da perda (`python3 -m rsl indicadores diagnosticar --recuperacao`) atribui a perda de sementes ao que este degrau ajusta, com a recuperação abaixo de `limiar_recuperacao_sementes` (`python3 -m rsl projeto mostrar --configuracao`).
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Levar ao resumo termos de `STR1` hoje restritos ao título.

#### Precisão

##### P2 (Restringir o campo de uma faceta âncora): Refinamento por cruzamento título × resumo

- **Disparo:** volume da filtragem acima de `capacidade_filtragem` (`python3 -m rsl projeto mostrar --configuracao`; indicador `volume_filtragem` de `python3 -m rsl indicadores gerar`), com a recuperação das sementes da união aprovada. Na ERIC, o volume se lê no retorno da 4a.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Substituir a 4a pelas consultas abaixo, executando cada uma sem filtro de data; registrar o retorno. O recorte de CE1/CE2 se aplica localmente, pelo ano do registro exportado.

| # | Consulta |
| :---: | :--- |
| X2 | `title:ontology AND abstract:"learning object"` |
| X3 | `title:ontology AND abstract:"instructional design"` |
| X4 | `title:ontology AND abstract:"learning design"` |
| X6 | `title:ontologies AND abstract:"learning object"` |
| X7 | `title:ontologies AND abstract:"instructional design"` |
| X8 | `title:ontologies AND abstract:"learning design"` |
| X14 | `title:"domain model" AND abstract:"learning object"` |
| X15 | `title:"domain model" AND abstract:"instructional design"` |
| X16 | `title:"domain model" AND abstract:"learning design"` |

##### P4 (Negar o ruído com `NOT`): Negação do ruído por descritor

- **Disparo:** volume da filtragem acima de `capacidade_filtragem` (`python3 -m rsl projeto mostrar --configuracao`; indicador `volume_filtragem` de `python3 -m rsl indicadores gerar`), com a recuperação das sementes da união aprovada. Na ERIC, o volume trazido pela ampliação de `STR1` ao resumo.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.
- **Inspeção:** antes da adoção, listar e inspecionar os registros que a negação retira.

`-descriptor:"…"`, testando um a um, antes do uso: `Educational Research`, `Research Methodology`, `Epistemology`, `Qualitative Research`.

### Ressalvas

1. Todos os termos são **termos livres**; não apresentar as expressões como compostas de descritores ERIC.
2. Alterar as expressões exige repetir as sondagens pertinentes da seção 1.
3. No relato, declarar a assimetria de campo em relação à Scopus: aqui a faceta 🟦 vai ao título, e as palavras-chave correspondem ao campo controlado `descriptor`.

---

## 7. Sondagens pendentes e registradas

### Sondagens registradas

Uma linha por sondagem com resultado registrado vigente, no bloco de resultados de `sondagens.toml` da pasta da base (`[execucao] buscas`). O roteiro completo de uma delas, para refazê-la, sai impresso, sem gravar, por `python3 -m rsl buscas sondar --base eric --sondagem SNDn`.

| Sondagem | Objetivo | Leitura | Conclusão | Estado | Citação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SND1 | saber se `title:` restringe a busca ao título, em vez de ser ignorado | 1 | o prefixo de campo restringe ao título | Verificado por medição | (BD3/snd1-2026-11-26) |
| SND2 | saber se um grupo entre parênteses com `OR` é aceito e alarga o retorno | 1 | os parênteses agrupam | Verificado por medição | (BD3/snd2-2026-11-26) |
| SND3 | saber se um grupo com `OR` sem condição fora dele devolve zero | 2 | a regra não se confirma; levar ao pesquisador antes de mudar a composição | Não verificado | (BD3/snd3-2026-11-26) |
| SND4 | saber que formas de condição externa satisfazem o grupo | 1 | a condição externa pode ser de campo, de texto livre ou outro grupo, antes ou depois | Verificado por medição | (BD3/snd4-2026-11-26) |
| SND5 | saber se `title:` e `abstract:` na mesma disjunção devolvem zero | 2 | a regra não se confirma; levar ao pesquisador antes de mudar as consultas de campo | Não verificado | (BD3/snd5-2026-11-26) |
| SND6 | saber se `pubyearmin`/`pubyearmax` ao lado de um grupo devolvem zero | 2 | a regra não se confirma; levar ao pesquisador | Não verificado | (BD3/snd6-2026-11-26) |
| SND7 | saber se o filtro de ano na consulta sem parênteses recorta como o filtro de data da página | 2 | o filtro de ano na consulta não equivale ao da página; levar ao pesquisador | Não verificado | (BD3/snd7-2026-11-26) |
| SND8 | saber se o `*` trunca e com quantas letras antes dele | 2 | o `*` não trunca no campo título | Verificado por medição | (BD3/snd8-2026-11-26-2) |
| SND9 | saber se as aspas exigem a sequência exata das palavras | 1 | as aspas exigem a sequência exata; a expressão composta vai entre aspas | Verificado por medição | (BD3/snd9-2026-11-26) |
| SND10 | saber se a ERIC casa a forma singular com a plural, ou uma palavra com as derivadas, sem que a consulta as traga | 2 | pode haver lematização; levar ao pesquisador antes de declarar `pela lematização` | Não verificado | (BD3/snd10-2026-12-03) |
| SND11 | saber se `descriptor:` busca no descritor do tesauro ERIC e se difere de `descriptorx:` | 2 | não se confirma o campo `descriptor`; levar ao pesquisador | Não verificado | (BD3/snd11-2026-11-26) |
| SND12 | saber se a consulta mais longa do procedimento é aceita inteira | 1 | a base aceita ao menos o comprimento da consulta mais longa, que fica no resultado registrado; acima dele, o comprimento segue sem verificação | Verificado por medição | (BD3/snd12-2026-12-03) |
| SND13 | saber se o hífen separa palavras, de modo que `e-learning` case `e learning` | 2 | o hífen não separa palavras: forma hifenizada e forma separada são buscas distintas | Verificado por medição | (BD3/snd13-2026-11-26) |
| SND14 | saber se a ERIC exibe e deixa percorrer o retorno inteiro de uma busca larga | 2 | há teto de retorno exibido, na posição anotada | Verificado por medição | (BD3/snd14-2026-11-26) |
| SND15 | saber quantos registros a ERIC exporta de uma vez | 1 | não há teto de exportação até esse tamanho | Verificado por medição | (BD3/snd15-2026-11-26) |
| SND16 | saber se o registro de documento em português ou espanhol traz título e resumo em inglês, buscáveis pelos termos da string | 1 | a ERIC indexa em inglês o documento em outro idioma; os termos só em inglês o alcançam | Verificado por medição | (BD3/snd16-2026-11-26) |
| SND17 | distinguir se os parênteses são honrados — com a condição externa aplicada ao grupo inteiro — ou se a base avalia a expressão da esquerda para a direita, ignorando-os | 3 | não se distingue o efeito dos parênteses; levar ao pesquisador | Não verificado | (BD3/snd17-2026-11-26) |
| SND18 | saber se um parêntese redundante, em torno de um único termo, muda o conjunto devolvido | 1 | o parêntese em torno de um termo não muda o conjunto nessa forma | Verificado por medição | (BD3/snd18-2026-11-26) |
| SND19 | saber se um `OR` acrescentado no fim de uma consulta sem parênteses amplia o conjunto | 1 | a base descarta o `OR` fora de parênteses: a forma plana não amplia o conjunto, os parênteses são honrados e a composição não usa a forma plana | Verificado por medição | (BD3/snd19-2026-11-26) |
| SND20 | saber se a interface exibe o mesmo aviso para todo retorno zero, inclusive o de um termo que não existe | 1 | o aviso é o padrão do retorno zero, não recusa de sintaxe; o zero do `ontolog*` não indica que o `*` foi recusado | Verificado por medição | (BD3/snd20-2026-11-26) |
| SND21 | saber se `abstract:` restringe a busca ao resumo, em vez de ser ignorado | 1 | o prefixo `abstract:` restringe ao resumo | Verificado por medição | (BD3/snd21-2026-11-26) |
| SND22 | saber se a base casa a forma singular com a plural em inglês, sem que a consulta traga as duas formas | 1 | a base casa singular e plural em inglês: o número é lematizado, e o plural explícito não acrescenta recall | Verificado por medição | (BD3/snd22-2026-12-03) |
| SND23 | saber se a base casa a forma singular com a plural numa locução entre aspas em inglês, sem que a consulta traga as duas formas | 1 | a base casa singular e plural em inglês dentro das aspas: o plural explícito da locução não acrescenta recall | Verificado por medição | (BD3/snd23-2026-12-03) |
| SND24 | saber se a base casa a forma singular com o plural irregular em inglês, sem que a consulta traga as duas formas | 2 | a base não casa singular e plural irregular: o plural irregular explícito é necessário | Verificado por medição | (BD3/snd24-2026-12-03) |
| SND25 | saber se um grupo entre parênteses com `OR` de termos distintos é honrado como grupo, com a condição externa aplicada aos dois membros, ou se a base ignora os parênteses | 1 | os parênteses são honrados: o `OR` de termos distintos alarga o grupo, e a condição externa se aplica aos dois membros | Verificado por medição | (BD3/snd25-2026-12-03) |
| SND26 | saber se, na consulta da busca, o grupo da prática e o do fator situacional restringem a consulta das duas âncoras, isto é, se a conjunção de três grupos com `OR` é avaliada como composta | 1 | a consulta da busca é avaliada como conjunção de grupos: o grupo acrescentado restringe | Verificado por medição | (BD3/snd26-2026-12-03) |
| SND27 | saber se o filtro de data da página de resultados recorta o retorno ao intervalo 2017–2026 pelo ano de publicação | 3 | não se distingue o efeito do filtro; levar ao pesquisador | Não verificado | (BD3/snd27-2026-12-03) |
