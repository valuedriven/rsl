# Spec Delta

## MODIFIED Requirements

### Requirement: Catálogo derivado do guia
O sistema SHALL ler o guia de procedimentos, localizado por `[documentos] guia`, e produzir
um catálogo com módulo, etapa, passo, origem, fonte, skills e scripts. O catálogo SHALL ter
visão por passo, por skill e por script, sem exigir um segundo arquivo de mapeamento. Guia
ausente ou ilegível MUST terminar com o código DADOS. A leitura dos passos MUST ignorar o
bloco gerado do guia.

#### Scenario: Passo com skill e script
- **WHEN** um passo cita `redigir-questoes-de-revisao` e `busca registrar`
- **THEN** o catálogo mostra o passo nas visões por passo, por skill e por script

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill nem script
- **THEN** o catálogo o lista na visão de cobertura, sem omiti-lo

#### Scenario: Guia ausente
- **WHEN** o arquivo de `[documentos] guia` não existe
- **THEN** o comando termina com DADOS, nomeando o arquivo

#### Scenario: Citação no bloco gerado não conta
- **WHEN** o bloco gerado cita `busca registrar` no índice por comando
- **THEN** a leitura dos passos não conta essa citação, e a âncora do comando vem só dos
  passos e da tabela de conferências transversais

### Requirement: Catálogo gravado e atualizado
`catalogo gerar --gravar` SHALL gravar, de forma atômica, o bloco gerado do guia, delimitado
pelos dois marcadores, com a contagem de passos e os índices por skill e por comando. O texto
do guia fora do bloco MUST ficar idêntico byte a byte. A visão por passo, a cobertura por
etapa e os passos sem skill nem comando SHALL sair só na saída impressa e no `--json`. Sem
`--gravar`, o comando SHALL imprimir o catálogo e terminar com REPROVADO se alguma
conferência falhar ou se o bloco gravado estiver defasado. `--json` SHALL emitir o catálogo
legível por máquina.

#### Scenario: Gravação
- **WHEN** se executa `python3 -m rsl catalogo gerar --gravar`
- **THEN** o bloco é gravado, o texto autoral do guia não muda e a conferência seguinte sai
  OK

#### Scenario: Catálogo defasado
- **WHEN** o guia muda num passo e o bloco não é regravado
- **THEN** `catalogo gerar` sem `--gravar` reprova, nomeando o guia e o bloco defasado

#### Scenario: Bloco editado à mão
- **WHEN** uma linha do índice por skill é alterada à mão
- **THEN** `catalogo gerar` sem `--gravar` reprova, nomeando o bloco defasado

#### Scenario: Falha sem gravação parcial
- **WHEN** uma conferência reprova durante `--gravar`
- **THEN** o guia anterior permanece intacto

#### Scenario: Visão por passo fora do arquivo
- **WHEN** se executa `python3 -m rsl catalogo gerar --gravar`
- **THEN** o guia não traz a visão por passo nem a cobertura por etapa, e ambas estão na
  saída impressa

#### Scenario: Saída JSON
- **WHEN** se executa `python3 -m rsl catalogo gerar --json`
- **THEN** a saída contém os passos, as skills e os comandos em estrutura legível por máquina

### Requirement: Catálogo sem correspondência de nomes
O catálogo MUST NOT trazer tabela de correspondência entre nomes antigos e canônicos, nem no
bloco gravado nem na saída `--json`. A conferência MUST NOT ter regra de nome antigo:
depois da remoção dos aliases, o catálogo não guarda lista de nomes antigos de comando, de
skill ou de chave de configuração.

#### Scenario: Catálogo gravado
- **WHEN** se executa `python3 -m rsl catalogo gerar --gravar`
- **THEN** o bloco gerado do guia não tem a seção "Correspondência de nomes"

#### Scenario: Saída JSON
- **WHEN** se executa `python3 -m rsl catalogo gerar --json`
- **THEN** a saída não tem o campo `correspondencia`

## ADDED Requirements

### Requirement: Bloco gerado delimitado no guia
O bloco gerado SHALL ficar no fim do guia, entre um marcador de início e um de fim, e o
marcador de início SHALL dizer que o bloco é gerado por `catalogo gerar --gravar` e não se
edita. Marcador ausente, repetido ou fora de ordem MUST terminar com DADOS, nomeando o
marcador, sem gravar. O autoteste SHALL provar a recusa, e o caso MUST falhar com a
conferência desligada.

#### Scenario: Marcador de fim ausente
- **WHEN** o guia tem o marcador de início e não tem o de fim
- **THEN** `catalogo gerar --gravar` termina com DADOS, nomeando o marcador de fim, e o guia
  não muda

#### Scenario: Primeira gravação
- **WHEN** o guia não tem nenhum dos dois marcadores e se executa `catalogo gerar --gravar`
- **THEN** o bloco é acrescentado no fim do guia, com os dois marcadores

#### Scenario: Recusa desligada
- **WHEN** a recusa de marcador ausente é desligada no autoteste
- **THEN** o caso do marcador de fim ausente falha
