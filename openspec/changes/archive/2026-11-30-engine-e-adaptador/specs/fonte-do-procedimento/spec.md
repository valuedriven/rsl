# Spec Delta

## ADDED Requirements

### Requirement: Capacidades do adaptador declaradas na fonte
A fonte do procedimento SHALL declarar, em `[adaptador]`, as capacidades que a base usa:
`campo`, `frase`, `truncamento`, `numero`, `vocabulario_controlado`, `filtros`, `execucao`
e `particao`. Cada capacidade SHALL ter estado (`medido`, `nao_verificado` ou `inexistente`)
e a evidência que o sustenta. Capacidade desconhecida, ou capacidade ativa sem evidência,
MUST reprovar a base com PROTOCOLO_ILEGIVEL.

#### Scenario: Capacidade não verificada
- **WHEN** a fonte da ERIC declara `vocabulario_controlado` com estado `nao_verificado`
- **THEN** a leitura aceita a capacidade e o adaptador não a aplica

#### Scenario: Capacidade ativa sem evidência
- **WHEN** a fonte declara `truncamento` como `medido` sem citação de sondagem
- **THEN** a leitura reprova a base, nomeando a capacidade e a citação ausente

#### Scenario: Capacidade desconhecida
- **WHEN** a fonte traz `capacidade = "sinonimos"` fora do domínio
- **THEN** a leitura reprova, nomeando a capacidade e os valores admitidos

### Requirement: Classes de derivação declaradas na cobertura
`[cobertura] derivacoes` SHALL admitir `morfologia`, `radical`, `singular` e `padrao`. A
base SHALL declarar as classes que o adaptador usa; classe fora do domínio MUST reprovar a
base, nomeando o valor.

#### Scenario: Padrão declarado
- **WHEN** a fonte declara `derivacoes = ["morfologia", "padrao"]`
- **THEN** a leitura aceita as duas classes e o adaptador as aplica

#### Scenario: Classe fora do domínio
- **WHEN** a fonte declara `derivacoes = ["flexao"]`
- **THEN** a leitura reprova, nomeando `flexao` e as classes admitidas
