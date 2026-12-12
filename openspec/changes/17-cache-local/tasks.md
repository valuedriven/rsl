# Tarefas

Pré-condição: changes `14-selecao-das-execucoes` e `16-autoteste-hermetico` arquivadas no `main`.

## 1. Configuração e marcador

- [ ] 1.1 Criar a branch `17-cache-local` e o worktree `../rsl-cache` a partir do `main`
      (OPENCODE.md, "Git das changes").
- [ ] 1.2 `config.toml`: chave `[temporarios] usar_cache = false`, com comentário. Leitura e
      validação booleana na configuração (onde `projeto validar --configuracao` confere
      `[temporarios]`), com CONFIGURACAO nomeando a chave; valor e origem em
      `projeto mostrar --configuracao`. Grupo `configuracao`. Cenários "Chave ausente" e
      "Valor inválido".
- [ ] 1.3 `integracoes/zotero/copia.py`: `le_marcador` aceita os campos opcionais
      `verificada_em` e `nao_verificada`; função que regrava só esses campos do marcador.
      Grupo `zotero`.
- [ ] 1.4 Rodar o autoteste completo e commitar o bloco.

## 2. Ponto único de acesso aos caches

- [ ] 2.1 Criar `src/rsl/cache.py`: caminho do instantâneo das sementes, da cópia e do
      marcador de cada execução e da resposta de metadados por fonte e DOI, todos resolvidos de
      `[temporarios]`; leitura e gravação delegadas aos módulos de integração, que continuam
      donos da forma dos arquivos. O modo (`usar_cache`) é lido aqui e só aqui.
- [ ] 2.2 Migrar para `cache.py`, sem mudar comportamento, os acessos diretos a
      `temporarios.zotero`, `temporarios.execucoes` e `temporarios.metadados` em `contexto.py`,
      `dominio/__init__.py`, `integracoes/zotero/copia.py`, `sincronizacao_sementes.py`,
      `busca/registro.py`, `busca/copias.py`, `relatorio.py` e `integracoes/metadados.py`
      (conferir com `grep -rn 'temporarios\.\(zotero\|execucoes\|metadados\)' src/rsl`). Os
      grupos existentes continuam passando.
- [ ] 2.3 Caso de autoteste da garantia, no molde de `autoteste/registros.py` e da D3 da change
      14: varre `src/rsl` (fora de `cache.py` e de `autoteste/`) e reprova acesso àqueles
      caminhos, nomeando arquivo e linha. Demonstrar que reprova reintroduzindo um acesso
      direto em `relatorio.py`; relatar no commit. Cenário "Leitura direta reintroduzida".
- [ ] 2.4 Rodar o autoteste completo e commitar o bloco.

## 3. Conferência sem download

- [ ] 3.1 `busca/copias.py`: extrair dos dois níveis uma função que compara cópia e marcador
      com o Zotero e devolve atual, obsoleta (com motivo) ou não verificada (sem resposta),
      sem baixar e sem nova tentativa. O caminho atual (download da divergente) passa a usá-la,
      sem mudar o comportamento. Grupo `busca`; os casos existentes de cópia conferida
      continuam passando.
- [ ] 3.2 Modo cache nas execuções, por `cache.py` e pelo `Registro` da change 14: com
      `usar_cache`, confere pela função de 3.1; atual → usa e grava `verificada_em`;
      obsoleta ou ausente → baixa pelo download existente antes do cálculo (falha → sai sem
      calcular, cópia e marcador intactos); sem resposta → usa a presente, grava
      `nao_verificada` e relata, ou sai DADOS nomeando `buscas obter` se ausente. Casos com
      cliente do Zotero em memória: "Cópia de execução atual", "Cópia ausente com Zotero
      disponível", "Download da renovação falha", "Zotero indisponível", "Zotero indisponível
      sem cópia".
- [ ] 3.3 Modo cache nas sementes, por `cache.py`: com `usar_cache`, parte do instantâneo,
      confere pela mesma função; obsoleto ou ausente → regrava pela etapa de cópia de
      `sementes sincronizar` (`integracoes/zotero/copia.py`, `copia`), sem as etapas
      encadeadas; sem resposta → usa o presente, relatado não verificado. `--copia` sem o modo
      continua sem rede. Grupo `sementes`. Cenário "Instantâneo obsoleto renovado".
- [ ] 3.4 Demonstrar que os casos de 3.2 e 3.3 reprovam com a renovação desligada (o cálculo
      sobre a cópia obsoleta tem de ser detectado); relatar no commit. Rodar o autoteste
      completo e commitar o bloco.

## 4. Metadados e panorama

- [ ] 4.1 `integracoes/metadados.py`, `grava_resultado` (pelo caminho de `cache.py`): grava
      `<nome>.consulta` com a data e hora; leitura da data, desconhecida sem o arquivo; sem
      obsolescência e cache primeiro nos dois modos. Grupo `zotero` (casos de metadados).
      Cenários "Resposta nova", "Resposta anterior" e "Resposta antiga no modo padrão".
- [ ] 4.2 Panorama (`projeto mostrar` e `--falhas`): lista as cópias com marcador
      `nao_verificada`, sem acessar o Zotero, com a data da última verificação e o comando que
      renova. Grupo `avaliacao`. Cenário "Não verificada no panorama".
- [ ] 4.3 README ("Leitura viva, `--copia`, `--rebaixar` e complemento") e o comentário de
      `[temporarios]` no `config.toml`: o modo cache (conferência, renovação da obsoleta, uso
      não verificado sem o Zotero), os metadados sem obsolescência e o ponto único.
- [ ] 4.4 Rodar o autoteste completo e commitar o bloco.

## 5. Autoteste pelo caminho do cache

- [ ] 5.1 `autoteste/__init__.py` e `autoteste/sinteticos.py` (da change 16): o contexto-base
      passa a `usar_cache = true` sobre a pasta temporária do processo, onde os sintéticos já
      estão no formato do cache real, com cliente do Zotero em memória; retirar a injeção da
      coleção por `com_zotero` na base. Os casos leem sementes, cópias e metadados por
      `cache.py`. Cenário "Base do autoteste em modo cache".
- [ ] 5.2 Conferir que os casos de independência da change 16 continuam reprovando quando a
      leitura de dado real volta, agora pelo caminho do cache; relatar no commit.
- [ ] 5.3 Rodar o autoteste completo, com `--tempo`, e commitar o bloco.

## Workflow follow-up

- Arquivar (sync das specs `cache-local`, `acesso-ao-zotero`, `metadados-das-sementes`;
  merge no `main`; exclusão do worktree e da branch).
