## ADDED Requirements

### Requirement: Evidência embutida na linha vigente
A resposta bruta da consulta vigente SHALL ser o campo `evidencia` da linha da chave no
resultado técnico, e nenhum arquivo à parte a guarda. O resultado técnico SHALL ter só as
chaves do protocolo, sem histórico de consultas: a reconsulta substitui a resposta, e a linha
que sai leva a evidência junto. Linha com `status_proposto` sem `evidencia` MUST reprovar.

#### Scenario: Reconsulta
- **WHEN** um termo do protocolo é consultado de novo
- **THEN** o campo `evidencia` da linha passa a ter a resposta nova, e a anterior não
  permanece em lugar algum do repositório

#### Scenario: Termo retirado do protocolo
- **WHEN** um termo deixa de constar do protocolo e os registros são reconstruídos
- **THEN** a decisão eventual e a linha técnica dele são removidas, e com a linha sai a
  evidência

#### Scenario: Linha reaberta
- **WHEN** uma linha sem decisão volta a aguardar consulta
- **THEN** a evidência continua na linha até a reconsulta, que a substitui

#### Scenario: Evidência ausente
- **WHEN** uma linha técnica tem `status_proposto` e não tem `evidencia`
- **THEN** `termos exportar`, `termos importar` e `documentos conferir` reprovam, nomeando o
  termo e o instrumento

#### Scenario: Evidência ausente desligada
- **WHEN** a reprovação da linha com `status_proposto` sem `evidencia` é desligada no
  autoteste
- **THEN** o caso da evidência ausente falha

## MODIFIED Requirements

### Requirement: Resultado técnico em JSON
O resultado técnico SHALL ser JSON, com um vetor `linhas` e um objeto por termo, idioma e
instrumento consultado do protocolo. O objeto SHALL carregar os dados da consulta, a
resposta do instrumento e a evidência embutida. Linha nunca consultada MUST NOT ser
gravada: a ausência significa "aguardando consulta". Linha de termo fora do protocolo MUST
NOT permanecer.

#### Scenario: Linha consultada
- **WHEN** um termo é consultado com sucesso
- **THEN** o objeto traz `consultado_em`, `versao_instrumento`, `url_consultada`,
  `status_proposto`, os campos da resposta e `evidencia`, e não traz `arquivo_evidencia`

#### Scenario: Linha nunca consultada
- **WHEN** uma chave do protocolo ainda não foi consultada
- **THEN** ela não consta do resultado técnico, e a ausência é lida como "aguardando
  consulta"

#### Scenario: Consulta interrompida
- **WHEN** a consulta de um termo é interrompida por fonte externa
- **THEN** a linha consta do resultado técnico com a observação técnica e sem
  `status_proposto` nem `evidencia`

#### Scenario: Termo retirado do protocolo
- **WHEN** a reconstrução encontra uma linha técnica cuja chave não está no protocolo
- **THEN** a linha é retirada do resultado técnico

#### Scenario: JSON ilegível
- **WHEN** o resultado técnico não é JSON válido ou não traz o vetor `linhas`
- **THEN** os comandos que o leem terminam com DADOS, nomeando o arquivo

#### Scenario: Chave duplicada no resultado técnico
- **WHEN** dois objetos têm a mesma faceta, idioma, termo e instrumento
- **THEN** a leitura termina com DADOS, nomeando a chave repetida

#### Scenario: Campo de arquivo de evidência
- **WHEN** uma linha do resultado técnico traz `arquivo_evidencia`
- **THEN** a leitura termina com DADOS, nomeando a linha e o campo retirado

### Requirement: Reconciliação sincroniza a partir do protocolo
`termos exportar` e `termos importar` SHALL reconstruir os dois arquivos a partir das chaves
do protocolo, preservando as decisões dessas chaves e removendo a decisão e a linha técnica,
com a evidência embutida nela, de chave fora do protocolo. Não se mantém histórico de termos,
e os dois comandos MUST terminar com OK.

#### Scenario: Exportação com decisão fora do protocolo
- **WHEN** `termos exportar` reconstrói os registros e encontra uma decisão sem chave no
  protocolo
- **THEN** a decisão é removida, a saída informa quantas foram removidas e o comando termina
  com OK

#### Scenario: Importação com decisão fora do protocolo
- **WHEN** `termos importar` encontra uma decisão sem chave no protocolo
- **THEN** a decisão é removida, a saída informa quantas foram removidas e o comando termina
  com OK

#### Scenario: Importação sem decisão fora do protocolo
- **WHEN** todas as decisões correspondem a chaves do protocolo
- **THEN** `termos importar` termina com OK, sem informar remoção

#### Scenario: Linha técnica fora do protocolo
- **WHEN** o resultado técnico traz uma chave que saiu do protocolo
- **THEN** a linha é retirada, e a evidência dela não fica em lugar algum do repositório

## REMOVED Requirements

### Requirement: Evidência vigente versionada e expurgo
**Reason**: a evidência passa a ser campo da linha do resultado técnico ("Evidência embutida
na linha vigente"); a linha e a evidência saem juntas por construção, e o arquivo por
consulta, o nome `<16 hex>` e o expurgo deixam de existir.
**Migration**: a migração copia cada arquivo `<instrumento>/<16 hex>.json` para o campo
`evidencia` da linha que o cita, confere a igualdade do conteúdo e só então remove a pasta.
