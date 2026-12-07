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

- [x] 2.1 Controle terminológico sem o arquivo de flexões (`validacao._excecoes` vazio): o plural
  com exceção declarada é apontado, e o de forma base indecidível vai ao Bloco 1 com os
  candidatos, sem troca por `termos padronizar`. Verificar: casos do autoteste com
  `teaching methods` sob exceção declarada e com `fatores de rendimento escolar`.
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

## 6. Rede no autoteste

- [x] 6.1 O autoteste recusa requisição real (`termos.http.requisicao` só aceita endereço
  local) e o caso da listagem por termo usa rede simulada. Verificar: caso que reprova a
  chamada ao instrumento externo sem requisição.

## 7. Subblocos e trava por termo

- [x] 7.1 Bloco 1 da listagem dividido em 1.1 (consistência estrutural), 1.2 (célula
  pendente), 1.3 (singular e plural) e 1.4 (caixa, hífen, forma entre idiomas), sempre
  presentes. Verificar: caso da listagem enxuta com os subblocos.
- [x] 7.2 Trava por subbloco: 1.1, Bloco 2 e nível geral travam toda a busca; 1.2 a 1.4 pulam
  só os termos da ocorrência, nomeados na saída. Verificar: casos da trava com célula
  pendente, padronização pendente e recusada, consistência reprovada e versão recém-incluída,
  cada um com a contraprova da regra desligada.
- [x] 7.3 `termos buscar` sem `--gravar` imprime o plano do `--gravar` (trava, a consultar com
  os instrumentos, pulados), e não a listagem de `termos validar`. Verificar: casos do
  autoteste do plano, do plano travado e da listagem impressa no lugar dele.
