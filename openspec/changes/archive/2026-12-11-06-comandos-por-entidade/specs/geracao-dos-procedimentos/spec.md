## MODIFIED Requirements

### Requirement: Procedimento inteiro é saída de geração
O procedimento de busca de cada base, no arquivo `procedimento.md` da pasta da base
(`pasta-de-busca-por-base`), SHALL ser inteiramente produzido por `buscas gerar`.
Nenhuma parte dele é autoral, e toda correção se faz na fonte, no protocolo ou no arquivo de
sementes.

#### Scenario: Prosa vem da fonte
- **WHEN** o pesquisador reescreve `[prosa] como_executar` do `estrategia.toml` da pasta `wos` de `[execucao] buscas` e
  executa `buscas gerar --base wos --gravar`
- **THEN** a subseção "Como executar" do `procedimento.md` da pasta `wos` de `[execucao] buscas` passa a ser o campo
  reescrito, e nada mais muda

### Requirement: Composição dos blocos a partir da STR
O bloco de string de cada faceta SHALL conter os termos da string genérica produzida pelo
engine a partir da STR visual, nos idiomas que `[cobertura]` declara, menos a redução, depois
da seleção das classes de derivação do adaptador, sem filtro por linha do controle
terminológico. Somam-se a eles as formas de número da flexão (`flexao-dos-termos`), na ordem
da string genérica, cada uma logo depois do seu termo. Termo repetido entra uma vez. O campo,
a forma do campo e as aspas SHALL ser os de `[composicao]`.

#### Scenario: Termo novo na STR
- **WHEN** a string genérica de FCT2 ganha `plataforma educacional`, sem exceção, e a fonte
  da Scopus declara FCT2 em pt com plural explícito
- **THEN** o ensaio de `buscas gerar --base scopus` lista, em STR2 e em cada expressão com
  FCT2, `"plataforma educacional"` e `"plataformas educacionais"` a acrescentar

#### Scenario: Variante de padrão
- **WHEN** a string genérica de FCT3 traz `prática educacional` e a base declara a classe
  `padrao`
- **THEN** o bloco de STR3 traz também `prática de ensino`, no mesmo idioma do termo, com a
  origem da variante

#### Scenario: Classe não declarada
- **WHEN** a base não declara a classe `padrao`
- **THEN** o bloco de STR3 não traz as variantes de padrão

#### Scenario: Termo reduzido
- **WHEN** a fonte da ERIC declara `massive open online course` em `[[reducao]]` de FCT2
- **THEN** nenhum bloco da ERIC o contém

#### Scenario: Prefixo por termo e aspas só na locução
- **WHEN** a fonte da ERIC declara FCT3 com campo `abstract`, `forma = "prefixa"` e
  `aspas = "locucao"`
- **THEN** o bloco de STR3 traz `abstract:pedagogy` e `abstract:"teaching strategy"`

#### Scenario: Procedimento gerado sem camadas
- **WHEN** se executa `buscas gerar --base wos`
- **THEN** a tabela de cobertura do procedimento gerado não traz a linha `camadas`

### Requirement: Partição pelo teto de caracteres
Com teto numérico, a geração SHALL partir o grupo OR de maior comprimento entre as facetas
que não são âncora, em partes contíguas, até cada consulta caber no teto. A partição MUST
NOT retirar termo nem partir o grupo de uma âncora. A união dos termos das partes SHALL ser
conferida contra o grupo original.

Os casos abaixo MUST reprovar, nomeando a base, a expressão e o comprimento:
- as âncoras sozinhas não cabem no teto;
- `[execucao] forma = "unica"` exige partição.

#### Scenario: Expressão acima do teto
- **WHEN** a fonte da ERIC declara teto 1400 e a consulta 4a composta passa disso
- **THEN** o gerador produz as consultas `4a1`, `4a2`…, todas dentro de 1.400 caracteres,
  com as âncoras íntegras, e a união dos termos é a do grupo original

#### Scenario: Âncoras acima do teto
- **WHEN** o teto é menor que o comprimento das duas âncoras juntas
- **THEN** `buscas gerar` reprova, nomeando a base, a expressão e o comprimento, e
  não grava

