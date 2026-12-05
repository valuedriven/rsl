## ADDED Requirements

### Requirement: Subitem de script em uma linha
No guia, o subitem `Script:` ou `Script principal:` de um passo SHALL ocupar uma só linha,
sem linha de continuação: a citação do comando e uma frase sobre o seu papel no passo. A
conferência do catálogo MUST reprovar com REPROVADO o subitem com continuação, nomeando o
passo e o comando, sem interromper as demais conferências. Os demais rótulos continuam
admitindo continuação.

#### Scenario: Script em uma linha
- **WHEN** um passo traz `  - Script principal: \`python3 -m rsl busca sondar --folha\` — grava a folha de sessão`
- **THEN** a conferência aceita o subitem

#### Scenario: Script com continuação
- **WHEN** a linha seguinte a um subitem `Script:` é uma continuação indentada que não
  começa por `-`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo e o comando do subitem

#### Scenario: Ordem com continuação
- **WHEN** um subitem `Ordem:` continua na linha seguinte
- **THEN** a conferência não reprova por isso

### Requirement: Citação de comando sem sinopse
A citação num subitem de script SHALL conter só `python3 -m rsl`, o caminho do comando e as
opções `--longas` que distinguem o uso no passo. Placeholder, posicional, valor de opção,
colchete ou reticência na citação MUST reprovar com REPROVADO, nomeando o passo, o comando
e o token, sem interromper as demais conferências. `documentos gramatica` SHALL declarar
esta regra e a da linha única na descrição dos dois rótulos de script.

#### Scenario: Citação com placeholder
- **WHEN** um subitem `Script principal:` cita `python3 -m rsl busca sondar SIGLA SDn`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `SIGLA`

#### Scenario: Citação com valor de opção
- **WHEN** um subitem `Script:` cita `python3 -m rsl busca importar --retorno RETORNO`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `RETORNO`

#### Scenario: Gramática exibida
- **WHEN** se executa `python3 -m rsl documentos gramatica`
- **THEN** a descrição de `Script principal` e de `Script` diz que o subitem tem uma linha
  e que a citação traz só o caminho e as opções que distinguem o uso

#### Scenario: Autoteste da linha única e da citação
- **WHEN** o autoteste injeta um subitem `Script:` com linha de continuação e outro com
  placeholder na citação
- **THEN** cada caso reprova com REPROVADO; com a conferência correspondente desligada, o
  caso falha

## MODIFIED Requirements

### Requirement: Comandos e opções citados
Todo caminho de comando em uma linha `Script:` SHALL existir no parser; toda opção longa
MUST existir para aquele caminho. Todo comando do parser MUST ser citado ou declarado
transversal. Placeholder, posicional ou valor de opção na citação MUST NOT ser tratado como
comando nem como opção, e MUST reprovar pelo requisito "Citação de comando sem sinopse".
Caminho ou opção inexistente MUST reprovar.

#### Scenario: Comando inexistente
- **WHEN** um passo cita `python3 -m rsl busca inexistente`
- **THEN** a conferência reprova, nomeando o caminho e o passo

#### Scenario: Opção inexistente
- **WHEN** um passo cita `python3 -m rsl termos validar --opcao-que-nao-existe`
- **THEN** a conferência reprova, nomeando a opção

#### Scenario: Placeholder não é comando
- **WHEN** a citação é `python3 -m rsl busca gerar --gravar SIGLA`
- **THEN** `SIGLA` não é tratado como comando nem como opção, e a conferência reprova
  nomeando `SIGLA` como token fora da citação

#### Scenario: Comando não citado
- **WHEN** `projeto pendencias` existe no parser e não é citado nem declarado transversal
- **THEN** a conferência reprova, nomeando o comando não integrado
