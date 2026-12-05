# interface-de-comando Specification

## Purpose

Oferecer um ponto de entrada único para as operações do projeto, com códigos de saída que
distinguem a reprovação do conteúdo da falha em ler, e com nomes previsíveis para os
comandos e para os arquivos que eles gravam.

## Requirements

### Requirement: Ponto de entrada único
Toda operação SHALL ser executada por `python3 -m rsl <subcomando>`, a partir da raiz do
projeto. Os subcomandos canônicos SHALL ser estes:

- `documentos conferir` e `documentos gramatica`;
- `dados conferir`;
- `projeto autoteste`, `projeto pendencias`, `projeto panorama`, `projeto avaliar`,
  `projeto impacto <componente>`, `projeto cascata` e `projeto atualizar`;
- `configuracao mostrar`;
- `termos validar` e `termos buscar`;
- `strings gerar`;
- `catalogo gerar`;
- `cobertura ensaiar`, `recuperacao medir` e `recuperacao diagnosticar <base>`;
- `sementes sincronizar`;
- `busca iniciar <sigla>`, `busca sondar <sigla> [<SDn>]`, `busca gerar [<sigla>]`,
  `busca importar`, `busca obter`, `busca deduplicar`, `busca derivar` e
  `busca indicadores [<sigla>]`;
- `registros derivar` e `triagem derivar`;
- `conferencia fidelidade`, `conferencia sensibilidade` e `conferencia simular`.

Os nomes antigos definidos na change `namespace-de-comandos-e-skills` MUST NOT ser aceitos,
conforme o requisito “Nomes antigos recusados”. Os scripts
`src/protocolo.py`, `src/derivar_expressoes.py`, `src/validar_termos.py` e
`src/gen_semente.py` MUST NOT continuar existindo como ponto de entrada. Os subcomandos
`termos sondar`, `termos exportar`, `termos importar` e `termos recomendar` MUST NOT
existir, porque `termos validar` e `termos buscar` os absorveram. Os subcomandos
`sementes copiar`, `sementes metadados` e `sementes completar` MUST NOT existir, porque
`sementes sincronizar` os absorveu: a cópia, os metadados e o complemento são etapas dele. O
subcomando `aderencia planilhar` MUST NOT existir, porque a planilha de aderência foi
retirada. Os grupos `procedimentos` e `sondagens` e o subcomando `busca registrar` MUST NOT
existir, porque os passos da busca passaram ao grupo `busca` (“Nomes antigos
recusados”).

#### Scenario: Ajuda
- **WHEN** se executa `python3 -m rsl` sem subcomando
- **THEN** a ajuda lista apenas os subcomandos canônicos, inclusive `busca`, `projeto panorama` e `projeto avaliar`, e a saída tem o código USO

#### Scenario: Ajuda do subcomando de geração
- **WHEN** se executa `python3 -m rsl strings gerar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado

#### Scenario: Ajuda da geração dos procedimentos
- **WHEN** se executa `python3 -m rsl busca gerar -h`
- **THEN** a ajuda mostra a sigla opcional e a opção `--gravar`. Diz também que, sem a
  sigla, o comando age sobre todas as bases, que, sem `--gravar`, nada é gravado, e que o
  procedimento é saída e se edita pela fonte

#### Scenario: Ajuda do início da fonte
- **WHEN** se executa `python3 -m rsl busca iniciar -h`
- **THEN** a ajuda diz que o comando cria a fonte de uma base já registrada no protocolo, com
  os campos não deriváveis marcados `PENDENTE`, e que não sobrescreve fonte existente

#### Scenario: Ajuda do registro da execução
- **WHEN** se executa `python3 -m rsl busca importar -h`
- **THEN** a ajuda mostra `--retorno`, `--data-hora` e `--filtro`, e diz que a execução é
  importada para a coleção do Zotero

#### Scenario: Ajuda da reobtenção da exportação
- **WHEN** se executa `python3 -m rsl busca obter -h`
- **THEN** a ajuda diz que a exportação é reobtida da coleção da execução e gravada no cache

#### Scenario: Ajuda da deduplicação
- **WHEN** se executa `python3 -m rsl busca deduplicar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é movido nem gravado