### Requirement: Ensaio antes de gravar
`buscas gerar [--base <base>]` SHALL exibir a diferença entre o procedimento gravado e o
gerado, por base e por seção. A diferença inclui os termos a acrescentar e a retirar em cada
bloco e as formas da flexão com a sua origem. O ensaio MUST sair com REPROVADO quando há
diferença, e não grava. Sem sigla, o comando age sobre todas as bases da tabela do
protocolo.

#### Scenario: Ensaio com diferença
- **WHEN** a fonte da WoS acabou de ganhar uma variante em `variantes.md`
- **THEN** `buscas gerar --base wos` mostra a subseção acrescentada, não grava e sai com
  REPROVADO

### Requirement: Gravação atômica do procedimento
Com `--gravar`, `buscas gerar` SHALL substituir o arquivo inteiro, de forma atômica,
depois de reler as fontes, e SHALL criar o procedimento ainda inexistente. A gravação MUST
ser recusada quando:
- uma fonte mudou durante a execução;
- a leitura reprova;
- uma flexão é indecidível.

#### Scenario: Gravação interrompida
- **WHEN** a gravação falha antes de terminar
- **THEN** o procedimento anterior permanece intacto

#### Scenario: Flexão indecidível
- **WHEN** a STR1 tem `classificação facetada`, sem exceção, e a base declara plural
  explícito em pt
- **THEN** `buscas gerar --gravar` reprova, nomeando o termo, e não grava

### Requirement: Procedimento editado à mão reprova
`buscas validar` SHALL gerar em memória o procedimento de cada base e reprovar a base
cujo arquivo gravado difere. A reprovação nomeia a base, a primeira linha divergente e
`buscas gerar --base <base> --gravar` como correção. As demais bases não são afetadas.

#### Scenario: Termo acrescentado à mão
- **WHEN** alguém acrescenta à mão um termo ao bloco de EB4 do procedimento da Scopus
- **THEN** `buscas validar` reprova a Scopus, nomeando a linha e `buscas gerar --base scopus --gravar`; as demais bases passam

#### Scenario: Prosa editada no procedimento
- **WHEN** alguém corrige uma ressalva diretamente no procedimento da WoS
- **THEN** `buscas validar` reprova a WoS; a correção tem de ir a `ressalvas` na fonte

### Requirement: Ensaio mostra variante do engine e forma do adaptador
O ensaio de `buscas gerar` SHALL listar, por base, faceta e idioma, cada variante de
padrão ou singularização acrescentada pelo engine e cada forma de número ou truncamento
acrescentada pelo adaptador, com a origem. Variante não listada MUST NOT entrar no
procedimento.

#### Scenario: Variante listada
- **WHEN** o engine gera `prática de ensino` para `prática educacional`
- **THEN** o ensaio lista a variante e a origem `padrão N+PREP+N`

#### Scenario: Forma de número listada
- **WHEN** o adaptador acrescenta `práticas educacionais` por plural explícito
- **THEN** o ensaio lista a forma e a origem `regra` ou `exceção`

#### Scenario: Sem diferença
- **WHEN** o procedimento gravado é igual ao gerado
- **THEN** o ensaio diz que não há diferença, e nada é gravado

### Requirement: Disparo e regra de cada variante
Cada variante SHALL trazer o disparo, com o parâmetro citado pelo nome e pelo comando que
exibe o valor, sem transcrever o valor, e o texto fixo da classe: contingência, registro como
adaptação e união por deduplicação; revocação e precisão, medição contra o conjunto-semente,
reprovação abaixo do limiar e adoção por emenda; medição, execução fora do corpus. O degrau do
operador `NOT` SHALL exigir, além disso, listar e inspecionar os registros que a negação
retira, antes da adoção.

#### Scenario: Disparo por volume
- **WHEN** a Scopus declara uma variante de precisão com `disparo = "volume"`
- **THEN** o texto do disparo cita `capacidade_filtragem` e `python3 -m rsl projeto mostrar
  --configuracao`, e não traz o número

#### Scenario: Negação
- **WHEN** a ERIC declara uma variante no degrau da escada cujo ajuste é o operador `NOT`
- **THEN** a variante gerada traz a exigência de listar e inspecionar os registros retirados
