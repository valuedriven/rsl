# interface-de-comando Specification

## Purpose

Oferecer um ponto de entrada único para as operações do projeto, com códigos de saída que
distinguem a reprovação do conteúdo da falha em ler, e com nomes previsíveis para os
comandos e para os arquivos que eles gravam.

## Requirements

### Requirement: Ponto de entrada único
Toda operação SHALL ser executada por `python3 -m rsl <subcomando>`, a partir da raiz do
projeto. Os subcomandos canônicos SHALL ser os de “Comandos canônicos por entidade”, na forma
`<componente> <verbo> [opções]`, e a ajuda do topo SHALL agrupá-los pela entidade do
componente.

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
passos de preparação da base passaram a `buscas`, e a ordem de leitura da 1ª filtragem, a
`corpus filtrar`.

#### Scenario: Ajuda
- **WHEN** se executa `python3 -m rsl` sem subcomando
- **THEN** a ajuda lista os componentes canônicos agrupados por entidade, inclusive `buscas`,
  `corpus` e `projeto`, não lista `busca` nem `triagem`, e a saída tem o código USO

#### Scenario: Ajuda do subcomando de geração
- **WHEN** se executa `python3 -m rsl expressoes gerar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado

#### Scenario: Ajuda da geração dos procedimentos
- **WHEN** se executa `python3 -m rsl buscas gerar -h`
- **THEN** a ajuda mostra a base opcional e a opção `--gravar`. Diz também que, sem a
  base, o comando age sobre todas as bases, que, sem `--gravar`, nada é gravado, e que o
  procedimento é saída e se edita pela fonte

#### Scenario: Ajuda do início da fonte
- **WHEN** se executa `python3 -m rsl buscas iniciar -h`
- **THEN** a ajuda diz que o comando cria a fonte de uma base já registrada no protocolo, com
  os campos não deriváveis marcados `PENDENTE`, e que não sobrescreve fonte existente

#### Scenario: Ajuda do registro da execução
- **WHEN** se executa `python3 -m rsl buscas importar -h`
- **THEN** a ajuda mostra `--retorno`, `--data-hora` e `--filtro`, e diz que a execução é
  importada para a coleção do Zotero

#### Scenario: Ajuda da reobtenção da exportação
- **WHEN** se executa `python3 -m rsl buscas obter -h`
- **THEN** a ajuda diz que a exportação é reobtida da coleção da execução e gravada no cache

#### Scenario: Ajuda da deduplicação
- **WHEN** se executa `python3 -m rsl corpus deduplicar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é movido nem gravado

#### Scenario: Ajuda das ações da derivação
- **WHEN** se executa `python3 -m rsl expressoes contar -h`, `python3 -m rsl corpus derivar -h`
  ou `python3 -m rsl corpus filtrar -h`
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
- **THEN** a ajuda mostra as opções `--gravar` e `--arquivo`, diz que o arquivo de sementes
  comanda a coleção e que, sem `--gravar`, nada é gravado no Zotero nem na cópia, e nomeia as
  etapas encadeadas

#### Scenario: Catálogo no ponto de entrada
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo -h`
- **THEN** a ajuda descreve a geração do catálogo e a saída não tem código de erro

#### Scenario: Comando canônico agrupado
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao`
- **THEN** a operação mede a recuperação das sementes

#### Scenario: Ensaio seco sem planilha
- **WHEN** se executa `python3 -m rsl termos ensaiar`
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
- **THEN** a ajuda mostra `--mapa`, `--etapas`, `--fluxo`, `--json` e `--copia`, e diz que o
  comando não grava arquivo e lê as sementes do Zotero vivo, ou do instantâneo com `--copia`

#### Scenario: Panorama canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar`
- **THEN** a saída traz a etapa, os artefatos, as execuções, as métricas, as pendências e o
  próximo passo, sem exigir outra conferência

#### Scenario: Impacto canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar --dependencias --componente QT3`
- **THEN** a saída lista os dependentes do componente, com a ação de cada aresta

#### Scenario: Cascata canônica
- **WHEN** se executa `python3 -m rsl projeto validar --dependencias`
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
- **WHEN** se executa `python3 -m rsl projeto atualizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado, e que só as
  ações `regenerar` com comando declarado são executadas

#### Scenario: Padronização na ajuda
- **WHEN** se executa `python3 -m rsl termos padronizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado e nenhuma
  requisição é feita

### Requirement: Correspondência com os nomes das specs
As specs que citam as operações pelos nomes antigos SHALL ser lidas por esta
correspondência:

| Nome antigo | Subcomando |
| --- | --- |
| `--conferir` | `protocolo validar`, `buscas validar`, `projeto validar --configuracao`, `projeto validar --dependencias` |
| `--conferir-dados` | `buscas validar`, `corpus validar`, `projeto validar --configuracao` |
| `--autoteste` | `projeto validar --autoteste` |
| `--mostrar` | `projeto mostrar --configuracao` |
| `--pendencias` | `projeto mostrar --pendencias` |
| `gen_semente.py` | `termos ensaiar` |
| `--validar` | `termos validar` |
| `--registrar` | `buscas importar` |
| `--derivar` | `expressoes contar` |
| `--aderencia` | `indicadores medir --recuperacao` |
| `--fidelidade` | `indicadores medir --fidelidade` |
| `--sensibilidade` | `indicadores medir --sensibilidade` |

O comportamento exigido por essas specs MUST NOT mudar com a troca de nome. `--sincronizar`
não tem sucessor: requisito que o cite fica sem efeito. `--expressão de controle`, `--exportar` e
`--importar` também não têm sucessor, porque `termos validar` os absorveu: requisito que os
cite fica sem efeito. Requisito que exija de
`gen_semente.py` a gravação da planilha de aderência também fica sem efeito, porque a
planilha foi retirada.

