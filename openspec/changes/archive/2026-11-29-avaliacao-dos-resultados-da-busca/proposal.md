# Proposal

## Why

As análises posteriores à busca (sensibilidade, fidelidade, anatomia da perda, aderência,
candidatos e ordem de triagem) gravam em `data/` saídas regeneráveis ao lado de arquivos que
carregam juízo do pesquisador, como a coluna `elegivel` de `sensibilidade_<base>.csv`. Isso
contraria o requisito em vigor "Pasta de temporários fora do controle de versão"
(`acesso-ao-zotero`), que manda as saídas regeneráveis para `[dados] temporarios`: nada o
garante, porque a configuração só reprova `[dados] execucoes` fora de `tmp/`, e
`[saidas] pasta` continua `"data"`.

Esta é a última change da sequência que reestruturou os fluxos (Zotero como fonte única,
verificação terminológica, sementes, sondagens e execução). As anteriores tiraram de `data/`
os caches, mas `data/` ainda mistura registro alimentado, juízo, evidência e saída
regenerável. Em `data/evidencia/`, medido em 2026-11-29:

- a evidência dos termos é um arquivo por consulta (`<instrumento>/<16 hex>.json`), mantida
  coerente com o resultado técnico por expurgo e conferência, não por construção;
- as sondagens têm transcrições em Markdown (`sondagens/<base>/*.md`) que repetem o que
  `data/sondagens.json` já registra (consultas, retornos, data e hora, leitura e observação).
  Foram redigidas pelo agente a partir do relato do pesquisador, porque `sondagens registrar`
  exige `--evidencia` com arquivo existente;
- quase todo o volume são dois `.ris` de sondagem (Scopus SD7 e WoS SD8) que o resultado
  registrado cita, mas que o `.gitignore` exclui (`*.ris`). Quem clona o repositório não tem a
  evidência citada, e `dados conferir` não confere a existência do arquivo citado. Constatado
  na leitura de `src/rsl/dados.py`; não se testou um clone;
- `instrumentos/tbci_idiomas_2026-11-26.json`, resultado de uma sonda dos idiomas do TBCI
  citado pela PD04, foi gravado à mão: nenhum comando o produz.

Há ainda uma leitura de apoio órfã em Markdown (`data/leitura_sensibilidade_wos.md`), que se
declara apagável e que nenhum script, skill ou documento cita, e o mapa do `README.md` nomeia
`data/arquivo/`, que não existe. Arrumar agora evita que o juízo da triagem, a próxima etapa,
se acumule sobre arquivos que uma regeneração apaga.

## What Changes

### Um lugar por natureza de arquivo

| Natureza | Lugar | Versionado |
| --- | --- | --- |
| registro alimentado (histórico, pendências, execuções, sondagens, decisões e resultado terminológicos, com a evidência embutida) | `data/` | sim |
| juízo do pesquisador sobre os resultados | `analise/`, na raiz, ao lado de `docs/` e `data/` | sim |
| saída regenerável, cache e exportação de sondagem | `tmp/` | não |

- **BREAKING**: `[saidas] pasta` passa a ficar dentro de `[dados] temporarios`, e a
  configuração reprova com CONFIGURACAO quando não fica, como já faz com `[dados] execucoes`.
  Saem de `data/` e do git: `registros.csv`, `contagens_busca.csv`, `ordem_triagem.csv`,
  `fidelidade_*`, `candidatos_*`, `anatomia_*`. `ordem_triagem.csv` não continua versionada,
  por decisão do pesquisador de 2026-11-29: é regenerável por `busca derivar`, e o juízo da
  triagem, quando houver, não se grava nela.
- `sensibilidade_<base>.csv` vai inteiro para `analise/`, versionado, preservando a
  classificação `elegivel` já feita. Não se separa a parte calculada (perda da sonda, amostra)
  do juízo em outro arquivo, por decisão do pesquisador de 2026-11-29: a coluna `elegivel`
  continua no mesmo arquivo, e é dele que `conferencia candidatos` a lê.
