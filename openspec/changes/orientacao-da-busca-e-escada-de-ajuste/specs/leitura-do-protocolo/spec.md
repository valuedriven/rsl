## MODIFIED Requirements

### Requirement: Parâmetros de qualidade lidos da tabela do protocolo
O protocolo SHALL poder declarar, na tabela "Parâmetros de qualidade da busca", o limiar de
recuperação das sementes, a faixa de sensibilidade, a divergência máxima da fidelidade, a
fração cega máxima das exportações e a capacidade de triagem, uma linha por parâmetro, com a
chave da gramática, o valor e o uso. O valor declarado SHALL prevalecer sobre o padrão de
`[padroes]`; parâmetro sem linha usa o padrão. A capacidade de triagem não tem padrão: sem
linha, SHALL ficar `não declarada`. Valor ilegível ou fora do domínio MUST reprovar com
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
- **WHEN** a tabela traz `capacidade_triagem` com o valor `3000`
- **THEN** `configuracao mostrar` exibe a capacidade 3000, com origem `protocolo`

#### Scenario: Capacidade sem linha
- **WHEN** a tabela não traz `capacidade_triagem`
- **THEN** `configuracao mostrar` exibe a capacidade como `não declarada`, sem valor de padrão

#### Scenario: Capacidade não inteira
- **WHEN** a tabela traz `capacidade_triagem` com o valor `15%`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando o parâmetro e a forma exigida

## ADDED Requirements

### Requirement: Orientação e escada lidas do protocolo
A leitura SHALL validar, quando a subseção "Objetivos da pesquisa e nível de revocação"
existe:
- as cinco dimensões `A` a `E`, cada uma uma vez, com `Orientação` no domínio;
- a frase da orientação geral, presente e não vazia;
- a escada, com degraus únicos, classe coerente com o prefixo (`R` revocação, `P`
  precisão), numeração sem lacuna por classe e categoria de sintaxe no domínio;
- a regra de decisão sem percentual nem número de registros, porque o valor está na tabela
  de parâmetros.

Violação MUST reprovar com PROTOCOLO_ILEGIVEL, nomeando a tabela, a linha e o campo. A
escada lida SHALL ser a única fonte dos degraus que as variantes das bases citam.

#### Scenario: Dimensão repetida
- **WHEN** a tabela das dimensões traz duas linhas `C`
- **THEN** a leitura reprova, nomeando a tabela e a dimensão repetida

#### Scenario: Degrau com prefixo trocado
- **WHEN** a escada traz `P2` com classe `revocação`
- **THEN** a leitura reprova, nomeando o degrau e a classe

#### Scenario: Valor repetido na regra
- **WHEN** a regra de decisão diz "volume acima de 3000 registros"
- **THEN** a leitura reprova, nomeando a regra e a linha `capacidade_triagem` da tabela

#### Scenario: Protocolo sem a subseção
- **WHEN** o protocolo não traz a subseção
- **THEN** a leitura do protocolo aprova, e toda base com variante de classe `revocação` ou
  `precisão` reprova por degrau sem escada
