# Design

## Decisões

1. **Subcomando.** `projeto gerar --plano`, atributo exclusivo ao lado de `--catalogo` em
   `projeto gerar`: o plano é documento do projeto, não do protocolo. A saída é
   `[relato] plano = "docs/relato/plano.md"`, na pasta das saídas geradas.

2. **Modelo do plano (decisão do pesquisador, 2026-12-16).** `[gestao] modelo_plano =
   "docs/gestao/modelo_plano.md"`, fonte do pesquisador, ao lado do modelo do protocolo. Usa o
   mesmo ponto único da change 32 (`src/rsl/modelo.py`): marcadores `${<chave>}` numa linha
   própria, conferidos contra as chaves de `[gestao.plano]` derivadas de
   `_config.folhas("gestao.plano")`, sem lista própria. A diferença para o protocolo: a seção
   do plano se expande no texto do arquivo como está (o título e a numeração já estão nele),
   sem título nem corpo montados pelo código.

3. **Modelo inicial.** Reproduz o antigo `docs/plano.md` (até `e369be7`), que é a
   concatenação das fontes de hoje, a menos das edições posteriores (conferido por `diff`): os
   oito marcadores na ordem do esquema, separados por uma linha em branco, sem texto fixo
   além do que o pesquisador queira acrescentar.

4. **Ensaio e gravação num ponto único.** A diferença (`_diferenca`), a recusa por fonte
   alterada durante a execução (releitura) e a gravação atômica de `protocolo_legivel.gera`
   passam a uma função comum, usada pelo protocolo e pelo plano, com a chave de saída e o
   comando que atualiza como parâmetros. O comportamento do protocolo não muda.

5. **Onde o defasado reprova.** No ensaio de `projeto gerar --plano` (REPROVADO), e, por ele,
   em `projeto validar --tudo`, pela linha nova da tabela de `[guia] conferencias`
   classificada `conferência`.

6. **Remissões.** A substituição de `src/rsl/modelo.py` (change 32, decisão 7) com o mapa
   chave de `[gestao.plano]` → primeiro título do arquivo (a primeira linha `#`, sem os
   marcadores Markdown e o escape `\.`). Derivado da fonte, o título sempre está no documento.
