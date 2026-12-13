## MODIFIED Requirements

### Requirement: Arquivo-fonte mudado desde a leitura não é gravado
Antes de gravar um arquivo-fonte (do protocolo, de termos ou da pasta de uma base), todo comando SHALL compará-lo, sem considerar a quebra de linha, com o texto que a
execução leu dele. Se difere, o comando MUST NOT gravar, SHALL nomear o arquivo, pedir nova
execução e sair com REPROVADO.

#### Scenario: Arquivo de termos editado durante `termos validar --gravar`
- **WHEN** o pesquisador salva o arquivo de termos depois que `termos validar --gravar` o leu e
  antes de gravá-lo
- **THEN** o arquivo de termos não muda, a saída nomeia o arquivo de termos e pede nova execução, e o código é REPROVADO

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
