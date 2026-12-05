# Spec Delta

## MODIFIED Requirements

### Requirement: Catálogo derivado do guia
O sistema SHALL ler o guia de procedimentos, localizado por `[documentos] guia`, e produzir
um catálogo com módulo, etapa, passo, origem, fonte, skills e scripts. O catálogo SHALL ter
visão por passo, por skill e por script, sem exigir um segundo arquivo de mapeamento. Guia
ausente ou ilegível MUST terminar com o código DADOS. A leitura dos passos MUST ignorar o
bloco gerado do guia.

#### Scenario: Passo com skill e script
- **WHEN** um passo cita `redigir-questoes-de-revisao` e `execucoes importar`
- **THEN** o catálogo mostra o passo nas visões por passo, por skill e por script

#### Scenario: Passo sem apoio
- **WHEN** um passo não cita skill nem script
- **THEN** o catálogo o lista na visão de cobertura, sem omiti-lo

#### Scenario: Guia ausente
- **WHEN** o arquivo de `[documentos] guia` não existe
- **THEN** o comando termina com DADOS, nomeando o arquivo

#### Scenario: Citação no bloco gerado não conta
- **WHEN** o bloco gerado cita `execucoes importar` no índice por comando
- **THEN** a leitura dos passos não conta essa citação, e a âncora do comando vem só dos
  passos e da tabela de conferências transversais

### Requirement: Citação de comando sem sinopse
A citação num subitem de script SHALL conter só `python3 -m rsl`, o caminho do comando e as
opções `--longas` que distinguem o uso no passo. Placeholder, posicional, valor de opção,
colchete ou reticência na citação MUST reprovar com REPROVADO, nomeando o passo, o comando
e o token, sem interromper as demais conferências. `gramatica mostrar` SHALL declarar
esta regra e a da linha única na descrição dos dois rótulos de script.

#### Scenario: Citação com placeholder
- **WHEN** um subitem `Script principal:` cita `python3 -m rsl busca sondar BASE SDn`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `BASE`

#### Scenario: Citação com valor de opção
- **WHEN** um subitem `Script:` cita `python3 -m rsl execucoes importar --retorno RETORNO`
- **THEN** `catalogo gerar` termina com REPROVADO, nomeando o passo, o comando e `RETORNO`

#### Scenario: Gramática exibida
- **WHEN** se executa `python3 -m rsl gramatica mostrar`
- **THEN** a descrição de `Script principal` e de `Script` diz que o subitem tem uma linha
  e que a citação traz só o caminho e as opções que distinguem o uso

#### Scenario: Autoteste da linha única e da citação
- **WHEN** o autoteste injeta um subitem `Script:` com linha de continuação e outro com
  placeholder na citação
- **THEN** cada caso reprova com REPROVADO; com a conferência correspondente desligada, o
  caso falha

### Requirement: Comandos e opções citados
Todo caminho de comando em uma linha `Script:` SHALL existir no parser; toda opção longa
MUST existir para aquele caminho. Todo comando do parser MUST ser citado ou declarado
transversal. Placeholder, posicional ou valor de opção na citação MUST NOT ser tratado como
comando nem como opção, e MUST reprovar pelo requisito "Citação de comando sem sinopse".
Caminho ou opção inexistente MUST reprovar.

#### Scenario: Comando inexistente
- **WHEN** um passo cita `python3 -m rsl busca inexistente`
- **THEN** a conferência reprova, nomeando o caminho e o passo

#### Scenario: Opção inexistente
- **WHEN** um passo cita `python3 -m rsl termos validar --opcao-que-nao-existe`
- **THEN** a conferência reprova, nomeando a opção

#### Scenario: Placeholder não é comando
- **WHEN** a citação é `python3 -m rsl busca gerar --gravar BASE`
- **THEN** `BASE` não é tratado como comando nem como opção, e a conferência reprova
  nomeando `BASE` como token fora da citação

#### Scenario: Comando não citado
- **WHEN** `pendencias mostrar` existe no parser e não é citado nem declarado transversal
- **THEN** a conferência reprova, nomeando o comando não integrado

### Requirement: Comando ancorado em um passo
Todo comando do parser SHALL ser principal em exatamente um passo ou estar declarado na tabela de
conferências transversais, e não ambas as coisas. Um passo MAY ter mais de um comando principal.
Comando sem âncora, principal em mais de um passo, ou transversal e principal ao mesmo tempo MUST
reprovar.

#### Scenario: Vários comandos principais no mesmo passo
- **WHEN** `expressoes derivar`, `fidelidade medir` e `sensibilidade medir` são `Script principal:` do mesmo passo
- **THEN** a conferência aceita, e cada um é principal nesse passo

#### Scenario: Comando só de apoio
- **WHEN** `expressoes derivar` é citado só em linhas `Script:` e não é transversal
- **THEN** a conferência reprova, nomeando o comando sem passo principal

#### Scenario: Comando principal em dois passos
- **WHEN** `expressoes derivar` é `Script principal:` em dois passos
- **THEN** a conferência reprova, nomeando o comando e os dois passos

#### Scenario: Transversal como principal
- **WHEN** `documentos validar` está na tabela de conferências transversais e é `Script principal:` de um passo
- **THEN** a conferência reprova, nomeando o comando e o passo
