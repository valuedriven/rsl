# Spec Delta

## MODIFIED Requirements

### Requirement: Esquema do arquivo de dados
O arquivo da fonte SHALL seguir o esquema que a gramática declara, com as tabelas e os
campos de cada uma, e com o tipo, a exigência e o domínio de cada campo. Os casos abaixo
MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando a base, a tabela e o campo:
- TOML inválido;
- campo obrigatório ausente;
- campo de tipo errado;
- valor fora do domínio;
- campo desconhecido.

#### Scenario: Situação fora do domínio
- **WHEN** um elemento de `[[sintaxe]]` da WoS tem `situacao = "medido"`
- **THEN** a leitura da WoS reprova com PROTOCOLO_ILEGIVEL, nomeando `sintaxe`, `situacao`
  e os valores admitidos; as demais bases não são afetadas

#### Scenario: Campo desconhecido
- **WHEN** `[cobertura]` da Scopus traz `plurais = "explícito"`
- **THEN** a leitura da Scopus reprova, nomeando o campo desconhecido

#### Scenario: Tabelas do esquema
- **WHEN** se executa `documentos gramatica`
- **THEN** o grupo da fonte traz as tabelas `[[sintaxe]]`, `[[criterios]]`, `[cobertura]`,
  `[[reducao]]`, `[composicao]`, `[[consultas_de_campo]]`, `[[subconjuntos]]`,
  `[[radical]]`, `[execucao]`, `[[regras_de_montagem]]`, `[[curadas]]`, `[[sementes]]`,
  `ressalvas`, `[[sondagens]]` e `[prosa]`

### Requirement: Fonte localizada pela sigla
A fonte do procedimento de cada base SHALL ser um único arquivo TOML, localizado pela sigla
no padrão `[documentos] procedimento_fonte` do `config.toml`, que MUST conter `{sigla}`. A
prosa da fonte fica no próprio arquivo, na tabela `[prosa]`. Arquivo inexistente MUST
reprovar com PROTOCOLO_ILEGIVEL, nomeando a base e o caminho procurado. Pasta com o nome da
sigla ao lado do arquivo MUST reprovar a base, nomeando a pasta: a fonte é uma só.

#### Scenario: Fonte ausente
- **WHEN** a tabela de bases do protocolo traz `eric` e não existe
  `docs/procedimentos/eric.toml`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando BD3, `eric` e o caminho

#### Scenario: Padrão sem a sigla
- **WHEN** `[documentos] procedimento_fonte` não contém `{sigla}`
- **THEN** o comando termina com CONFIGURACAO, nomeando a chave

#### Scenario: Pasta antiga deixada para trás
- **WHEN** existem `docs/procedimentos/wos.toml` e a pasta `docs/procedimentos/wos/`
- **THEN** `documentos conferir` reprova a WoS, nomeando a pasta

### Requirement: Fragmentos de prosa com nome fixo
A tabela `[prosa]` da fonte SHALL admitir só os campos de texto que a gramática declara,
cada um em markdown, em texto de várias linhas:
- `notas_sintaxe`;
- `estrategia_de_proximidade`;
- `como_executar`, obrigatório;
- `variantes`;
- `notas_execucao`;
- `notas_sementes`.

Campo de nome desconhecido em `[prosa]`, ou a falta de `como_executar`, MUST reprovar a base
com PROTOCOLO_ILEGIVEL, nomeando o campo e os nomes admitidos.

#### Scenario: Fragmento com nome errado
- **WHEN** a fonte da BRAPCI traz `[prosa] variante`
- **THEN** a leitura da BRAPCI reprova, nomeando o campo e os nomes admitidos

### Requirement: Fragmento não quebra o esqueleto
Os casos abaixo MUST reprovar a base com PROTOCOLO_ILEGIVEL, nomeando o campo de `[prosa]` e
a linha dentro dele:
- título de nível 1 a 3 em qualquer campo de `[prosa]`;
- título `####` fora de `[prosa] variantes`;
- a linha `- Execução:` em qualquer campo de `[prosa]`.

#### Scenario: Título que quebraria o esqueleto
- **WHEN** `[prosa] como_executar` da Scopus traz `## Passos`
- **THEN** a leitura da Scopus reprova, nomeando o campo e a linha

