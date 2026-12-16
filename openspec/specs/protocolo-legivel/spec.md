# protocolo-legivel Specification

## Purpose
Gerar dos arquivos do protocolo de busca um documento Markdown legível de ponta a ponta, para
leitura, registro e relato, sem que ele seja fonte de nenhum valor.

## Requirements

### Requirement: Protocolo legível gerado dos arquivos
`protocolo gerar` SHALL montar, só a partir dos arquivos de `[protocolo]` `geral`,
`questoes`, `controle_terminologico`, `expressoes`, `criterios`, `revocacao`, `fontes`,
`procedimentos`, `instrumentos` e `analise`, e do modelo de `[gestao] modelo_protocolo`, o
protocolo consolidado legível: o texto fixo do modelo, na ordem do modelo, com cada marcador
substituído pela seção declarada (título e corpo, com tabelas e prosa). O documento MUST NOT
conter caminho configurado nem trazer o conteúdo de `[protocolo] sementes`, `glossario` ou
`termos`.

#### Scenario: Ordem e conteúdo
- **WHEN** se executa `protocolo gerar` sobre o protocolo do projeto
- **THEN** o documento traz o texto fixo do modelo e as seções na ordem dos marcadores, com
  cada tabela dos dez arquivos do protocolo, e nenhum caminho configurado

#### Scenario: Informações gerais e análise no consolidado
- **WHEN** um nível de formalização muda em `[protocolo] analise` e se executa `protocolo
  gerar --gravar`
- **THEN** o arquivo de `[relato] protocolo` traz o nível novo, e só o trecho dele difere

### Requirement: Ensaio e gravação do protocolo legível
Sem `--gravar`, `protocolo gerar` SHALL exibir o que gravaria e se o arquivo de
`[relato] protocolo` está atualizado; com `--gravar`, SHALL gravá-lo de forma atômica.

#### Scenario: Ensaio
- **WHEN** se executa `protocolo gerar` com o gerado atualizado
- **THEN** o subcomando sai com OK, informa que nada mudaria e não grava

#### Scenario: Gravação
- **WHEN** um critério muda em `[protocolo] criterios` e se executa `protocolo gerar --gravar`
- **THEN** o arquivo de `[relato] protocolo` passa a trazer o critério novo, e só o trecho dele
  difere da versão anterior

### Requirement: Protocolo legível não é fonte
Nenhum subcomando SHALL ler valor do arquivo de `[relato] protocolo`. `protocolo validar`
MUST reprovar o gerado que difere da geração a partir dos arquivos correntes, nomeando a chave
e o comando que o atualiza.

#### Scenario: Edição à mão
- **WHEN** o pesquisador corrige um termo direto no arquivo de `[relato] protocolo`
- **THEN** `protocolo validar` reprova, nomeando `[relato] protocolo` e `protocolo gerar
  --gravar`, e a leitura do protocolo não vê a correção

#### Scenario: Conferência desligada
- **WHEN** a reprovação do gerado defasado é desligada no autoteste
- **THEN** o caso da edição à mão falha

### Requirement: Remissões resolvidas no protocolo legível
No documento gerado, cada citação de chave `` `[protocolo] <chave>` `` cujo conteúdo está no
próprio documento SHALL ser substituída pelo título de remissão declarado para a chave, sem
crase, mantido o que a segue (por exemplo, `§Bibliotecas especializadas`). A citação de chave
cujo conteúdo não está no documento (`[protocolo] sementes`, `[guia] fluxo`, `[gestao.plano]
…`) MUST ficar como chave. As fontes não mudam.

#### Scenario: Remissão a seção do documento
- **WHEN** a prosa de `[protocolo] geral` cita `` `[protocolo] criterios` `` e se executa
  `protocolo gerar --gravar`
- **THEN** o arquivo de `[relato] protocolo` traz "Critérios de elegibilidade" no lugar da
  citação, e `[protocolo] geral` continua citando a chave

#### Scenario: Remissão a conteúdo fora do documento
- **WHEN** a prosa cita `` `[protocolo] sementes` ``
- **THEN** o documento gerado mantém a chave

#### Scenario: Resolução desligada
- **WHEN** a substituição das remissões é desligada no autoteste
- **THEN** o caso da remissão a seção do documento falha

### Requirement: Modelo do protocolo legível
O modelo de `[gestao] modelo_protocolo` SHALL ser Markdown com texto fixo e marcadores
`${<seção>}`, cada um numa linha própria. O texto fixo MUST sair no documento como está. Seção
opcional vazia sai do documento com a linha do seu marcador.

#### Scenario: Texto fixo do modelo
- **WHEN** o pesquisador muda o cabeçalho do modelo e executa `protocolo gerar --gravar`
- **THEN** o arquivo de `[relato] protocolo` traz o cabeçalho novo, sem edição de código

### Requirement: Completude do modelo do protocolo
O modelo SHALL trazer exatamente um marcador por seção declarada do protocolo legível. Seção
sem marcador, marcador repetido ou marcador desconhecido MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando `[gestao] modelo_protocolo` e a seção ou o marcador, em
`protocolo gerar` e em `protocolo validar`.

#### Scenario: Seção sem marcador
- **WHEN** o modelo não traz o marcador da seção de critérios de elegibilidade
- **THEN** `protocolo gerar` reprova com PROTOCOLO_ILEGIVEL, nomeando `[gestao]
  modelo_protocolo` e a seção, e nada é gravado

#### Scenario: Marcador desconhecido
- **WHEN** o modelo traz `${criterio}` e não há seção com esse nome
- **THEN** `protocolo gerar` reprova, nomeando o marcador e as seções declaradas

#### Scenario: Marcador repetido
- **WHEN** o modelo traz duas vezes o marcador das facetas
- **THEN** `protocolo gerar` reprova, nomeando o marcador

#### Scenario: Completude desligada
- **WHEN** a conferência de seção sem marcador é desligada no autoteste
- **THEN** o caso da seção sem marcador falha

### Requirement: Título de remissão presente no documento
Todo título de remissão declarado SHALL ser título de seção do documento gerado; o que não for
MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a chave e o título.

#### Scenario: Título de remissão ausente
- **WHEN** o modelo deixa de trazer o título "Informações gerais", declarado como título de
  remissão de `[protocolo] geral`
- **THEN** `protocolo gerar` reprova, nomeando `[protocolo] geral` e o título, e nada é gravado