- Garantia por construção: o script recusa gravar coluna de juízo fora de `analise/` e não
  sobrescreve juízo existente ao regenerar.
- **`data/` fechado**: `dados conferir` reprova arquivo ou pasta em `data/` que não
  corresponda a uma chave de `[dados]` ou a um arquivo reservado (`historico.md`,
  `pendencias.json`). Nenhum comando grava em `data/` arquivo de apoio, transcrição ou
  leitura. É o que impede o resíduo de voltar; a conferência nova tem de reprovar
  `leitura_sensibilidade_wos.md` e uma transcrição de sondagem antes do expurgo delas.
- Formato de cada arquivo pelo critério de quem o edita: o que o pesquisador edita fica num
  formato confortável de editar; o que só o script lê vai para JSON ou `tmp/`.

### Fim de `data/evidencia/` (decisões do pesquisador de 2026-11-29)

Revê o destino da evidência decidido nas changes `fluxo-da-verificacao-terminologica`
(evidência vigente versionada, um arquivo por consulta) e `recursos-das-sondagens` (D2:
evidência obrigatória no registro; D3: evidência no repositório, com expurgo). A D2 se
reverte no que exige arquivo de transcrição.

- **E1. Evidência dos termos embutida, só a vigente.** A resposta bruta passa a ser campo da
  linha de cada chave em `consulta_terminologica.json`. O arquivo guarda só o conjunto de
  termos vigente no protocolo: uma linha por chave, sem histórico de consultas. Reconsulta
  substitui a resposta; termo retirado do protocolo leva a linha e a evidência juntas. Saem,
  por construção, a pasta por instrumento, o nome `<16 hex>`, o expurgo por chave e a
  conferência de evidência órfã ou ausente.
- **E1a. Sonda de idiomas do TBCI expurgada.** `instrumentos/tbci_idiomas_2026-11-26.json` é
  removido sem cópia, por decisão do pesquisador de 2026-11-29. Nenhum comando o produz
  (`termos sondar` não consulta `fetchTargetTerms` nem `/tbci/es/` e `/tbci/en/`, e não grava
  nada), e o que ele sustenta já está descrito na PD04, que deixa de citar o arquivo.
- **E2. Exportação usada como evidência de sondagem vai para `tmp/`.** O resultado registrado
  guarda o SHA-256 e as contagens do arquivo (registros, com resumo, com palavras-chave, com
  DOI), e o arquivo fica em `tmp/`, sem se reproduzir num clone. `sondagens registrar` recusa
  arquivo de exportação fora de `[dados] temporarios` e calcula o hash e as contagens, em vez
  de recebê-los.
- **E3. Sem transcrição em Markdown.** O resultado registrado em `data/sondagens.json` é o
  registro da sondagem: consultas, retornos, data e hora, leitura e observação, informados
  pelo pesquisador. `sondagens registrar` deixa de exigir `--evidencia`; mensagem exibida pela
  interface (como "No results matched your query.") vai para um campo do resultado, e não para
  um arquivo à parte. O papel de cada consulta (controle ou teste) já está no roteiro da fonte
  do procedimento e não se repete.
- **E4. Roteiro sem campo de evidência.** O campo obrigatório `evidencia` de cada sondagem nas
  fontes dos procedimentos pede captura de tela que nunca se guardou. Por decisão do
  pesquisador de 2026-11-29, ele sai da gramática e das quatro fontes, e os procedimentos são
  regenerados sem o bloco "Evidência a registrar".
- **Migração.** Antes de apagar cada transcrição, o script confere que toda consulta e todo
  retorno dela constam do resultado registrado; a divergência é listada para o pesquisador e
  bloqueia o expurgo daquela transcrição. O que a transcrição tiver a mais (mensagem da
  interface, nota de leitura) vai para a `observacao` do resultado; a divergência de consulta
  ou de retorno espera decisão do pesquisador. Depois, `data/evidencia/` e a chave `[dados] evidencia` deixam de existir
  (**BREAKING**).

### Demais

