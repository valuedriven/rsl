# Design

## Contexto

`protocolo gerar` (`src/rsl/protocolo_legivel.py`) monta `[relato] protocolo` dos oito
arquivos do protocolo de busca, na ordem de `SECOES_LEGIVEIS` (`src/rsl/dominio/__init__.py`),
com um corpo por seção em `CORPO`. Ordem, níveis e o título "Protocolo de busca" estão no
código. Depois da change 31, `geral` e `analise` são TOML com esquema, e podem entrar no mesmo
gerador.

## Decisões

1. **Um gerador, uma saída.** O consolidado é a mesma saída `[relato] protocolo`, agora em
   `docs/relato/protocolo.md`; não há segundo subcomando nem segundo arquivo. A conferência
   do defasado (`problema_do_gerado`) e a gravação atômica com releitura continuam as mesmas.

2. **Modelo com granularidade de seção.** O modelo define a ordem, o texto fixo (o cabeçalho
   "Revisão Sistemática Banyan | Versão Piloto – 2026 …", o título do documento e os títulos
   de agrupamento) e onde cada seção entra. O corpo de cada seção (tabelas, listas, prosa)
   continua no código, por entidade. Alternativa descartada: marcador por campo, com laços
   para as tabelas, que exigiria uma linguagem de modelo e moveria a forma das tabelas para
   fora da gramática.

3. **Sintaxe.** `string.Template` da biblioteca padrão: `${id}` numa linha própria; `$$` para
   cifrão literal. Cada entrada de `SECOES_LEGIVEIS` ganha um `id` (identificador Python,
   sem ponto). O marcador se expande em título (nível e texto da declaração, `exibicao` onde
   houver) e corpo. O gerador confere, antes de substituir, o conjunto de marcadores do modelo
   contra o das declarações: falta, repetição e desconhecido reprovam. Isso é a garantia de
   "tudo o que pertencia ao protocolo": a completude vem das declarações, não de releitura.
   A conferência dos marcadores e a substituição ficam num ponto único (`src/rsl/modelo.py`),
   que recebe o texto do modelo, a chave dele e as seções declaradas; a change 33 o reutiliza
   para o plano.

4. **Níveis.** O título de topo (`# Protocolo`) e os de agrupamento (`## Informações gerais`,
   `## Protocolo de busca`, `## Análise`) são texto fixo do modelo. As declarações passam a
   ter o nível dentro do consolidado: as seções do protocolo de busca descem um nível (a
   escada vai a `######`). A entrada `(1, "Protocolo de busca", None, None)` sai de
   `SECOES_LEGIVEIS` e vira texto do modelo.

5. **Onde mora o modelo.** `[gestao] modelo_protocolo = "docs/gestao/modelo_protocolo.md"`:
   é fonte editada pelo pesquisador, que é o que a pasta `gestao` guarda (decisão do
   pesquisador). Não fica em `[relato]`, que só tem saída gerada, nem em `[protocolo]`, cujos
   arquivos são dados da revisão.

6. **Modelo inicial.** Reproduz o documento de hoje: cabeçalho do modelo RS Banyan (tirado de
   `git show e369be7^:docs/informacoes_gerais.md`, linhas 3–4), informações gerais (Etapas 1
   e 2), protocolo de busca na ordem atual e análise na ordem de `analise.toml`.

7. **Remissões por título (decisão do pesquisador, 2026-12-16, opção b).** A regra de que
   arquivo versionado não escreve caminho configurado continua valendo para `[relato]`: a
   citação de chave não vira caminho. No documento gerado, ela vira o título da seção quando
   o conteúdo da chave está no documento. O título de remissão de cada chave de `[protocolo]`
   é declarado uma vez, junto das seções (não derivado da primeira seção do arquivo, que para
   `geral` daria "Etapa 1 - …"):

   | chave | título de remissão |
   | --- | --- |
   | `geral` | Informações gerais |
   | `questoes` | Questão de revisão |
   | `controle_terminologico` | Controle terminológico |
   | `expressoes` | Expressões de busca |
   | `criterios` | Critérios de elegibilidade |
   | `revocacao` | Objetivos da pesquisa e nível de revocação |
   | `fontes` | Fontes de informação |
   | `procedimentos` | Procedimentos |
   | `instrumentos` | Instrumentos |
   | `analise` | Análise |

   Como "Informações gerais" e "Análise" são texto fixo do modelo, o gerador confere que todo
   título de remissão é título de seção do documento gerado; sem isso, a remissão apontaria
   para nada em silêncio. A substituição roda sobre o documento montado, no ponto único de
   `src/rsl/modelo.py`, com o mapa chave → título como parâmetro, e é reutilizada pelo plano
   (change 33). O `§Seção` que segue a citação fica como está.

## Riscos

- Diferença grande no primeiro `--gravar` (arquivo novo): esperado; o ensaio mostra a
  diferença antes.
