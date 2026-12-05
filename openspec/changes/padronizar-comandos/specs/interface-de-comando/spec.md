# Spec Delta

## MODIFIED Requirements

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
- `termos validar`, `termos buscar` e `termos sugerir`;
- `versoes validar <faceta> <idioma> <termo>...`;
- `strings gerar`;
- `catalogo gerar`;
- `cobertura ensaiar`, `recuperacao medir`, `recuperacao diagnosticar <base>`,
  `fidelidade medir`, `sensibilidade medir`, `sensibilidade simular` e
  `indicadores gerar [<base>]`;
- `sementes sincronizar`;
- `busca iniciar <base>`, `busca sondar <base> [<SDn>]` e `busca gerar [<base>]`;
- `execucoes importar` e `execucoes obter`;
- `registros deduplicar`, `registros complementar` e `registros derivar`;
- `expressoes derivar`;
- `triagem derivar`.

Os nomes antigos de comando definidos nas changes `namespace-de-comandos-e-skills` e
`padronizar-comandos` MUST NOT ser aceitos, conforme o requisito “Nomes antigos recusados”.
Os scripts `src/protocolo.py`, `src/derivar_expressoes.py`, `src/validar_termos.py` e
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
- **THEN** a ajuda lista apenas os subcomandos canônicos, inclusive `busca`, `projeto mostrar` e `projeto avaliar`, e a saída tem o código USO

