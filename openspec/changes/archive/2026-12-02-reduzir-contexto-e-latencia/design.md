# Design

## Context

O projeto não tinha configuração própria do OpenCode: valia o
`~/.config/opencode/opencode.jsonc` global, de 436 kB, com cerca de 1.659 entradas de modelo
no catálogo — quase todas do OmniRoute —, e a sessão rodava em
`opencode-go/deepseek-v4.1-flash`.

A motivação vem da medição registrada em
`../../medir-uso-depois-do-ajuste/medicao.md`: cerca de
160 mil tokens por passo
(98% de cache), cerca de 36 passos por mensagem, mais de 300 passos acima de 60 s e cerca de
240 minutos de `projeto autoteste` em quase 200 execuções. A tabela, o recorte e a consulta
repetível estão naquele arquivo.

A regra do projeto separa mudança de comportamento (change com delta de spec) de renomeação,
documentação, ferramenta e configuração (edição direta). Este change é da segunda natureza:
não altera `src/rsl/`. Ver `proposal.md` para a motivação.

## Goals / Non-Goals

**Goals:**

- Reduzir tokens por passo, passos por mensagem e latência p50/p90, sem tocar no método.
- Deixar o equilíbrio entre rapidez e economia **configurável**, com um perfil padrão.
- Podar o que só consome contexto: skills, cenários de spec, restos em `tmp/`.
- Manter rastreabilidade: toda alteração reversível por git e verificável pelo autoteste.

**Non-Goals:**

- Mudar comportamento da CLI (fica para change próprio, com delta de spec).
- Alterar protocolo, critérios, strings ou qualquer decisão científica.
- Apagar registro (`data/`), histórico ou pendências.
- Escolher modelo pago; o perfil rápido fica como opção documentada.

## Decisions

### D1. Configuração no projeto, não no global

Criar `opencode.jsonc` na raiz, com o modelo do projeto, os limites, os agentes e o
`OPENCODE.md` em `instructions`. O global ficou mínimo: só o `$schema` e o registro de que o
OmniRoute está desativado, com o backup ao lado. Alternativa: editar o global — rejeitada,
porque mistura projetos e não é reproduzível.

### D2. Três perfis, com o equilíbrio como padrão

| Perfil | Contexto | Saída de ferramenta | Timeout | Raciocínio |
| --- | --- | --- | --- | --- |
| `equilibrio` (padrão) | 200k | 400 linhas / 16 KB | 180 s | padrão do modelo |
| `rapido` | 120k | 300 linhas / 12 KB | 120 s | baixo, se houver variante |
| `economico` | 80k | 200 linhas / 8 KB | 180 s | padrão do modelo |

O perfil é um conjunto de valores no `opencode.jsonc`, não um mecanismo novo: a troca é
editar os quatro valores marcados com `perfil:` e rodar `opencode reload`. O padrão é
`equilibrio`. Os três perfis foram carregados pelo OpenCode em diretório de teste, sem erro e
com o modelo preservado.

Alternativa: um perfil só — rejeitada; o pedido é permitir configurar. Alternativa: blocos
comentados completos — rejeitada; descomentar um bloco ao lado do ativo produz chave
duplicada, e o JSONC aceita a última em silêncio.

### D3. Teto de contexto explícito

Declarar `limit.input` de 200k no modelo do projeto, mesmo que o modelo suporte mais. O teto
força a compactação antes de o contexto ficar lento e degradado; a compactação mantém 20k
tokens recentes. Alternativa: confiar no limite do catálogo (1M) — rejeitada: foi o que
produziu sessões de 500k e 800k.

### D4. Timeout curto no provedor

`settings.timeout: 180000` e `settings.chunkTimeout: 60000`. O padrão do DeepSeek é 10 min de
cabeçalho, 15 min entre chunks e até 3 retentativas; foi o que produziu caudas de horas.
Alternativa: desligar timeout — rejeitada: mascara falha de rede.

### D5. Sessão por etapa, com handoff

Uma sessão por etapa (proposta, apply, verificação, arquivamento, execução da busca). O
handoff é curto: a saída de `projeto panorama` e as pendências abertas, não o histórico da
conversa. Chamadas independentes vão no mesmo passo; leitura de arquivo usa `offset`/`limit`
e `grep`/`sed`; saída longa vai para `/tmp` e volta filtrada.

Alternativa: continuar a sessão e compactar — rejeitada: a compactação também custa e perde
detalhe.

### D6. Subagente para varredura

