# Design

## Context

Ver `proposal.md` — Why. O protocolo é lido por posição: `T_EXPRESSOES` fixa o cabeçalho
exato e `leitura.expressoes()` lê a composição na coluna 1 e a função na coluna 2, de onde
hoje extrai as referências `(Nn)`. A faixa de sensibilidade é lida das notas citadas pela
executada e, sem ela, cai em `padroes.sensibilidade`. O autoteste de precedência exige uma
faixa no protocolo para provar a queda no padrão; sem faixa, ele reprova com "mutação não
aplicada".

## Goals / Non-Goals

**Goals:**

- Tornar a tabela de expressões a fonte única da composição, da finalidade, da execução e do
  uso dos resultados, com cinco colunas.
- Reduzir as notas a uma tabela humana de explicação, sem participação na leitura.
- Fazer de `padroes.sensibilidade` a única fonte da faixa e da regra de decisão da EB4.
- Renomear o protocolo e atualizar todas as remissões vivas.

**Non-Goals:**

- Não alterar a composição das expressões, as facetas, as strings nem os critérios.
- Não mover `sensibilidade` para uma seção nova do `config.toml`; a chave continua em
  `[padroes]`, e a origem exibida continua "padrão (config.toml)".
- Não criar conferência entre a coluna "Execução" e o `estatuto` declarado na fonte de cada
  base; a coluna é declarativa, e a fonte continua sendo o registro operativo.
- Não editar changes arquivadas nem reescrever o histórico de pendências já encerradas.

## Decisions

### 1. Cinco colunas, lidas por posição

`T_EXPRESSOES` passa a `("ID", "Expressão", "Finalidade", "Execução", "Uso dos resultados")`.
A composição continua na coluna 1; as demais são texto livre. O leitor não extrai delas
notas, referências nem faixa. Alternativa descartada: manter a "Função protocolar" e
acrescentar colunas — preservaria a duplicação entre função e notas que a mudança elimina.

### 2. Notas operacionais como seção humana

`S_NOTAS` passa a "Notas operacionais" e permanece opcional. `F_NOTA`, `F_REF_NOTA`,
`notas()` e o laço de referências citadas saem do leitor. A subseção não é lida: serve à
explicação da tabela. Alternativa descartada: ensinar o leitor a ler a tabela de notas —
mais código para um conteúdo que não é parâmetro.

### 3. Faixa de sensibilidade só da configuração

`expressoes()` deixa de procurar `< N%` / `> M%` no protocolo e usa
`_parametro(ctx, params, "sensibilidade", None, "padroes.sensibilidade")`. A validação de
`0 ≤ inferior < superior ≤ 1` fica em `config.py`, não na coerência do protocolo; a regra
interpretativa (manter, reconsiderar, inconclusivo) fica no comentário da chave. Alternativa
descartada: manter a faixa opcional no protocolo — criaria duas fontes para o mesmo parâmetro.

### 4. Autoteste prova o novo caminho

O caso de precedência passa a afirmar que a faixa vem de `padroes.sensibilidade`, com origem
"padrão (config.toml)", e que um valor inválido na configuração termina com CONFIGURACAO. Um
caso novo prova que uma faixa declarada numa cópia do protocolo é ignorada. Os casos de
"faixa incoerente", "limite único" e "nota citada inexistente" saem com o mecanismo que os
motivava.

### 5. Renomeação com remissões vivas

O caminho passa a `docs/protocolo_busca.md`, e o título a `# Protocolo de busca`. Atualizam-se
a chave `protocolo`, o README, o guia, as informações gerais, a skill e a origem da pendência
corrente. Changes arquivadas mantêm o nome antigo, como história.

## Risks / Trade-offs

- **Perda silenciosa da prova da faixa** → o autoteste novo cobre a origem na configuração, o
  valor inválido e a faixa ignorada no protocolo; a conferência antiga não é apenas apagada.
- **Caso de precedência reprovando por mutação ausente** → a tarefa inclui ajustar
  `autoteste/protocolo.py` antes de rodar `projeto autoteste`.
- **Remissão esquecida no rename** → tarefa de busca global por `protocolo_geral` e por
  "protocolo, estratégias de pesquisa", com conferência de que só restam arquivos históricos.
- **Regra de decisão só no comentário do TOML** → o protocolo remete à chave, e o guia aponta
  para ela; `configuracao mostrar` exibe o valor e a origem, não o comentário.
- **Semântica de "padrão"** → a chave continua em `[padroes]`; a origem exibida será "padrão
  (config.toml)", o que é aceito como consequência da decisão, não como defeito.

## Migration Plan

1. Editar o protocolo: renomear o arquivo e o título, trocar a tabela e as notas.
2. Editar `config.toml`: caminho do protocolo e comentário de `padroes.sensibilidade`.
3. Ajustar gramática, leitor e autoteste.
4. Atualizar README, guia, informações gerais, skill e a origem da pendência corrente.
5. Rodar `documentos conferir`, `projeto autoteste`, `catalogo gerar` e `dados conferir`;
   arquivar a change só depois de tudo em OK.
