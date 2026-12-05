# Spec Delta

## MODIFIED Requirements

### Requirement: Estado exibido no procedimento
A §1 do procedimento SHALL mostrar, por elemento, a situação e a citação calculadas e, por
capacidade, o estado calculado e o elemento que o sustenta. A §7 SHALL listar as sondagens
sem resultado que não bloqueiam a base. A sondagem que sustenta capacidade usada sem lastro
não integra procedimento gerado: a base reprova na geração, e o roteiro dela sai por `busca
sondar <base> SDn`, ou pela folha de sessão (`--folha`).

#### Scenario: Capacidades na §1
- **WHEN** se gera o procedimento da WoS
- **THEN** a §1 traz a tabela das capacidades com `campo: documentado`, `numero: medido`
  e o elemento de cada uma

#### Scenario: Sondagem que bloqueia a base
- **WHEN** a SD2 da BRAPCI sustenta `frase` e não tem resultado
- **THEN** `busca gerar brapci` reprova, nomeando a SD2, e `busca sondar brapci SD2` imprime
  o roteiro completo, sem gerar procedimento

### Requirement: Autoteste prova o estado calculado
O autoteste SHALL provar, numa cópia, cada cálculo e cada reprovação desta capacidade, e cada
caso MUST falhar com o cálculo ou a reprovação correspondente desligada.

#### Scenario: Casos cobertos
- **WHEN** se executa `autoteste executar`
- **THEN** há caso para sondagem sem resultado, com resultado, com leitura inconclusiva,
  situação transcrita, medição declarada sem sondagem, cada mapeamento de estado da
  capacidade, estado transcrito, estratégia que usa capacidade sem lastro e capacidade
  documentada aplicada

#### Scenario: Bloqueio desligado
- **WHEN** a reprovação da estratégia que usa capacidade sem lastro é desligada
- **THEN** o caso das aspas sem lastro falha
