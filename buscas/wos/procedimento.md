# Strings de busca — Web of Science (Core Collection)

<!-- Gerado por `python3 -m rsl busca gerar wos --gravar` a partir de `buscas/wos/` (adaptador.toml, sondagens.toml e estrategia.toml), do protocolo e do arquivo de sementes. Não editar: a edição à mão reprova em `documentos validar`. -->

## 1. Estado de verificação da sintaxe e capacidades

| Elemento | Categoria | Situação | Fonte | Sondagem |
| :--- | :--- | :--- | :--- | :--- |
| `TS=` — tópico: título, resumo, palavras-chave de autor e *Keywords Plus* | campos | Verificado em fonte oficial | Clarivate, *Advanced Search Field Tags* | — |
| `TI=`, `AB=`, `AK=`, `SO=`, `KP=`, `WC=`, `SU=`, `DO=`, `ALL=` | campos | Verificado em fonte oficial | Clarivate, *Advanced Search Field Tags* | — |
| `PY=` — ano de publicação; exige combinação com outra *tag* | filtros | Verificado em fonte oficial | Clarivate, *Advanced Search Field Tags* | — |
| `DT=` — tipo de documento | filtros | Verificado em fonte oficial | Clarivate, *Advanced Search Field Tags*, e FECYT (2024) | — |
| `LA=` — idioma | filtros | Verificado em fonte secundária | FECYT, *De la consulta simple a la compleja en Web of Science* (2024) | — |
| Truncamento `*`, `?`, `$`; mínimo de 3 caracteres antes do curinga; curinga desativa a lematização | truncamento | Verificado em fonte oficial | Clarivate, *Advanced Search examples* | — |
| Limite de 200 conjuntos de busca por sessão | limite_consulta | Verificado em fonte oficial | Clarivate, *Advanced Search examples* | — |
| Aspas desligam a lematização e o localizador interno de sinônimos | frase | Verificado por medição (BD1/sd3-2026-11-25); afirmado sem fonte na skill `auditoria-das-strings` até 2026-11-23; conferir também na documentação oficial | — | SD3 |
| Busca em todos os campos (`ALL=`) limitada a 49 operadores booleanos; os demais campos sem limite | limite_consulta | **Não verificado** | — | sem sondagem: nenhuma expressão usa `ALL=`; conferir na documentação oficial (afirmado sem fonte na skill `auditoria-das-strings` até 2026-11-23) |
| Intervalos de `PY=` de até 5 anos (recomendação) | filtros | Verificado em fonte oficial | Clarivate, *Advanced Search examples* | — |
| Filtro de texto completo em sintaxe de consulta | filtros | **Não existe** | ausência na página de *field tags* | — |
| Valores exatos admitidos em `DT=` e `LA=` | filtros | Verificado por medição (BD1/sd4-2026-11-25) | — | SD4 |
| `NEAR/x` entre grupos entre parênteses | proximidade | Verificado por medição (BD1/sd2-2026-11-25) | — | SD2 |
| Distância padrão de `NEAR` sem número | proximidade | Verificado por medição (BD1/sd2-2026-11-25) | — | SD2 |
| Comprimento máximo da consulta | limite_consulta | Verificado por medição (BD1/sd5-2026-12-03); a maior consulta executável é medida por `python3 -m rsl documentos validar`, no relato do teto de caracteres | — | SD5 |
| Tratamento de diacríticos | idioma_indexacao | Verificado por medição (BD1/sd6-2026-11-25); medido só com `educação` (til e cedilha); acento agudo e `ñ` sem sondagem | — | SD6 |
| Teto de retorno exibido | limite_retorno | Verificado por medição (BD1/sd7-2026-11-25); a navegação só chega ao registro 100000 | — | SD7 |
| Teto de exportação por lote | limite_exportacao | Verificado por medição (BD1/sd8-2026-11-25); 1000 registros por lote | — | SD8 |
| Operadores booleanos `AND` e `OR` | operadores | Verificado por medição (BD1/sd1-2026-11-25) | — | SD1 |
| Parênteses para agrupamento | agrupamento | Verificado por medição (BD1/sd1-2026-11-25) | — | SD1 |
| Lematização | lematizacao | Verificado por medição (BD1/sd3-2026-11-25); medida só em inglês, com `ontology`/`ontologies`; português e espanhol sem sondagem, sem efeito na busca: todo termo vai entre aspas, que desligam a lematização (SD3), e o plural é explícito | — | SD3 |
| Vocabulário controlado de assunto | vocabulario_controlado | **Não verificado** | — | sem sondagem: verificação documental: a Core Collection não foi conferida quanto a tesauro de assunto; nenhuma expressão depende dele |
| Exportação em RIS com todos os campos | exportacao | Verificado por medição (BD1/sd8-2026-11-25) | — | SD8 |
| Agrupamento de vários `DO=` por `OR` | campos | **Não verificado** | — | sem sondagem: medido no nível 1 de `recuperacao diagnosticar wos`: se voltarem menos DOIs que os submetidos, submeter cada DOI ausente sozinho; DOI que volta sozinho e não no grupo indica falha do agrupamento — parar e não registrar |

