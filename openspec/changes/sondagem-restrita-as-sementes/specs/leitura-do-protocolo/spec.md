## MODIFIED Requirements

### Requirement: Protocolo sobrescreve o padrão da configuração
`config.toml` SHALL conter valor padrão para todo parâmetro **não estrutural**. Quando o
protocolo declara o parâmetro, o valor do protocolo SHALL prevalecer; quando não declara,
vale o padrão. Parâmetro estrutural não tem padrão (ver "Parâmetros estruturais só do
protocolo"). O padrão de um parâmetro de qualidade SHALL ser validado no mesmo domínio da
tabela, mesmo quando o protocolo o declara: fração entre 0 e 1 e, na faixa de sensibilidade,
`0 ≤ inferior < superior ≤ 1`. Padrão fora do domínio MUST terminar com CONFIGURACAO,
nomeando a chave.

#### Scenario: Protocolo declara o parâmetro
- **WHEN** a tabela "Parâmetros de qualidade da busca" declara o limiar de recuperação das sementes 80% e
  `config.toml` traz outro padrão
- **THEN** o leitor usa 80%

#### Scenario: Protocolo não declara o parâmetro
- **WHEN** o protocolo não declara o limiar de divergência da fidelidade
- **THEN** o leitor usa o padrão de `config.toml`

#### Scenario: Declaração ilegível não cai no padrão
- **WHEN** o protocolo tem o trecho do parâmetro mas o valor não é legível
- **THEN** a conferência reprova, nomeando o parâmetro, sem usar o padrão

#### Scenario: Configuração ausente ou incompleta
- **WHEN** `config.toml` não existe, não é TOML válido ou não tem um parâmetro não estrutural
- **THEN** o script termina com erro que nomeia o arquivo e o parâmetro

#### Scenario: Faixa inválida na configuração
- **WHEN** `config.toml` traz `padroes.sensibilidade = [0.15, 0.05]`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.sensibilidade` e dizendo
  que o inferior deve ser menor que o superior

#### Scenario: Faixa fora do intervalo 0–1
- **WHEN** `config.toml` traz `padroes.sensibilidade = [0.05, 1.5]`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.sensibilidade` e o
  intervalo 0–1

#### Scenario: Padrão inválido com o protocolo declarando o parâmetro
- **WHEN** a tabela declara a fração cega máxima e `config.toml` traz `padroes.fracao_cega = 1.2`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.fracao_cega`

### Requirement: Referência curta conferida contra o Zotero
`referencia_curta` SHALL ter a forma `<sobrenome> <ano>: <início do título>`, conferida
contra o item da cópia: o ano igual ao do item, o resto sem acento, caixa nem pontuação. `documentos conferir` MUST reprovar a que não
confere, nomeando a semente e a forma sugerida; a leitura MUST NOT reprovar por isso.

#### Scenario: Sobrenome trocado
- **WHEN** o sobrenome da referência curta não é o do primeiro autor do item
- **THEN** `documentos conferir` reprova, nomeando a semente e a forma sugerida

#### Scenario: Ano trocado
- **WHEN** o ano da referência curta não é o do item
- **THEN** `documentos conferir` reprova, nomeando a semente e a forma sugerida

#### Scenario: Reticências finais
- **WHEN** a referência curta termina em `…` depois das primeiras palavras do título do item
- **THEN** `documentos conferir` aprova

#### Scenario: Referência curta conferida
- **WHEN** a semente traz `referencia_curta = "Alvarenga 2023: Objetos de aprendizagem organizados…"` e o item do Zotero tem Alvarenga como primeiro autor, ano 2023 e título que começa por essas palavras
- **THEN** `documentos conferir` aprova

#### Scenario: Título corrigido no Zotero
- **WHEN** o título do item mudou no Zotero e a referência curta não começa mais pelas mesmas palavras
- **THEN** `documentos conferir` reprova, nomeando a semente e a forma sugerida, e `recuperacao medir` continua funcionando

#### Scenario: Referência curta ausente
- **WHEN** a semente não traz `referencia_curta`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a semente e o campo

### Requirement: Parâmetros de qualidade lidos da tabela do protocolo
O protocolo SHALL poder declarar, na tabela "Parâmetros de qualidade da busca", o limiar de
recuperação das sementes, a faixa de sensibilidade, a divergência máxima da fidelidade e a fração cega
máxima das exportações, uma linha por parâmetro, com a chave da gramática, o valor e o uso.
O valor declarado SHALL prevalecer sobre o padrão de `[padroes]`; parâmetro sem linha usa o
padrão. Valor ilegível ou fora do domínio MUST reprovar com PROTOCOLO_ILEGIVEL, sem cair no
padrão.

#### Scenario: Faixa declarada no protocolo
- **WHEN** a tabela declara a faixa de sensibilidade de 5% a 15% e o `config.toml` traz
  `[0.02, 0.09]`
- **THEN** a faixa em uso é 5% a 15%, e `configuracao mostrar` exibe a origem `protocolo`

#### Scenario: Parâmetro sem linha
- **WHEN** a tabela não declara a divergência máxima da fidelidade
- **THEN** o leitor usa `padroes.divergencia_fidelidade`, com origem `padrão (config.toml)`

#### Scenario: Faixa invertida
- **WHEN** a tabela declara a faixa de sensibilidade de 15% a 5%
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o parâmetro e dizendo que o
  inferior deve ser menor que o superior

#### Scenario: Parâmetro desconhecido
- **WHEN** a tabela traz a linha `limiar_precisao`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a linha e os parâmetros
  admitidos

### Requirement: Limiares só na tabela
Os parâmetros de qualidade SHALL ser lidos só da tabela "Parâmetros de qualidade da busca" ou
do padrão. Os trechos do protocolo que aplicam esses parâmetros SHALL remeter à tabela sem
repetir o valor: a regra de ajuste da seção "Conjunto-semente", a coluna "Uso dos resultados"
da EB4 e da EB5 e a nota operacional da EB4. Percentual nesses trechos MUST reprovar com
PROTOCOLO_ILEGIVEL, nomeando o trecho e a linha da tabela, porque seria segunda fonte do
mesmo parâmetro.

#### Scenario: Valor repetido na regra de ajuste
- **WHEN** a regra de ajuste diz "recuperação inferior a 80% na união" e a tabela declara 80%
- **THEN** a leitura reprova, nomeando a linha da regra de ajuste e a tabela

#### Scenario: Regra que remete à tabela
- **WHEN** a regra de ajuste diz "recuperação inferior ao limiar de recuperação das sementes" e a tabela
  declara 80%
- **THEN** a leitura aprova, e o limiar em uso é 80%, com origem `protocolo`

#### Scenario: Faixa repetida no uso da EB4
- **WHEN** a coluna "Uso dos resultados" da EB4 diz "abaixo de 5%, manter"
- **THEN** a leitura reprova, nomeando a célula da EB4 e a linha `sensibilidade` da tabela

#### Scenario: Faixa repetida na nota da EB4
- **WHEN** a nota operacional da EB4 traz "entre 5% e 15%, inconclusivo"
- **THEN** a leitura reprova, nomeando a nota da EB4 e a linha `sensibilidade` da tabela
