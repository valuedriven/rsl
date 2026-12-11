# Design

## Context

O parser é montado à mão em `src/rsl/__main__.py`, e as seções da ajuda do topo vêm de uma
tupla `SECOES` declarada à parte. Importam `_parser` do ponto de entrada: `catalogo.py`, para
listar os comandos; `avaliacao/comandos.py`, para executar as arestas de regeneração em
`dependencias atualizar`; e o autoteste. As listas fechadas de ações e de placeholders estão
em `interface-de-comando` e são conferidas percorrendo o parser. A hierarquia de entidades é
a de `organizacao-por-entidades` (`[protocolo]`, `[gestao]`, `[execucao]` no `config.toml`);
a 04 está arquivada, e a 05 acrescenta `corpus contar`.

Nomes de comando gravados fora do código, como texto que algum leitor interpreta:

- `gestao/avaliacao.toml`, campo `comando` das arestas de regeneração, conferido contra
  `COMANDOS_DE_REGENERACAO` (`avaliacao/esquema.py`) e executado por `dependencias atualizar`;
  o mapa `COMANDOS` de `avaliacao/registro.py` liga cada verificação ao comando que a produz;
- o marcador de início do bloco de resultados dos `sondagens.toml`
  (`BLOCO_RESULTADOS_INICIO`, `adaptadores/esquema.py`), que contém `sondagem executar` e
  pelo qual o leitor localiza o bloco nos arquivos já gravados.

Citam comando em texto livre: `protocolo/glossario.toml`, os comentários do `config.toml` e
os `sondagens.toml`, `adaptador.toml` e `estrategia.toml` de cada base.

Divergências levantadas no parser do `main` (2026-12-10):

| Opção | Formas atuais |
| --- | --- |
| `--retorno` | `RETORNO` (importar); repetível por ordem de consulta (sondagem); `NIVEL RETORNO` (diagnóstico da recuperação) |
| `--exportacao` | `ARQUIVO` (sondagem); `NIVEL ARQUIVO` (diagnóstico da recuperação) |
| `--data-hora` | padrão "agora" (importar); obrigatória e sem padrão (sondagem, diagnóstico) |
| `--lote` | `MANIFESTO` (importar); `ARQUIVO` de folha (sondagem); mesma regra de recusa em bloco |
| `--force` | baixa de novo as cópias de execução; não tem relação com gravação |

## Goals / Non-Goals

**Goals:** um só nome para cada coisa, o mesmo do arquivo ou da pasta da entidade; cada opção
com uma única regra, garantida pela forma como é declarada.

**Non-Goals:** mudar o cálculo de algum comando; renomear chave do `config.toml`.

## Decisions

### D1. Forma `<componente> <verbo> [opções]`

O componente é um nó da hierarquia projeto → entidade → componente. Usa-se o nó mais
específico que contém o objeto do comando: o terceiro nível quando o objeto é um
componente, a entidade (`protocolo`) quando o comando atravessa os componentes dela, e a raiz
(`projeto`) quando atravessa entidades ou trata da própria infraestrutura do projeto
(configuração, gramática, grafo de dependências, pendências, catálogo, autoteste). A regra
vale **por conferência**, não por comando atual: um comando que hoje reúne conferências de
objetos diferentes é repartido entre os componentes desses objetos (D2). O objeto de uma
conferência é o arquivo que ela pode reprovar; o que ela só lê como referência não conta. O
protocolo é a referência de quase toda conferência, e por isso a do procedimento de uma
base fica em `buscas`, e não sobe a `projeto` por ler também o protocolo. Todo o resto vai em
opção, inclusive o que hoje é posicional (`--base`, `--expressao`, `--arquivo`,
`--sondagem`, `--faceta`, `--idioma`, `--termo`, `--componente`).

Sem atributo, o verbo atua sobre o próprio componente (`projeto mostrar` exibe o estado do
projeto; `indicadores gerar`, o relatório de indicadores). O **atributo**, opção sem valor,
escolhe outro objeto dentro do componente (`projeto mostrar --configuracao`,
`indicadores medir --recuperacao`). Verbo que não atua sobre o próprio componente exige
exatamente um atributo; mais de um atributo é sempre recusado. Opção que só muda a
apresentação do mesmo objeto (`--mapa`, `--etapas`, `--json`) não é atributo. Um atributo
escolhe o objeto, nunca o verbo: `termos buscar --sugerir` continua recusado.