As expressões usam `TS=`, `PY=`, `DT=` e `NEAR/5`. Valor de `DT=` recusado pela interface sai da consulta e vai ao refinamento, com a troca anotada no registro.

### Capacidades do adaptador

| Capacidade | Estado | Elemento | Sondagem |
| :--- | :--- | :--- | :--- |
| campo | documentado | `TS=` — tópico: título, resumo, palavras-chave de autor e *Keywords Plus* | — |
| frase | medido | Aspas desligam a lematização e o localizador interno de sinônimos | SD3 |
| truncamento | documentado | Truncamento `*`, `?`, `$`; mínimo de 3 caracteres antes do curinga; curinga desativa a lematização | — |
| numero | medido | Lematização | SD3 |
| vocabulario_controlado | nao_verificado | Vocabulário controlado de assunto | — |
| filtros | documentado | `PY=` — ano de publicação; exige combinação com outra *tag* | — |
| execucao | medido | Comprimento máximo da consulta | SD5 |

---

## 2. Critérios de elegibilidade e sua implementação

| Critério | ID | Na consulta? | Como |
| :--- | :---: | :--- | :--- |
| Intervalo temporal — 2017 até a data de execução | CE1 / CE2 | **Sim** | `AND PY=(2017-2026)` |
| Idiomas — português, inglês e espanhol | CE3 | **Sim** | `AND LA=(English OR Portuguese OR Spanish)` |
| Tipo documental | CE4 / CE5 | **Sim** | `AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")` |
| Adequação temática — regra de inclusão | CE6 | Aproximado | EB4 exige termo de prática (STR3) ou de fator situacional (STR4); a formalização se decide na triagem |
| Adequação temática — não pertinência e contra-escopo | CE6 | **Não** | exclusões temáticas manifestas na 2ª filtragem; aplicação integral na 3ª, com justificativa por ID |
| Domínio de aplicação educacional | CE7 / CE8 | **Sim**, por âncora | faceta 🟨 (FCT2) nas cinco expressões |
| Outros tipos documentais | CE9 | **Não** | 2ª filtragem |

---

## 3. Strings por faceta e declaração de cobertura

`STRn` é o identificador do protocolo e `#n` o número da string na composição. Mapa das facetas: **FCT1** 🟦 · **FCT2** 🟨 · **FCT3** 🟥 · **FCT4** 🟧.

### Declaração de cobertura

Declarada em `buscas/wos/estrategia.toml`, `[cobertura]`; conferida por `python3 -m rsl documentos validar`.

| Parâmetro | Valor |
| :--- | :--- |
| idiomas | FCT1: pt, en, es; FCT2: pt, en, es; FCT3: pt, en, es; FCT4: pt, en, es |
| plural | explícito |
| teto de caracteres | nenhum |
| derivações | morfologia |

### `STR1` — string `#1` — 🟦 FCT1 — Artefatos de representação e organização do conhecimento — **âncora obrigatória**

