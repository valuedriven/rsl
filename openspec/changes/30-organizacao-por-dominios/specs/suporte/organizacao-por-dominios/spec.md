## ADDED Requirements

### Requirement: Mapa de domínios declarado num ponto único
O pacote SHALL declarar, num único lugar, o mapa de domínios: para cada domínio, o nome, a
pasta em `src/rsl`, os passos do RS Banyan que atende e os domínios de que pode depender. Os
domínios do mapa SHALL ser `questao`, `controle_terminologico`, `expressoes`, `criterios`,
`fontes`, `busca`, `estudos`, `selecao`, `extracao`, `analise`, `gestao`, `protocolo`, `relato`
e `projeto`, além do núcleo compartilhado e do suporte, que todo domínio pode importar e que
não importam domínio. Domínio declarado sem pasta é admitido e não reprova.

#### Scenario: Domínio sem código
- **WHEN** o mapa declara `extracao` e não existe a pasta dele em `src/rsl`
- **THEN** nenhuma conferência reprova, e `projeto mostrar --dominios` o exibe como sem código

#### Scenario: Primeiro módulo de domínio sem código
- **WHEN** se cria o primeiro módulo na pasta de `extracao`, importando só `estudos`
- **THEN** a conferência de dependências aprova sem que o mapa seja alterado

### Requirement: Mapa exibido
`projeto mostrar --dominios` SHALL imprimir, por domínio, o nome, a pasta, se a pasta existe, os
passos do RS Banyan e as dependências permitidas, sem gravar arquivo. A opção SHALL ser
exclusiva com as demais visões de `projeto mostrar`.

#### Scenario: Exibição
- **WHEN** se executa `projeto mostrar --dominios`
- **THEN** a saída lista cada domínio do mapa com as dependências permitidas, e o código de
  saída é de sucesso

#### Scenario: Visão combinada
- **WHEN** se executa `projeto mostrar --dominios --gramatica`
- **THEN** a saída tem o código USO

### Requirement: Import fora do mapa reprova
O autoteste SHALL percorrer todo módulo de `src/rsl`, fora do autoteste, e reprovar o import,
no topo ou dentro de função, de um domínio que o domínio do módulo não declara como
dependência, nomeando o arquivo, o domínio de origem e o domínio importado. O núcleo
compartilhado e o suporte que importam domínio também reprovam. A conferência é por lista de
permissões: domínio novo no mapa não exige alteração da conferência.

#### Scenario: Dependência não declarada
- **WHEN** um módulo de `controle_terminologico` importa um módulo de `expressoes`
- **THEN** o autoteste reprova, nomeando o arquivo, `controle_terminologico` e `expressoes`

#### Scenario: Import dentro de função
- **WHEN** um módulo de `fontes` importa `busca` dentro de uma função
- **THEN** o autoteste reprova, nomeando o arquivo

#### Scenario: Suporte importa domínio
- **WHEN** um módulo do suporte importa um domínio
- **THEN** o autoteste reprova, nomeando o arquivo e o domínio

#### Scenario: Dependência declarada
- **WHEN** um módulo de `busca` importa `fontes`
- **THEN** essa dimensão não reprova

### Requirement: Interface do domínio
De fora do domínio, só a interface do domínio SHALL ser importada (o pacote do domínio, e não
os seus submódulos). Import de submódulo de outro domínio MUST reprovar, nomeando o arquivo e
o submódulo. O autoteste é a exceção, porque desliga conferências trocando nomes internos.

#### Scenario: Submódulo de outro domínio
- **WHEN** um módulo de `busca` importa um submódulo interno de `fontes`
- **THEN** o autoteste reprova, nomeando o arquivo e o submódulo

#### Scenario: Submódulo do próprio domínio
- **WHEN** um módulo de `busca` importa outro submódulo de `busca`
- **THEN** essa dimensão não reprova

#### Scenario: Autoteste
- **WHEN** um módulo do autoteste importa um submódulo interno de `fontes`
- **THEN** essa dimensão não reprova

### Requirement: Mapa sem ciclo
O mapa MUST NOT conter ciclo de dependências declaradas, nem dependência de domínio que ele
não declara. A violação reprova o autoteste, nomeando os domínios do ciclo ou a dependência.

#### Scenario: Ciclo declarado
- **WHEN** numa cópia do mapa, `fontes` passa a depender de `busca`
- **THEN** o autoteste reprova, nomeando `fontes` e `busca`

### Requirement: Todo módulo pertence a um domínio
Todo módulo de `src/rsl`, fora do autoteste e do ponto de entrada, SHALL estar na pasta de um
domínio do mapa, no núcleo compartilhado ou no suporte. O módulo fora deles reprova o
autoteste, nomeando o arquivo.

#### Scenario: Módulo solto
- **WHEN** se cria um módulo na raiz de `src/rsl` que não é do suporte nem do núcleo
- **THEN** o autoteste reprova, nomeando o arquivo

### Requirement: Autoteste prova as conferências do mapa
Cada conferência do mapa SHALL ter um caso que injeta o defeito num módulo sintético ou numa
cópia do mapa e exige a reprovação, e um controle que não reprova. Com a conferência
desligada, o caso SHALL falhar. Os casos SHALL cobrir também os defeitos que as conferências de
direção substituídas reprovavam: o controle terminológico importando a coerência do protocolo,
o import de submódulo do adaptador de fora dele e o domínio do protocolo importando uma camada
de cima.

#### Scenario: Conferência desligada
- **WHEN** a conferência de import fora do mapa é desligada no autoteste
- **THEN** o caso da dependência não declarada falha

#### Scenario: Defeito antigo coberto
- **WHEN** um módulo sintético de `fontes` importa um submódulo de `busca`
- **THEN** o autoteste reprova
