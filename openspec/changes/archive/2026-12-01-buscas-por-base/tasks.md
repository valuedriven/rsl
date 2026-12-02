# Tasks

## 1. Gramática e configuração

- [x] 1.1 Declarar em `gramatica.py` os nomes fixos dos quatro arquivos da pasta, a
  distribuição das tabelas e dos campos de `[prosa]` por arquivo (D2), os marcadores do bloco
  de resultados, os campos de `[[resultados]]` com `selo`, o estado `documentado` e os sete
  títulos de seção (D9); verificar com `python3 -m rsl documentos gramatica`, que exibe um
  grupo por arquivo editável e os campos calculados marcados.
- [x] 1.2 Em `config.py`, acrescentar `[documentos] buscas` (exige `{sigla}`) e recusar
  `[documentos] procedimento`, `[documentos] procedimento_fonte` e `[dados] sondagens` com a
  mensagem de `interface-de-comando`; acrescentar os casos ao autoteste e verificar que cada
  um falha com a recusa desligada.

## 2. Leitura da pasta da base

- [x] 2.1 Em `fonte.py`, ler os três arquivos editáveis da pasta e montar o mesmo
  `fonte["dado"]` de hoje (D1), reprovando arquivo ausente, tabela no arquivo errado e
  `[[resultados]]` fora do bloco; verificar com o autoteste de `pasta-de-busca-por-base` e
  `fonte-do-procedimento`.
- [x] 2.2 Em `documentos conferir`, reprovar arquivo ou subpasta estranha na pasta da base e
  pasta de `buscas/` que não corresponde a sigla do protocolo; verificar com o caso da cópia
  esquecida e o da pasta `adaptadores/`, cada um falhando com a conferência desligada.
- [x] 2.3 Fazer `procedimentos iniciar <sigla>` criar a pasta com os três arquivos (D2), sem
  `procedimento.md`, e recusar pasta existente e base fora do protocolo; verificar com o
  autoteste numa cópia do protocolo com a base fictícia.

## 3. Estado calculado

- [x] 3.1 Calcular na leitura a situação e a citação dos elementos e regras com `sondagem`, e
  o estado das capacidades pelo elemento (D5); reprovar `situacao`/`citacao` declarados com
  `sondagem`, `situacao = "medicao"` declarada e `estado` declarado na capacidade; verificar
  com os casos de `estado-calculado-da-sintaxe`.
- [x] 3.2 Fazer o adaptador aplicar `medido` e `documentado` e reprovar a estratégia que usa
  capacidade sem lastro, nomeando a capacidade, o campo da estratégia e a sondagem; verificar
  com o caso das aspas sem lastro (falha com o bloqueio desligado) e com o da capacidade
  documentada aplicada.
- [x] 3.3 Retirar as conferências que a construção tornou inúteis (D6): resultado não
  incorporado, citação de elemento divergente, exigência de `citacao` na medição; verificar
  que o caso "resultado ainda não levado à fonte" passa pelo cálculo e falha com o cálculo
  desligado.

## 4. Bloco de resultados e registro

- [x] 4.1 Reescrever `sondagens registrar` para gravar só o bloco delimitado do
  `sondagens.toml` (D3), com selo (D4), gravação atômica e releitura com `tomllib` antes de
  substituir, recusando bloco fora da forma ou selo divergente com DADOS; verificar com o caso
  do roteiro preservado byte a byte, que falha quando a gravação reescreve o arquivo inteiro.
- [x] 4.2 Ajustar a saída do comando para exibir a citação e a situação e o estado calculados
  dos elementos e capacidades da sondagem, sem "mudança a aplicar"; verificar com o cenário
  "Sondagem já feita registrada depois".
- [x] 4.3 Em `dados conferir`, conferir os resultados do bloco (campos, `id`, sondagem
  repetida ou inexistente, leitura, selo, SHA-256 da exportação) lendo só o `sondagens.toml`,
  o `adaptador.toml` e `tmp/`, e reprovar `data/sondagens.json` remanescente; verificar com os
  casos de `sondagens-por-base`, incluindo os que rodam sem o registro das execuções.