```
TS=("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos")
```

### `STR2` — string `#2` — 🟨 FCT2 — Domínio educacional — **âncora obrigatória**

```
TS=("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")
```

### `STR3` — string `#3` — 🟥 FCT3 — Práticas do processo de ensino-aprendizagem

```
TS=("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practices" OR "educational practice" OR "teaching methods" OR "teaching method" OR "teaching practice" OR "teaching practices" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "educational method" OR "educational methods" OR "instructional method" OR "instructional methods" OR "learning method" OR "learning methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "práctica educativa" OR "prácticas educativas" OR "práctica instruccional" OR "prácticas instruccionales" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje")
```

### `STR4` — string `#4` — 🟧 FCT4 — Fatores situacionais

```
TS=("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales")
```

---

## 4. Expressões e consultas operacionais

```
EB1 = #1 AND #2 AND #3 AND #4
EB2 = #1 AND #2 AND #3
EB3 = #1 AND #2 AND #4
EB4 = #1 AND #2 AND (#3 OR #4)     (executada)
EB5 = #1 AND #2                    (sonda de sensibilidade)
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
TS=(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") NEAR/5 ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")) AND TS=("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practices" OR "educational practice" OR "teaching methods" OR "teaching method" OR "teaching practice" OR "teaching practices" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "educational method" OR "educational methods" OR "instructional method" OR "instructional methods" OR "learning method" OR "learning methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "práctica educativa" OR "prácticas educativas" OR "práctica instruccional" OR "prácticas instruccionales" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje") AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

### EB3 (artefatos que formalizam os fatores situacionais do domínio educacional)

*Derivada localmente — executar apenas no teste de fidelidade.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT4 (🟧)

```
TS=(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") NEAR/5 ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")) AND TS=("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales") AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

### EB4 (de cobertura restrita — artefatos de representação no domínio educacional que mencionam prática ou fator situacional)

*Executada e exportada nesta base.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND (FCT3 (🟥) OR FCT4 (🟧))

```
TS=(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") NEAR/5 ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")) AND (TS=("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practices" OR "educational practice" OR "teaching methods" OR "teaching method" OR "teaching practice" OR "teaching practices" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "educational method" OR "educational methods" OR "instructional method" OR "instructional methods" OR "learning method" OR "learning methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "práctica educativa" OR "prácticas educativas" OR "práctica instruccional" OR "prácticas instruccionales" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje") OR TS=("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales")) AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

### EB5 (sonda de sensibilidade — as duas âncoras, sem exigir prática nem fator situacional)

*Sonda de sensibilidade — executada uma única vez; não compõe o corpus.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨)

```
TS=(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") NEAR/5 ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")) AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

---

## 5. Conjunto-semente e procedimento de recuperação das sementes

Esperadas nesta base, conforme o protocolo. Estado de conferência e indexação declarada (`bases`) no arquivo de sementes (`[documentos] sementes`); recuperação medida por `python3 -m rsl recuperacao medir`.

| # | Estudo | DOI ou identificador | Observação |
| :---: | :--- | :--- | :--- |
| SE2 | Das, Naskar & Roy (2022) | `10.5771/0943-7444-2022-1-6` | — |
| SE5 | Iatrellis, Kameas & Fitsilis (2019) | `10.1007/s10639-019-09877-4` | — |
| SE6 | Chimalakonda & Nori (2020) | `10.1186/s40561-020-00135-6` | — |
| SE7 | Piriyapongpipat, Goldin & Ditcharoen (2024) | `10.1186/s40561-024-00307-8` | — |
| SE8 | Khoo & Kan (2020) | `10.5771/9783956507762-484` | caso-teste de cobertura de campo; DOI do capítulo |
| SE10 | Hernández-Carrasco et al. (2022) | `10.3390/math10091355` | — |
| SE11 | Nunes Passos et al. (2024) | `10.15628/holos.2023.10328` | — |
| SE12 | King, Poekert & Pierre (2023) | `10.1080/19415257.2023.2248478` | — |
| SE13 | Hickey & Riddle (2024) | `10.1080/13603116.2023.2259906` | — |
| SE14 | Tondeur et al. (2024) | `10.1007/s10758-024-09784-9` | — |