#### Scenario: Ajuda das ações da derivação
- **WHEN** se executa `python3 -m rsl busca derivar -h`, `python3 -m rsl registros derivar -h`
  ou `python3 -m rsl triagem derivar -h`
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
- **WHEN** se executa `python3 -m rsl projeto panorama -h`
- **THEN** a ajuda mostra `--mapa`, `--etapas`, `--fluxo` e `--json`, e diz que o comando não
  grava arquivo e não acessa rede

#### Scenario: Panorama canônico
- **WHEN** se executa `python3 -m rsl projeto panorama`
- **THEN** a saída traz a etapa, os artefatos, as execuções, as métricas, as pendências e o
  próximo passo, sem exigir outra conferência

#### Scenario: Impacto canônico
- **WHEN** se executa `python3 -m rsl projeto impacto CT3`
- **THEN** a saída lista os dependentes do componente, com a ação de cada aresta

#### Scenario: Cascata canônica
- **WHEN** se executa `python3 -m rsl projeto cascata`
- **THEN** a saída relata o estado de cada aresta do grafo

#### Scenario: Subcomandos de termos absorvidos
- **WHEN** se executa `python3 -m rsl termos sondar`, `termos exportar`, `termos importar` ou
  `termos recomendar`
- **THEN** a saída tem o código USO, nada é consultado nem gravado, e nenhum documento do
  projeto cita o subcomando como comando

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos validar -h`
- **THEN** a ajuda mostra `--gravar` e `--listar`, não pede sigla, diz que sem `--gravar`
  nada é gravado e nenhuma requisição é feita, que o `--gravar` aplica ao quadro a
  substituição pelo termo adotado e a mudança de linha e regenera as STRs, e declara que a
  mudança de `Caminho` e o acréscimo de instrumento não reabrem termo

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos -h`
- **THEN** a ajuda lista `validar` e `buscar`

