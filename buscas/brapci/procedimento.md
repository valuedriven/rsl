# Strings de busca — BRAPCI

<!-- Gerado por `python3 -m rsl busca gerar brapci --gravar` a partir de `buscas/brapci/` (adaptador.toml, sondagens.toml e estrategia.toml), do protocolo e do arquivo de sementes. Não editar: a edição à mão reprova em `documentos validar`. -->

## 1. Estado de verificação da sintaxe e capacidades

| Elemento | Categoria | Situação | Fonte | Sondagem |
| :--- | :--- | :--- | :--- | :--- |
| Aspas como frase | frase | Verificado por medição (BD4/sd2-2026-12-02) | — | SD2 |
| `AND`, `OR` e parênteses | operadores | Verificado por medição (BD4/sd1-2026-12-02) | — | SD1 |
| Truncamento `*` | truncamento | **Não verificado** | — | sem sondagem: não se usa |
| Lematização | lematizacao | Verificado por medição (BD4/sd3-2026-12-02); flexões explícitas nas strings | — | SD3 |
| Comprimento máximo da consulta | limite_consulta | Verificado por medição (BD4/sd4-2026-12-02); a maior consulta executável é medida por `python3 -m rsl documentos validar`, no relato do teto de caracteres | — | SD4 |
| Proximidade | proximidade | **Não verificado** | — | sem sondagem: nenhuma consulta usa proximidade |
| Exportação — formatos e lote | exportacao | Verificado por medição (BD4/sd8-2026-12-02) | — | SD8 |
| Local de pesquisa | campos | Verificado por medição (BD4/sd5-2026-12-02) | — | SD5 |
| Campos diferentes na mesma consulta | campos | Verificado por medição (BD4/sd5-2026-12-02) | — | SD5 |
| Filtros | filtros | Verificado por medição (BD4/sd6-2026-12-02) | — | SD6 |
| Teto de exibição | limite_retorno | **Não verificado** (BD4/sd10-2026-12-02); retorno de exatamente 1.000 será tratado como **corte** até medir | — | SD10 |
| Parênteses para agrupamento | agrupamento | Verificado por medição (BD4/sd1-2026-12-02) | — | SD1 |
| Teto de exportação por lote | limite_exportacao | Verificado por medição (BD4/sd11-2026-12-02) | — | SD11 |
| Vocabulário controlado de assunto | vocabulario_controlado | **Não verificado** | — | sem sondagem: verificação documental: a BRAPCI não foi conferida quanto a vocabulário de assunto; nenhuma consulta depende dele |
| Idioma do título, do resumo e das palavras-chave indexados | idioma_indexacao | Verificado por medição (BD4/sd9-2026-12-02) | — | SD9 |

Sintaxe não documentada em fonte alguma.

**Regra de execução, para toda consulta deste procedimento de busca.**

1. Aplicar o filtro de ano **antes** de executar.
2. Manter **Local de pesquisa = Todos os campos**.
3. Usar o método de busca **ponderado**; registrar o método, o Local de pesquisa e o limite de resultados (1.000 a 5.000).
4. Não usar o filtro de tipo de publicação.
5. Anotar o retorno de cada consulta.
6. Retorno de 1.000: consulta truncada; partir conforme a variante "Partição".

**Outros campos do seletor**, só como instrumento: *Título*, para precisão e partição; *Resumo* e *Palavras-chave*, para medir onde a base indexa; *Autor*, para *backward search* e conferência de duplicatas.

### Capacidades do adaptador

| Capacidade | Estado | Elemento | Sondagem |
| :--- | :--- | :--- | :--- |
| campo | medido | Local de pesquisa | SD5 |
| frase | medido | Aspas como frase | SD2 |
| truncamento | nao_verificado | Truncamento `*` | — |
| numero | medido | Lematização | SD3 |
| vocabulario_controlado | nao_verificado | Vocabulário controlado de assunto | — |
| filtros | medido | Filtros | SD6 |
| execucao | medido | Comprimento máximo da consulta | SD4 |

---

## 2. Critérios de elegibilidade e sua implementação

| Critério | ID | Na consulta? | Como |
| :--- | :---: | :--- | :--- |
| Intervalo temporal — 2017 até a data de execução | CE1 / CE2 | **No filtro da interface** | ano inicial 2017 e final 2026, antes de executar; conferir o ano no retorno |
| Idiomas — português, inglês e espanhol | CE3 | **Dispensado** | strings em português, e em inglês na faceta 🟦; sem filtro de idioma |
| Tipo documental | CE4 / CE5 | **Não** | filtro de tipo não usado |
| Adequação temática — regra de inclusão | CE6 | Aproximado | EB4 exige termo de prática (STR3) ou de fator situacional (STR4); a formalização se decide na triagem |
| Adequação temática — não pertinência e contra-escopo | CE6 | **Não** | exclusões temáticas manifestas na 2ª filtragem; aplicação integral na 3ª, com justificativa por ID |
| Domínio de aplicação educacional | CE7 / CE8 | **Sim**, por âncora | faceta 🟨 (FCT2) nas cinco expressões |
| Outros tipos documentais | CE9 | **Não** | 2ª filtragem |

