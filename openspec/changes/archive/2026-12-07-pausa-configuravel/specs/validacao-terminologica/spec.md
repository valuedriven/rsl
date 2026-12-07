# Spec Delta

## ADDED Requirements

### Requirement: Pausa entre requisições vem da configuração
A pausa entre requisições ao serviço TemaTres SHALL vir da chave `[termos] pausa` do
`config.toml`, em segundos, número finito não negativo. Valor ausente, não numérico ou
negativo MUST reprovar a configuração com CONFIGURACAO, nomeando a chave. `0` desliga a
pausa. A pausa MUST NOT alterar a regra de uma requisição por vez, sem nova tentativa.

#### Scenario: Pausa configurada
- **WHEN** `[termos] pausa = 3.0` e duas requisições são feitas em sequência
- **THEN** a segunda espera 3,0 s depois de a primeira terminar, e nenhuma requisição é feita
  em paralelo

#### Scenario: Pausa zero
- **WHEN** `[termos] pausa = 0`
- **THEN** as requisições são feitas em sequência sem espera, e a regra de uma por vez
  continua valendo

#### Scenario: Valor inválido
- **WHEN** `[termos] pausa` é negativa, texto ou ausente
- **THEN** a configuração reprova com CONFIGURACAO, e a mensagem nomeia a chave:
  `termos.pausa` quando ausente, `[termos] pausa` quando o valor é inválido