**Procedimento.** *Etapa 1:* buscar o título entre aspas, sem recorte temporal e sem as expressões; semente não indexada sai do denominador e se registra no campo `bases` do arquivo de sementes. *Etapa 2:* `recuperacao medir` procura a semente na exportação de EB4 pelo DOI e pelo título, sem reexecutar a busca.

**Limiar de recuperação das sementes** (`limiar_recuperacao_sementes`, `python3 -m rsl configuracao mostrar`), sobre a união das bases. A recuperação por base indica qual base e qual faceta falharam.

**SE8.** O domínio está fora do título; anotar no registro se EB4 a recupera.

**Anatomia da perda.** A causa da perda não se atribui a olho:
`python3 -m rsl recuperacao diagnosticar <sigla>` monta, da composição desta base, as
consultas por nível com os DOIs das sementes não recuperadas, lê da execução registrada os
níveis que já a têm e atribui a causa pelo primeiro nível em que o DOI desaparece — não
indexada, filtro, âncoras, proximidade ou faceta não âncora. O comando exige que a fonte
declare `[composicao] doi`; sem a declaração, recusa e nomeia o campo.

---

## 6. Instruções de execução, exportação, registro, variantes e ressalvas

- Execução: única
- **Fidelidade:** divergência acima de `divergencia_fidelidade` (`python3 -m rsl configuracao mostrar`) entre EB2/EB3 executadas e derivadas reprova a derivação.
- **Sensibilidade:** fração elegível de `EB5 \ EB4` abaixo do limite inferior da faixa `sensibilidade` (`python3 -m rsl configuracao mostrar`) mantém EB4; acima do superior, leva à reconsideração, com emenda.
- **Retorno zero:** EB4 = 0 ou EB5 = 0 é defeito de execução até prova em contrário; contagem derivada próxima de zero exige execução direta antes do relato.

### Como executar

1. Conferir a sessão contra a seção 1, na primeira execução do dia.
2. Submeter o bloco de EB4 da seção 4 como está, sem definir conjunto e sem montar arquivo. Na primeira execução, conferir se a interface aceita a consulta inteira; recusa por extensão leva à variante "Partição por recusa da proximidade ou do comprimento", registrada como adaptação.
3. Exportar em RIS, com todos os campos, em lotes dentro do limite da base.
4. Conferir o retorno da exportação contra o da tela.
5. Importar EB4 e EB5: `python3 -m rsl execucoes importar wos EB4 <arquivo> --retorno <n> --filtro <CAMPO>=<VALOR>`, com um `--filtro` por filtro aplicado, e o mesmo com `EB5`; rodar `expressoes derivar` e `sensibilidade medir`.
6. Medir a recuperação das sementes (seção 5). Semente não recuperada: `python3 -m rsl recuperacao diagnosticar wos`, que exige `[composicao] doi` na fonte.

### Variantes previstas

Orientação geral do protocolo: Revocação. Ordem pela escada de ajuste e regra de decisão do protocolo ("Objetivos da pesquisa e nível de revocação"); a ordem de declaração na fonte não a altera.

#### Contingência

##### Partição por recusa da proximidade ou do comprimento

- **Disparo:** a interface recusa a consulta. Na WoS, a recusa do bloco executado por proximidade entre grupos deste tamanho ou por extensão.
- **Regra:** a forma se registra como adaptação, e a união das partes é por deduplicação.

Partir o grupo 🟦 em subconjuntos, cada um com o grupo 🟨 inteiro, repetindo os filtros em cada parte, e unir por deduplicação. A emenda declara `- Execução: particionada` e escreve as partes literais.

##### Fracionamento do intervalo temporal

- **Disparo:** o retorno excede o teto de exibição ou de exportação da base (§1). Na WoS, também a execução em bloco que falha.
- **Regra:** a forma se registra como adaptação, e a união das partes é por deduplicação.