---

## 3. Strings por faceta e declaração de cobertura

`STRn` é o identificador do protocolo e `#n` o número da string na composição. Mapa das facetas: **FCT1** 🟦 · **FCT2** 🟨 · **FCT3** 🟥 · **FCT4** 🟧.

### Declaração de cobertura

Declarada em `buscas/brapci/estrategia.toml`, `[cobertura]`; conferida por `python3 -m rsl documentos validar`.

| Parâmetro | Valor |
| :--- | :--- |
| idiomas | FCT1: pt, en; FCT2: pt; FCT3: pt; FCT4: pt |
| plural | explícito |
| teto de caracteres | nenhum |
| derivações | morfologia |

### `STR1` — string `#1` — 🟦 FCT1 — Artefatos de representação e organização do conhecimento — **âncora obrigatória**

```
("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models")
```

### `STR2` — string `#2` — 🟨 FCT2 — Domínio educacional — **âncora obrigatória**

```
("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente")
```

### `STR3` — string `#3` — 🟥 FCT3 — Práticas do processo de ensino-aprendizagem

```
("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem")
```

### `STR4` — string `#4` — 🟧 FCT4 — Fatores situacionais

```
("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais")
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
("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models") AND ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente") AND ("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem")
```

### EB3 (artefatos que formalizam os fatores situacionais do domínio educacional)

*Derivada localmente — executar apenas no teste de fidelidade.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND FCT4 (🟧)

```
("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models") AND ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente") AND ("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais")
```

### EB4 (de cobertura restrita — artefatos de representação no domínio educacional que mencionam prática ou fator situacional)

*Executada e exportada nesta base.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨) AND (FCT3 (🟥) OR FCT4 (🟧))

```
("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models") AND ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente") AND (("técnica instrucional" OR "técnicas instrucionais" OR "prática pedagógica" OR "práticas pedagógicas" OR "método de ensino" OR "métodos de ensino" OR "método educacional" OR "métodos educacionais" OR "prática de ensino" OR "práticas de ensino" OR "prática educacional" OR "práticas educacionais" OR "prática docente" OR "práticas docentes" OR "prática instrucional" OR "práticas instrucionais" OR "técnica de ensino" OR "técnicas de ensino" OR "técnica docente" OR "técnicas docentes" OR "atividade de ensino" OR "atividades de ensino" OR "atividade educacional" OR "atividades educacionais" OR "atividade instrucional" OR "atividades instrucionais" OR "atividade docente" OR "atividades docentes" OR "intervenção de ensino" OR "intervenções de ensino" OR "intervenção educacional" OR "intervenções educacionais" OR "intervenção instrucional" OR "intervenções instrucionais" OR "intervenção docente" OR "intervenções docentes" OR "método instrucional" OR "métodos instrucionais" OR "método de aprendizagem" OR "métodos de aprendizagem" OR "estratégia educacional" OR "estratégias educacionais" OR "estratégia de ensino" OR "estratégias de ensino" OR "estratégia instrucional" OR "estratégias instrucionais" OR "estratégia de aprendizagem" OR "estratégias de aprendizagem") OR ("fator situacional" OR "fatores situacionais" OR "fator de interferência" OR "fatores de interferência" OR "fatores de rendimento escolar" OR "fator de rendimento escolar" OR "contexto educacional" OR "contextos educacionais" OR "contexto de aprendizagem" OR "contextos de aprendizagem" OR "fator contextual" OR "fatores contextuais"))
```

### EB5 (sonda de sensibilidade — as duas âncoras, sem exigir prática nem fator situacional)

*Sonda de sensibilidade — executada uma única vez; não compõe o corpus.* **Facetas:** FCT1 (🟦) AND FCT2 (🟨)

