# Strings de busca — Scopus

<!-- Gerado por `python3 -m rsl buscas gerar --base scopus --gravar` a partir da pasta da base (`[execucao] buscas`: adaptador.toml, sondagens.toml e estrategia.toml), do protocolo e do arquivo de sementes. Não editar: a edição à mão reprova em `buscas validar`. Selo do quadro: f36d5df40f6e9014. -->

## 1. Estado de verificação da sintaxe e capacidades

| Elemento | Categoria | Situação | Fonte | Sondagem |
| :--- | :--- | :--- | :--- | :--- |
| `TITLE-ABS-KEY()` | campos | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| Restrição por DOI: `DOI(<DOI>)` | campos | Verificado em fonte oficial; código `DOI` na tabela de códigos de campo da busca avançada: `DOI(10.1007/s00202-004-0261-3)` devolve o documento com esse DOI (https://www.elsevier.support/scopus/answer/how-can-i-best-use-the-advanced-search, atualizada em 2026-08-24, consultada em 2026-11-26); é a forma da restrição por DOI do diagnóstico da perda. O agrupamento de vários `DOI()` por `OR` não está medido | Elsevier, *How can I best use the Advanced search?* (Scopus Support Center) | — |
| `PUBYEAR >`, `<`, `=` | filtros | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| `LANGUAGE()` | filtros | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| `DOCTYPE()` com os códigos `ar`, `re`, `cp`, `ch`, `bk`, `ed`, `le`, `no`, `sh` | filtros | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| `SRCTYPE()` com `j`, `b`, `k`, `p`, `r`, `d` | filtros | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| `OPENACCESS(0` ou `1)` | filtros | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| `AND`, `OR`, `AND NOT`; precedência `OR` → `AND` → `AND NOT` | operadores | Verificado em fonte oficial; a precedência muda em 2026 | Elsevier, *Scopus Search API — search tips* | — |
| Truncamento `*` e `?`, mínimo de 3 caracteres antes do curinga | truncamento | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| Proximidade `W/n` e `PRE/n` | proximidade | Verificado em fonte oficial; `W/5` medido só entre os grupos inteiros das âncoras (BD2/sd2-2026-12-03) | Elsevier, *Scopus Search API — search tips* | — |
| `W/5` entre os grupos inteiros das duas âncoras | proximidade | Verificado por medição (BD2/sd2-2026-12-03); recusa leva à variante "Redução por recusa da interface" | — | SD2 |
| `{}` frase exata *versus* `""` frase aproximada | frase | Verificado em fonte oficial | Elsevier, *Scopus Search API — search tips* | — |
| Curinga `*` dentro de `""` | truncamento | Verificado por medição (BD2/sd8-2026-11-25); afirmado sem fonte na skill `auditoria-das-strings` até 2026-11-23: a frase aproximada admite truncamento; conferir também na documentação oficial | — | SD8 |
| Curinga `*` dentro de `{}` | truncamento | Verificado por medição (BD2/sd9-2026-11-25); afirmado sem fonte na skill `auditoria-das-strings` até 2026-11-23: a frase exata não admite truncamento; conferir também na documentação oficial | — | SD9 |
| Limite de operadores por consulta | limite_consulta | Verificado por medição (BD2/sd4-2026-12-03); não documentado; a consulta de EB4, com 104 operadores, é aceita; o limite não foi medido | — | SD4 |
| Comprimento máximo da consulta | limite_consulta | Verificado por medição (BD2/sd4-2026-12-03); a consulta de EB4, com 2.655 caracteres, é aceita; o máximo não foi medido; a maior consulta executável é medida por `python3 -m rsl buscas validar`, no relato do teto de caracteres | — | SD4 |
| Lematização do plural entre `""`, em inglês | lematizacao | Verificado por medição (BD2/sd3-2026-11-25); as aspas casam singular e plural; medido só em `"conceptual model"` | — | SD3 |
| Lematização do plural entre `""`, em português | lematizacao | Verificado por medição (BD2/sd11-2026-11-25); as aspas não casam o plural; plural explícito necessário; medido só em `"modelo conceitual"` | — | SD11 |
| Lematização do plural entre `""`, em espanhol | lematizacao | Verificado por medição (BD2/sd12-2026-11-25); as aspas não casam o plural; plural explícito necessário; medido só em `"modelo conceptual"` | — | SD12 |
| Tratamento de diacríticos | idioma_indexacao | Verificado por medição (BD2/sd5-2026-11-25); medido só em `"educação"`/`"educacao"`, entre aspas; as strings trazem só a grafia acentuada | — | SD5 |
| Teto de retorno exibido | limite_retorno | Verificado por medição (BD2/sd6-2026-11-25); a navegação chega só ao registro 2.000; a exportação não fica limitada a ele (BD2/sd7-2026-11-25) | — | SD6 |
| Teto de exportação por lote | limite_exportacao | Verificado por medição (BD2/sd7-2026-11-25); lote de 6.625 registros aceito, igual ao retorno; teto acima disso não medido; conferir na interface antes de exportar | — | SD7 |
| Parênteses para agrupamento | agrupamento | Verificado por medição (BD2/sd1-2026-11-25-2) | — | SD1 |
| Vocabulário controlado de assunto | vocabulario_controlado | **Não verificado** | — | sem sondagem: verificação documental: os termos de indexação da Scopus não foram conferidos; nenhuma expressão depende deles |
| Exportação em RIS com todos os campos | exportacao | Verificado por medição (BD2/sd7-2026-11-25) | — | SD7 |

Todas as facetas vão entre parênteses explícitos; nenhuma expressão depende da ordem implícita de avaliação.

### Capacidades do adaptador

| Capacidade | Estado | Elemento | Sondagem |
| :--- | :--- | :--- | :--- |
| campo | documentado | `TITLE-ABS-KEY()` | — |
| frase | documentado | `{}` frase exata *versus* `""` frase aproximada | — |
| truncamento | documentado | Truncamento `*` e `?`, mínimo de 3 caracteres antes do curinga | — |
| numero | medido | Lematização do plural entre `""`, em inglês | SD3 |
| vocabulario_controlado | nao_verificado | Vocabulário controlado de assunto | — |
| filtros | documentado | `PUBYEAR >`, `<`, `=` | — |
| execucao | medido | Comprimento máximo da consulta | SD4 |

---

## 2. Critérios de elegibilidade e sua implementação

| Critério | ID | Na consulta? | Como |
| :--- | :---: | :--- | :--- |
| Intervalo temporal — 2017 até a data de execução | CE1 / CE2 | **Sim** | `AND PUBYEAR > 2016 AND PUBYEAR < 2027` |
| Idiomas — português, inglês e espanhol | CE3 | **Sim** | `AND (LANGUAGE(portuguese) OR LANGUAGE(english) OR LANGUAGE(spanish))` |
| Tipo documental | CE4 / CE5 | **Sim** | `AND (DOCTYPE(ar) OR DOCTYPE(re) OR DOCTYPE(cp) OR DOCTYPE(ch))` |
| Adequação temática — regra de inclusão | CE6 | Aproximado | EB4 exige termo de prática (STR3) ou de fator situacional (STR4); a formalização se decide na triagem |
| Adequação temática — não pertinência e contra-escopo | CE6 | **Não** | exclusões temáticas manifestas na 2ª filtragem; aplicação integral na 3ª, com justificativa por ID |
| Domínio de aplicação educacional | CE7 / CE8 | **Sim**, por âncora | faceta 🟨 (FCT2) nas cinco expressões |
| Outros tipos documentais | CE9 | **Não** | 2ª filtragem |

---

## 3. Strings por faceta e declaração de cobertura

`STRn` é o identificador do protocolo e `#n` o número da string na composição. Mapa das facetas: **FCT1** 🟦 · **FCT2** 🟨 · **FCT3** 🟥 · **FCT4** 🟧.

### Declaração de cobertura

Declarada em `estrategia.toml` da pasta da base (`[execucao] buscas`), `[cobertura]`; conferida por `python3 -m rsl buscas validar`.

| Parâmetro | Valor |
| :--- | :--- |
| idiomas | FCT1: pt, en, es; FCT2: pt, en, es; FCT3: pt, en, es; FCT4: pt, en, es |
| plural | explícito |
| teto de caracteres | nenhum |
| derivações | morfologia |

### `STR1` — string `#1` — 🟦 FCT1 — Artefatos de representação e organização do conhecimento — **âncora obrigatória**

```
TITLE-ABS-KEY("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "ontology" OR "ontologies" OR "classification system" OR "classification systems" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos")
```

### `STR2` — string `#2` — 🟨 FCT2 — Domínio educacional — **âncora obrigatória**

```
TITLE-ABS-KEY("ensino-aprendizagem" OR "ensino" OR "educação" OR "escola" OR "escolas" OR "pedagogia" OR "pedagogias" OR "aprendizagem escolar" OR "formação de professores" OR "formação docente" OR "educacional" OR "educacionais" OR "pedagógico" OR "pedagógicos" OR "trilha de aprendizagem" OR "trilhas de aprendizagem" OR "teaching-learning" OR "teaching" OR "education" OR "school" OR "schools" OR "language instruction" OR "teacher training" OR "pedagogical content knowledge" OR "learning path" OR "learning paths" OR "educational" OR "learning track" OR "learning tracks" OR "enseñanza-aprendizaje" OR "enseñanza" OR "educación" OR "escuela" OR "escuelas" OR "aprendizaje escolar" OR "formación de docentes" OR "formación docente" OR "ruta de aprendizaje" OR "rutas de aprendizaje" OR "educativo" OR "educativos" OR "itinerario de aprendizaje" OR "itinerarios de aprendizaje")
```

### `STR3` — string `#3` — 🟥 FCT3 — Práticas do processo de ensino-aprendizagem

```
TITLE-ABS-KEY("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "processo de ensino-aprendizagem" OR "processos de ensino-aprendizagem" OR "aprendizagem baseada em problemas" OR "prática instrucional" OR "práticas instrucionais" OR "design instrucional" OR "técnica de ensino" OR "técnicas de ensino" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "metodologia ativa" OR "metodologias ativas" OR "aprendizagem baseada em projetos" OR "gamificação" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practice" OR "educational practices" OR "teaching method" OR "teaching methods" OR "teaching practice" OR "teaching practices" OR "instructional design" OR "educational method" OR "educational methods" OR "learning method" OR "learning methods" OR "active learning" OR "flipped classroom" OR "flipped classrooms" OR "gamification" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "instructional method" OR "instructional methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "problem-based learning" OR "project-based learning" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "aprendizaje activo" OR "crianza del niño" OR "crianzas del niño" OR "práctica instruccional" OR "prácticas instruccionales" OR "diseño instruccional" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje" OR "aula invertida" OR "aulas invertidas" OR "aprendizaje basado en problemas" OR "aprendizaje basado en proyectos")
```

### `STR4` — string `#4` — 🟧 FCT4 — Fatores situacionais

```
TITLE-ABS-KEY("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "ambiente de aprendizagem" OR "ambientes de aprendizagem" OR "fator de rendimento escolar" OR "fatores de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "learning environment" OR "learning environments" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales")
```

---

## 4. Expressões e consultas operacionais

```
EB1 = #1 AND #2 AND #3 AND #4
EB2 = #1 AND #2 AND #3
EB3 = #1 AND #2 AND #4
EB4 = #1 AND #2 AND (#3 OR #4)     (executada)
EB5 = #1 AND #2                    (expressão de controle de sensibilidade)
```

| Expressão | Execução |
| :--- | :--- |
| **EB4** | executar e exportar: é o corpus desta base |
| **EB5** | executar uma única vez, na mesma data; não compõe o corpus |
| **EB2**, **EB3** | executar só para o teste de fidelidade da derivação |
| **EB1** | não executar; derivação local |

### EB1 (as quatro facetas)

*Derivada localmente — não executar.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT3 (🟥) AND FCT4 (🟧)

### EB2 (modelos e ontologias que representam práticas do processo de ensino-aprendizagem)

*Derivada localmente — executar apenas no teste de fidelidade.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT3 (🟥)

```
TITLE-ABS-KEY(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "ontology" OR "ontologies" OR "classification system" OR "classification systems" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") W/5 ("ensino-aprendizagem" OR "ensino" OR "educação" OR "escola" OR "escolas" OR "pedagogia" OR "pedagogias" OR "aprendizagem escolar" OR "formação de professores" OR "formação docente" OR "educacional" OR "educacionais" OR "pedagógico" OR "pedagógicos" OR "trilha de aprendizagem" OR "trilhas de aprendizagem" OR "teaching-learning" OR "teaching" OR "education" OR "school" OR "schools" OR "language instruction" OR "teacher training" OR "pedagogical content knowledge" OR "learning path" OR "learning paths" OR "educational" OR "learning track" OR "learning tracks" OR "enseñanza-aprendizaje" OR "enseñanza" OR "educación" OR "escuela" OR "escuelas" OR "aprendizaje escolar" OR "formación de docentes" OR "formación docente" OR "ruta de aprendizaje" OR "rutas de aprendizaje" OR "educativo" OR "educativos" OR "itinerario de aprendizaje" OR "itinerarios de aprendizaje")) AND TITLE-ABS-KEY("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "processo de ensino-aprendizagem" OR "processos de ensino-aprendizagem" OR "aprendizagem baseada em problemas" OR "prática instrucional" OR "práticas instrucionais" OR "design instrucional" OR "técnica de ensino" OR "técnicas de ensino" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "metodologia ativa" OR "metodologias ativas" OR "aprendizagem baseada em projetos" OR "gamificação" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practice" OR "educational practices" OR "teaching method" OR "teaching methods" OR "teaching practice" OR "teaching practices" OR "instructional design" OR "educational method" OR "educational methods" OR "learning method" OR "learning methods" OR "active learning" OR "flipped classroom" OR "flipped classrooms" OR "gamification" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "instructional method" OR "instructional methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "problem-based learning" OR "project-based learning" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "aprendizaje activo" OR "crianza del niño" OR "crianzas del niño" OR "práctica instruccional" OR "prácticas instruccionales" OR "diseño instruccional" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje" OR "aula invertida" OR "aulas invertidas" OR "aprendizaje basado en problemas" OR "aprendizaje basado en proyectos") AND PUBYEAR > 2016 AND PUBYEAR < 2027 AND (LANGUAGE(portuguese) OR LANGUAGE(english) OR LANGUAGE(spanish)) AND (DOCTYPE(ar) OR DOCTYPE(re) OR DOCTYPE(cp) OR DOCTYPE(ch))
```

### EB3 (artefatos que formalizam os fatores situacionais do domínio educacional)

*Derivada localmente — executar apenas no teste de fidelidade.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT4 (🟧)

```
TITLE-ABS-KEY(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "ontology" OR "ontologies" OR "classification system" OR "classification systems" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") W/5 ("ensino-aprendizagem" OR "ensino" OR "educação" OR "escola" OR "escolas" OR "pedagogia" OR "pedagogias" OR "aprendizagem escolar" OR "formação de professores" OR "formação docente" OR "educacional" OR "educacionais" OR "pedagógico" OR "pedagógicos" OR "trilha de aprendizagem" OR "trilhas de aprendizagem" OR "teaching-learning" OR "teaching" OR "education" OR "school" OR "schools" OR "language instruction" OR "teacher training" OR "pedagogical content knowledge" OR "learning path" OR "learning paths" OR "educational" OR "learning track" OR "learning tracks" OR "enseñanza-aprendizaje" OR "enseñanza" OR "educación" OR "escuela" OR "escuelas" OR "aprendizaje escolar" OR "formación de docentes" OR "formación docente" OR "ruta de aprendizaje" OR "rutas de aprendizaje" OR "educativo" OR "educativos" OR "itinerario de aprendizaje" OR "itinerarios de aprendizaje")) AND TITLE-ABS-KEY("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "ambiente de aprendizagem" OR "ambientes de aprendizagem" OR "fator de rendimento escolar" OR "fatores de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "learning environment" OR "learning environments" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales") AND PUBYEAR > 2016 AND PUBYEAR < 2027 AND (LANGUAGE(portuguese) OR LANGUAGE(english) OR LANGUAGE(spanish)) AND (DOCTYPE(ar) OR DOCTYPE(re) OR DOCTYPE(cp) OR DOCTYPE(ch))
```

### EB4 (de cobertura restrita — artefatos de representação no domínio educacional que mencionam prática ou fator situacional)

*Executada e exportada nesta base.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND (FCT3 (🟥) OR FCT4 (🟧))

```
TITLE-ABS-KEY(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "ontology" OR "ontologies" OR "classification system" OR "classification systems" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") W/5 ("ensino-aprendizagem" OR "ensino" OR "educação" OR "escola" OR "escolas" OR "pedagogia" OR "pedagogias" OR "aprendizagem escolar" OR "formação de professores" OR "formação docente" OR "educacional" OR "educacionais" OR "pedagógico" OR "pedagógicos" OR "trilha de aprendizagem" OR "trilhas de aprendizagem" OR "teaching-learning" OR "teaching" OR "education" OR "school" OR "schools" OR "language instruction" OR "teacher training" OR "pedagogical content knowledge" OR "learning path" OR "learning paths" OR "educational" OR "learning track" OR "learning tracks" OR "enseñanza-aprendizaje" OR "enseñanza" OR "educación" OR "escuela" OR "escuelas" OR "aprendizaje escolar" OR "formación de docentes" OR "formación docente" OR "ruta de aprendizaje" OR "rutas de aprendizaje" OR "educativo" OR "educativos" OR "itinerario de aprendizaje" OR "itinerarios de aprendizaje")) AND (TITLE-ABS-KEY("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "processo de ensino-aprendizagem" OR "processos de ensino-aprendizagem" OR "aprendizagem baseada em problemas" OR "prática instrucional" OR "práticas instrucionais" OR "design instrucional" OR "técnica de ensino" OR "técnicas de ensino" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "metodologia ativa" OR "metodologias ativas" OR "aprendizagem baseada em projetos" OR "gamificação" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practice" OR "educational practices" OR "teaching method" OR "teaching methods" OR "teaching practice" OR "teaching practices" OR "instructional design" OR "educational method" OR "educational methods" OR "learning method" OR "learning methods" OR "active learning" OR "flipped classroom" OR "flipped classrooms" OR "gamification" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "instructional method" OR "instructional methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "problem-based learning" OR "project-based learning" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "aprendizaje activo" OR "crianza del niño" OR "crianzas del niño" OR "práctica instruccional" OR "prácticas instruccionales" OR "diseño instruccional" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje" OR "aula invertida" OR "aulas invertidas" OR "aprendizaje basado en problemas" OR "aprendizaje basado en proyectos") OR TITLE-ABS-KEY("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "ambiente de aprendizagem" OR "ambientes de aprendizagem" OR "fator de rendimento escolar" OR "fatores de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "learning environment" OR "learning environments" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales")) AND PUBYEAR > 2016 AND PUBYEAR < 2027 AND (LANGUAGE(portuguese) OR LANGUAGE(english) OR LANGUAGE(spanish)) AND (DOCTYPE(ar) OR DOCTYPE(re) OR DOCTYPE(cp) OR DOCTYPE(ch))
```

### EB5 (verificação de sensibilidade — as duas âncoras, sem exigir prática nem fator situacional)

*Expressão de controle de sensibilidade — executada uma única vez; não compõe o corpus.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨)

