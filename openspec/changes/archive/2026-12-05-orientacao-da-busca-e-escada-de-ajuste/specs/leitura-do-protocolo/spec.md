## MODIFIED Requirements

### Requirement: Parâmetros de qualidade lidos da tabela do protocolo
O protocolo SHALL poder declarar, na tabela "Parâmetros de qualidade da busca", o limiar de
recuperação das sementes, a faixa de sensibilidade, a divergência máxima da fidelidade, a
fração cega máxima das exportações e a capacidade de triagem, uma linha por parâmetro, com a
chave da gramática, o valor e o uso. O valor declarado SHALL prevalecer sobre o padrão de
`[padroes]`; parâmetro sem linha usa o padrão. Valor ilegível ou fora do domínio MUST reprovar com
PROTOCOLO_ILEGIVEL, sem cair no padrão.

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

#### Scenario: Capacidade declarada
- **WHEN** a tabela traz `capacidade_triagem` com o valor `2000`
- **THEN** `configuracao mostrar` exibe a capacidade 2000, com origem `protocolo`

#### Scenario: Capacidade sem linha
- **WHEN** a tabela não traz `capacidade_triagem`
- **THEN** o leitor usa `padroes.capacidade_triagem`, e `configuracao mostrar` exibe a origem
  `padrão (config.toml)`

#### Scenario: Capacidade não inteira
- **WHEN** a tabela traz `capacidade_triagem` com o valor `15%`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o parâmetro e a forma exigida

### Requirement: Protocolo sobrescreve o padrão da configuração
`config.toml` SHALL conter valor padrão para todo parâmetro **não estrutural**. Quando o
protocolo declara o parâmetro, o valor do protocolo SHALL prevalecer; quando não declara,
vale o padrão. Parâmetro estrutural não tem padrão (ver "Parâmetros estruturais só do
protocolo"). O padrão de um parâmetro de qualidade SHALL ser validado no mesmo domínio da
tabela, mesmo quando o protocolo o declara: fração entre 0 e 1; na faixa de sensibilidade,
`0 ≤ inferior < superior ≤ 1`; na capacidade de triagem, inteiro positivo. Padrão fora do
domínio MUST terminar com CONFIGURACAO, nomeando a chave.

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

#### Scenario: Capacidade inválida na configuração
- **WHEN** `config.toml` traz `padroes.capacidade_triagem = 0` ou `padroes.capacidade_triagem = 0.5`
- **THEN** o subcomando termina com CONFIGURACAO, nomeando `padroes.capacidade_triagem` e a
  forma exigida, inteiro positivo

#### Scenario: Configuração sem a capacidade
- **WHEN** `config.toml` não traz `padroes.capacidade_triagem`
- **THEN** o script termina com erro que nomeia o arquivo e `padroes.capacidade_triagem`

## ADDED Requirements

### Requirement: Orientação lida do protocolo
Quando a subseção "Objetivos da pesquisa e nível de revocação" existe, a leitura SHALL exigir
as cinco dimensões `A` a `E`, cada uma uma vez, com `Orientação` no domínio, e a frase da
orientação geral, presente e não vazia. Violação MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
a tabela, a linha e o campo.

#### Scenario: Dimensão repetida
- **WHEN** a tabela das dimensões traz duas linhas `C`
- **THEN** a leitura reprova, nomeando a tabela, a linha e a dimensão repetida

#### Scenario: Protocolo sem a subseção
- **WHEN** o protocolo não traz a subseção
- **THEN** a leitura do protocolo aprova, e toda base com variante de classe `revocação` ou
  `precisão` reprova por degrau sem escada

### Requirement: Escada e regra lidas do protocolo
A leitura SHALL validar a escada: degraus únicos, classe coerente com o prefixo (`R`
revocação, `P` precisão), numeração sem lacuna por classe e categoria de sintaxe no domínio.
A regra de decisão SHALL citar `limiar_recuperacao_sementes` e `capacidade_triagem` pelo nome,
sem percentual nem número de registros. Violação MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando
a tabela ou a regra. A escada lida SHALL ser a única fonte dos degraus que as variantes citam.

#### Scenario: Degrau com prefixo trocado
- **WHEN** a escada traz `P2` com classe `revocação`
- **THEN** a leitura reprova, nomeando o degrau e a classe

#### Scenario: Valor repetido na regra
- **WHEN** a regra de decisão diz "volume acima de 2000 registros"
- **THEN** a leitura reprova, nomeando a regra e a linha `capacidade_triagem` da tabela

#### Scenario: Regra sem o nome do parâmetro
- **WHEN** a regra de decisão não cita `capacidade_triagem`
- **THEN** a leitura reprova, nomeando a regra e o parâmetro que falta