*Alternativas:* (a) três níveis `<entidade> <componente> <verbo>`, mais longos e sem ganho de
desambiguação, porque o componente já identifica a entidade; (b) alvo posicional
`<componente> <verbo> <alvo>`, em que o alvo seria um segundo componente disfarçado e as
opções mudariam conforme ele. O pesquisador propôs a forma D1 (2026-12-10).

*Custo aceito:* `--base wos` em vez de `wos`. As opções são nomeadas e podem vir em qualquer
ordem.

### D2. Mapeamento (proposto; revisar antes do apply)

| Atual | Novo |
| --- | --- |
| `projeto mostrar` | sem mudança (as vistas `--mapa`, `--etapas`, `--fluxo`… são apresentação, não atributo) |
| `projeto avaliar` | sem mudança |
| `configuracao mostrar` | `projeto mostrar --configuracao` |
| `gramatica mostrar` | `projeto mostrar --gramatica` |
| `pendencias mostrar` | `projeto mostrar --pendencias` |
| `dependencias mostrar [COMPONENTE]` | `projeto mostrar --dependencias [--componente C]` |
| `dependencias validar` | `projeto validar --dependencias` |
| `dependencias atualizar` | `projeto atualizar` |
| `autoteste executar` | `projeto validar --autoteste` |
| `catalogo gerar` | `projeto gerar --catalogo` |
| `documentos validar` | repartido: `protocolo validar`, `buscas validar`, `projeto validar --configuracao`, `projeto validar --dependencias` |
| `dados validar` | repartido: `buscas validar`, `corpus validar`, `projeto validar --configuracao` |
| `protocolo gerar` | sem mudança |
| `termos validar/padronizar/migrar/buscar/sugerir` | sem mudança de nome |
| `versoes validar FACETA IDIOMA TERMO` | `termos validar --versao --faceta F --idioma I --termo T` |
| `cobertura ensaiar` | `termos ensaiar` |
| `strings gerar` | `expressoes gerar` |
| `expressoes derivar` | `expressoes contar` |
| `sementes sincronizar` | sem mudança |
| `base iniciar BASE` | `buscas iniciar --base B` |
| `base gerar [BASE]` | `buscas gerar [--base B]` |
| `sondagem executar BASE SDn` | `buscas sondar --base B --sondagem SDn` |
| `execucoes importar/obter/expurgar` | `buscas importar/obter/expurgar` |
| `execucoes versoes` | `buscas versionar` |
| `indicadores gerar [BASE]` | sem mudança (`--base` passa a opção) |
| `recuperacao medir` / `diagnosticar BASE` | `indicadores medir --recuperacao` / `indicadores diagnosticar --recuperacao --base B` |
| `fidelidade medir BASE EXPRESSAO ARQUIVO` | `indicadores medir --fidelidade --base B --expressao E --arquivo A` |
| `sensibilidade medir/diagnosticar/simular BASE` | `indicadores medir/diagnosticar/simular --sensibilidade --base B` |
| `registros deduplicar/complementar/derivar` | `corpus deduplicar/complementar/derivar` |
| `filtragem derivar` | `corpus filtrar` |
| `corpus contar` (05) | sem mudança de nome; `--instantaneo` passa a `--copia` (D4) |

Componentes resultantes: `projeto`, `protocolo`, `termos`, `expressoes`, `sementes`,
`buscas`, `indicadores` e `corpus`. Ficam fora `procedimentos` e `busca`, já recusados como
nomes antigos.

Repartição das conferências. Inventário feito no código do `main` em 2026-12-10, a partir
de `coerencia.conferir` e `coerencia.relatos` (`documentos validar`) e de
`dados.conferir_dados` (`dados validar`). Cada conferência vai ao componente do arquivo que
ela pode reprovar (D1), e nenhuma regra muda.