#### Scenario: Requisito antigo
- **WHEN** uma spec exige que `--conferir` reprove um defeito
- **THEN** `python3 -m rsl protocolo validar` reprova esse defeito

#### Scenario: Requisito da expressão de controle antiga
- **WHEN** uma spec exige que `--expressão de controle` mostre um endereço
- **THEN** o requisito fica sem efeito, e a verificação do endereço é a pré-checagem de
  `termos validar --gravar`

### Requirement: Autoteste único
`python3 -m rsl projeto validar --autoteste` SHALL executar, numa só chamada, todos os autotestes do
projeto, inclusive a prova da composição da derivação, e informar a contagem de cada grupo.
Por padrão, a saída SHALL listar só as falhas, os casos não executados e o resumo por grupo;
`--detalhado` SHALL listar também cada caso aprovado.

#### Scenario: Composição incluída
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste`
- **THEN** o resumo traz os casos da prova da composição ao lado dos demais grupos

#### Scenario: Saída silenciosa
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste` sem `--detalhado`
- **THEN** a saída não lista caso aprovado e o resumo traz a contagem de cada grupo

#### Scenario: Saída detalhada
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste --detalhado`
- **THEN** cada caso aprovado é listado, além das falhas e do resumo

#### Scenario: Ajuda do autoteste
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste -h`
- **THEN** a ajuda mostra `--detalhado`, `--grupo` e `--tempo`, e diz que o escopo reduzido
  termina PARCIAL

### Requirement: Escopo reduzido do autoteste
`python3 -m rsl projeto validar --autoteste --grupo CHAVE` SHALL executar só os grupos cuja chave é
`CHAVE`, como impressa no resumo, mantendo o portão de coerência inicial, e SHALL terminar
PARCIAL quando não houver falha, informando quantos grupos ficaram fora. Chave inexistente
SHALL terminar USO, sem executar caso.

#### Scenario: Grupo selecionado
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste --grupo CHAVE`
- **THEN** só os grupos dessa chave são executados e a saída informa o escopo reduzido

#### Scenario: Grupo com falha
- **WHEN** um grupo selecionado tem caso que falha
- **THEN** a saída termina REPROVADO, e não PARCIAL

#### Scenario: Chave inexistente
- **WHEN** `CHAVE` não corresponde a nenhuma chave do resumo
- **THEN** a saída termina USO e nenhum caso é executado

### Requirement: Custo por grupo do autoteste
`python3 -m rsl projeto validar --autoteste --tempo` SHALL relatar o tempo decorrido de cada grupo e o
total, sem alterar o resultado, a contagem nem o código de saída.

#### Scenario: Relato de tempo
- **WHEN** se executa `python3 -m rsl projeto validar --autoteste --tempo`
- **THEN** cada grupo traz o seu tempo e a saída traz o total

### Requirement: Códigos de saída semânticos
Todo subcomando SHALL terminar com um destes códigos, e com nenhum outro:

| Código | Nome | Quando |
| --- | --- | --- |
| 0 | OK | a operação terminou e nada reprovou |
| 1 | REPROVADO | uma conferência ou uma condição de aceite reprovou o conteúdo: problema de coerência, `buscas importar` recusado, fidelidade acima do limiar, autoteste com caso que falhou |
| 2 | USO | argumento ou subcomando inválido |
| 3 | CONFIGURACAO | `config.toml` ausente, inválido ou incompleto, ou chave de arquivo do protocolo de busca que aponta arquivo inexistente |
| 4 | PROTOCOLO_ILEGIVEL | protocolo ou procedimento de busca fora da gramática que o leitor exige |
| 5 | DADOS | arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível |
| 6 | PARCIAL | autoteste sem falha, com casos não executados |
| 7 | FONTE_EXTERNA | fonte externa com erro, bloqueio, captcha ou limite excedido |

Quando mais de uma condição ocorre, vale a de maior gravidade, nesta ordem: CONFIGURACAO,
PROTOCOLO_ILEGIVEL, DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL.

#### Scenario: Protocolo ilegível não é reprovação
- **WHEN** o protocolo não tem a seção "Expressões de busca" e se executa `protocolo validar`
- **THEN** a saída tem o código PROTOCOLO_ILEGIVEL, e não REPROVADO, e a mensagem nomeia a
  seção

#### Scenario: Coerência reprovada
- **WHEN** o protocolo é legível e uma STR tem termo fora do quadro da sua faceta
- **THEN** `protocolo validar --expressoes` sai com REPROVADO

#### Scenario: Configuração inválida
- **WHEN** o `config.toml` não é TOML válido
- **THEN** qualquer subcomando sai com CONFIGURACAO, e a mensagem nomeia o arquivo

#### Scenario: Arquivo alimentado ausente
- **WHEN** nenhuma base tem `execucoes.toml` e se executa `expressoes contar`
- **THEN** a saída tem o código DADOS, e a mensagem nomeia o `execucoes.toml` e as pastas das
  bases

#### Scenario: Autoteste parcial
- **WHEN** o autoteste não tem falha e tem casos não executados
- **THEN** a saída tem o código PARCIAL, e não OK

### Requirement: Códigos documentados e exibidos
A tabela de códigos de saída SHALL constar da ajuda de `python3 -m rsl` e do README. Toda
saída diferente de OK MUST trazer, na última linha, o nome do código.

#### Scenario: Última linha
- **WHEN** `protocolo validar` reprova
- **THEN** a última linha da saída contém `REPROVADO`

### Requirement: Importação sem efeito
Importar qualquer módulo de `rsl` MUST NOT ler o `config.toml`, ler o protocolo, gravar
arquivo nem encerrar o processo. A leitura SHALL acontecer só quando um subcomando a
pede.

#### Scenario: Configuração inválida e importação
- **WHEN** o `config.toml` é inválido e se importa o módulo de derivação
- **THEN** a importação conclui sem erro, e o erro de configuração só aparece quando um
  subcomando é executado

### Requirement: Convenção de nomes
Os subcomandos SHALL ser `<componente> <ação> [opções]`, com a ação no infinitivo, em
português e sem acento, e o componente um nó da hierarquia revisão → entidade → componente,
da lista fechada de componentes. Não há exceção: todo subcomando tem componente e ação, e
nenhum tem argumento posicional. Os arquivos que os subcomandos gravam SHALL seguir estas
regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_eb2.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[execucao] sensibilidade`.

