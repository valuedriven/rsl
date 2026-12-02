# Tasks

## 1. Configuração do OpenCode

- [x] 1.1 Criar `opencode.jsonc` na raiz com o perfil `equilibrio`: modelo
  `opencode-go/deepseek-v4.1-flash` fixado no projeto, `limit.input` de 200k, `tool_output`
  de 400 linhas e 16 KB, compactação com `keep.tokens` de 20k, `timeout` de 180 s e
  `chunkTimeout` de 60 s; `instructions` com o `OPENCODE.md` e teto de 80 passos no `build`.
  Verificado: `opencode models` no projeto lista 41 modelos, o alvo aparece e o stderr fica
  vazio; as chaves foram conferidas contra o schema V2 (`tool_output`, `compaction`,
  `providers.settings`, `limit.input`, `agents.steps`).
- [x] 1.2 Desativar o bloco OmniRoute no `~/.config/opencode/opencode.jsonc` global (fora do
  repositório), com backup em `opencode.jsonc.bak-2026-12-02`. Verificado: `opencode models`
  caiu de 1.659 para 41 entradas, sem nenhuma `omniroute`, e o `opencode-go` continua.
- [x] 1.3 Deixar os perfis `rapido` (120k, `keep` 15k, 300 linhas/12 KB, timeout 120 s) e
  `economico` (80k, `keep` 10k, 200 linhas/8 KB) na tabela do cabeçalho, com os valores do
  perfil ativo marcados por `perfil:` em cada bloco — e não como blocos comentados, porque
  descomentar um bloco ao lado do ativo gera chave duplicada. Verificado: o JSONC é válido; os
  três perfis foram materializados em diretório de teste e carregados por `opencode models`,
  com exit 0, modelo presente e stderr vazio.
- [x] 1.4 Configurar `explore` e `general` como subagentes com o modelo do projeto. Verificado
  duas vezes: a sessão-filha nasceu com `agent=explore` e
  `model={"providerID":"opencode-go","id":"deepseek-v4.1-flash"}`; e, apontando o `explore`
  para `opencode-go/glm-5.3-flash`, a filha nasceu com esse modelo — a configuração é aplicada,
  não herdada.

## 2. Instruções do agente e higiene de sessão

- [x] 2.1 Acrescentar ao `AGENTS.md` a seção 7b, de economia de contexto, em forma genérica
  (sessão por etapa, chamadas paralelas, leitura por trecho, saída filtrada, delegação do que
  só precisa da conclusão), porque o arquivo se declara contrato reutilizável. O concreto do
  projeto ficou no `OPENCODE.md`. Observação da sessão de amostra: 3 leituras, uma de 279
  linhas — abaixo do teto de 400 do `opencode.jsonc`, mas acima do critério de 200 linhas que
  esta tarefa previa; baixar o teto é decisão do pesquisador.
- [x] 2.2 Substituir o `CLAUDE.md` por ponteiro para o `AGENTS.md` e o `OPENCODE.md`, e criar
  o `OPENCODE.md` com o particular do OpenCode (perfis, change, sessões, handoff, subagentes).
  O OpenCode não lê `CLAUDE.md` quando existe `AGENTS.md`, então o arquivo novo é carregado por
  `instructions` no `opencode.jsonc`. Verificado: `grep -nE '\bAgent\b|haiku|sonnet'` nos três
  arquivos não acha resíduo, e o próprio OpenCode injetou o `OPENCODE.md` na sessão.
- [x] 2.3 Padronizar o handoff de etapa no `OPENCODE.md`: bloco de quatro linhas com etapa,
  última execução, pendências por `id` (`PDnn`) e próximo passo, montado a partir de
  `projeto panorama`. Verificado por leitura: o bloco tem menos de 15 linhas e cita as
  pendências pelo identificador.

## 3. Skills

- [x] 3.1 Registrar a linha de base: 20 skills, 184.104 bytes, 3.681 bytes de descrições,
  20 skills citadas no guia. A soma confere com o diretório antes de qualquer edição.
- [x] 3.2 Retirar de `executar-busca` o bloco de segurança duplicado, deixando a remissão ao
  `AGENTS.md` §9 e ao protocolo, §Fontes de informação. Verificado: `grep` mostra que a regra
  não se repete em nenhuma outra skill.
- [x] 3.3 Avaliar a divisão em `SKILL.md` + `referencia/` e **não dividir**, com a evidência:
  o catálogo trata todo subdiretório de `.agents/skills/` como skill, e um `referencia/`
  reprovaria `catalogo gerar` por skill sem frontmatter e órfã; `sondar-base` já tem 14,5 KB;
  o `estabelecer-controle-terminologico` não tem bloco separável (os §§1–7 são o
  procedimento); e a flexão de `adaptar-base` é usada em toda adaptação, não sob demanda.
