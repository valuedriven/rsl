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

### Requirement: Ponto de entrada único
Toda operação SHALL ser executada por `python3 -m rsl <subcomando>`, a partir da raiz do
projeto. Os subcomandos canônicos SHALL ser estes:

- `documentos validar`;
- `dados validar`;
- `gramatica mostrar`;
- `projeto mostrar` e `projeto avaliar`;
- `pendencias mostrar`;
- `dependencias mostrar <componente>`, `dependencias validar` e `dependencias atualizar`;
- `autoteste executar`;
- `configuracao mostrar`;
- `termos validar`, `termos padronizar`, `termos buscar` e `termos sugerir`;
- `versoes validar <faceta> <idioma> <termo>...`;
- `strings gerar`;
- `catalogo gerar`;
- `cobertura ensaiar`, `recuperacao medir`, `recuperacao diagnosticar <base>`,
  `fidelidade medir`, `sensibilidade medir`, `sensibilidade diagnosticar <base>`,
  `sensibilidade simular <base>` e `indicadores gerar [<base>]`;
- `sementes sincronizar`;
- `base iniciar <base>`, `sondagem executar <base> [<SDn>]` e `base gerar [<base>]`;
- `execucoes importar`, `execucoes obter`, `execucoes versoes` e `execucoes expurgar`;
- `registros deduplicar`, `registros complementar` e `registros derivar`;
- `expressoes derivar`;
- `filtragem derivar`.

Os nomes antigos de comando definidos nas changes `namespace-de-comandos-e-skills`,
`padronizar-comandos` e `refatoracao-terminologica` MUST NOT ser aceitos, conforme os
requisitos “Nomes antigos recusados” e “Nomes retirados pela refatoração terminológica”.
Os scripts `src/protocolo.py`, `src/derivar_expressoes.py`, `src/validar_termos.py` e
`src/gen_semente.py` MUST NOT continuar existindo como ponto de entrada. Os subcomandos
`termos sondar`, `termos exportar`, `termos importar` e `termos recomendar` MUST NOT
existir, porque `termos validar` e `termos buscar` os absorveram. Os subcomandos
`sementes copiar`, `sementes metadados` e `sementes completar` MUST NOT existir, porque
`sementes sincronizar` os absorveu: a cópia, os metadados e o complemento são etapas dele. O
subcomando `aderencia planilhar` MUST NOT existir, porque a planilha de aderência foi
retirada. Os grupos `procedimentos`, `sondagens`, `busca` e `triagem` MUST NOT existir: os
passos de preparação da base passaram ao grupo `base`, e a ordem de leitura da 1ª filtragem,
ao grupo `filtragem`.

#### Scenario: Ajuda
- **WHEN** se executa `python3 -m rsl` sem subcomando
- **THEN** a ajuda lista apenas os subcomandos canônicos, inclusive `base`, `filtragem`,
  `projeto mostrar` e `projeto avaliar`, não lista `busca` nem `triagem`, e a saída tem o
  código USO

#### Scenario: Ajuda do subcomando de geração
- **WHEN** se executa `python3 -m rsl strings gerar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado

#### Scenario: Ajuda da geração dos procedimentos
- **WHEN** se executa `python3 -m rsl base gerar -h`
- **THEN** a ajuda mostra a base opcional e a opção `--gravar`. Diz também que, sem a
  base, o comando age sobre todas as bases, que, sem `--gravar`, nada é gravado, e que o
  procedimento é saída e se edita pela fonte

#### Scenario: Ajuda do início da fonte
- **WHEN** se executa `python3 -m rsl base iniciar -h`
- **THEN** a ajuda diz que o comando cria a fonte de uma base já registrada no protocolo, com
  os campos não deriváveis marcados `PENDENTE`, e que não sobrescreve fonte existente

#### Scenario: Ajuda do registro da execução
- **WHEN** se executa `python3 -m rsl execucoes importar -h`
- **THEN** a ajuda mostra `--retorno`, `--data-hora` e `--filtro`, e diz que a execução é
  importada para a coleção do Zotero

#### Scenario: Ajuda da reobtenção da exportação
- **WHEN** se executa `python3 -m rsl execucoes obter -h`
- **THEN** a ajuda diz que a exportação é reobtida da coleção da execução e gravada no cache

#### Scenario: Ajuda da deduplicação
- **WHEN** se executa `python3 -m rsl registros deduplicar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é movido nem gravado

#### Scenario: Ajuda das ações da derivação
- **WHEN** se executa `python3 -m rsl expressoes derivar -h`, `python3 -m rsl registros derivar -h`
  ou `python3 -m rsl filtragem derivar -h`
