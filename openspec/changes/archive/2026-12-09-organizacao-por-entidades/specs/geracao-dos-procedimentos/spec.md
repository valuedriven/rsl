## MODIFIED Requirements

### Requirement: Procedimento inteiro é saída de geração
O procedimento de busca de cada base, no arquivo `procedimento.md` da pasta da base
(`pasta-de-busca-por-base`), SHALL ser inteiramente produzido por `base gerar`.
Nenhuma parte dele é autoral, e toda correção se faz na fonte, no protocolo ou no arquivo de
sementes.

#### Scenario: Prosa vem da fonte
- **WHEN** o pesquisador reescreve `[prosa] como_executar` do `estrategia.toml` da pasta `wos` de `[execucao] buscas` e
  executa `base gerar wos --gravar`
- **THEN** a subseção "Como executar" do `procedimento.md` da pasta `wos` de `[execucao] buscas` passa a ser o campo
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
  | §6 como executar, ressalvas | `[prosa] como_executar`, `ressalvas` |
  | §6 variantes previstas | orientação geral e escada do protocolo, `[[variantes]]` do `estrategia.toml`, texto fixo da regra de cada classe |
  | §7 roteiro | `[[sondagens]]` do `sondagens.toml`, sem resultado registrado |
  | §7 sondagens registradas | bloco de resultados do `sondagens.toml`, com a leitura e a conclusão lidas do roteiro |

#### Scenario: Semente com DOI no arquivo de sementes
- **WHEN** a SE1 tem `doi` no arquivo de sementes e `bases = ["brapci"]`
- **THEN** a linha da SE1 no procedimento da BRAPCI traz o DOI

#### Scenario: Resultado registrado sem o registro das execuções
- **WHEN** a SD1 da Scopus tem resultado no `sondagens.toml` da Scopus e
  o arquivo de `[execucao] registro` não existe
- **THEN** a tabela das sondagens registradas da Scopus traz a citação e a data do
  resultado: o gerador não lê o registro das execuções
