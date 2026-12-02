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
- **THEN** `busca importar`, `busca obter`, `busca deduplicar`, `busca derivar` e
  `dados conferir` leem e gravam esse caminho, e as mensagens o nomeiam

#### Scenario: Cache em outro caminho
- **WHEN** `[dados] execucoes` aponta outra pasta
- **THEN** `busca importar` e `busca obter` gravam nela, e as análises a leem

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

### Requirement: Retorno declarado obrigatório no registro de execução
`busca importar` SHALL exigir `--retorno` na validação de argumentos. Sem ele, o
subcomando MUST sair com USO antes de ler qualquer arquivo, e nada é registrado. A ajuda
(`-h`) SHALL apresentar `--retorno` como obrigatório.

#### Scenario: Sem retorno
- **WHEN** `busca importar wos EB4 exportacao.txt` é executado sem `--retorno`
- **THEN** o subcomando sai com USO, nomeia `--retorno` como argumento exigido, e o
  registro das execuções não muda

#### Scenario: Ajuda
- **WHEN** `busca importar -h` é executado
- **THEN** a sinopse mostra `--retorno RETORNO` fora de colchetes

#### Scenario: Retorno no arquivo novo
- **WHEN** `busca importar` conclui uma execução com `--retorno 49`
- **THEN** a entrada em `data/consulta_bases.json` traz `retorno` igual a 49

### Requirement: Registro de execução ausente remete à primeira execução registrada
Quando `[dados] registro` não existe, `projeto pendencias` SHALL relatar a ausência e orientar o
registro da primeira execução com `busca importar`. A orientação MUST NOT mandar
reconstituir o registro a partir dos procedimentos de busca ou da memória.

#### Scenario: Registro ausente
- **WHEN** `projeto pendencias` é executado sem `data/consulta_bases.json`
- **THEN** a linha da ausência nomeia `busca importar` e não contém "reconstitua"

### Requirement: Fidelidade por base
`conferencia fidelidade` SHALL receber a base e SHALL derivar o conjunto só das exportações
da executada dessa base, com o vocabulário dela. A execução direta SHALL ser o arquivo
dado ou, sem ele, as exportações registradas da expressão na base. Base sem a executada
registrada, ou sem execução direta registrada quando não se dá arquivo, MUST sair com
DADOS e nomear o registro que falta. A executada e a sonda MUST ser recusadas com USO.

#### Scenario: Corpus de outra base
- **WHEN** a WoS e a Scopus têm a EB4 registrada, e um registro só da EB4 da Scopus
  satisfaz a EB2
- **THEN** `conferencia fidelidade wos EB2` não o conta no conjunto derivado

#### Scenario: Execução direta registrada
- **WHEN** a EB2 da WoS está registrada e se executa `conferencia fidelidade wos EB2`
- **THEN** a execução direta são as exportações registradas da EB2 na WoS

#### Scenario: Sem execução direta
- **WHEN** a base não tem a EB2 registrada e não se dá arquivo
- **THEN** o subcomando sai com DADOS e mostra o `busca importar` que falta
