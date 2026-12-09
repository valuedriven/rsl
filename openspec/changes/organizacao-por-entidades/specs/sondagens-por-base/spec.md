## MODIFIED Requirements

### Requirement: Registro recusado sem lastro
`sondagem executar` MUST recusar a gravação, sem gravar, quando:
- a sigla não é base do protocolo, com o código USO;
- o roteiro não declara a sondagem, com PROTOCOLO_ILEGIVEL;
- o número de `--retorno` difere do número de consultas declaradas, com USO;
- a leitura não existe, com USO;
- falta `--data-hora`, com USO;
- `--mensagem` ou `--submetido` nomeia consulta que não existe, com USO;
- o arquivo de `--exportacao` não existe, com DADOS;
- o arquivo de `--exportacao` fica fora de `[temporarios] pasta`, com USO;
- se passa a opção retirada `--evidencia`, com USO;
- o bloco de resultados está fora da forma, ou algum resultado tem selo divergente, com
  DADOS.

#### Scenario: Sem evidência
- **WHEN** se executa `sondagem executar eric SD3 --retorno 0 --retorno 214 --leitura 2
  --data-hora 2026-11-12T15:40 --evidencia data/evidencia/sondagens/eric_sd3.md`
- **THEN** nada é gravado, e a saída tem o código USO e diz que o resultado registrado é a
  evidência da sondagem e que a exportação, se houver, vai em `--exportacao`

#### Scenario: Exportação em data/
- **WHEN** se executa `sondagem executar wos SD8 ... --exportacao data/SD8.ris`
- **THEN** nada é gravado, e a saída tem o código USO e diz que a exportação fica em
  `[temporarios] pasta`

#### Scenario: Mensagem de consulta inexistente
- **WHEN** a SD3 da ERIC declara duas consultas e se passa `--mensagem 3 "..."`
- **THEN** nada é gravado, e a saída tem o código USO, nomeando a consulta 3

#### Scenario: Bloco adulterado
- **WHEN** um resultado da WoS foi editado à mão e se registra a SD9 da WoS
- **THEN** nada é gravado, e a saída tem o código DADOS, nomeando o resultado de selo
  divergente

### Requirement: Autoteste prova o roteiro e o registro
O autoteste SHALL provar, numa cópia, cada validação, recusa e conferência desta
capacidade, e cada caso MUST falhar com a validação ou a recusa correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `autoteste executar`
- **THEN** há caso para elemento sem sondagem nem situação, `nao_verificado` sem
  `sem_sondagem`, leitura inconclusiva ausente, ciclo em `depende_de`, ordem do roteiro,
  gravação de `sondagem executar` com o roteiro preservado byte a byte, bloco criado,
  registro sem arquivo de evidência, mensagem da interface, recusa com `--evidencia`, com
  número de retornos errado, com mensagem de consulta inexistente, com exportação fora dos
  temporários e com bloco adulterado, hash e contagens calculados da exportação, substituição
  da sondagem refeita, e, em `dados validar`, resultado com sondagem inexistente, com `id`
  repetido ou fora da forma, com a mesma sondagem repetida, com leitura não inteira ou não
  declarada, com o campo `evidencia`, com selo divergente, com resultado fora do bloco, com
  exportação de SHA-256 divergente, e citação de sondagem válida, inexistente, de outra base
  e existente só no registro das execuções. Os casos de sondagem rodam sem o registro das
  execuções. Há caso também para consulta por referência igual ao bloco da seção 4,
  `mais_longa`, `sem_proximidade`, `metade`, cada referência inválida, consulta em prosa,
  consulta por referência que acompanha as strings alteradas, e texto resolvido no registro

#### Scenario: Exigência de evidência desligada
- **WHEN** a recusa da opção retirada `--evidencia` é desligada
- **THEN** o caso do registro com `--evidencia` falha

#### Scenario: Recusa da exportação fora dos temporários desligada
- **WHEN** a recusa de `--exportacao` fora de `[temporarios] pasta` é desligada
- **THEN** o caso da exportação em `data/` falha

#### Scenario: Conferência do hash desligada
- **WHEN** a reprovação do SHA-256 divergente é desligada
- **THEN** o caso da exportação alterada falha

