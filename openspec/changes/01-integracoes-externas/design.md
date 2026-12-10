# Design

## Contexto

Situação verificada em 2026-12-09, no `main` em `6ec25e9`:

- **Três pontos de rede.** `zotero.Cliente` (via local ou web, `abrir` injetável),
  `metadados.consulta` (OpenAlex e Crossref, `abrir` injetável) e `termos/http.requisicao`
  (TemaTres, sem injeção; quem injeta é `termos/consulta.Rede(chamar=)`).
- **`zotero.py` acumula cinco papéis:** credenciais e cliente (≈86–250), operações em coleções,
  itens, versões e RIS (≈256–660), tradução do item em campos (`campos`, `por_doi`,
  `campos_vazios`), cópias locais (`le_copia`, `grava_*`, `obtem_exportacao`, `copia`) e os
  casos de uso de complemento e sincronização das sementes (≈914–1404, com `cmd_sincronizar`).
- **Ciclos por import tardio:** `leitura.junta_zotero` importa `zotero.por_doi`;
  `metadados` importa `zotero.por_doi` e `campos_vazios`; `zotero` importa `metadados` na
  sincronização; `contexto` importa `zotero` em três métodos.
- **Política de acesso distinta por fonte**, e preservada: TemaTres repete só o erro
  transitório (até `[termos] novas_tentativas`); Zotero e OpenAlex/Crossref não repetem.
- **Autoteste:** `Z.cliente` trocado em `avaliacao`, `indicadores`, `busca` e `zotero`;
  `urlopen` e `HTTPConnection` trocados para bloquear rede em `avaliacao`, `indicadores` e
  `busca`; servidores falsos (`Servidor`, `ServidorVersoes`, `ServidorColecoes`,
  `ServidorRIS`) no nível do `abrir`.

## Objetivos

- Uma interface por fonte externa, em `src/rsl/integracoes/`, que concentra o §9 (uma requisição
  por vez, pausa, nova tentativa só no transitório, parada em bloqueio, chave nunca impressa).
- Dois adapters reais em cada integração: HTTP e em memória.
- Nenhum ciclo de import envolvendo as integrações; integração não importa outra integração
  nem módulo de aplicação.

Fora dos objetivos: mudar comportamento observável (ver proposta).

## Decisões

1. **Todo o código em `src/`, no pacote `rsl`.** As integrações ficam em
   `src/rsl/integracoes/`, e não em `src/integracoes/` ao lado do pacote: o ponto de entrada é
   `python3 -m rsl`, e um pacote irmão exigiria instalação ou `PYTHONPATH`. O mesmo vale para
   02 e 04 (`src/rsl/adaptadores/`, `src/rsl/dominio/`). Nenhum código fora de `src/`.

2. **Divisão.**

   | Módulo | Recebe |
   | --- | --- |
   | `src/rsl/integracoes/zotero/cliente.py` | credenciais, `chave_api`, `mascara`, `Cliente`, `Conflito` |
   | `src/rsl/integracoes/zotero/biblioteca.py` | coleções, itens, versões, RIS, mover, apagar, lixeira, procura por DOI, criação de item |
   | `src/rsl/integracoes/zotero/item.py` | tradução do item: `campos`, `por_doi`, `doi_do_item`, `campos_vazios`, `linha_proveniencia` |
   | `src/rsl/integracoes/zotero/copia.py` | cópias locais e instantâneo: `le_copia`, `grava_*`, `obtem_exportacao`, `copia`, origem; absorve `marcador.py` |
   | `src/rsl/integracoes/metadados.py` | consulta OpenAlex/Crossref, leitura das respostas, cache das respostas por DOI, `Pausa` |
   | `src/rsl/integracoes/tematres.py` | `termos/http.py`, `termos/tematres.py` e a `Rede` de `termos/consulta.py` (pausa, pré-checagem, nova tentativa) |
   | `src/rsl/integracoes/memoria.py` | adapters em memória das três fontes, a partir dos servidores falsos do autoteste |

   Os nomes dos módulos se confirmam no apply; a regra é a separação por papel.