#### Scenario: Ajuda da atualização
- **WHEN** se executa `python3 -m rsl projeto atualizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado, e que só as
  ações `regenerar` com comando declarado são executadas

### Requirement: Correspondência com os nomes das specs
As specs que citam as operações pelos nomes antigos SHALL ser lidas por esta
correspondência:

| Nome antigo | Subcomando |
| --- | --- |
| `--conferir` | `documentos conferir` |
| `--conferir-dados` | `dados conferir` |
| `--autoteste` | `projeto autoteste` |
| `--mostrar` | `configuracao mostrar` |
| `--pendencias` | `projeto pendencias` |
| `gen_semente.py` | `cobertura ensaiar` |
| `--validar` | `termos validar` |
| `--registrar` | `busca importar` |
| `--derivar` | `busca derivar` |
| `--aderencia` | `recuperacao medir` |
| `--fidelidade` | `conferencia fidelidade` |
| `--sensibilidade` | `conferencia sensibilidade` |

O comportamento exigido por essas specs MUST NOT mudar com a troca de nome. `--sincronizar`
não tem sucessor: requisito que o cite fica sem efeito. `--sonda`, `--exportar` e
`--importar` também não têm sucessor, porque `termos validar` os absorveu: requisito que os
cite fica sem efeito. Requisito que exija de
`gen_semente.py` a gravação da planilha de aderência também fica sem efeito, porque a
planilha foi retirada.

#### Scenario: Requisito antigo
- **WHEN** uma spec exige que `--conferir` reprove um defeito
- **THEN** `python3 -m rsl documentos conferir` reprova esse defeito

#### Scenario: Requisito da sonda antiga
- **WHEN** uma spec exige que `--sonda` mostre um endereço
- **THEN** o requisito fica sem efeito, e a verificação do endereço é a pré-checagem de
  `termos validar --gravar`

### Requirement: Autoteste único
`python3 -m rsl projeto autoteste` SHALL executar, numa só chamada, todos os autotestes do projeto,
inclusive a prova da composição da derivação, e informar a contagem de cada grupo.

#### Scenario: Composição incluída
- **WHEN** se executa `python3 -m rsl projeto autoteste`
- **THEN** o resumo traz os casos da prova da composição ao lado dos demais grupos

### Requirement: Códigos de saída semânticos
Todo subcomando SHALL terminar com um destes códigos, e com nenhum outro:

| Código | Nome | Quando |
| --- | --- | --- |
| 0 | OK | a operação terminou e nada reprovou |
| 1 | REPROVADO | uma conferência ou uma condição de aceite reprovou o conteúdo: problema de coerência, `busca importar` recusado, fidelidade acima do limiar, autoteste com caso que falhou |
| 2 | USO | argumento ou subcomando inválido |
| 3 | CONFIGURACAO | `config.toml` ausente, inválido ou incompleto, ou chave `protocolo` que aponta arquivo inexistente |
| 4 | PROTOCOLO_ILEGIVEL | protocolo ou procedimento de busca fora da gramática que o leitor exige |
| 5 | DADOS | arquivo alimentado, exportação ou arquivo de entrada ausente ou ilegível |
| 6 | PARCIAL | autoteste sem falha, com casos não executados |
| 7 | FONTE_EXTERNA | fonte externa com erro, bloqueio, captcha ou limite excedido |

Quando mais de uma condição ocorre, vale a de maior gravidade, nesta ordem: CONFIGURACAO,
PROTOCOLO_ILEGIVEL, DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL.

#### Scenario: Protocolo ilegível não é reprovação
- **WHEN** o protocolo não tem a seção "Expressões de busca" e se executa `documentos conferir`
- **THEN** a saída tem o código PROTOCOLO_ILEGIVEL, e não REPROVADO, e a mensagem nomeia a
  seção

#### Scenario: Coerência reprovada
- **WHEN** o protocolo é legível e uma STR tem termo fora do quadro da sua faceta
- **THEN** `documentos conferir` sai com REPROVADO

#### Scenario: Configuração inválida
- **WHEN** o `config.toml` não é TOML válido
- **THEN** qualquer subcomando sai com CONFIGURACAO, e a mensagem nomeia o arquivo

#### Scenario: Arquivo alimentado ausente
- **WHEN** `data/consulta_bases.json` não existe e se executa `busca derivar`
- **THEN** a saída tem o código DADOS, e a mensagem nomeia o arquivo

#### Scenario: Autoteste parcial
- **WHEN** o autoteste não tem falha e tem casos não executados
- **THEN** a saída tem o código PARCIAL, e não OK

### Requirement: Códigos documentados e exibidos
A tabela de códigos de saída SHALL constar da ajuda de `python3 -m rsl` e do README. Toda
saída diferente de OK MUST trazer, na última linha, o nome do código.

#### Scenario: Última linha
- **WHEN** `documentos conferir` reprova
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
Os subcomandos SHALL ser `grupo ação` quando houver grupo natural, com a ação no infinitivo,
em português e sem acento; o topo pode ser verbo quando não houver grupo. O grupo SHALL
nomear o artefato ou domínio (`documentos`, `dados`, `projeto`, `configuracao`, `termos`,
`strings`, `catalogo`, `cobertura`, `recuperacao`, `busca`, `conferencia`). Os arquivos que os subcomandos
gravam SHALL seguir estas regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_eb2.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[analise]`.

#### Scenario: Saída por expressão
- **WHEN** `conferencia fidelidade wos EB2` confere a EB2 na WoS
- **THEN** a saída gravada se chama `fidelidade_wos_eb2.csv`

#### Scenario: Planilha de validação
- **WHEN** a configuração é a do projeto
- **THEN** o registro da validação se chama `validacao_terminologica.toml`, e não há
  arquivo de resultado técnico

#### Scenario: Ação nominal recusada
- **WHEN** se tenta registrar um comando cuja ação é substantivo, como a validação do grupo
  `termos`
- **THEN** o nome canônico é `termos validar`, e o substantivo não é aceito como comando