| Conferência (função) | Origem | Arquivo conferido | Destino |
| --- | --- | --- | --- |
| termo da STR fora do QT da faceta; forma da STR (`problemas_str`); atribuição (`problemas_atribuicao`) | documentos | `[protocolo] expressoes` (STR) | `protocolo validar --expressoes` |
| âncoras, executada e relações entre expressões (`coerencia_expressoes`) | documentos | `[protocolo] expressoes` | `protocolo validar --expressoes` |
| linha de cada termo contra o aceite do ReT, duplicata no QT, registro sincronizado (`problemas_classificacao`) | documentos | `[protocolo] controle_terminologico` | `protocolo validar --termos` (também em `termos validar`, como hoje) |
| divergências editoriais da classificação, formas entre idiomas, contagens redundantes, exceções de flexão órfãs (relatos) | documentos | `[protocolo] controle_terminologico`, `[protocolo] termos` | `protocolo validar --termos` |
| critério sem justificativa; dimensão de critério não declarada | documentos | `[protocolo] criterios` | `protocolo validar --criterios` |
| ordem de execução contra a numeração das bases | documentos | `[protocolo] fontes` | `protocolo validar --fontes` |
| questão geral vazia | documentos | `[protocolo] questoes` | `protocolo validar --questoes` |
| título de semente ilegível; referência curta contra o item do Zotero | documentos | `[protocolo] sementes` | `protocolo validar --sementes` |
| protocolo legível contra a geração (`problemas_protocolo_legivel`) | documentos | `[relato] protocolo` | `protocolo validar` |
| fonte ilegível e procedimento gravado contra a geração (`problemas_bases`) | documentos e dados | pasta de cada base | `buscas validar [--base B]` |
| pasta de cada base fechada (`problemas_pastas`, parte da base) | documentos | pasta de cada base | `buscas validar [--base B]` |
| subsumidos, teto de caracteres, cobertura por faceta, sondagem sem elemento (relatos) | documentos | pasta de cada base | `buscas validar [--base B]` |
| registro das execuções: campos, cache, coleção, versão (`problemas_registro`) | dados | `execucoes.toml` de cada base | `buscas validar [--base B]` |
| citações de execução e de sondagem sem lastro | dados | pasta de cada base | `buscas validar [--base B]` |
| resultados registrados das sondagens (`problemas_sondagens_registradas`) | dados | `sondagens.toml` de cada base | `buscas validar [--base B]` |
| mapeamento das etapas e instantâneo das chaves (`problemas_do_corpus`) | dados | `execucao/auditoria_corpus` | `corpus validar` |
| chave de caminho com arquivo ausente (`problemas_documentos`) | documentos | `config.toml` | `projeto validar --configuracao` |
| caminho literal fora do `config.toml` (`problemas_caminho_literal`) | documentos | arquivos versionados | `projeto validar --configuracao` |
| pastas das entidades fechadas (`problemas_pasta_fechada`); pasta das bases só com pastas de base (`problemas_pastas`, parte do projeto) | dados e documentos | pastas das entidades | `projeto validar --configuracao` |
| limiar de recuperação das sementes fora de (0, 1] | documentos | `config.toml` `[padroes]` | `projeto validar --configuracao` |
| semântica da rubrica e do grafo (`avaliacao.rubrica.problemas`) | documentos | `[gestao] avaliacao` | `projeto validar --dependencias` |

O relatório descritivo que `documentos validar` imprime quando nada reprova
(`relatorio.relatorio`) não é conferência; sai em `protocolo validar` sem atributo.

**Componentes do protocolo como atributo, sem comando novo.** Das duas formas que o
pesquisador aceitou em 2026-12-10 (comando por componente ou flag), adota-se a flag. `protocolo validar` sem atributo roda todas as conferências do
protocolo, como `documentos validar` faz hoje depois de uma edição; com `--termos`,
`--expressoes`, `--criterios`, `--fontes`, `--questoes` ou `--sementes`, só as do componente.
`termos validar` continua sendo a validação terminológica (consultas, `--gravar` aplica as
correções) e segue executando a mesma `problemas_classificacao`: é a mesma função, logo a
mesma regra. *Alternativa:* `<componente> validar` para cada um. Foi descartada porque
criaria `criterios`, `fontes` e `questoes` como componentes de um verbo só, o defeito de que
a proposta parte, e porque obrigaria a rodar seis comandos depois de editar o protocolo.

Atributo `--configuracao` em `projeto validar`, e não `--estrutura`: as conferências que
ele reúne são todas da correspondência entre o `config.toml` e os arquivos, e o nome é o
mesmo de `projeto mostrar --configuracao`.

Onde hoje a mesma conferência roda com regras diferentes nos dois comandos (a das bases,
com igualdade em `documentos validar` e sem ela em `dados validar`), `buscas validar` adota
a mais estrita, a de `documentos validar`.

