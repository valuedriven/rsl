# Tasks

## 1. Configuração

- [x] 1.1 Em `src/rsl/config.py`, trocar `ESQUEMA["zotero"]` para `("seeds_library",
      "seeds_collection", "acesso", "search_library", "search_collection")`, esvaziar
      `OPCIONAIS` e acrescentar a `RETIRADAS` as três chaves antigas (`zotero.biblioteca`,
      `zotero.colecao`, `zotero.library`), cada uma com a mensagem "renomeada para `[zotero]
      <novo>`; renomeá-la, mantendo o valor". Verificação: `python3 -m rsl configuracao
      mostrar` reprova um `config.toml` com as chaves antigas nomeando o novo nome, e o
      autoteste percorre `RETIRADAS` com os três casos.

- [x] 1.2 Ainda em `config.py`, apertar a validação: biblioteca só em `^(groups|users)/\d+$`
      (o endereço do site deixa de valer) e coleção só em `^[A-Z0-9]{8}$`; ajustar
      `biblioteca_zotero` para só conferir a forma, sem normalizar endereço. Verificação:
      `valida()` reprova `zotero.search_library = "https://www.zotero.org/groups/6781444/x"`
      e `zotero.search_collection = "buscas"`, nomeando a chave em cada caso.

- [x] 1.3 Trocar os acessores: `biblioteca()` usa `zotero.seeds_library` por padrão, e
      `buscas()` devolve `(search_library, search_collection)` sem padrão para outra
      biblioteca e sem `exige()`. Verificação: autoteste confirma que falta de
      `search_library` reprova a carga (não só o uso) e que `buscas()` não cai na biblioteca
      das sementes.

- [x] 1.4 Renomear as chaves no `config.toml` e reescrever os comentários da seção `[zotero]`
      (as sementes por `seeds_*`, as buscas por `search_*`, coleção sempre como chave, sem
      menção a procura por nome nem a padrão). Verificação: `python3 -m rsl configuracao
      mostrar` exibe as quatro chaves com a origem, e a carga não acusa chave desconhecida.

## 2. Acesso ao Zotero

- [x] 2.1 Em `src/rsl/zotero.py`, criar a conferência de existência que lê
      `/<biblioteca>/collections/<chave>`: 404 sai com DADOS nomeando biblioteca e chave;
      para a coleção das buscas, `parentCollection` preenchido sai com DADOS dizendo que ela
      fica na raiz. Verificação: autoteste simula 404 e chave de subcoleção, e cada caso sai
      com DADOS sem criar nada.

- [x] 2.2 Fazer `colecao_das_buscas()` devolver a chave direto de `buscas()`, sem
      `subcolecoes()`/`localiza()` na raiz, chamando a conferência de 2.1. Verificação: com a
      chave `GSHTCVXN` de `groups/6781444`, o cliente recebe um único GET da coleção, e não a
      listagem da raiz.

- [x] 2.3 Usar a mesma conferência em `_configurado()`, antes de `le_colecao`, para as
      sementes; `copia()` passa o cliente. Verificação: autoteste com a via local e chave
      inexistente sai com DADOS e não grava cópia vazia.

## 3. Relato e autoteste

- [x] 3.1 Atualizar `src/rsl/relatorio.py`: as linhas do panorama que imprimem biblioteca,
      coleção e origem das buscas passam a nomear `seeds_*`/`search_*` e a não mencionar o
      padrão da biblioteca nem a procura por nome. Verificação: `python3 -m rsl configuracao
      mostrar` não cita `[zotero] biblioteca`, `[zotero] colecao` nem `[zotero] library`.

- [x] 3.2 Em `src/rsl/autoteste/configuracao.py`, trocar as chaves e inverter os casos:
      endereço do site deixa de valer (vira `testa`), nome no lugar da chave reprova, chave
      obrigatória ausente reprova a carga, e some o teste de "coleção das buscas ausente não
      reprova a carga". Verificação: `python3 -m rsl projeto autoteste` passa.

- [x] 3.3 Em `src/rsl/autoteste/zotero.py`, ajustar os casos da coleção das buscas para a
      chave e para a conferência de existência, inclusive a recusa de chave de subcoleção.
      Verificação: `python3 -m rsl projeto autoteste` passa.

- [x] 3.4 Provar que os casos novos reprovam o comportamento antigo: com o código de
      `config.py` e `zotero.py` anterior à mudança, o autoteste falha nos casos de endereço
      aceito, nome como chave, padrão da biblioteca e coleção ausente. Verificação: registrar
      no relato da execução quais casos falharam no código antigo.

## 4. Leitura

- [x] 4.1 Atualizar `README.md` (parágrafos das coleções das sementes e das buscas) e
      `docs/procedimentos.md` onde a seção `[zotero]` é descrita. Verificação: nenhuma
      ocorrência de `[zotero] biblioteca`, `[zotero] colecao`, `[zotero] library` ou de
      "endereço da biblioteca" nos dois arquivos.

- [x] 4.2 Conferir as skills que citam `[zotero]` (`definir-conjunto-semente`,
      `conferir-referencia`, `controlar-duplicatas`) e ajustar o que nomear chave antiga.
      Verificação: `grep -rn "biblioteca\|colecao\|library" .agents/skills` só encontra as
      formas novas.

## 5. Verificação integrada

- [x] 5.1 Rodar `python3 -m rsl projeto autoteste` e `python3 -m rsl documentos conferir` na
      configuração do projeto; conferir que `python3 -m rsl configuracao mostrar` descreve as
      quatro chaves e as duas bibliotecas distintas. Verificação: saída OK nos três.

- [x] 5.2 Contra o Zotero local, executar `sementes copiar` e um subcomando que só lê a
      coleção das buscas; conferir que cada um faz os pedidos da via `local` e resolve as
      coleções pelas chaves. Verificação: relato nomeia `groups/5969244`/`V2C73IKE` e
      `groups/6781444`/`GSHTCVXN`, sem listagem da raiz.

## Workflow follow-up

- Arquivar a change com `openspec archive ids-do-zotero-na-configuracao` depois de aplicada e
  verificada.