#### Scenario: Arquivo de sensibilidade
- **WHEN** `conferencia sensibilidade wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[analise]
  sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `conferencia sensibilidade wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`

### Requirement: Configuração dos registros da validação
`[dados] validacao` SHALL constar do `config.toml` e apontar o registro único da validação
terminológica. A chave `[dados] consulta_terminologica` MUST reprovar com CONFIGURACAO, e a
mensagem MUST dizer que o resultado técnico foi absorvido pelo registro de `[dados]
validacao`. A seção `[planilha]` MUST reprovar com mensagem que nomeia `[dados] validacao`.

#### Scenario: Chaves presentes
- **WHEN** a configuração do projeto é lida
- **THEN** `[dados] validacao` resolve o registro da validação

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não traz `[dados] validacao`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, nomeando a
  chave

#### Scenario: Resultado técnico retirado
- **WHEN** o `config.toml` traz `[dados] consulta_terminologica`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia `[dados] validacao`

#### Scenario: Seção retirada
- **WHEN** o `config.toml` traz a seção `[planilha]`
- **THEN** qualquer subcomando que lê a configuração termina com CONFIGURACAO, e a mensagem
  nomeia `[dados] validacao`

#### Scenario: Caminho alterado
- **WHEN** o pesquisador muda `[dados] validacao`
- **THEN** `termos validar --gravar` grava no caminho novo, e o caminho antigo não é lido

### Requirement: Nomes antigos recusados
Os nomes antigos de comando renomeados pela change `namespace-de-comandos-e-skills` e os
nomes `procedimentos iniciar`, `procedimentos gerar`, `sondagens registrar` e
`busca registrar`, retirados quando os passos da busca passaram ao grupo `busca`, e o grupo
`aderencia` (`aderencia ensaiar`, `aderencia medir`, `aderencia diagnosticar`), dividido em
`cobertura ensaiar`, `recuperacao medir` e `recuperacao diagnosticar` quando a aderência passou
a se chamar recuperação das sementes, MUST NOT ser aceitos: cada um MUST terminar com o código USO, sem executar operação e sem gravar. A
recusa MUST NOT encaminhar ao comando novo nem aceitar alias: nenhuma tabela de
correspondência entre o nome antigo e o novo é mantida. A chave antiga
`[documentos] ficha` do `config.toml` MUST reprovar com o código CONFIGURACAO, e a mensagem
MUST nomear `[documentos] procedimento`. A chave retirada `[saidas] aderencia` MUST reprovar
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
  nomeia a chave antiga e `[documentos] procedimento`

#### Scenario: Planilha retirada
- **WHEN** se executa `python3 -m rsl aderencia planilhar`
- **THEN** a saída tem o código USO, e nenhum arquivo é gravado

#### Scenario: Chave da planilha na configuração
- **WHEN** o `config.toml` traz `[saidas] aderencia`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  que a planilha de aderência foi retirada

#### Scenario: Geração pelo nome antigo
- **WHEN** se executa `python3 -m rsl procedimentos gerar wos --gravar`
- **THEN** a saída tem o código USO, e `buscas/wos/procedimento.md` não muda

#### Scenario: Registro de execução pelo nome antigo
- **WHEN** se executa `python3 -m rsl busca registrar wos EB4 exportacao.ris --retorno 98`
- **THEN** a saída tem o código USO, nada é importado no Zotero e o registro das execuções
  não muda

#### Scenario: Recusa desligada
- **WHEN** o autoteste reintroduz o grupo `sondagens` no parser
- **THEN** o caso de nome antigo recusado falha

### Requirement: Pasta de análise na configuração
`[analise] pasta` SHALL apontar a pasta versionada do juízo do pesquisador sobre os
resultados, e `[analise] sensibilidade` o nome do arquivo de sensibilidade por base, dentro
dela. A configuração MUST reprovar com CONFIGURACAO quando `[analise] pasta` fica dentro de
`[dados] temporarios` ou é ignorada pelo `.gitignore` da raiz.

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** `[analise] sensibilidade` da Scopus resolve `analise/sensibilidade_scopus.toml`

#### Scenario: Juízo nos temporários
- **WHEN** `[analise] pasta = "tmp/analise"` e `[dados] temporarios = "tmp"`
- **THEN** a configuração reprova com CONFIGURACAO, nomeando `[analise] pasta` e dizendo que
  o juízo do pesquisador é versionado

### Requirement: Chaves retiradas pela reorganização dos arquivos
As chaves `[saidas] sensibilidade` e `[dados] evidencia` MUST reprovar com CONFIGURACAO. A
mensagem da primeira MUST nomear `[analise] sensibilidade`; a da segunda MUST dizer que a
resposta bruta da consulta aos termos não é versionada e que a sondagem não tem arquivo de
evidência versionado.

#### Scenario: Sensibilidade na seção antiga
- **WHEN** o `config.toml` traz `[saidas] sensibilidade`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem nomeia
  `[analise] sensibilidade`

#### Scenario: Pasta de evidência
- **WHEN** o `config.toml` traz `[dados] evidencia`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  onde fica cada evidência

### Requirement: Pasta dos registros fechada
`dados conferir` MUST reprovar todo arquivo ou pasta sob `[dados] pasta` que não seja o
caminho de uma chave de `[dados]` nem um dos arquivos de `[dados] reservados`. A reprovação
SHALL nomear o caminho. Nenhum subcomando SHALL gravar sob `[dados] pasta` arquivo que não
seja o de uma dessas chaves.

#### Scenario: Leitura de apoio em data/
- **WHEN** existe `data/leitura_sensibilidade_wos.md`
- **THEN** `dados conferir` reprova, nomeando o arquivo

#### Scenario: Transcrição de sondagem em data/
- **WHEN** existe `data/evidencia/sondagens/eric/SD1_2026-11-26T1201.md`
- **THEN** `dados conferir` reprova, nomeando o caminho

#### Scenario: Arquivos reservados
- **WHEN** `data/` contém só `historico.md`, `pendencias.json` e os arquivos das chaves de
  `[dados]`
- **THEN** essa dimensão não reprova

#### Scenario: Conferência desligada
- **WHEN** a reprovação de arquivo fora das chaves é desligada no autoteste
- **THEN** o caso da leitura de apoio em `data/` falha

### Requirement: Documentos do projeto localizados pela configuração
O protocolo SHALL ser localizado pela chave `protocolo` da raiz do `config.toml`; o plano,
as informações gerais e o guia de procedimentos, pelas chaves `[documentos] plano`,
`informacoes_gerais` e `guia`, com caminho relativo à raiz. Nenhum subcomando SHALL localizar esses
documentos por caminho fixo no código. No projeto, eles são `docs/plano.md`,
`docs/informacoes_gerais.md`, `docs/protocolo_busca.md` e `docs/procedimentos.md`.

#### Scenario: Guia localizado pela chave
- **WHEN** `[documentos] guia` aponta outro arquivo, numa cópia, e se executa `catalogo gerar`
- **THEN** o catálogo é derivado desse arquivo

#### Scenario: Nomes do projeto
- **WHEN** a configuração é a do projeto
- **THEN** o protocolo lido é `docs/protocolo_busca.md`

### Requirement: Arquivo de avaliação localizado pela configuração
O arquivo de avaliação SHALL ser localizado pela chave `[documentos] avaliacao` do
`config.toml`, com caminho relativo à raiz; no projeto, `docs/avaliacao.toml`. Nenhum
subcomando SHALL localizá-lo por caminho fixo no código.

#### Scenario: Avaliação apontada noutra cópia
- **WHEN** `[documentos] avaliacao` aponta outro arquivo, numa cópia, e se executa
  `projeto avaliar`
- **THEN** a rubrica e o grafo são lidos desse arquivo

### Requirement: Chave de documento com arquivo ausente reprova
`documentos conferir` MUST reprovar toda chave de `[documentos]` que aponte arquivo ou pasta
ausente, nomeando a chave e o caminho. O autoteste SHALL provar a reprovação numa cópia, e o
caso MUST falhar com a conferência desligada.

#### Scenario: Plano renomeado sem atualizar a chave
- **WHEN** `[documentos] plano` aponta `docs/01_plano.md` e o arquivo não existe
- **THEN** `documentos conferir` reprova, nomeando `[documentos] plano` e o caminho

#### Scenario: Conferência desligada
- **WHEN** a reprovação de documento ausente é desligada no autoteste
- **THEN** o caso do plano ausente falha

### Requirement: Chave de flexões fora de documentos
A chave `[documentos] flexoes` MUST reprovar a configuração com CONFIGURACAO, e a mensagem
SHALL dizer que o arquivo de exceções é localizado por `[dados] flexoes`.

#### Scenario: Configuração antiga
- **WHEN** o `config.toml` traz `[documentos] flexoes`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[dados] flexoes`