Lista de verbos: sai `executar` (passa a `validar` e `sondar`) e `versoes`, que é substantivo
(passa a `versionar`); entram `contar`, `filtrar` e `migrar`, que o parser já usa e a lista não
tinha.

Fronteiras revistas a partir da análise do pesquisador (2026-12-10):

- **`projeto` em vez de `revisao`, e sem `codigo`, `guia` nem `pendencias`.** Configuração,
  gramática, grafo de dependências, pendências, catálogo e autoteste tratam da infraestrutura
  do projeto, e não de uma entidade da revisão; ficam como atributos de `projeto`.
  *Alternativa:* `gestao`, porque o grafo e as pendências estão em `[gestao]`. Foi descartada
  porque a configuração e a gramática não estão em entidade nenhuma.
- **Medidas da busca em `indicadores`, separadas da operação em `buscas`.** Recuperação,
  fidelidade e sensibilidade são os "indicadores de qualidade da busca" do guia, e o
  relatório que as reúne é o de `indicadores gerar` (`[saidas] indicadores`). `buscas` fica
  com a operação: iniciar, gerar, sondar, importar, obter, versionar, expurgar e validar.
  *Alternativas:* `qualidade`, descartada porque `[gestao.plano] qualidade` é o plano de
  qualidade, e o comando mediria a execução com o nome do plano; `projeto`, descartada
  porque as medidas são da busca, não da infraestrutura.
- **A recuperação das sementes fica em `indicadores`, não em `sementes`.** A recuperação é
  medida da busca (da executada de cada base), com as sementes como referência; é a métrica
  que decide a passagem da busca, ao lado das demais. Em `sementes`, o comando sugeriria que
  o objeto avaliado é o conjunto-semente.
- **A cobertura lexical em `termos`.** O ensaio mostra onde os termos de cada faceta
  aparecem nas sementes, e a decisão que ele apoia é do controle terminológico (o passo
  "Montar o protocolo", com o arquivo de termos). As composições das expressões que ele
  imprime agregam esses mesmos termos.
- **`sondar` e `filtrar` são verbos** (`buscas sondar`, `corpus filtrar`), como a análise
  apontou para `sondagem` e `filtragem`.

- **As contagens das expressões ficam em `expressoes contar`** (pesquisador, 2026-12-10), e
  não em `buscas`.

### D3. Tabela declarativa de comandos e registro de opções

Um módulo próprio guarda a tabela: componente, verbo, ajuda, atributos e opções de cada
comando, e o caminho da função que o executa, em texto. O ponto de entrada monta o argparse
a partir da tabela; o catálogo lê a tabela sem importar o ponto de entrada, e
`avaliacao/comandos.py` monta o parser pela tabela para executar as arestas de regeneração.
Fora do autoteste, nenhum módulo importa o ponto de entrada.

A seção de cada componente na ajuda do topo é a entidade dele, tirada da hierarquia de
`organizacao-por-entidades`; não há lista de seções declarada à parte que possa divergir da
tabela.

As opções são declaradas **uma vez**, num registro (nome → placeholder, aridade, ajuda
base, se grava), e os comandos as citam pelo nome. Duas regras para a mesma opção ficam
impossíveis por construção. A conferência de construção passa a percorrer a tabela:
componente e verbo fora das listas, atributo sem exclusividade e comando que grava sem
`--gravar` reprovam.

*Alternativa:* manter o argparse escrito à mão e conferir as opções por varredura. Foi
descartada porque detecta o defeito em vez de impedi-lo (AGENTS.md §8).

### D4. Uma regra por opção

- Valor que se refere a uma das várias consultas submetidas vem precedido do identificador
  dela, e a opção é repetível: `--retorno CONSULTA RETORNO` na sondagem (como
  `--mensagem CONSULTA TEXTO` já é) e `--retorno NIVEL RETORNO` no diagnóstico. Com uma
  consulta só (importação), `--retorno RETORNO`. O mesmo vale para `--exportacao`.
- `--data-hora` é sempre obrigatória ao registrar e não tem padrão. O padrão "agora" da
  importação registra a hora da importação como se fosse a da consulta, o que fere a
  rastreabilidade.
