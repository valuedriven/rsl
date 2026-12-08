## MODIFIED Requirements

### Requirement: Uma ação por saída da derivação
A derivação SHALL ter três ações, cada uma gravando só a sua saída em `[saidas]`:
`expressoes derivar` grava as contagens (`contagens_busca.csv`), `registros derivar` grava os
registros (`registros.csv`) e `filtragem derivar` grava a ordem de leitura da 1ª filtragem
(`ordem_filtragem.csv`, em `[saidas] ordem_filtragem`). O conteúdo de cada arquivo MUST ser
idêntico ao que a ação gravava antes da renomeação, sobre as mesmas exportações, e a saída de
cada ação MUST nomear o arquivo gravado.

#### Scenario: Contagens
- **WHEN** se executa `expressoes derivar`
- **THEN** só `contagens_busca.csv` é gravado, e `registros.csv` e `ordem_filtragem.csv` não
  são tocados

#### Scenario: Registros
- **WHEN** se executa `registros derivar`
- **THEN** só `registros.csv` é gravado, com a marca `duplicata_de` da primeira passagem

#### Scenario: Ordem de triagem
- **WHEN** se executa `filtragem derivar`
- **THEN** só `ordem_filtragem.csv` é gravado

#### Scenario: Conteúdo preservado
- **WHEN** as três ações rodam sobre as mesmas exportações sintéticas de antes da renomeação
- **THEN** cada arquivo é idêntico byte a byte ao correspondente anterior

#### Scenario: Autoteste das três ações
- **WHEN** o autoteste roda cada ação sobre exportações sintéticas
- **THEN** cada uma grava só o seu arquivo, e o conteúdo coincide com o esperado; se uma
  ação gravar arquivo de outra, o caso falha

### Requirement: Arquivos de entrada e de saída lidos da configuração
A derivação, a recuperação das sementes, a fidelidade, a sensibilidade e o instrumento de recuperação das sementes
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`[dados] registro`), o cache das exportações
(`[dados] execucoes`), o arquivo de sementes (`[documentos] sementes`), a cópia da
coleção do Zotero (`[dados] zotero`), as saídas regeneráveis na pasta de `[saidas]`, dentro
de `[dados] temporarios`, e o arquivo de sensibilidade de `[analise]`.

#### Scenario: Registro em outro caminho
- **WHEN** o `config.toml` aponta o registro das execuções para outro caminho
- **THEN** `execucoes importar`, `execucoes obter`, `registros deduplicar`, `expressoes derivar`,
  `registros derivar`, `filtragem derivar` e `dados validar` leem e gravam esse caminho, e as
  mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[dados] execucoes` aponta outra pasta
- **THEN** `execucoes importar` e `execucoes obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[documentos] sementes` aponta outro arquivo
- **THEN** `cobertura ensaiar` e `recuperacao medir` leem as sementes desse arquivo

#### Scenario: Chave antiga do arquivo de conferência
- **WHEN** o `config.toml` traz a chave `[dados] sementes`
- **THEN** a configuração reprova, nomeando a chave, como as demais chaves fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[dados] zotero` aponta outro arquivo
- **THEN** `cobertura ensaiar`, `recuperacao medir` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `expressoes derivar`, `registros derivar` e `filtragem derivar` rodam com a
  configuração do projeto
- **THEN** `contagens_busca.csv`, `registros.csv` e `ordem_filtragem.csv` são gravados em
  `tmp/`, e nenhum deles se grava em `data/`