### Requirement: Chaves retiradas pela pasta por base
As chaves `[documentos] procedimento`, `[documentos] procedimento_fonte` e
`[dados] sondagens` MUST reprovar a configuração com CONFIGURACAO. A mensagem das duas
primeiras MUST nomear `[documentos] buscas`; a da terceira MUST dizer que o resultado de
sondagem fica no `sondagens.toml` da pasta da base.

#### Scenario: Fonte na chave antiga
- **WHEN** o `config.toml` traz `[documentos] procedimento_fonte`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem
  nomeia a chave antiga e `[documentos] buscas`

#### Scenario: Arquivo de sondagens na configuração
- **WHEN** o `config.toml` traz `[dados] sondagens`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, e a mensagem diz
  onde fica o resultado de sondagem

#### Scenario: Recusa desligada
- **WHEN** a recusa de `[dados] sondagens` é desligada no autoteste
- **THEN** o caso do arquivo de sondagens na configuração falha

### Requirement: Saída do relatório de indicadores na configuração
`[saidas] indicadores` SHALL nomear o arquivo do relatório de indicadores, gravado na pasta de
`[saidas]`, fora do controle de versão. A chave ausente MUST terminar com CONFIGURACAO,
nomeando-a. No projeto, o arquivo é `tmp/indicadores_busca.md`.

