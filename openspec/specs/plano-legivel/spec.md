# plano-legivel Specification

## Purpose
TBD - created by archiving change 33-plano-consolidado. Update Purpose after archive.

## Requirements

### Requirement: Plano legível gerado do modelo
`projeto gerar --plano` SHALL montar o plano legível a partir do modelo de `[gestao]
modelo_plano`: o texto fixo do modelo, como está, na ordem do modelo, com cada linha de
marcador `${<chave>}` substituída, sem alteração, pelo texto do arquivo da chave de
`[gestao.plano]`.

#### Scenario: Ordem das seções
- **WHEN** se executa `projeto gerar --plano` sobre o projeto
- **THEN** o documento traz o texto fixo do modelo e o texto de cada arquivo de
  `[gestao.plano]`, na ordem dos marcadores, sem alteração

#### Scenario: Texto fixo do modelo do plano
- **WHEN** o pesquisador muda o título do plano no modelo e executa `projeto gerar --plano
  --gravar`
- **THEN** o arquivo de `[relato] plano` traz o título novo, sem edição de código

### Requirement: Remissões resolvidas no plano legível
No plano gerado, cada citação `` `[gestao.plano] <chave>` `` SHALL ser substituída pelo
primeiro título do arquivo da chave (por exemplo, "2. Escopo"), sem crase, mantido o que a
segue (`§2.1`). As citações de outras chaves MUST ficar como chave. As fontes não mudam.

#### Scenario: Remissão a seção do plano
- **WHEN** `[gestao.plano] introducao` cita `` `[gestao.plano] escopo` `` §2.2 e se executa
  `projeto gerar --plano --gravar`
- **THEN** o arquivo de `[relato] plano` traz "2. Escopo §2.2", e a fonte continua citando a
  chave

#### Scenario: Remissão ao protocolo no plano
- **WHEN** `[gestao.plano] escopo` cita `` `[protocolo] criterios` ``
- **THEN** o plano gerado mantém a chave

### Requirement: Completude do modelo do plano
O modelo do plano SHALL trazer exatamente um marcador por chave de `[gestao.plano]`. Chave sem
marcador, marcador repetido ou desconhecido MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
`[gestao] modelo_plano` e a chave ou o marcador, e nada é gravado.

#### Scenario: Seção do plano sem marcador
- **WHEN** o modelo do plano não traz o marcador `riscos`
- **THEN** `projeto gerar --plano` reprova, nomeando `[gestao] modelo_plano` e `riscos`

#### Scenario: Marcador desconhecido no plano
- **WHEN** o modelo do plano traz `${orcamento}`
- **THEN** `projeto gerar --plano` reprova, nomeando o marcador e as chaves de `[gestao.plano]`

#### Scenario: Completude do plano desligada
- **WHEN** a conferência de chave sem marcador é desligada no autoteste
- **THEN** o caso da seção do plano sem marcador falha

### Requirement: Ensaio e gravação do plano legível
Sem `--gravar`, `projeto gerar --plano` SHALL exibir a diferença para o arquivo de `[relato]
plano` e sair com REPROVADO se ele diferir ou faltar, e com OK se estiver atualizado; com
`--gravar`, SHALL gravá-lo de forma atômica, depois de reler as fontes e o modelo, e recusar a
gravação se um deles mudou durante a execução.

#### Scenario: Plano atualizado
- **WHEN** se executa `projeto gerar --plano` com o gerado atualizado
- **THEN** o subcomando sai com OK, informa que nada mudaria e não grava

#### Scenario: Seção alterada
- **WHEN** o pesquisador altera `[gestao.plano] riscos` e executa `projeto gerar --plano`
- **THEN** o subcomando mostra a diferença no trecho dos riscos, sai com REPROVADO e não grava;
  com `--gravar`, o arquivo de `[relato] plano` passa a trazer o texto novo

#### Scenario: Fonte alterada durante a gravação
- **WHEN** um arquivo de `[gestao.plano]` ou o modelo muda entre a leitura e a gravação
- **THEN** a gravação é recusada e nada é gravado

### Requirement: Plano legível não é fonte
Nenhum subcomando SHALL ler valor do arquivo de `[relato] plano`. A mensagem do defasado MUST
nomear `[relato] plano` e `projeto gerar --plano --gravar`.

#### Scenario: Edição à mão
- **WHEN** o pesquisador corrige um prazo direto no arquivo de `[relato] plano`
- **THEN** `projeto gerar --plano` reprova, nomeando `[relato] plano` e o comando que o
  atualiza

#### Scenario: Conferência desligada
- **WHEN** a reprovação do plano defasado é desligada no autoteste
- **THEN** o caso da edição à mão falha