```
TITLE-ABS-KEY(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "ontology" OR "ontologies" OR "classification system" OR "classification systems" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") W/5 ("ensino-aprendizagem" OR "ensino" OR "educação" OR "escola" OR "escolas" OR "pedagogia" OR "pedagogias" OR "aprendizagem escolar" OR "formação de professores" OR "formação docente" OR "educacional" OR "educacionais" OR "pedagógico" OR "pedagógicos" OR "trilha de aprendizagem" OR "trilhas de aprendizagem" OR "teaching-learning" OR "teaching" OR "education" OR "school" OR "schools" OR "language instruction" OR "teacher training" OR "pedagogical content knowledge" OR "learning path" OR "learning paths" OR "educational" OR "learning track" OR "learning tracks" OR "enseñanza-aprendizaje" OR "enseñanza" OR "educación" OR "escuela" OR "escuelas" OR "aprendizaje escolar" OR "formación de docentes" OR "formación docente" OR "ruta de aprendizaje" OR "rutas de aprendizaje" OR "educativo" OR "educativos" OR "itinerario de aprendizaje" OR "itinerarios de aprendizaje")) AND PUBYEAR > 2016 AND PUBYEAR < 2027 AND (LANGUAGE(portuguese) OR LANGUAGE(english) OR LANGUAGE(spanish)) AND (DOCTYPE(ar) OR DOCTYPE(re) OR DOCTYPE(cp) OR DOCTYPE(ch))
```

