## MODIFIED Requirements

### Requirement: Origem de cada parte do procedimento
O conteúdo de cada parte do procedimento gerado SHALL vir só da origem que a gramática
declara para ela: o protocolo, o arquivo de sementes filtrado pela base, os arquivos da
fonte da base, o arquivo de exceções, os resultados registrados das sondagens ou o texto
fixo. Os cenários dão a correspondência.

#### Scenario: Correspondência das partes
- **WHEN** se gera o procedimento de qualquer base
- **THEN** cada parte vem desta origem:

  | Parte | Origem |
  | --- | --- |
  | título | nome da base na tabela de bases do protocolo |
  | §1 tabela de sintaxe, notas | `[[sintaxe]]` e `[prosa] notas_sintaxe` do `adaptador.toml`, com a situação e a citação calculadas |
  | §1 capacidades | `[adaptador]` do `adaptador.toml`, com o estado calculado |
  | §2 | `[[criterios]]` do `estrategia.toml`, com os IDs conferidos contra o protocolo |
  | §3 mapa, declaração, redução | facetas do protocolo, `[cobertura]`, `reducao` da tabela do termo em `[protocolo] termos` |
  | §3 blocos de string | STR do protocolo, `[cobertura]`, `[composicao]`, `[[subconjuntos]]`, `subconjuntos` da tabela do termo, `[[radical]]` e flexão |
  | §4 composição e tabela de execução | composição e papéis do protocolo; `[execucao]` |
  | §4 montagem, curadas, proximidade | `[[regras_de_montagem]]` do `adaptador.toml`, `[[curadas]]`, `[prosa] estrategia_de_proximidade` |
  | §4 expressões e blocos | composição do protocolo, blocos de string, `[composicao]`, cláusulas de `[[criterios]]`, partição |
  | §5 | sementes cuja lista `bases` contém a sigla, observação de `[[sementes]]` do `estrategia.toml`, texto fixo, `[prosa] notas_sementes` |
  | §6 linhas fixas | texto fixo da gramática, condicionado ao estatuto das expressões; `[prosa] notas_execucao` |
  | §6 como executar, ressalvas | `[prosa] como_executar`, `ressalvas` |
  | §6 variantes previstas | orientação geral e escada do protocolo, `[[variantes]]` do `estrategia.toml`, texto fixo da regra de cada classe |
  | §7 roteiro | `[[sondagens]]` do `sondagens.toml`, sem resultado registrado |
  | §7 sondagens registradas | bloco de resultados do `sondagens.toml`, com a leitura e a conclusão lidas do roteiro |

#### Scenario: Semente com DOI no arquivo de sementes
- **WHEN** a SE1 tem `doi` no arquivo de sementes e `bases = ["brapci"]`
- **THEN** a linha da SE1 no procedimento da BRAPCI traz o DOI

#### Scenario: Resultado registrado sem o registro das execuções
- **WHEN** a SD1 da Scopus tem resultado no `sondagens.toml` da Scopus e
  nenhuma base tem `execucoes.toml`
- **THEN** a tabela das sondagens registradas da Scopus traz a citação e a data do
  resultado: o gerador não lê o registro das execuções

### Requirement: Composição dos blocos de string por faceta
O bloco de string de cada faceta SHALL conter os termos da string genérica produzida pelo
engine a partir da STR visual, nos idiomas que `[cobertura]` declara, menos a redução, depois
da seleção das classes de derivação do adaptador, sem filtro por linha do controle
terminológico. Somam-se a eles as formas de número da flexão (`flexao-dos-termos`), na ordem
da string genérica, cada uma logo depois do seu termo. Termo repetido entra uma vez. O campo,
a forma do campo e as aspas SHALL ser os de `[composicao]`.

#### Scenario: Termo novo na STR
- **WHEN** a string genérica de FCT2 ganha `plataforma educacional`, sem exceção, e a fonte
  da Scopus declara FCT2 em pt com plural explícito
- **THEN** o ensaio de `buscas gerar --base scopus` lista, em STR2 e em cada expressão com
  FCT2, `"plataforma educacional"` e `"plataformas educacionais"` a acrescentar

#### Scenario: Variante de padrão
- **WHEN** a string genérica de FCT3 traz `prática educacional` e a base declara a classe
  `padrao`
- **THEN** o bloco de STR3 traz também `prática de ensino`, no mesmo idioma do termo, com a
  origem da variante

#### Scenario: Classe não declarada
- **WHEN** a base não declara a classe `padrao`
- **THEN** o bloco de STR3 não traz as variantes de padrão

#### Scenario: Termo reduzido
- **WHEN** a tabela de `massive open online course` (FCT2) em `[protocolo] termos` traz
  `reducao = { eric = "…" }`
- **THEN** nenhum bloco da ERIC o contém

#### Scenario: Prefixo por termo e aspas só na locução
- **WHEN** a fonte da ERIC declara FCT3 com campo `abstract`, `forma = "prefixa"` e
  `aspas = "locucao"`
- **THEN** o bloco de STR3 traz `abstract:pedagogy` e `abstract:"teaching strategy"`