#### Scenario: Conferência de consulta literal desligada
- **WHEN** a recusa de marca de referência em `texto` é desligada
- **THEN** o caso da consulta em prosa falha

#### Scenario: Reprovação do resultado não incorporado desligada
- **WHEN** o cálculo da situação a partir do resultado é desligado
- **THEN** o caso do resultado ainda não levado à fonte falha, porque o elemento volta a
  mostrar `nao_verificado`

#### Scenario: Preservação do roteiro desligada
- **WHEN** a gravação passa a reescrever o arquivo inteiro em vez de só o bloco
- **THEN** o caso do roteiro preservado byte a byte falha

### Requirement: Resultado de sondagem em arquivo próprio
O resultado registrado de sondagem SHALL ficar só no bloco de resultados do `sondagens.toml`
da base, com no máximo um resultado por sondagem. Nenhum outro arquivo do projeto SHALL
guardar resultado de sondagem.

#### Scenario: Arquivo de sondagens ausente
- **WHEN** nenhum `sondagens.toml` tem bloco de resultados e se executa `dados validar` ou
  `base gerar`
- **THEN** nenhuma base reprova por isso, e o roteiro sai sem resultado registrado

#### Scenario: Resultado repetido da mesma sondagem
- **WHEN** o bloco da Scopus tem dois resultados de SD1
- **THEN** `dados validar` reprova a Scopus, nomeando a sondagem repetida

#### Scenario: Arquivo antigo de sondagens
- **WHEN** existe `sondagens.json` em `[execucao] pasta`, fora da pasta de uma base
- **THEN** `dados validar` reprova, nomeando o arquivo, porque o resultado de sondagem fica
  no `sondagens.toml` da pasta da base (`[execucao] buscas`)

### Requirement: Conferência das sondagens isolada do registro das execuções
A conferência dos resultados de sondagem, das citações de sondagem e da exportação das
sondagens SHALL ler só o `sondagens.toml` e o `adaptador.toml` da base e a exportação em
`[temporarios] pasta`. O resultado dela MUST NOT mudar com a presença, a ausência ou a
validade do registro das execuções (`[execucao] registro`), e o problema desse registro MUST NOT
ser atribuído às sondagens. O `id` de cada resultado SHALL ter a forma de resultado de
sondagem que a gramática declara; fora dela, reprova só aquela base.

#### Scenario: Registro das execuções ausente
- **WHEN** o arquivo de `[execucao] registro` não existe e os resultados de sondagem estão em forma
- **THEN** `dados validar` não relata problema de sondagem; o único problema é a falta do
  registro das execuções

#### Scenario: Id fora da forma
- **WHEN** um resultado da WoS tem `id = "EX9"`
- **THEN** `dados validar` reprova a WoS, nomeando o resultado e a forma exigida

### Requirement: Exportação de sondagem identificada por hash
A exportação usada numa sondagem SHALL ficar em `[temporarios] pasta`, fora do controle de
versão. O resultado registrado SHALL guardar, em `exportacao`, o nome do arquivo, o SHA-256 e
as contagens calculadas pelo comando: registros, com título, com resumo, com palavras-chave e
com DOI. `dados validar` MUST reprovar a base quando o arquivo existe e o SHA-256 difere; a
ausência do arquivo não reprova.

#### Scenario: Exportação registrada
- **WHEN** se registra a SD8 da WoS com `--exportacao tmp/sondagens/wos/SD8_2026-11-25T1912.ris`
- **THEN** o resultado traz o nome do arquivo, o SHA-256 e as contagens calculadas dele, e o
  arquivo não entra no controle de versão

#### Scenario: Arquivo ausente num clone
- **WHEN** o resultado de SD8 traz `exportacao` e o arquivo não existe em `[temporarios] pasta`
- **THEN** `dados validar` não reprova por isso

#### Scenario: Arquivo alterado
- **WHEN** o arquivo nomeado em `exportacao` existe e o SHA-256 dele difere do registrado
- **THEN** `dados validar` reprova a WoS, nomeando o resultado e o arquivo
