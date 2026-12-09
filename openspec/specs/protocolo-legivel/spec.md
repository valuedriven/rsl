# protocolo-legivel Specification

## Purpose
Gerar dos arquivos do protocolo de busca um documento Markdown legível de ponta a ponta, para
leitura, registro e relato, sem que ele seja fonte de nenhum valor.

## Requirements

### Requirement: Protocolo legível gerado dos arquivos
`protocolo gerar` SHALL montar, só a partir dos arquivos do protocolo de busca, o documento
legível: as seções na ordem questão, facetas, controle terminológico, instrumentos de
controle terminológico, strings, expressões, notas operacionais, parâmetros de qualidade,
critérios, nível de revocação e escada, fontes, procedimentos, instrumentos, ferramentas e
extração, com tabelas e prosa, e MUST NOT conter caminho configurado, e sim a chave.

#### Scenario: Ordem e conteúdo
- **WHEN** se executa `protocolo gerar` sobre o protocolo do projeto
- **THEN** o documento traz as seções na ordem declarada, com cada tabela dos arquivos do
  protocolo, e nenhum caminho configurado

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
Nenhum subcomando SHALL ler valor do arquivo de `[relato] protocolo`. `documentos validar`
MUST reprovar o gerado que difere da geração a partir dos arquivos correntes, nomeando a chave
e o comando que o atualiza.

#### Scenario: Edição à mão
- **WHEN** o pesquisador corrige um termo direto no arquivo de `[relato] protocolo`
- **THEN** `documentos validar` reprova, nomeando `[relato] protocolo` e `protocolo gerar
  --gravar`, e a leitura do protocolo não vê a correção

#### Scenario: Conferência desligada
- **WHEN** a reprovação do gerado defasado é desligada no autoteste
- **THEN** o caso da edição à mão falha
