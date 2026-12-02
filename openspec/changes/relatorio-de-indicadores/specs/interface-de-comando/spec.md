# Spec Delta

## MODIFIED Requirements

### Requirement: Ponto de entrada único
Toda operação SHALL ser executada por `python3 -m rsl <subcomando>`, a partir da raiz do
projeto. Os subcomandos canônicos SHALL ser estes:

- `documentos conferir` e `documentos gramatica`;
- `dados conferir`;
- `projeto autoteste`, `projeto pendencias`, `projeto panorama`, `projeto avaliar`,
  `projeto impacto <componente>` e `projeto cascata`;
- `configuracao mostrar`;
- `termos validar` e `termos buscar`;
- `strings gerar`;
- `catalogo gerar`;
- `aderencia ensaiar`, `aderencia medir` e `aderencia diagnosticar <base>`;
- `sementes sincronizar`;
- `busca iniciar <sigla>`, `busca sondar <sigla> <SDn>`, `busca gerar [<sigla>]`,
  `busca importar`, `busca obter`, `busca deduplicar`, `busca derivar` e
  `busca indicadores [<sigla>]`;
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
existir, porque os passos da busca passaram ao grupo `busca` (“Comandos da busca
renomeados recusados”).

#### Scenario: Ajuda
- **WHEN** se executa `python3 -m rsl` sem subcomando
- **THEN** a ajuda lista apenas os subcomandos canônicos, inclusive `procedimentos`, `sondagens`,
  `busca`, `projeto panorama` e `projeto avaliar`, e a saída tem o código USO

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
- **WHEN** se executa `python3 -m rsl aderencia medir`
- **THEN** a operação mede a aderência ao conjunto-semente

#### Scenario: Ensaio seco sem planilha
- **WHEN** se executa `python3 -m rsl aderencia ensaiar`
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

## ADDED Requirements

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
