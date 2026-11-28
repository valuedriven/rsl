# Tasks

Nenhuma tarefa acessa a rede nem o Zotero: a migração move os arquivos existentes, sem nova
consulta. Esta change não gera entrada em `data/historico.md`.

## 1. Linha de base

- [x] 1.1 Antes de qualquer alteração, guardar em `tmp/linha_de_base/` a saída de `python3 -m rsl aderencia medir` e de `python3 -m rsl projeto pendencias` com a configuração e os arquivos atuais. Verificação: os dois arquivos existem e não estão vazios.

## 2. Configuração: caches das sementes dentro de `[dados] temporarios`

- [x] 2.1 Acrescentar `metadados` e `restauracao` ao `ESQUEMA` de `src/rsl/config.py` e ao `config.toml` (`metadados = "tmp/metadados"`, `restauracao = "tmp/restauracao"`, com os comentários), e mudar `[dados] zotero` para `"tmp/zotero_sementes.json"`, atualizando o comentário da chave; na mesma tarefa, mover `data/zotero_sementes.json` para `tmp/zotero_sementes.json` (D1), para que nenhuma tarefa seguinte rode sem cópia. Verificação: `python3 -m rsl configuracao mostrar` exibe as três com a origem, e `python3 -m rsl aderencia medir` lê a cópia do caminho novo.
- [x] 2.2 Generalizar `config._temporarios` para a lista `execucoes`, `zotero`, `metadados`, `restauracao`, com a mensagem nomeando a chave (D4). Verificação: casos novos em `autoteste/configuracao.py`, um por chave fora de `temporarios`, cada um reprovando com CONFIGURACAO com a mutação e passando sem ela; o caso existente de `execucoes` continua passando.

## 3. Respostas da OpenAlex e do Crossref no cache

- [x] 3.1 Em `src/rsl/metadados.py`, `pasta()` passa a derivar de `[dados] metadados`; mover as constantes de subpasta para `metadados.py` (saem de `dados.py`). Atualizar a docstring e a ajuda de `sementes metadados` em `__main__.py`. Na mesma tarefa, mover `data/evidencia/openalex/` e `data/evidencia/crossref/` para `tmp/metadados/` (D2), sem nova consulta. Verificação: autoteste de `sementes metadados` (servidor simulado) grava em `<metadados>/openalex/` de uma configuração temporária, e nada em `[dados] evidencia`.
- [x] 3.2 Pendências da OpenAlex só com cache (D2): em `metadados.pendencias`, sem resultado da OpenAlex de semente nenhuma, não relatar as pendências que dependem dela. Verificação: caso de autoteste com cache vazio (nenhuma pendência da OpenAlex) e caso com uma resposta gravada (as demais sementes aparecem "sem resposta da OpenAlex"); o segundo reprova se a regra for aplicada sempre.
- [x] 3.3 `sementes completar` sem nenhuma resposta no cache relata a falta, indica `sementes metadados` e não grava, ainda que com `--gravar`. Verificação: caso de autoteste com servidor simulado que conta zero pedidos de escrita.
- [x] 3.4 Emenda: sem cache, `sementes completar --retirar <DOI> --gravar` retira o item da coleção, relatando a falta das respostas; resumo e palavras-chave continuam sem gravação. Verificação: caso de autoteste com servidor simulado em que, sem cache, só o item retirado muda (sai da coleção) e o ponto de restauração é criado; reprova se a recusa total voltar.

## 4. Ponto de restauração no cache

- [x] 4.1 `zotero.ponto_de_restauracao` grava em `[dados] restauracao`; sai `SUBPASTA_RESTAURACAO`; apagar `data/evidencia/zotero/` (D4). Verificação: o caso existente "ponto de restauração guardado antes da primeira gravação" em `autoteste/zotero.py` passa a procurar em `[dados] restauracao`, e um caso confirma que plano vazio ou sem `--gravar` não cria arquivo.

## 5. Regra da evidência de semente retirada removida

- [x] 5.1 Retirar de `src/rsl/dados.py` `problemas_evidencia`, `_evidencia_por_doi` e `SUBPASTA_REFERENCIAS`, e a chamada em `conferir_dados`; atualizar a docstring do módulo se ela citar a regra; apagar `data/evidencia/referencias/` (D3). Verificação: `grep -rn "problemas_evidencia\|SUBPASTA_REFERENCIAS\|SUBPASTA_RESTAURACAO" src/` vazio.
- [x] 5.2 Retirar de `autoteste/sementes.py` os casos da evidência de semente retirada (referencias/, openalex/, crossref/). Verificação: `python3 -m rsl projeto autoteste` sem falha e sem caso que cite `referencias`.

## 6. Conferência da migração

- [x] 6.1 Conferir que `data/evidencia` não tem mais `openalex/`, `crossref/`, `referencias/` nem `zotero/`, que `git status` mostra os arquivos como removidos e que `git check-ignore tmp/zotero_sementes.json` responde o caminho. Verificação: as três saídas conferidas.
- [x] 6.2 Rodar de novo `aderencia medir` e `projeto pendencias`. Verificação: as saídas são iguais às de 1.1, exceto as linhas de caminho e data da cópia; `python3 -m rsl dados conferir` aprova.

## 7. Skill e documentação

- [x] 7.1 Na skill `.agents/skills/definir-conjunto-semente/SKILL.md`, passo 2 da retirada: não há evidência de semente a remover nem a renomear; o cache em `tmp/` não se confere. Revisar as menções a `data/evidencia/` e à conferência registrada em `referencias/` (seção 3). Verificação: `grep -n "evidencia\|SEn_" .agents/skills/definir-conjunto-semente/SKILL.md` só traz o que vale depois da change.
- [x] 7.1a Na skill `.agents/skills/conferir-referencia/SKILL.md`, alinhar a exceção do conjunto-semente a D3: a conferência é a declaração do pesquisador (`verificacao = true`), sem evidência gravada nem registro de onde e como se conferiu; conferência feita pelo agente, a pedido, é relatada campo a campo, sem gravar a resposta. Verificação: a skill não manda gravar evidência de semente.
- [x] 7.2 No `README.md`, tirar do mapa as linhas de `data/evidencia/referencias/`, `openalex/`, `zotero/` e `data/zotero_sementes.json`, acrescentar as de `[dados] zotero`, `[dados] metadados` e `[dados] restauracao` em `tmp/`, e reescrever o parágrafo que diz que a cópia e as respostas são "versionadas para que os comandos funcionem sem rede". Verificação: o texto cita só chaves que `configuracao mostrar` exibe.
- [x] 7.3 Em `docs/procedimentos.md` (fonte do catálogo), trocar `[dados] evidencia`/openalex/ por `[dados] metadados`, e regenerar com `python3 -m rsl catalogo gerar --gravar`. Verificação: `python3 -m rsl documentos conferir` aprova e `docs/catalogo_de_apoio.md` não cita `evidencia/openalex`.

## 8. Integração

- [x] 8.1 `python3 -m rsl projeto autoteste`, `python3 -m rsl documentos conferir`, `python3 -m rsl dados conferir` e `openspec validate fluxo-das-sementes --strict`. Verificação: todos aprovam; falha é corrigida na causa, sem afrouxar verificação.

## Workflow follow-up

- Verificar a change (`openspec-verify-change`) e arquivá-la, sincronizando `metadados-das-sementes` e `leitura-do-protocolo`.
- Commit pelo pesquisador.
- Revalidar `fluxo-da-execucao-de-busca` e `recursos-das-sondagens` contra a regra única dos caches em `[dados] temporarios` (D4).