---

## 5. Conjunto-semente e procedimento de recuperação das sementes

Esperadas nesta base, conforme o protocolo. Estado de conferência e indexação declarada (`bases`) no arquivo de sementes (`[protocolo] sementes`); recuperação medida por `python3 -m rsl indicadores medir --recuperacao`.

| # | Estudo | DOI ou identificador | Observação |
| :---: | :--- | :--- | :--- |
| SE2 | Das, Naskar & Roy (2022) | `10.5771/0943-7444-2022-1-6` | — |
| SE3 | Palomino et al. (2022) | `10.58459/rptel.2023.18018` | — |
| SE5 | Iatrellis, Kameas & Fitsilis (2019) | `10.1007/s10639-019-09877-4` | — |
| SE6 | Chimalakonda & Nori (2020) | `10.1186/s40561-020-00135-6` | — |
| SE7 | Piriyapongpipat, Goldin & Ditcharoen (2024) | `10.1186/s40561-024-00307-8` | — |
| SE10 | Hernández-Carrasco et al. (2022) | `10.3390/math10091355` | — |
| SE13 | Hickey & Riddle (2024) | `10.1080/13603116.2023.2259906` | — |
| SE14 | Tondeur et al. (2024) | `10.1007/s10758-024-09784-9` | — |

**Procedimento.** *Etapa 1:* buscar o título entre aspas, sem recorte temporal e sem as expressões; semente não indexada sai do denominador e se registra no campo `bases` do arquivo de sementes. *Etapa 2:* `indicadores medir --recuperacao` procura a semente na exportação de EB4 pelo DOI e pelo título, sem reexecutar a busca.