## 5. Geração e conferências

- [x] 5.1 Gerar o procedimento em `buscas/<sigla>/procedimento.md` com as sete seções e a
  tabela de capacidades na §1 (D9), mantendo a gravação atômica, o ensaio e a reprovação do
  procedimento editado à mão; verificar com o autoteste de `geracao-dos-procedimentos` e o
  cenário "Sondagens na §7".
- [x] 5.2 Em `cobertura.py` e `dados.py`, resolver citação de sondagem no bloco da base e
  citação de execução no registro das execuções, lendo a prosa dos três arquivos; verificar
  com os casos de `cobertura-por-base`.
- [x] 5.3 Ajustar o panorama e o grafo (`avaliacao/`) para o template `[documentos] buscas`,
  listando os quatro arquivos por base; verificar com o caso "Template expandido" do
  autoteste do panorama.

## 6. Migração das quatro bases

- [x] 6.1 Escrever o script de migração descartável na pasta de rascunho (D8) e rodá-lo numa
  cópia da árvore; verificar que `documentos conferir` e `dados conferir` passam na WoS e na
  Scopus e que as consultas da §4 delas são iguais, caractere a caractere, às dos
  procedimentos atuais.
- [x] 6.2 Relatar ao pesquisador, antes de gravar: as consultas comparadas, as capacidades que
  passam a `documentado` e a `nao_verificado`, o bloqueio da ERIC (SD10, leitura 2, `numero`
  exigido pelo plural explícito, regra mantida pelo pesquisador em 2026-12-01; a saída é nova
  sondagem) e da BRAPCI (sem resultado registrado), e a nota da BRAPCI que
  cita a SD2 como registrada sem resultado em `data/sondagens.json`; a tarefa se conclui com a
  decisão dele registrada no relato da change.
- [x] 6.3 Com a aprovação, gravar `buscas/<sigla>/` das quatro bases, regenerar
  `procedimento.md` de WoS e Scopus, retirar `docs/procedimentos/`,
  `docs/procedimentos_busca_*.md` e `data/sondagens.json`, e atualizar `config.toml`;
  verificar com `documentos conferir` e `dados conferir`, que só reprovam ERIC e BRAPCI pelos
  bloqueios relatados.
- [x] 6.4 Mostrar ao pesquisador os arquivos do exemplo em `buscas/` (`adaptadores/`,
  `procedimentos/`, `sondagens/`, `SKILL-gerenciar-buscas.md`) e retirá-los só com a
  confirmação dele; verificar que a pasta `buscas/` passa na conferência de pasta fechada.
- [x] 6.5 Propor ao pesquisador a alteração de `docs/avaliacao.toml` (caminho do componente do
  procedimento) e aplicá-la com o aceite; verificar com `projeto avaliar` e `projeto cascata`.
- [x] 6.6 Registrar em `data/pendencias.json` a pendência das capacidades sem lastro da ERIC
  e da BRAPCI e atualizar a origem de PD10 e PD40 para os arquivos novos; verificar com
  `projeto pendencias`.
- [x] 6.7 Atualizar o README (mapa, precedência, registros), o guia `docs/procedimentos.md`
  (M3/E1 e E2) e as skills que citam `docs/procedimentos/`, `procedimentos_busca_` ou
  `data/sondagens.json` (`gerar-procedimento-de-busca`, `executar-sondagens-de-sintaxe`,
  `declarar-flexao-por-base`, `executar-expressoes-de-busca`, `testar-aderencia-das-
  expressoes`, `avaliar-resultados-da-busca`), retirando o passo "aplicar a mudança na
  fonte"; regenerar o catálogo com `catalogo gerar --gravar` e verificar que ele não reprova.

## 7. Integração

- [x] 7.1 Rodar `projeto autoteste` completo e verificar que não há falha.
- [x] 7.2 Varrer uma vez `src/`, `docs/`, `.agents/`, `README.md` e `openspec/specs/` em busca
  de `procedimento_fonte`, `docs/procedimentos/`, `procedimentos_busca_` e `data/sondagens`,
  fora do histórico e do arquivo de changes, e registrar o resultado no relato da change (sem
  criar varredura permanente).