#### Scenario: Saída por expressão
- **WHEN** `indicadores medir --fidelidade --base wos --expressao EB2 --arquivo e.ris` confere a
  EB2 na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_eb2.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o arquivo de termos se chama `controle_terminologico.toml` e o registro de
  consultas, `consultas_terminologicas.toml`, e não há arquivo de resultado técnico

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a validação do
  componente `termos`
- **THEN** o nome canônico é `termos validar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[execucao] sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `indicadores medir --sensibilidade --base wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`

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

### Requirement: Nomes antigos recusados
Os nomes antigos de comando renomeados pelas changes `namespace-de-comandos-e-skills` e
`padronizar-comandos`, os nomes `procedimentos iniciar`, `procedimentos gerar`,
`sondagens registrar`, `busca sondar` e `busca registrar`, retirados quando os passos da
busca passaram a `buscas`, e o grupo `aderencia` (`aderencia ensaiar`,
`aderencia medir`, `aderencia diagnosticar`), dividido em `termos ensaiar`,
`indicadores medir --recuperacao` e `indicadores diagnosticar --recuperacao` quando a
aderência passou a se chamar recuperação das sementes, MUST NOT ser aceitos: cada um MUST
terminar com o código USO, sem executar operação e sem gravar. A recusa MUST NOT encaminhar
ao comando novo nem aceitar alias: nenhuma tabela de correspondência entre o nome antigo e o
novo é mantida. Pela `padronizar-comandos`, são nomes antigos `documentos conferir`,
`documentos gramatica`, `dados conferir`, `projeto panorama`, `projeto pendencias`,
`projeto impacto`, `projeto cascata`, `projeto autoteste`, o uso de `termos buscar --sugerir`
e de `termos buscar --versao`, `busca importar`, `busca obter`, `busca deduplicar`,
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
- **THEN** a saída tem o código USO, nada é medido nem gravado, e
  `indicadores medir --recuperacao`, `termos ensaiar` e
  `indicadores diagnosticar --recuperacao --base wos` são aceitos pelo parser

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
- **THEN** a saída tem o código USO, nada é lido nem gravado, e `protocolo validar` é
  aceito pelo parser

#### Scenario: Renomeação da métrica
- **WHEN** se executa `python3 -m rsl conferencia fidelidade`
- **THEN** a saída tem o código USO, nada é medido nem gravado, e
  `indicadores medir --fidelidade` é aceito pelo parser

#### Scenario: Ação em opção recusada
- **WHEN** se executa `python3 -m rsl termos buscar --sugerir`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e `termos sugerir` é
  aceito pelo parser

#### Scenario: Recusa desligada
- **WHEN** o autoteste reintroduz o grupo `sondagens` no parser
- **THEN** o caso de nome antigo recusado falha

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

### Requirement: Documentos do projeto localizados pela configuração
O protocolo de busca SHALL ser localizado pelas chaves de arquivo de `[protocolo]` do
`config.toml` (`[protocolo] questoes`, `[protocolo] controle_terminologico`, `[protocolo] expressoes`, `[protocolo] criterios`, `[protocolo] revocacao`, `[protocolo] fontes`, `[protocolo] procedimentos` e `[protocolo] instrumentos`),
e o protocolo de análise, por `[protocolo] analise`; as informações gerais e o guia de execução,
por `[protocolo] geral` e `[protocolo] guia`; o plano, pelas chaves de `[gestao.plano]`; todos
com caminho relativo à raiz. Nenhum subcomando SHALL localizar esses documentos por caminho
fixo no código.

#### Scenario: Guia localizado pela chave
- **WHEN** `[protocolo] guia` aponta outro arquivo, numa cópia, e se executa `projeto gerar --catalogo`
- **THEN** o catálogo é derivado desse arquivo

#### Scenario: Nomes do projeto
- **WHEN** a configuração é a do projeto
- **THEN** o protocolo lido são os arquivos dessas oito chaves, e `projeto mostrar --configuracao` exibe
  o caminho de cada uma

#### Scenario: Protocolo de busca apontado noutra cópia
- **WHEN** `[protocolo] expressoes` aponta outro arquivo, numa cópia
- **THEN** todos os subcomandos leem esse arquivo, e `projeto mostrar --configuracao` exibe o caminho e
  a chave `[protocolo] expressoes`

### Requirement: Arquivo de avaliação localizado pela configuração
O arquivo de avaliação SHALL ser localizado pela chave `[gestao] avaliacao` do `config.toml`,
com caminho relativo à raiz. Nenhum subcomando SHALL localizá-lo por caminho fixo no código.

#### Scenario: Avaliação apontada noutra cópia
- **WHEN** `[gestao] avaliacao` aponta outro arquivo, numa cópia, e se executa
  `projeto avaliar`
- **THEN** a rubrica e o grafo são lidos desse arquivo

### Requirement: Chave de documento com arquivo ausente reprova
Toda chave de caminho de `[protocolo]`, `[gestao]` e `[gestao.plano]` que aponte arquivo ou
pasta ausente MUST ser recusada, nomeando a chave e o caminho: as oito chaves de arquivo do protocolo
de busca na carga da configuração, com CONFIGURACAO, porque todo subcomando depende do
protocolo de busca; as demais em `projeto validar --configuracao`, com REPROVADO. Nenhuma chave de documento SHALL ficar
fora das duas conferências. O autoteste SHALL provar a recusa de cada chave numa cópia, e o
caso MUST falhar com a conferência desligada.

#### Scenario: Plano renomeado sem atualizar a chave
- **WHEN** `[gestao.plano] escopo` aponta um arquivo que não existe
- **THEN** `projeto validar --configuracao` reprova, nomeando `[gestao.plano] escopo` e o caminho

#### Scenario: Protocolo de análise ausente
- **WHEN** `[protocolo] analise` aponta arquivo que não existe
- **THEN** `projeto validar --configuracao` reprova, nomeando `[protocolo] analise` e o caminho

#### Scenario: Protocolo de busca ausente
- **WHEN** `[protocolo] criterios` aponta arquivo que não existe
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] criterios` e o caminho

