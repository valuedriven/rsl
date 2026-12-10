"""Acesso ao Zotero e coleção de sementes: o cliente das duas vias, a cópia versionada, os
campos extraídos de cada item e o complemento da coleção.

Os dados bibliográficos, o resumo e as palavras-chave das sementes ficam no Zotero, na
coleção de `[zotero]` do `config.toml`; o arquivo de sementes guarda o controle, liga cada
semente ao item pelo DOI e comanda a coleção. Os comandos de análise leem a coleção viva do
Zotero pela via de `[zotero] acesso`; com `--copia`, leem o instantâneo de
`[temporarios] zotero`. O instantâneo é gravado só por `sementes sincronizar --gravar`, único
subcomando que escreve na coleção de sementes (alinhamento, cópia, metadados e complemento).

Acesso (AGENTS.md §9):
  - a via é a de `[zotero] acesso`, para ler e para escrever: `local` (o Zotero da máquina,
    `API_LOCAL`, aberto e com o acesso local habilitado nas preferências) ou `web` (a API
    web, `API`). Os caminhos de biblioteca e de coleção são os mesmos nas duas. O único
    construtor é `cliente(ctx)`; o cliente conhece uma só base de endereço, e por isso
    nenhum pedido recusado se repete pela outra via, nem automaticamente nem por escolha
    do código;
  - a chave da API web só se lê na via web. Vem da variável de ambiente `ZOTERO_API_KEY` ou,
    na falta, da linha `ZOTERO_API_KEY=` do `.env` da raiz, que tem de estar no `.gitignore`;
    é emitida pelo pesquisador e nunca se grava nem se imprime — em relato, só os quatro
    últimos caracteres; vai só no cabeçalho da requisição, nunca no endereço. Na via local,
    a leitura não lê variável nem `.env`; a escrita exige a chave da API local
    (`ZOTERO_LOCAL_API_KEY`) e o identificador do servidor (`ZOTERO_SERVER_ID`), lidos do
    mesmo modo e com as mesmas guardas só no primeiro pedido de escrita, e enviados só nele
    e nos seguintes;
  - nas duas vias, uma requisição por vez, sem nova tentativa: erro de rede, resposta fora
    do esperado, conflito de versão (412), limite de uso (429), pedido de espera (`Backoff`,
    `Retry-After`) ou falta de permissão interrompem o subcomando com FONTE_EXTERNA, cuja
    mensagem nomeia a via e o pedido. Na via local, o erro de conexão diz que o Zotero tem
    de estar aberto com o acesso local habilitado, e a escrita recusada indica conferir as
    credenciais locais ou escrever pela via web;
  - a escrita só cria item, acrescenta à coleção ou completa (resumo onde está vazio,
    etiquetas novas), exceto a retirada da coleção do item fora do arquivo de sementes, que
    não apaga o item da biblioteca.
"""

import datetime
import json
import os
import pathlib
import shutil
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid

from . import doi as _doi
from . import marcador
from .config import CAMPOS_METADADOS_PADRAO, RAIZ, linha_ignorada, relativo
from .erros import ConfiguracaoInvalida, DadosInvalidos, ErroRSL, FonteExterna
from .saida import Saida

VARIAVEL_CHAVE = "ZOTERO_API_KEY"
# Escrita pela API local: chave própria da API local e identificador do servidor, obtidos pelo
# pesquisador no Zotero da máquina (procedimento no README); lidos só quando há escrita.
VARIAVEL_CHAVE_LOCAL = "ZOTERO_LOCAL_API_KEY"
VARIAVEL_SERVIDOR = "ZOTERO_SERVER_ID"
# Arquivo de ambiente com a chave, na raiz; tem de estar no .gitignore.
ARQUIVO_CHAVE = RAIZ / ".env"
API = "https://api.zotero.org"
# API local do Zotero da máquina do pesquisador: mesmos caminhos da API web; a leitura dispensa
# chave, a escrita exige a chave local e o identificador do servidor. Só responde com o Zotero
# aberto e o acesso local habilitado nas preferências.
API_LOCAL = "http://localhost:23119/api"
BASES = {"local": API_LOCAL, "web": API}
METODOS_ESCRITA = ("POST", "PUT", "PATCH", "DELETE")
TIMEOUT = 45
POR_PAGINA = 100
UA = "rsl-sementes/1.0"
# O comando que (re)grava a cópia: as mensagens de cópia ausente ou defasada o indicam.
CMD_COPIAR = "python3 -m rsl sementes sincronizar --gravar"
# Tipo da etiqueta automática no Zotero (a manual é 0).
ETIQUETA_AUTOMATICA = 1

# Campo do veículo por tipo de item; tipo fora da lista usa o primeiro preenchido.
VEICULO = {"journalArticle": "publicationTitle", "conferencePaper": "proceedingsTitle",
           "bookSection": "bookTitle"}
_VEICULOS = ("publicationTitle", "proceedingsTitle", "bookTitle")
# Campos comparados entre duas cópias, na ordem do relato.
COMPARADOS = ("autores", "ano", "titulo", "veiculo", "volume", "numero", "paginas", "resumo",
              "palavras_chave")


# ------------------------------------------------------------------------- chave
def _do_arquivo(arquivo, variavel=VARIAVEL_CHAVE):
    """O valor de `<variavel>=` no arquivo de ambiente; "" se o arquivo ou a linha não
    existem. Arquivo que o `.gitignore` não lista é recusado: a chave iria ao controle de
    versão no próximo `git add`."""
    arquivo = pathlib.Path(arquivo)
    if not arquivo.exists():
        return ""
    if not linha_ignorada(arquivo.parent / ".gitignore", arquivo.name):
        raise ConfiguracaoInvalida(
            f"{arquivo.name} existe e o .gitignore não o lista: a chave iria ao controle de "
            f"versão. Acrescentar `{arquivo.name}` ao .gitignore antes de usá-lo")
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha.startswith("export "):
            linha = linha[len("export "):].strip()
        if linha.startswith(f"{variavel}="):
            return linha.split("=", 1)[1].strip().strip("'\"")
    return ""


def _do_ambiente(variavel, arquivo=None):
    """O valor da variável de ambiente ou, na falta, o da linha do arquivo de ambiente."""
    valor = os.environ.get(variavel, "").strip()
    return valor or _do_arquivo(ARQUIVO_CHAVE if arquivo is None else arquivo, variavel)


def chave_api(arquivo=None):
    """A chave: a da variável de ambiente ou, na falta, a do arquivo de ambiente da raiz
    (`.env`, fora do controle de versão). Ausente nos dois é CONFIGURACAO."""
    chave = _do_ambiente(VARIAVEL_CHAVE, arquivo)
    if not chave:
        raise ConfiguracaoInvalida(
            f"chave da API web do Zotero ausente: nem a variável de ambiente "
            f"{VARIAVEL_CHAVE} nem a linha `{VARIAVEL_CHAVE}=` em {ARQUIVO_CHAVE.name} (raiz do "
            f"projeto, listado no .gitignore). O pesquisador emite a chave (escrita só na "
            f"biblioteca de grupo) e a guarda fora do controle de versão; os subcomandos que "
            f"não acessam o Zotero não dependem dela")
    return chave


def credenciais_locais(arquivo=None):
    """(chave da API local, identificador do servidor), para a escrita pela via local; a
    falta de qualquer um é CONFIGURACAO, antes de qualquer pedido."""
    chave = _do_ambiente(VARIAVEL_CHAVE_LOCAL, arquivo)
    servidor = _do_ambiente(VARIAVEL_SERVIDOR, arquivo)
    faltam = [v for v, x in ((VARIAVEL_CHAVE_LOCAL, chave), (VARIAVEL_SERVIDOR, servidor))
              if not x]
    if faltam:
        raise ConfiguracaoInvalida(
            f"escrita pela via local do Zotero sem {' nem '.join(faltam)}: nem na variável de "
            f"ambiente nem em {ARQUIVO_CHAVE.name} (raiz, listado no .gitignore). O pesquisador "
            f"os obtém no Zotero da máquina (procedimento no README) e os guarda fora do "
            f"controle de versão; a leitura pela via local não depende deles. Nada foi pedido "
            f"ao Zotero")
    return chave, servidor