3. **Casos de uso saem da integração.** Plano, aplicação, ponto de restauração e
   sincronização das sementes (`zotero.py` ≈914–1404) vão para `src/rsl/sincronizacao_sementes.py`;
   o que em `metadados.py` decide sobre sementes (`pendencias`, `estado`, `elegiveis_crossref`,
   `executa`) vai junto. `busca/complemento.py` e `busca/copias.py` continuam onde estão e
   passam a usar as integrações pelo `Contexto`.

4. **Seam no `Contexto`.** `Contexto` ganha `integracoes`, com `zotero()` (cliente da via
   configurada), `metadados` e `tematres`, construído da configuração por padrão. O teste
   passa o adapter em memória na construção do `Contexto` (`Contexto(..., integracoes=…)`),
   em vez de trocar atributo de módulo. Os parâmetros `abrir`, `cliente_`, `chamar` que hoje
   atravessam várias funções deixam de existir fora das integrações.

   O adapter em memória do Zotero é o próprio `Cliente` sobre um servidor falso no nível do
   `abrir`: o teste da integração continua exercitando cabeçalhos, códigos e paginação.

5. **Sem nome de transição.** Os importadores passam ao módulo novo na mesma change; nenhum
   `zotero.py` de reexportação fica para trás.

6. **Garantia por construção.** O `Contexto` do autoteste nasce com o adapter em memória;
   rede real no autoteste só por pedido explícito. Uma conferência do autoteste reprova import
   de `urllib.request`, `http.client` ou `socket` fora de `src/rsl/integracoes/`, demonstrada
   reprovando com um módulo sintético que o faça.

## Riscos

- **Comportamento alterado sem querer** numa refatoração de ~3,3 mil linhas e oito arquivos de
  teste. Mitigação: autoteste completo por bloco; mensagens comparadas por texto nos testes que
  já as conferem; antes e depois, `documentos validar`, `dados validar` e `projeto mostrar
  --copia` com saída idêntica; `indicadores gerar --copia` e `sementes sincronizar`, que
  consultam o Zotero, no ensaio do pesquisador.
- **Teste que hoje passa por acaso** porque a troca global de `urlopen` também bloqueava um
  caminho não previsto. A conferência da decisão 6 cobre o import; o bloqueio global sai só
  depois de todos os testes usarem o adapter em memória.

## Ajustes no apply

- O caso de uso do complemento dos registros (plano dos DOIs e relato da consulta à
  OpenAlex/Crossref) ficou em `src/rsl/consulta_de_itens.py`, ao lado de
  `src/rsl/sincronizacao_sementes.py`, pela decisão 3.
- O seam é `Contexto.integracoes`, com `com_integracoes(...)` para trocar adapters
  preservando o já lido, e `integracoes_padrao` para o autoteste nascer com o adapter em
  memória.
- `estado` (o que o cache guarda para um DOI numa fonte) ficou em
  `src/rsl/integracoes/metadados.py`, e não no caso de uso como a decisão 3 previa: é leitura do
  cache por DOI, papel da integração pela decisão 2, e não decide sobre sementes.
- O parâmetro do `Contexto` que recebe os adapters chama-se `adapters`, e não `integracoes`
  como a decisão 4 escreve (`Contexto(..., adapters={...})`); `integracoes` é a propriedade que
  os entrega.
- A conferência da decisão 6 reprova também o alcance pelo atributo (`urllib.request` depois
  de `import urllib.parse`, `http.client` depois de `import http`), que dispensa import próprio.
- `integracoes/tematres.requisicao` aceita `abrir`, seam interno usado pelo teste da
  classificação do erro de rede.
- Dois casos do autoteste que chamam `main` (`projeto avaliar --json`, `dependencias mostrar`)
  passam `--copia`: sem ela, a leitura viva das sementes tentaria a rede, que o autoteste agora
  recusa por construção.
