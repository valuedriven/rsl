# Spec Delta — geracao-dos-procedimentos

## MODIFIED Requirements

### Requirement: Origem de cada parte do procedimento
O conteúdo de cada parte do procedimento gerado SHALL vir só da origem que a gramática
declara para ela: o protocolo, o arquivo de sementes filtrado pela base, a fonte da base, o
arquivo de exceções, o arquivo de sondagens ou o texto fixo. Os cenários dão a
correspondência.

#### Scenario: Correspondência das partes
- **WHEN** se gera o procedimento de qualquer base
- **THEN** cada parte vem desta origem:

  | Parte | Origem |
  | --- | --- |
  | título | nome da base na tabela de bases do protocolo |
  | §1 tabela, roteiro de sondagens, notas | `[[sintaxe]]`, `[[sondagens]]`, `notas_sintaxe.md` |
  | §1 resultado registrado de cada sondagem | `[dados] sondagens`, com a leitura lida da fonte |
  | §2 | `[[criterios]]`, com os IDs conferidos contra o protocolo |
  | §3 mapa, declaração, redução | facetas do protocolo, `[cobertura]`, `[[reducao]]` |
  | §3 blocos de string | STR do protocolo, `[cobertura]`, `[composicao]`, `[[subconjuntos]]`, `[[radical]]` e flexão |
  | §4 composição e tabela de execução | composição e papéis do protocolo; `[execucao]` |
  | §4 linhas fixas | texto fixo da gramática, condicionado ao estatuto das expressões; `notas_execucao.md` |
  | §4 montagem, curadas, proximidade | `[[regras_de_montagem]]`, `[[curadas]]`, `estrategia_de_proximidade.md` |
  | §4 expressões e blocos | composição do protocolo, blocos de string, `[composicao]`, cláusulas de `[[criterios]]`, partição |
  | §4 como executar, variantes | `como_executar.md`, `variantes.md` |
  | §5 | sementes cuja lista `bases` contém a sigla, observação de `[[sementes]]` da fonte, texto fixo, `notas_sementes.md` |
  | §6 | `ressalvas` |

#### Scenario: Semente com DOI no arquivo de sementes
- **WHEN** a SE1 tem `doi` no arquivo de sementes e `bases = ["brapci"]`
- **THEN** a linha da SE1 no procedimento da BRAPCI traz o DOI

#### Scenario: Resultado registrado sem o registro das execuções
- **WHEN** a SD1 da Scopus tem resultado em `data/sondagens.json` e `data/execucoes.json`
  não existe
- **THEN** o roteiro da Scopus traz a citação e a data do resultado: o gerador não lê o
  registro das execuções
