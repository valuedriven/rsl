# Tasks

## 1. Duplicidade e classificação híbrida

- [x] 1.1 Fazer `coerencia.problemas_classificacao` reprovar a repetição na mesma célula
  (mesma faceta, idioma e linha), com a comparação por `normaliza`, nomeando faceta, idioma,
  termo e linha. Verificar com caso de autoteste em que `ontologia, Ontologia` no CT1 pt
  reprova e o termo aparece uma vez na STR
- [x] 1.2 Manter a reprovação entre as três linhas do mesmo CT e idioma e cobrir a forma
  normalizada (`Ontologia` × `ontologia`, com e sem acento). Verificar com caso de autoteste
  que a repetição entre linhas reprova e que a mesma forma em idiomas diferentes não reprova
- [x] 1.3 Aplicar a classificação híbrida: só "Descritores correspondentes" reprova, nos dois
  sentidos (termo na linha sem decisão de descritor; descritor decidido fora da linha); a
  divergência em "Termo livre" e em "Termos sinônimos ou relacionados" é relatada. Verificar
  com os três casos de autoteste: descritor sem decisão reprova, sinônimo de prática de busca
  sem decisão não reprova, sinônimo decidido em termo livre não reprova
- [x] 1.4 Trocar a proposta de rótulo não preferido: de descritor para equivalente USE/UP,
  com recomendação "Termos sinônimos ou relacionados"; e fazer a linha esperada de termo sem
  decisão ser ausente, não "Termo livre". Verificar com `contexto de aprendizaje` (não
  preferido na UNESCO) e com um termo sem decisão, que não pode ser apresentado como
  "Termo livre" pela proposta
- [x] 1.5 Ajustar a saída de `documentos conferir` para distinguir reprovação de relato na
  classificação. Verificar que a saída do quadro corrente não passa a reprovar por termo
  corretamente editorial
- [x] 1.6 Renomear o estatuto `termo livre (não localizado no instrumento)` para
  `não localizado no instrumento (linha a decidir pelo ReT)` e migrar as linhas gravadas em
  `termos importar`, sem reconsulta. Verificar que as 33 linhas atuais passam a trazer o nome
  novo e que nenhuma linha muda de termo, idioma ou evidência

## 2. Conferência estrutural entre idiomas

- [x] 2.1 Acrescentar a `coerencia.relatos` a contagem por faceta e idioma (termos por linha
  e células vazias) e as formas normalizadas que aparecem em linhas diferentes entre idiomas
  do mesmo CT, com a grafia e a linha de cada idioma. Verificar com o caso `ambiente
  educacional` (livre em pt, descritor em es) e com uma contagem de faceta
- [x] 2.2 Declarar na saída que a conferência é lexical e que não pareia formas diferentes do
  mesmo conceito. Verificar que `fatores de rendimento escolar` e `educational environment`
  não aparecem pareados e que a frase do limite é impressa
- [x] 2.3 Provar no autoteste que a conferência estrutural não reprova e que a contagem e o
  pareamento por forma funcionam. Verificar que o caso falha se o relato for desligado

## 3. Recomendação pela interface

- [x] 3.1 Implementar `termos recomendar` em `termos/validacao.py`: termo, idioma de origem e
  idioma-alvo; consulta os instrumentos `Automático` que cobrem o idioma-alvo e as relações
  do termo de origem; imprime candidatos com identificador, instrumento, tipo de relação
  (USE/UP, TG, TE ou TR) e grupo sugerido. Verificar com resposta gravada de sonda (sem
  rede), com um candidato e com vários, e que USE/UP e TR saem distinguidos
- [x] 3.2 Aplicar o destino da recomendação: rótulo preferido sugere "Descritores
  correspondentes"; USE/UP e TR sugerem "Termos sinônimos ou relacionados"; termo sem
  relação não sugere grupo. Verificar que a saída nunca sugere "Termo livre" e que diz que a
  linha é decisão do ReT nesse caso