`explore` para mapear arquivos e responder pergunta delimitada; `general` para execução
mecânica já especificada; a sessão principal fica com decisão e interpretação. Os dois usam o
modelo do projeto, declarado no `opencode.jsonc`, e a escolha foi provada: apontando o
`explore` para outro modelo, a sessão-filha nasceu com ele.

O `CLAUDE.md` mandava usar `Agent`, `haiku` e `sonnet`, que são do Claude Code. O OpenCode não
lê o `CLAUDE.md` quando existe `AGENTS.md`; por isso o particular do OpenCode foi para
`OPENCODE.md`, carregado por `instructions` no `opencode.jsonc`, e o `CLAUDE.md` ficou como
ponteiro para quem abrir o repositório no Claude Code. Alternativa: escrever o particular no
próprio `CLAUDE.md` — rejeitada; o arquivo não seria lido, e a configuração valeria no papel.

### D7. Poda de skills: só onde há evidência

Medido: 20 skills, 184 KB no total, 26 carregamentos em 73 sessões, e 3,7 KB de descrições no
prompt fixo. Skill não é o dreno — o que se fez foi o que tem fundamento:

- **Fonte única da segurança:** o bloco de regras de acesso de `executar-busca` repetia o
  `AGENTS.md` §9 e o protocolo; a skill passou a remeter aos dois.
- **Fronteira explícita:** `sondar-base` passou a citar `executar-busca` (que já a citava),
  sem fundir passos.
- **Descrições:** as 20 já são de uma linha, com gatilho e escopo; 3,7 KB é 0,2% do contexto
  por passo, e encurtá-las não paga o risco de piorar o acionamento.

Descartado com medida:

- **Dividir em `SKILL.md` + `referencia/`.** O catálogo trata **todo subdiretório** de
  `.agents/skills/` como skill: `referencia/` reprovaria `catalogo gerar` por skill sem
  frontmatter e órfã. Além disso, `sondar-base` já tem 14,5 KB (abaixo do limiar), o
  `estabelecer-controle-terminologico` não tem bloco separável — os §§1–7 são o procedimento —
  e a flexão de `adaptar-base` é usada em **toda** adaptação, não é consulta esporádica.
- **Fundir `gerar-strings-de-busca` na principal.** Reverte a decisão de 2026-12-01
  (`data/historico.md`), que manteve os onze critérios como unidade de julgamento justamente
  para não inflar a skill principal. Preservada; a spec `catalogo-de-apoio` a usa como exemplo
  de subordinada.

### D8. Specs: índice e revisão de cenários que não removeu nada

Medido: 26 specs, 408,6 kB, 391 requisitos, 1.093 cenários; 19 títulos de cenário repetidos,
todos em requisitos diferentes e com corpos diferentes; **zero** bloco de cenário idêntico e
**zero** requisito duplicado. Amostra das duas maiores: cada cenário fixa uma condição
distinta (plural sem maioria, caixa sem maioria, hífen divergente…), não uma repetição do
autoteste. Podar seria retirar contrato, não ruído.

A revisão spec a spec foi autorizada depois e executada sobre os 1.093 cenários:

- 96 citam o autoteste; 40 são contraprova pura, isto é, o **THEN** só diz que o autoteste
  ou o caso falha quando a regra é desligada (7,4 KB, 1,9% das specs; `revisao_cenarios.py`).
- Dessas 40, **28 estão em 13 requisitos feitos só de contraprova** (`Autoteste prova o
  adaptador`, `… a análise`, `… a anatomia`, `… o engine`, `… a sincronização`, `… a trava e
  a versão`, entre outros). Removê-las deixaria o requisito sem cenário, ou exigiria remover
  o requisito — proibido neste change.
- As 12 restantes estão em requisitos que têm outros cenários, mas cada uma nomeia uma
  mutação distinta; retirar umas e manter outras seria arbitrário e apagaria a garantia de
  que o defeito não volta em silêncio.
- Nenhum par tem conteúdo idêntico: cinco pares passam de Jaccard 0,8 e todos fixam
  condições distintas (chaves de configuração diferentes, lados opostos do limiar,
  recomendação contra sugestão).

Resultado: **zero cenários removidos**. O critério era retirar o que só repete caso do
autoteste; o que existe são contraprovas, que são o contrato dos requisitos de cobertura. O
ganho máximo possível (7,4 KB) não paga o risco.

Entregue: `openspec/specs/INDEX.md`, com propósito, requisitos, cenários e tamanho por
capacidade, para abrir só a spec que a mudança toca (`openspec show <cap> --no-scenarios`).

### D9. Higiene de registros e temporários

- Corrigida a introdução de `data/historico.md`, que citava `data/sondagens.json`; agora
  aponta `buscas/<sigla>/sondagens.toml`.