- [x] 3.4 **Não fundir** `gerar-strings-de-busca` na principal: a fusão reverteria a decisão de
  2026-12-01, que manteve os onze critérios como unidade de julgamento para não inflar a skill
  principal. No lugar, cruzar as fronteiras: `sondar-base` passou a citar `executar-busca`
  (que já a citava), sem fundir passos.
- [x] 3.5 Conferir as descrições e **não encurtar**: as 20 já são de uma linha, com gatilho e
  escopo; somam 3.681 bytes, 0,2% do contexto por passo, e mexer nelas arrisca o acionamento
  sem ganho mensurável.

## 4. Specs

- [x] 4.1 Criar `openspec/specs/INDEX.md` com propósito, requisitos, cenários e tamanho por
  capacidade. Verificado: as 26 linhas batem com `openspec list --specs` e `openspec validate
  --specs` passa (26 de 26).
- [x] 4.2 Revisar, spec a spec, os cenários que só repetem um caso do autoteste. Executada
  sobre os 1.093: 96 citam o autoteste e 40 são contraprova pura (7,4 KB, 1,9% das specs;
  `revisao_cenarios.py`). Dessas, 28 estão em 13 requisitos feitos só de contraprova e
  ficariam sem cenário; as outras 12 nomeiam mutações distintas, e nenhum par tem conteúdo
  idêntico. **Zero removidos**: o critério não alcança nenhum cenário sem retirar contrato de
  cobertura. Medição no `design.md` (D8).
- [x] 4.3 Aplicar o mesmo critério às duas specs maiores (`validacao-terminologica`: 52
  requisitos, 160 cenários, 20 citam o autoteste, 16 contraprovas puras; `leitura-do-protocolo`:
  44, 138, 16, 3). Nelas, como nas demais, cada contraprova fixa uma mutação distinta, e 5
  requisitos de `validacao-terminologica` são só de contraprova. **Zero removidos.**
- [x] 4.4 Conferir que nenhum requisito foi perdido: sem poda, a contagem permanece 391
  requisitos e 1.093 cenários, e o índice concorda com as specs.

## 5. Registros e temporários

- [x] 5.1 Corrigir a introdução de `data/historico.md`, que citava `data/sondagens.json`;
  agora aponta `buscas/<sigla>/sondagens.toml`. Verificado: a única ocorrência restante de
  `data/sondagens.json` é o cenário de arquivo antigo da spec `sondagens-por-base`.
- [x] 5.2 Limpar `tmp/`: removidas 16 saídas antigas e 73 diretórios temporários vazios, mais
  o `__pycache__` — de 116 para 26 entradas. Conferido antes que nenhum arquivo citado fosse
  tocado; os CSV e MD de análise continuam. Removidos também, por decisão do pesquisador, os
  quatro scripts avulsos de migração (`aplica_transcricoes.py`, `converte_sensibilidade.py`,
  `migra_evidencia_termos.py`, `migra_transcricoes.py`), não citados por documento, código,
  spec ou pendência. Causa registrada: o autoteste cria um diretório com `tempfile.mkdtemp` e
  não o remove (`src/rsl/autoteste/avaliacao.py:885`), por isso a limpeza volta a se acumular
  até a correção.
- [x] 5.3 Conferir o `.gitignore`: `git check-ignore -v` confirma `tmp/`, `.env` e
  `.deep-copilot` ignorados.

## 6. Integração e medição

- [x] 6.1 Rodar uma vez `projeto autoteste`, `documentos conferir`, `dados conferir` e
  `catalogo gerar`; comparar os códigos de saída com os do estado anterior. Resultado:
  `autoteste` 6 PARCIAL (1.530 ok, 2 não executados) nos dois estados; `documentos` e `dados`
  4 PROTOCOLO_ILEGIVEL nos dois, pelos mesmos problemas de ERIC e BRAPCI; `catalogo` 0 nos
  dois. Tabela em `medicao.md`.
- [x] 6.2 Registrar a linha de base no relato da change, com a consulta repetível: a tabela e
  o script estão em `medicao.md` e `medicao.py`, com o recorte e o corte declarados.
- [ ] 6.3 Depois de uma semana de uso, repetir a medição e comparar: aceitar se passos por
  mensagem e tokens por passo caírem ao menos 20% e o p90 de latência cair ao menos 25%, sem
  sessão nova falhando por configuração.

## Workflow follow-up

- Arquivar a change depois da revisão do pesquisador; o arquivamento não altera spec, porque
  `skip_specs: true`.
- Abrir change próprio, com delta em `interface-de-comando` e `avaliacao-do-projeto`, para
  `projeto conferir`, `--resumo`, `--falhas` e `autoteste --bloco`, e para corrigir o vazamento
  de diretório temporário em `src/rsl/autoteste/avaliacao.py:885`.
- Levar ao pesquisador, se ele quiser, a remoção dos requisitos de contraprova do autoteste
  (13 requisitos que existem só para provar que uma mutação é detectada): é decisão de escopo
  e não foi tomada neste change. A poda de cenários foi revisada e não removeu nada (D8).