**Limiar de recuperação das sementes** (`limiar_recuperacao_sementes`, `python3 -m rsl projeto mostrar --configuracao`), sobre a união das bases. A recuperação por base indica qual base e qual faceta falharam.

**Anatomia da perda.** A causa da perda não se atribui a olho:
`python3 -m rsl indicadores diagnosticar --recuperacao --base <sigla>` monta, da composição desta base, as
consultas por nível com os DOIs das sementes não recuperadas, lê da execução registrada os
níveis que já a têm e atribui a causa pelo primeiro nível em que o DOI desaparece — não
indexada, filtro, âncoras, proximidade ou faceta não âncora. O comando exige que a fonte
declare `[composicao] doi`; sem a declaração, recusa e nomeia o campo. O roteiro é submetido
no navegador do pesquisador, uma consulta por vez, e o resultado se registra com `--retorno`,
`--exportacao` e `--data-hora`.

---

## 6. Instruções de execução, exportação, registro, variantes e ressalvas

- Execução: única
- **Fidelidade:** divergência acima de `divergencia_fidelidade` (`python3 -m rsl projeto mostrar --configuracao`) entre EB2/EB3 executadas e derivadas reprova a derivação.
- **Sensibilidade:** fração elegível de `EB5 \ EB4` abaixo do limite inferior da faixa `sensibilidade` (`python3 -m rsl projeto mostrar --configuracao`) mantém EB4; acima do superior, leva à reconsideração, com emenda.
- **Retorno zero:** EB4 = 0 ou EB5 = 0 é defeito de execução até prova em contrário; contagem derivada próxima de zero exige execução direta antes do relato.

