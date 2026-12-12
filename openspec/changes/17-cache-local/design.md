# Design

## Context

As sementes vêm de `Contexto.zotero` (`contexto.py`): viva por padrão, instantâneo com
`copia`. As cópias de execução passam por `busca/copias.py`, que confere em dois níveis
(`If-Modified-Since-Version` e mapa de versões da coleção) e baixa a divergente; o marcador
(`integracoes/zotero/copia.py`, `CAMPOS_MARCADOR`) guarda biblioteca, coleção, via, versões e
`lida_em`. O instantâneo das sementes também tem marcador, gravado por `sementes sincronizar`,
mas nunca é conferido. As respostas de metadados (`integracoes/metadados.py`) já são lidas do
cache primeiro, sem data. Depois da change 14, a leitura das execuções passa por um ponto só
(`Registro`).

## Goals / Non-Goals

**Goals:** um interruptor na configuração; uma só função de conferência, sem download, usada
pelo instantâneo e pelas cópias de execução; obsolescência gravada no marcador e relatada.

**Non-Goals:** renovar cópia automaticamente; mudar `--copia` e `--rebaixar`.

## Decisions

1. **Chave `[temporarios] usar_cache`, sem chave de diretório nova.** A pasta já é
   `[temporarios] pasta`; uma segunda chave para o mesmo diretório seria informação em dois
   lugares. *Alternativa rejeitada:* `cache_local_dir`.
2. **Local primeiro, renovação da obsoleta, tolerância à falta do Zotero** (decisão do
   pesquisador, 2026-12-12). No modo cache, a cópia conferida igual é usada; a divergente ou
   ausente é baixada de novo antes do cálculo (instantâneo pela etapa de cópia de `sementes
   sincronizar`, sem as encadeadas); sem resposta do Zotero, usa-se a presente, relatada não
   verificada. Nunca se calcula sobre cópia que a conferência apontou divergente.
   *Alternativa descartada:* calcular sobre a obsoleta e só relatá-la.
3. **Conferência extraída de `busca/copias.py`.** Os dois níveis viram uma função que só
   compara e devolve `atual | obsoleta(motivo) | nao_verificada`, usada pelo download atual
   e pelo modo cache; os dois baixam a divergente. Uma regra só de desatualização para os dois
   modos; o que muda no modo cache é a tolerância à falta do Zotero.
4. **Marcador ganha `verificada_em` e `nao_verificada`** (a última leitura foi sem resposta
   do Zotero), opcionais na leitura: marcador antigo sem eles continua válido. Não há marca de
   obsoleta: a divergente é renovada ou o comando para.
5. **Data dos metadados em arquivo ao lado** (`<nome>.consulta`, no molde do `.404`), para a
   resposta continuar bruta. Sem o arquivo, data desconhecida. Sem obsolescência (decisão do
   pesquisador, 2026-12-12, opção b): os metadados não têm versão a comparar, e renovação
   automática faria requisição externa sem necessidade. A leitura continua cache primeiro nos
   dois modos.
6. **Ponto de decisão único.** `Contexto` lê `usar_cache` uma vez; o `Registro` (change 14)
   e o módulo único decidem uso, renovação ou uso não verificado. Nenhum comando lê a chave por conta
   própria.
7. **Módulo único dos caches** (`src/rsl/cache.py`). Concentra o caminho e o modo dos três
   caches: instantâneo das sementes (hoje em `contexto.py`, `dominio/__init__.py`,
   `integracoes/zotero/copia.py`, `sincronizacao_sementes.py`), cópias de execução (hoje em
   `busca/registro.py`, `busca/copias.py`, `relatorio.py`) e metadados (hoje em
   `integracoes/metadados.py`). Os módulos de integração continuam donos do protocolo de rede
   e da forma dos arquivos; o módulo único decide onde ler e gravar e se confere. A garantia é
   a varredura de `src/rsl` (fora do módulo e do autoteste), no molde da D3 da change 14.
   *Alternativa rejeitada:* só documentar a convenção — conferência por releitura.
8. **O autoteste prova o caminho real.** A change 16 grava os sintéticos no mesmo formato de
   pastas e marcadores do cache real; aqui o contexto-base passa a `usar_cache = true` sobre a
   pasta do processo, com cliente do Zotero em memória, e os casos leem pelo módulo único.
   *Alternativa rejeitada:* manter a injeção em memória da 16 — o autoteste provaria um
   caminho que a pesquisa não usa.
9. **O registro das execuções fica fora.** É fonte versionada (retorno declarado, data,
   filtros, texto, estado), não cópia do Zotero; o ponto único de leitura dele é o `Registro`
   da change 14.

## Risks / Trade-offs

- [Cálculo sobre cópia não verificada passar despercebido] → o relato sai em todo comando e
  em `projeto mostrar --falhas`.
- [Análise passar a gravar o instantâneo no modo cache] → a gravação é a mesma etapa de cópia
  de `sementes sincronizar`, sem complemento nem escrita no Zotero; só leitura da coleção.
- [Conflito com a change 14 em `busca/registro.py`] → pré-condição: 14 arquivada.
