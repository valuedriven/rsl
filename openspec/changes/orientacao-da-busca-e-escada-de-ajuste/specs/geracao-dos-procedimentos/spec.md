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
  | §3 mapa, declaração, redução | facetas do protocolo, `[cobertura]`, `[[reducao]]` |
  | §3 blocos de string | STR do protocolo, `[cobertura]`, `[composicao]`, `[[subconjuntos]]`, `[[radical]]` e flexão |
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
  `data/consulta_bases.json` não existe
- **THEN** a tabela das sondagens registradas da Scopus traz a citação e a data do
  resultado: o gerador não lê o registro das execuções

## ADDED Requirements

### Requirement: Variantes ordenadas pela escada
A subseção "Variantes previstas" da §6 SHALL abrir com a orientação geral do protocolo e
trazer as variantes agrupadas por classe, nesta ordem: contingência, revocação, precisão,
medição. Nas classes `revocacao` e `precisao`, a ordem SHALL ser a dos degraus na escada do
protocolo, e, dentro do mesmo degrau, a da declaração; o título de cada variante SHALL
trazer o degrau e o ajuste da escada. A ordem
de declaração no `estrategia.toml` MUST NOT alterar a ordem gerada. Cada variante SHALL
trazer o disparo, com o parâmetro citado pelo nome e pelo comando que exibe o valor, sem
transcrever o valor, e o texto fixo da sua classe:
- contingência: a forma se registra como adaptação, e a união das partes é por
  deduplicação;
- revocação e precisão: o degrau se mede contra o conjunto-semente; degrau com recuperação
  das sementes abaixo do limiar é reprovado; a adoção exige emenda;
- precisão no degrau do operador `NOT`, além disso: antes da adoção, listar e inspecionar os
  registros que a negação retira;
- medição: executada fora do corpus, nunca como forma de execução.

#### Scenario: Ordem pela escada
- **WHEN** a WoS declara, nesta ordem, variantes nos degraus `P3`, `P1` e `R3`
- **THEN** a §6 traz `R3` na revocação e, na precisão, `P1` antes de `P3`

#### Scenario: Disparo por volume
- **WHEN** a Scopus declara uma variante de precisão com `disparo = "volume"`
- **THEN** o texto do disparo cita `capacidade_triagem` e `python3 -m rsl configuracao
  mostrar`, e não traz o número

#### Scenario: Negação
- **WHEN** a ERIC declara uma variante no degrau da escada cujo ajuste é o operador `NOT`
- **THEN** a variante gerada traz a exigência de listar e inspecionar os registros retirados

#### Scenario: Base sem variantes
- **WHEN** a fonte de uma base não declara `[[variantes]]`
- **THEN** a §6 não traz a subseção "Variantes previstas"
