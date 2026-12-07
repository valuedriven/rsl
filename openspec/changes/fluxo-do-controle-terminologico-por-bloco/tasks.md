# Tarefas

## 1. Registro

- [x] 1.1 Layout e domínio em `termos/registro.py`: ordem `consultado_em`,
  `termos_localizados`, `termo_recomendado`, `recomendacao`, `recusa_padronizacao`,
  `termo_adotado`, `aceite_ReT`; `aceite_ReT` gravado sempre na tabela consultada (`""` sem
  decisão), lido como `true`/`false`/`""`/ausente; `recusa_padronizacao` texto, preservado na
  sincronia; cabeçalho do arquivo atualizado. Verificar: `autoteste executar` e leitura do
  `data/validacao_terminologica.toml` corrente sem reprovação.
- [x] 1.2 `termo_recomendado` na forma base e em caixa baixa (indecidível conserva o
  número); adoção compara com essa forma. Verificar: casos do autoteste para "Grupo da
  recomendação" e "Sugestão mais próxima adotada".

## 2. Padronização e trava

- [x] 2.1 Exceção de flexão invertida em `termos/padronizacao.py`: suprime a proposta e gera
  ocorrência do Bloco 1. Verificar: caso do autoteste com exceção de plural declarada como
  base e só o singular no quadro — a listagem aponta a exceção e não propõe o plural.
- [x] 2.2 Recusa: propostas de termo com `recusa_padronizacao` saem da listagem e entram na
  contagem do resumo.
- [x] 2.3 Trava calculada das ocorrências dos Blocos 1 e 2 da listagem; saída do
  `termos buscar --gravar` travado nomeia cada ocorrência com o comando de correção.
  Verificar: autoteste com padronização pendente, com recusa e com dessincronia.

## 3. Listagem e comando novo

- [x] 3.1 Listagem: os três blocos sempre presentes ("Bloco N — sem ocorrências"); cada
  ocorrência do Bloco 1 com o comando que a corrige.
- [x] 3.2 `termos padronizar [--gravar]` em `interface.py` e `termos/`: repetição,
  duplicata, forma base e caixa, sem recusa e sem forma já no CT; edição do quadro com
  releitura, regeneração das STRs e sincronia do registro; sem rede; ajuda com `--gravar`.
  Verificar: `termos padronizar` sem `--gravar` não altera arquivo (`git status` limpo).

## 4. Autoteste, documentação e conferência

- [x] 4.1 Casos do autoteste dos requisitos "Autoteste da padronização aplicada e da recusa"
  e "Autoteste da trava e da versão", cada um provado reprovando com a regra desligada.
- [x] 4.2 Skill `estabelecer-controle-terminologico` (trava, ordem de trabalho com `termos
  padronizar`, campos do registro, termo recomendado na forma base) e `README.md` (campos do
  pesquisador). Verificar: `autoteste executar` e `documentos validar` sem reprovação nova.
- [x] 4.3 `openspec validate fluxo-do-controle-terminologico-por-bloco` sem erro.

## 5. Termo com hífen

- [x] 5.1 Identidade do termo com o hífen interno preservado (`normaliza_termo`) na repetição,
  na duplicata, na atribuição única, na chave do registro, na padronização e na comparação
  entre idiomas; título, nome e cabeçalho continuam com `normaliza`. Verificar: caso do
  autoteste com `ensino-aprendizagem` ao lado de `ensino aprendizagem` e de `ensino` e
  `aprendizagem`, reprovando com o hífen tratado como espaço.
