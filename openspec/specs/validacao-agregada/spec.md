# validacao-agregada Specification

## Purpose

Executar numa só chamada, em leitura, as conferências que o guia declara, e relatar o
resultado de modo que cada reprovação traga o caminho do seu conserto.

## Requirements

### Requirement: Classificação das linhas do guia
A tabela da seção "Conferências transversais" de `[guia] conferencias` SHALL ter a coluna
`Na validação agregada`, e cada linha SHALL trazer nela um destes valores: `conferência`,
`leitura` ou `não — <razão>`, com razão não vazia. `projeto gerar --catalogo` MUST reprovar,
nomeando a linha: valor ausente ou fora dos três; `não` sem razão; linha `conferência` ou
`leitura` cuja citação traga `--gravar`; e a linha de `projeto validar --tudo` com valor
diferente de `não`.

#### Scenario: Linha sem classificação
- **WHEN** a linha de `corpus validar` tem a coluna vazia
- **THEN** `projeto gerar --catalogo` reprova, nomeando `corpus validar`

#### Scenario: Recusa sem razão
- **WHEN** a linha de `termos buscar` traz `não —` sem razão
- **THEN** `projeto gerar --catalogo` reprova, nomeando a linha

#### Scenario: Gravação marcada para execução
- **WHEN** uma linha marcada `conferência` cita `projeto atualizar --gravar`
- **THEN** `projeto gerar --catalogo` reprova, nomeando a linha e `--gravar`

#### Scenario: Autoinclusão
- **WHEN** a linha de `projeto validar --tudo` está marcada `conferência`
- **THEN** `projeto gerar --catalogo` reprova, nomeando a linha

### Requirement: Validação agregada
`projeto validar --tudo` SHALL executar, uma por vez e na ordem da tabela, a citação de cada
linha marcada `conferência` ou `leitura`, e MUST NOT executar outra. Com `--copia`, SHALL
repassá-la a cada citação que a aceita. O comando MUST NOT gravar arquivo.
`--sem-autoteste` SHALL pular a linha de `projeto validar --autoteste`.

#### Scenario: Linha recusada não roda
- **WHEN** a linha de `termos buscar` está marcada `não — consulta fonte externa`
- **THEN** `termos buscar` não é executado, e a saída o lista com a razão

#### Scenario: Opção alheia
- **WHEN** se executa `projeto validar --configuracao --sem-autoteste`
- **THEN** a saída tem o código USO

### Requirement: Código da validação agregada
O código de saída de `projeto validar --tudo` SHALL ser o mais grave entre os das citações
executadas; sem nenhum mais grave que OK e com linha pulada, SHALL ser PARCIAL. Erro de
leitura do guia SHALL terminar com o código da leitura, sem executar citação.

#### Scenario: Tudo aprovado
- **WHEN** todas as citações executadas terminam OK e nenhuma é pulada
- **THEN** `projeto validar --tudo` termina OK

#### Scenario: Reprovação e fonte externa
- **WHEN** `termos validar` termina REPROVADO e `protocolo validar` termina FONTE_EXTERNA
- **THEN** o comando executa também as demais citações e termina FONTE_EXTERNA

#### Scenario: Autoteste pulado
- **WHEN** se executa `projeto validar --tudo --sem-autoteste` e nada reprova
- **THEN** o autoteste não roda e a saída termina PARCIAL, nomeando a linha pulada

### Requirement: Relato orientado ao conserto
A forma textual de `projeto validar --tudo` SHALL trazer, nesta ordem: com `--verbose`, a
tabela das citações executadas ou puladas, com código e tempo; cada citação com código
diferente de OK, da mais grave para a menos grave, com as ações corretivas, a sua saída
integral, as linhas do guia cuja coluna "Quando executar" a cita, se houver, e o comando
para repeti-la; a saída de cada linha `leitura`; as linhas `não` e as puladas, com a razão;
e o fecho (`apresentacao-da-saida`), cujo `RESUMO` traz o resultado: quantas citações
rodaram, aprovaram, reprovaram e foram puladas. Cada citação roda no modo, enxuto ou
verboso, do próprio comando.

As ações corretivas SHALL vir logo abaixo do código da citação: as do bloco `AÇÕES
CORRETIVAS` que ela imprimiu, em qualquer código diferente de OK. O bloco `AÇÕES CORRETIVAS`
do próprio comando SHALL reunir as de todas as citações com código diferente de OK, sem
repetição, cada uma com as citações que a pedem.

#### Scenario: Conserto derivado do guia
- **WHEN** `termos validar --sem-consulta` reprova e a linha de `termos padronizar` diz, em
  "Quando executar", "quando `termos validar` aponta…"
- **THEN** a seção da reprovação lista `termos padronizar` com esse texto, porque
  `--sem-consulta` não é atributo; uma linha que cite `termos validar --versao` não casaria

#### Scenario: Fonte externa
- **WHEN** `protocolo validar` termina FONTE_EXTERNA porque o Zotero está fechado
- **THEN** a orientação do código diz para abrir o Zotero ou repetir com `--copia`

#### Scenario: Ações junto do código
- **WHEN** `projeto avaliar` termina REPROVADO com dois achados
- **THEN** as ações dos dois achados aparecem entre o título `1 REPROVADO` da citação e a saída
  integral dela, e a saída não traz "seguir a orientação da própria saída"

#### Scenario: Ação comum a duas citações
- **WHEN** `projeto avaliar` e `projeto validar --dependencias` pedem a mesma ação
- **THEN** o bloco final a traz uma vez, com as duas citações

#### Scenario: Resultado no resumo
- **WHEN** `projeto validar --tudo --sem-autoteste` termina
- **THEN** o `RESUMO`, no fim da saída, traz quantas citações rodaram, aprovaram, reprovaram
  e foram puladas, e a tabela das citações só sai com `--verbose`

### Requirement: Conferência aprovada sem saída
Na forma textual, a saída de citação aprovada marcada `conferência` MUST NOT aparecer além da
linha da tabela.

#### Scenario: Aprovada silenciosa
- **WHEN** `corpus validar` termina OK
- **THEN** a saída dele só aparece como linha da tabela

### Requirement: Validação agregada em JSON
Com `--json`, `projeto validar --tudo` SHALL imprimir só um documento JSON com, para cada
linha executada, a citação, o código, o tempo, as ações corretivas e a saída (o documento JSON dela quando a
citação aceita `--json`, senão o texto), as linhas puladas e as recusadas, e o código.

#### Scenario: JSON
- **WHEN** se executa `projeto validar --tudo --json`
- **THEN** a saída padrão é um documento JSON válido, com o mesmo código da forma textual

#### Scenario: Ações da citação em JSON
- **WHEN** uma citação termina REPROVADO, aceite ela `--json` ou não
- **THEN** o item dela traz em `acoes` as mesmas ações da forma textual

### Requirement: Autoteste da validação agregada
O autoteste SHALL provar, numa cópia do guia e com as citações substituídas por executores
de código fixo, a ordem de execução, a recusa de linha `não`, o pulo do autoteste, o código
agregado e a derivação do conserto, e SHALL provar que cada regra de classificação reprova
o defeito correspondente e falha quando desligada.

#### Scenario: Regra desligada
- **WHEN** o autoteste desliga a reprovação de `--gravar` em linha executada e injeta esse
  defeito
- **THEN** o caso falha