- **THEN** a ajuda nomeia o arquivo que a ação grava e remete às outras duas

#### Scenario: Script antigo
- **WHEN** se procura `src/protocolo.py` ou `src/gen_semente.py`
- **THEN** o arquivo não existe, e nenhum documento do projeto cita o script antigo como
  comando

#### Scenario: Sincronização retirada
- **WHEN** se executa `python3 -m rsl sementes sincronizar`
- **THEN** o comando não lê nem grava `data/sementes.json`, e nenhum documento do projeto cita
  a reconciliação desse arquivo como comando

#### Scenario: Ajuda da sincronização das sementes
- **WHEN** se executa `python3 -m rsl sementes sincronizar -h`
- **THEN** a ajuda mostra as opções `--gravar` e `--sementes`, diz que o arquivo de sementes
  comanda a coleção e que, sem `--gravar`, nada é gravado no Zotero nem na cópia, e nomeia as
  etapas encadeadas

#### Scenario: Catálogo no ponto de entrada
- **WHEN** se executa `python3 -m rsl catalogo gerar -h`
- **THEN** a ajuda descreve a geração do catálogo e a saída não tem código de erro

#### Scenario: Comando canônico agrupado
- **WHEN** se executa `python3 -m rsl recuperacao medir`
- **THEN** a operação mede a recuperação das sementes

#### Scenario: Ensaio seco sem planilha
- **WHEN** se executa `python3 -m rsl cobertura ensaiar`
- **THEN** o ensaio seco é impresso e nenhum arquivo é gravado

#### Scenario: Ajuda do complemento do Zotero
- **WHEN** se executa `python3 -m rsl sementes completar`, `sementes copiar` ou
  `sementes metadados`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e nenhum documento do
  projeto cita o subcomando como comando

#### Scenario: Ajuda da avaliação
- **WHEN** se executa `python3 -m rsl projeto avaliar -h`
- **THEN** a ajuda mostra `--detalhado`, `--json` e `--secao`, e diz que o comando não grava
  arquivo

#### Scenario: Ajuda do panorama
- **WHEN** se executa `python3 -m rsl projeto mostrar -h`
- **THEN** a ajuda mostra `--mapa`, `--etapas`, `--fluxo` e `--json`, e diz que o comando não
  grava arquivo e não acessa rede

#### Scenario: Panorama canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar`
- **THEN** a saída traz a etapa, os artefatos, as execuções, as métricas, as pendências e o
  próximo passo, sem exigir outra conferência

#### Scenario: Impacto canônico
- **WHEN** se executa `python3 -m rsl dependencias mostrar QT3`
- **THEN** a saída lista os dependentes do componente, com a ação de cada aresta

#### Scenario: Cascata canônica
- **WHEN** se executa `python3 -m rsl dependencias validar`
- **THEN** a saída relata o estado de cada aresta do grafo

#### Scenario: Subcomandos de termos absorvidos
- **WHEN** se executa `python3 -m rsl termos sondar`, `termos exportar`, `termos importar` ou
  `termos recomendar`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e nenhum documento do
  projeto cita o subcomando como comando

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos validar -h`
- **THEN** a ajuda mostra `--gravar` e `--listar`, não pede base, diz que sem `--gravar`
  nada é gravado e a consulta fica restrita às células pendentes de idioma, e descreve as
  ações do `--gravar` sobre a célula pendente, as duplicatas, a adoção, a substituição, a
  mudança de linha e as STRs

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos -h`
- **THEN** a ajuda lista `validar`, `padronizar`, `buscar` e `sugerir`

#### Scenario: Ajuda da atualização
- **WHEN** se executa `python3 -m rsl dependencias atualizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado, e que só as
  ações `regenerar` com comando declarado são executadas

#### Scenario: Padronização na ajuda
- **WHEN** se executa `python3 -m rsl termos padronizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado e nenhuma
  requisição é feita

### Requirement: Códigos de saída semânticos
Todo subcomando SHALL terminar com um destes códigos, e com nenhum outro:

| Código | Nome | Quando |
| --- | --- | --- |
| 0 | OK | a operação terminou e nada reprovou |
| 1 | REPROVADO | uma conferência ou uma condição de aceite reprovou o conteúdo: problema de coerência, `execucoes importar` recusado, fidelidade acima do limiar, autoteste com caso que falhou |
| 2 | USO | argumento ou subcomando inválido |
| 3 | CONFIGURACAO | `config.toml` ausente, inválido ou incompleto, ou `[protocolo] busca` que aponta arquivo inexistente |
| 4 | PROTOCOLO_ILEGIVEL | protocolo ou procedimento de busca fora da gramática que o leitor exige |
| 5 | DADOS | arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível |
| 6 | PARCIAL | autoteste sem falha, com casos não executados |
| 7 | FONTE_EXTERNA | fonte externa com erro, bloqueio, captcha ou limite excedido |

