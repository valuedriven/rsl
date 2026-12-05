## MODIFIED Requirements

### Requirement: Códigos de saída semânticos
Todo subcomando SHALL terminar com um destes códigos, e com nenhum outro:

| Código | Nome | Quando |
| --- | --- | --- |
| 0 | OK | a operação terminou e nada reprovou |
| 1 | REPROVADO | uma conferência ou uma condição de aceite reprovou o conteúdo: problema de coerência, `execucoes importar` recusado, fidelidade acima do limiar, autoteste com caso que falhou |
| 2 | USO | argumento ou subcomando inválido |
| 3 | CONFIGURACAO | `config.toml` ausente, inválido ou incompleto, ou `[documentos.protocolo] busca` que aponta arquivo inexistente |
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
- **WHEN** `data/consulta_bases.json` não existe e se executa `expressoes derivar`
- **THEN** a saída tem o código DADOS, e a mensagem nomeia o arquivo

#### Scenario: Autoteste parcial
- **WHEN** o autoteste não tem falha e tem casos não executados
- **THEN** a saída tem o código PARCIAL, e não OK

### Requirement: Documentos do projeto localizados pela configuração
O protocolo de busca SHALL ser localizado pela chave `[documentos.protocolo] busca` do
`config.toml`, e o protocolo de análise, por `[documentos.protocolo] analise`; o plano, as
informações gerais e o guia de procedimentos, pelas chaves `[documentos] plano`,
`informacoes_gerais` e `guia`, todos com caminho relativo à raiz. Nenhum subcomando SHALL
localizar esses documentos por caminho fixo no código. No projeto, eles são
`docs/protocolo_busca.md`, `docs/protocolo_analise.md`, `docs/plano.md`,
`docs/informacoes_gerais.md` e `docs/procedimentos.md`.

#### Scenario: Guia localizado pela chave
- **WHEN** `[documentos] guia` aponta outro arquivo, numa cópia, e se executa `catalogo gerar`
- **THEN** o catálogo é derivado desse arquivo

#### Scenario: Nomes do projeto
- **WHEN** a configuração é a do projeto
- **THEN** o protocolo lido é `docs/protocolo_busca.md`

#### Scenario: Protocolo de busca apontado noutra cópia
- **WHEN** `[documentos.protocolo] busca` aponta outro arquivo de protocolo, numa cópia
- **THEN** todos os subcomandos leem esse arquivo, e `configuracao mostrar` exibe o caminho e
  a chave `[documentos.protocolo] busca`

### Requirement: Chave de documento com arquivo ausente reprova
Toda chave de `[documentos]`, incluindo as de `[documentos.protocolo]`, que aponte arquivo ou
pasta ausente MUST ser recusada, nomeando a chave e o caminho: `[documentos.protocolo] busca`
na carga da configuração, com CONFIGURACAO, porque todo subcomando depende do protocolo de
busca; as demais em `documentos validar`, com REPROVADO. Nenhuma chave de documento SHALL
ficar fora das duas conferências. O autoteste SHALL provar a recusa de cada chave numa
cópia, e o caso MUST falhar com a conferência desligada.

#### Scenario: Plano renomeado sem atualizar a chave
- **WHEN** `[documentos] plano` aponta `docs/01_plano.md` e o arquivo não existe
- **THEN** `documentos validar` reprova, nomeando `[documentos] plano` e o caminho

#### Scenario: Protocolo de análise ausente
- **WHEN** `[documentos.protocolo] analise` aponta arquivo que não existe
- **THEN** `documentos validar` reprova, nomeando `[documentos.protocolo] analise` e o caminho

#### Scenario: Protocolo de busca ausente
- **WHEN** `[documentos.protocolo] busca` aponta arquivo que não existe
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[documentos.protocolo] busca` e o caminho

#### Scenario: Chave nova de documento
- **WHEN** uma chave é acrescentada a `[documentos]` ou a `[documentos.protocolo]` no esquema
  da configuração, numa cópia, apontando arquivo ausente
- **THEN** a recusa ocorre sem que a conferência precise ser alterada

#### Scenario: Conferência desligada
- **WHEN** a reprovação de documento ausente é desligada no autoteste
- **THEN** o caso do plano ausente falha

## ADDED Requirements

### Requirement: Chaves antigas dos protocolos retiradas
A chave `protocolo` na raiz do `config.toml` e a chave `[documentos] protocolo_analise` MUST
reprovar a configuração com CONFIGURACAO. A mensagem SHALL nomear a chave nova:
`[documentos.protocolo] busca` e `[documentos.protocolo] analise`, respectivamente.

#### Scenario: Protocolo de busca na raiz
- **WHEN** o `config.toml` traz a chave `protocolo` na raiz
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[documentos.protocolo] busca`

#### Scenario: Protocolo de análise com o nome antigo
- **WHEN** o `config.toml` traz `[documentos] protocolo_analise`
- **THEN** qualquer subcomando que lê a configuração sai com CONFIGURACAO, nomeando
  `[documentos.protocolo] analise`