def mascara(chave):
    """O que se pode imprimir da chave: só os quatro últimos caracteres."""
    return f"…{chave[-4:]}" if len(chave) > 4 else "…"


# ----------------------------------------------------------------------- cliente
class Conflito(FonteExterna):
    """O item mudou no Zotero depois da cópia (HTTP 412)."""


class Cliente:
    """Uma requisição por vez à base da via, sem nova tentativa. A via (`local` ou `web`)
    fixa a base de endereço: o cliente conhece uma só, e por isso nenhum pedido recusado se
    repete pela outra. Na via web, a chave vai em todo pedido. Na via local, a leitura vai sem
    chave, e a escrita leva a chave local e o identificador do servidor, obtidos de
    `credenciais` (por padrão, `credenciais_locais`) só no primeiro pedido de escrita. `abrir`
    substitui `urllib.request.urlopen` (autoteste, servidor simulado)."""

    def __init__(self, via, chave=None, abrir=None, credenciais=None):
        if via not in BASES:
            raise ConfiguracaoInvalida(f"via de acesso ao Zotero {via!r} fora dos valores "
                                       f"aceitos: {', '.join(BASES)}")
        if via == "web" and not chave:
            raise ConfiguracaoInvalida("a via web do Zotero exige a chave da API")
        self.via = via
        self.chave = chave if via == "web" else None
        self._servidor = None
        self._credenciais = credenciais or credenciais_locais
        self._abrir = abrir or urllib.request.urlopen
        self.base = BASES[via]

    def _cabecalhos_de_acesso(self, metodo):
        if self.via == "web":
            return {"Zotero-API-Key": self.chave}
        if metodo not in METODOS_ESCRITA:
            return {}
        if self._servidor is None:
            self.chave, self._servidor = self._credenciais()
        return {"Zotero-API-Key": self.chave, "Zotero-Server-ID": self._servidor}

    def rotulo(self, metodo, caminho):
        return f"{metodo} {caminho.split('?')[0]} (via {self.via})"

    def _recusa(self, metodo, condicao, rotulo, extra=""):
        """FonteExterna do pedido; na via local, a escrita recusada indica o que conferir."""
        dica = ""
        if self.via == "local" and metodo in METODOS_ESCRITA:
            dica = (f"; escrita recusada pela via local, e nada foi repetido pela via web: "
                    f"conferir {VARIAVEL_CHAVE_LOCAL} e {VARIAVEL_SERVIDOR} (procedimento no "
                    f"README) ou escrever com `[zotero] acesso = \"web\"` na configuração")
        return FonteExterna(f"{condicao} em {rotulo}{extra}{dica}")

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        """(status, cabeçalhos em minúsculas, corpo em texto). Falha é FonteExterna, cuja
        mensagem nomeia o método e o caminho, nunca a chave. Código de `aceitar` volta como
        resposta, e não como falha, para quem precisa distinguir a ausência (404) de outra
        recusa."""
        url = f"{self.base}/{caminho.lstrip('/')}"
        dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8") if corpo is not None \
            else None
        cab = {"User-Agent": UA, "Zotero-API-Version": "3",
               **self._cabecalhos_de_acesso(metodo),
               **({"Content-Type": "application/json"} if dados is not None else {}),
               **(cabecalhos or {})}
        req = urllib.request.Request(url, data=dados, headers=cab, method=metodo)
        rotulo = self.rotulo(metodo, caminho)
        try:
            with self._abrir(req, timeout=TIMEOUT) as r:
                status = r.status
                h = {k.lower(): v for k, v in r.headers.items()}
                texto = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            h = {k.lower(): v for k, v in (e.headers or {}).items()}
            if e.code in aceitar:
                return e.code, h, ""
            espera = h.get("retry-after")
            if e.code == 412:
                raise Conflito(f"conflito de versão (HTTP 412) em {rotulo}") from None
            permissao = ("chave sem permissão (HTTP 403) — conferir em "
                         "zotero.org/settings/keys se a chave tem escrita na biblioteca de "
                         "grupo (permissão por grupo)" if self.via == "web"
                         else "acesso recusado pelo Zotero local (HTTP 403)")
            condicao = {403: permissao,
                        429: "limite de uso excedido (HTTP 429)",
                        503: "serviço indisponível (HTTP 503)"}.get(e.code,
                                                                    f"resposta HTTP {e.code}")
            extra = f"; pedido de espera de {espera} s" if espera else ""
            raise self._recusa(metodo, condicao, rotulo, extra) from None
        except Exception as e:                                      # noqa: BLE001
            local = ("; o Zotero tem de estar aberto nesta máquina, com o acesso local "
                     "habilitado nas preferências" if self.via == "local" else "")
            raise FonteExterna(f"erro de rede em {rotulo}: {type(e).__name__}{local}") \
                from None
        if metodo in METODOS_ESCRITA and not 200 <= status < 300:
            raise self._recusa(metodo, f"resposta HTTP {status}", rotulo)
        return status, h, texto


def cliente(ctx, abrir=None):
    """O cliente da via de `[zotero] acesso`: o único construtor de que todo acesso ao
    Zotero depende. A chave da API web só se lê na via web; as credenciais da via local, só
    no primeiro pedido de escrita."""
    via = ctx.config.valor("zotero.acesso")
    return Cliente(via, chave_api() if via == "web" else None, abrir)


def _sem_espera(h, rotulo):
    """Pedido de espera numa resposta bem-sucedida também interrompe."""
    for nome in ("backoff", "retry-after"):
        if h.get(nome):
            raise FonteExterna(f"pedido de espera do Zotero ({nome}: {h[nome]} s) em {rotulo}")