#### Scenario: Ajuda do subcomando de geração
- **WHEN** se executa `python3 -m rsl strings gerar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado

#### Scenario: Ajuda da geração dos procedimentos
- **WHEN** se executa `python3 -m rsl busca gerar -h`
- **THEN** a ajuda mostra a base opcional e a opção `--gravar`. Diz também que, sem a
  base, o comando age sobre todas as bases, que, sem `--gravar`, nada é gravado, e que o
  procedimento é saída e se edita pela fonte

#### Scenario: Ajuda do início da fonte
- **WHEN** se executa `python3 -m rsl busca iniciar -h`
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
- **WHEN** se executa `python3 -m rsl projeto mostrar -h`
- **THEN** a ajuda mostra `--mapa`, `--etapas`, `--fluxo` e `--json`, e diz que o comando não
  grava arquivo e não acessa rede

#### Scenario: Panorama canônico
- **WHEN** se executa `python3 -m rsl projeto mostrar`
- **THEN** a saída traz a etapa, os artefatos, as execuções, as métricas, as pendências e o
  próximo passo, sem exigir outra conferência

#### Scenario: Impacto canônico
- **WHEN** se executa `python3 -m rsl dependencias mostrar CT3`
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
  nada é gravado e nenhuma requisição é feita, que o `--gravar` aplica ao quadro a
  substituição pelo termo adotado e a mudança de linha e regenera as STRs, e declara que a
  mudança de `Caminho` e o acréscimo de instrumento não reabrem termo

#### Scenario: Ajuda do controle terminológico
- **WHEN** se executa `python3 -m rsl termos -h`
- **THEN** a ajuda lista `validar`, `buscar` e `sugerir`

#### Scenario: Ajuda da atualização
- **WHEN** se executa `python3 -m rsl dependencias atualizar -h`
- **THEN** a ajuda mostra a opção `--gravar` e diz que, sem ela, nada é gravado, e que só as
  ações `regenerar` com comando declarado são executadas

### Requirement: Correspondência com os nomes das specs
As specs que citam as operações pelos nomes antigos SHALL ser lidas por esta
correspondência:

| Nome antigo | Subcomando |
| --- | --- |
| `--conferir` | `documentos validar` |
| `--conferir-dados` | `dados validar` |
| `--autoteste` | `autoteste executar` |
| `--mostrar` | `configuracao mostrar` |
| `--pendencias` | `pendencias mostrar` |
| `gen_semente.py` | `cobertura ensaiar` |
| `--validar` | `termos validar` |
| `--registrar` | `execucoes importar` |
| `--derivar` | `expressoes derivar` |
| `--aderencia` | `recuperacao medir` |
| `--fidelidade` | `fidelidade medir` |
| `--sensibilidade` | `sensibilidade medir` |

O comportamento exigido por essas specs MUST NOT mudar com a troca de nome. `--sincronizar`
não tem sucessor: requisito que o cite fica sem efeito. `--sonda`, `--exportar` e
`--importar` também não têm sucessor, porque `termos validar` os absorveu: requisito que os
cite fica sem efeito. Requisito que exija de
`gen_semente.py` a gravação da planilha de aderência também fica sem efeito, porque a
planilha foi retirada.

#### Scenario: Requisito antigo
- **WHEN** uma spec exige que `--conferir` reprove um defeito
- **THEN** `python3 -m rsl documentos validar` reprova esse defeito

#### Scenario: Requisito da sonda antiga
- **WHEN** uma spec exige que `--sonda` mostre um endereço
- **THEN** o requisito fica sem efeito, e a verificação do endereço é a pré-checagem de
  `termos validar --gravar`

### Requirement: Autoteste único
`python3 -m rsl autoteste executar` SHALL executar, numa só chamada, todos os autotestes do
projeto, inclusive a prova da composição da derivação, e informar a contagem de cada grupo.

#### Scenario: Composição incluída
- **WHEN** se executa `python3 -m rsl autoteste executar`
- **THEN** o resumo traz os casos da prova da composição ao lado dos demais grupos

### Requirement: Convenção de nomes
Os subcomandos SHALL ser `<componente> <ação> [<alvo>...]`, com a ação no infinitivo, em
português e sem acento, e o componente um substantivo do domínio (`documentos`, `dados`,
`gramatica`, `projeto`, `pendencias`, `dependencias`, `autoteste`, `configuracao`, `termos`,
`versoes`, `strings`, `catalogo`, `cobertura`, `recuperacao`, `fidelidade`, `sensibilidade`,
`indicadores`, `sementes`, `busca`, `execucoes`, `registros`, `expressoes`, `triagem`). Não há
exceção: todo subcomando tem componente e ação. Os arquivos que os subcomandos gravam SHALL
seguir estas regras:

- `snake_case`, em português e sem acento;
- o nome é o substantivo do conteúdo;
- quando há um arquivo por chave (expressão, base), o sufixo é a chave em minúsculas, e
  com duas chaves, a base antes da expressão (`fidelidade_wos_eb2.csv`,
  `sensibilidade_wos.toml`).

O nome de cada arquivo de entrada e de saída SHALL vir do `config.toml`: o das saídas
regeneráveis, de `[saidas]`; o do juízo do pesquisador sobre os resultados, de `[analise]`.

#### Scenario: Saída por expressão
- **WHEN** `fidelidade medir wos EB2` confere a EB2 na WoS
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
- **WHEN** `sensibilidade medir wos` grava a amostra da WoS
- **THEN** o arquivo se chama `sensibilidade_wos.toml` e o nome vem de `[analise]
  sensibilidade`

#### Scenario: Saídas da sensibilidade
- **WHEN** `sensibilidade medir wos` roda
- **THEN** a visão de leitura se chama `leitura_sensibilidade_wos.md` e a perda
  `perda_wos.csv`, com os nomes de `[saidas] leitura_sensibilidade` e `[saidas] perda`

### Requirement: Nomes antigos recusados
Os nomes antigos de comando renomeados pelas changes `namespace-de-comandos-e-skills` e
`padronizar-comandos`, os nomes `procedimentos iniciar`, `procedimentos gerar`,
`sondagens registrar` e `busca registrar`, retirados quando os passos da busca passaram ao
grupo `busca`, e o grupo `aderencia` (`aderencia ensaiar`, `aderencia medir`,
`aderencia diagnosticar`), dividido em `cobertura ensaiar`, `recuperacao medir` e
`recuperacao diagnosticar` quando a aderência passou a se chamar recuperação das sementes,
MUST NOT ser aceitos: cada um MUST terminar com o código USO, sem executar operação e sem
gravar. A recusa MUST NOT encaminhar ao comando novo nem aceitar alias: nenhuma tabela de
correspondência entre o nome antigo e o novo é mantida. Pela `padronizar-comandos`, são
nomes antigos `documentos conferir`, `documentos gramatica`, `dados conferir`,
`projeto panorama`, `projeto pendencias`, `projeto impacto`, `projeto cascata`,
`projeto atualizar`, `projeto autoteste`, o uso de `termos buscar --sugerir` e de
`termos buscar --versao`, `busca importar`, `busca obter`, `busca deduplicar`,
`busca complementar`, `busca derivar`, `busca indicadores`, `conferencia fidelidade`,
`conferencia sensibilidade` e `conferencia simular`. A chave antiga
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
| `gerar` | produz saída derivada; sem `--gravar`, mostra a diferença e reprova a saída gravada divergente |
| `derivar` | calcula conjuntos derivados das execuções, sem nova consulta |
| `iniciar` | cria estrutura a partir do modelo, sem sobrescrever |
| `sondar` | roteiro e registro de sondagem |
| `importar` | traz exportação externa e registra a execução |
| `obter` | recompõe cache a partir da fonte viva |
| `sincronizar` | alinha fonte externa ao arquivo do projeto e refaz a cópia |
| `buscar` | consulta fonte externa e grava o registro |
| `sugerir` | propõe candidatos |
| `deduplicar` | planeja e, com `--gravar`, executa a deduplicação |
| `complementar` | preenche campo vazio de registro a partir de fonte externa; sem `--gravar`, mostra o plano |
| `atualizar` | executa em ordem a regeneração do defasado |
| `executar` | roda bateria de provas |

Verbo novo exige incluí-lo nesta lista e no parser. `conferir` não está na lista e sai do
vocabulário; `registrar` não entra.

#### Scenario: Ação fora da lista reprovada
- **WHEN** a conferência de construção percorre um parser com a ação `conferir`
- **THEN** a conferência reprova, porque `conferir` não está na lista fechada

### Requirement: Garantia por construção
Uma conferência SHALL percorrer o parser e reprovar componente sem ação, ação fora da lista
fechada de ações e metavar fora da lista fechada de placeholders. A lista fechada de
placeholders SHALL ser `BASE`, `SDn`, `FACETA`, `FCTn`, `IDIOMA`, `TERMO`, `ARQUIVO`,
`MANIFESTO`, `RETORNO`, `COMPONENTE`, `ID` e `EXPRESSAO`; `SIGLA` sai e `BASE` designa só
base de busca. Placeholder novo exige incluí-lo nesta lista e no parser. O autoteste SHALL
injetar um verbo e um placeholder fora das listas e exigir a reprovação; com a conferência
desligada, o caso SHALL falhar.

#### Scenario: Componente sem ação
- **WHEN** a conferência de construção encontra um componente sem ação
- **THEN** reprova, nomeando o componente

#### Scenario: Placeholder fora da lista
- **WHEN** a conferência de construção encontra um metavar fora da lista fechada
- **THEN** reprova, nomeando o placeholder

#### Scenario: Conferência desligada
- **WHEN** o autoteste desliga a conferência e injeta um verbo fora da lista
- **THEN** o caso de garantia por construção falha