### Como executar

1. Conferir a sessão contra a seção 1, na primeira execução do dia.
2. Submeter o bloco de EB4 da seção 4 como está, sem definir conjunto. Na primeira execução, conferir se a interface aceita a consulta inteira; recusa por extensão leva à variante "Redução por recusa da interface", registrada como adaptação.
3. Submeter sempre a partir de arquivo, nunca recuperando o texto da interface.
4. Exportar em RIS, com todos os campos.
5. Conferir o retorno da exportação contra o da tela e o recorte temporal dentro do arquivo.
6. Importar EB4 e EB5: `python3 -m rsl buscas importar --base scopus --expressao EB4 --arquivo <arquivo> --retorno <n> --filtro <CAMPO>=<VALOR>`, com um `--filtro` por filtro aplicado, e o mesmo com `EB5`; rodar `expressoes contar` e `indicadores medir --sensibilidade`.
7. Medir a recuperação das sementes (seção 5). Semente esperada não recuperada: diagnosticar a causa com `python3 -m rsl indicadores diagnosticar --recuperacao --base scopus`.
8. Na primeira execução, conferir se o retorno de EB4 tem a mesma ordem de grandeza do da Web of Science; discrepância indica problema de agrupamento.

### Variantes previstas

Orientação geral do protocolo: Revocação. Ordem pela escada de ajuste e regra de decisão do protocolo ("Objetivos da pesquisa e nível de revocação"); a ordem de declaração na fonte não a altera.

