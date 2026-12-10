"""Adapters em memória das três fontes externas, para o autoteste: nenhuma conexão se abre.

Zotero: o próprio `Cliente` sobre um servidor falso no nível do `abrir` (`Servidor`,
`ServidorVersoes`, `ServidorColecoes`, `ServidorRIS`), de modo que os casos continuam
exercitando cabeçalhos, códigos de resposta e paginação. Metadados: `Metadados(abrir=servidor)`,
com o mesmo servidor (a OpenAlex e o Crossref respondem no mesmo `abrir`). TemaTres:
`Tematres(chamar)`, com `rede_falsa`.

O `Contexto` do autoteste nasce com `integracoes_do_autoteste`: o adapter que o caso não
entrega recusa a rede real com AssertionError. Rede real no autoteste só por pedido explícito.
"""

import copy
import http.client
import io
import json
import socket
import ssl
import urllib.error
import urllib.parse

from ..dominio.comum import normaliza
from ..erros import FonteExterna
from . import Integracoes
from .metadados import Metadados
from .tematres import Tematres
from .zotero import cliente as ZC


CHAVE_SINTETICA = "autotesteCHAVEsintetica0000wxyz"
CHAVE_LOCAL_SINTETICA = "autotesteLOCALsintetica000lmno"
SERVIDOR_SINTETICO = "autotesteSRV1"


def credenciais_sinteticas():
    return CHAVE_LOCAL_SINTETICA, SERVIDOR_SINTETICO


LOCAL = urllib.parse.urlparse(ZC.API_LOCAL).netloc
WEB = urllib.parse.urlparse(ZC.API).netloc


class Resposta:
    def __init__(self, status, corpo=b"", cabecalhos=None):
        self.status = status
        self.headers = dict(cabecalhos or {})
        self._corpo = corpo

    def read(self):
        return self._corpo

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def erro(url, codigo, cabecalhos=None):
    return urllib.error.HTTPError(url, codigo, f"HTTP {codigo}", cabecalhos or {},
                                  io.BytesIO(b""))


