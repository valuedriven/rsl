# Design

## Context

A conferência (`problemas_registro`, `src/rsl/busca/registro.py` ~755–837) exige hoje, para
toda execução não vazia, que a exportação exista no cache (`exportacao(...).exists()`,
~822–826). É o único ponto que exige o cache: nenhuma spec manda `buscas validar` reprovar por
isso. A spec "registro-das-execucoes" manda `colecao_zotero` não vazio para a execução com
registros (cenário "Coleção vazia em execução com registros") e prevê o download automático na
leitura (cenário "Cache ausente", ~150–152) — mas não a presença da cópia na conferência.

A leitura já recupera a cópia: as análises rodam com `conferir=True`, passam por
`confere_execucoes` (`busca/copias.py` ~214), que baixa a cópia quando o marcador ou o arquivo
não existe; sem acesso ao Zotero, `exige_exportacao` (`registro.py` ~67) sai com DADOS,
nomeando a execução e a obtenção (`OBTER_DO_ZOTERO`). Importação e `buscas obter` continuam
conferindo a conta de `registros_lidos` ao baixar.

No projeto, 15 execuções vencidas sem cache fazem `dados validar` e o grupo `[dados]` do
autoteste reprovarem, sem erro de registro.

## Goals / Non-Goals

**Goals:**

- a conferência deixa de reprovar por cache ausente, mantendo `identificador` e
  `colecao_zotero` obrigatórios para a execução não vazia (a via de recuperação);
- a leitura segue recuperando a cópia do Zotero e, sem acesso, sai DADOS com a obtenção;
- o autoteste prova a nova regra por construção.

**Non-Goals:**

- mudar a importação (que grava o cache e confere a conta) nem `buscas obter`;
- mudar a leitura quando o cache existe;
- baixar nada na conferência: `problemas_registro` continua função pura, sem integração.

## Decisions

**D1. A conferência não exige o cache.** Retirar de `problemas_registro` a exigência de
`exportacao(...).exists()` (~822–826) e o trecho do comentário que a anuncia (~804–805). O
`identificador` e a `colecao_zotero` continuam obrigatórios para a execução não vazia — sem
eles não há via de recuperação. *Alternativa:* exigir o cache só das ativas. Foi descartada: a
leitura recupera qualquer execução, e exigir o cache das ativas manteria a dependência de o
pesquisador guardar cópias que o próprio fluxo baixa.

**D2. A recuperação fica na leitura, onde já está.** Nada muda em `confere_execucoes` nem em
`exige_exportacao`. A spec ganha o cenário da leitura sem Zotero (DADOS com a obtenção) porque
é a contraparte da regra nova: retirar a exigência da conferência não afrouxa a leitura.

**D3. Autoteste por construção.** Os dois casos que esperavam a conferência reprovar por cache
ausente viram aceitação, com demonstração de que reprovam quando a exigência é reintroduzida no
código:

- `autoteste/dados.py` (~277): "exportação ausente do cache" vira aceita;
- `autoteste/busca.py`, `exportacao_do_cache` (~2269–2278): `dados validar` deixa de listar a
  execução e a obtenção; `derivar` e `sensibilidade` seguem saindo DADOS com `OBTER_DO_ZOTERO`
  (controle da leitura).
