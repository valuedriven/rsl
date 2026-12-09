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
| `iniciar` | cria estrutura a partir do modelo, sem sobrescrever |
| `sondar` | roteiro e registro de sondagem |
| `importar` | traz exportação externa e registra a execução |
| `obter` | recompõe cache a partir da fonte viva |
| `versoes` | calcula a versão ativa por par e lista as execuções; com `--gravar`, materializa o estado |
| `expurgar` | planeja e, com `--gravar`, apaga itens e coleções das versões vencidas |
| `sincronizar` | alinha fonte externa ao arquivo do projeto e refaz a cópia |
| `buscar` | consulta fonte externa e grava o registro |
| `sugerir` | propõe candidatos |
| `padronizar` | aplica ao quadro as propostas de padronização com resposta única; sem `--gravar`, mostra o plano |
| `deduplicar` | planeja e, com `--gravar`, executa a deduplicação |
| `complementar` | preenche campo vazio de registro a partir de fonte externa; sem `--gravar`, mostra o plano |
| `atualizar` | executa em ordem a regeneração do defasado |
| `executar` | roda bateria de provas ou executa uma sondagem |

Verbo novo exige incluí-lo nesta lista e no parser. `conferir` não está na lista e sai do
vocabulário; `registrar` não entra.

#### Scenario: Ação fora da lista reprovada
- **WHEN** a conferência de construção percorre um parser com a ação `conferir`
- **THEN** a conferência reprova, porque `conferir` não está na lista fechada

## ADDED Requirements

### Requirement: Versões das execuções
`execucoes versoes [BASE] [EXPRESSAO]` SHALL listar, por par, as execuções ativas, vencidas e
expurgadas, com data e identificador, e as divergências entre o estado gravado e a versão
calculada. Sem `--gravar`, MUST NOT gravar arquivo, MUST NOT escrever no Zotero e SHALL sair com
OK. Com `--gravar`, SHALL gravar `estado`, mover as coleções vencidas para `obsoletas` e devolver
à base a coleção ativa que estiver em `obsoletas`.

#### Scenario: Ajuda das versões
- **WHEN** se executa `python3 -m rsl execucoes versoes -h`
- **THEN** a ajuda mostra `--gravar`, a base e a expressão opcionais, e diz que, sem `--gravar`,
  nada é gravado no registro nem no Zotero

#### Scenario: Plano das versões
- **WHEN** se executa `execucoes versoes` com execuções ativas e vencidas no registro
- **THEN** a saída lista cada par com as ativas, as vencidas e as expurgadas, e não grava nada

#### Scenario: Gravação das versões
- **WHEN** se executa `execucoes versoes --gravar`
- **THEN** o `estado` de cada execução coincide com a versão calculada, e as coleções vencidas
  estão em `obsoletas`

#### Scenario: Filtro por base e expressão
- **WHEN** se executa `execucoes versoes wos EB4`
- **THEN** a saída trata só do par formado pela base `wos` e pela expressão `EB4`

#### Scenario: Versão impossível de gravar
- **WHEN** um par não tem versão ativa porque a execução mais recente tem status inválido
- **THEN** `execucoes versoes --gravar` sai com REPROVADO e nomeia a execução

#### Scenario: Base inexistente
- **WHEN** se executa `execucoes versoes base-inexistente`
- **THEN** a saída tem o código DADOS e nomeia a base

### Requirement: Expurgo das versões
`execucoes expurgar [BASE] [EXPRESSAO] [--gravar]` SHALL operar só sobre execuções `vencido` do
escopo; sem `--gravar`, só relata o plano, e com `--gravar`, apaga os itens e as coleções. Base
ou expressão inexistente MUST sair com DADOS; erro da fonte MUST sair com FONTE_EXTERNA, sem
nova tentativa.

#### Scenario: Ajuda do expurgo
- **WHEN** se executa `python3 -m rsl execucoes expurgar -h`
- **THEN** a ajuda mostra `--gravar`, a base e a expressão opcionais, e diz que, sem `--gravar`,
  nada é apagado

#### Scenario: Plano do expurgo
- **WHEN** se executa `execucoes expurgar` sem `--gravar`
- **THEN** a saída lista as coleções vencidas e os itens a apagar e a manter, e nada é apagado

#### Scenario: Base inexistente no expurgo
- **WHEN** se executa `execucoes expurgar base-inexistente`
- **THEN** a saída tem o código DADOS e nomeia a base