- Apagados de `tmp/` as saídas antigas (`autoteste*.txt`, `avaliar*.txt`, `cascata*.txt`,
  `catalogo.txt`, `panorama_final.txt`), os 73 diretórios temporários vazios e o
  `__pycache__`: de 116 para 26 entradas. Nada citado foi tocado — os CSV e MD de análise
  continuam, porque o `README.md`, as specs e as pendências os referenciam.
- Removidos os quatro scripts avulsos (`aplica_transcricoes.py`,
  `converte_sensibilidade.py`, `migra_evidencia_termos.py`, `migra_transcricoes.py`) por
  decisão do pesquisador: a migração já foi feita e eles não são citados por documento,
  código, spec ou pendência. Não estavam no git, por isso a remoção não tem desfazer pelo
  repositório. Com isso, `tmp/` fica com **22 entradas**.
- **A causa da sujeira fica registrada:** `src/rsl/autoteste/avaliacao.py:885` cria um
  diretório com `tempfile.mkdtemp(dir=...)` e não o remove, então cada execução do autoteste
  deixa um `tmp/tmpXXXXXXXX` vazio. É defeito de código, fora do escopo deste change; a
  limpeza de hoje volta a se acumular até ele ser corrigido.

### D10. Medição antes/depois

Ficou em change própria, `medir-uso-depois-do-ajuste`, junto do script (`medicao.py`) e da
tabela (`medicao.md`). Dois motivos: a comparação só existe depois de uma semana de uso, e o
script precisa medir cada período em separado — a primeira versão filtrava sessão pelo corte e
não tinha modo "depois". Critério de aceite, lá: passos por mensagem e tokens por passo caem
ao menos 20%, o p90 de latência cai ao menos 25% e nenhuma sessão falha por configuração.

## Risks / Trade-offs

- **Teto de 200k truncar tarefa longa** → sessão por etapa e handoff; subir o teto só para a
  tarefa que precise.
- **Raciocínio baixo piorar decisão** → perfil padrão mantém o esforço do modelo; só o
  `rapido` baixa, e decisão científica não roda nele.
- **Poda de spec remover contrato** → revisada spec a spec e não se podou: o que parecia
  repetição são contraprovas, que são o contrato dos requisitos de cobertura (D8); remover os
  requisitos seria decisão de escopo do pesquisador.
- **Poda de skill quebrar citação do catálogo** → `catalogo gerar` roda depois de cada lote.
- **Desativar o OmniRoute afetar outro projeto** → a configuração é global; a única outra
  referência encontrada é `devai/apm_modules/valuedriven/devai/opencode.json`, cópia vendorizada
  de um módulo, não configuração ativa; a reativação é restaurar o backup.
- **Variante inexistente no modelo** → conferir em `/models`; sem variante, o perfil usa o
  padrão e a diferença fica documentada.
- **Fila do provedor dominar a latência** → medir separadamente; se for o caso, o perfil
  `rapido` passa a apontar para modelo pago, por decisão do pesquisador.

## Migration Plan

1. O estado anterior é o commit `f53b49d`. A mudança foi commitada em `5a1d904` (configuração,
   instruções, skills e índice) e `2d59201` (revisão de cenários, design, tarefas e o script de
   revisão); a remoção dos scripts de `tmp/` não entra no git porque `tmp/` é ignorado.
2. Criado `opencode.jsonc` com o perfil `equilibrio`; OmniRoute desativado no global.
3. Atualizados `AGENTS.md`, `CLAUDE.md` e `OPENCODE.md`; ajustadas as skills; criado o índice
   das specs; corrigido o histórico; limpo `tmp/`.
4. Rodados `projeto autoteste`, `documentos conferir`, `dados conferir` e `catalogo gerar`,
   com o mesmo estado anterior como comparação (worktree em `f53b49d`).
5. A medição de uma semana e o eventual ajuste do perfil ficaram na change
   `medir-uso-depois-do-ajuste`.

Reversão: `git checkout -- <arquivos>` e remover os novos (`opencode.jsonc`, `OPENCODE.md`,
`openspec/specs/INDEX.md`, a pasta da change); restaurar o global pelo backup
`opencode.jsonc.bak-2026-12-02`.

## Open Questions

- Qual modelo pago usar no perfil `rapido`, se a fila do gratuito dominar? Decide-se depois da
  medição, na change `medir-uso-depois-do-ajuste`; não muda o desenho.
- As variantes de esforço do `deepseek-v4.1-flash` estão disponíveis? Confere-se em
  `/models`; sem elas, o perfil mantém o padrão.