## Workflow follow-up

- Arquivar a change e sincronizar as specs (`openspec archive buscas-por-base`).
- Abrir a change `superficie-da-busca` (comandos no grupo `busca` e as quatro skills).
- Abrir a change `relatorio-de-indicadores` (indicadores, calibração = EB1 dentro da EB4,
  limiares no protocolo com padrão no `config.toml`).

## Relato da aplicação (2026-12-01)

### Base do autoteste com lastro sintético (decisão do pesquisador, 2026-12-01)

Com ERIC e BRAPCI bloqueadas, o documento corrente reprovaria e o autoteste não rodaria
(7.1). Decidido: a base do autoteste recebe, só em memória, um resultado sintético da
primeira leitura de medição de cada sondagem que sustentaria capacidade usada sem lastro
(como o registro da validação sintético); `documentos conferir` continua a reprovar o
bloqueio real, e o caso "aspas sem lastro" retira o lastro para prová-lo.

### Ensaio da migração (6.1), numa cópia da árvore

Procedimento: script descartável `migra.py` (pasta de rascunho da sessão), que divide o
texto de cada `docs/procedimentos/<sigla>.toml` por tabela e confere, por releitura, que a
união dos três arquivos é o dado original com as transformações; resultados de
`data/sondagens.json` levados ao bloco com selo, relidos e com selo conferido.

- Consultas: a §4 nova de WoS e de Scopus (bloco da composição e os das expressões) é igual,
  caractere a caractere, aos primeiros blocos da §4 antiga; os blocos de prosa restantes da §4
  antiga ("Como executar", "Variantes") são iguais aos da §6 nova; os quatro blocos de string
  da §3 são iguais nas duas bases.
- Resultados levados ao bloco: WoS 8, Scopus 11, ERIC 21, BRAPCI 0.
- `documentos conferir` e `dados conferir` na cópia: WoS e Scopus não reprovam; ERIC e BRAPCI
  reprovam pelo bloqueio; o exemplo em `buscas/` e `data/sondagens.json` remanescente
  reprovam até as tarefas 6.3 e 6.4.
- Autoteste na cópia (com 6.3, 6.4 e 6.5 emuladas nela): 1451 casos, 1 falha — a mesma da
  linha de base anterior à change (`termos validar --gravar` não toca o protocolo quando não
  há ação), alheia a esta change e não corrigida aqui.

Capacidades cujo estado muda (calculado na cópia, comparado ao declarado nas fontes atuais):

| Base | Capacidade | Declarado | Calculado | Elemento (sondagem) |
| --- | --- | --- | --- | --- |
| wos | campo, filtros, truncamento | medido | documentado | elementos `oficial` |
| scopus | campo, filtros, frase, truncamento | medido | documentado | elementos `oficial` |
| eric | numero | medido | nao_verificado | Lematização (SD10, leitura 2) |
| eric | truncamento | inexistente | medido | Truncamento com `*` (SD8) |
| brapci | frase | medido | nao_verificado | Aspas como frase (SD2, sem resultado) |
| brapci | numero | medido | nao_verificado | Lematização (SD3, sem resultado) |
| brapci | execucao | medido | nao_verificado | Comprimento máximo da consulta (SD4, sem resultado) |
| brapci | campo | inexistente | nao_verificado | Local de pesquisa (SD5, sem resultado; a composição não usa campo) |
| wos, scopus, brapci | particao | inexistente | (sem elemento) | — |

Bloqueios: ERIC por `numero` (plural explícito; SD10 com a leitura 2, regra mantida pelo
pesquisador em 2026-12-01: a saída é nova sondagem); BRAPCI por `frase` (SD2), `numero` (SD3)
e `execucao` (SD4), sem resultado registrado.

Achados que o design não previu, para decisão:

