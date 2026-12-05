# Design

## Context

A regra vigente (`interface-de-comando`, "grupo ação") admite grupo nomeado por domínio e
verbo no topo; os grupos atuais misturam componente, ação e métrica. `superficie-da-busca`
(2026-12-01) reuniu em `busca` os passos de preparação da base e fixou D1 (`busca sondar`
junta roteiro e registro por `--retorno`) e D2 (`registrar` é ambíguo). A recusa de nome
antigo, com USO e sem alias, é requisito vigente. As changes de que esta dependia
(`enxugar-guia-de-procedimentos`, `metadados-dos-estudos-pelo-zotero`) estão arquivadas; a
ativa restante, `medir-uso-depois-do-ajuste`, cita nomes antigos só no relato de medição.

## Goals / Non-Goals

**Goals:** um padrão sem exceção declarada, conferido por construção sobre o parser.

**Non-Goals:** mudar comportamento (salvo D4b), opções que não selecionam ação, ou saídas.

## Decisions

### D1. Forma `<componente> <ação> [ALVO...] [--opção]`, dois níveis
O componente é substantivo do domínio; a ação, verbo da lista fechada (D3). Medidas da
qualidade são componentes (`recuperacao`, `fidelidade`, `sensibilidade`, `cobertura`,
`indicadores`), agrupados só por seção na ajuda do topo. *Alternativas*: três níveis
(`qualidade recuperacao medir`), rejeitada pelo comprimento; `qualidade <métrica>`,
rejeitada porque a ação seria substantivo.

### D2. `busca` preserva a decisão de `superficie-da-busca`
`busca iniciar BASE`, `busca sondar BASE [SDn]` e `busca gerar [BASE]` não mudam, e D1 de
`superficie-da-busca` vale: `--retorno`, `--folha` e `--lote` continuam opções de
`busca sondar`. `busca` é o componente da busca na base (`buscas/<base>/`). O que não
prepara a base sai do grupo.

### D3. Lista fechada de verbos

| Verbo | Significado | Grava |
| --- | --- | --- |
| `mostrar` | exibe estado, contrato ou roteiro, sem julgar | nunca |
| `validar` | confere contra regras e reprova; com `--gravar`, aplica as correções que calcula | com `--gravar` |
| `avaliar` | aplica a rubrica e produz o dossiê, sem reprovar | nunca |
| `medir` | calcula métrica sobre dados reais, com o parâmetro do protocolo | a saída da medição (`[saidas]` ou `[analise]`) |
| `ensaiar` | prévia sobre caso mínimo, limite inferior, sem valor de aceite | nunca |
| `diagnosticar` | explica a causa de um resultado medido | saída regenerável; com `--retorno`, o registro |
| `simular` | calcula o efeito de alteração hipotética sem aplicá-la | nunca |
| `gerar` | produz saída derivada de fonte do projeto | o artefato versionado, com `--gravar`; o relatório regenerável de `[saidas]`, sempre |
| `derivar` | calcula conjuntos derivados das execuções, sem nova consulta | sim |
| `iniciar` | cria estrutura a partir do modelo, sem sobrescrever | sim |
| `sondar` | roteiro e registro de sondagem (D2) | com `--retorno`, `--folha` ou `--lote` |
| `importar` | traz exportação externa e registra a execução | sim |
| `obter` | recompõe cache a partir da fonte viva | sim |
| `sincronizar` | alinha fonte externa ao arquivo do projeto e refaz a cópia | com `--gravar` |
| `buscar` | consulta fonte externa e grava o registro | com `--gravar` |
| `sugerir` | propõe candidatos | nunca |
| `deduplicar` | planeja e, com `--gravar`, executa a deduplicação | com `--gravar` |
| `complementar` | preenche campo vazio de registro a partir de fonte externa; sem `--gravar`, mostra o plano | com `--gravar` |
| `atualizar` | executa em ordem a regeneração do defasado | com `--gravar` |
| `executar` | roda bateria de provas | nunca |

