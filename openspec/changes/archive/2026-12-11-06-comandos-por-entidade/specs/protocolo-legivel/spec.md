## MODIFIED Requirements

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
