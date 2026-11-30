# Spec Delta

## MODIFIED Requirements

### Requirement: Procedimento inteiro é saída de geração
O procedimento de busca de cada base, no caminho de `[documentos] procedimento`, SHALL ser
inteiramente produzido por `procedimentos gerar`. Nenhuma parte dele é autoral, e toda
correção se faz na fonte, no protocolo ou no arquivo de sementes.

#### Scenario: Prosa vem da fonte
- **WHEN** o pesquisador reescreve `[prosa] como_executar` de `docs/procedimentos/wos.toml` e
  executa `procedimentos gerar wos --gravar`
- **THEN** a subseção "Como executar" do procedimento da WoS passa a ser o campo
  reescrito, e nada mais muda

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
  | §1 tabela, roteiro de sondagens, notas | `[[sintaxe]]`, `[[sondagens]]`, `[prosa] notas_sintaxe` |
  | §1 sondagens registradas | `[dados] sondagens`, com a leitura e a conclusão lidas da fonte |
  | §2 | `[[criterios]]`, com os IDs conferidos contra o protocolo |
  | §3 mapa, declaração, redução | facetas do protocolo, `[cobertura]`, `[[reducao]]` |
  | §3 blocos de string | STR do protocolo, `[cobertura]`, `[composicao]`, `[[subconjuntos]]`, `[[radical]]` e flexão |
  | §4 composição e tabela de execução | composição e papéis do protocolo; `[execucao]` |
  | §4 linhas fixas | texto fixo da gramática, condicionado ao estatuto das expressões; `[prosa] notas_execucao` |
  | §4 montagem, curadas, proximidade | `[[regras_de_montagem]]`, `[[curadas]]`, `[prosa] estrategia_de_proximidade` |
  | §4 expressões e blocos | composição do protocolo, blocos de string, `[composicao]`, cláusulas de `[[criterios]]`, partição |
  | §4 como executar, variantes | `[prosa] como_executar`, `[prosa] variantes` |
  | §5 | sementes cuja lista `bases` contém a sigla, observação de `[[sementes]]` da fonte, texto fixo, `[prosa] notas_sementes` |
  | §6 | `ressalvas` |

#### Scenario: Semente com DOI no arquivo de sementes
- **WHEN** a SE1 tem `doi` no arquivo de sementes e `bases = ["brapci"]`
- **THEN** a linha da SE1 no procedimento da BRAPCI traz o DOI

#### Scenario: Resultado registrado sem o registro das execuções
- **WHEN** a SD1 da Scopus tem resultado em `data/sondagens.json` e `data/consulta_bases.json`
  não existe
- **THEN** a tabela das sondagens registradas da Scopus traz a citação e a data do resultado: o gerador não lê o
  registro das execuções

### Requirement: Esqueleto único
Todo procedimento gerado SHALL ter o mesmo esqueleto, declarado na gramática:
- os títulos e a sua ordem;
- o separador entre seções;
- as colunas das tabelas;
- o formato do título de cada expressão, `### EBn (<função>)`;
- a linha `- Execução: <forma>`.

A subseção opcional SHALL aparecer só quando há dado ou campo de `[prosa]` que a alimente. Número
calculado (de consultas, de termos, de partes) MUST NOT aparecer em prosa. O rótulo "parte k
de n" das partições é a única exceção.

#### Scenario: Subseção sem fonte
- **WHEN** a fonte da Scopus não tem `[prosa] estrategia_de_proximidade`
- **THEN** o procedimento da Scopus não tem a subseção "Estratégia de proximidade"

#### Scenario: Linha condicionada ao estatuto
- **WHEN** a fonte da BRAPCI declara EB2 e EB3 como derivadas que não se executam
- **THEN** o procedimento da BRAPCI não traz a linha de fidelidade, e traz a de
  sensibilidade, porque a sonda se executa