#### Contingência

##### Redução por recusa da interface

- **Disparo:** a interface recusa a consulta. Na Scopus, o bloco executado recusado por extensão.
- **Regra:** a forma se registra como adaptação, e a união das partes é por deduplicação.

Partir o grupo 🟨 das âncoras em duas metades — educação formal; tecnologia educacional e aprendizagem digital —, mantendo o resto idêntico, e unir por deduplicação. A emenda declara `- Execução: particionada` e escreve as partes literais.

#### Revocação

##### R2 (Relaxar ou retirar a proximidade entre as âncoras): Forma ampla, sem proximidade

- **Disparo:** a anatomia da perda (`python3 -m rsl indicadores diagnosticar --recuperacao`) atribui a perda de sementes ao que este degrau ajusta, com a recuperação abaixo de `limiar_recuperacao_sementes` (`python3 -m rsl projeto mostrar --configuracao`). Na Scopus, também a recusa de `W/5` entre grupos deste tamanho.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Trocar a proximidade entre as duas âncoras por `AND` entre os grupos, nas cinco expressões.

##### R4 (Truncamento no radical): Truncamento

- **Disparo:** recuperação das sementes da união abaixo de `limiar_recuperacao_sementes` (`python3 -m rsl projeto mostrar --configuracao`), com o volume da filtragem dentro de `capacidade_filtragem`.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Não usar curinga na forma vigente. Testar a consulta abaixo.

