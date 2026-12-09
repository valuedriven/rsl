## MODIFIED Requirements

### Requirement: Configuração dos registros da validação
`[execucao] consultas` e `[protocolo] termos` SHALL constar do `config.toml` e apontar o
registro de consultas terminológicas e o arquivo de termos. A chave `[dados] validacao` MUST
reprovar com CONFIGURACAO, e a mensagem MUST nomear `[execucao] consultas` e `[protocolo]
termos` e a migração (`termos migrar`). A chave `[dados] consulta_terminologica` MUST reprovar
com CONFIGURACAO, e a mensagem MUST dizer que o resultado técnico foi absorvido pelo registro
de `[execucao] consultas`. A seção `[planilha]` MUST reprovar com mensagem que nomeia
`[execucao] consultas`.

#### Scenario: Chaves presentes
- **WHEN** a configuração do projeto é lida
- **THEN** `[execucao] consultas` resolve o registro de consultas, e `[protocolo] termos`, o
  arquivo de termos

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não traz `[protocolo] termos`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, nomeando a
  chave

#### Scenario: Chave anterior do registro
- **WHEN** o `config.toml` traz `[dados] validacao`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia as duas chaves novas e `termos migrar`

#### Scenario: Resultado técnico retirado
- **WHEN** o `config.toml` traz `[dados] consulta_terminologica`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia `[execucao] consultas`

#### Scenario: Seção retirada
- **WHEN** o `config.toml` traz a seção `[planilha]`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia `[execucao] consultas`

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[execucao] consultas`
- **THEN** `termos validar --gravar` grava no caminho novo, e o caminho antigo não é lido

### Requirement: Chave de flexões fora de documentos
As chaves `[documentos] flexoes` e `[dados] flexoes` MUST reprovar a configuração com
CONFIGURACAO, e a mensagem SHALL dizer que as exceções de flexão passaram ao arquivo de termos
(`[protocolo] termos`) e nomear `termos migrar`.

#### Scenario: Configuração antiga
- **WHEN** o `config.toml` traz `[dados] flexoes`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] termos` e `termos migrar`

### Requirement: Documentos do projeto localizados pela configuração
O protocolo de busca SHALL ser localizado pela chave `[protocolo] busca` do `config.toml`, e o
protocolo de análise, por `[protocolo] analise`; as informações gerais e o guia de execução,
por `[protocolo] geral` e `[protocolo] guia`; o plano, pelas chaves de `[gestao.plano]`; todos
com caminho relativo à raiz. Nenhum subcomando SHALL localizar esses documentos por caminho
fixo no código.

#### Scenario: Guia localizado pela chave
- **WHEN** `[protocolo] guia` aponta outro arquivo, numa cópia, e se executa `catalogo gerar`
- **THEN** o catálogo é derivado desse arquivo

#### Scenario: Nomes do projeto
- **WHEN** a configuração é a do projeto
- **THEN** o protocolo lido é o arquivo de `[protocolo] busca`, e `configuracao mostrar` exibe
  o caminho

#### Scenario: Protocolo de busca apontado noutra cópia
- **WHEN** `[protocolo] busca` aponta outro arquivo de protocolo, numa cópia
- **THEN** todos os subcomandos leem esse arquivo, e `configuracao mostrar` exibe o caminho e
  a chave `[protocolo] busca`

### Requirement: Arquivo de avaliação localizado pela configuração
O arquivo de avaliação SHALL ser localizado pela chave `[gestao] avaliacao` do `config.toml`,
com caminho relativo à raiz. Nenhum subcomando SHALL localizá-lo por caminho fixo no código.

#### Scenario: Avaliação apontada noutra cópia
- **WHEN** `[gestao] avaliacao` aponta outro arquivo, numa cópia, e se executa
  `projeto avaliar`
- **THEN** a rubrica e o grafo são lidos desse arquivo

### Requirement: Chave de documento com arquivo ausente reprova
Toda chave de caminho de `[protocolo]`, `[gestao]` e `[gestao.plano]` que aponte arquivo ou
pasta ausente MUST ser recusada, nomeando a chave e o caminho: `[protocolo] busca` na carga da
configuração, com CONFIGURACAO, porque todo subcomando depende do protocolo de busca; as
demais em `documentos validar`, com REPROVADO. Nenhuma chave de documento SHALL ficar
fora das duas conferências. O autoteste SHALL provar a recusa de cada chave numa cópia, e o
caso MUST falhar com a conferência desligada.