Repetir a expressão com cada faixa, unir por deduplicação e registrar o retorno de cada faixa.

```
AND PY=(2017-2021)
AND PY=(2022-2026)
```

##### Idioma recusado

- **Disparo:** a interface recusa a consulta. Na WoS, a recusa de algum valor de `LA=` da consulta, ou o valor que some da lista de refinamento.
- **Regra:** a forma se registra como adaptação, e a união das partes é por deduplicação.

Tirar o valor da cláusula, aplicar o limite por refinamento de idioma, anotar a troca no registro e repetir a SD4.

#### Revocação

##### R4 (Truncamento no radical): Truncamento

- **Disparo:** recuperação das sementes da união abaixo de `limiar_recuperacao_sementes` (`python3 -m rsl configuracao mostrar`), com o volume da triagem dentro de `capacidade_triagem`.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Não usar curinga na forma vigente. Testar `ontolog*`, `educat*`, `contextualiz*`.

#### Precisão

##### P1 (Reduzir a distância da proximidade): Redução da distância entre as âncoras

- **Disparo:** volume da triagem acima de `capacidade_triagem` (`python3 -m rsl configuracao mostrar`; indicador `volume_triagem` de `python3 -m rsl indicadores gerar`), com a recuperação das sementes da união aprovada.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Reduzir a distância de `NEAR/5` entre as âncoras. Não acrescentar facetas a EB4 para reduzir o retorno.

##### P2 (Restringir o campo de uma faceta âncora): Faceta 🟨 em `AK=` ou `TI=`

- **Disparo:** volume da triagem acima de `capacidade_triagem` (`python3 -m rsl configuracao mostrar`; indicador `volume_triagem` de `python3 -m rsl indicadores gerar`), com a recuperação das sementes da união aprovada.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Passar a faceta 🟨 para `AK=` ou `TI=`, mantendo a 🟦 em `TS=`:

```
TS=(<faceta 1>) AND AK=(<faceta 2>) AND PY=(2017-2026)
```

##### P3 (Restringir por categoria ou área, com *backward search* compensatório): Refinamento por categoria

- **Disparo:** volume da triagem acima de `capacidade_triagem` (`python3 -m rsl configuracao mostrar`; indicador `volume_triagem` de `python3 -m rsl indicadores gerar`), com a recuperação das sementes da união aprovada.
- **Regra:** medir o degrau contra o conjunto-semente; degrau com recuperação das sementes abaixo de `limiar_recuperacao_sementes` é reprovado; a adoção exige emenda ao protocolo.

Refinar por categoria, conferindo os rótulos na interface; declarar a restrição no relatório e compensá-la por *backward search* de uma geração:

```
AND WC=("Education & Educational Research" OR "Education, Scientific Disciplines" OR "Information Science & Library Science" OR "Computer Science, Artificial Intelligence" OR "Computer Science, Information Systems" OR "Computer Science, Interdisciplinary Applications" OR "Computer Science, Theory & Methods")
```

### Ressalvas

1. Todos os termos são **termos livres**; não apresentá-los como descritores autorizados.
2. **`LA=`** vai na consulta, porque os valores English, Portuguese e Spanish foram aceitos (BD1/sd4-2026-11-25); valor recusado leva à variante "Idioma recusado".
3. **Texto completo** não é filtro de busca nesta base: o critério opera na 2ª filtragem.
4. **Teses e dissertações** não são cobertas pela Core Collection: ficam a cargo da BRAPCI e, se necessário, da BDTD.

---

## 7. Sondagens pendentes e registradas

### Sondagens a executar

Uma consulta por vez, sem nova tentativa automática; parar diante de captcha, aviso de atividade atípica ou bloqueio, e registrar com `python3 -m rsl sondagem executar wos SDn --retorno …`.

#### SD11 — medir quantas sementes esperadas na WoS cada distância de EB4 recupera, com a consulta restrita às sementes, contra o controle só com as sementes


**Pré-requisitos.**

- busca avançada aberta no navegador do pesquisador, com o acesso institucional dele
- procedimento regenerado com as strings vigentes