```
("vocabulário controlado" OR "vocabulários controlados" OR "esquema de classificação" OR "esquemas de classificação" OR "thesaurus" OR "thesauri" OR "representação do conhecimento" OR "organização do conhecimento" OR "tesauro" OR "tesauros" OR "ontologia" OR "ontologias" OR "taxonomia" OR "taxonomias" OR "modelo conceitual" OR "modelos conceituais" OR "modelo semântico" OR "modelos semânticos" OR "framework conceitual" OR "frameworks conceituais" OR "meta-modelo" OR "meta-modelos" OR "controlled vocabulary" OR "controlled vocabularies" OR "taxonomy" OR "taxonomies" OR "classification systems" OR "classification system" OR "ontology" OR "ontologies" OR "knowledge representation" OR "knowledge representations" OR "knowledge organization" OR "knowledge organizations" OR "conceptual model" OR "conceptual models" OR "meta-model" OR "meta-models") AND ("ensino-aprendizagem" OR "ensino escolar" OR "ensinos escolares" OR "aprendizagem escolar" OR "aprendizagens escolares" OR "educação escolar" OR "educação formal" OR "educação básica" OR "educação superior" OR "ensino superior" OR "ensinos superiores" OR "ensino fundamental" OR "ensinos fundamentais" OR "ensino médio" OR "ensinos médios" OR "educação infantil" OR "educação profissional" OR "educação técnica" OR "educação especial" OR "educação inclusiva" OR "educação a distância" OR "educação online" OR "educação digital" OR "educação matemática" OR "educação científica" OR "educação linguística" OR "educação de adultos" OR "formação de professores" OR "formação docente")
```

---

## 5. Conjunto-semente e procedimento de recuperação das sementes

Esperadas nesta base, conforme o protocolo. Estado de conferência e indexação declarada (`bases`) no arquivo de sementes (`[documentos] sementes`); recuperação medida por `python3 -m rsl recuperacao medir`.

| # | Estudo | DOI ou identificador | Observação |
| :---: | :--- | :--- | :--- |
| SE1 | Alvarenga & Cristovão (2023) | `10.26512/rici.v16.n1.2023.47618` | — |
| SE4 | Sousa & Duque (2018) | `10.5433/1981-8920.2018v23n1p271` | **caso-teste de cobertura de campo**: o artefato está fora do título |
| SE15 | Lopes & Lima (2021) | `10.9771/rpa.v14i1.35952` | — |

**Procedimento.** *Etapa 1:* buscar o título entre aspas, sem recorte temporal e sem as expressões; semente não indexada sai do denominador e se registra no campo `bases` do arquivo de sementes. *Etapa 2:* `recuperacao medir` procura a semente na exportação de EB4 pelo DOI e pelo título, sem reexecutar a busca.

**Limiar de recuperação das sementes** (`limiar_recuperacao_sementes`, `python3 -m rsl configuracao mostrar`), sobre a união das bases. A recuperação por base indica qual base e qual faceta falharam.

**Se a SE4 não aparecer.** Consultar `Duque` em *Local de pesquisa* = **Autor**, abrir o registro e ler resumo e palavras-chave.

| Achado | Leitura |
| :--- | :--- |
| o resumo ou as palavras-chave trazem `ontologia` | falha de campo, não de vocabulário |
| nem o resumo nem as palavras-chave trazem o termo | falha de vocabulário da faceta 🟦 |
| a consulta por `Duque` devolve zero | opção *Autor* inoperante ou registro não indexado: registrar antes de usar o campo no *backward search* |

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

**Forma de execução.** Submeter o bloco de EB4 da seção 4 como está, sem definir conjunto.

**Retorno zero.** EB4 = 0 ou EB5 = 0 é defeito de execução até provado que a consulta longa foi aceita inteira. Contagem derivada nula, com execução válida, registra-se como achado; não relaxar a âncora 🟦 por causa dela.

### Como executar

1. Aplicar a regra de execução da seção 1.
2. **Comprimento.** Executar antes a SD4 da seção 1 e registrá-la; a consulta longa não aceita inteira vai ao pesquisador, conforme a leitura da SD4.
3. Executar o bloco de EB4 como está. Retorno de exatamente 1.000: partir, conforme as variantes.
4. Executar EB5 uma única vez, na mesma data.
5. Exportar em RIS ou BibTeX; sem exportação, registrar os metadados no Zotero e anotar a entrada manual como risco de transcrição.
6. Importar: `python3 -m rsl execucoes importar brapci EB4 <arquivo> --retorno <n> --filtro <CAMPO>=<VALOR>`, com um `--filtro` por filtro aplicado, e o mesmo com `EB5`, com a justificativa do teto de 1.000 quando for o caso; rodar `expressoes derivar` e `sensibilidade medir`.
7. Medir a recuperação das sementes (seção 5). Semente não recuperada: `python3 -m rsl recuperacao diagnosticar brapci`, que exige `[composicao] doi` na fonte.

### Variantes previstas

Orientação geral do protocolo: Revocação. Ordem pela escada de ajuste e regra de decisão do protocolo ("Objetivos da pesquisa e nível de revocação"); a ordem de declaração na fonte não a altera.