`conferir` sai (substituído por `validar`); `registrar` não entra (D2 de
`superficie-da-busca`). `derivar` e `avaliar` não se fundem em `gerar` e `medir`: derivação
das expressões é termo metodológico com spec própria, e o dossiê não é métrica com
parâmetro do protocolo. A coluna "Grava" é declaração de efeito, não regra conferida pelo
parser.

### D4. Tabela de renomeação

| Antigo | Novo |
| --- | --- |
| `documentos conferir` | `documentos validar` |
| `documentos gramatica` | `gramatica mostrar` |
| `dados conferir` | `dados validar` |
| `projeto panorama` | `projeto mostrar` |
| `projeto pendencias` | `pendencias mostrar` |
| `projeto impacto COMPONENTE` | `dependencias mostrar COMPONENTE` |
| `projeto cascata` | `dependencias validar` |
| `projeto atualizar` | `dependencias atualizar` |
| `projeto autoteste` | `autoteste executar` |
| `termos buscar --sugerir` | `termos sugerir` |
| `termos buscar --versao` | `versoes validar FACETA IDIOMA TERMO...` |
| `busca importar` | `execucoes importar` |
| `busca obter` | `execucoes obter` |
| `busca deduplicar` | `registros deduplicar` |
| `busca complementar` | `registros complementar` |
| `busca derivar` | `expressoes derivar` |
| `busca indicadores [BASE]` | `indicadores gerar [BASE]` |
| `conferencia fidelidade` | `fidelidade medir` |
| `conferencia sensibilidade` | `sensibilidade medir` |
| `conferencia simular` sem `--termo` | `sensibilidade diagnosticar BASE` (D4b) |
| `conferencia simular --termo` | `sensibilidade simular BASE --termo FCTn TERMO` (D4b) |

Ficam: `projeto avaliar`, `configuracao mostrar`, `termos validar`, `termos buscar`,
`strings gerar`, `catalogo gerar`, `sementes sincronizar`, `cobertura ensaiar`,
`recuperacao medir`, `recuperacao diagnosticar BASE`, `busca iniciar`, `busca sondar`,
`busca gerar`, e `registros derivar` e `triagem derivar`, criados já neste padrão por
`enxugar-guia-de-procedimentos`, que desmembrou `busca derivar` por papel:
`expressoes derivar` herda só as contagens. `projeto mostrar` não é exceção para
preservar o nome `panorama`: exceção a uma regra que reprova abre a seguinte.

### D4a. `busca complementar` vai a `registros`
Criado por `metadados-dos-estudos-pelo-zotero`, já arquivada com o nome e o alvo que esta
decisão supunha. Atua sobre itens do Zotero — registros das execuções de uma base, uma
coleção ou um item, inclusive na biblioteca das sementes —, não prepara a base e sai de
`busca` (D2). O componente é `registros`, o mesmo de `registros deduplicar`: em revisão
sistemática, registro é o item bibliográfico antes da seleção, e estudo, o incluído. O alvo
`BASE [EXPRESSAO]` e as opções (`--execucao`, `--colecao`, `--item`, `--biblioteca`,
`--campos`, `--gravar`) não mudam.

### D4b. A análise da sensibilidade se divide em duas ações
Depois de `facetas-sugeridas-da-sensibilidade`, `conferencia simular BASE` sem `--termo` só
analisa a perda (facetas reconhecidas, termos candidatos, `candidatos_<base>.csv`), e só com
`--termo` calcula a alteração hipotética. Pelo D3, o modo sem `--termo` não é `simular`, e,
pelo D5, a opção que muda o comportamento vira ação. Decisão do pesquisador (2026-12-05):
`sensibilidade diagnosticar BASE` faz a análise e grava os candidatos, como
`recuperacao diagnosticar` explica a perda da recuperação; `sensibilidade simular BASE`
exige `--termo`, relata só a simulação e não grava. Sem `--termo`, sai com USO e remete a
`diagnosticar`. *Alternativas*: manter um comando (exceção ao D3); `sensibilidade sugerir`
(ênfase nos candidatos, não na causa da perda).

### D5. Ação em opção vira subcomando, salvo D2
Opção que seleciona comportamento distinto e exclusivo de outra vira ação
(`--sugerir`, `--versao`). Opção que ajusta o modo da mesma ação (`--gravar`, `--json`,
`--detalhado`, `--lote` como forma de entrada, vistas de `projeto mostrar`) continua
opção.

