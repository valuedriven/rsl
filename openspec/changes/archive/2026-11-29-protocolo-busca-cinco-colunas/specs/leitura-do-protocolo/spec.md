# Spec Delta

## MODIFIED Requirements

### Requirement: Nenhum parâmetro fixado no código
O código de `src/` MUST NOT conter valor de parâmetro do projeto. São parâmetros:

- composição e papel das expressões;
- âncoras, recorte e limiares;
- dimensões de critério;
- instrumentos (sigla, modo, caminho, idiomas, facetas);
- bases (sigla, procedimento de busca);
- idiomas do quadro;
- caminhos e nomes dos arquivos de dados, de entrada e de saída;
- campos da planilha;
- o caminho do próprio protocolo.

Todo parâmetro SHALL vir do protocolo, do procedimento de busca da base ou do `config.toml` na raiz. O
autoteste MUST NOT ser exceção. As cópias defeituosas que ele produz SHALL ser geradas a
partir da estrutura lida do protocolo corrente (por exemplo, "a última semente lida" ou "a
primeira base da tabela"), e não de literais do texto vigente.

Docstrings e mensagens MUST NOT descrever a composição, as siglas ou os valores vigentes
como se fossem do código.

#### Scenario: Busca por valor fixado
- **WHEN** se procura em `src/` por constante de parâmetro (ex.: `0.80`, `2017`, `"EB4"`,
  `"tbci"`, `"wos"`, `"pt"`, `"SE10"`, `"consulta_bases.json"`)
- **THEN** não há ocorrência, inclusive no autoteste

#### Scenario: Emenda legítima não quebra o autoteste
- **WHEN** o protocolo ganha uma semente nova, troca a sigla de uma base de forma coerente
  com os procedimentos de busca, ou `config.toml` altera `padroes.sensibilidade` dentro do
  válido
- **THEN** `documentos conferir` passa, e `projeto autoteste` executa os mesmos grupos de casos, sem caso
  "mutação não aplicada"

### Requirement: Conferência verifica coerência interna
`--conferir` SHALL reprovar contradições internas: termo de STR ausente das linhas do CT
que compõem a STR da faceta (regra de `geracao-das-strings`);
STR diferente da STR esperada calculada do quadro ("STR é a união do quadro da faceta", em
`geracao-das-strings`); termo do quadro em mais de uma faceta; expressão sem as âncoras;
executada que não seja a união das específicas; semente sem base ou com base fora da tabela
de bases; dimensão de critério em uso não declarada no protocolo. A sonda ser a conjunção
das âncoras é garantida pela identificação ("Executada e sonda identificadas pela
composição") e não é conferida de novo. A faixa de sensibilidade é parâmetro da
configuração e é validada na leitura de `config.toml`, não na coerência do protocolo.

#### Scenario: Termo da string fora do quadro
- **WHEN** uma STR contém um termo que não consta das linhas do CT que compõem a STR da sua
  faceta
- **THEN** `--conferir` reprova, nomeando a faceta e o termo

#### Scenario: STR divergente da gerada
- **WHEN** o CT3 deixou de ter `practice` e a STR3 do protocolo ainda o contém, ou o CT3
  ganhou um termo que a STR não tem
- **THEN** `--conferir` reprova, nomeando a faceta, os termos a mais e a menos, e
  `strings gerar` como correção

#### Scenario: Subsumido presente na STR
- **WHEN** a STR1 contém `"ontology"` e `"domain ontology"`
- **THEN** `--conferir` reprova a STR1 como divergente da gerada, nomeando `domain ontology`
  como subsumido por `ontology`

#### Scenario: Termo em duas facetas do quadro
- **WHEN** `nível de ensino` consta do CT2 e do CT4
- **THEN** `--conferir` reprova, nomeando o termo e as duas facetas

#### Scenario: Mesma forma em idiomas da mesma faceta
- **WHEN** `contexto de uso` consta das colunas pt e es do CT4
- **THEN** `--conferir` não reprova por atribuição única

#### Scenario: Dimensão de critério com grafia do protocolo
- **WHEN** a lista de dimensões em uso tem "Idioma" e o protocolo declara CE3 com "Idioma"
- **THEN** `--conferir` não reprova por dimensão de critério

#### Scenario: Distribuição das sementes não é declarada em prosa
- **WHEN** o conjunto-semente está só no arquivo de sementes, sem parágrafo de incidências
  no protocolo
- **THEN** `--conferir` não reprova por distribuição; a distribuição por base é calculada do
  campo `bases` do arquivo e exibida

### Requirement: Composição das expressões na forma estrita
A coluna "Expressão" da tabela de expressões SHALL ser lida na forma estrita
`STRn AND STRn AND (STRn OR STRn)`: `AND` em maiúsculas é a única conjunção e `OR`, em
maiúsculas, só aparece dentro de parênteses. Qualquer outra forma MUST reprovar a leitura
com mensagem que nomeie a expressão.

#### Scenario: Forma estrita
- **WHEN** a expressão é `STR1 AND STR2 AND (STR3 OR STR4)`
- **THEN** a composição lida tem os grupos `[STR1]`, `[STR2]` e `[STR3, STR4]`

#### Scenario: Conjunção fora da forma estrita
- **WHEN** a expressão usa `+` ou `and` como conjunção
- **THEN** a leitura reprova nomeando a expressão e a forma esperada

### Requirement: Cabeçalho da tabela de expressões conferido
O cabeçalho da tabela "Expressões de busca" SHALL coincidir exatamente, na ordem, com as
colunas declaradas na gramática: `ID`, `Expressão`, `Finalidade`, `Execução` e `Uso dos
resultados`. Cabeçalho diferente MUST reprovar a leitura com PROTOCOLO_ILEGIVEL e com
mensagem que mostre o cabeçalho lido e o esperado. As colunas "Finalidade", "Execução" e
"Uso dos resultados" são texto livre: o leitor não extrai delas referências, notas nem
faixa de sensibilidade.

#### Scenario: Coluna renomeada
- **WHEN** a coluna "Expressão" aparece como "Combinação de Strings"
- **THEN** a leitura reprova, mostrando o cabeçalho lido e o esperado

#### Scenario: Cabeçalho anterior de três colunas
- **WHEN** a tabela traz `ID | Expressão de busca | Função protocolar`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, mostrando o cabeçalho esperado

#### Scenario: Cabeçalho antigo
- **WHEN** a tabela traz `ID expressão | Natureza | Expressão de busca | Detalhamento`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, mostrando o cabeçalho esperado

## ADDED Requirements

### Requirement: Notas operacionais das expressões
A seção "Expressões de busca" MAY admitir a subseção opcional `### Notas operacionais`,
com uma tabela de explicação das expressões. A subseção é texto humano: o leitor MUST NOT
extrair dela parâmetro, referência `(Nn)` ou faixa de sensibilidade, e a ausência da
subseção MUST NOT reprovar.

#### Scenario: Notas operacionais presentes
- **WHEN** a subseção traz a tabela "Item | Regra operacional" com as linhas EB1–EB3, EB4 e
  EB5
- **THEN** a leitura aprova e nenhum parâmetro é lido da subseção

#### Scenario: Sem notas operacionais
- **WHEN** a seção "Expressões de busca" termina na tabela de expressões
- **THEN** a leitura aprova

### Requirement: Faixa de sensibilidade vinda da configuração
A faixa de sensibilidade SHALL ser o par `padroes.sensibilidade` do `config.toml`, com
`0 ≤ inferior < superior ≤ 1`; o protocolo MUST NOT declarar a faixa. `configuracao
mostrar` SHALL exibir o valor em uso com origem `padrão (config.toml)`. Valor com inferior
maior ou igual ao superior, ou fora do intervalo 0–1, MUST terminar com CONFIGURACAO,
nomeando a chave.

#### Scenario: Protocolo remete à configuração
- **WHEN** a linha da EB5 remete a `[padroes] sensibilidade` e o `config.toml` traz
  `[0.05, 0.15]`
- **THEN** a faixa em uso é 5% a 15%, com origem `padrão (config.toml)`

#### Scenario: Faixa declarada no protocolo é ignorada
- **WHEN** uma cópia do protocolo traz `< 2%` e `> 9%` na coluna "Uso dos resultados" da EB5
- **THEN** a faixa em uso continua sendo a de `padroes.sensibilidade`

#### Scenario: Faixa inválida na configuração
- **WHEN** `config.toml` traz `padroes.sensibilidade = [0.15, 0.05]`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.sensibilidade` e dizendo
  que o inferior deve ser menor que o superior

#### Scenario: Faixa fora do intervalo 0–1
- **WHEN** `config.toml` traz `padroes.sensibilidade = [0.05, 1.5]`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.sensibilidade` e o
  intervalo 0–1

## REMOVED Requirements

### Requirement: Notas explicativas das expressões
**Reason**: A subseção deixa de ter itens `- Nn —` e referências `(Nn)`. O conteúdo
operacional passa para as colunas "Execução" e "Uso dos resultados" e para a tabela de
"Notas operacionais", que é texto humano.

**Migration**: Não há nota a converter. O conteúdo de N1–N4 foi condensado na tabela de
expressões e na tabela de notas operacionais; nenhum identificador de nota permanece.

### Requirement: Faixa de sensibilidade lida da nota da executada
**Reason**: O limiar de decisão deixa de ser declarado no protocolo e passa a ser o par
`padroes.sensibilidade` do `config.toml`, com a regra de decisão no comentário da chave.

**Migration**: Use `padroes.sensibilidade`; o valor e a origem aparecem em `configuracao
mostrar`. A validação de inferior menor que superior fica na leitura da configuração.
