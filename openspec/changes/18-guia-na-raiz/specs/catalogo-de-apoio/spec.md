## MODIFIED Requirements

### Requirement: Catálogo derivado do guia
O sistema SHALL ler o guia de procedimentos, localizado pelas chaves de `[guia]` — os passos
em `[guia] fluxo`; as citações em todos os arquivos autorais da seção (`fluxo`,
`conferencias`, `indices` e `apoio`) —, e produzir
um catálogo com módulo, etapa, passo, origem, fonte, skills e scripts. O catálogo SHALL ter
visão por passo, por skill e por script, sem exigir um segundo arquivo de mapeamento. Guia
ausente ou ilegível MUST terminar com o código DADOS. A leitura MUST ignorar o arquivo gerado
`[guia] catalogo`.

#### Scenario: Passo com skill e script
- **WHEN** um passo cita `redigir-questoes-de-revisao` e `buscas importar`
- **THEN** o catálogo mostra o passo nas visões por passo, por skill e por script

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill nem script
- **THEN** o catálogo o lista na visão de cobertura, sem omiti-lo

#### Scenario: Guia ausente
- **WHEN** o arquivo de `[guia] fluxo` não existe
- **THEN** o comando termina com DADOS, nomeando o arquivo

#### Scenario: Citação no bloco gerado não conta
- **WHEN** o arquivo gerado `[guia] catalogo` cita `buscas importar` no índice por comando
- **THEN** a leitura dos passos não conta essa citação, e a citação do comando vem só dos
  passos e da tabela de conferências transversais

## REMOVED Requirements

### Requirement: Catálogo gravado e atualizado
**Reason**: o catálogo deixa de ser bloco dentro do guia e passa a arquivo próprio, inteiro
gerado.
**Migration**: "Catálogo em arquivo gerado" e "Gravação do arquivo do catálogo".

### Requirement: Bloco gerado delimitado no guia
**Reason**: sem bloco no guia, não há marcadores a conferir.
**Migration**: o arquivo `[guia] catalogo` é inteiro saída de geração.

## ADDED Requirements

### Requirement: Catálogo em arquivo gerado
A contagem de passos e os índices por skill e por comando SHALL ficar no arquivo
`[guia] catalogo`, inteiro saída de geração, cuja primeira linha diz que ele é gerado por
`projeto gerar --catalogo --gravar` e não se edita. Os arquivos autorais do guia MUST NOT
conter o catálogo gerado. A visão por passo, a cobertura por etapa e os passos sem skill nem
comando SHALL sair só na saída impressa e no `--json`.

#### Scenario: Visão por passo só na saída
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo --gravar`
- **THEN** `[guia] catalogo` não traz a visão por passo nem a cobertura por etapa, e ambas estão
  na saída impressa

#### Scenario: Arquivo do catálogo editado à mão
- **WHEN** uma linha do índice por skill de `[guia] catalogo` é alterada à mão
- **THEN** `projeto gerar --catalogo` sem `--gravar` reprova, nomeando o arquivo defasado

### Requirement: Gravação do arquivo do catálogo
`projeto gerar --catalogo --gravar` SHALL gravar `[guia] catalogo` de forma atômica, e os
arquivos autorais do guia MUST ficar idênticos byte a byte. Sem `--gravar`, o comando SHALL
imprimir o catálogo e terminar com REPROVADO se alguma conferência falhar ou se o arquivo
gravado diferir do gerado, inclusive quando ele falta. `--json` SHALL emitir o catálogo
legível por máquina.

#### Scenario: Gravação do catálogo
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo --gravar`
- **THEN** `[guia] catalogo` é gravado, os arquivos autorais não mudam e a conferência seguinte
  sai OK

#### Scenario: Fluxo alterado sem regravar
- **WHEN** um passo de `[guia] fluxo` muda e `[guia] catalogo` não é regravado
- **THEN** `projeto gerar --catalogo` sem `--gravar` reprova, nomeando `[guia] catalogo`

#### Scenario: Ajuda de comando alterada sem regravar
- **WHEN** a descrição de um comando muda na tabela de comandos e `[guia] catalogo` não é
  regravado
- **THEN** `projeto gerar --catalogo` sem `--gravar` reprova, nomeando `[guia] catalogo`

#### Scenario: Falha sem gravação
- **WHEN** uma conferência reprova durante `--gravar`
- **THEN** `[guia] catalogo` anterior permanece intacto

#### Scenario: Catálogo em JSON
- **WHEN** se executa `python3 -m rsl projeto gerar --catalogo --json`
- **THEN** a saída contém os passos, as skills e os comandos em estrutura legível por máquina

### Requirement: Catálogo defasado no estado do projeto
O catálogo defasado SHALL aparecer como conferência reprovada em `projeto mostrar --falhas` e
em `projeto avaliar`, e `projeto atualizar` SHALL listá-lo como saída regenerável defasada, com
o comando `projeto gerar --catalogo --gravar`; com `--gravar`, `projeto atualizar` SHALL
regenerá-lo e conferi-lo de novo. O autoteste SHALL provar os três relatos com o catálogo
defasado injetado, e cada caso MUST falhar com a conferência desligada.

#### Scenario: Panorama com catálogo defasado
- **WHEN** `[guia] catalogo` difere do gerado e se executa `projeto mostrar --falhas`
- **THEN** o catálogo aparece entre as conferências reprovadas, com o comando que o regenera

#### Scenario: Atualização do catálogo
- **WHEN** `[guia] catalogo` difere do gerado e se executa `projeto atualizar --gravar`
- **THEN** o catálogo é regravado e conferido de novo, e a conferência seguinte sai OK

#### Scenario: Relato desligado
- **WHEN** a conferência do catálogo é desligada no panorama, no autoteste
- **THEN** o caso do panorama com catálogo defasado falha