### D6. Lista fechada de placeholders, para posicional e valor de opção
Decisão do pesquisador (2026-12-05): a lista vale para todo placeholder que a ajuda exibe,
inclusive o de valor de opção, e toda opção que recebe valor declara o seu (o nome gerado
do destino, como `DATA_HORA` sem declaração, reprova). Opção oculta da ajuda (`--evidencia`)
não é conferida. Lista, pelo levantamento do parser em 2026-12-05:

`BASE`, `EXPRESSAO`, `SDn`, `FACETA`, `FCTn`, `IDIOMA`, `TERMO`, `COMPONENTE`, `ID`,
`ARQUIVO`, `MANIFESTO`, `RETORNO`, `NIVEL`, `CONSULTA`, `LEITURA`, `DATA_HORA`, `TEXTO`,
`CHAVE`, `CAMPO=VALOR`, `BIBLIOTECA`, `CAMPOS`.

| Hoje | Passa a |
| --- | --- |
| `SIGLA` (`busca iniciar`, `sondar`, `gerar`, `indicadores`) | `BASE` |
| `--sementes CAMINHO` | `--sementes ARQUIVO` |
| `--retorno N K`, `--exportacao N ARQUIVO` (`recuperacao diagnosticar`) | `--retorno NIVEL RETORNO`, `--exportacao NIVEL ARQUIVO` |
| `--mensagem K TEXTO`, `--submetido K TEXTO` (`busca sondar`) | `CONSULTA TEXTO` |
| `--filtro CHAVE=VALOR` | `--filtro CAMPO=VALOR` (`CHAVE` fica para a chave do Zotero) |
| `--execucao` sem placeholder (`busca obter`) | `--execucao ID`, como em `busca complementar` |
| `--observacao`, `--justificar`, `--texto` sem placeholder | `TEXTO` |
| `--retorno`, `--leitura`, `--data-hora` sem placeholder | `RETORNO`, `LEITURA`, `DATA_HORA` declarados |

`K` tinha dois sentidos (consulta em `busca sondar`, retorno em `recuperacao diagnosticar`);
a lista os separa. Só o placeholder muda: o nome da opção e o valor aceito, não.

### D7. Garantia por construção
Uma conferência percorre o parser e reprova componente sem ação, ação fora de D3 e
metavar fora de D6. O autoteste injeta um verbo e um placeholder fora das listas e exige a
reprovação; com a conferência desligada, o caso falha. Os nomes antigos de D4 entram em
"Nomes antigos recusados" (USO, sem alias), como em `superficie-da-busca` D6.

### D8. Migração de uma vez
Sem alias, a troca é atômica: parser, specs, skills, guia, README, `OPENCODE.md`, fontes
das bases e grafo de `docs/avaliacao.toml` no mesmo conjunto de commits, com regeneração
dos `procedimento.md` e do bloco do catálogo ao fim. `data/pendencias.json` é atualizado
porque a ação sugerida precisa ser executável; `data/historico.md` não se reescreve.

## Risks / Trade-offs

- [Requisito MODIFIED não pode renomear nem fundir cenário] → cada delta troca só o
  nome do comando no texto e nos cenários, preservando nomes de cenário; se um cenário
  tiver o comando no título, usar REMOVED e ADDED.
- [Hábito do pesquisador e skills com nomes antigos] → USO com nome antigo, e a mensagem
  de uso lista os componentes; skills atualizadas na mesma troca.
- [Alcance grande: 24 specs e cerca de cem arquivos] → as deltas das 21 specs que só citam o
  comando são troca mecânica do nome em crase, conferida por busca de resíduo; o catálogo
  (`comando_existe`, `comando_orfao`) reprova o guia que citar nome antigo ou omitir o novo.
- [A coluna "Grava" descreve o comportamento atual, não o padroniza] → `indicadores gerar`
  grava o relatório sem `--gravar` e `medir` grava a saída da medição; uniformizar o efeito
  seria mudança de comportamento, fora desta change.

## Open Questions

Nenhuma: D6 e D4b foram decididas em 2026-12-05.
