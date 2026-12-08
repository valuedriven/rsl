# Spec Delta

## MODIFIED Requirements

### Requirement: Falha de fonte externa interrompe sem nova tentativa
A consulta automatizada a um instrumento SHALL fazer uma requisição por vez, sem
concorrência e sem nova tentativa automática, salvo a do erro de rede transitório (requisito
"Nova tentativa no erro de rede transitório"). As condições abaixo MUST interromper a
validação na mesma hora, sem consultar o termo seguinte, sem outra rota e sem outro
endereço, e o subcomando termina com o código FONTE_EXTERNA:

- erro de rede (o transitório, depois de esgotadas as novas tentativas);
- resposta HTTP 403 ou 429;
- resposta 5xx;
- página com captcha ou aviso de atividade atípica.

O que já foi consultado antes da interrupção SHALL ficar gravado no registro, e o termo
interrompido SHALL ficar aguardando consulta. A mensagem MUST nomear o instrumento, o termo,
a condição encontrada e quantos termos ficaram sem consulta.

#### Scenario: Limite excedido
- **WHEN** o instrumento responde 429 na consulta do décimo termo
- **THEN** a validação para, os nove termos anteriores ficam registrados, nenhuma
  requisição nova é feita e a saída tem o código FONTE_EXTERNA

#### Scenario: Erro de rede
- **WHEN** a primeira requisição falha por erro de rede que não é transitório
- **THEN** nenhuma segunda requisição é feita, e a saída tem o código FONTE_EXTERNA

#### Scenario: Termo interrompido
- **WHEN** a consulta de um termo é interrompida por fonte externa
- **THEN** a tabela do termo fica sem `consultado_em`, e o `termos buscar --gravar` seguinte o
  consulta

#### Scenario: Termo não localizado não é falha
- **WHEN** o instrumento responde normalmente sem o termo
- **THEN** o termo é registrado sem recomendação, com o que o instrumento devolveu em
  `termos_localizados`, e a validação continua

### Requirement: Pausa entre requisições vem da configuração
A pausa entre requisições ao serviço TemaTres SHALL vir da chave `[termos] pausa` do
`config.toml`, em segundos, número finito não negativo. Valor ausente, não numérico ou
negativo MUST reprovar a configuração com CONFIGURACAO, nomeando a chave. `0` desliga a
pausa. A pausa MUST NOT alterar a regra de uma requisição por vez, nem a
nova tentativa do erro de rede transitório, que é a única.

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

## ADDED Requirements

### Requirement: Erro de rede transitório
O cliente HTTP SHALL classificar como transitório só o erro de rede de conexão interrompida ou
de tempo esgotado: conexão reiniciada ou abortada pelo par, encerramento sem resposta, leitura
incompleta, EOF inesperado do TLS e tempo esgotado. Erro de DNS, conexão recusada, erro de
certificado, resposta HTTP diferente de 200, captcha e corpo fora do formato MUST NOT ser
classificados como transitórios.

#### Scenario: Reset é transitório
- **WHEN** a requisição falha porque o servidor reiniciou a conexão
- **THEN** a falha é de fonte externa, marcada como transitória

#### Scenario: Bloqueio não é transitório
- **WHEN** a requisição responde 429, 403, 5xx ou página de captcha, ou falha por DNS
- **THEN** a falha é de fonte externa, sem a marca de transitória

### Requirement: Nova tentativa no erro de rede transitório
Diante do erro transitório, a consulta ao TemaTres SHALL repetir a mesma requisição, no mesmo
endereço, até `[termos] novas_tentativas` vezes, esperando antes da k-ésima
`[termos] espera_nova_tentativa × 2^(k−1)`, acrescida de até 50 %, e avisando cada uma na
saída. Esgotadas, a falha MUST interromper como as demais, dizendo quantas novas tentativas
foram feitas. Falha não transitória MUST NOT ser repetida.

#### Scenario: Reset seguido de sucesso
- **WHEN** a requisição falha por conexão reiniciada pelo par e a nova tentativa responde 200
- **THEN** a consulta segue com a resposta, sem interromper, e a saída avisa a nova tentativa

#### Scenario: Reset persistente
- **WHEN** `[termos] novas_tentativas = 2` e as três requisições falham por conexão reiniciada
- **THEN** são feitas exatamente três requisições, com espera crescente entre elas, e a
  validação interrompe com FONTE_EXTERNA, a mensagem dizendo duas novas tentativas

#### Scenario: Bloqueio não é repetido
- **WHEN** a requisição responde 429
- **THEN** nenhuma nova tentativa é feita

#### Scenario: Novas tentativas desligadas
- **WHEN** `[termos] novas_tentativas = 0`
- **THEN** o erro de rede transitório interrompe na primeira requisição

### Requirement: Novas tentativas vêm da configuração
`[termos] novas_tentativas` SHALL ser inteiro de 0 a 2, e `[termos] espera_nova_tentativa`,
número finito positivo, em segundos. Valor ausente ou fora do domínio MUST reprovar a
configuração com CONFIGURACAO, nomeando a chave. O cliente injetado (autoteste) SHALL ficar
sem nova tentativa.

#### Scenario: Valor fora do domínio
- **WHEN** `[termos] novas_tentativas` é 3, negativo, fracionário ou texto, ou
  `[termos] espera_nova_tentativa` é zero, negativa ou texto
- **THEN** a configuração reprova com CONFIGURACAO, e a mensagem nomeia a chave