#### Scenario: Chave nova de documento
- **WHEN** uma chave é acrescentada a `[protocolo]` ou a `[gestao]` no esquema da
  configuração, numa cópia, apontando arquivo ausente
- **THEN** a recusa ocorre sem que a conferência precise ser alterada

#### Scenario: Conferência desligada
- **WHEN** a reprovação de documento ausente é desligada no autoteste
- **THEN** o caso do plano ausente falha

### Requirement: Chave de flexões fora de documentos
As chaves `[documentos] flexoes` e `[dados] flexoes` MUST reprovar a configuração com
CONFIGURACAO, e a mensagem SHALL dizer que as exceções de flexão passaram ao arquivo de termos
(`[protocolo] termos`) e nomear `termos migrar`.

#### Scenario: Configuração antiga
- **WHEN** o `config.toml` traz `[dados] flexoes`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] termos` e `termos migrar`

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
A chave `protocolo` na raiz do `config.toml`, a chave `[protocolo] busca` (um só arquivo
Markdown) e a chave `[documentos] protocolo_analise` MUST reprovar a configuração com
CONFIGURACAO. A mensagem SHALL nomear a chave nova: as de arquivo do protocolo de busca, as
três primeiras, e `[protocolo] analise`, a última.

#### Scenario: Protocolo de busca na raiz
- **WHEN** o `config.toml` traz a chave `protocolo` na raiz com valor de caminho
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando as
  chaves de arquivo de `[protocolo]`

#### Scenario: Protocolo de busca num só arquivo
- **WHEN** o `config.toml` traz `[protocolo] busca`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando as
  chaves de arquivo de `[protocolo]`

#### Scenario: Protocolo de análise com o nome antigo
- **WHEN** o `config.toml` traz `[documentos] protocolo_analise`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[protocolo] analise`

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

### Requirement: Declaração de execução sem filtro
`buscas importar` SHALL aceitar `--sem-filtro`, que declara a execução sem filtro aplicado e
grava `filtros` vazio. A opção MUST ser exclusiva de `--filtro`: com os dois, o subcomando sai
com USO e nada é registrado. `--lote` MUST NOT aceitar `--sem-filtro` como opção da linha de
comando; o manifesto declara `sem_filtro = true` na entrada.

#### Scenario: Ajuda do registro da execução sem filtro
- **WHEN** se executa `python3 -m rsl buscas importar -h`
- **THEN** a ajuda mostra `--sem-filtro`, dizendo que declara a execução sem filtro e grava
  `filtros` vazio

### Requirement: Ajuda do ensaio seco com cobertura lexical
A ajuda de `termos ensaiar` SHALL nomear o comando como cobertura lexical em dry run, sobre
as sementes lidas do Zotero (a coleção viva por padrão, o instantâneo com `--copia`), e as
composições que ele relata (facetas âncora, executada e expressão de controle), e SHALL
dizer que o dry run é distinto da recuperação das sementes de `indicadores medir --recuperacao`, a única que
se compara ao limiar, e que o comando não grava arquivo.

#### Scenario: Ajuda do ensaio
- **WHEN** se executa `python3 -m rsl termos ensaiar -h`
- **THEN** a ajuda traz a marca "dry run", a distinção para a recuperação das sementes de
  `indicadores medir --recuperacao` e o `--copia` como leitura do instantâneo

#### Scenario: Ensaio seco com cobertura lexical
- **WHEN** se executa `python3 -m rsl termos ensaiar`
- **THEN** o bloco de cobertura lexical (dry run) é impresso e nenhum arquivo é gravado

### Requirement: Lista fechada de ações
A ação de todo subcomando SHALL ser um verbo desta lista, com o significado declarado:

| Verbo | Significado |
| --- | --- |
| `mostrar` | exibe estado, contrato ou roteiro, sem julgar |
| `validar` | confere contra regras e reprova; com `--gravar`, aplica as correções que calcula |
| `avaliar` | aplica a rubrica e produz o dossiê, sem reprovar |
| `medir` | calcula métrica sobre dados reais, com o parâmetro do protocolo |
| `ensaiar` | prévia sobre caso mínimo, limite inferior, sem valor de aceite |
| `diagnosticar` | explica a causa de um resultado medido |
| `simular` | calcula o efeito de alteração hipotética sem aplicá-la |
| `gerar` | produz saída derivada de fonte do projeto |
| `derivar` | calcula conjuntos derivados das execuções, sem nova consulta |
| `contar` | calcula contagens a partir das execuções ou do Zotero, sem nova consulta à base |
| `filtrar` | prepara a filtragem dos estudos a partir dos registros derivados |
| `iniciar` | cria estrutura a partir do modelo, sem sobrescrever; com `--gravar`, cria |
| `sondar` | roteiro e registro de sondagem |
| `importar` | traz exportação externa e registra a execução |
| `obter` | recompõe cache a partir da fonte viva |
| `versionar` | calcula a versão ativa por par e lista as execuções; com `--gravar`, materializa o estado |
| `expurgar` | planeja e, com `--gravar`, apaga itens e coleções das versões vencidas |
| `sincronizar` | alinha fonte externa ao arquivo do projeto e refaz a cópia |
| `buscar` | consulta fonte externa e grava o registro |
| `sugerir` | propõe candidatos |
| `padronizar` | aplica ao quadro as propostas de padronização com resposta única; sem `--gravar`, mostra o plano |
| `migrar` | converte arquivos da forma anterior para a vigente; sem `--gravar`, mostra o plano |
| `deduplicar` | planeja e, com `--gravar`, executa a deduplicação |
| `complementar` | preenche campo vazio de registro a partir de fonte externa; sem `--gravar`, mostra o plano |
| `atualizar` | executa em ordem a regeneração do defasado |

Verbo novo exige incluí-lo nesta lista e na tabela de comandos. `conferir`, `executar` e
`versoes` não estão na lista; `registrar` não entra.

#### Scenario: Ação fora da lista reprovada
- **WHEN** a conferência de construção percorre uma tabela de comandos com a ação `conferir`
- **THEN** a conferência reprova, porque `conferir` não está na lista fechada

### Requirement: Garantia por construção
Uma conferência SHALL percorrer a tabela de comandos e reprovar componente sem ação,
componente fora da lista fechada de componentes, ação fora da lista fechada de ações,
placeholder fora da lista fechada de placeholders, opção que recebe valor sem placeholder
declarado, verbo com mais de um atributo sem exclusividade e subcomando que grava sem
`--gravar`. Opção oculta da ajuda não é conferida. O autoteste SHALL injetar um verbo e um
placeholder fora das listas e exigir a reprovação; com a conferência desligada, o caso SHALL
falhar.

#### Scenario: Componente sem ação
- **WHEN** a conferência de construção encontra um componente sem ação
- **THEN** reprova, nomeando o componente

#### Scenario: Placeholder fora da lista
- **WHEN** a conferência de construção encontra um metavar fora da lista fechada
- **THEN** reprova, nomeando o placeholder

#### Scenario: Conferência desligada
- **WHEN** o autoteste desliga a conferência e injeta um verbo fora da lista
- **THEN** o caso de garantia por construção falha

#### Scenario: Opção sem placeholder
- **WHEN** a conferência de construção encontra uma opção que recebe valor e exibe o nome
  gerado do destino, como `--data-hora DATA_HORA` sem placeholder declarado
- **THEN** reprova, nomeando o comando e a opção

### Requirement: Lista fechada de placeholders
Todo placeholder exibido pela ajuda, de posicional ou de valor de opção, SHALL ser um desta
lista: `BASE`, `EXPRESSAO`, `SDn`, `FACETA`, `FCTn`, `IDIOMA`, `TERMO`, `COMPONENTE`, `ID`,
`ARQUIVO`, `MANIFESTO`, `RETORNO`, `NIVEL`, `CONSULTA`, `LEITURA`, `DATA_HORA`, `TEXTO`,
`CHAVE`, `CAMPO=VALOR`, `BIBLIOTECA` e `CAMPOS`. `BASE` designa só base de busca, e `SIGLA`
não é placeholder. Placeholder novo exige incluí-lo nesta lista e no parser.

#### Scenario: Base de busca
- **WHEN** se executa `python3 -m rsl buscas gerar -h`
- **THEN** a sinopse mostra `BASE` como alvo opcional, e não `SIGLA`

#### Scenario: Mesmo valor, mesmo placeholder
- **WHEN** se compara a ajuda de `buscas obter` com a de `corpus complementar`
- **THEN** as duas mostram `--execucao ID`

### Requirement: Nomes retirados pela refatoração terminológica
Os comandos `busca iniciar`, `busca gerar` e `triagem derivar` MUST terminar com o código
USO, sem executar operação e sem gravar, e MUST NOT encaminhar a `buscas iniciar`,
`buscas gerar` ou `corpus filtrar` nem aceitar alias. O autoteste SHALL provar a recusa,
com contraprova de que o canônico é aceito, e SHALL falhar quando o nome antigo é
reintroduzido numa cópia do parser.

#### Scenario: Geração pelo grupo antigo
- **WHEN** se executa `python3 -m rsl busca gerar wos --gravar`
- **THEN** a saída tem o código USO, o `procedimento.md` da pasta `wos` de `[execucao] buscas` não muda, e `buscas gerar --base wos`
  é aceito pelo parser

#### Scenario: Ordem da filtragem pelo nome antigo
- **WHEN** se executa `python3 -m rsl triagem derivar`
- **THEN** a saída tem o código USO, nenhum arquivo é gravado, e `corpus filtrar` é aceito
  pelo parser

#### Scenario: Recusa desligada
- **WHEN** o autoteste reintroduz o grupo `busca` numa cópia do parser
- **THEN** o caso de nome retirado falha