#### Scenario: Plano renomeado sem atualizar a chave
- **WHEN** `[gestao.plano] escopo` aponta um arquivo que não existe
- **THEN** `documentos validar` reprova, nomeando `[gestao.plano] escopo` e o caminho

#### Scenario: Protocolo de análise ausente
- **WHEN** `[protocolo] analise` aponta arquivo que não existe
- **THEN** `documentos validar` reprova, nomeando `[protocolo] analise` e o caminho

#### Scenario: Protocolo de busca ausente
- **WHEN** `[protocolo] busca` aponta arquivo que não existe
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] busca` e o caminho

#### Scenario: Chave nova de documento
- **WHEN** uma chave é acrescentada a `[protocolo]` ou a `[gestao]` no esquema da
  configuração, numa cópia, apontando arquivo ausente
- **THEN** a recusa ocorre sem que a conferência precise ser alterada

#### Scenario: Conferência desligada
- **WHEN** a reprovação de documento ausente é desligada no autoteste
- **THEN** o caso do plano ausente falha

### Requirement: Chaves retiradas pela pasta por base
As chaves `[documentos] procedimento`, `[documentos] procedimento_fonte` e
`[dados] sondagens` MUST reprovar a configuração com CONFIGURACAO. A mensagem das duas
primeiras MUST nomear `[execucao] buscas`; a da terceira MUST dizer que o resultado de
sondagem fica no `sondagens.toml` da pasta da base.

#### Scenario: Fonte na chave antiga
- **WHEN** o `config.toml` traz `[documentos] procedimento_fonte`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem
  nomeia a chave antiga e `[execucao] buscas`

#### Scenario: Arquivo de sondagens na configuração
- **WHEN** o `config.toml` traz `[dados] sondagens`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  onde fica o resultado de sondagem

#### Scenario: Recusa desligada
- **WHEN** a recusa de `[dados] sondagens` é desligada no autoteste
- **THEN** o caso do arquivo de sondagens na configuração falha

### Requirement: Chaves antigas dos protocolos retiradas
A chave `protocolo` na raiz do `config.toml` e a chave `[documentos] protocolo_analise` MUST
reprovar a configuração com CONFIGURACAO. A mensagem SHALL nomear a chave nova:
`[protocolo] busca` e `[protocolo] analise`, respectivamente.

#### Scenario: Protocolo de busca na raiz
- **WHEN** o `config.toml` traz a chave `protocolo` na raiz com valor de caminho
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] busca`

