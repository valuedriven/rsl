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
- `termos validar`, `termos padronizar`, `termos buscar` e `termos sugerir`;
- `versoes validar <faceta> <idioma> <termo>...`;
- `strings gerar`;
- `catalogo gerar`;
- `cobertura ensaiar`, `recuperacao medir`, `recuperacao diagnosticar <base>`,
  `fidelidade medir`, `sensibilidade medir`, `sensibilidade diagnosticar <base>`,
  `sensibilidade simular <base>` e `indicadores gerar [<base>]`;
- `sementes sincronizar`;
- `base iniciar <base>`, `sondagem executar <base> [<SDn>]` e `base gerar [<base>]`;
- `execucoes importar` e `execucoes obter`;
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

## ADDED Requirements

### Requirement: Nomes retirados pela refatoração terminológica
Os comandos `busca iniciar`, `busca gerar` e `triagem derivar` MUST terminar com o código
USO, sem executar operação e sem gravar, e MUST NOT encaminhar a `base iniciar`,
`base gerar` ou `filtragem derivar` nem aceitar alias. O autoteste SHALL provar a recusa,
com contraprova de que o canônico é aceito, e SHALL falhar quando o nome antigo é
reintroduzido numa cópia do parser.

#### Scenario: Geração pelo grupo antigo
- **WHEN** se executa `python3 -m rsl busca gerar wos --gravar`
- **THEN** a saída tem o código USO, `buscas/wos/procedimento.md` não muda, e `base gerar wos`
  é aceito pelo parser

#### Scenario: Ordem da filtragem pelo nome antigo
- **WHEN** se executa `python3 -m rsl triagem derivar`
- **THEN** a saída tem o código USO, nenhum arquivo é gravado, e `filtragem derivar` é aceito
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
- **WHEN** se executa `python3 -m rsl configuracao mostrar`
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
