# Design

## Context

Dependências de dado real hoje no autoteste:

- `_executa` (`autoteste/__init__.py`, ~549) troca o contexto para `copia=True`; a primeira
  leitura do protocolo lê `[temporarios] zotero` por `le_copia` (`contexto.py`).
- `_cenario_de_registro` (`autoteste/busca.py`, ~2884) já redireciona temporários e saídas
  para a pasta do caso (`temporarios_em`), mas copia para lá o instantâneo real das sementes.
- `_cenario_com_registro_real` e `_com_registro_do_projeto` (~2950) põem em memória o
  registro real das execuções; `_cenario_com_cache_real` (~2957) copia o cache real **só se
  existir**, então o caso muda de cenário em silêncio. Usos: `avaliacao.py` (~490, ~948),
  `indicadores.py` (~645), `busca.py` (~3994).
- `ctx_metadados` (`autoteste/zotero.py`, ~378) põe os metadados dentro da pasta de
  temporários do contexto recebido, que é a do projeto quando o contexto é o real.
- O contexto aceita coleção em memória (`com_zotero`); `execucao_de_teste`, `_ris` e
  `_ris_sim` (`busca.py`) já montam consultas e RIS sintéticos para casos pontuais.

## Goals / Non-Goals

**Goals:** base do autoteste sem dado real de `[temporarios]`, `[saidas]` nem do registro das
execuções; dados sintéticos num lugar só; garantia por construção de que a leitura não volta.

**Non-Goals:** sintetizar protocolo, termos ou fontes dos procedimentos, que são o documento
corrente e a razão de o autoteste provar este projeto; mudar a leitura dos comandos.

## Decisions

1. **Pasta de temporários por processo de grupo.** Cada processo de grupo cria uma pasta
   temporária (fora do projeto) e o contexto-base passa a ter `[temporarios]` e `[saidas]`
   apontando para ela (`temporarios_em`). A pasta é apagada ao fim do processo. Os grupos já
   rodam em processos próprios, então não há pasta compartilhada entre grupos.
2. **Módulo único de dados sintéticos** (`autoteste/sinteticos.py`), gerado do protocolo
   corrente, determinístico (sem data do relógio nem aleatoriedade):
   - *sementes*: documento na forma de `le_copia`, um item por semente do arquivo de
     sementes, com `DOI`, título de `referencia_curta`, resumo de `alinhamento_facetas` e uma
     etiqueta; gravado também como instantâneo na pasta do processo, para os casos que leem
     com `--copia`;
   - *execuções*: para cada base do protocolo, uma execução ativa da executada e da expressão
     de controle e uma vencida, com `identificador`, `colecao_zotero`, `estado`, `data_hora`
     fixa, `registros_lidos` e o texto vigente da composição da base (o gerado do
     procedimento corrente), de modo que a execução sintética seja vigente por construção;
     cópia RIS por execução, com parte das sementes sintéticas (pelo
     DOI) e registros de preenchimento, e o marcador de cada cópia;
   - *metadados*: resposta da OpenAlex e do Crossref para cada DOI sintético, e um 404.
   Os três são gravados na pasta do processo **no mesmo formato de pastas e marcadores do
   cache real** (`[temporarios] zotero`, `execucoes/<sigla>/<identificador>.ris` com o
   marcador, `metadados/<fonte>/`), para que a change 17 possa ler a base do autoteste pelo
   ponto único de acesso, em modo cache.
   *Alternativa rejeitada:* versionar fixtures copiadas dos dados reais — duplicam no
   repositório o que está no Zotero e envelhecem sem aviso.
3. **Os auxiliares de dado real saem.** `_cenario_com_registro_real`,
   `_com_registro_do_projeto` e `_cenario_com_cache_real` são substituídos por um cenário
   sintético equivalente; `_cenario_de_registro` deixa de copiar o instantâneo real;
   `ctx_metadados` passa a partir do contexto-base, cuja pasta de temporários já é a do
   processo.
4. **Garantia em duas camadas.** (a) Caso dinâmico: monta o contexto-base com a pasta de
   temporários do projeto apontando para pasta inexistente e com um registro real
   adulterado, e exige o mesmo resultado dos cenários sintéticos. (b) Caso estático, no molde
   de `autoteste/registros.py`: varre `src/rsl/autoteste` e reprova `copia=True` no
   contexto-base, `le_copia` ou `caminho("temporarios.…")`/`caminho("saidas.…")` sobre a
   configuração do projeto, cópia de cache real (`copytree` de `temporarios.execucoes`) e
   leitura do registro das execuções do projeto, nomeando arquivo e linha. A demonstração de
   que reprovam é feita no bloco, reintroduzindo cada dependência, e relatada no commit.

## Risks / Trade-offs

- [Caso que mede algo só visível com dado real (por exemplo, contagem do projeto)] → não é
  prova de conferência, é medição; sai do autoteste e fica no comando que mede, com nota no
  commit.
- [Sintético divergir da forma real do Zotero ou da OpenAlex] → os geradores usam as mesmas
  funções de leitura (`le_copia`, `le_marcador`, leitores de metadados) como validação ao
  gerar; forma rejeitada pelo leitor reprova o próprio autoteste.
- [Custo de gerar por processo] → geração em memória e escrita única por processo; medir com
  `--tempo` antes e depois e relatar.