### Requirement: Campo pendente impede a geração
O valor `PENDENTE` num campo da fonte, e a linha `PENDENTE` num campo de `[prosa]`,
SHALL marcar o que ainda não foi apurado. A fonte com marca pendente MUST reprovar a leitura
da base com PROTOCOLO_ILEGIVEL. A reprovação SHALL listar de uma vez todas as marcas, com
tabela e campo, e linha quando o campo é de `[prosa]`. `procedimentos gerar` MUST NOT gravar o procedimento
dessa base.

#### Scenario: Fonte recém-iniciada
- **WHEN** a fonte da base `lisa` foi criada por `procedimentos iniciar lisa` e ainda não foi
  preenchida
- **THEN** `procedimentos gerar lisa` reprova, listando todos os campos `PENDENTE`, e não
  grava

### Requirement: Início da fonte de uma base nova
`python3 -m rsl procedimentos iniciar <sigla>` SHALL criar, de forma atômica, o arquivo
da fonte da base, com `[prosa] como_executar`. O que é derivável do protocolo,
do quadro e do arquivo de sementes vem preenchido; o que exige apuração na base ou decisão do
pesquisador vem com a marca `PENDENTE`. `plural` vem `explícito`, que vale até a lematização
ser medida.

#### Scenario: O que vem preenchido
- **WHEN** se executa `procedimentos iniciar lisa` para base registrada no protocolo
- **THEN** a fonte traz preenchidos uma linha de `[[criterios]]` por critério do protocolo
  (`ids` e `rotulo`), os idiomas do quadro por faceta, `plural = "explícito"`, uma linha de
  `[[sementes]]` por semente com `lisa` em `bases` e um elemento de `[[sintaxe]]` por
  categoria mínima, `nao_verificado`; e não traz o campo `camadas`

#### Scenario: O que vem pendente
- **WHEN** se executa `procedimentos iniciar lisa`
- **THEN** vêm com `PENDENTE` o destino e o *como* de cada critério, o teto, as derivações,
  a composição, a forma de execução, a sondagem de cada elemento e `[prosa] como_executar`

### Requirement: Início recusado
`procedimentos iniciar` MUST recusar-se, sem gravar e nomeando o motivo, quando a sigla não
está na tabela de bases do protocolo, porque base nova é decisão de escopo, com o código USO,
e quando o arquivo da fonte já existe, para não sobrescrever trabalho, com o código USO.

#### Scenario: Base fora do protocolo
- **WHEN** se executa `procedimentos iniciar lisa` e o protocolo não tem a sigla `lisa`
- **THEN** o comando nada grava e diz que a base precisa primeiro ser registrada no
  protocolo

#### Scenario: Fonte já existente
- **WHEN** se executa `procedimentos iniciar wos`
- **THEN** o comando nada grava e nomeia o arquivo existente

#### Scenario: Esqueleto preenchido do que é derivável
- **WHEN** o protocolo registra a base `lisa` e se executa `procedimentos iniciar lisa`
- **THEN** a fonte traz todos os IDs de critério do protocolo, as sementes com `lisa` em
  `bases` e um elemento de sintaxe por categoria mínima, e `documentos conferir` reprova a
  base por campos pendentes, listando-os

### Requirement: Autoteste prova a fonte
O autoteste SHALL injetar, numa cópia da fonte de uma única base, um defeito de cada vez
para cada validação desta capacidade, e exigir PROTOCOLO_ILEGIVEL só naquela base. SHALL
também iniciar, numa cópia do protocolo com uma base fictícia, a fonte por `procedimentos
iniciar` e exigir as recusas e os campos pendentes. Cada caso MUST falhar com a validação
correspondente desligada.

#### Scenario: Defeitos cobertos
- **WHEN** se executa `projeto autoteste`
- **THEN** há caso para campo obrigatório ausente, campo desconhecido, valor fora do domínio,
  categoria mínima sem elemento, medição sem citação, filtro sem cláusula, campo de `[prosa]`
  desconhecido, título proibido em campo de `[prosa]`, marca `PENDENTE` e pasta antiga ao
  lado do arquivo

#### Scenario: Validação desligada
- **WHEN** a exigência de citação na medição é desligada
- **THEN** o caso da medição sem citação falha