**Consulta 1 — controle**, em busca avançada. Texto de restrição às sementes: SE2, SE5, SE6, SE7, SE8, SE10, SE11, SE12, SE13, SE14, 475 caracteres.

```
(DO=(10.5771/0943-7444-2022-1-6) OR DO=(10.1007/s10639-019-09877-4) OR DO=(10.1186/s40561-020-00135-6) OR DO=(10.1186/s40561-024-00307-8) OR DO=(10.5771/9783956507762-484) OR DO=(10.3390/math10091355) OR DO=(10.15628/holos.2023.10328) OR DO=(10.1080/19415257.2023.2248478) OR DO=(10.1080/13603116.2023.2259906) OR DO=(10.1007/s10758-024-09784-9)) AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

**Consulta 2 — teste**, em busca avançada. Texto de EB4, restrição às sementes: SE2, SE5, SE6, SE7, SE8, SE10, SE11, SE12, SE13, SE14, 7.451 caracteres. Muda em relação ao controle: EB4 restrita às sementes, na distância da base (`NEAR/5`).

```
TS=(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") NEAR/5 ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")) AND (TS=("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practices" OR "educational practice" OR "teaching methods" OR "teaching method" OR "teaching practice" OR "teaching practices" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "educational method" OR "educational methods" OR "instructional method" OR "instructional methods" OR "learning method" OR "learning methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "práctica educativa" OR "prácticas educativas" OR "práctica instruccional" OR "prácticas instruccionales" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje") OR TS=("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales")) AND (DO=(10.5771/0943-7444-2022-1-6) OR DO=(10.1007/s10639-019-09877-4) OR DO=(10.1186/s40561-020-00135-6) OR DO=(10.1186/s40561-024-00307-8) OR DO=(10.5771/9783956507762-484) OR DO=(10.3390/math10091355) OR DO=(10.15628/holos.2023.10328) OR DO=(10.1080/19415257.2023.2248478) OR DO=(10.1080/13603116.2023.2259906) OR DO=(10.1007/s10758-024-09784-9)) AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

**Consulta 3 — teste**, em busca avançada. Texto de EB4, proximidade com distância 3, restrição às sementes: SE2, SE5, SE6, SE7, SE8, SE10, SE11, SE12, SE13, SE14, 7.451 caracteres. Muda em relação ao controle: `NEAR/3` entre as âncoras, restrita às sementes.

