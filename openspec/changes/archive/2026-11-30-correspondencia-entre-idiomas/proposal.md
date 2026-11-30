# Proposal

## Why

O quadro terminológico tem três linhas e três idiomas, e a única coisa que aproxima `pt`,
`en` e `es` é o rótulo da linha. Não há conferência entre grupos e idiomas, e duas lacunas
foram verificadas no código:

- **Duplicidade dentro da mesma célula não reprova.** `problemas_classificacao` colapsa a
  linha antes de comparar, e `candidatos` deduplica por grafia exata; `Ontologia` e
  `ontologia` viram duas formas na STR e a conferência passa.
- **Não há fluxo de recomendação pela interface.** O único caminho para acrescentar termo é
  editar o `.md` à mão, o que deveria ser exceção.

A regra vigente também conflita com a definição das linhas: a linha resulta só da
`decisao_ReT`, mas “Termo livre” é o termo das referências do pesquisador e “Termos sinônimos
ou relacionados” é o termo incluído por experiência ou prática de busca — que pode não ter
relação USE/UP ou TR em tesauro nenhum. Hoje, esse termo em “Sinônimos” reprova.

A tentativa anterior de resolver a correspondência entre idiomas com um registro
`data/conceitos.toml` foi retirada: era uma segunda fonte do vocabulário e grande demais para
o que entrega. Sem esse registro, a correspondência semântica entre termos de línguas
diferentes não é verificável pela máquina — e esta change não afirma que seja. O que ela
entrega é a conferência estrutural, a duplicidade e a recomendação pela interface.

## What Changes

- **Classificação híbrida.** Só “Descritores correspondentes” é estrito: termo nessa linha
  sem decisão de descritor reprova, e descritor decidido fora dela também. “Termo livre” e
  “Termos sinônimos ou relacionados” são editoriais; a validação que os contradiz é
  relatada, não reprovada. “Termo livre” é sempre decisão do ReT: a ferramenta não o
  recomenda, e o termo sem decisão não tem linha imposta.
- **Duplicidade dentro do grupo e entre grupos.** O mesmo termo, na forma normalizada, não
  pode repetir na mesma célula nem em duas das três linhas do mesmo CT e idioma. A mesma
  forma em idiomas diferentes continua admitida e passa a ser relatada quando as linhas
  diferem.
- **Estatuto de não localização renomeado.** O valor `termo livre (não localizado no
  instrumento)` passa a `não localizado no instrumento (linha a decidir pelo ReT)`, sem
  reconsulta; ele descreve a consulta, não a linha.
- **Conferência estrutural entre idiomas.** Por faceta e idioma, contagem por linha e
  células vazias; e cada forma normalizada que aparece em linhas diferentes entre idiomas.
  É conferência lexical, não semântica: `fatores de rendimento escolar` e `educational
  environment` não são pareados por ela.
- **`termos recomendar`.** Para um termo e um idioma-alvo, consulta os instrumentos daquele
  idioma e as relações do termo de origem e imprime candidatos com identificador, tipo de
  relação e grupo sugerido: “Descritores” para o rótulo preferido; “Sinônimos ou
  relacionados” para USE/UP e TR; nenhum grupo quando não há relação, porque “Termo livre” é
  decisão do ReT. Não grava, não registra decisão e não escolhe. A inclusão no quadro é ato
  do pesquisador; o agente edita o `.md` só com autorização expressa dele.
- **Sem arquivo novo.** Nenhum registro de conceitos, nenhuma chave de `[dados]`, nenhuma
  mudança no quadro, na STR ou nos procedimentos.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `leitura-do-protocolo`: duplicidade na mesma célula; classificação híbrida (só descritores
  reprovam); conferência estrutural entre idiomas.
- `validacao-terminologica`: recomendação de termos e versões pela interface, sem gravação e
  sem decisão.
- `interface-de-comando`: o subcomando `termos recomendar` na lista canônica.

## Impact

- **Código**: `src/rsl/coerencia.py` (duplicidade e classificação), `src/rsl/termos/validacao.py`
  (recomendação), `src/rsl/__main__.py` (subcomando). Nenhuma mudança de configuração ou de
  dado.
- **Documentação**: `estabelecer-controle-terminologico` e `destacar-termos-da-questao`
  (classificação híbrida e recomendação pela interface).
- **Não muda**: o quadro, a STR, os procedimentos de busca, as decisões e as evidências da
  validação, e a tabela de instrumentos. Nos registros técnicos, as únicas alterações são
  as migrações de `status_proposto` (nome do estatuto de não localização e entrada não
  preferida para equivalente USE/UP), sem reconsulta.
- **Limite assumido**: a correspondência semântica entre idiomas não é verificada; só a
  forma e a classificação.