#### Contingência

##### Partição por comprimento ou pelo teto de 1.000

- **Disparo:** o retorno excede o teto de exibição ou de exportação da base (§1). Na BRAPCI, também a consulta recusada ou truncada pelo comprimento, ou o retorno de exatamente 1.000.
- **Regra:** a forma se registra como adaptação, e a união das partes é por deduplicação.

Em ordem: (1) executar os blocos literais de EB2 e de EB3; (2) partir a faceta 🟦 em português e em inglês, com o resto idêntico; (3) subintervalos de anos. Unir por deduplicação, nunca por soma. A emenda declara `- Execução: particionada` e escreve as partes literais.

#### Medição

##### Varredura da faceta 🟦 isolada

- **Disparo:** medição prevista no procedimento. Medir o custo da âncora 🟨 nesta base.
- **Regra:** executada fora do corpus, nunca como forma de execução.

A string da faceta 🟦 sozinha, com o filtro de ano, uma única vez. Amostrar e classificar à mão os registros da faceta 🟦 fora de EB5; fração elegível acima do limite superior da faixa `sensibilidade` (`python3 -m rsl configuracao mostrar`) leva a emenda.

##### Partição por *Título*

- **Disparo:** medição prevista no procedimento. Consulta que encosta no teto de 1.000 mesmo com o recorte temporal.
- **Regra:** executada fora do corpus, nunca como forma de execução.

Repetir em *Título* para estimar o ruído do excedente.

### Ressalvas

1. Alterar as consultas exige repetir as sondagens pertinentes da seção 1.
2. Todos os termos são **termos livres**; não apresentá-los como descritores autorizados.
3. No relato, declarar que o corpus desta base é a EB4, com o custo da âncora 🟨 medido pela sonda EB5 e pela varredura da faceta 🟦 isolada.

---

## 7. Sondagens pendentes e registradas

### Sondagens registradas

Uma linha por sondagem com resultado registrado vigente, no bloco de resultados de `buscas/brapci/sondagens.toml`. O roteiro completo de uma delas, para refazê-la, sai impresso, sem gravar, por `python3 -m rsl sondagem executar brapci SDn`.

| Sondagem | Objetivo | Leitura | Conclusão | Estado | Citação |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SD1 | saber se `AND`, `OR` e os parênteses se comportam como booleanos | 1 | os operadores e os parênteses se comportam como booleanos | Verificado por medição | (BD4/sd1-2026-12-02) |
| SD2 | saber se as aspas exigem a sequência exata das palavras | 1 | as aspas exigem a sequência exata | Verificado por medição | (BD4/sd2-2026-12-02) |
| SD3 | saber se a base casa singular e plural sem que a consulta os traga | 1 | a base não lematiza em português: as flexões explícitas são necessárias | Verificado por medição | (BD4/sd3-2026-12-02) |
| SD4 | saber se a base aceita inteira a consulta longa | 1 | a base aceita a consulta longa inteira | Verificado por medição | (BD4/sd4-2026-12-02) |
| SD5 | saber o que o seletor Local de pesquisa restringe e se uma consulta combina campos diferentes | 1 | o Local de pesquisa restringe; a combinação de campos fica descrita | Verificado por medição | (BD4/sd5-2026-12-02) |
| SD6 | saber se o filtro de ano recorta o retorno | 1 | o filtro de ano recorta o retorno | Verificado por medição | (BD4/sd6-2026-12-02) |
| SD7 | saber se a base corta o retorno em 1.000 ou no limite de resultados escolhido | 2 | a consulta não alcança o teto; repetir com consulta mais larga | Não verificado | (BD4/sd7-2026-12-02) |
| SD8 | saber em que formatos e com quantos registros por vez a base exporta | 1 | a exportação funciona no formato anotado, sem teto até esse tamanho | Verificado por medição | (BD4/sd8-2026-12-02) |
| SD9 | saber se os registros trazem título, resumo e palavras-chave também em inglês, buscáveis pela faceta 🟦 em inglês | 1 | a base indexa campos em inglês; a faceta 🟦 em inglês alcança registros | Verificado por medição | (BD4/sd9-2026-12-02) |
| SD10 | saber se o retorno é cortado em 1.000, o limite de resultados que a interface oferece a partir de 1.000 | 1 | o retorno não alcança o teto; o teto de exibição não se manifesta e o elemento continua não verificado | Não verificado | (BD4/sd10-2026-12-02) |
| SD11 | saber se a exportação acompanha o retorno acima de 12 registros e onde corta | 1 | a exportação acompanha o retorno acima de 12 registros, sem teto até o retorno medido | Verificado por medição | (BD4/sd11-2026-12-02) |