### Requirement: Chaves retiradas pela refatoração terminológica
As chaves `[saidas] ordem_triagem` e `capacidade_triagem` do `config.toml` MUST reprovar com
o código CONFIGURACAO, com mensagem que nomeie a chave nova (`[saidas] ordem_filtragem`,
`capacidade_filtragem`).

#### Scenario: Chave antiga da saída
- **WHEN** o `config.toml` traz `[saidas] ordem_triagem`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem nomeia
  `[saidas] ordem_filtragem`

### Requirement: Papel da expressão de controle nas saídas
A expressão formada exatamente pelas facetas âncora SHALL ser nomeada "expressão de controle"
na ajuda, nas mensagens, nos relatórios, nos arquivos gravados e nos cabeçalhos que os
comandos escrevem, e `controle` nas chaves de saída legível por máquina (`--json`). Nenhuma
saída de comando MUST usar "sonda" para designar esse papel. "Sondagem" continua designando
só a sondagem de sintaxe da base.

#### Scenario: Configuração exibida
- **WHEN** se executa `python3 -m rsl projeto mostrar --configuracao`
- **THEN** a saída traz `controle: EB5` ao lado de `executada: EB4`, com a origem
  `protocolo (composição)`, e não traz `sonda`

#### Scenario: Relatório de indicadores
- **WHEN** se executa `python3 -m rsl indicadores gerar`
- **THEN** o relatório nomeia a EB5 como expressão de controle, e a palavra "sonda" não
  aparece nele

#### Scenario: Prova por construção
- **WHEN** o autoteste troca, numa cópia, o nome declarado do papel
- **THEN** a ajuda e o relatório sintético passam a exibir o nome trocado, o que prova que
  nenhum literal do papel está repetido fora da declaração

### Requirement: Versões das execuções
`buscas versionar [--base BASE] [--expressao EXPRESSAO]` SHALL listar, por par, as execuções ativas, vencidas e
expurgadas, com data e identificador, e as divergências entre o estado gravado e a versão
calculada. Sem `--gravar`, MUST NOT gravar arquivo, MUST NOT escrever no Zotero e SHALL sair com
OK. Com `--gravar`, SHALL gravar `estado`, mover as coleções vencidas para `obsoletas` e devolver
à base a coleção ativa que estiver em `obsoletas`.

#### Scenario: Ajuda das versões
- **WHEN** se executa `python3 -m rsl buscas versionar -h`
- **THEN** a ajuda mostra `--gravar`, a base e a expressão opcionais, e diz que, sem `--gravar`,
  nada é gravado no registro nem no Zotero

#### Scenario: Plano das versões
- **WHEN** se executa `buscas versionar` com execuções ativas e vencidas no registro
- **THEN** a saída lista cada par com as ativas, as vencidas e as expurgadas, e não grava nada

#### Scenario: Gravação das versões
- **WHEN** se executa `buscas versionar --gravar`
- **THEN** o `estado` de cada execução coincide com a versão calculada, e as coleções vencidas
  estão em `obsoletas`

#### Scenario: Filtro por base e expressão
- **WHEN** se executa `buscas versionar --base wos --expressao EB4`
- **THEN** a saída trata só do par formado pela base `wos` e pela expressão `EB4`

#### Scenario: Versão impossível de gravar
- **WHEN** um par não tem versão ativa porque a execução mais recente tem status inválido
- **THEN** `buscas versionar --gravar` sai com REPROVADO e nomeia a execução

#### Scenario: Base inexistente
- **WHEN** se executa `buscas versionar --base base-inexistente`
- **THEN** a saída tem o código DADOS e nomeia a base

### Requirement: Expurgo das versões
`buscas expurgar [--base BASE] [--expressao EXPRESSAO] [--gravar]` SHALL operar só sobre execuções `vencido` do
escopo; sem `--gravar`, só relata o plano, e com `--gravar`, apaga os itens e as coleções. Base
ou expressão inexistente MUST sair com DADOS; erro da fonte MUST sair com FONTE_EXTERNA, sem
nova tentativa.

#### Scenario: Ajuda do expurgo
- **WHEN** se executa `python3 -m rsl buscas expurgar -h`
- **THEN** a ajuda mostra `--gravar`, a base e a expressão opcionais, e diz que, sem `--gravar`,
  nada é apagado

#### Scenario: Plano do expurgo
- **WHEN** se executa `buscas expurgar` sem `--gravar`
- **THEN** a saída lista as coleções vencidas e os itens a apagar e a manter, e nada é apagado

#### Scenario: Base inexistente no expurgo
- **WHEN** se executa `buscas expurgar --base base-inexistente`
- **THEN** a saída tem o código DADOS e nomeia a base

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
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo

### Requirement: Comandos canônicos por entidade
Os subcomandos canônicos SHALL ser exatamente os da tabela de comandos, cada um na forma
`<componente> <verbo> [opções]`, nos oito componentes `projeto`, `protocolo`, `termos`,
`expressoes`, `sementes`, `buscas`, `indicadores` e `corpus`.

#### Scenario: Ajuda geral
- **WHEN** se executa `python3 -m rsl -h`
- **THEN** a ajuda lista exatamente os comandos da tabela, agrupados por entidade

### Requirement: Argumento nomeado no lugar de posicional
Nenhum subcomando SHALL receber argumento posicional: base, expressão, arquivo, sondagem,
faceta, idioma, termo e componente da cascata SHALL ser opções nomeadas.

#### Scenario: Argumento posicional recusado
- **WHEN** se executa `python3 -m rsl buscas iniciar wos`
- **THEN** a saída tem o código USO, nenhuma pasta é criada, e a mensagem indica `--base`