```
TS=(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") NEAR/3 ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")) AND (TS=("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practices" OR "educational practice" OR "teaching methods" OR "teaching method" OR "teaching practice" OR "teaching practices" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "educational method" OR "educational methods" OR "instructional method" OR "instructional methods" OR "learning method" OR "learning methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "práctica educativa" OR "prácticas educativas" OR "práctica instruccional" OR "prácticas instruccionales" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje") OR TS=("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales")) AND (DO=(10.5771/0943-7444-2022-1-6) OR DO=(10.1007/s10639-019-09877-4) OR DO=(10.1186/s40561-020-00135-6) OR DO=(10.1186/s40561-024-00307-8) OR DO=(10.5771/9783956507762-484) OR DO=(10.3390/math10091355) OR DO=(10.15628/holos.2023.10328) OR DO=(10.1080/19415257.2023.2248478) OR DO=(10.1080/13603116.2023.2259906) OR DO=(10.1007/s10758-024-09784-9)) AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

**Consulta 4 — teste**, em busca avançada. Texto de EB4, proximidade com distância 1, restrição às sementes: SE2, SE5, SE6, SE7, SE8, SE10, SE11, SE12, SE13, SE14, 7.451 caracteres. Muda em relação ao controle: `NEAR/1` entre as âncoras, restrita às sementes.

```
TS=(("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models" OR "vocabulario controlado" OR "vocabularios controlados" OR "taxonomía" OR "taxonomías" OR "ontología" OR "ontologías" OR "representación del conocimiento" OR "organización del conocimiento" OR "modelo conceptual" OR "modelos conceptuales" OR "sistema de clasificación" OR "sistemas de clasificación" OR "metamodelo" OR "metamodelos") NEAR/1 ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente" OR "teaching-learning" OR "pedagogical" OR "pedagogy" OR "pedagogies" OR "instructional design" OR "instructional designs" OR "learning path" OR "learning paths" OR "enseñanza-aprendizaje" OR "pedagógico" OR "pedagógicos" OR "pedagogía" OR "pedagogías" OR "diseño instruccional" OR "diseños instruccionales" OR "ruta de aprendizaje" OR "rutas de aprendizaje")) AND (TS=("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem" OR "instructional technique" OR "instructional techniques" OR "pedagogical practice" OR "pedagogical practices" OR "educational practices" OR "educational practice" OR "teaching methods" OR "teaching method" OR "teaching practice" OR "teaching practices" OR "instructional practice" OR "instructional practices" OR "teaching technique" OR "teaching techniques" OR "teacher technique" OR "teacher techniques" OR "teaching activity" OR "teaching activities" OR "educational activity" OR "educational activities" OR "instructional activity" OR "instructional activities" OR "teacher activity" OR "teacher activities" OR "teaching intervention" OR "teaching interventions" OR "educational intervention" OR "educational interventions" OR "instructional intervention" OR "instructional interventions" OR "teacher intervention" OR "teacher interventions" OR "educational method" OR "educational methods" OR "instructional method" OR "instructional methods" OR "learning method" OR "learning methods" OR "educational strategy" OR "educational strategies" OR "instructional strategy" OR "instructional strategies" OR "teaching strategy" OR "teaching strategies" OR "learning strategy" OR "learning strategies" OR "técnica instruccional" OR "técnicas instruccionales" OR "práctica docente" OR "prácticas docentes" OR "práctica pedagógica" OR "prácticas pedagógicas" OR "método de enseñanza" OR "métodos de enseñanza" OR "práctica educativa" OR "prácticas educativas" OR "práctica instruccional" OR "prácticas instruccionales" OR "técnica de enseñanza" OR "técnicas de enseñanza" OR "actividad de enseñanza" OR "actividades de enseñanza" OR "actividad educativa" OR "actividades educativas" OR "actividad instruccional" OR "actividades instruccionales" OR "actividad docente" OR "actividades docentes" OR "intervención de enseñanza" OR "intervenciones de enseñanza" OR "intervención educativa" OR "intervenciones educativas" OR "intervención instruccional" OR "intervenciones instruccionales" OR "intervención docente" OR "intervenciones docentes" OR "método educativo" OR "métodos educativos" OR "método instruccional" OR "métodos instruccionales" OR "método de aprendizaje" OR "métodos de aprendizaje" OR "estrategia educativa" OR "estrategias educativas" OR "estrategia instruccional" OR "estrategias instruccionales" OR "estrategia de enseñanza" OR "estrategias de enseñanza" OR "estrategia de aprendizaje" OR "estrategias de aprendizaje") OR TS=("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais" OR "situational factor" OR "situational factors" OR "interfering factor" OR "interfering factors" OR "educational environment" OR "educational environments" OR "educational context" OR "educational contexts" OR "learning context" OR "learning contexts" OR "contextual factor" OR "contextual factors" OR "factor situacional" OR "factores situacionales" OR "factor de interferencia" OR "factores de interferencia" OR "ambiente educacional" OR "ambientes educacionales" OR "entorno educativo" OR "entornos educativos" OR "contexto educativo" OR "contextos educativos" OR "contexto de aprendizaje" OR "contextos de aprendizaje" OR "factor contextual" OR "factores contextuales")) AND (DO=(10.5771/0943-7444-2022-1-6) OR DO=(10.1007/s10639-019-09877-4) OR DO=(10.1186/s40561-020-00135-6) OR DO=(10.1186/s40561-024-00307-8) OR DO=(10.5771/9783956507762-484) OR DO=(10.3390/math10091355) OR DO=(10.15628/holos.2023.10328) OR DO=(10.1080/19415257.2023.2248478) OR DO=(10.1080/13603116.2023.2259906) OR DO=(10.1007/s10758-024-09784-9)) AND PY=(2017-2026) AND LA=(English OR Portuguese OR Spanish) AND DT=(Article OR Review OR "Proceedings Paper" OR "Book Chapter")
```

**Passos.**

1. submeter as quatro consultas na mesma sessão, uma por vez, na ordem, e anotar o retorno exibido de cada uma
2. submeter o controle primeiro e conferir se o retorno é igual ao número de sementes listadas na consulta; se for menor, o agrupamento de DOIs por `OR` falhou (PD40): parar e levar ao pesquisador
3. não exportar: a sondagem mede volume

**Observar.**

- retorno exibido de cada consulta
- mensagem de erro ou de recusa, se houver
- no controle, se o retorno é igual ao número de sementes do grupo; abaixo dele, o recall não se calcula

| # | Resultado | Conclusão | Estado |
| :---: | :--- | :--- | :--- |
| 1 | as três formas restritas recuperam ao menos uma semente e o retorno não cresce quando a distância diminui | a restrição às sementes se aplica nas três distâncias; o recall de cada forma é o retorno dela sobre o do controle | Verificado por medição |
| 2 | controle zero, mensagem de recusa, ou retornos fora da relação da primeira leitura | inconclusiva: levar ao pesquisador | Não verificado |

### Sondagens registradas

Uma linha por sondagem com resultado registrado vigente, no bloco de resultados de `buscas/wos/sondagens.toml`. O roteiro completo de uma delas, para refazê-la, sai impresso, sem gravar, por `python3 -m rsl sondagem executar wos SDn`.

| Sondagem | Objetivo | Leitura | Conclusão | Estado | Citação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SD1 | saber se `AND`, `OR` e os parênteses dentro de `TS=` se comportam como booleanos | 1 | os operadores e os parênteses se comportam como booleanos | Verificado por medição | (BD1/sd1-2026-11-25) |
| SD2 | saber se `NEAR/5` é aceito entre grupos entre parênteses e qual é a distância de `NEAR` sem número | 1 | `NEAR/x` funciona entre grupos; a distância padrão é 15 | Verificado por medição | (BD1/sd2-2026-11-25) |
| SD3 | saber se a base casa singular e plural sem que a consulta os traga, e se as aspas desligam isso | 1 | a base lematiza em inglês e as aspas desligam a lematização | Verificado por medição | (BD1/sd3-2026-11-25) |
| SD4 | saber se os valores de `DT=` e `LA=` usados no procedimento são aceitos | 1 | os valores de `DT=` e `LA=` são aceitos | Verificado por medição | (BD1/sd4-2026-11-25) |
| SD5 | saber se a interface aceita inteira a consulta de EB4 | 1 | a interface aceita a consulta de EB4 inteira; a execução única se mantém | Verificado por medição | (BD1/sd5-2026-12-03) |
| SD6 | saber se a base ignora diacríticos | 1 | a base ignora diacríticos | Verificado por medição | (BD1/sd6-2026-11-25) |
| SD7 | saber se a base exibe e deixa percorrer o retorno inteiro de uma busca larga | 2 | há teto de retorno exibido, na posição anotada | Verificado por medição | (BD1/sd7-2026-11-25) |
| SD8 | saber quantos registros a base exporta de uma vez em RIS com todos os campos | 1 | a exportação em RIS com todos os campos funciona, com o teto por lote anotado | Verificado por medição | (BD1/sd8-2026-11-25) |
| SD9 | medir o retorno de EB5 com a proximidade declarada, com distância 15 e sem proximidade entre as âncoras, e a parcela de ruído da forma sem proximidade | 1 | retornos medidos; a decisão sobre a proximidade é do pesquisador | Verificado por medição | (BD1/sd9-2026-12-03) |
| SD10 | medir o retorno de EB5 e de EB4 com a proximidade declarada e com as distâncias 3 e 1 entre as âncoras, para a decisão sobre apertar a proximidade | 1 | retornos medidos; a decisão sobre a distância é do pesquisador | Verificado por medição | (BD1/sd10-2026-12-03) |
