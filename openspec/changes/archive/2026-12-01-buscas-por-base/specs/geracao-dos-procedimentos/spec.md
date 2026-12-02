# Spec Delta

## ADDED Requirements

### Requirement: Sete seções do procedimento
O esqueleto do procedimento SHALL ter, nesta ordem, as seções: 1. estado de verificação da
sintaxe e capacidades; 2. critérios de elegibilidade e sua implementação; 3. strings por
faceta e declaração de cobertura; 4. expressões e consultas operacionais; 5. conjunto-semente
e procedimento de aderência; 6. instruções de execução, exportação, registro, variantes e
ressalvas; 7. sondagens pendentes e registradas.

#### Scenario: Títulos e ordem
- **WHEN** se gera o procedimento de qualquer base
- **THEN** os títulos de nível 2 são os sete acima, nessa ordem, cada um com o seu número

#### Scenario: Como executar na §6
- **WHEN** se gera o procedimento da WoS
- **THEN** "Como executar" e "Variantes previstas" vêm na §6, antes das ressalvas, e a §4
  traz só a composição, a tabela de execução e os blocos das expressões

#### Scenario: Sondagens na §7
- **WHEN** a WoS tem a SD9 sem resultado e oito sondagens registradas
- **THEN** a §7 traz `### Sondagens a executar` com a SD9 e `### Sondagens registradas` com
  as oito, e a §1 traz só a tabela de sintaxe e a de capacidades

## MODIFIED Requirements

### Requirement: Procedimento inteiro é saída de geração
O procedimento de busca de cada base, no arquivo `procedimento.md` da pasta da base
(`pasta-de-busca-por-base`), SHALL ser inteiramente produzido por `procedimentos gerar`.
Nenhuma parte dele é autoral, e toda correção se faz na fonte, no protocolo ou no arquivo de
sementes.

#### Scenario: Prosa vem da fonte
- **WHEN** o pesquisador reescreve `[prosa] como_executar` de `buscas/wos/estrategia.toml` e
  executa `procedimentos gerar wos --gravar`
- **THEN** a subseção "Como executar" de `buscas/wos/procedimento.md` passa a ser o campo
  reescrito, e nada mais muda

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
  | §6 como executar, variantes, ressalvas | `[prosa] como_executar`, `[prosa] variantes`, `ressalvas` |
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