### Requirement: Lista fechada de componentes
O componente de todo subcomando SHALL ser um desta lista: `projeto`, `protocolo`, `termos`,
`expressoes`, `sementes`, `buscas`, `indicadores` e `corpus`.
Componente fora da lista MUST terminar com o código USO, sem executar operação e sem gravar,
sem encaminhar a outro comando e sem alias. Componente novo exige incluí-lo nesta lista.

#### Scenario: Componente fora da lista
- **WHEN** a conferência de construção percorre uma tabela de comandos com o componente
  `recuperacao`
- **THEN** a conferência reprova, nomeando o componente

### Requirement: Atributo como opção
Sem atributo, o verbo SHALL atuar sobre o próprio componente; o atributo, opção sem valor,
SHALL escolher outro objeto dentro dele. Verbo que não atua sobre o próprio componente MUST
receber exatamente um atributo; sem atributo, ou com mais de um em qualquer verbo, MUST
terminar com USO, listando os atributos aceitos. Opção que só muda a apresentação do mesmo
objeto não é atributo. Opção alheia ao atributo escolhido MUST terminar com USO.

#### Scenario: Atributo obrigatório
- **WHEN** se executa `python3 -m rsl indicadores medir`
- **THEN** a saída tem o código USO e lista `--recuperacao`, `--fidelidade` e
  `--sensibilidade`

#### Scenario: Atributos em conflito
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao --sensibilidade --base wos`
- **THEN** a saída tem o código USO, e nada é medido nem gravado

#### Scenario: Opção alheia ao atributo
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao --termo X`
- **THEN** a saída tem o código USO, porque `--termo` só vale com `--sensibilidade` em
  `indicadores simular`

#### Scenario: Ajuda por atributo
- **WHEN** se executa `python3 -m rsl indicadores medir -h`
- **THEN** a ajuda lista cada atributo com as opções que ele aceita

#### Scenario: Verbo sobre o próprio componente
- **WHEN** se executa `python3 -m rsl projeto mostrar --etapas`
- **THEN** a saída é o estado do projeto na vista de etapas, sem exigir atributo, e
  `projeto mostrar --configuracao --pendencias` sai com USO

### Requirement: Uma regra por opção
Uma opção SHALL ter o mesmo nome, o mesmo placeholder, a mesma aridade e o mesmo significado
em todo subcomando que a aceita. `--data-hora DATA_HORA` MUST ser obrigatória em todo
registro e MUST NOT ter padrão.

#### Scenario: Importação sem data e hora
- **WHEN** se executa `buscas importar --base wos --expressao EB4 --arquivo e.ris
  --retorno 98 --sem-filtro --gravar` sem `--data-hora`
- **THEN** a saída tem o código USO, nada é importado no Zotero e o registro das execuções
  não muda

#### Scenario: Prova por construção
- **WHEN** o autoteste declara numa cópia da tabela a mesma opção com dois placeholders
- **THEN** a montagem da tabela reprova, nomeando a opção e os dois comandos

### Requirement: Retorno e exportação por consulta
Quando o subcomando submete várias consultas, a opção que se refere a uma delas SHALL ser
repetível e trazer o identificador da consulta antes do valor (`--retorno CONSULTA RETORNO`,
`--retorno NIVEL RETORNO`); com uma consulta só, o valor vem sozinho (`--retorno RETORNO`).

#### Scenario: Retorno por consulta na sondagem
- **WHEN** se executa `buscas sondar --base wos --sondagem SD3 --retorno 2 15
  --data-hora 2026-12-10T10:00 --gravar`
- **THEN** o retorno 15 é registrado para a consulta 2 da SD3, e as demais consultas ficam
  sem retorno

### Requirement: Manifesto e nova baixa
`--lote MANIFESTO` SHALL ler um arquivo TOML com as entradas do registro individual, conferir
todas antes de gravar e, havendo recusa, MUST NOT gravar nenhuma, listando todas e terminando
com o código mais grave. `--rebaixar` SHALL baixar de novo as cópias de execução que o
comando usa; `--force` MUST NOT ser aceito.

#### Scenario: Opção antiga de nova baixa
- **WHEN** se executa `python3 -m rsl indicadores medir --recuperacao --force`
- **THEN** a saída tem o código USO e a mensagem indica `--rebaixar`

### Requirement: Leitura do instantâneo com --copia
`--copia` SHALL ler o instantâneo da fonte externa que o comando usa, em vez da fonte viva,
sem acesso à rede; a ajuda de cada comando SHALL nomear a chave do `config.toml` do
instantâneo que ele lê. `--instantaneo` MUST NOT ser aceito.

#### Scenario: Contagens sem o Zotero
- **WHEN** se executa `python3 -m rsl corpus contar --copia`
- **THEN** as contagens vêm do registro das execuções e de `[execucao] instantaneo_prisma`,
  e o Zotero não é acessado

#### Scenario: Opção antiga do instantâneo
- **WHEN** se executa `python3 -m rsl corpus contar --instantaneo`
- **THEN** a saída tem o código USO e a mensagem indica `--copia`

### Requirement: Repartição das conferências
Os comandos agregados `documentos validar` e `dados validar` MUST NOT existir. As
conferências que eles reuniam SHALL continuar, sem mudar a regra que aplicam, no comando do componente do arquivo que cada uma
pode reprovar: `protocolo validar`, `buscas validar`, `corpus validar`,
`projeto validar --configuracao` ou `projeto validar --dependencias`. A conferência das bases
SHALL seguir a regra mais estrita das duas, a que antes era de `documentos validar`.

