## MODIFIED Requirements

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
