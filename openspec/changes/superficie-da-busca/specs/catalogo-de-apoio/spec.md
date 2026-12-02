# Spec Delta

## MODIFIED Requirements

### Requirement: Catálogo derivado do guia
O sistema SHALL ler o guia de procedimentos, localizado por `[documentos] guia`, e produzir
um catálogo com módulo, etapa, passo, origem, fonte, skills e scripts. O catálogo SHALL ter
visão por passo, por skill e por script, sem exigir um segundo arquivo de mapeamento. Guia
ausente ou ilegível MUST terminar com o código DADOS. A leitura dos passos MUST ignorar o
bloco gerado do guia.

#### Scenario: Passo com skill e script
- **WHEN** um passo cita `redigir-questoes-de-revisao` e `busca importar`
- **THEN** o catálogo mostra o passo nas visões por passo, por skill e por script

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill nem script
- **THEN** o catálogo o lista na visão de cobertura, sem omiti-lo

#### Scenario: Guia ausente
- **WHEN** o arquivo de `[documentos] guia` não existe
- **THEN** o comando termina com DADOS, nomeando o arquivo

#### Scenario: Citação no bloco gerado não conta
- **WHEN** o bloco gerado cita `busca importar` no índice por comando
- **THEN** a leitura dos passos não conta essa citação, e a âncora do comando vem só dos
  passos e da tabela de conferências transversais

### Requirement: Comandos e opções citados
Todo caminho de comando em uma linha `Script:` SHALL existir no parser; toda opção longa
MUST existir para aquele caminho. Todo comando do parser MUST ser citado ou declarado
transversal. Placeholders como `SIGLA`, `BASE`, `EXPRESSAO` e `ARQUIVO` MUST ser ignorados
como comando. Caminho ou opção inexistente MUST reprovar.

#### Scenario: Comando inexistente
- **WHEN** um passo cita `python3 -m rsl busca inexistente`
- **THEN** a conferência reprova, nomeando o caminho e o passo

#### Scenario: Opção inexistente
- **WHEN** um passo cita `python3 -m rsl termos validar --opcao-que-nao-existe`
- **THEN** a conferência reprova, nomeando a opção

#### Scenario: Placeholder não é comando
- **WHEN** a sinopse é `python3 -m rsl busca gerar [--gravar] SIGLA`
- **THEN** `SIGLA` não é tratado como comando nem como opção

#### Scenario: Comando não citado
- **WHEN** `projeto pendencias` existe no parser e não é citado nem declarado transversal
- **THEN** a conferência reprova, nomeando o comando não integrado

### Requirement: Marca de principal no passo
O guia SHALL distinguir, sob cada passo, a citação principal da de apoio pelos rótulos
`Skill principal:` e `Script principal:`; `Skill:` e `Script:` SHALL significar apoio. O catálogo SHALL
mostrar, em cada visão, se a citação é principal ou de apoio. A forma dos rótulos é contrato do leitor.

#### Scenario: Passo com principal e apoio
- **WHEN** um passo tem `Skill principal: \`avaliar-busca\`` e `Skill: \`definir-conjunto-semente\``
- **THEN** o catálogo mostra a primeira como principal e a segunda como apoio desse passo

#### Scenario: Rótulo fora da forma
- **WHEN** um passo tem o subitem `Skill (principal):`
- **THEN** a leitura do guia reprova, nomeando o passo e o rótulo

### Requirement: Skill subordinada ligada à sua principal
Toda skill de papel `subordinada` SHALL declarar no guia a skill principal que complementa. A principal
declarada MUST existir e ter papel `principal`, e a subordinada MUST ser citada no passo em que essa
principal é principal. Cada violação MUST reprovar.

#### Scenario: Subordinada sem principal declarada
- **WHEN** `gerar-strings-de-busca` tem papel `subordinada` e não declara principal
- **THEN** a conferência reprova, nomeando a skill

#### Scenario: Subordinada fora do passo da principal
- **WHEN** `gerar-strings-de-busca` complementa `estabelecer-controle-terminologico` e não é citada no passo em que esta é principal
- **THEN** a conferência reprova, nomeando a subordinada e o passo