- [x] 3.3 Provar que a recomendação não grava o protocolo, o quadro nem registro, e não
  preenche decisão. Verificar que os arquivos ficam idênticos antes e depois e que a saída de
  candidato único não cria decisão
- [x] 3.4 Aplicar a regra de fonte externa: uma requisição por vez, parada em erro, 403, 429,
  5xx ou captcha, sem nova tentativa, com `FONTE_EXTERNA`. Verificar com caso de 429 que a
  saída para e nomeia o termo e o instrumento
- [x] 3.5 Escrever a ajuda de `termos recomendar` dizendo que a inclusão no quadro é ato do
  pesquisador, que o comando não grava e que a edição do `.md` exige autorização expressa.
  Verificar com `python3 -m rsl termos recomendar -h`
- [x] 3.6 Sondar o instrumento da língua-alvo antes do primeiro uso e registrar a leitura na
  skill de controle terminológico, com a ressalva de que ausência de candidato não é
  ausência de equivalente. Verificar que a skill cita a sonda e que a recomendação não decide
  quando não há candidato

## 4. Skills, README e histórico

- [x] 4.1 Revisar `estabelecer-controle-terminologico`: definir USE/UP (mesmo conceito, outro
  rótulo) e TR (conceito relacionado, não sinônimo); fazer USE/UP e TR recomendarem
  "Termos sinônimos ou relacionados"; reservar "Termo livre" ao ReT, sem recomendação nem
  linha imposta ao termo sem decisão; manter a classificação híbrida, a regra de que
  autoridade não atravessa a língua e o limite da conferência lexical. Verificar que a skill
  não afirma que a linha deriva só da decisão nem que a correspondência semântica é
  verificada
- [x] 4.2 Revisar `destacar-termos-da-questao`: a proveniência das três linhas (referências,
  validação, prática de busca), a classificação híbrida, USE/UP e TR como recomendação para
  "Sinônimos", "Termo livre" reservado ao ReT e a inclusão só com autorização. Verificar que
  a skill descreve as três linhas como o pesquisador as definiu e não trata "sem decisão"
  como "termo livre"
- [x] 4.3 Incluir `termos recomendar` na lista de comandos do `README.md`. Verificar que o
  comando aparece com a mesma grafia da ajuda
- [x] 4.4 Registrar a decisão no histórico (`data/historico.md`) via `registrar-decisao`, com
  o alcance: classificação híbrida, duplicidade, conferência lexical e recomendação pela
  interface. Verificar que a entrada nomeia a decisão e não transcreve contagem

## 5. Integração

- [x] 5.1 Rodar `python3 -m rsl dados conferir`, `documentos conferir` e `projeto autoteste`
  sobre o projeto corrente e conferir os códigos de saída. Verificar que a saída é coerente e
  que o autoteste informa os casos novos
- [x] 5.2 Conferir que não há `data/conceitos.toml` nem `[dados] conceitos` no `config.toml`.
  Verificar com `python3 -m rsl configuracao mostrar` e com a busca do arquivo
- [x] 5.3 Conferir que o quadro, a STR e os procedimentos não mudaram: `git diff` em
  `docs/protocolo_busca.md`, `docs/procedimentos/` e `docs/procedimentos_busca_*.md` deve sair
  vazio. Verificar que a mudança é de conferência e de comando

## Nota de verificação

- A tarefa 5.3 foi cumprida sobre o estado em que a change foi implementada. No working tree
  corrente há edições editoriais do quadro e da STR — termos movidos entre "Termo livre" e
  "Termos sinônimos ou relacionados" — e procedimentos regravados; nenhum caminho de código
  desta change grava esses documentos. A pertinência dessas edições a esta change ou a outra
  decisão fica pendente de confirmação do pesquisador.

## Workflow follow-up

- Arquivar a change depois que a revisão do projeto estiver satisfeita.
- Conferir o resultado arquivado nas specs principais de `leitura-do-protocolo`,
  `validacao-terminologica` e `interface-de-comando`.