- `--lote MANIFESTO`: um arquivo TOML com as entradas do registro individual, todas
  conferidas antes de gravar; uma recusa impede todas. A folha preenchida da sondagem é um
  manifesto.
  *Pendência (decisão do pesquisador, antes de 2.2):* as duas leituras do manifesto
  resolvem caminho relativo de forma diferente: `sondagens.lote` contra `config.raiz`, e
  `busca/execucao.le_manifesto` contra o diretório corrente, que é a mesma opção com dois
  significados. É preciso escolher uma base de resolução para as duas leituras e decidir se a
  leitura do manifesto passa a ter um só dono.
- `--rebaixar` substitui `--force`.
- `--copia` significa "lê o instantâneo da fonte externa que o comando usa, sem acesso à
  rede". Absorve `--instantaneo` de `corpus contar`, que lê `[execucao] instantaneo_prisma`
  em vez do Zotero, e `corpus contar` sai da lista de comandos sem `--copia`. A diferença
  entre cache (`[temporarios] zotero`) e registro (`[execucao] instantaneo_prisma`) está no
  arquivo que cada comando lê, declarado na ajuda dele, e não no nome da opção.
  *Alternativa:* manter as duas opções e registrar por que são distintas. Foi descartada
  (pesquisador, 2026-12-10): dois nomes para "sem rede, do instantâneo" é o defeito que a D4
  remove.
- `--gravar` é a única via de escrita em fonte ou registro (`[protocolo]`, `[gestao]`,
  `[execucao]`, Zotero). Hoje gravam sem ele `sondagem executar --retorno|--lote`,
  `execucoes importar` e `base iniciar`. Saída regenerável (`[saidas]`) e cache
  (`[temporarios]`) não exigem a opção.
- `--json` em todo `mostrar` e `validar`.

### D5. Nomes antigos

Componente fora da lista fechada termina com USO, sem alias nem encaminhamento, como nas
renomeações anteriores. O autoteste prova a recusa com uma amostra de cada grupo retirado e
falha quando um grupo antigo é reintroduzido numa cópia da tabela.

### D6. Nome de comando gravado em arquivo do projeto

O nome de comando que um leitor interpreta sai da tabela, nunca de texto repetido:

- o campo `comando` das arestas de regeneração de `gestao/avaliacao.toml` é conferido contra a
  tabela, e não contra uma lista própria: `COMANDOS_DE_REGENERACAO` passa a ser o conjunto dos
  comandos da tabela marcados como regeneração, e o mapa `COMANDOS` de
  `avaliacao/registro.py` só aceita comando que a tabela declara. Um nome retirado numa aresta
  reprova o grafo, como hoje reprova um comando fora do conjunto;
- o marcador de início do bloco de resultados dos `sondagens.toml` deixa de citar comando
  (`# >>> resultados registrados — gerado; não editar`). Os `sondagens.toml` existentes
  migram no mesmo bloco da troca de nomes, só no marcador: o roteiro e os resultados ficam
  byte a byte. Leitura com o marcador antigo reprova com DADOS, sem aceitar os dois.

Texto livre que cita comando (comentários, glossário, roteiros de sondagem) é atualizado na
troca de nomes, como skills e guia.

*Alternativa:* manter o marcador antigo como literal histórico. Foi descartada porque a
próxima renomeação repetiria o problema: o marcador dependeria de nome de comando.

## Risks / Trade-offs

- [A troca de nomes deixa citações órfãs em skills, guia, README e specs] → troca atômica
  num só bloco, e `projeto gerar --catalogo` acusa a citação de comando inexistente antes do commit.
- [Atributo obrigatório e exclusivo não é nativo no argparse] → é validado ao montar o
  parser a partir da tabela (D3), e não em cada comando.
- [Ter de digitar `--base`] → custo aceito em D1.
- [Deltas de citação em muitas specs] → geradas depois que o mapeamento D2 for aprovado,
  para não reescrevê-las a cada ajuste.
- [Requisito de recusa com contraprova pelo nome antigo] → "Nomes antigos recusados" e
  "Correspondência com os nomes das specs" afirmam que comandos agora retirados são aceitos.
  A delta reescreve a contraprova com o nome canônico; nome retirado só aparece como objeto
  da recusa.
- [Nome de comando em `gestao/avaliacao.toml` e no marcador das sondagens] → um nome antigo
  deixaria `dependencias atualizar` sem executar e o bloco de resultados ilegível; D6 tira a
  lista própria e o nome do marcador, e a migração entra no bloco atômico.

## Migration Plan

Troca de uma vez, sem alias. Para reverter, reverte-se o merge da branch.