Quando mais de uma condição ocorre, vale a de maior gravidade, nesta ordem: CONFIGURACAO,
PROTOCOLO_ILEGIVEL, DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL.

#### Scenario: Protocolo ilegível não é reprovação
- **WHEN** o protocolo não tem a seção "Expressões de busca" e se executa `documentos validar`
- **THEN** a saída tem o código PROTOCOLO_ILEGIVEL, e não REPROVADO, e a mensagem nomeia a
  seção

#### Scenario: Coerência reprovada
- **WHEN** o protocolo é legível e uma STR tem termo fora do quadro da sua faceta
- **THEN** `documentos validar` sai com REPROVADO

#### Scenario: Configuração inválida
- **WHEN** o `config.toml` não é TOML válido
- **THEN** qualquer subcomando sai com CONFIGURACAO, e a mensagem nomeia o arquivo

#### Scenario: Arquivo alimentado ausente
- **WHEN** o arquivo de `[execucao] registro` não existe e se executa `expressoes derivar`
- **THEN** a saída tem o código DADOS, e a mensagem nomeia o arquivo

#### Scenario: Autoteste parcial
- **WHEN** o autoteste não tem falha e tem casos não executados
- **THEN** a saída tem o código PARCIAL, e não OK

### Requirement: Convenção de nomes
Os subcomandos SHALL ser `<componente> <ação> [<alvo>...]`, com a ação no infinitivo, em
português e sem acento, e o componente um substantivo do domínio (`documentos`, `dados`,
`gramatica`, `projeto`, `pendencias`, `dependencias`, `autoteste`, `configuracao`, `termos`,
`versoes`, `strings`, `catalogo`, `cobertura`, `recuperacao`, `fidelidade`, `sensibilidade`,
`indicadores`, `sementes`, `busca`, `sondagem`, `execucoes`, `registros`, `expressoes`,
`triagem`). Não há exceção: todo subcomando tem componente e ação. Os arquivos que os
subcomandos gravam SHALL seguir estas regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_eb2.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[execucao] sensibilidade`.

#### Scenario: Saída por expressão
- **WHEN** `fidelidade medir wos EB2` confere a EB2 na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_eb2.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de termos se chama `controle_terminologico.toml` e o registro de
  consultas, `consultas_terminologicas.toml`, e não há arquivo de resultado técnico

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a validação do grupo
  `termos`
- **THEN** o nome canônico é `termos validar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `sensibilidade medir wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[execucao] sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `sensibilidade medir wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`

### Requirement: Saída do relatório de indicadores na configuração
`[saidas] indicadores` SHALL nomear o arquivo do relatório de indicadores, gravado na pasta de
`[saidas]`, fora do controle de versão. A chave ausente MUST terminar com CONFIGURACAO,
nomeando-a.

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** o relatório de indicadores resolve `indicadores_busca.md` na pasta de `[saidas]`

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não traz `[saidas] indicadores`
- **THEN** `indicadores gerar` sai com CONFIGURACAO, nomeando a chave

### Requirement: Nomes retirados pela refatoração terminológica
Os comandos `busca iniciar`, `busca gerar` e `triagem derivar` MUST terminar com o código
USO, sem executar operação e sem gravar, e MUST NOT encaminhar a `base iniciar`,
`base gerar` ou `filtragem derivar` nem aceitar alias. O autoteste SHALL provar a recusa,
com contraprova de que o canônico é aceito, e SHALL falhar quando o nome antigo é
reintroduzido numa cópia do parser.

#### Scenario: Geração pelo grupo antigo
- **WHEN** se executa `python3 -m rsl busca gerar wos --gravar`
- **THEN** a saída tem o código USO, o `procedimento.md` da pasta `wos` de `[execucao] buscas` não muda, e `base gerar wos`
  é aceito pelo parser

#### Scenario: Ordem da filtragem pelo nome antigo
- **WHEN** se executa `python3 -m rsl triagem derivar`
- **THEN** a saída tem o código USO, nenhum arquivo é gravado, e `filtragem derivar` é aceito
  pelo parser

#### Scenario: Recusa desligada
- **WHEN** o autoteste reintroduz o grupo `busca` numa cópia do parser
- **THEN** o caso de nome retirado falha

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