```
TITLE-ABS-KEY(ontolog* W/5 educat*)
```

#### Precisão

##### P3 (Restringir por categoria ou área, com *backward search* compensatório): Restrição por `SUBJAREA`

- **Disparo:** volume da filtragem acima de `capacidade_filtragem` (`python3 -m rsl projeto mostrar --configuracao`; indicador `volume_filtragem` de `python3 -m rsl indicadores gerar`), com a recuperação das sementes da união aprovada.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Restringir por `SUBJAREA`, com os códigos conferidos na documentação.

#### Medição

##### Sem limite de tipo documental

- **Disparo:** medição prevista no procedimento. Medir o efeito dos critérios CE4 e CE5.
- **Regra:** executada fora do corpus, nunca como forma de execução.

EB4 sem a cláusula `DOCTYPE`; reportar a diferença de retorno.

### Ressalvas

1. Todos os termos são **termos livres**; não apresentá-los como descritores autorizados.

---

## 7. Sondagens pendentes e registradas

### Sondagens registradas

Uma linha por sondagem com resultado registrado vigente, no bloco de resultados de `sondagens.toml` da pasta da base (`[execucao] buscas`). O roteiro completo de uma delas, para refazê-la, sai impresso, sem gravar, por `python3 -m rsl buscas sondar --base scopus --sondagem SDn`.

