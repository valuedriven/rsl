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
  `busca importar`, `busca obter`, `busca deduplicar` e `busca derivar`;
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
| `gen_semente.py` | `aderencia ensaiar` |
| `--validar` | `termos validar` |
| `--registrar` | `busca importar` |
| `--derivar` | `busca derivar` |
| `--aderencia` | `aderencia medir` |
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

### Requirement: Nomes antigos recusados
Os nomes antigos de comando renomeados pela change `namespace-de-comandos-e-skills` e os
nomes `procedimentos iniciar`, `procedimentos gerar`, `sondagens registrar` e
`busca registrar`, retirados quando os passos da busca passaram ao grupo `busca`, MUST NOT
ser aceitos: cada um MUST terminar com o código USO, sem executar operação e sem gravar. A
recusa MUST NOT encaminhar ao comando novo nem aceitar alias: nenhuma tabela de
correspondência entre o nome antigo e o novo é mantida. A chave antiga
`[documentos] ficha` do `config.toml` MUST reprovar com o código CONFIGURACAO, e a mensagem
MUST nomear `[documentos] procedimento`. A chave retirada `[saidas] aderencia` MUST reprovar
com o código CONFIGURACAO, e a mensagem MUST dizer que a planilha de aderência foi retirada.

#### Scenario: Comando antigo
- **WHEN** se executa `python3 -m rsl busca aderencia`
- **THEN** a saída tem o código USO, e nenhuma medição de aderência é executada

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