#### Scenario: Configuração do projeto
- **WHEN** a configuração do projeto é lida
- **THEN** o relatório de indicadores resolve `tmp/indicadores_busca.md`

#### Scenario: Chave ausente
- **WHEN** o `config.toml` não traz `[saidas] indicadores`
- **THEN** `busca indicadores` sai com CONFIGURACAO, nomeando a chave

### Requirement: Declaração de execução sem filtro
`busca importar` SHALL aceitar `--sem-filtro`, que declara a execução sem filtro aplicado e
grava `filtros` vazio. A opção MUST ser exclusiva de `--filtro`: com os dois, o subcomando sai
com USO e nada é registrado. `--lote` MUST NOT aceitar `--sem-filtro` como opção da linha de
comando; o manifesto declara `sem_filtro = true` na entrada.

#### Scenario: Ajuda do registro da execução sem filtro
- **WHEN** se executa `python3 -m rsl busca importar -h`
- **THEN** a ajuda mostra `--sem-filtro`, dizendo que declara a execução sem filtro e grava
  `filtros` vazio

### Requirement: Ajuda do ensaio seco com cobertura lexical
A ajuda de `cobertura ensaiar` SHALL nomear o comando como cobertura lexical em dry run, sobre
a cópia do Zotero, e as composições que ele relata (facetas âncora, executada e sonda), e SHALL
dizer que o dry run é distinto da recuperação das sementes de `recuperacao medir`, a única que
se compara ao limiar, e que o comando não grava arquivo.

#### Scenario: Ajuda do ensaio
- **WHEN** se executa `python3 -m rsl cobertura ensaiar -h`
- **THEN** a ajuda traz a marca "dry run" e a distinção para a recuperação das sementes de
  `recuperacao medir`

#### Scenario: Ensaio seco com cobertura lexical
- **WHEN** se executa `python3 -m rsl cobertura ensaiar`
- **THEN** o bloco de cobertura lexical (dry run) é impresso e nenhum arquivo é gravado