def le_colecao(cliente, biblioteca, colecao):
    """A coleção lida pela via do cliente: {biblioteca, colecao, versao, via, lida_em,
    itens}, com os itens de topo como a API os devolve (formato json)."""
    itens, inicio, total, versao = [], 0, None, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/collections/{colecao}/items/top?"
                   + urllib.parse.urlencode({"format": "json", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        _sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
            versao = int(h["last-modified-version"])
        except (json.JSONDecodeError, KeyError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, list):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        itens += pagina
        if not pagina:
            break
        inicio += len(pagina)
    lida = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    return {"biblioteca": biblioteca, "colecao": colecao, "versao": versao,
            "via": cliente.via, "lida_em": lida, "itens": itens}


# ------------------------------------------------------- versões para a conferência
def _chave_e_versao(item):
    dado = item.get("data") or {}
    chave = item.get("key") or dado.get("key")
    versao = item.get("version", dado.get("version"))
    if not chave or versao is None:
        raise FonteExterna("item sem chave ou versão na resposta do Zotero")
    return str(chave), int(versao)


def marcador_de_doc(doc):
    """O marcador de uma cópia lida por `le_colecao`, com a versão de cada item."""
    itens = dict(_chave_e_versao(item) for item in doc.get("itens") or [])
    return {
        "biblioteca": doc["biblioteca"],
        "colecao": doc["colecao"],
        "via": via_da_copia(doc),
        "versao_biblioteca": int(doc["versao"]),
        "itens": itens,
        "colecao_chaves": sorted(itens),
        "lida_em": doc["lida_em"],
        # Última verificação que reaproveitou a cópia: permite o caminho barato (304) mesmo
        # depois de uma mudança da biblioteca fora desta coleção.
        "versao_verificada": int(doc["versao"]),
        "verificada_em": doc["lida_em"],
    }


def versao_biblioteca(cliente, biblioteca, desde=None):
    """(304, None) quando nada mudou desde `desde`; (200, versão) com a versão corrente.

    É o nível 1 da conferência: um pedido condicional por biblioteca. `desde` ausente ou
    zero faz o pedido sem o cabeçalho."""
    caminho = f"{biblioteca}/items?" + urllib.parse.urlencode({"limit": 1})
    cabecalhos = ({"If-Modified-Since-Version": str(int(desde))}
                  if desde not in (None, "", 0, "0") else {})
    status, h, _ = cliente.pedido("GET", caminho, cabecalhos=cabecalhos, aceitar=(304,))
    rotulo = cliente.rotulo("GET", caminho)
    if status == 304:
        return 304, None
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    _sem_espera(h, rotulo)
    try:
        return 200, int(h["last-modified-version"])
    except (KeyError, ValueError):
        raise FonteExterna(f"resposta sem `Last-Modified-Version` em {rotulo}") from None


def versoes_da_colecao(cliente, biblioteca, colecao):
    """({chave: versão} dos itens de topo da coleção, versão da biblioteca na leitura).

    É o nível 2 da conferência: o mapa diz se entrou, saiu ou mudou item da coleção."""
    itens, inicio, total, versao = {}, 0, None, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/collections/{colecao}/items/top?"
                   + urllib.parse.urlencode({"format": "versions", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        _sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
            versao = int(h["last-modified-version"])
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, dict):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        itens.update({str(k): int(v) for k, v in pagina.items()})
        if not pagina:
            break
        inicio += len(pagina)
    return itens, versao


def versoes_dos_itens(cliente, biblioteca, chaves):
    """{chave: versão} das chaves pedidas, em lotes de 50. Chave ausente do mapa foi
    apagada da biblioteca (ou está na lixeira)."""
    mapa = {}
    chaves = [str(c) for c in chaves if c]
    for i in range(0, len(chaves), 50):
        lote = chaves[i:i + 50]
        caminho = (f"{biblioteca}/items?"
                   + urllib.parse.urlencode({"itemKey": ",".join(lote),
                                             "format": "versions"}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        _sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
        except json.JSONDecodeError:
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, dict):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        mapa.update({str(k): int(v) for k, v in pagina.items()})
    return mapa


def le_item(cliente, biblioteca, item):
    """Um item lido pela via do cliente, no formato json (com `key`, `version` e `data`).
    Item ausente ou na lixeira é DADOS, sem nada gravar."""
    caminho = (f"{biblioteca}/items/{item}?"
               + urllib.parse.urlencode({"format": "json"}))
    status, h, texto = cliente.pedido("GET", caminho)
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        raise DadosInvalidos(f"item {item} não existe na biblioteca {biblioteca} "
                             f"({rotulo}); nada foi lido")
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    _sem_espera(h, rotulo)
    try:
        dado = json.loads(texto)
    except json.JSONDecodeError:
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
    if not isinstance(dado, dict) or not (dado.get("key") or (dado.get("data") or {}).get("key")):
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
    return dado


def ris_do_item(cliente, biblioteca, item):
    """O RIS de um item, pela via do cliente. Item ausente é DADOS, sem apagar a cópia."""
    caminho = f"{biblioteca}/items/{item}?format=ris"
    status, h, texto = cliente.pedido("GET", caminho)
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        raise DadosInvalidos(f"item {item}, registrado em `duplicatas`, não existe mais na "
                             f"biblioteca ({rotulo}); a cópia não foi alterada")
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    _sem_espera(h, rotulo)
    return texto


# --------------------------------------------------------------------- coleções
def subcolecoes(cliente, biblioteca, mae):
    """[(chave, nome)] das coleções-filhas de `mae` (None: as da raiz da biblioteca), lidas
    pela via do cliente, paginadas."""
    filhas, inicio, total = [], 0, None
    lista = f"{biblioteca}/collections/top" if mae is None \
        else f"{biblioteca}/collections/{mae}/collections"
    while total is None or inicio < total:
        caminho = (f"{lista}?"
                   + urllib.parse.urlencode({"format": "json", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        _sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
            filhas += [(c["key"], (c.get("data") or {})["name"]) for c in pagina]
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not pagina:
            break
        inicio += len(pagina)
    return filhas


def localiza(filhas, nome, identificador=None):
    """A chave da única filha com o nome ou, com `identificador`, da única cujo nome começa
    por ele (coleção de execução). Nenhuma é None; duas ou mais é DADOS, nomeando as chaves,
    sem escolher uma."""
    if identificador:
        achadas = [(k, n) for k, n in filhas
                   if n == identificador or n.startswith(f"{identificador} ")]
        alvo = f"com o identificador {identificador!r} no início do nome"
    else:
        achadas = [(k, n) for k, n in filhas if n == nome]
        alvo = f"nomeadas {nome!r}"
    if len(achadas) > 1:
        raise DadosInvalidos(f"{len(achadas)} coleções-filhas {alvo}: "
                             + ", ".join(f"{k} ({n!r})" for k, n in achadas)
                             + " — o Zotero tem de ter uma só; nenhuma foi escolhida")
    return achadas[0][0] if achadas else None


def subcolecao(cliente, biblioteca, mae, nome, identificador=None):
    """A chave da filha, para quem só lê: ausente é DADOS, e nada se cria."""
    chave = localiza(subcolecoes(cliente, biblioteca, mae), nome, identificador)
    if chave is None:
        onde = "na raiz" if mae is None else f"dentro da coleção {mae}"
        raise DadosInvalidos(f"coleção {nome!r} ausente {onde} de {biblioteca}; nada foi "
                             f"criado: só um subcomando que escreve no Zotero a cria")
    return chave


def garante(cliente, biblioteca, mae, nome, identificador=None):
    """A chave da filha, criando-a quando ausente. Só para subcomandos que escrevem."""
    chave = localiza(subcolecoes(cliente, biblioteca, mae), nome, identificador)
    if chave is not None:
        return chave
    caminho = f"{biblioteca}/collections"
    status, h, texto = cliente.pedido("POST", caminho, [
        {"name": nome, **({"parentCollection": mae} if mae is not None else {})}])
    rotulo = cliente.rotulo("POST", caminho)
    try:
        resposta = json.loads(texto)
        criada = resposta["successful"]["0"]["key"]
    except (json.JSONDecodeError, KeyError, TypeError):
        falha = ""
        try:
            falha = f": {json.loads(texto)['failed']['0'].get('message', '')}"
        except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
            pass
        raise cliente._recusa("POST", f"coleção {nome!r} não criada{falha}", rotulo) from None
    for cab in ("backoff", "retry-after"):
        if h.get(cab):
            raise FonteExterna(f"coleção {nome!r} criada ({criada}), e o Zotero pediu espera "
                               f"({cab}: {h[cab]} s) em {rotulo}: nenhum pedido depois dele")
    return criada


def confere_colecao(cliente, biblioteca, chave, raiz=False):
    """Confere que a coleção de `chave` existe em `biblioteca`, pela via do cliente. Ausente é
    DADOS, nomeando biblioteca e chave; com `raiz`, coleção dentro de outra também é DADOS. Só
    leitura: nada se cria."""
    caminho = f"{biblioteca}/collections/{chave}"
    status, h, texto = cliente.pedido("GET", caminho, aceitar=(404,))
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        raise DadosInvalidos(f"coleção {chave} ausente em {biblioteca} (via {cliente.via}): a "
                             f"chave de `[zotero]` não aponta uma coleção dessa biblioteca; "
                             f"nada foi criado")
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    _sem_espera(h, rotulo)
    try:
        doc = json.loads(texto)
        mae = (doc.get("data") or {}).get("parentCollection")
    except (json.JSONDecodeError, AttributeError):
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
    if raiz and mae:
        raise DadosInvalidos(f"coleção {chave} de {biblioteca} está dentro de {mae}: a coleção "
                             f"das buscas fica na raiz da biblioteca; nada foi criado")
    return doc


def colecao_das_buscas(ctx, cliente):
    """(biblioteca, chave) da coleção das buscas, pelo par `[zotero] search_library` e
    `[zotero] search_collection`, conferido na raiz da biblioteca. Só leitura: ausente é
    DADOS, e nada se cria."""
    biblioteca, chave = ctx.config.buscas()
    confere_colecao(cliente, biblioteca, chave, raiz=True)
    return biblioteca, chave


def _versao_do_documento(doc, rotulo):
    """A versão de um documento do Zotero, no topo ou em `data`; ausente é FONTE_EXTERNA."""
    versao = doc.get("version")
    if versao is None:
        versao = (doc.get("data") or {}).get("version")
    try:
        return int(versao)
    except (TypeError, ValueError):
        raise FonteExterna(f"versão ausente na resposta de {rotulo}") from None


def versao_da_colecao(cliente, biblioteca, chave):
    """A versão corrente da coleção, lida na hora da escrita."""
    caminho = f"{biblioteca}/collections/{chave}"
    doc = confere_colecao(cliente, biblioteca, chave)
    return _versao_do_documento(doc, cliente.rotulo("GET", caminho))


def mover_colecao(cliente, biblioteca, chave, mae, versao=None):
    """Move a coleção `chave` para a mãe `mae`, trocando só `parentCollection`.

    Um pedido único, com `If-Unmodified-Since-Version`; conflito, erro da fonte ou pedido de
    espera interrompem sem nova tentativa."""
    if versao is None:
        versao = versao_da_colecao(cliente, biblioteca, chave)
    caminho = f"{biblioteca}/collections/{chave}"
    try:
        status, h, _ = cliente.pedido(
            "PATCH", caminho, {"parentCollection": mae},
            {"If-Unmodified-Since-Version": str(versao)})
    except Conflito:
        raise FonteExterna(
            f"conflito de versão ao mover a coleção {chave} para {mae}: a coleção mudou no "
            f"Zotero depois da leitura; nada foi repetido") from None
    rotulo = cliente.rotulo("PATCH", caminho)
    if status != 204:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    _sem_espera(h, rotulo)


def apagar_colecao(cliente, biblioteca, chave, versao=None):
    """Apaga a coleção `chave`, um pedido único com `If-Unmodified-Since-Version`.

    A coleção é apagada; os itens continuam na biblioteca, e a coleção some da pertença
    deles."""
    if versao is None:
        versao = versao_da_colecao(cliente, biblioteca, chave)
    caminho = f"{biblioteca}/collections/{chave}"
    try:
        status, h, _ = cliente.pedido(
            "DELETE", caminho, None,
            {"If-Unmodified-Since-Version": str(versao)})
    except Conflito:
        raise FonteExterna(
            f"conflito de versão ao apagar a coleção {chave}: a coleção mudou no Zotero "
            f"depois da leitura; nada foi repetido") from None
    rotulo = cliente.rotulo("DELETE", caminho)
    if status != 204:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    _sem_espera(h, rotulo)


def apagar_itens(cliente, biblioteca, chaves, versao):
    """Apaga os itens em lotes de até 50, um pedido por lote, com a versão da biblioteca.

    `versao` é a versão conferida imediatamente antes do lote; mudança entre a conferência e
    o pedido chega como conflito (HTTP 412) e interrompe sem nova tentativa. Devolve os
    cabeçalhos do último lote."""
    chaves = [str(c) for c in chaves if c]
    h = {}
    for i in range(0, len(chaves), 50):
        lote = chaves[i:i + 50]
        caminho = (f"{biblioteca}/items?"
                   + urllib.parse.urlencode({"itemKey": ",".join(lote)}))
        try:
            status, h, _ = cliente.pedido(
                "DELETE", caminho, None,
                {"If-Unmodified-Since-Version": str(versao)})
        except Conflito:
            raise FonteExterna(
                f"conflito de versão ao apagar o lote de {len(lote)} item(ns) "
                f"(começa em {lote[0]}): a biblioteca mudou desde a conferência; nada foi "
                f"repetido") from None
        rotulo = cliente.rotulo("DELETE", caminho)
        if status != 204:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        _sem_espera(h, rotulo)
    return h


def item_na_lixeira(cliente, biblioteca, chave):
    """(existe, na_lixeira) do item depois da exclusão: ausente é (False, False); encontrado
    com `deleted` é (True, True). Só leitura."""
    caminho = (f"{biblioteca}/items/{chave}?"
               + urllib.parse.urlencode({"format": "json", "includeTrashed": "1"}))
    status, h, texto = cliente.pedido("GET", caminho, aceitar=(404,))
    rotulo = cliente.rotulo("GET", caminho)
    if status == 404:
        return False, False
    if status != 200:
        raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
    _sem_espera(h, rotulo)
    try:
        doc = json.loads(texto)
    except json.JSONDecodeError:
        raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
    return True, bool((doc.get("data") or {}).get("deleted"))


# ------------------------------------------------------------------------ campos
def doi_do_item(dado):
    """DOI do campo DOI ou, na falta, da linha `DOI:` do campo extra; normalizado."""
    valor = (dado.get("DOI") or "").strip()
    if not valor:
        for linha in (dado.get("extra") or "").splitlines():
            if linha.strip().lower().startswith("doi:"):
                valor = linha.split(":", 1)[1].strip()
                break
    return _doi.normaliza(valor)


def campos(item):
    """Os campos de uma semente extraídos do item, sem transcrição."""
    dado = item.get("data") or {}
    autores = []
    for c in dado.get("creators") or []:
        if c.get("creatorType") != "author":
            continue
        if c.get("lastName"):
            autores.append(", ".join(x for x in (c["lastName"].strip(),
                                                 (c.get("firstName") or "").strip()) if x))
        elif (c.get("name") or "").strip():
            autores.append(c["name"].strip())
    data = str((item.get("meta") or {}).get("parsedDate") or "")
    tipo = dado.get("itemType") or ""
    veiculo = dado.get(VEICULO[tipo], "") if tipo in VEICULO else next(
        (dado[c] for c in _VEICULOS if dado.get(c)), "")
    return {
        "chave_item": item.get("key") or dado.get("key") or "",
        "versao_item": item.get("version", dado.get("version")),
        "tipo": tipo,
        "doi": doi_do_item(dado),
        "autores": autores,
        "ano": int(data[:4]) if data[:4].isdigit() else None,
        "titulo": (dado.get("title") or "").strip(),
        "veiculo": (veiculo or "").strip(),
        "volume": (dado.get("volume") or "").strip(),
        "numero": (dado.get("issue") or "").strip(),
        "paginas": (dado.get("pages") or "").strip(),
        "resumo": (dado.get("abstractNote") or "").strip(),
        "palavras_chave": [t["tag"] for t in dado.get("tags") or [] if t.get("tag")],
        "idioma": (dado.get("language") or "").strip(),
        "extra": (dado.get("extra") or "").strip(),
        "colecoes": list(dado.get("collections") or []),
    }


def por_doi(doc):
    """{DOI normalizado: [campos dos itens com esse DOI]}; item sem DOI fica sob ""."""
    saida = {}
    for item in doc.get("itens") or []:
        c = campos(item)
        saida.setdefault(c["doi"], []).append(c)
    return saida


def campos_vazios(c, pedidos):
    """Os campos pedidos que estão vazios no item, na ordem em que foram pedidos.

    `c` é o que `campos()` devolve; `pedidos` é a lista de `campos`. `resumo` e `idioma`
    vazios são texto em branco; `palavras_chave` vazio é item sem nenhuma etiqueta."""
    vazios = []
    for campo in pedidos:
        valor = c.get(campo)
        if campo == "palavras_chave":
            if not valor:
                vazios.append(campo)
        elif not str(valor or "").strip():
            vazios.append(campo)
    return vazios


def linha_proveniencia(campo, fonte, data=None):
    """A linha que o complemento acrescenta ao `Extra` do item: campo, fonte e data."""
    data = data or datetime.date.today().isoformat()
    return f"rsl-complemento: {campo} {fonte} {data}"


# ------------------------------------------------------------------------- cópia
def le_copia(caminho):
    """A cópia gravada; ausente ou ilegível é DADOS, com a indicação de
    `sementes sincronizar --gravar`."""
    caminho = pathlib.Path(caminho)
    if not caminho.exists():
        raise DadosInvalidos(f"cópia da coleção do Zotero {relativo(caminho)} ausente — "
                             f"gravá-la com  {CMD_COPIAR}")
    try:
        doc = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        raise DadosInvalidos(f"cópia da coleção do Zotero {relativo(caminho)} ilegível "
                             f"({e}) — regravá-la com  {CMD_COPIAR}") from None
    faltam = [c for c in ("biblioteca", "colecao", "versao", "lida_em", "itens")
              if c not in doc] if isinstance(doc, dict) else ["(não é objeto JSON)"]
    if faltam or not isinstance(doc.get("itens"), list):
        raise DadosInvalidos(f"cópia da coleção do Zotero {relativo(caminho)} fora da forma "
                             f"(falta {', '.join(faltam) or 'a lista de itens'}) — regravá-la "
                             f"com  {CMD_COPIAR}")
    return doc


def _rotulo(doi, c):
    return doi or f"(sem DOI, item {c['chave_item']})"


def diferencas(anterior, nova):
    """Linhas do relato: itens acrescentados, retirados e campos alterados, por DOI."""
    def indice(doc):
        saida = {}
        for item in (doc or {}).get("itens") or []:
            c = campos(item)
            saida[c["doi"] or f"chave:{c['chave_item']}"] = c
        return saida
    antes, depois = indice(anterior), indice(nova)
    linhas = []
    for k in depois:
        if k not in antes:
            linhas.append(f"  + acrescentado: {_rotulo(depois[k]['doi'], depois[k])} — "
                          f"{depois[k]['titulo'][:70]}")
    for k in antes:
        if k not in depois:
            linhas.append(f"  - retirado: {_rotulo(antes[k]['doi'], antes[k])} — "
                          f"{antes[k]['titulo'][:70]}")
    for k in depois:
        if k in antes:
            for campo in COMPARADOS:
                a, b = antes[k][campo], depois[k][campo]
                if a != b:
                    linhas.append(f"  ~ alterado: {_rotulo(depois[k]['doi'], depois[k])} "
                                  f"{campo}: {_curto(a)!r} → {_curto(b)!r}")
    return linhas


def _curto(valor, n=90):
    texto = "; ".join(valor) if isinstance(valor, list) else str(valor if valor is not None
                                                                  else "")
    return texto if len(texto) <= n else texto[:n - 1] + "…"


def grava_texto(destino, texto, chave=None):
    """Grava num temporário do mesmo diretório e só então substitui o anterior: interrupção
    no meio deixa o anterior intacto e nenhum arquivo parcial com o nome final. Se o texto
    contiver a chave da API, nada se grava (garantia, não conferência posterior)."""
    if chave and chave in texto:
        raise FonteExterna("o conteúdo a gravar contém a chave da API; nada foi gravado")
    destino = pathlib.Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=destino.parent, prefix=f".{destino.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(texto)
        os.replace(tmp, destino)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def grava_json(destino, doc, chave=None):
    """O documento em JSON, gravado por `grava_texto`."""
    grava_texto(destino, json.dumps(doc, ensure_ascii=False, indent=1) + "\n", chave)


def _registros_ris(texto):
    return sum(1 for l in texto.splitlines() if l.startswith("ER  -"))


def obtem_exportacao(cliente, biblioteca, colecao, destino):
    """A exportação de uma coleção de execução, em RIS, pela via do cliente, paginada
    (`limit`, `start`, `Total-Results`), gravada em `destino` só depois de lida por inteiro.
    Devolve o número de registros. Página fora do esperado, pedido de espera ou erro param
    sem novo pedido, e o arquivo anterior fica intacto."""
    paginas, inicio, total = [], 0, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/collections/{colecao}/items/top?"
                   + urllib.parse.urlencode({"format": "ris", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        _sem_espera(h, rotulo)
        try:
            total = int(h["total-results"])
        except (KeyError, ValueError):
            raise FonteExterna(f"resposta sem `Total-Results` em {rotulo}; nada foi "
                               f"gravado") from None
        n = _registros_ris(texto)
        if n == 0 and inicio < total:
            raise FonteExterna(f"página vazia em {rotulo} com {inicio} de {total} registros "
                               f"lidos; nada foi gravado")
        paginas.append(texto.strip("\n"))
        inicio += n
    if inicio != total:
        raise FonteExterna(f"{inicio} registros lidos de {total} anunciados em "
                           f"{biblioteca}/collections/{colecao}; nada foi gravado")
    if total == 0:
        # A via local responde 200, sem itens, também à coleção que não existe mais; e
        # execução sem registros não tem exportação. Nada se grava.
        raise DadosInvalidos(f"coleção {colecao} de {biblioteca} sem itens (vazia ou "
                             f"inexistente, via {cliente.via}); nada foi gravado")
    grava_texto(destino, "\n\n".join(paginas) + "\n", cliente.chave)
    return inicio


def _configurado(ctx):
    return ctx.config.biblioteca(), ctx.config.valor("zotero.seeds_collection")


def _acesso(cliente):
    """O que se imprime da via: o nome e, na web, só os quatro últimos caracteres da chave."""
    return f"via {cliente.via}" + (f", chave {mascara(cliente.chave)}" if cliente.chave else "")


def via_da_copia(doc):
    """A via que leu a cópia; a cópia gravada antes do registro da via é da via web, a única
    que havia."""
    return doc.get("via") or "web"


def origem_das_sementes(z):
    """A origem das sementes de `d["zotero"]`, para os relatórios: a coleção viva, com via,
    coleção, versão e data e hora, ou o instantâneo, com via e data e hora."""
    if z.get("instantaneo"):
        return (f"instantâneo de {z['colecao']} em {z['biblioteca']}, lido em {z['lida_em']} "
                f"(via {z['via']}); sem conferência")
    return (f"coleção viva {z['colecao']} de {z['biblioteca']}, versão {z['versao']}, lida em "
            f"{z['lida_em']} (via {z['via']})")


def copia(ctx, cliente):
    """Lê a coleção, relata a diferença para a cópia anterior e grava a nova cópia."""
    biblioteca, colecao = _configurado(ctx)
    # A conferência precede a leitura: na via local, chave morta responde 200 sem itens, e a
    # cópia seria gravada vazia. `completa` não a repete: ele planeja sobre a cópia e não abre
    # a coleção, então não precisa de pedido ao Zotero.
    confere_colecao(cliente, biblioteca, colecao)
    destino = ctx.config.caminho("temporarios.zotero")
    anterior = le_copia(destino) if destino.exists() else None
    nova = le_colecao(cliente, biblioteca, colecao)
    linhas = diferencas(anterior, nova)
    print(f"Coleção {colecao} de {biblioteca}: {len(nova['itens'])} itens, versão "
          f"{nova['versao']} da biblioteca, lida em {nova['lida_em']} ({_acesso(cliente)})")
    if anterior is None:
        print("Sem cópia anterior: todos os itens entram como acrescentados.")
    else:
        print(f"Diferença para a cópia anterior (versão {anterior['versao']}, lida em "
              f"{anterior['lida_em']}"
              + (f", via {anterior['via']}" if anterior.get("via") else "")
              + f"): {len(linhas) or 'nenhuma'}")
        if via_da_copia(anterior) != cliente.via:
            print(f"AVISO: a cópia anterior foi lida pela via {via_da_copia(anterior)} e esta, "
                  f"pela via {cliente.via}. A versão não se compara entre vias, e a ordem das "
                  f"etiquetas pode diferir sem mudança de conteúdo. A premissa é manter a mesma "
                  f"via em toda a sessão.")
    for l in linhas:
        print(l)
    grava_json(destino, nova, cliente.chave)
    marcador.grava(destino, marcador_de_doc(nova))
    print(f"Cópia gravada em {relativo(destino)}.")
    return nova


# -------------------------------------------------------------------- complemento
def plano(itens, pedidos, respostas, dois=None):
    """O que o complemento grava, por item.

    `itens`: os itens do alvo; `pedidos`: os campos de `[metadados] campos` (ou de
    `--campos`); `respostas`: {DOI: {campo: valor, "fonte_resumo": fonte}} do cache de
    metadados; `dois`, quando dado, restringe os itens a esses DOIs (o arquivo de sementes).
    Só entra no plano o item com campo pedido vazio, e só o campo que a resposta preenche.
    Devolve (ações, fora, sem_doi): `fora`, os itens cujo DOI não está em `dois`; `sem_doi`,
    os itens sem DOI que não são de `fora` (o alvo do complemento os relata por título)."""
    acoes, fora, sem_doi = [], [], []
    for item in itens:
        c = campos(item)
        if dois is not None and c["doi"] not in dois:
            fora.append(c)
            continue
        if not c["doi"]:
            sem_doi.append(c)
            continue
        vazios = campos_vazios(c, pedidos)
        if not vazios:
            continue
        r = respostas.get(c["doi"]) or {}
        acao = {"item": item, "campos": c, "resumo": None, "etiquetas": [],
                "idioma": None, "proveniencia": []}
        if "resumo" in vazios and r.get("resumo"):
            acao["resumo"] = r["resumo"]
            acao["proveniencia"].append(("resumo", r.get("fonte_resumo") or "fonte externa"))
        if "palavras_chave" in vazios and r.get("palavras_chave"):
            acao["etiquetas"] = [t for t in r["palavras_chave"] if t]
            if acao["etiquetas"]:
                acao["proveniencia"].append(("palavras_chave", "OpenAlex"))
        if "idioma" in vazios and r.get("idioma"):
            acao["idioma"] = r["idioma"]
            acao["proveniencia"].append(("idioma", "OpenAlex"))
        if acao["proveniencia"]:
            acoes.append(acao)
    return acoes, fora, sem_doi


def corpo_da_acao(acao, colecao=None, data=None):
    """O PATCH de uma ação: só os campos que mudam; etiquetas e `Extra` anteriores
    preservados, e a linha de proveniência de cada campo acrescentada ao `Extra`."""
    dado = acao["item"].get("data") or {}
    corpo = {}
    if acao.get("resumo"):
        corpo["abstractNote"] = acao["resumo"]
    if acao.get("etiquetas"):
        corpo["tags"] = list(dado.get("tags") or []) + [
            {"tag": t, "type": ETIQUETA_AUTOMATICA} for t in acao["etiquetas"]]
    if acao.get("idioma"):
        corpo["language"] = acao["idioma"]
    if acao.get("proveniencia"):
        anterior = (dado.get("extra") or "").strip("\n")
        linhas = [linha_proveniencia(campo, fonte, data)
                  for campo, fonte in acao["proveniencia"]]
        corpo["extra"] = (anterior + "\n" if anterior else "") + "\n".join(linhas)
    if acao.get("retirar"):
        corpo["collections"] = [c for c in dado.get("collections") or [] if c != colecao]
    if acao.get("acrescentar"):
        atuais = list(dado.get("collections") or [])
        corpo["collections"] = atuais + ([] if colecao in atuais else [colecao])
    return corpo


def imprime_plano(acoes, fora=(), sem_doi=(), nao_consultados=0):
    """O plano por item: campos a gravar e a fonte de cada um; itens sem DOI e DOIs ainda
    não consultados, quando o alvo os tem."""
    print(f"Plano: {len(acoes)} item(ns) com algo a gravar.")
    for x in acoes:
        c = x["campos"]
        partes = []
        for campo, fonte in x.get("proveniencia") or []:
            if campo == "resumo":
                partes.append(f"resumo ({len(x['resumo'].split())} palavras, {fonte})")
            elif campo == "palavras_chave":
                partes.append(f"{len(x['etiquetas'])} etiqueta(s) automática(s) ({fonte}): "
                              + "; ".join(x["etiquetas"]))
            else:
                partes.append(f"idioma {x['idioma']} ({fonte})")
        print(f"  {c['doi']}: " + " + ".join(partes))
    if fora:
        print(f"Itens da coleção fora do arquivo de sementes ({len(fora)}), só relatados:")
        for c in fora:
            print(f"  {_rotulo(c['doi'], c)} — {c['titulo'][:70]}")
    if sem_doi:
        print(f"Itens sem DOI ({len(sem_doi)}), não consultados nem gravados:")
        for c in sem_doi:
            print(f"  {c['chave_item']} — {c['titulo'][:70] or '(sem título)'}")
    if nao_consultados:
        print(f"DOIs ainda não consultados no cache de metadados: {nao_consultados} "
              f"(com --gravar, a consulta é uma por DOI, com pausa).")


def aplica(cliente, biblioteca, colecao, acoes, feitas=None,
           depois="da cópia", refazer=f"Rodar  {CMD_COPIAR}  e refazer o plano"):
    """Grava as ações item a item, com o controle de versão do item. Para no primeiro
    conflito, limite ou pedido de espera, sem nova tentativa. Devolve as ações gravadas;
    `feitas`, quando dada, é a lista das já gravadas na mesma execução, que a interrupção
    nomeia e que recebe as novas."""
    feitas = [] if feitas is None else feitas
    for x in acoes:
        c = x["campos"]
        rotulo = _rotulo(c["doi"], c)
        caminho = f"{biblioteca}/items/{c['chave_item']}"
        try:
            status, h, _ = cliente.pedido(
                "PATCH", caminho, corpo_da_acao(x, colecao),
                {"If-Unmodified-Since-Version": str(c["versao_item"])})
        except Conflito:
            _interrompe(feitas, f"conflito de versão no item {rotulo}: o item mudou no "
                                f"Zotero depois {depois}. {refazer}")
        except FonteExterna as e:
            _interrompe(feitas, f"no item {rotulo}: {e}")
        if status != 204:
            _interrompe(feitas, f"resposta HTTP {status} no item {rotulo}")
        feitas.append(x)
        print(f"  gravado: {rotulo}")
        if h.get("backoff") or h.get("retry-after"):
            _interrompe(feitas, f"pedido de espera do Zotero depois do item {rotulo}")
    return feitas


def _interrompe(feitas, motivo):
    raise FonteExterna(f"gravação interrompida, sem nova tentativa — {motivo}. "
                       f"{len(feitas)} item(ns) gravado(s) antes da interrupção"
                       + (": " + ", ".join(_rotulo(x["campos"]["doi"], x["campos"])
                                           for x in feitas) if feitas else ""))


def ponto_de_restauracao(ctx, destino, lida=None):
    """Guarda a cópia corrente em `[temporarios] restauracao`, dentro da pasta de temporários,
    antes da primeira gravação. Sem cópia gravada, guarda `lida`, a coleção lida antes da
    gravação."""
    agora = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
    pasta = ctx.config.caminho("temporarios.restauracao")
    pasta.mkdir(parents=True, exist_ok=True)
    alvo = pasta / f"{pathlib.Path(destino).stem}_antes_{agora}.json"
    if pathlib.Path(destino).exists() or lida is None:
        shutil.copyfile(destino, alvo)
    else:
        grava_json(alvo, lida)
    return alvo


def completa(ctx, cliente, gravar=False):
    """A etapa de complemento das sementes: imprime o plano e, com `gravar`, aplica-o e
    regrava a cópia. Os campos vêm de `[metadados] campos`, e só o campo vazio no item entra
    no plano. Não devolve nada: o plano, para inspeção, é `plano()`."""
    from .metadados import CROSSREF, OPENALEX, respostas_gravadas, tem_resultado  # noqa: PLC0415
    biblioteca, colecao = _configurado(ctx)
    destino = ctx.config.caminho("temporarios.zotero")
    doc = le_copia(destino)
    if (doc["biblioteca"], doc["colecao"]) != (biblioteca, colecao):
        raise DadosInvalidos(f"a cópia {relativo(destino)} é de {doc['colecao']} em "
                             f"{doc['biblioteca']}, e [zotero] aponta {colecao} em "
                             f"{biblioteca} — rodar  {CMD_COPIAR}")
    if via_da_copia(doc) != cliente.via:
        raise DadosInvalidos(f"a cópia {relativo(destino)} foi lida pela via "
                             f"{via_da_copia(doc)}, e [zotero] acesso é {cliente.via}: as "
                             f"versões de item só valem na via que as leu, e o plano daria "
                             f"conflito em todo item. Manter a mesma via em toda a sessão, ou "
                             f"rodar  {CMD_COPIAR}  pela via {cliente.via}. Nada foi pedido ao "
                             f"Zotero")
    sementes = [e for e in ctx.protocolo()["sementes"] if e.get("doi")]
    dois = {_doi.normaliza(e["doi"]) for e in sementes}
    pedidos = ctx.config.valor("metadados.campos")
    sem_cache = not any(tem_resultado(ctx, f, sementes) for f in (OPENALEX, CROSSREF))
    # Cache ausente não é "nada a completar": relata a falta, e o plano não traz campo algum.
    respostas = {} if sem_cache else respostas_gravadas(ctx, dois)
    acoes, fora, _ = plano(doc.get("itens") or [], pedidos, respostas, dois)
    print(f"Cópia lida: versão {doc['versao']}, lida em {doc['lida_em']}.")
    print(f"Campos do complemento: {', '.join(pedidos)}.")
    if sem_cache:
        print(f"Nenhuma resposta da OpenAlex nem do Crossref no cache "
              f"{relativo(ctx.config.caminho('temporarios.metadados'))} ([temporarios] metadados) para as "
              f"sementes: o plano não completa campo algum. A etapa de metadados de  "
              f"{CMD_COPIAR}  as consulta antes do complemento.")
    imprime_plano(acoes, fora)
    if not gravar:
        print("Sem --gravar: nada foi gravado no Zotero.")
        return
    if not acoes:
        print("Nada a gravar.")
        return
    alvo = ponto_de_restauracao(ctx, destino)
    print(f"Ponto de restauração: {relativo(alvo)}  ({_acesso(cliente)})")
    aplica(cliente, biblioteca, colecao, acoes)
    copia(ctx, cliente)


# ----------------------------------------------------------------- sincronização
# O arquivo de sementes comanda a pertença à coleção de sementes; o Zotero guarda os dados.
# `sementes sincronizar` compara os dois, acrescenta à coleção o item da biblioteca com o DOI
# da semente, cria o item pelo registro do DOI quando a biblioteca não o tem, retira da coleção
# (nunca da biblioteca) o item de topo fora do arquivo e, com `--gravar`, encadeia a cópia da
# coleção, os metadados (OpenAlex e Crossref) e o complemento do Zotero.
CMD_SINCRONIZAR = "python3 -m rsl sementes sincronizar"
ETAPAS = ("cópia da coleção", "metadados pela OpenAlex",
          "complemento do resumo pelo Crossref", "complemento do Zotero")


def procura_doi(cliente, biblioteca, doi):
    """Os itens de topo da biblioteca com o DOI, pela via do cliente: um pedido por página,
    com `q` e `qmode=everything`. Como `q` busca por trecho, só conta o item cujo DOI
    normalizado (campo DOI ou linha `DOI:` do extra) é o procurado."""
    alvo = _doi.normaliza(doi)
    achados, inicio, total = [], 0, None
    while total is None or inicio < total:
        caminho = (f"{biblioteca}/items/top?"
                   + urllib.parse.urlencode({"q": alvo, "qmode": "everything",
                                             "format": "json", "limit": POR_PAGINA,
                                             "start": inicio}))
        status, h, texto = cliente.pedido("GET", caminho)
        rotulo = cliente.rotulo("GET", caminho)
        if status != 200:
            raise FonteExterna(f"resposta HTTP {status} em {rotulo}")
        _sem_espera(h, rotulo)
        try:
            pagina = json.loads(texto)
            total = int(h.get("total-results", len(pagina)))
        except (json.JSONDecodeError, ValueError):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}") from None
        if not isinstance(pagina, list):
            raise FonteExterna(f"resposta fora do formato esperado em {rotulo}")
        achados += [i for i in pagina if doi_do_item(i.get("data") or {}) == alvo]
        if not pagina:
            break
        inicio += len(pagina)
    return achados


def plano_sincronizacao(ctx, cliente, sementes, doc, abrir=None, pausa=None):
    """O plano da sincronização: {"acrescentar", "criar", "retirar", "pendencia"}, cada um
    uma lista, a partir das sementes lidas, da coleção lida (`doc`) e, para cada semente sem
    item na coleção, da busca do DOI na biblioteca e, sem achado, do registro do DOI
    (`metaexecucao.registro_do_doi`, com `abrir` e `pausa`, em segundos, entre as consultas).
    Mais de um item com o DOI é
    pendência, sem escolha; o item de topo fora do arquivo, com ou sem DOI, é retirado."""
    from . import metadados as M                                    # noqa: PLC0415
    biblioteca, colecao = doc["biblioteca"], doc["colecao"]
    pausa = M.Pausa(M.PAUSA if pausa is None else pausa)
    p = {"acrescentar": [], "criar": [], "retirar": [], "pendencia": []}
    indice = por_doi(doc)
    dois = set()
    for e in sementes:
        alvo = _doi.normaliza(e["doi"])
        dois.add(alvo)
        na_colecao = indice.get(alvo) or []
        if len(na_colecao) == 1:
            continue
        if na_colecao:
            p["pendencia"].append({"semente": e, "motivo": (
                f"{len(na_colecao)} itens da coleção têm esse DOI: "
                f"{', '.join(c['chave_item'] for c in na_colecao)}; nenhum foi escolhido")})
            continue
        achados = procura_doi(cliente, biblioteca, e["doi"])
        if len(achados) == 1:
            p["acrescentar"].append({"semente": e, "item": achados[0],
                                     "campos": campos(achados[0])})
            continue
        if achados:
            p["pendencia"].append({"semente": e, "motivo": (
                f"{len(achados)} itens da biblioteca têm esse DOI: "
                f"{', '.join(i.get('key', '?') for i in achados)}; nenhum foi escolhido")})
            continue
        try:
            r = M.registro_do_doi(ctx, e["doi"], abrir, pausa)
        except FonteExterna as erro:
            raise FonteExterna(f"semente {e['id']} ({e['doi']}): {erro}; nenhuma nova "
                               f"tentativa nem consulta a outra fonte para essa semente, e "
                               f"nada foi gravado no Zotero") from None
        if r["fonte"] is None:
            p["pendencia"].append({"semente": e, "motivo": (
                f"o DOI não está na biblioteca, e o item não se cria: "
                f"{'; '.join(r['tentadas'])} — falta {', '.join(r['faltam'])}")})
            continue
        dado, notas = M.item_do_registro(r["registro"], e["doi"], colecao)
        p["criar"].append({"semente": e, "dado": dado, "fonte": M.FONTES[r["fonte"]]["nome"],
                           "notas": r["tentadas"] + notas})
    for item in doc.get("itens") or []:
        c = campos(item)
        if c["doi"] not in dois:
            p["retirar"].append({"item": item, "campos": c})
    return p


def a_gravar(p):
    return len(p["acrescentar"]) + len(p["criar"]) + len(p["retirar"])


def _autoria_do_dado(dado):
    nomes = [c.get("lastName") or c.get("name") or "" for c in dado.get("creators") or []]
    return "; ".join(nomes[:3]) + ("; …" if len(nomes) > 3 else "")


def imprime_sincronizacao(p, colecao):
    """O plano por semente e por item."""
    if not a_gravar(p) and not p["pendencia"]:
        print("Coleção alinhada ao arquivo de sementes: não há alinhamento a fazer.")
        return
    print(f"Plano: {len(p['acrescentar'])} a acrescentar da biblioteca, {len(p['criar'])} a "
          f"criar, {len(p['retirar'])} a retirar da coleção, {len(p['pendencia'])} "
          f"pendência(s).")
    for x in p["acrescentar"]:
        e, c = x["semente"], x["campos"]
        outras = [k for k in c["colecoes"] if k != colecao]
        print(f"  {e['id']} {e['doi']}: acrescentar à coleção o item {c['chave_item']} da "
              f"biblioteca — {c['titulo'][:70]}"
              + (f" (o item continua também em {', '.join(outras)})" if outras else ""))
    for x in p["criar"]:
        e, d = x["semente"], x["dado"]
        print(f"  {e['id']} {e['doi']}: criar item ({d['itemType']}) pelo registro "
              f"{'do' if x['fonte'] == 'Crossref' else 'da'} {x['fonte']} — "
              f"{_autoria_do_dado(d)} ({d['date']}). {d['title'][:70]}")
        for n in x["notas"]:
            print(f"      {n}")
    for x in p["retirar"]:
        c = x["campos"]
        print(f"  item {c['chave_item']} ({c['doi'] or 'sem DOI'}): retirar da coleção (o "
              f"item continua na biblioteca) — {c['titulo'][:70] or '(sem título)'}")
    for x in p["pendencia"]:
        e = x["semente"]
        print(f"  {e['id']} {e['doi']}: pendência — {x['motivo']}")


def cria_item(cliente, biblioteca, dado, rotulo, feitas):
    """Cria um item por pedido (`POST`, com `Zotero-Write-Token`). Resposta com `failed`,
    sem `successful` ou com pedido de espera interrompe, nomeando os já gravados."""
    caminho = f"{biblioteca}/items"
    try:
        status, h, texto = cliente.pedido("POST", caminho, [dado],
                                          {"Zotero-Write-Token": uuid.uuid4().hex})
    except FonteExterna as e:
        _interrompe(feitas, f"na criação do item de {rotulo}: {e}")
    try:
        resposta = json.loads(texto)
        falha = (resposta.get("failed") or {}).get("0")
        sucesso = (resposta.get("successful") or {}).get("0")
        chave = (sucesso or {}).get("key") or (resposta.get("success") or {}).get("0")
    except (json.JSONDecodeError, AttributeError):
        _interrompe(feitas, f"resposta fora do formato esperado na criação do item de "
                            f"{rotulo}")
    if falha or not chave:
        motivo = (falha or {}).get("message", "") if isinstance(falha, dict) else falha
        _interrompe(feitas, f"item de {rotulo} não criado"
                            + (f": {motivo}" if motivo else " (resposta sem `successful`)"))
    feitas.append({"campos": {"doi": _doi.normaliza(dado.get("DOI")), "chave_item": chave}})
    print(f"  criado: {rotulo} → item {chave}")
    if h.get("backoff") or h.get("retry-after"):
        _interrompe(feitas, f"pedido de espera do Zotero depois da criação do item de {rotulo}")
    return chave


def grava_sincronizacao(cliente, biblioteca, colecao, p):
    """Grava o plano item a item, na ordem acrescentar → criar → retirar: interrompida, a
    coleção nunca fica com menos sementes do arquivo do que tinha. Devolve os gravados."""
    feitas = []
    refazer = f"Refazer o plano com  {CMD_SINCRONIZAR}"
    aplica(cliente, biblioteca, colecao,
           [{"item": x["item"], "campos": x["campos"], "resumo": None, "etiquetas": [],
             "retirar": False, "acrescentar": True} for x in p["acrescentar"]],
           feitas, "da busca na biblioteca", refazer)
    for x in p["criar"]:
        cria_item(cliente, biblioteca, x["dado"], f"{x['semente']['id']} "
                                                  f"({x['semente']['doi']})", feitas)
    aplica(cliente, biblioteca, colecao,
           [{"item": x["item"], "campos": x["campos"], "resumo": None, "etiquetas": [],
             "retirar": True} for x in p["retirar"]],
           feitas, "da leitura da coleção", refazer)
    return feitas


def sincroniza(ctx, cliente, sementes, gravar=False, abrir=None, pausa=None):
    """Lê a coleção, imprime o plano e, com `gravar` e algo a alinhar, guarda o ponto de
    restauração e grava. Sem `gravar`, nada vai ao Zotero nem à cópia (só o cache de
    metadados recebe as respostas consultadas). Devolve o plano."""
    biblioteca, colecao = _configurado(ctx)
    confere_colecao(cliente, biblioteca, colecao)
    doc = le_colecao(cliente, biblioteca, colecao)
    print(f"Coleção {colecao} de {biblioteca}: {len(doc['itens'])} itens, versão "
          f"{doc['versao']} da biblioteca, lida em {doc['lida_em']} ({_acesso(cliente)}); "
          f"arquivo de sementes {ctx.caminho_sementes}: {len(sementes)} sementes.")
    p = plano_sincronizacao(ctx, cliente, sementes, doc, abrir, pausa)
    imprime_sincronizacao(p, colecao)
    if not gravar:
        return p
    if not a_gravar(p):
        print("Nada a alinhar: nenhum ponto de restauração.")
        return p
    destino = ctx.config.caminho("temporarios.zotero")
    alvo = ponto_de_restauracao(ctx, destino, doc)
    print(f"Ponto de restauração: {relativo(alvo)}  ({_acesso(cliente)})")
    grava_sincronizacao(cliente, biblioteca, colecao, p)
    return p


def _etapa(nome, funcao):
    """Executa uma etapa encadeada; a falha sobe com o código dela, prefixada pelo nome."""
    print(f"\n== {nome}")
    try:
        return funcao()
    except ErroRSL as e:
        e.args = (f"etapa \"{nome}\" de `sementes sincronizar --gravar`: {e}",)
        raise


def encadeia(ctx, cliente, p, abrir=None, pausa=None):
    """As etapas depois do alinhamento, em ordem, com o mesmo arquivo de sementes e um
    contexto novo depois da cópia (o anterior guarda em memória a cópia velha). A semente
    pendente para o comando com DADOS depois da cópia, antes de `metadados`."""
    from . import metadados as M                                    # noqa: PLC0415
    texto, caminho = ctx.texto_sementes, ctx.caminho_sementes

    def novo():
        return ctx.com_sementes(texto, caminho).com_zotero(None)

    # As etapas seguintes leem a cópia recém-gravada, injetada no contexto: o padrão de
    # `ctx.zotero` agora é a leitura viva, e não se relê a coleção para cada etapa.
    doc = _etapa(ETAPAS[0], lambda: copia(novo(), cliente))
    cx = novo().com_zotero(doc)
    if p["pendencia"]:
        raise DadosInvalidos(
            "semente(s) ainda sem item na coleção depois do alinhamento — "
            + "; ".join(f"{x['semente']['id']} ({x['semente']['doi']}): {x['motivo']}"
                        for x in p["pendencia"])
            + f". A cópia foi regravada; as etapas de metadados e de complemento não "
              f"rodaram. Resolver no Zotero ou no arquivo de sementes e rodar  "
              f"{CMD_SINCRONIZAR} --gravar")
    espera = M.PAUSA if pausa is None else pausa
    _etapa(ETAPAS[1], lambda: M.executa(cx, M.OPENALEX, abrir=abrir, pausa=espera))
    if "resumo" in cx.config.valor("metadados.campos"):
        _etapa(ETAPAS[2], lambda: M.executa(cx, M.CROSSREF, abrir=abrir, pausa=espera))
    _etapa(ETAPAS[3], lambda: completa(cx, cliente, gravar=True))


def arquivo_de_sementes(ctx, caminho):
    """(contexto, aviso): com `--sementes CAMINHO`, o contexto com o texto desse arquivo, e o
    aviso quando ele não é o de `[protocolo] sementes`. Caminho fora da raiz do projeto,
    inexistente ou ilegível é DADOS, antes de qualquer pedido."""
    if not caminho:
        return ctx, None
    raiz = RAIZ.resolve()
    alvo = (RAIZ / caminho).resolve()
    if not alvo.is_relative_to(raiz):
        raise DadosInvalidos(f"--sementes {caminho}: fora da raiz do projeto ({raiz}); o "
                             f"arquivo de sementes fica dentro dela. Nada foi pedido ao Zotero")
    if not alvo.is_file():
        raise DadosInvalidos(f"--sementes {caminho}: arquivo inexistente. Nada foi pedido ao "
                             f"Zotero")
    try:
        texto = alvo.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        raise DadosInvalidos(f"--sementes {caminho}: arquivo ilegível ({e}). Nada foi pedido "
                             f"ao Zotero") from None
    rotulo = relativo(alvo)
    configurado = ctx.config.caminho("protocolo.sementes").resolve()
    aviso = None if alvo == configurado else (
        f"AVISO: o arquivo de sementes desta execução é {rotulo}, e não o de [protocolo] "
        f"sementes ({ctx.config.valor('protocolo.sementes')}). A coleção passa a refletir "
        f"{rotulo}; os demais comandos leem o arquivo configurado e podem reprovar com DADOS.")
    return ctx.com_sementes(texto, rotulo), aviso


def sincronizar(ctx, gravar=False, caminho=None, cliente_=None, abrir=None, pausa=None):
    """`sementes sincronizar`: o arquivo (DADOS) e a leitura das sementes
    (PROTOCOLO_ILEGIVEL) antes de qualquer pedido; depois, o plano e, com `gravar`, a
    gravação e as etapas encadeadas. `cliente_` e `abrir` substituem o cliente e o `urlopen`
    das fontes externas (autoteste)."""
    from .leitura import sementes_do_arquivo                        # noqa: PLC0415
    ctx, aviso = arquivo_de_sementes(ctx, caminho)
    if aviso:
        print(aviso)
    sementes = sementes_do_arquivo(ctx)
    cli = cliente_ or cliente(ctx)
    p = sincroniza(ctx, cli, sementes, gravar, abrir, pausa)
    if not gravar:
        print("Sem --gravar: nada foi gravado no Zotero nem na cópia, e as etapas encadeadas "
              f"({', '.join(ETAPAS)}) não rodaram.")
    else:
        encadeia(ctx, cli, p, abrir, pausa)
        print("\nSincronização concluída: a coleção reflete o arquivo de sementes, e os itens "
              "criados ou acrescentados continuam com a conferência (`verificacao`) a cargo do "
              "pesquisador.")
    if aviso:
        print(aviso)
    return p


def cmd_sincronizar(ctx, a):
    sincronizar(ctx, gravar=a.gravar, caminho=a.sementes)
    return Saida.OK
