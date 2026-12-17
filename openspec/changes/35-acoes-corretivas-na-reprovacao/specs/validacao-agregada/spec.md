# Spec Delta

## MODIFIED Requirements

### Requirement: Relato orientado ao conserto
A forma textual de `projeto validar --tudo` SHALL trazer, nesta ordem: o resultado (quantas
citações rodaram, aprovaram, reprovaram e foram puladas); a tabela das citações executadas ou
puladas, com código e tempo; cada citação com código diferente de OK, da mais grave para a
menos grave, com as ações corretivas, a sua saída integral, as linhas do guia cuja coluna
"Quando executar" a cita, se houver, e o comando para repeti-la; a saída de cada linha `leitura`; e as
linhas `não` e as puladas, com a razão.

As ações corretivas SHALL vir logo abaixo do código da citação: na REPROVADO, as do bloco
`AÇÕES CORRETIVAS` que ela imprimiu; nos demais códigos, a orientação do código. O bloco
`AÇÕES CORRETIVAS` do próprio comando SHALL reunir as de todas as citações REPROVADO, sem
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