class Servidor:
    """API web do Zotero e OpenAlex em memória. Registra cada pedido (método, URL,
    cabeçalhos, corpo). `falhas`: {nº do pedido (1, 2, …): (código, cabeçalhos)};
    `openalex`: {DOI normalizado: resposta (dict) ou código}."""

    def __init__(self, biblioteca, colecao, itens, openalex=None, falhas=None, crossref=None):
        self.biblioteca, self.colecao = biblioteca, colecao
        self.itens = {i["key"]: copy.deepcopy(i) for i in itens}
        self.versao = max([i["version"] for i in itens] or [1])
        self.openalex = openalex or {}
        self.crossref = crossref or {}
        self.falhas = dict(falhas or {})
        self.pedidos = []
        # Gancho chamado antes de cada pedido ao Zotero, com (método, caminho): edição "na
        # interface" entre a leitura e a escrita. `recusa_criacao`: o POST de criação devolve
        # `failed`.
        self.ao_pedir = None
        self.recusa_criacao = False
        self.criados = []

    def __call__(self, req, timeout=None):
        url = req.full_url
        metodo = req.get_method()
        cab = {k.lower(): v for k, v in req.header_items()}
        corpo = json.loads(req.data.decode("utf-8")) if req.data else None
        self.pedidos.append((metodo, url, cab, corpo))
        n = len(self.pedidos)
        if n in self.falhas:
            codigo, h = self.falhas[n]
            raise erro(url, codigo, h)
        partes = urllib.parse.urlparse(url)
        if partes.netloc == "api.openalex.org":
            doi = urllib.parse.unquote(partes.path.split("/works/doi:", 1)[1])
            r = self.openalex.get(normaliza(doi), 404)
            if isinstance(r, int):
                raise erro(url, r)
            return Resposta(200, json.dumps(r).encode("utf-8"))
        if partes.netloc == "api.crossref.org":
            doi = urllib.parse.unquote(partes.path.split("/works/", 1)[1])
            r = self.crossref.get(normaliza(doi), 404)
            if isinstance(r, int):
                raise erro(url, r)
            return Resposta(200, json.dumps(r).encode("utf-8"))
        caminho = partes.path.lstrip("/")
        if partes.netloc == LOCAL:
            if not caminho.startswith("api/"):
                raise erro(url, 404)
            caminho = caminho[len("api/"):]
        if metodo == "GET" and caminho == f"{self.biblioteca}/collections/{self.colecao}":
            return Resposta(200, json.dumps(
                {"key": self.colecao,
                 "data": {"key": self.colecao, "name": "sementes",
                          "parentCollection": False}}).encode("utf-8"))
        if metodo == "GET" and caminho == (f"{self.biblioteca}/collections/{self.colecao}"
                                           f"/items/top"):
            q = urllib.parse.parse_qs(partes.query)
            inicio, limite = int(q["start"][0]), int(q["limit"][0])
            todos = [i for i in self.itens.values()
                     if self.colecao in i["data"].get("collections", [])]
            pagina = todos[inicio:inicio + limite]
            return Resposta(200, json.dumps(pagina).encode("utf-8"),
                             {"Total-Results": str(len(todos)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "GET" and caminho.startswith(f"{self.biblioteca}/items/"):
            q = urllib.parse.parse_qs(partes.query)
            chave = caminho.rsplit("/", 1)[1]
            if chave == "top":
                # A busca rápida da biblioteca é tratada abaixo.
                pass
            else:
                item = self.itens.get(chave)
                if item is None:
                    raise erro(url, 404)
                if q.get("format", ["json"])[0] == "json":
                    return Resposta(200, json.dumps(item).encode("utf-8"))
                raise erro(url, 400)
        if self.ao_pedir:
            self.ao_pedir(metodo, caminho)
        if metodo == "GET" and caminho == f"{self.biblioteca}/items/top":
            # Busca rápida da biblioteca: `q` casa por trecho em qualquer campo do item; `tag`
            # filtra pela etiqueta. Como a API, não devolve item na lixeira nem anexo.
            q = urllib.parse.parse_qs(partes.query)
            termo = q.get("q", [""])[0].lower()
            etiqueta = q.get("tag", [None])[0]
            inicio, limite = int(q["start"][0]), int(q["limit"][0])

            def tem_etiqueta(i):
                return etiqueta is None or any(
                    (t.get("tag") if isinstance(t, dict) else t) == etiqueta
                    for t in i["data"].get("tags") or [])

            todos = [i for i in self.itens.values()
                     if not i["data"].get("deleted")
                     and i["data"].get("itemType") != "attachment"
                     and termo in json.dumps(i["data"], ensure_ascii=False).lower()
                     and tem_etiqueta(i)]
            return Resposta(200, json.dumps(todos[inicio:inicio + limite]).encode("utf-8"),
                             {"Total-Results": str(len(todos)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "POST" and caminho == f"{self.biblioteca}/items":
            if self.recusa_criacao:
                return Resposta(200, json.dumps(
                    {"successful": {}, "success": {}, "unchanged": {},
                     "failed": {"0": {"code": 400, "message": "campo recusado"}}}).encode())
            self.versao += 1
            chave = f"NOVO{len(self.criados):04d}"
            dado = {**corpo[0], "key": chave, "version": self.versao}
            item = {"key": chave, "version": self.versao,
                    "meta": {"parsedDate": dado.get("date", "")}, "data": dado}
            self.itens[chave] = item
            self.criados.append(chave)
            return Resposta(200, json.dumps(
                {"successful": {"0": item}, "success": {"0": chave}, "unchanged": {},
                 "failed": {}}).encode("utf-8"))
        if metodo == "PATCH" and caminho.startswith(f"{self.biblioteca}/items/"):
            chave = caminho.rsplit("/", 1)[1]
            item = self.itens[chave]
            if str(item["version"]) != cab.get("if-unmodified-since-version"):
                raise erro(url, 412)
            self.versao += 1
            item["data"].update(corpo)
            item["version"] = item["data"]["version"] = self.versao
            return Resposta(204)
        raise erro(url, 400)

    def altera(self, chave, **campos):
        """Edição feita "na interface": muda o item e a versão."""
        self.versao += 1
        self.itens[chave]["data"].update(campos)
        self.itens[chave]["version"] = self.itens[chave]["data"]["version"] = self.versao


def item_sintetico(k, doi, titulo, colecao, tipo="journalArticle", **extra):
    chave = f"AUTO{k:04d}"
    dado = {"key": chave, "version": k + 1, "itemType": tipo, "title": titulo,
            "creators": [{"creatorType": "author", "lastName": f"Autor{k}",
                          "firstName": "A."}],
            "DOI": doi, "abstractNote": "", "tags": [], "collections": [colecao],
            "publicationTitle": f"Periódico {k}", "volume": "", "issue": "", "pages": "",
            "extra": ""}
    dado.update(extra)
    return {"key": chave, "version": k + 1, "meta": {"parsedDate": f"{2000 + k}"},
            "data": dado}


class ServidorVersoes:
    """Biblioteca em memória para a movimentação das coleções e o expurgo: coleções, itens,
    versão da biblioteca e condicionais. `falhas` é {nº do pedido: código}; `recusa_patch`
    recusa todo PATCH de coleção. Registra cada pedido."""

    def __init__(self, biblioteca, colecoes, itens, falhas=None):
        self.biblioteca = biblioteca
        self.colecoes = {k: (n, m) for k, (n, m) in colecoes.items()}
        self.itens = {k: copy.deepcopy(i) for k, i in itens.items()}
        self.versao = max([i.get("version", 1) for i in itens.values()] or [1])
        self.falhas = dict(falhas or {})
        self.pedidos = []
        self.ao_pedir = None
        self.recusa_patch = False
        self.deletes = 0

    def _bump(self):
        self.versao += 1
        return {"last-modified-version": str(self.versao)}

    def _versao_ok(self, cab, url):
        if str(cab.get("if-unmodified-since-version")) != str(self.versao):
            raise erro(url, 412)

    def __call__(self, req, timeout=None):
        url, metodo = req.full_url, req.get_method()
        cab = {k.lower(): v for k, v in req.header_items()}
        corpo = json.loads(req.data.decode("utf-8")) if req.data else None
        self.pedidos.append((metodo, url, cab, corpo))
        n = len(self.pedidos)
        if n in self.falhas:
            raise erro(url, self.falhas[n])
        if self.ao_pedir:
            self.ao_pedir(metodo, url)
        partes = urllib.parse.urlparse(url)
        caminho = partes.path.lstrip("/")
        if partes.netloc == LOCAL and caminho.startswith("api/"):
            caminho = caminho[len("api/"):]
        if caminho.startswith(self.biblioteca + "/"):
            caminho = caminho[len(self.biblioteca) + 1:]
        q = urllib.parse.parse_qs(partes.query)
        if metodo == "GET" and caminho.startswith("collections/") \
                and caminho.endswith("/items/top"):
            chave = caminho.split("/")[1]
            itens = [i for i in self.itens.values()
                     if chave in (i.get("data") or {}).get("collections", [])
                     and not (i.get("data") or {}).get("deleted")]
            inicio = int(q.get("start", ["0"])[0])
            limite = int(q.get("limit", ["100"])[0])
            return Resposta(200, json.dumps(itens[inicio:inicio + limite]).encode("utf-8"),
                             {"Total-Results": str(len(itens)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "GET" and caminho == "items/top":
            # Leitura por etiqueta da biblioteca (`corpus contar`): o filtro é `tag`; como a
            # API, não devolve item na lixeira nem anexo.
            etiqueta = q.get("tag", [None])[0]

            def tem_etiqueta(i):
                return etiqueta is None or any(
                    (t.get("tag") if isinstance(t, dict) else t) == etiqueta
                    for t in (i.get("data") or {}).get("tags") or [])

            vivos = [i for i in self.itens.values()
                     if not (i.get("data") or {}).get("deleted")
                     and (i.get("data") or {}).get("itemType") != "attachment"
                     and tem_etiqueta(i)]
            inicio = int(q.get("start", ["0"])[0])
            limite = int(q.get("limit", ["100"])[0])
            return Resposta(200, json.dumps(vivos[inicio:inicio + limite]).encode("utf-8"),
                             {"Total-Results": str(len(vivos)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "GET" and caminho.startswith("collections/") \
                and caminho.count("/") == 1:
            chave = caminho.split("/")[1]
            if chave not in self.colecoes:
                raise erro(url, 404)
            nome, mae = self.colecoes[chave]
            return Resposta(200, json.dumps(
                {"key": chave, "version": self.versao,
                 "data": {"key": chave, "name": nome,
                          "parentCollection": mae}}).encode("utf-8"))
        if metodo == "GET" and (caminho == "collections/top"
                                or caminho.startswith("collections/")
                                and caminho.endswith("/collections")):
            mae = None if caminho == "collections/top" \
                else caminho[len("collections/"):-len("/collections")]
            inicio = int(q.get("start", ["0"])[0])
            limite = int(q.get("limit", ["100"])[0])
            filhas = [{"key": k, "data": {"key": k, "name": nm, "parentCollection": m}}
                      for k, (nm, m) in sorted(self.colecoes.items()) if m == mae]
            return Resposta(200, json.dumps(filhas[inicio:inicio + limite]).encode("utf-8"),
                             {"Total-Results": str(len(filhas)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "POST" and caminho == "collections":
            chave = f"NOVA{len(self.colecoes):04d}"
            self.colecoes[chave] = (corpo[0]["name"], corpo[0].get("parentCollection"))
            return Resposta(200, json.dumps(
                {"successful": {"0": {"key": chave}}, "success": {"0": chave},
                 "unchanged": {}, "failed": {}}).encode("utf-8"))
        if metodo == "PATCH" and caminho.startswith("collections/") \
                and caminho.count("/") == 1:
            if self.recusa_patch:
                raise erro(url, 500)
            chave = caminho.split("/")[1]
            if chave not in self.colecoes:
                raise erro(url, 404)
            self._versao_ok(cab, url)
            nome, _ = self.colecoes[chave]
            self.colecoes[chave] = (nome, corpo.get("parentCollection"))
            return Resposta(204, b"", self._bump())
        if metodo == "DELETE" and caminho.startswith("collections/") \
                and caminho.count("/") == 1:
            chave = caminho.split("/")[1]
            if chave not in self.colecoes:
                raise erro(url, 404)
            self._versao_ok(cab, url)
            self.colecoes.pop(chave)
            return Resposta(204, b"", self._bump())
        if metodo == "GET" and caminho == "items":
            if "itemKey" in q:
                chaves = [c for c in q["itemKey"][0].split(",") if c]
                if q.get("format", ["versions"])[0] == "json":
                    corpo_itens = [self.itens[k] for k in chaves if k in self.itens]
                else:
                    corpo_itens = {k: self.itens[k].get("version", 1)
                                   for k in chaves if k in self.itens}
                return Resposta(200, json.dumps(corpo_itens).encode("utf-8"),
                                 {"Total-Results": str(len(chaves)),
                                  "Last-Modified-Version": str(self.versao)})
            limite = int(q.get("limit", ["100"])[0])
            vivos = [i for i in self.itens.values()
                     if not (i.get("data") or {}).get("deleted")]
            return Resposta(200, json.dumps(vivos[:limite]).encode("utf-8"),
                             {"Total-Results": str(len(vivos)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "DELETE" and caminho == "items":
            self._versao_ok(cab, url)
            chaves = [c for c in q.get("itemKey", [""])[0].split(",") if c]
            for k in chaves:
                if k in self.itens:
                    self.itens[k].setdefault("data", {})["deleted"] = True
            self.deletes += 1
            return Resposta(204, b"", self._bump())
        if metodo == "GET" and caminho.startswith("items/") and caminho.count("/") == 1:
            chave = caminho.split("/")[1]
            if chave not in self.itens:
                raise erro(url, 404)
            return Resposta(200, json.dumps(self.itens[chave]).encode("utf-8"))
        raise erro(url, 400)


class ServidorColecoes:
    """Coleções de uma biblioteca em memória: {chave: (nome, mãe)}. Lista as filhas
    paginadas (duas por página, para exercitar a paginação) e cria por POST."""

    def __init__(self, biblioteca, colecoes):
        self.biblioteca = biblioteca
        self.colecoes = dict(colecoes)
        self.pedidos = []

    def __call__(self, req, timeout=None):
        url, metodo = req.full_url, req.get_method()
        corpo = json.loads(req.data.decode("utf-8")) if req.data else None
        self.pedidos.append((metodo, url, {}, corpo))
        partes = urllib.parse.urlparse(url)
        caminho = partes.path.lstrip("/")
        if partes.netloc == LOCAL:
            caminho = caminho[len("api/"):]
        prefixo = f"{self.biblioteca}/collections"
        topo = caminho == f"{prefixo}/top"
        if metodo == "GET" and (topo or caminho.startswith(prefixo + "/")
                                and caminho.endswith("/collections")):
            mae = None if topo else caminho[len(prefixo) + 1:-len("/collections")]
            q = urllib.parse.parse_qs(partes.query)
            inicio = int(q["start"][0])
            filhas = [{"key": k, "data": {"key": k, "name": n, "parentCollection": m}}
                      for k, (n, m) in self.colecoes.items() if m == mae]
            return Resposta(200, json.dumps(filhas[inicio:inicio + 2]).encode("utf-8"),
                             {"Total-Results": str(len(filhas))})
        if metodo == "GET" and caminho.startswith(prefixo + "/") \
                and caminho.count("/") == prefixo.count("/") + 1:
            chave = caminho[len(prefixo) + 1:]
            if chave not in self.colecoes:
                raise erro(url, 404)
            nome, mae = self.colecoes[chave]
            return Resposta(200, json.dumps(
                {"key": chave, "data": {"key": chave, "name": nome,
                                        "parentCollection": mae}}).encode("utf-8"))
        if metodo == "POST" and caminho == prefixo:
            chave = f"NOVA{len(self.colecoes):04d}"
            self.colecoes[chave] = (corpo[0]["name"], corpo[0].get("parentCollection"))
            return Resposta(200, json.dumps({"successful": {"0": {"key": chave}},
                                              "success": {"0": chave}, "unchanged": {},
                                              "failed": {}}).encode("utf-8"))
        raise erro(url, 400)


class ServidorRIS:
    """Coleção de execução em memória, exportada em RIS por página (`limit`, `start`), com
    `Total-Results`. `falhas`: {nº do pedido: código}."""

    def __init__(self, biblioteca, colecao, registros, falhas=None):
        self.biblioteca, self.colecao, self.registros = biblioteca, colecao, registros
        self.falhas = dict(falhas or {})
        self.pedidos = []

    def __call__(self, req, timeout=None):
        url = req.full_url
        self.pedidos.append(("GET", url, {}, None))
        if len(self.pedidos) in self.falhas:
            raise erro(url, self.falhas[len(self.pedidos)])
        partes = urllib.parse.urlparse(url)
        q = urllib.parse.parse_qs(partes.query)
        assert q["format"] == ["ris"]
        ini, lim = int(q["start"][0]), int(q["limit"][0])
        corpo = "".join(self.registros[ini:ini + lim])
        return Resposta(200, corpo.encode("utf-8"),
                         {"Total-Results": str(len(self.registros))})


VAZIO = {"resume": {"cant_result": 0}}


METADADOS = {"result": {"title": "vocabulário de ensaio", "lastMod": "2026-01-01"}}


def rede_falsa(respostas=None, falhas=None):
    """`chamar(endereco, task, arg)` com respostas em memória, por (endereço, tarefa,
    argumento), ou por (endereço, tarefa); `falhas`: as mesmas chaves que levantam
    FonteExterna. Devolve (chamar, feitas)."""
    respostas, falhas, feitas = respostas or {}, falhas or {}, []

    def chamar(end, task, arg):
        feitas.append((end, task, arg))
        for k in ((end, task, arg), (end, task)):
            if k in falhas:
                raise FonteExterna(f"{falhas[k]} em {end}")
        url = f"{end}?task={task}&arg={arg}"
        if task == "fetchVocabularyData":
            return url, respostas.get((end, task), METADADOS)
        for k in ((end, task, arg), (end, task)):
            if k in respostas:
                return url, respostas[k]
        return url, VAZIO
    return chamar, feitas


# ------------------------------------------------------------ o que o autoteste entrega
def recusa(req, timeout=None):
    """`abrir` do Zotero e dos metadados quando o caso não entrega servidor: a rede real é
    recusada, sem requisição."""
    raise AssertionError(f"requisição real no autoteste, recusada: {req.full_url}")


def recusa_tematres(endereco, task, arg):
    """`chamar` do TemaTres quando o caso não entrega a rede falsa."""
    raise AssertionError(f"requisição real no autoteste, recusada: {endereco}")


class IntegracoesDoAutoteste(Integracoes):
    """As integrações do autoteste: o adapter entregue vale; o omitido é o em memória que
    recusa a rede real."""

    def zotero(self):
        if self._zotero is not None:
            return self._zotero
        via = self._config.valor("zotero.acesso")
        return ZC.Cliente(via, CHAVE_SINTETICA if via == "web" else None, recusa,
                          credenciais_sinteticas)

    @property
    def metadados(self):
        return self._metadados if self._metadados is not None else Metadados(recusa)

    @property
    def tematres(self):
        return self._tematres if self._tematres is not None else Tematres(recusa_tematres)


def integracoes_do_autoteste(config, **adapters):
    """Fábrica de `Contexto.integracoes_padrao` no autoteste."""
    return IntegracoesDoAutoteste(config, **adapters)


def com_servidor(ctx, servidor, cliente=None):
    """O contexto com o servidor falso como Zotero (o `cliente` entregue, ou o da via da
    configuração sobre o servidor) e como OpenAlex e Crossref."""
    if cliente is None:
        via = ctx.config.valor("zotero.acesso")
        cliente = ZC.Cliente(via, CHAVE_SINTETICA if via == "web" else None, servidor,
                             credenciais_sinteticas)
    return ctx.com_integracoes(zotero=cliente, metadados=Metadados(servidor))


class EspiaoZotero:
    """O Zotero que registra o uso e falha: qualquer acesso ao cliente chama `registra` e
    levanta AssertionError. É o detector de que um caso não consulta o Zotero."""

    def __init__(self, registra):
        self._registra = registra

    def __getattr__(self, nome):
        self._registra(f"zotero.{nome}")
        raise AssertionError(f"o Zotero foi acessado ({nome}) onde não devia")


def sem_rede(registra):
    """Os três adapters que registram qualquer pedido (`registra(descricao)`) e falham com
    AssertionError: a prova de que um caso não toca fonte externa nenhuma."""
    def abrir(req, timeout=None):
        registra(getattr(req, "full_url", str(req)))
        raise AssertionError("pedido de rede onde não devia haver")

    def chamar(endereco, task, arg):
        registra(endereco)
        raise AssertionError("pedido de rede onde não devia haver")
    return {"zotero": EspiaoZotero(registra), "metadados": Metadados(abrir),
            "tematres": Tematres(chamar)}


def erros_de_rede():
    """(transitórios, permanentes): amostras de erro de rede para provar a classificação do
    TemaTres. O transitório é a conexão interrompida ou o tempo esgotado; DNS, recusa,
    certificado e outro erro não se repetem."""
    def u(e):
        return urllib.error.URLError(e)
    sim = [u(ConnectionResetError(104, "Connection reset by peer")),
           http.client.RemoteDisconnected("fechou"), TimeoutError("timed out"),
           u(TimeoutError("timed out")), ssl.SSLEOFError(8, "EOF"),
           http.client.IncompleteRead(b"")]
    nao = [u(socket.gaierror(-2, "Name or service not known")),
           u(ConnectionRefusedError(111, "Connection refused")),
           u(ssl.SSLCertVerificationError(1, "certificate verify failed")),
           ValueError("outra coisa")]
    return sim, nao
