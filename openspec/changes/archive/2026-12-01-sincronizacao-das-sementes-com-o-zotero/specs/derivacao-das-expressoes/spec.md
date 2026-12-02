# Spec Delta

## MODIFIED Requirements

### Requirement: Arquivos de entrada e de saída lidos da configuração
A derivação, a aderência, a fidelidade, a sensibilidade e o instrumento de aderência
SHALL obter do `config.toml` o caminho de cada arquivo que leem ou gravam. Isso inclui
o registro das execuções (`[dados] registro`), o cache das exportações
(`[dados] execucoes`), o arquivo de sementes (`[documentos] sementes`), a cópia da
coleção do Zotero (`[dados] zotero`), as saídas regeneráveis na pasta de `[saidas]`, dentro
de `[dados] temporarios`, e o arquivo de sensibilidade de `[analise]`.

#### Scenario: Registro em outro caminho
- **WHEN** o `config.toml` aponta o registro das execuções para outro caminho
- **THEN** `busca registrar`, `busca obter`, `busca deduplicar`, `busca derivar` e
  `dados conferir` leem e gravam esse caminho, e as mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[dados] execucoes` aponta outra pasta
- **THEN** `busca registrar` e `busca obter` gravam nela, e as análises a leem

#### Scenario: Arquivo de sementes em outro caminho
- **WHEN** `[documentos] sementes` aponta outro arquivo
- **THEN** `aderencia ensaiar` e `aderencia medir` leem as sementes desse arquivo

#### Scenario: Chave antiga do arquivo de conferência
- **WHEN** o `config.toml` traz a chave `[dados] sementes`
- **THEN** a configuração reprova, nomeando a chave, como as demais chaves fora do esquema

#### Scenario: Cópia da coleção em outro caminho
- **WHEN** `[dados] zotero` aponta outro arquivo
- **THEN** `aderencia ensaiar`, `aderencia medir` e `sementes sincronizar --gravar` leem e
  gravam esse arquivo

#### Scenario: Saídas da derivação fora de data/
- **WHEN** `busca derivar` roda com a configuração do projeto
- **THEN** `registros.csv`, `contagens_busca.csv` e `ordem_triagem.csv` são gravados em
  `tmp/`, e nenhum deles se grava em `data/`
