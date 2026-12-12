# gravacao-das-fontes Specification

## Purpose
Impedir que um comando grave um arquivo-fonte sobre uma edição do pesquisador feita depois da
leitura, e que deixe as fontes gravadas pela metade.

## Requirements

### Requirement: Arquivo-fonte mudado desde a leitura não é gravado
Antes de gravar um arquivo-fonte (do protocolo, de termos, de consultas ou da pasta de uma
base), todo comando SHALL compará-lo, sem considerar a quebra de linha, com o texto que a
execução leu dele. Se difere, o comando MUST NOT gravar, SHALL nomear o arquivo, pedir nova
execução e sair com REPROVADO.

#### Scenario: Arquivo de termos editado durante `termos validar --gravar`
- **WHEN** o pesquisador salva o arquivo de termos depois que `termos validar --gravar` o leu e
  antes de gravá-lo
- **THEN** nem o arquivo de termos nem o registro de consultas mudam, a saída nomeia o arquivo
  de termos e pede nova execução, e o código é REPROVADO

#### Scenario: Arquivo de sondagens editado durante o registro de uma sondagem
- **WHEN** o arquivo de sondagens de uma base muda entre a leitura e a gravação de
  `buscas sondar --gravar`
- **THEN** o arquivo de sondagens fica com a edição do pesquisador, a saída o nomeia e pede
  nova execução, e o código é REPROVADO

#### Scenario: Registro das execuções editado durante `buscas importar`
- **WHEN** o `execucoes.toml` da base muda entre a leitura e a gravação de `buscas importar`
- **THEN** o `execucoes.toml` fica com a edição do pesquisador, a saída o nomeia e pede nova
  execução, e o código é REPROVADO

#### Scenario: Quebra de linha CRLF não é mudança
- **WHEN** o arquivo-fonte usa CRLF e o conteúdo, sem considerar a quebra de linha, é o lido
- **THEN** a gravação segue, e o arquivo gravado mantém o CRLF

### Requirement: Gravação de vários arquivos-fonte é tudo ou nada
O comando que grava mais de um arquivo-fonte na mesma operação SHALL conferir todos antes de
gravar o primeiro. Se a gravação de um deles falha no meio, os já gravados MUST voltar ao
conteúdo anterior.

#### Scenario: Um de dois arquivos mudou
- **WHEN** `termos validar --gravar` vai gravar o quadro e as expressões, e só o arquivo das
  expressões mudou desde a leitura
- **THEN** nenhum dos dois é gravado

### Requirement: Uma execução vê o que ela mesma gravou
Depois de gravar um arquivo-fonte, a mesma execução SHALL ler dele o texto que gravou. Uma
segunda gravação do mesmo arquivo na mesma execução MUST NOT ser recusada pela primeira.

#### Scenario: Deduplicação que grava o registro de duas bases em sequência
- **WHEN** `corpus deduplicar` grava o `execucoes.toml` de uma base e depois grava de novo o
  mesmo arquivo
- **THEN** a segunda gravação segue, e o arquivo traz as duas alterações

### Requirement: Autoteste prova a recusa por construção
O autoteste SHALL provar a recusa e a gravação tudo ou nada sem alterar o disco do projeto e sem
substituir a conferência. Para isso, usa um destino em memória no qual simula a edição do
pesquisador entre a leitura e a gravação. Cada caso MUST reprovar quando a conferência é
retirada do código.

#### Scenario: Edição simulada em memória
- **WHEN** o autoteste altera, no destino em memória, um arquivo-fonte já lido e executa o
  comando que o grava
- **THEN** o comando sai com REPROVADO e o destino em memória fica com a edição simulada
