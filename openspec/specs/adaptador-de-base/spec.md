# adaptador-de-base Specification

## Purpose

Traduzir o controle terminológico e a string genérica na string executável de cada base, com
capacidades declaradas, sem inventar termo e sem levar regra de uma base para outra.

## Requirements

### Requirement: Adaptador aplica capacidades declaradas
O adaptador SHALL traduzir a string genérica na string executável usando só as capacidades
que a fonte da base declara: campo, frase, truncamento, número, vocabulário controlado,
filtros, execução e partição. Capacidade não declarada MUST NOT ser aplicada.

#### Scenario: Campo e frase
- **WHEN** a fonte declara a faceta dos artefatos de representação e organização do conhecimento com campo `title:` e `aspas = "locucao"`
- **THEN** o adaptador escreve o bloco com o campo e as aspas declarados

#### Scenario: Capacidade não declarada
- **WHEN** a fonte não declara `vocabulario_controlado` e o adaptador tenta usar `descriptor:`
- **THEN** a geração reprova a base, nomeando a capacidade ausente

### Requirement: Adaptador escolhe as classes de derivação
O adaptador SHALL usar as classes de derivação que a base declara em `[cobertura]
derivacoes`: `morfologia`, `radical`, `singular` e `padrao`. A base MAY usar uma, duas ou
todas as classes; não há veto por termo. Classe não declarada MUST NOT entrar na string por
base.

#### Scenario: Só padrão
- **WHEN** a base declara `derivacoes = ["padrao"]`
- **THEN** o adaptador inclui as variantes de padrão e não inclui as formas de plural por
  regra

#### Scenario: Morfologia e padrão
- **WHEN** a base declara `derivacoes = ["morfologia", "padrao"]`
- **THEN** o adaptador inclui as formas de número e as variantes de padrão

#### Scenario: Nenhuma classe
- **WHEN** a base declara `derivacoes = []`
- **THEN** o adaptador usa só a forma da string genérica

### Requirement: Vocabulário controlado é capacidade, não padrão
O adaptador SHALL separar termo de vocabulário controlado de termo livre, usando campo de
descritor para o primeiro e campo de palavra-chave ou texto para o segundo, só quando a base
declarar a capacidade e a medição. Sem medição e decisão do ReT, todos os termos continuam
tratados como livres.

#### Scenario: ERIC não medida
- **WHEN** a fonte da ERIC declara `vocabulario_controlado` com estado `nao_verificado`
- **THEN** o adaptador trata todos os termos como livres e não usa `descriptor:`

#### Scenario: Separação adiada
- **WHEN** `vocabulario_controlado` está `nao_verificado`
- **THEN** o adaptador trata todos os termos como livres; a separação por termo dos cenários
  `Descritor medido` e `Termo livre` fica condicionada às sondagens de vocabulário controlado
  medidas e à decisão do ReT

#### Scenario: Descritor medido
- **WHEN** a base declara o campo de descritor medido e o termo é descritor autorizado
- **THEN** o adaptador usa o campo de descritor para esse termo

#### Scenario: Termo livre
- **WHEN** o termo não é descritor autorizado
- **THEN** o adaptador usa o campo livre declarado pela base

### Requirement: Número e lematização são da base
O adaptador SHALL alcançar o plural pela estratégia que a base declara em `[cobertura]
plural`: forma explícita ou lematização medida. Valor fora desse domínio MUST reprovar.
Truncamento e vocabulário controlado são capacidades de `[adaptador]`, não estratégias de
`[cobertura] plural`. Estratégia não medida MUST NOT ser usada.

#### Scenario: Plural explícito
- **WHEN** a base declara `plural = "explícito"` em en
- **THEN** o adaptador acrescenta a forma de plural ao termo

#### Scenario: Lematização medida
- **WHEN** a base declara `plural = "pela lematização"` em en, com lematização medida e citada
- **THEN** o adaptador não acrescenta a forma de plural

#### Scenario: Lematização não medida
- **WHEN** a base declara `plural = "pela lematização"` sem medição citada
- **THEN** a conferência da base reprova, nomeando a declaração

### Requirement: Adaptador é a única camada que conhece a base
Sigla, campo, operador, cláusula e texto de base SHALL vir da fonte do procedimento. O
engine, o QT e a STR visual MUST NOT conter valor de base.

#### Scenario: Valor de base no engine
- **WHEN** se procura uma sigla de base ou um campo de base na saída do engine
- **THEN** não há ocorrência

### Requirement: Autoteste prova o adaptador
O autoteste SHALL provar a aplicação de cada capacidade declarada, a recusa de capacidade
não declarada, a escolha das classes de derivação e a recusa de termo sem origem.

#### Scenario: Classe desligada
- **WHEN** a classe `padrao` é retirada da fonte e o caso de variante de padrão não reprova
- **THEN** o autoteste falha, nomeando o caso

#### Scenario: Termo inventado
- **WHEN** o adaptador aceita termo sem origem
- **THEN** o autoteste falha, nomeando o caso

### Requirement: Termo da base tem origem no quadro
Todo termo da string por base SHALL derivar da string genérica, de `[[subconjuntos]]`,
`[[radical]]` ou `[[curadas]]` declarados, e do arquivo de termos (`reducao` e `subconjuntos`
da tabela do termo em `[protocolo] termos`), cujos termos são termos do quadro
(`gestao-dos-termos`). Termo sem origem MUST reprovar a base, nomeando o termo e a saída:
incluir o termo no quadro.

#### Scenario: Termo sem origem no quadro
- **WHEN** um bloco da base traz `termo que não existe no protocolo`
- **THEN** a conferência da base reprova, nomeando o termo

#### Scenario: Termo reduzido na base
- **WHEN** a tabela de `massive open online course` em `[protocolo] termos` traz
  `reducao = { eric = "…" }`
- **THEN** o adaptador não o inclui na string da base

### Requirement: Negação é capacidade declarada
A negação SHALL ser capacidade do adaptador, como as demais (requisito "Adaptador aplica
capacidades declaradas"). A estratégia da base SHALL declarar a sua forma em
`[composicao] negacao`: o operador (`AND NOT`, `NOT` ou o prefixo `-`), o campo e a forma do
campo, com os valores admitidos para as facetas. A situação SHALL vir do `[[sintaxe]]` de
categoria `negacao` do adaptador: oficial, medida por sondagem ou não verificada. A tabela de
capacidades do procedimento SHALL trazer a linha `negacao`, com estado, elemento e sondagem.
Operador fora do domínio reprova a leitura com PROTOCOLO_ILEGIVEL, nomeando a base e o valor.

#### Scenario: Negação oficial da Scopus
- **WHEN** a Scopus declara `[[sintaxe]]` de categoria `negacao` com `situacao = "oficial"` e
  `[composicao] negacao` com operador `AND NOT` e campo `TITLE-ABS-KEY`
- **THEN** a capacidade `negacao` fica documentada, com o elemento declarado

#### Scenario: Negação sem verificação
- **WHEN** o ERIC declara a negação com prefixo `-` e o `[[sintaxe]]` dela não tem fonte
  oficial nem sondagem
- **THEN** a capacidade `negacao` do ERIC fica não verificada

#### Scenario: Operador fora do domínio
- **WHEN** a estratégia declara `negacao` com operador `EXCEPT`
- **THEN** a leitura reprova com PROTOCOLO_ILEGIVEL, nomeando a base e `EXCEPT`
