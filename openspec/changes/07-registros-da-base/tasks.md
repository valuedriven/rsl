# Tasks

Pré-condição: a 06 arquivada no `main`. Ordem recomendada: 07 e 08 (em paralelo), depois 09,
depois 10. Não se toca `gestao/decisoes_metodologicas.md`.

## 1. Preparação

- [ ] 1.1 Branch `07-registros-da-base` e worktree `../rsl-registros`, criados a partir do
      `main` (`OPENCODE.md`, "Git das changes").
      - Refazer o inventário do Contexto do design no código que a 06 deixou, com `grep` por
        `arquivo_da_base`, `temporarios.execucoes`, `registros_lidos`, `"expurgada"` e pelos
        nomes do vocabulário. Atualizar o design se algo tiver mudado.
      - Confirmar com `grep` que `dados.le_json`, `dados.exige_json` e `dados.le_registro`
        não têm chamador.
      - Aprovar o `autoteste executar` como linha de base.
      - Guardar em `tmp/` as saídas de referência da conferência das buscas, da conferência
        do corpus, das pendências e das contagens do corpus com `--copia`, todas sem
        `--gravar`, com os nomes vigentes depois da 06.
      - Fazer o mesmo numa cópia do projeto em `tmp/`, com um `execucoes.toml` malformado
        (sem `registros_lidos`).
      - Depois de cada `git merge main` na branch, tirar de novo as saídas de referência no
        `main` (mesmos comandos, mesma cópia) antes de qualquer comparação: mudança de
        comportamento que entrou no `main` não é da 07 e não se compara com a referência
        antiga. Nunca afrouxar a comparação.

## 2. Dono do registro das execuções

- [ ] 2.1 Fazer de `busca/registro` o dono do `execucoes.toml` (decisões 1, 3 e 4):
      - absorver `busca/registro_toml`, o vocabulário de `dados.py` e `problemas_registro`;
      - fazer o caminho do registro, o do cache e o predicado da vazia passarem a ser
        chamados ali;
      - levar ao dono os consumidores (`dados`, `busca/copias`, `busca/execucao`,
        `avaliacao/estado`, `avaliacao/registro`, `auditoria_corpus`), sem reexportar nos
        nomes antigos;
      - retirar o código sem chamador.

      Verificar com o autoteste aprovado e com as saídas de referência da 1.1 sem diferença
      (`diff`).
- [ ] 2.2 Ler o registro pelo `Contexto` (decisão 2): o dono lê a partir de `fonte_bruta`,
      e `arquivos_das_bases` deixa de ler o disco. Verificar:
      - com o autoteste aprovado;
      - com um caso novo, em que um registro posto com `com_fontes` é lido sem nenhum arquivo
        no disco;
      - nos comandos que gravam e depois relatam, numa cópia do projeto em `tmp/`, que o
        relato mostra o registro já gravado.

## 3. Dono dos resultados das sondagens

- [ ] 3.1 Levar `problemas_sondagens_registradas` para `sondagens`, ao lado da gravação e
      da recusa, sem mudar nenhuma regra nem mensagem. Verificar com o autoteste aprovado e
      com as saídas de referência da 1.1 sem diferença.

## 4. Conferência por construção e autoteste

- [ ] 4.1 Implementar a conferência da decisão 5 no autoteste. Demonstrar que ela reprova com
      um módulo sintético para cada proibição (caminho do registro, caminho do cache,
      predicado da vazia).
- [ ] 4.2 Fazer os casos de regra de `autoteste/busca.py`, `corpus.py` e `zotero.py`
      montarem o registro com `com_fontes` (decisão 6), e retirar `_caminho_do_registro` e
      `_execucoes_da_base`. Verificar com o autoteste aprovado e com o mesmo número de casos
      que na 1.1, ou mais.

## 5. Encerramento

- [ ] 5.1 Conferir que as saídas de referência da 1.1 continuam idênticas, inclusive as da
      cópia com registro malformado, e que a geração das bases com `--copia --gravar`, no
      worktree, não muda nada no `git diff`.

## Workflow follow-up

- Arquivar conforme o `OPENCODE.md`, "Git das changes".