- Identidade do registro nas análises: continua na chave de deduplicação (DOI normalizado ou,
  sem DOI, título normalizado), a mesma de `busca deduplicar`. O fluxo de execução retira a
  duplicata da coleção para `duplicatas` em vez de mesclar itens, e a chave do item no Zotero
  não identifica o estudo.
- `data/leitura_sensibilidade_wos.md` é expurgada, por decisão do pesquisador de 2026-11-29,
  sem comando que a substitua. A classificação da WoS (PD38) continua pendente e se faz na
  coluna `elegivel` do arquivo de sensibilidade.
- Reescrever o mapa de `data/` do `README.md` por natureza de arquivo, sem `data/arquivo/` e
  sem `data/evidencia/`.
- Revisar as skills `avaliar-resultados-da-busca`, `testar-aderencia-das-expressoes`,
  `executar-sondagens-de-sintaxe` (sai "sondagem sem evidência não é sondagem" na forma de
  arquivo; entra o registro como evidência) e `estabelecer-controle-terminologico` (evidência
  embutida).

Fora do escopo: a classificação da amostra da WoS (PD38, juízo do pesquisador), a mesclagem no
Zotero (PD42), os índices da WoS (PD34) e a change `avaliacao-do-projeto`. Esta change não gera
entrada no `data/historico.md`: é decisão de ferramenta e de organização de artefatos.

Depende de: `fluxo-da-execucao-de-busca` (arquivada).

## Capabilities

### New Capabilities
<!-- nenhuma -->

### Modified Capabilities
- `analise-da-sensibilidade`: lugar e forma do arquivo de sensibilidade; preservação da
  classificação.
- `anatomia-da-perda`: lugar das saídas.
- `derivacao-das-expressoes`: "Arquivos de entrada e de saída lidos da configuração". O
  conteúdo das saídas não muda, e "Saídas preservadas" fica como está.
- `acesso-ao-zotero`: "Pasta de temporários fora do controle de versão" passa a reprovar
  `[saidas] pasta` fora de `[dados] temporarios`.
- `interface-de-comando`: seção nova `[analise]`; chaves novas `[dados] pasta` e
  `[dados] reservados`; retirada de `[saidas] sensibilidade` e `[dados] evidencia`;
  `dados conferir` com `data/` fechado.
- `validacao-terminologica`: evidência embutida na linha da chave vigente; retirada do
  expurgo e da conferência de arquivos de evidência.
- `sondagens-por-base`: roteiro sem o campo `evidencia`; o resultado registrado como evidência; parâmetros de
  `sondagens registrar`; exportação em `tmp/` com hash e contagens; mensagem da interface no
  resultado; retirada do relato de evidência órfã.

## Impact

- Código: `src/rsl/busca/{sensibilidade,fidelidade,anatomia,aderencia,simulacao,derivacao}.py`,
  `src/rsl/derivado.py`, `src/rsl/config.py`, `src/rsl/dados.py` (`evidencias_orfas` sai;
  conferência de `data/` entra), `src/rsl/sondagens.py`, `src/rsl/termos/` (registro,
  validação e sonda), autotestes de busca, derivado, dados, sondagens e validação.
- Dados: saídas de `data/`, `data/leitura_sensibilidade_wos.md`, `data/evidencia/` (removida
  depois da migração), `data/consulta_terminologica.json` e `data/sondagens.json` (forma
  nova).
- Configuração: `[saidas]`, `[analise]`, `[dados] pasta` e `[dados] reservados`; retirada de
  `[dados] evidencia` e `[saidas] sensibilidade`.
- Skills: `avaliar-resultados-da-busca`, `testar-aderencia-das-expressoes`,
  `executar-sondagens-de-sintaxe`, `estabelecer-controle-terminologico`.
- Fontes: `docs/procedimentos/*/procedimento.toml` (campo `evidencia` retirado) e
  `docs/procedimentos_busca_*.md` (regenerados); `src/rsl/gramatica.py`,
  `src/rsl/procedimentos.py`.
- Documentação: mapa do `README.md`, sinopse de `sondagens registrar` em
  `docs/procedimentos.md`.