1. `[adaptador.particao]` de WoS, Scopus e BRAPCI declara `estado = "inexistente"` sem
   `elemento`; a capacidade passa a exigir elemento e o estado não se declara.
2. O elemento da ERIC "Mínimo de três letras antes do `*`" (`inexistente`, sem `sondagem`)
   traz `citacao = "BD3/sd8-2026-11-26-2"`; `citacao` deixa de ser campo editável.
3. Sem `procedimento.md` de ERIC e BRAPCI (não regeneráveis até o desbloqueio), a rubrica
   (`docs/avaliacao.toml`, componente PROC) reprova "caminho não existe" e o autoteste não
   roda.
4. `[adaptador.frase]` da BRAPCI tem a nota "a sondagem SD2 registrada é inconclusiva", e não
   há resultado de BD4 em `data/sondagens.json`.
5. Antes da change, os procedimentos de Scopus, ERIC e BRAPCI estavam defasados só na §5
   (dados das sementes vindos do Zotero) e foram regenerados para a linha de base:
   "Palomino et al. (2022)" (DOI de 2023), "Nan Cenka, Santoso & Junus (2023)" e
   "Lopes & Lima (2021)". "Nan Cenka" parece prenome na autoria do item do Zotero — não
   verificado na fonte.

### Decisões do pesquisador sobre a migração (6.2, 2026-12-01)

1. `[adaptador.particao]` sem elemento (WoS, Scopus, BRAPCI): retirada.
2. ERIC, "Mínimo de três letras antes do `*`": a citação passa a
   `fonte = "resultado registrado (BD3/sd8-2026-11-26-2)"`; a situação fica `inexistente`.
3. Procedimentos vigentes de ERIC e BRAPCI: movidos para `buscas/<sigla>/procedimento.md`, no
   formato antigo, não regeneráveis até o desbloqueio.
4. Nota de `[adaptador.frase]` da BRAPCI corrigida: a SD2 não tem resultado registrado; a SD2
   entra como não executada na pendência nova (6.6).

### Integração (7.1 e 7.2)

- 7.1 — `projeto autoteste` no repositório migrado: 1451 casos, 1 falha, 2 não executados
  (sem proposta de padronização no quadro). A falha — "`termos validar --gravar` não toca o
  protocolo quando não há ação" — já estava na linha de base anterior a qualquer edição desta
  change (1402 casos, a mesma falha) e é alheia a ela.
  Retificação (verificação da change, 2026-12-01): a falha não era do comando, e sim do caso.
  Com a célula esvaziada, a STR da faceta diverge do quadro, e `termos validar --gravar` a
  regrava, como manda "Regeneração das STRs divergentes no `--gravar`"
  (`validacao-terminologica`), requisito posterior ao caso. O caso também media o protocolo
  depois de `termos buscar --gravar`. Foi reescrito em `src/rsl/autoteste/versao.py`: medido
  logo depois do `validar`, exige quadro idêntico, só as STRs divergentes regravadas e a
  regravação relatada. Reprova as duas mutações provadas fora do repositório (regeneração
  suprimida; quadro alterado pela gravação). Autoteste depois disso: 1451 casos, nenhuma
  falha, 2 não executados (PARCIAL, sem proposta de padronização no quadro).
- 7.2 — varredura única de `procedimento_fonte`, `docs/procedimentos/`,
  `procedimentos_busca_` e `data/sondagens` em `src/`, `docs/`, `.agents/`, `README.md` e
  `openspec/specs/`, fora do histórico e do arquivo de changes:
  - `src/rsl/config.py` (a chave retirada em `RETIRADAS`) e `src/rsl/autoteste/configuracao.py`
    (os casos da recusa das chaves retiradas): menções intencionais;
  - `docs/`, `.agents/` e `README.md`: nenhuma;
  - `openspec/specs/` (leitura-do-protocolo, sondagens-por-base, panorama-do-projeto,
    gramatica-do-protocolo, fonte-do-procedimento, cobertura-por-base,
    geracao-dos-procedimentos): requisitos que os deltas desta change modificam ou retiram;
    saem na sincronização das specs, no arquivamento.