#### Scenario: Protocolo de análise com o nome antigo
- **WHEN** o `config.toml` traz `[documentos] protocolo_analise`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] analise`

### Requirement: Chaves retiradas pela reorganização dos arquivos
As chaves `[saidas] sensibilidade` e `[dados] evidencia` MUST reprovar com CONFIGURACAO. A
mensagem da primeira MUST nomear `[execucao] sensibilidade`; a da segunda MUST dizer que a
resposta bruta da consulta aos termos não é versionada e que a sondagem não tem arquivo de
evidência versionado.

#### Scenario: Sensibilidade na seção antiga
- **WHEN** o `config.toml` traz `[saidas] sensibilidade`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem nomeia
  `[execucao] sensibilidade`

#### Scenario: Pasta de evidência
- **WHEN** o `config.toml` traz `[dados] evidencia`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  onde fica cada evidência

### Requirement: Nomes antigos recusados
Os nomes antigos de comando renomeados pelas changes `namespace-de-comandos-e-skills` e
`padronizar-comandos`, os nomes `procedimentos iniciar`, `procedimentos gerar`,
`sondagens registrar`, `busca sondar` e `busca registrar`, retirados quando os passos da
busca passaram aos grupos `busca` e `sondagem`, e o grupo `aderencia` (`aderencia ensaiar`,
`aderencia medir`, `aderencia diagnosticar`), dividido em `cobertura ensaiar`,
`recuperacao medir` e `recuperacao diagnosticar` quando a aderência passou a se chamar
recuperação das sementes, MUST NOT ser aceitos: cada um MUST terminar com o código USO, sem
executar operação e sem gravar. A recusa MUST NOT encaminhar ao comando novo nem aceitar alias: nenhuma tabela de
correspondência entre o nome antigo e o novo é mantida. Pela `padronizar-comandos`, são
nomes antigos `documentos conferir`, `documentos gramatica`, `dados conferir`,
`projeto panorama`, `projeto pendencias`, `projeto impacto`, `projeto cascata`,
`projeto atualizar`, `projeto autoteste`, o uso de `termos buscar --sugerir` e de
`termos buscar --versao`, `busca importar`, `busca obter`, `busca deduplicar`,
`busca complementar`, `busca derivar`, `busca indicadores`, `conferencia fidelidade`,
`conferencia sensibilidade` e `conferencia simular`. A chave antiga
`[documentos] ficha` do `config.toml` MUST reprovar com o código CONFIGURACAO, e a mensagem
MUST nomear `[execucao] buscas`. A chave retirada `[saidas] aderencia` MUST reprovar
com o código CONFIGURACAO, e a mensagem MUST dizer que a planilha de aderência foi retirada.

#### Scenario: Comando antigo
- **WHEN** se executa `python3 -m rsl busca aderencia`
- **THEN** a saída tem o código USO, e nenhuma medição de recuperação das sementes é executada

#### Scenario: Grupo da aderência
- **WHEN** se executa `python3 -m rsl aderencia medir`, `aderencia ensaiar` ou
  `aderencia diagnosticar wos`
- **THEN** a saída tem o código USO, nada é medido nem gravado, e `recuperacao medir`,
  `cobertura ensaiar` e `recuperacao diagnosticar wos` são aceitos pelo parser

#### Scenario: Comando antigo de uma palavra
- **WHEN** se executa `python3 -m rsl conferir`
- **THEN** a saída tem o código USO

#### Scenario: Chave antiga na configuração
- **WHEN** o `config.toml` traz `[documentos] ficha`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem
  nomeia a chave antiga e `[execucao] buscas`

#### Scenario: Planilha retirada
- **WHEN** se executa `python3 -m rsl aderencia planilhar`
- **THEN** a saída tem o código USO, e nenhum arquivo é gravado

#### Scenario: Chave da planilha na configuração
- **WHEN** o `config.toml` traz `[saidas] aderencia`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  que a planilha de aderência foi retirada

#### Scenario: Geração pelo nome antigo
- **WHEN** se executa `python3 -m rsl procedimentos gerar wos --gravar`
- **THEN** a saída tem o código USO, e o procedimento de busca da WOS não muda

#### Scenario: Registro de execução pelo nome antigo
- **WHEN** se executa `python3 -m rsl busca registrar wos EB4 exportacao.ris --retorno 98`
- **THEN** a saída tem o código USO, nada é importado no Zotero e o registro das execuções
  não muda

#### Scenario: Renomeação recusada
- **WHEN** se executa `python3 -m rsl documentos conferir`
- **THEN** a saída tem o código USO, nada é lido nem gravado, e `documentos validar` é
  aceito pelo parser

#### Scenario: Renomeação da métrica
- **WHEN** se executa `python3 -m rsl conferencia fidelidade`
- **THEN** a saída tem o código USO, nada é medido nem gravado, e `fidelidade medir` é
  aceito pelo parser

#### Scenario: Ação em opção recusada
- **WHEN** se executa `python3 -m rsl termos buscar --sugerir`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e `termos sugerir` é
  aceito pelo parser

#### Scenario: Recusa desligada
- **WHEN** o autoteste reintroduz o grupo `sondagens` no parser
- **THEN** o caso de nome antigo recusado falha

## ADDED Requirements

### Requirement: Migração lê os arquivos anteriores por argumento
`termos migrar` SHALL rodar com a configuração por entidade e ler os arquivos de origem só dos
argumentos `--de-validacao` e `--de-flexoes`, gravando em `[protocolo] termos` e `[execucao]
consultas`. Nenhuma chave anterior SHALL ser aceita para a migração. Depois dela, o
pesquisador retira os arquivos anteriores.

#### Scenario: Migração com a configuração nova
- **WHEN** o `config.toml` já está organizado por entidade, e se executa
  `termos migrar --de-validacao <registro anterior> --de-flexoes <exceções anteriores> --gravar`
- **THEN** a migração grava os dois arquivos novos e não altera os de origem

#### Scenario: Arquivo anterior esquecido numa entidade
- **WHEN** a migração terminou e o arquivo de exceções anterior foi deixado sob
  `[execucao] pasta`
- **THEN** `dados validar` reprova, nomeando o arquivo

## REMOVED Requirements

### Requirement: Pasta dos registros fechada
**Reason**: A pasta única dos registros deixa de existir; cada entidade tem a sua pasta
fechada.
**Migration**: Ver "Pastas das entidades fechadas" em `organizacao-por-entidades`.

### Requirement: Pasta de análise na configuração
**Reason**: `[analise]` é retirada; o arquivo de sensibilidade por base passa a
`[execucao] sensibilidade`, e a exigência de pasta versionada vale para todas as entidades.
**Migration**: Ver "Pastas das entidades versionadas" em `organizacao-por-entidades`.