#### Scenario: Procedimento gravado defasado
- **WHEN** o procedimento gravado de uma base difere da geração
- **THEN** `buscas validar --base` dessa base reprova, e `protocolo validar` não acusa o
  procedimento

#### Scenario: Arquivo fora das chaves da entidade
- **WHEN** a pasta de uma entidade contém um arquivo que nenhuma chave do `config.toml` nomeia
- **THEN** `projeto validar --configuracao` reprova, nomeando o arquivo

#### Scenario: Conferência repartida desligada
- **WHEN** o autoteste desliga uma conferência repartida e injeta o defeito que ela pega
- **THEN** o caso da conferência no comando de destino falha

### Requirement: Componentes do protocolo na validação
`protocolo validar` sem atributo SHALL executar todas as conferências do protocolo; com
`--termos`, `--expressoes`, `--criterios`, `--fontes`, `--questoes` ou `--sementes`, SHALL
executar só as do componente. Nenhum desses componentes SHALL ter `validar` próprio, exceto
`termos validar`, que é a validação terminológica.

#### Scenario: Componente do protocolo
- **WHEN** um critério de elegibilidade está sem justificativa
- **THEN** `protocolo validar` e `protocolo validar --criterios` reprovam, e
  `protocolo validar --sementes` não acusa o critério

### Requirement: Escrita só com --gravar
Todo subcomando que grava em arquivo de `[protocolo]`, `[gestao]` ou `[execucao]`, ou no
Zotero, SHALL aceitar `--gravar` e, sem ele, MUST NOT gravar: mostra o que gravaria e termina
com o código de sucesso. Saída regenerável de `[saidas]` e cache de `[temporarios]` não
exigem `--gravar`.

#### Scenario: Registro de sondagem sem --gravar
- **WHEN** se executa `buscas sondar --base wos --sondagem SD3 --retorno 1 40
  --data-hora 2026-12-10T10:00`
- **THEN** a saída mostra o registro que seria gravado, e as sondagens da pasta `wos` não
  mudam

#### Scenario: Importação sem --gravar
- **WHEN** se executa `buscas importar` com todos os dados válidos e sem `--gravar`
- **THEN** a saída mostra a coleção e a entrada que seriam criadas, e o Zotero e o registro
  das execuções não mudam

#### Scenario: Início da base sem --gravar
- **WHEN** se executa `buscas iniciar --base nova` sem `--gravar`
- **THEN** a saída lista os arquivos que seriam criados, e nenhuma pasta é criada

### Requirement: Saída JSON de mostrar e validar
Todo subcomando `mostrar` e `validar` SHALL aceitar `--json` e, com ele, imprimir só um
documento JSON na saída padrão, com o mesmo código de saída da forma textual.

#### Scenario: Validação do protocolo em JSON
- **WHEN** se executa `python3 -m rsl protocolo validar --json`
- **THEN** a saída padrão é um documento JSON válido, e o código de saída é o mesmo de
  `protocolo validar`

### Requirement: Nomes retirados pela organização por entidade
Os componentes `documentos`, `dados`, `gramatica`, `pendencias`, `dependencias`,
`autoteste`, `configuracao`, `versoes`, `strings`, `catalogo`, `cobertura`, `recuperacao`,
`fidelidade`, `sensibilidade`, `base`, `sondagem`, `execucoes`, `registros` e `filtragem`
MUST terminar com o código USO, sem executar operação e sem gravar, sem encaminhar ao
comando novo e sem alias.

#### Scenario: Medição pelo componente antigo
- **WHEN** se executa `python3 -m rsl recuperacao medir`
- **THEN** a saída tem o código USO, nada é medido, e `indicadores medir --recuperacao` é aceito

### Requirement: Ações retiradas pela organização por entidade
As ações `expressoes derivar`, `execucoes versoes` e `autoteste executar` MUST terminar com
o código USO, sem executar operação e sem gravar, sem encaminhar ao comando novo e sem alias.

#### Scenario: Ação antiga
- **WHEN** se executa `python3 -m rsl expressoes derivar`
- **THEN** a saída tem o código USO, e `expressoes contar` é aceito pelo parser

### Requirement: Prova da recusa dos nomes retirados
O autoteste SHALL provar a recusa de um comando de cada componente e de cada ação retirados,
com contraprova de que o canônico é aceito, e SHALL falhar quando um componente ou uma ação
retirados são reintroduzidos numa cópia da tabela.

#### Scenario: Recusa desligada
- **WHEN** o autoteste reintroduz o componente `registros` numa cópia da tabela
- **THEN** o caso de nome retirado falha

### Requirement: Nome de comando gravado em arquivo
Nome de comando que um leitor interpreta num arquivo do projeto SHALL ser conferido contra a
tabela de comandos: aresta de regeneração de `[gestao] avaliacao` com comando que a tabela
não declara MUST reprovar o grafo. Marcador de bloco gravado em arquivo do projeto MUST NOT
conter nome de comando; o marcador de início dos resultados registrados no `sondagens.toml`
é `# >>> resultados registrados — gerado; não editar`, e arquivo com outro marcador MUST
reprovar com DADOS.

#### Scenario: Aresta com comando retirado
- **WHEN** uma aresta de regeneração de `gestao/avaliacao.toml` traz `comando = "base gerar"`
- **THEN** a leitura do grafo reprova, nomeando a aresta e o comando

#### Scenario: Marcador antigo das sondagens
- **WHEN** um `sondagens.toml` traz o marcador que cita `sondagem executar`
- **THEN** `buscas sondar` sai com DADOS, sem ler nem gravar resultados
