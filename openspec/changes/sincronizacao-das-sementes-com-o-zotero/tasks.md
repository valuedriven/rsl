# Tasks

## 1. Linha de base e verificação da busca por DOI

- [x] 1.1 Antes de qualquer código, rodar `python3 -m rsl catalogo gerar`, `python3 -m rsl documentos conferir` e `python3 -m rsl projeto autoteste` e anotar, na conversa, as reprovações já existentes. Verificar que a linha de base ficou registrada para comparar com a da tarefa 5.2
- [x] 1.2 Conferir D2 com uma consulta única pela via de `[zotero] acesso`: `GET {biblioteca}/items/top?q=<DOI>&qmode=everything`, com o DOI de uma semente da coleção. Sem nova tentativa, e parada diante de erro, limite ou pedido de espera. Verificar que a resposta traz o item de DOI igual ao normalizado. Se não trouxer, parar e levar ao pesquisador as alternativas, sem implementar a busca. O resultado fica na conversa, não no histórico

## 2. Leitura e plano

- [x] 2.1 Em `src/rsl/leitura.py`, separar a leitura validada das sementes (esquema, siglas, facetas) do casamento com a cópia, mantendo `ctx.protocolo()` com os dois (D1). Verificar que `documentos conferir` e `projeto autoteste` dão o mesmo resultado da linha de base
- [x] 2.2 Em `src/rsl/zotero.py`, montar o plano da sincronização (acrescentar, criar, retirar, pendência) a partir das sementes lidas, da coleção lida e da busca por DOI na biblioteca, com o filtro pelo DOI normalizado e a pendência para mais de um item (D2, D4). Acrescentar casos ao autoteste do Zotero, com servidor simulado, e verificar que reprovam quando o defeito é injetado: a busca que devolve outro DOI conta como achado; dois itens com o DOI escolhem um; o item sem DOI fica fora da retirada
- [x] 2.3 Em `src/rsl/metadados.py` e `src/rsl/zotero.py`, montar o item novo pelo Crossref e, na falta, pela OpenAlex, com o mapeamento de tipos e os campos admitidos por tipo, gravando a resposta no cache (D3). Acrescentar casos ao autoteste e verificar que reprovam o defeito injetado: o registro sem ano gera item; o 404 do Crossref não consulta a OpenAlex; o erro 500 do Crossref consulta a OpenAlex

## 3. Gravação

- [x] 3.1 Gravar o plano com ponto de restauração, item a item e na ordem acrescentar → criar → retirar (D4, D5), com `POST` de criação de um item por pedido e `PATCH` de `collections` com controle de versão. Acrescentar casos ao autoteste e verificar que reprovam o defeito injetado: o ensaio que faz pedido de escrita; a retirada que tira o item de outra coleção ou usa `DELETE`; o conflito que não interrompe; o ponto de restauração criado sem nada a gravar

## 4. Subcomando e encadeamento

- [x] 4.1 Registrar `sementes sincronizar [--gravar] [--sementes CAMINHO]` em `src/rsl/__main__.py`, com ajuda que nomeia as etapas encadeadas e diz que sem `--gravar` nada se grava no Zotero nem na cópia, e o aviso de D8. Verificar com `python3 -m rsl sementes sincronizar -h` e com `python3 -m rsl sementes sincronizar --sementes nao_existe.toml`, que deve sair com DADOS e nenhum pedido
- [x] 4.2 Encadear, com `--gravar`, `copiar` → `metadados` → `metadados --fonte crossref` → `completar --gravar`, com contexto novo depois da cópia, o mesmo arquivo de sementes e a parada na primeira falha, nomeando a etapa (D7). A semente pendente sai com DADOS antes de `metadados`. Acrescentar casos ao autoteste e verificar que reprovam o defeito injetado: a etapa que roda depois de uma falha; o `metadados` que roda com pendência; o `--sementes` que não chega às etapas encadeadas
- [x] 4.3 Verificar que o arquivo de sementes fora do esquema sai com PROTOCOLO_ILEGIVEL sem pedido ao Zotero, por caso do autoteste que reprova quando um pedido é feito

## 5. Documentação e conferências

- [x] 5.1 Atualizar o passo "Definir conjunto semente" de `docs/procedimentos.md` (script principal `sementes sincronizar` e a linha "Ordem"), a skill `definir-conjunto-semente` §4 (arquivo de sementes primeiro, depois `sementes sincronizar`, a conferência do item criado e por fim `verificacao`), o `README.md` e as menções a "sincronizar o Zotero" (D9). Verificar com `grep -rn "sincronizar o Zotero"` em `README.md`, `docs/` e `.agents/` que não resta menção ambígua
- [x] 5.2 Rodar `python3 -m rsl catalogo gerar` (ensaio) e explicar a diferença antes de gravar. Depois, rodar `python3 -m rsl catalogo gerar --gravar`, `python3 -m rsl documentos conferir`, `python3 -m rsl projeto autoteste` e `openspec validate sincronizacao-das-sementes-com-o-zotero --strict`. Verificar que as reprovações são só as da linha de base de 1.1
- [x] 5.3 Ensaio real, sem `--gravar`: `python3 -m rsl sementes sincronizar`. Mostrar o plano ao pesquisador, sem rodar `--gravar`, que é decisão dele. Verificar que a cópia em `[dados] zotero` não mudou (comparação do arquivo antes e depois)

## 6. Ponto de entrada único

- [x] 6.1 Retirar `sementes copiar`, `sementes metadados` e `sementes completar` do CLI, com `completar --retirar` e `metadados --todas`, mantendo as funções como etapas de `sementes sincronizar --gravar`, com nomes descritivos; as mensagens que indicavam esses subcomandos passam a indicar `sementes sincronizar --gravar` (D10). Verificar que os três saem com USO no autoteste dos nomes antigos e que a contraprova `sementes sincronizar` é aceita
- [x] 6.2 Reduzir o passo "Definir conjunto semente" do guia a `sementes sincronizar` (status) e `sementes sincronizar --gravar` (efetiva), e acertar README, skills `definir-conjunto-semente` e `conferir-referencia` e o bloco do catálogo. Verificar com `grep` que nenhum documento cita os três como comando e que `catalogo gerar` sai OK
- [x] 6.3 Deltas MODIFIED/REMOVED dos requisitos que citam os três em `metadados-das-sementes`, `acesso-ao-zotero`, `interface-de-comando`, `leitura-do-protocolo`, `derivacao-das-expressoes` e `analise-da-sensibilidade`. Verificar que todo requisito da spec principal que os cita tem delta e que `openspec validate --strict` aprova
- [x] 6.4 Rodar o grupo de sincronização e a injeção dos defeitos, o autoteste completo sobre cópia sintética e `documentos conferir`. Verificar que as reprovações são só as da linha de base e as do arranjo sintético já explicadas

## Workflow follow-up

- O pesquisador roda `sementes sincronizar --gravar` depois de revisar o plano.
- Arquivar a change depois da revisão do pesquisador (`openspec archive`).
