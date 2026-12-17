# Spec Delta

## ADDED Requirements

### Requirement: Ação corretiva em toda reprovação
Todo subcomando que termina REPROVADO SHALL imprimir, imediatamente antes da linha do código de
saída, o bloco `AÇÕES CORRETIVAS`, com ao menos uma ação. Cada ação SHALL dizer o que corrigir
(arquivo, chave ou elemento) e, havendo comando que corrija ou confira, o comando completo.
Ação repetida SHALL sair uma vez só, na ordem em que aparece, e sem corte de texto. Saída com
outro código MUST NOT trazer o bloco, e o bloco MUST NOT alterar o código de saída.

#### Scenario: Ensaio com diferença
- **WHEN** `protocolo gerar` sem `--gravar` encontra o protocolo legível defasado
- **THEN** o bloco traz `python3 -m rsl protocolo gerar --gravar`, e a última linha é a do
  código REPROVADO

#### Scenario: Reprovação por exceção
- **WHEN** um comando é interrompido por condição de aceite não satisfeita
- **THEN** a mensagem do problema é seguida do bloco, com a ação daquele problema

#### Scenario: Mesma ação para vários problemas
- **WHEN** três problemas da mesma base pedem a mesma ação
- **THEN** o bloco a traz uma vez

#### Scenario: Comando aprovado
- **WHEN** `protocolo validar` termina OK com relatos
- **THEN** a saída não traz o bloco `AÇÕES CORRETIVAS`

### Requirement: Limites da ação corretiva
A ação que dependa de decisão científica SHALL nomear as alternativas ou a skill que as trata e
dizer que a decisão é do pesquisador. A ação que exija consulta a fonte externa ou escrita no
Zotero SHALL dizer que a execução é do pesquisador. Nenhuma ação SHALL propor afrouxar limiar,
critério ou conferência.

#### Scenario: Fidelidade acima do limiar
- **WHEN** o teste de fidelidade de uma execução vigente reprova
- **THEN** a ação indica as execuções separadas por expressão e a emenda ao protocolo, como
  decisão do pesquisador, e não propõe mudar o limiar

### Requirement: Ações corretivas em JSON
Com `--json`, o documento do subcomando que termina REPROVADO SHALL trazer o campo `acoes`,
lista não vazia com os mesmos textos da forma textual, e o bloco MUST NOT sair no stdout fora
do documento.

#### Scenario: Reprovação em JSON
- **WHEN** `protocolo validar --json` reprova
- **THEN** o stdout é um documento JSON válido, e `acoes` traz as ações da forma textual

### Requirement: Autoteste prova a ação corretiva
O autoteste SHALL falhar, nomeando o ponto do código, quando um subcomando puder terminar
REPROVADO sem declarar ação, e SHALL provar que essa conferência reprova o defeito injetado.

#### Scenario: Reprovação sem ação
- **WHEN** o autoteste injeta um comando que termina REPROVADO sem ação
- **THEN** o caso acusa o defeito; com a conferência desligada, o caso falha