| Sondagem | Objetivo | Leitura | Conclusão | Estado | Citação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SD1 | saber se os parênteses agrupam dentro de `TITLE-ABS-KEY()` como booleanos | 1 | os parênteses agrupam, também contra a precedência; a precedência documentada (`OR` antes de `AND`) se confirma | Verificado por medição | (BD2/sd1-2026-11-25-2) |
| SD2 | saber se a interface aceita `W/5` entre os grupos inteiros das duas âncoras | 1 | `W/5` entre os grupos inteiros funciona | Verificado por medição | (BD2/sd2-2026-12-03) |
| SD3 | saber se a frase aproximada entre aspas casa o plural da locução em inglês sem que a consulta o traga | 1 | as aspas casam singular e plural da locução em inglês | Verificado por medição | (BD2/sd3-2026-11-25) |
| SD4 | saber se a interface aceita inteira a consulta de EB4 | 1 | a interface aceita o comprimento e o número de operadores da consulta de EB4 | Verificado por medição | (BD2/sd4-2026-12-03) |
| SD5 | saber se a base ignora diacríticos | 1 | a base ignora diacríticos | Verificado por medição | (BD2/sd5-2026-11-25) |
| SD6 | saber se a base exibe e deixa percorrer o retorno inteiro de uma busca larga | 2 | há teto de retorno exibido, na posição anotada | Verificado por medição | (BD2/sd6-2026-11-25) |
| SD7 | saber quantos registros a base exporta de uma vez em RIS com todos os campos | 1 | a exportação em RIS com todos os campos funciona, com o teto anotado | Verificado por medição | (BD2/sd7-2026-11-25) |
| SD8 | saber se o curinga trunca dentro da frase aproximada entre aspas | 1 | o curinga trunca dentro das aspas, na forma testada | Verificado por medição | (BD2/sd8-2026-11-25) |
| SD9 | saber se o curinga trunca dentro da frase exata entre chaves | 2 | o curinga não trunca dentro das chaves | Verificado por medição | (BD2/sd9-2026-11-25) |
| SD10 | medir o retorno de EB5 com a proximidade declarada, com distância 15 e sem proximidade entre as âncoras, e a parcela de ruído da forma sem proximidade | 1 | retornos medidos; a decisão sobre a proximidade é do pesquisador | Verificado por medição | (BD2/sd10-2026-12-03) |
| SD11 | saber se a frase aproximada entre aspas casa o plural da locução em português sem que a consulta o traga | 2 | as aspas não casam o plural em português; o plural explícito é necessário | Verificado por medição | (BD2/sd11-2026-11-25) |
| SD12 | saber se a frase aproximada entre aspas casa o plural da locução em espanhol sem que a consulta o traga | 2 | as aspas não casam o plural em espanhol; o plural explícito é necessário | Verificado por medição | (BD2/sd12-2026-11-25) |
| SD13 | medir o retorno de EB5 e de EB4 com a proximidade declarada e com as distâncias 3 e 1 entre as âncoras, para a decisão sobre apertar a proximidade | 1 | retornos medidos; a decisão sobre a distância é do pesquisador | Verificado por medição | (BD2/sd13-2026-12-03) |
| SD14 | medir quantas sementes esperadas na Scopus cada distância de EB4 recupera, com a consulta restrita às sementes, contra o controle só com as sementes | 2 | inconclusiva: levar ao pesquisador | Não verificado | (BD2/sd14-2026-12-14) |
