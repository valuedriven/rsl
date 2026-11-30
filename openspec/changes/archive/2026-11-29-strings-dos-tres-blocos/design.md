# Design

## Context

Ver `proposal.md` — Why. Hoje `gramatica.py` declara `LINHAS_STR = (R_LIVRE, R_DESCRITORES)`,
com o comentário de que a linha de sinônimos não entra por decisão do pesquisador. A regra se
repere em `geracao.py`, em `coerencia.py`, na spec `geracao-das-strings`, na skill
`destacar-termos-da-questao` e no autoteste. O protocolo corrente tem as células de sinônimos
vazias, então a mudança não altera a STR atual; altera o contrato para quando elas forem
preenchidas.

A STR é saída de geração e é comparada byte a byte por `documentos conferir`. Nesta change
ela continua sendo a transformação básica do CT, para validação visual; não vira string
executável e não recebe engine, padrão, singularização nem sintaxe de base.

## Goals / Non-Goals

**Goals:**

- Fazer a STR conter os três blocos do CT, na ordem do quadro.
- Remover a exceção que tratava termo de sinônimos como corpo estranho à STR.
- Manter a geração, a gravação e a conferência atuais, com o mesmo formato de célula.
- Provar, no autoteste, que sinônimo entra e que sinônimo ausente reprova.

**Non-Goals:**

- Não introduzir engine, adaptador, padrão, singularização ou ordenação operacional.
- Não mover a subsunção para outra camada nesta change.
- Não criar artefato novo: a STR continua na tabela do protocolo.

## Decisions

### 1. `LINHAS_STR` passa a ser `LINHAS_CT`

A composição da STR usa a mesma tupla das linhas do CT, na ordem em que a tabela as declara:
termo livre, descritores correspondentes, termos sinônimos ou relacionados. A ordem da STR
continua idioma → linha → termo. Alternativa descartada: uma tupla própria com as três linhas
em ordem fixa — criaria uma segunda lista para manter e não mudaria o resultado.

### 2. A subsunção fica na STR visual

A subsunção é uma redução simples, de grafia exata, e hoje é o que mantém a STR enxuta e a
cobertura alinhada. Movê-la para o engine nesta change misturaria a transformação visual com
a operação. Alternativa descartada: STR como união pura, sem subsunção; fica para a change
`engine-e-adaptador` se o pesquisador quiser a STR literal.

### 3. A STR não singulariza nem deriva padrão

Singularização, variantes de padrão e ordenação operacional pertencem ao engine, entre a STR
e a STR por base. A STR visual mostra o termo como o pesquisador o escreveu. Alternativa
descartada: fazer a derivação em `strings gerar` — misturaria validação visual e uso
executável, e obrigaria o pesquisador a revisar variantes no artefato errado.

### 4. A exceção de sinônimos sai do código e das mensagens

`fora_da_str` deixa de ter o caso de sinônimos; a mensagem de termo fora do quadro passa a
nomear as linhas que compõem a STR. O autoteste que hoje exige a exclusão é invertido: o
termo de sinônimos na STR não reprova, e o termo ausente reprova. Alternativa descartada:
manter a função e só mudar o texto — deixaria um caminho morto e uma mensagem falsa.

### 5. Skills e documentos deixam de tratar sinônimos como documentação

`destacar-termos-da-questao` passa a dizer que os três blocos são vocabulário de busca e que
acrescentar termo na linha de sinônimos muda a STR. `gerar-strings-de-busca` e
`gerar-procedimento-de-busca` retiram a frase “só termo livre e descritores”. O README e o
guia não repetem a lista: apontam para a regra de `geracao-das-strings`.

## Risks / Trade-offs

- **Aumento de volume da STR e das bases** → o protocolo corrente tem sinônimos vazios; quando
  forem preenchidos, `procedimentos gerar` mostra a diferença e a base declara `[[reducao]]`
  ou particiona pelo teto. A change não esconde o custo.
- **Expectativa de que sinônimos não entram** → a mudança é marcada **BREAKING** no proposal,
  e a skill explica que a linha agora é vocabulário de busca.
- **Cobertura das bases passa a esperar sinônimos** → `cobertura-por-base` já lê a STR; o
  termo que não estiver no bloco reprova até ser incluído ou reduzido declaradamente.
- **Delta da change em andamento** → `protocolo-busca-cinco-colunas` já foi ajustada para não
  fixar duas linhas; esta change atualiza a regra de `geracao-das-strings`.

## Migration Plan

1. Alterar `LINHAS_STR` e as mensagens em `gramatica.py` e `geracao.py`.
2. Ajustar `coerencia.py` e o autoteste; o caso de exclusão deve falhar antes da inversão.
3. Atualizar as specs `geracao-das-strings` e `leitura-do-protocolo`.
4. Atualizar as skills e os documentos que enumeram as linhas.
5. Rodar `strings gerar` (sem diferença no protocolo corrente), `documentos conferir` e
   `projeto autoteste`.

**Rollback:** restaurar `LINHAS_STR` e as mensagens; nenhum dado é migrado, e a STR atual não
muda enquanto as células de sinônimos estiverem vazias.
