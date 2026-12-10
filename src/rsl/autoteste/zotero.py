"""Autoteste da cópia da coleção do Zotero, da consulta à OpenAlex e do complemento da
coleção, sem rede: um servidor simulado em memória faz o papel da API web do Zotero e da
OpenAlex. Os itens simulados são gerados das sementes lidas (DOI, título), não de literais.

Prova, cada caso exigindo a reprovação ou o comportamento esperado:
  - sem `ZOTERO_API_KEY`, a cópia pela via web sai com CONFIGURACAO;
  - a chave vai só no cabeçalho e não aparece inteira na saída nem nos arquivos gravados,
    nem com sucesso nem com erro — e o detector reprova quando a chave aparece;
  - a cópia traz biblioteca, coleção, versão e data e hora, e o relato entre duas cópias
    nomeia o acrescentado, o retirado e o campo alterado com os dois valores;
  - os campos extraídos do item (veículo de anais, DOI no campo extra);
  - a OpenAlex: 200 gravado pelo DOI, 404 sem gravação e a consulta segue, 429 interrompe
    as restantes sem nova tentativa; sem e-mail nem identificação;
  - o complemento: sem `--gravar` nada muda; resumo preenchido preservado; etiquetas
    preservadas; conflito de versão interrompe; o item fora do arquivo só se relata;
  - a movimentação para `obsoletas` e o expurgo: criação, idempotência, devolução da ativa,
    regra de segurança dos itens, lotes de até 50, ordem itens→coleções, conferência da versão
    entre lotes e relato da lixeira.
"""

import contextlib
import tomllib
import copy
import io
import json
import os
import pathlib
import shutil
import tempfile
import urllib.error
import urllib.parse

from .. import doi as _doi
from ..integracoes import metadados as FM
from ..integracoes.zotero import biblioteca as ZB, cliente as ZC, item as ZI, copia as ZP
from .. import sincronizacao_sementes as SS
from ..busca.registro_toml import escreve as escreve_registro
from ..busca import Busca
from ..busca import execucao as E
from ..config import RAIZ, Configuracao, relativo
from ..erros import FonteExterna
from ..saida import Saida
from . import copia_da_entidade, resultado, temporarios_em

CHAVE_SINTETICA = "autotesteCHAVEsintetica0000wxyz"
CHAVE_LOCAL_SINTETICA = "autotesteLOCALsintetica000lmno"
SERVIDOR_SINTETICO = "autotesteSRV1"


def _credenciais_sinteticas():
    return CHAVE_LOCAL_SINTETICA, SERVIDOR_SINTETICO
LOCAL = urllib.parse.urlparse(ZC.API_LOCAL).netloc
WEB = urllib.parse.urlparse(ZC.API).netloc


# ------------------------------------------------------------------- servidor simulado
class _Resposta:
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


def _erro(url, codigo, cabecalhos=None):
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
            raise _erro(url, codigo, h)
        partes = urllib.parse.urlparse(url)
        if partes.netloc == "api.openalex.org":
            doi = urllib.parse.unquote(partes.path.split("/works/doi:", 1)[1])
            r = self.openalex.get(_doi.normaliza(doi), 404)
            if isinstance(r, int):
                raise _erro(url, r)
            return _Resposta(200, json.dumps(r).encode("utf-8"))
        if partes.netloc == "api.crossref.org":
            doi = urllib.parse.unquote(partes.path.split("/works/", 1)[1])
            r = self.crossref.get(_doi.normaliza(doi), 404)
            if isinstance(r, int):
                raise _erro(url, r)
            return _Resposta(200, json.dumps(r).encode("utf-8"))
        caminho = partes.path.lstrip("/")
        if partes.netloc == LOCAL:
            if not caminho.startswith("api/"):
                raise _erro(url, 404)
            caminho = caminho[len("api/"):]
        if metodo == "GET" and caminho == f"{self.biblioteca}/collections/{self.colecao}":
            return _Resposta(200, json.dumps(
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
            return _Resposta(200, json.dumps(pagina).encode("utf-8"),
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
                    raise _erro(url, 404)
                if q.get("format", ["json"])[0] == "json":
                    return _Resposta(200, json.dumps(item).encode("utf-8"))
                raise _erro(url, 400)
        if self.ao_pedir:
            self.ao_pedir(metodo, caminho)
        if metodo == "GET" and caminho == f"{self.biblioteca}/items/top":
            # Busca rápida da biblioteca: `q` casa por trecho em qualquer campo do item.
            q = urllib.parse.parse_qs(partes.query)
            termo = q.get("q", [""])[0].lower()
            inicio, limite = int(q["start"][0]), int(q["limit"][0])
            todos = [i for i in self.itens.values()
                     if termo in json.dumps(i["data"], ensure_ascii=False).lower()]
            return _Resposta(200, json.dumps(todos[inicio:inicio + limite]).encode("utf-8"),
                             {"Total-Results": str(len(todos)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "POST" and caminho == f"{self.biblioteca}/items":
            if self.recusa_criacao:
                return _Resposta(200, json.dumps(
                    {"successful": {}, "success": {}, "unchanged": {},
                     "failed": {"0": {"code": 400, "message": "campo recusado"}}}).encode())
            self.versao += 1
            chave = f"NOVO{len(self.criados):04d}"
            dado = {**corpo[0], "key": chave, "version": self.versao}
            item = {"key": chave, "version": self.versao,
                    "meta": {"parsedDate": dado.get("date", "")}, "data": dado}
            self.itens[chave] = item
            self.criados.append(chave)
            return _Resposta(200, json.dumps(
                {"successful": {"0": item}, "success": {"0": chave}, "unchanged": {},
                 "failed": {}}).encode("utf-8"))
        if metodo == "PATCH" and caminho.startswith(f"{self.biblioteca}/items/"):
            chave = caminho.rsplit("/", 1)[1]
            item = self.itens[chave]
            if str(item["version"]) != cab.get("if-unmodified-since-version"):
                raise _erro(url, 412)
            self.versao += 1
            item["data"].update(corpo)
            item["version"] = item["data"]["version"] = self.versao
            return _Resposta(204)
        raise _erro(url, 400)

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


def vazou(chave, *textos):
    """A chave inteira aparece em algum dos textos."""
    return any(chave in t for t in textos)


# -------------------------------------------------------------------------- casos
def _entrada_das_versoes(ident, expr, quando, estado, colecao, **extra):
    e = {"id": ident, "identificador": f"id{ident}", "expressao": expr, "texto": "T",
         "filtros": {}, "data_hora": quando, "retorno": 1, "registros_lidos": 1,
         "colecao_zotero": colecao, "duplicatas_removidas": 0, "duplicatas": [],
         "status": "valida", "estado": estado}
    e.update(extra)
    return e


def _item_da_versao(chave, titulo, colecoes):
    return {"key": chave, "version": 1,
            "data": {"key": chave, "version": 1, "itemType": "journalArticle",
                     "title": titulo, "collections": list(colecoes), "tags": []}}


def _contexto_das_versoes(ctx, pasta, registro):
    dado = copy.deepcopy(ctx.config.dado)
    temporarios_em(dado, pathlib.Path(pasta) / "tmp", zotero="zotero.json")
    dado["zotero"]["acesso"] = "web"
    copia_da_entidade(dado, "execucao", pathlib.Path(pasta) / "execucao")
    dado["execucao"]["registro"] = str(pathlib.Path(pasta) / "execucao" / "registro.toml")
    origem = ctx.config.caminho("temporarios.zotero")
    if origem.exists():
        pathlib.Path(dado["temporarios"]["zotero"]).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(origem, pathlib.Path(dado["temporarios"]["zotero"]))
    cfg = Configuracao(dado, ctx.config.arquivo)
    cx = ctx.com_config(cfg)
    escreve_registro(pathlib.Path(dado["execucao"]["registro"]), registro)
    return cx, Busca(cx)


def _movimentacao_e_expurgo(ctx, g):
    """Movimentação para `obsoletas` e expurgo, com a biblioteca simulada.

    Prova a criação de `obsoletas`, a idempotência, a devolução da ativa, a falha que remete a
    `execucoes versoes --gravar`, o plano sem escrita, a regra de segurança dos itens, os
    lotes de até 50, a ordem itens→coleções, a conferência da versão entre lotes e o relato da
    lixeira. As asserções dependem diretamente de cada condição: sem a regra, o item
    compartilhado seria apagado e o caso falharia; sem o lote, a contagem mudaria; sem a
    conferência, o segundo lote seria enviado.
    """
    import types                                                    # noqa: PLC0415
    d = ctx.protocolo()
    sigla, bd = d["bases"][0]["sigla"], d["bases"][0]["id"]
    expr = next(iter(d["expressoes"]))
    biblioteca = ctx.config.valor("zotero.search_library")
    busca = ctx.config.valor("zotero.search_collection")
    sementes = ctx.config.valor("zotero.seeds_collection")
    base = "BASE0001"
    venc, ativa = "EXV00001", "EXA00001"
    nome_venc = f"idEXV {sigla} {expr} 2026-01-01"
    nome_ativa = f"idEXA {sigla} {expr} 2026-01-04"

    def registro(col_venc=venc, col_ativa=ativa, duplicatas=()):
        return {"bases": {x["id"]: {"base": x["sigla"], "execucoes": []}
                          for x in d["bases"]}
                | {bd: {"base": sigla, "execucoes": [
                    _entrada_das_versoes("EXV", expr, "2026-01-01T10:00", "vencido",
                                         col_venc),
                    _entrada_das_versoes("EXA", expr, "2026-01-04T10:00", "ativa",
                                         col_ativa, duplicatas=list(duplicatas))]}}}

    with tempfile.TemporaryDirectory() as tmp:
        cols = {busca: ("buscas", None), base: (sigla, busca),
                venc: (nome_venc, base), ativa: (nome_ativa, base),
                sementes: ("sementes", None)}
        srv = ServidorVersoes(biblioteca, cols, {})
        cli = ZC.Cliente("web", CHAVE_SINTETICA, srv)
        cx, bx = _contexto_das_versoes(ctx, pathlib.Path(tmp) / "movimento", registro())
        original = ZC.cliente
        ZC.cliente = lambda _ctx, abrir=None: cli
        try:
            cod, msgs, saida = _calado(lambda: E.cmd_versoes(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            obs = next((k for k, (n, _m) in srv.colecoes.items() if n == "obsoletas"), None)
            g.testa("movimentação: `execucoes versoes --gravar` cria `obsoletas` e move a "
                    "coleção vencida, mantendo a ativa na base",
                    cod == Saida.OK and obs is not None
                    and srv.colecoes[venc][1] == obs and srv.colecoes[ativa][1] == base,
                    f"{cod.name} {msgs[:1]} {srv.colecoes}")
            antes = sum(1 for m, u, *_ in srv.pedidos
                        if m == "PATCH" and "/collections/" in u)
            cod, msgs, saida = _calado(lambda: E.cmd_versoes(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            depois = sum(1 for m, u, *_ in srv.pedidos
                         if m == "PATCH" and "/collections/" in u)
            g.testa("movimentação: coleção já em `obsoletas` não é movida de novo",
                    cod == Saida.OK and depois == antes, f"{cod.name} {msgs[:1]}")
            srv.colecoes[ativa] = (nome_ativa, obs)
            cod, msgs, saida = _calado(lambda: E.cmd_versoes(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            g.testa("movimentação: a coleção ativa encontrada em `obsoletas` volta à "
                    "subcoleção da base",
                    cod == Saida.OK and srv.colecoes[ativa][1] == base,
                    f"{cod.name} {msgs[:1]} {srv.colecoes}")
            # Falha depois da gravação: a movimentação interrompe, sem desfazer o registro.
            srv.colecoes[venc] = (nome_venc, base)
            srv.recusa_patch = True
            cod, msgs, saida = _calado(lambda: E.cmd_versoes(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            estado = tomllib.loads(bx.registro.read_text(encoding="utf-8"))["bases"][bd][
                "execucoes"][0]["estado"]
            g.testa("movimentação: falha no Zotero depois do registro sai com FONTE_EXTERNA, "
                    "nomeia a coleção e remete a `execucoes versoes --gravar`, sem desfazer o "
                    "registro",
                    cod == Saida.FONTE_EXTERNA and venc in (msgs[0] if msgs else "")
                    and "execucoes versoes --gravar" in (msgs[0] if msgs else "")
                    and estado == "vencido", f"{cod.name} {msgs[:1]} {estado}")
        finally:
            ZC.cliente = original

    with tempfile.TemporaryDirectory() as tmp:
        exclusivo = _item_da_versao("EXCL0001", "Exclusivo", [venc])
        compartilhado = _item_da_versao("SHARED01", "Compartilhado", [venc, ativa])
        dup = _item_da_versao("DUPITEM1", "Duplicata", [venc, "DUP00001"])
        listado = _item_da_versao("DUPLIST1", "Listado em duplicatas", [venc])
        semente = _item_da_versao("SEEDITEM", "Semente", [venc, sementes])
        fora = _item_da_versao("OUTROIT1", "Fora", [venc, "OUTRA001"])
        itens = {i["key"]: i for i in (exclusivo, compartilhado, dup, listado, semente, fora)}
        cols = {busca: ("buscas", None), base: (sigla, busca),
                venc: (nome_venc, base), ativa: (nome_ativa, base),
                "DUP00001": ("duplicatas", busca), "OUTRA001": ("Outra coleção", None),
                sementes: ("sementes", None)}
        srv = ServidorVersoes(biblioteca, cols, itens)
        cli = ZC.Cliente("web", CHAVE_SINTETICA, srv)
        cx, bx = _contexto_das_versoes(ctx, pathlib.Path(tmp) / "expurgo",
                                       registro(duplicatas=[{"item": "DUPLIST1"}]))
        antes = bx.registro.read_bytes()
        original = ZC.cliente
        ZC.cliente = lambda _ctx, abrir=None: cli
        try:
            cod, msgs, saida = _calado(lambda: E.cmd_expurgar(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=False)))
            g.testa("expurgo sem `--gravar`: lista as coleções, o item a apagar e os mantidos "
                    "com o motivo, e não escreve no Zotero nem no registro",
                    cod == Saida.OK and antes == bx.registro.read_bytes()
                    and "EXCL0001 — Exclusivo" in saida and "SHARED01" in saida
                    and nome_ativa in saida and "duplicatas" in saida
                    and "sementes" in saida and "Outra coleção" in saida
                    and not [p for p in srv.pedidos
                             if p[0] in ("POST", "PATCH", "DELETE")],
                    f"{cod.name} {msgs[:1]} {saida[-300:]}")
            cod, msgs, saida = _calado(lambda: E.cmd_expurgar(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            reg = tomllib.loads(bx.registro.read_text(encoding="utf-8"))
            ex = reg["bases"][bd]["execucoes"]
            vencida = next(x for x in ex if x["id"] == "EXV")
            pedidos = [(m, u, q) for m, u, _c, q in srv.pedidos]
            del_items = [p for p in pedidos if p[0] == "DELETE" and "/items" in p[1]]
            del_col = [p for p in pedidos if p[0] == "DELETE" and "/collections/" in p[1]]
            g.testa("expurgo: o item exclusivo é apagado, os compartilhados e de "
                    "`duplicatas` e sementes são mantidos, e a coleção vencida é apagada",
                    cod == Saida.OK and venc not in srv.colecoes
                    and srv.itens["EXCL0001"]["data"].get("deleted") is True
                    and not srv.itens["SHARED01"]["data"].get("deleted")
                    and not srv.itens["DUPITEM1"]["data"].get("deleted")
                    and not srv.itens["DUPLIST1"]["data"].get("deleted")
                    and not srv.itens["SEEDITEM"]["data"].get("deleted")
                    and not srv.itens["OUTROIT1"]["data"].get("deleted")
                    and len(del_items) == 1 and len(del_col) == 1
                    and vencida["estado"] == "expurgada"
                    and vencida["colecao_zotero"] == venc
                    and "item na lixeira (não esvaziada): EXCL0001" in saida,
                    f"{cod.name} {msgs[:1]} {saida[-300:]}")
            antes_delete = len([p for p in srv.pedidos if p[0] == "DELETE"])
            cod, msgs, saida = _calado(lambda: E.cmd_expurgar(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            g.testa("expurgo repetido: a execução `expurgada` não é apagada de novo e a saída "
                    "é OK",
                    cod == Saida.OK
                    and len([p for p in srv.pedidos if p[0] == "DELETE"]) == antes_delete,
                    f"{cod.name} {msgs[:1]}")
        finally:
            ZC.cliente = original

    with tempfile.TemporaryDirectory() as tmp:
        muitos = {f"EXC{k:04d}": _item_da_versao(f"EXC{k:04d}", f"Exclusivo {k}", [venc])
                  for k in range(51)}
        itens = {i["key"]: i for i in muitos.values()}
        cols = {busca: ("buscas", None), base: (sigla, busca),
                venc: (nome_venc, base), ativa: (nome_ativa, base),
                "DUP00001": ("duplicatas", busca), sementes: ("sementes", None)}
        srv = ServidorVersoes(biblioteca, cols, itens)
        cli = ZC.Cliente("web", CHAVE_SINTETICA, srv)
        cx, bx = _contexto_das_versoes(ctx, pathlib.Path(tmp) / "lotes", registro())
        original = ZC.cliente
        ZC.cliente = lambda _ctx, abrir=None: cli
        try:
            cod, msgs, saida = _calado(lambda: E.cmd_expurgar(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            del_items = [urllib.parse.parse_qs(urllib.parse.urlparse(u).query)["itemKey"][0]
                         .split(",")
                         for m, u, _c, _q in srv.pedidos
                         if m == "DELETE" and "/items" in u]
            indices = [i for i, (m, u, _c, _q) in enumerate(srv.pedidos)
                       if m == "DELETE" and "/items" in u]
            indice_col = next((i for i, (m, u, _c, _q) in enumerate(srv.pedidos)
                               if m == "DELETE" and "/collections/" in u), None)
            g.testa("expurgo: os itens vão em lotes de até 50, antes das coleções",
                    cod == Saida.OK and [len(x) for x in del_items] == [50, 1]
                    and indice_col is not None and max(indices) < indice_col,
                    f"{cod.name} {[len(x) for x in del_items]} {indices} {indice_col}")
        finally:
            ZC.cliente = original

    with tempfile.TemporaryDirectory() as tmp:
        muitos = {f"EXC{k:04d}": _item_da_versao(f"EXC{k:04d}", f"Exclusivo {k}", [venc])
                  for k in range(51)}
        itens = {i["key"]: i for i in muitos.values()}
        cols = {busca: ("buscas", None), base: (sigla, busca),
                venc: (nome_venc, base), ativa: (nome_ativa, base),
                "DUP00001": ("duplicatas", busca), sementes: ("sementes", None)}
        srv = ServidorVersoes(biblioteca, cols, itens)
        marca = {"feito": False}

        def altera(metodo, url):
            if srv.deletes == 1 and not marca["feito"]:
                marca["feito"] = True
                srv.versao += 100
        srv.ao_pedir = altera
        cli = ZC.Cliente("web", CHAVE_SINTETICA, srv)
        cx, bx = _contexto_das_versoes(ctx, pathlib.Path(tmp) / "mudanca", registro())
        original = ZC.cliente
        ZC.cliente = lambda _ctx, abrir=None: cli
        try:
            cod, msgs, saida = _calado(lambda: E.cmd_expurgar(
                cx, types.SimpleNamespace(base=None, expressao=None, gravar=True)))
            estado = tomllib.loads(bx.registro.read_text(encoding="utf-8"))["bases"][bd][
                "execucoes"][0]["estado"]
            g.testa("expurgo: versão da biblioteca alterada entre lotes interrompe com "
                    "FONTE_EXTERNA, nomeia o lote não executado e não repete",
                    cod == Saida.FONTE_EXTERNA and "lote 2" in (msgs[0] if msgs else "")
                    and len([p for p in srv.pedidos
                             if p[0] == "DELETE" and "/items" in p[1]]) == 1
                    and estado == "vencido", f"{cod.name} {msgs[:1]} {estado}")
        finally:
            ZC.cliente = original


def casos(ctx, g):
    sementes = [e for e in ctx.protocolo()["sementes"] if e.get("doi")]
    if len(sementes) < 5:
        g.nao_executa("menos de cinco sementes com DOI: sem como gerar os itens simulados")
        return
    biblioteca, colecao = ctx.config.valor("zotero.seeds_library"), ctx.config.valor(
        "zotero.seeds_collection")
    itens = [item_sintetico(k, e["doi"], e["titulo"], colecao)
             for k, e in enumerate(sementes)]
    with tempfile.TemporaryDirectory() as tmp:
        dado = copy.deepcopy(ctx.config.dado)
        temporarios_em(dado, pathlib.Path(tmp) / "tmp", zotero="zotero.json")
        # Os casos da chave são da via web, qualquer que seja a via do config.toml.
        dado["zotero"]["acesso"] = "web"
        # A leitura do protocolo junta as sementes à cópia real, em memória; a cópia que os
        # comandos gravam e leem é a do diretório temporário.
        cx = ctx.com_config(Configuracao(dado, ctx.config.arquivo)).com_zotero(ctx.zotero)
        _chave(cx, g, tmp, biblioteca, colecao, itens)
        _copia(cx, g, biblioteca, colecao, itens)
        _campos(g, colecao)
        _openalex(cx, g, sementes)
    with tempfile.TemporaryDirectory() as tmp:
        dado = copy.deepcopy(ctx.config.dado)
        temporarios_em(dado, pathlib.Path(tmp) / "tmp", zotero="zotero.json")
        # A leitura do protocolo junta as sementes à cópia real, em memória; a cópia que os
        # comandos gravam e leem é a do diretório temporário.
        cx = ctx.com_config(Configuracao(dado, ctx.config.arquivo)).com_zotero(ctx.zotero)
        _completar(cx, g, biblioteca, colecao, sementes)
    with tempfile.TemporaryDirectory() as tmp:
        dado = copy.deepcopy(ctx.config.dado)
        temporarios_em(dado, pathlib.Path(tmp) / "tmp", zotero="zotero.json")
        cx = ctx.com_config(Configuracao(dado, ctx.config.arquivo)).com_zotero(ctx.zotero)
        _complementar_busca(cx, g, ctx.config.biblioteca("zotero.search_library"),
                            "COMP0001", sementes)
    with tempfile.TemporaryDirectory() as tmp:
        _vias(ctx, g, tmp, biblioteca, colecao, sementes)
    _copia_corrente(ctx, g)
    _colecoes(g, biblioteca)
    _colecao_das_buscas(ctx, g)
    with tempfile.TemporaryDirectory() as tmp:
        _obtencao(g, pathlib.Path(tmp))
    _movimentacao_e_expurgo(ctx, g)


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
            raise _erro(url, 412)

    def __call__(self, req, timeout=None):
        url, metodo = req.full_url, req.get_method()
        cab = {k.lower(): v for k, v in req.header_items()}
        corpo = json.loads(req.data.decode("utf-8")) if req.data else None
        self.pedidos.append((metodo, url, cab, corpo))
        n = len(self.pedidos)
        if n in self.falhas:
            raise _erro(url, self.falhas[n])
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
            return _Resposta(200, json.dumps(itens[inicio:inicio + limite]).encode("utf-8"),
                             {"Total-Results": str(len(itens)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "GET" and caminho.startswith("collections/") \
                and caminho.count("/") == 1:
            chave = caminho.split("/")[1]
            if chave not in self.colecoes:
                raise _erro(url, 404)
            nome, mae = self.colecoes[chave]
            return _Resposta(200, json.dumps(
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
            return _Resposta(200, json.dumps(filhas[inicio:inicio + limite]).encode("utf-8"),
                             {"Total-Results": str(len(filhas)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "POST" and caminho == "collections":
            chave = f"NOVA{len(self.colecoes):04d}"
            self.colecoes[chave] = (corpo[0]["name"], corpo[0].get("parentCollection"))
            return _Resposta(200, json.dumps(
                {"successful": {"0": {"key": chave}}, "success": {"0": chave},
                 "unchanged": {}, "failed": {}}).encode("utf-8"))
        if metodo == "PATCH" and caminho.startswith("collections/") \
                and caminho.count("/") == 1:
            if self.recusa_patch:
                raise _erro(url, 500)
            chave = caminho.split("/")[1]
            if chave not in self.colecoes:
                raise _erro(url, 404)
            self._versao_ok(cab, url)
            nome, _ = self.colecoes[chave]
            self.colecoes[chave] = (nome, corpo.get("parentCollection"))
            return _Resposta(204, b"", self._bump())
        if metodo == "DELETE" and caminho.startswith("collections/") \
                and caminho.count("/") == 1:
            chave = caminho.split("/")[1]
            if chave not in self.colecoes:
                raise _erro(url, 404)
            self._versao_ok(cab, url)
            self.colecoes.pop(chave)
            return _Resposta(204, b"", self._bump())
        if metodo == "GET" and caminho == "items":
            if "itemKey" in q:
                chaves = [c for c in q["itemKey"][0].split(",") if c]
                if q.get("format", ["versions"])[0] == "json":
                    corpo_itens = [self.itens[k] for k in chaves if k in self.itens]
                else:
                    corpo_itens = {k: self.itens[k].get("version", 1)
                                   for k in chaves if k in self.itens}
                return _Resposta(200, json.dumps(corpo_itens).encode("utf-8"),
                                 {"Total-Results": str(len(chaves)),
                                  "Last-Modified-Version": str(self.versao)})
            limite = int(q.get("limit", ["100"])[0])
            vivos = [i for i in self.itens.values()
                     if not (i.get("data") or {}).get("deleted")]
            return _Resposta(200, json.dumps(vivos[:limite]).encode("utf-8"),
                             {"Total-Results": str(len(vivos)),
                              "Last-Modified-Version": str(self.versao)})
        if metodo == "DELETE" and caminho == "items":
            self._versao_ok(cab, url)
            chaves = [c for c in q.get("itemKey", [""])[0].split(",") if c]
            for k in chaves:
                if k in self.itens:
                    self.itens[k].setdefault("data", {})["deleted"] = True
            self.deletes += 1
            return _Resposta(204, b"", self._bump())
        if metodo == "GET" and caminho.startswith("items/") and caminho.count("/") == 1:
            chave = caminho.split("/")[1]
            if chave not in self.itens:
                raise _erro(url, 404)
            return _Resposta(200, json.dumps(self.itens[chave]).encode("utf-8"))
        raise _erro(url, 400)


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
            return _Resposta(200, json.dumps(filhas[inicio:inicio + 2]).encode("utf-8"),
                             {"Total-Results": str(len(filhas))})
        if metodo == "GET" and caminho.startswith(prefixo + "/") \
                and caminho.count("/") == prefixo.count("/") + 1:
            chave = caminho[len(prefixo) + 1:]
            if chave not in self.colecoes:
                raise _erro(url, 404)
            nome, mae = self.colecoes[chave]
            return _Resposta(200, json.dumps(
                {"key": chave, "data": {"key": chave, "name": nome,
                                        "parentCollection": mae}}).encode("utf-8"))
        if metodo == "POST" and caminho == prefixo:
            chave = f"NOVA{len(self.colecoes):04d}"
            self.colecoes[chave] = (corpo[0]["name"], corpo[0].get("parentCollection"))
            return _Resposta(200, json.dumps({"successful": {"0": {"key": chave}},
                                              "success": {"0": chave}, "unchanged": {},
                                              "failed": {}}).encode("utf-8"))
        raise _erro(url, 400)


def _colecoes(g, biblioteca):
    """Localização pelo nome, ausência na leitura sem criação, criação só por `garante`,
    homônimas e identificador repetido reprovando com DADOS."""
    mae = "BUSCAS00"
    base = {"WOS00001": ("wos", mae), "SCO00001": ("scopus", mae),
            "ERI00001": ("eric", mae), "EXE00001": ("3f9a0c1d2e7b wos EB4 2026-11-25",
                                                    "WOS00001"),
            "EXE00002": ("aaaaaaaaaaaa wos EB2 2026-11-25", "WOS00001")}
    srv = ServidorColecoes(biblioteca, base)
    cli = ZC.Cliente("local", None, srv, _credenciais_sinteticas)
    cod, msgs = resultado(lambda: ZB.subcolecao(cli, biblioteca, mae, "scopus"))
    g.testa("coleção da base localizada pelo nome, com a lista paginada",
            ZB.subcolecao(cli, biblioteca, mae, "scopus") == "SCO00001"
            and ZB.subcolecao(cli, biblioteca, mae, "eric") == "ERI00001", f"{msgs[:1]}")
    g.testa("coleção da execução localizada pelo identificador no início do nome",
            ZB.subcolecao(cli, biblioteca, "WOS00001", "", "3f9a0c1d2e7b") == "EXE00001")
    n = len(srv.colecoes)
    cod, msgs = resultado(lambda: ZB.subcolecao(cli, biblioteca, mae, "brapci"))
    g.testa("reprovou (DADOS): subcoleção ausente na leitura, nomeando a base e a mãe, e nada "
            "é criado",
            cod == Saida.DADOS and len(srv.colecoes) == n
            and not any(m == "POST" for m, _, _, _ in srv.pedidos)
            and any("brapci" in m and mae in m for m in msgs), f"{cod.name} {msgs[:1]}")
    criada = ZB.garante(cli, biblioteca, mae, "brapci")
    g.testa("`garante` cria a ausente dentro da mãe e devolve a chave; na segunda chamada, "
            "localiza sem criar",
            srv.colecoes.get(criada) == ("brapci", mae)
            and ZB.garante(cli, biblioteca, mae, "brapci") == criada
            and sum(1 for m, _, _, _ in srv.pedidos if m == "POST") == 1, f"{criada}")
    srv.colecoes["WOS00002"] = ("wos", mae)
    cod, msgs = resultado(lambda: ZB.subcolecao(cli, biblioteca, mae, "wos"))
    g.testa("reprovou (DADOS): duas subcoleções `wos`, nomeando as duas chaves",
            cod == Saida.DADOS and any("WOS00001" in m and "WOS00002" in m for m in msgs),
            f"{cod.name} {msgs[:1]}")
    cod, msgs = resultado(lambda: ZB.garante(cli, biblioteca, mae, "wos"))
    g.testa("reprovou (DADOS): homônimas também em `garante`, sem criar terceira",
            cod == Saida.DADOS and sum(1 for k, (nm, m) in srv.colecoes.items()
                                       if nm == "wos" and m == mae) == 2, f"{cod.name}")
    srv.colecoes["EXE00003"] = ("3f9a0c1d2e7b wos EB4 2026-11-26", "WOS00001")
    cod, msgs = resultado(lambda: ZB.subcolecao(cli, biblioteca, "WOS00001", "",
                                               "3f9a0c1d2e7b"))
    g.testa("reprovou (DADOS): duas execuções com o mesmo identificador no início do nome",
            cod == Saida.DADOS and any("EXE00001" in m and "EXE00003" in m for m in msgs),
            f"{cod.name} {msgs[:1]}")
    g.testa("identificador que é só prefixo de outro não casa",
            ZB.localiza([("K1", "3f9a0c1d2e7bX wos")], "", "3f9a0c1d2e7b") is None)


def _contexto(ctx, tmp, via):
    dado = copy.deepcopy(ctx.config.dado)
    temporarios_em(dado, pathlib.Path(tmp) / f"tmp_{via}", zotero=f"zotero_{via}.json")
    dado["zotero"]["acesso"] = via
    return ctx.com_config(Configuracao(dado, ctx.config.arquivo)).com_zotero(ctx.zotero)


def ctx_metadados(cx, nome):
    """Cópia do contexto com `[temporarios] metadados` numa pasta própria, dentro da pasta de
    temporários do contexto (a configuração reprova cache fora dela)."""
    alvo = cx.config.caminho("temporarios.pasta") / nome
    return cx.com_config(Configuracao(cx.config.com("temporarios.metadados", str(alvo)),
                                      cx.config.arquivo))


def _hosts(srv):
    return {urllib.parse.urlparse(u).netloc for _, u, _, _ in srv.pedidos}


def _vias(ctx, g, tmp, biblioteca, colecao, sementes):
    """As duas vias com o mesmo cliente: base de endereço, chave só na web, mensagens que
    nomeiam a via, Zotero local fechado e escrita recusada sem troca de via."""
    itens = [item_sintetico(k, e["doi"], e["titulo"], colecao)
             for k, e in enumerate(sementes)]
    web, local = _contexto(ctx, tmp, "web"), _contexto(ctx, tmp, "local")
    # Armadilha: um .env com a chave e fora do .gitignore. Lê-lo é CONFIGURACAO; a via local
    # não pode lê-lo.
    pasta = pathlib.Path(tmp) / "raiz_sem_gitignore"
    pasta.mkdir()
    env = pasta / ".env"
    env.write_text(f"{ZC.VARIAVEL_CHAVE}={CHAVE_SINTETICA}\n", encoding="utf-8")
    srv = Servidor(biblioteca, colecao, itens)
    with _variavel(None), _arquivo_chave(env):
        cod, msgs, _ = _calado(lambda: ZC.cliente(web, srv))
        g.testa("reprovou (CONFIGURACAO): via web lê a chave (aqui, do .env fora do "
                ".gitignore)", cod == Saida.CONFIGURACAO, f"{cod.name} {msgs[:1]}")
        cod, msgs, saida = _calado(lambda: ZP.copia(local, ZC.cliente(local, srv)))
    doc = json.loads(local.config.caminho("temporarios.zotero").read_text(encoding="utf-8")) \
        if local.config.caminho("temporarios.zotero").exists() else {}
    g.testa("via local sem chave: a cópia não sai com CONFIGURACAO e não lê o .env",
            cod == Saida.OK, f"{cod.name} {msgs[:1]}")
    g.testa("via local: todos os pedidos ao Zotero da máquina, sem chave no cabeçalho, nenhum "
            "à API web",
            srv.pedidos and _hosts(srv) == {LOCAL}
            and not any("zotero-api-key" in c for _, _, c, _ in srv.pedidos), f"{_hosts(srv)}")
    g.testa("via local: a cópia gravada registra a via `local`", doc.get("via") == "local",
            f"{doc.get('via')!r}")
    srv_w = Servidor(biblioteca, colecao, itens)
    with _variavel(CHAVE_SINTETICA):
        cod_w, msgs_w, _ = _calado(lambda: ZP.copia(web, ZC.cliente(web, srv_w)))
    g.testa("via web: pedidos à API web, com a chave, e a cópia registra a via `web`",
            cod_w == Saida.OK and _hosts(srv_w) == {WEB}
            and all(c.get("zotero-api-key") == CHAVE_SINTETICA for _, _, c, _ in srv_w.pedidos)
            and ZP.le_copia(web.config.caminho("temporarios.zotero")).get("via") == "web",
            f"{cod_w.name} {_hosts(srv_w)}")
    # Diferença entre cópia web anterior e cópia local nova: os mesmos campos.
    destino = local.config.caminho("temporarios.zotero")
    destino.write_text(web.config.caminho("temporarios.zotero").read_text(encoding="utf-8"),
                       encoding="utf-8")
    alvo = itens[0]
    srv.altera(alvo["key"], title=alvo["data"]["title"] + " (via local)")
    cod, msgs, saida = _calado(lambda: ZP.copia(local, ZC.Cliente("local", None, srv, _credenciais_sinteticas)))
    g.testa("cópia local depois de cópia web: a diferença se relata pelos mesmos campos, com "
            "o aviso da troca de via",
            cod == Saida.OK and "via web" in saida and "AVISO" in saida
            and "mesma via" in saida
            and any(_doi.normaliza(alvo["data"]["DOI"]) in l and "titulo" in l
                    for l in saida.splitlines()), saida[-200:])

    # Zotero local fechado: erro de conexão, mensagem própria, nenhum pedido à web.
    tentados = []

    def fechado(req, timeout=None):
        tentados.append(req.full_url)
        raise urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
    cod, msgs, _ = _calado(lambda: ZP.copia(local, ZC.Cliente("local", None, fechado, _credenciais_sinteticas)))
    g.testa("Zotero local fechado: FONTE_EXTERNA, nomeia a via local e diz que o Zotero tem "
            "de estar aberto com o acesso local habilitado; nenhum pedido à web",
            cod == Saida.FONTE_EXTERNA and len(tentados) == 1
            and urllib.parse.urlparse(tentados[0]).netloc == LOCAL
            and any("via local" in m and "aberto" in m and "acesso local" in m for m in msgs),
            f"{cod.name} {tentados} {msgs[:1]}")
    # Pedido de espera na via local também interrompe, sem novo pedido.
    srv_e = Servidor(biblioteca, colecao, itens)
    espera_srv = _ComEspera(srv_e)
    cod, msgs, _ = _calado(lambda: ZP.copia(local, ZC.Cliente("local", None, espera_srv, _credenciais_sinteticas)))
    g.testa("pedido de espera na via local: FONTE_EXTERNA sem novo pedido",
            cod == Saida.FONTE_EXTERNA and len(srv_e.pedidos) == 1
            and any("via local" in m for m in msgs), f"{cod.name} {len(srv_e.pedidos)}")
    _escrita_local(local, g, biblioteca, colecao, sementes)


class _ComEspera:
    """Responde como o servidor, com `Backoff` na resposta."""

    def __init__(self, srv):
        self.srv = srv

    def __call__(self, req, timeout=None):
        r = self.srv(req, timeout)
        r.headers["Backoff"] = "30"
        return r


class _Silenciador(ZC.Cliente):
    """Mutação: o cliente que engole a recusa de escrita. Existe só para provar que o caso
    da recusa reprova quando ela é silenciada."""

    def pedido(self, metodo, caminho, corpo=None, cabecalhos=None, aceitar=()):
        try:
            return super().pedido(metodo, caminho, corpo, cabecalhos, aceitar)
        except FonteExterna:
            if metodo in ZC.METODOS_ESCRITA:
                return 204, {}, ""
            raise


def _escrita_local(local, g, biblioteca, colecao, sementes):
    """A via local recusa a escrita: FONTE_EXTERNA, indicação da via web, um só PATCH e
    zero pedidos à API web. O mesmo cenário com a recusa silenciada reprova o caso."""
    dois = [_doi.normaliza(e["doi"]) for e in sementes]
    resp = {"abstract_inverted_index": {"resumo": [0]}, "keywords": [{"display_name": "X"}]}
    pasta = FM.pasta(local)
    pasta.mkdir(parents=True, exist_ok=True)
    for d in dois[:2]:
        (pasta / _doi.nome_arquivo(d)).write_text(json.dumps(resp), encoding="utf-8")

    def cenario(classe, credenciais=_credenciais_sinteticas):
        srv = Servidor(biblioteca, colecao, [item_sintetico(k, e["doi"], e["titulo"], colecao)
                                            for k, e in enumerate(sementes)])
        cli = classe("local", None, srv, credenciais)
        _calado(lambda: ZP.copia(local, cli))
        srv.falhas = {len(srv.pedidos) + 1: (501, {})}
        cod, msgs, _ = _calado(lambda: SS.completa(local, cli, gravar=True))
        return cod, msgs, srv

    def recusa_relatada(cod, msgs, srv):
        escritas = [x for x in srv.pedidos if x[0] in ZC.METODOS_ESCRITA]
        return (cod == Saida.FONTE_EXTERNA and len(escritas) == 1
                and _hosts(srv) == {LOCAL}
                and any('acesso = "web"' in m and "via local" in m
                        and ZC.VARIAVEL_CHAVE_LOCAL in m for m in msgs))

    cod, msgs, srv = cenario(ZC.Cliente)
    g.testa("via local recusa a escrita: FONTE_EXTERNA, indica `acesso = \"web\"`, um só "
            "pedido de escrita e zero pedidos à API web",
            recusa_relatada(cod, msgs, srv), f"{cod.name} {_hosts(srv)} {msgs[:1]}")
    leitura = [c for m, _, c, _ in srv.pedidos if m == "GET"]
    escrita = [c for m, _, c, _ in srv.pedidos if m in ZC.METODOS_ESCRITA]
    g.testa("via local: a leitura vai sem chave nem identificador do servidor; a escrita leva "
            "a chave local e o `Zotero-Server-ID`",
            leitura and all("zotero-api-key" not in c and "zotero-server-id" not in c
                            for c in leitura)
            and escrita and all(c.get("zotero-api-key") == CHAVE_LOCAL_SINTETICA
                                and c.get("zotero-server-id") == SERVIDOR_SINTETICO
                                for c in escrita), f"{len(leitura)} GET, {len(escrita)} escrita")
    g.testa("via local: a chave local não aparece nas mensagens",
            not vazou(CHAVE_LOCAL_SINTETICA, *msgs), "a chave local vazou")
    cod, msgs, srv = cenario(_Silenciador)
    g.testa("o caso da recusa local reprova quando a recusa é silenciada",
            not recusa_relatada(cod, msgs, srv), f"{cod.name}")
    # Mesma via em toda a sessão: cópia lida por outra via é recusada antes de qualquer
    # pedido; a cópia sem `via` conta como web.
    destino = local.config.caminho("temporarios.zotero")
    doc = json.loads(destino.read_text(encoding="utf-8"))
    for rotulo, via in (("lida pela via web", "web"), ("sem o campo `via`", None)):
        outra = dict(doc)
        outra.pop("via", None)
        if via:
            outra["via"] = via
        destino.write_text(json.dumps(outra), encoding="utf-8")
        srv = Servidor(biblioteca, colecao, [])
        cod, msgs, _ = _calado(lambda: SS.completa(
            local, ZC.Cliente("local", None, srv, _credenciais_sinteticas), gravar=True))
        g.testa(f"reprovou (DADOS): `completar` pela via local com a cópia {rotulo}, sem "
                f"pedido ao Zotero",
                cod == Saida.DADOS and not srv.pedidos
                and any("via web" in m and "mesma via" in m for m in msgs),
                f"{cod.name} {msgs[:1]}")
    outra = dict(doc, via="local")
    destino.write_text(json.dumps(outra), encoding="utf-8")
    cod, msgs, _ = _calado(lambda: SS.completa(
        local, ZC.Cliente("local", None, Servidor(biblioteca, colecao, []),
                         _credenciais_sinteticas)))
    g.testa("controle: `completar` pela via local com a cópia lida pela via local passa a "
            "conferência da via", not any("mesma via" in m for m in msgs),
            f"{cod.name} {msgs[:1]}")
    # Sem credenciais locais: CONFIGURACAO antes de qualquer pedido de escrita, nomeando as
    # duas variáveis. As credenciais vêm de um .env vazio e listado, não do .env da raiz.
    pasta = local.config.caminho("temporarios.pasta") / "sem_credenciais_locais"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / ".gitignore").write_text(".env\n", encoding="utf-8")
    vazio = pasta / ".env"
    vazio.write_text("# sem credenciais\n", encoding="utf-8")
    antes = {v: os.environ.pop(v, None) for v in (ZC.VARIAVEL_CHAVE_LOCAL, ZC.VARIAVEL_SERVIDOR)}
    try:
        cod, msgs, srv = cenario(ZC.Cliente, lambda: ZC.credenciais_locais(vazio))
    finally:
        for v, x in antes.items():
            if x is not None:
                os.environ[v] = x
    g.testa("reprovou (CONFIGURACAO): escrita local sem chave local nem identificador do "
            "servidor, nomeando os dois, sem pedido de escrita",
            cod == Saida.CONFIGURACAO
            and not any(m in ZC.METODOS_ESCRITA for m, _, _, _ in srv.pedidos)
            and any(ZC.VARIAVEL_CHAVE_LOCAL in m and ZC.VARIAVEL_SERVIDOR in m for m in msgs),
            f"{cod.name} {msgs[:1]}")


def _copia_corrente(ctx, g):
    """A cópia corrente, gravada antes do registro da via, continua legível."""
    caminho = ctx.config.caminho("temporarios.zotero")
    if not caminho.exists():
        g.nao_executa(f"cópia {caminho.name} ausente: sem como conferir a leitura da cópia "
                      f"gravada antes do registro da via", quantos=1)
        return
    cod, msgs = resultado(lambda: ZP.le_copia(caminho))
    g.testa("a cópia corrente (com ou sem o campo `via`) continua legível por `le_copia`",
            cod == Saida.OK, f"{cod.name} {msgs[:1]}")


def leitura_das_sementes(ctx, g):
    """A leitura das sementes pelo contexto: a coleção viva por padrão, sem criar o
    instantâneo, e o instantâneo com `copia`, sem pedido ao Zotero.

    A falha viva é FONTE_EXTERNA e nomeia a via e a coleção; o instantâneo ausente ou de
    outra coleção é DADOS. O caso de `--force` não tocar o instantâneo é provado em
    `busca.copias_conferidas`, onde a cópia de execução é baixada com o mesmo comando.
    """
    from ..config import Configuracao                             # noqa: PLC0415
    from ..contexto import Contexto                               # noqa: PLC0415

    sementes = [e for e in ctx.protocolo()["sementes"] if e.get("doi")]
    if len(sementes) < 2:
        g.nao_executa("menos de duas sementes com DOI: sem como gerar a coleção simulada")
        return
    biblioteca = ctx.config.valor("zotero.seeds_library")
    colecao = ctx.config.valor("zotero.seeds_collection")
    itens = [item_sintetico(k, e["doi"], e["titulo"], colecao)
             for k, e in enumerate(sementes)]
    with tempfile.TemporaryDirectory() as tmp:
        dado = copy.deepcopy(ctx.config.dado)
        temporarios_em(dado, pathlib.Path(tmp) / "tmp", zotero="zotero.json")
        (pathlib.Path(tmp) / "tmp").mkdir(parents=True, exist_ok=True)
        dado["zotero"]["acesso"] = "web"
        cfg = Configuracao(dado, ctx.config.arquivo)
        caminho = cfg.caminho("temporarios.zotero")
        srv = Servidor(biblioteca, colecao, itens)
        original = ZC.cliente

        def com_servidor(_ctx, abrir=None):
            return ZC.Cliente("web", CHAVE_SINTETICA, srv)

        try:
            ZC.cliente = com_servidor
            vivo = Contexto(cfg, copia=False)
            cod, msgs, saida = _calado(lambda: (vivo.zotero, vivo.zotero)[1])
        finally:
            ZC.cliente = original
        g.testa("leitura viva padrão: lê a coleção, relata a origem uma vez e não cria o "
                "instantâneo",
                cod == Saida.OK and len(vivo.zotero["itens"]) == len(itens)
                and not caminho.exists() and "Sementes: coleção" in saida
                and saida.count("Sementes:") == 1,
                f"{cod.name} {msgs[:1]} {saida[-160:]!r}")

        def fechado(req, timeout=None):
            raise urllib.error.URLError(
                ConnectionRefusedError(111, "Connection refused"))

        ZC.cliente = lambda _ctx, abrir=None: ZC.Cliente("web", CHAVE_SINTETICA, fechado)
        try:
            vivo_off = Contexto(cfg, copia=False)
            cod, msgs = resultado(lambda: vivo_off.zotero)
        finally:
            ZC.cliente = original
        g.testa("leitura viva com o Zotero desligado: FONTE_EXTERNA nomeando via e coleção, "
                "sem cair no instantâneo nem criá-lo",
                cod == Saida.FONTE_EXTERNA and not caminho.exists()
                and any(biblioteca in m and colecao in m and "via web" in m for m in msgs),
                f"{cod.name} {msgs[:1]}")

        doc = copy.deepcopy(vivo.zotero)
        caminho.write_text(json.dumps(doc), encoding="utf-8")
        antes = caminho.read_bytes()

        def sem_cliente(_ctx, abrir=None):
            raise FonteExterna("pedido ao Zotero no modo --copia")

        ZC.cliente = sem_cliente
        try:
            copia_ctx = Contexto(cfg, copia=True)
            cod, msgs, saida = _calado(lambda: (copia_ctx.zotero, copia_ctx.zotero)[1])
        finally:
            ZC.cliente = original
        g.testa("`--copia` com o Zotero desligado lê o instantâneo, sem pedido, sem "
                "regravá-lo e com a origem relatada uma vez",
                cod == Saida.OK and copia_ctx.zotero["itens"] == doc["itens"]
                and caminho.read_bytes() == antes and "Sementes: instantâneo" in saida
                and saida.count("Sementes:") == 1,
                f"{cod.name} {msgs[:1]} {saida[-160:]!r}")

        ausente = pathlib.Path(tmp) / "tmp" / "sem_instantaneo.json"
        cfg_ausente = Configuracao(cfg.com("temporarios.zotero", str(ausente)),
                                   cfg.arquivo)
        sem = Contexto(cfg_ausente, copia=True)
        cod, msgs = resultado(lambda: sem.zotero)
        g.testa("`--copia` sem o instantâneo: DADOS nomeando `sementes sincronizar --gravar`",
                cod == Saida.DADOS and any("ausente" in m and ZP.CMD_COPIAR in m
                                           for m in msgs), f"{cod.name} {msgs[:1]}")

        outra = copy.deepcopy(doc)
        outra["colecao"] = "OUTRA-COLECAO-AUTOTESTE"
        caminho.write_text(json.dumps(outra), encoding="utf-8")
        trocada = Contexto(cfg, copia=True)
        cod, msgs = resultado(lambda: trocada.zotero)
        g.testa("`--copia` com instantâneo de outra coleção: DADOS nomeando as duas e "
                "`sementes sincronizar --gravar`",
                cod == Saida.DADOS
                and any(outra["colecao"] in m and colecao in m and ZP.CMD_COPIAR in m
                        for m in msgs), f"{cod.name} {msgs[:1]}")


@contextlib.contextmanager
def _variavel(valor):
    antes = os.environ.get(ZC.VARIAVEL_CHAVE)
    if valor is None:
        os.environ.pop(ZC.VARIAVEL_CHAVE, None)
    else:
        os.environ[ZC.VARIAVEL_CHAVE] = valor
    try:
        yield
    finally:
        if antes is None:
            os.environ.pop(ZC.VARIAVEL_CHAVE, None)
        else:
            os.environ[ZC.VARIAVEL_CHAVE] = antes


def _calado(funcao):
    """(código, mensagens, saída impressa)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cod, msgs = resultado(funcao)
    return cod, msgs, buf.getvalue()


@contextlib.contextmanager
def _arquivo_chave(caminho):
    antes = ZC.ARQUIVO_CHAVE
    ZC.ARQUIVO_CHAVE = pathlib.Path(caminho)
    try:
        yield
    finally:
        ZC.ARQUIVO_CHAVE = antes


def _chave(cx, g, tmp, biblioteca, colecao, itens):
    pasta = pathlib.Path(tmp) / "raiz_simulada"
    pasta.mkdir()
    env = pasta / ".env"
    with _variavel(None), _arquivo_chave(env):
        cod, msgs, _ = _calado(lambda: ZP.copia(cx, ZC.cliente(cx)))
        g.testa("sem ZOTERO_API_KEY nem .env, a cópia pela via web sai com CONFIGURACAO",
                cod == Saida.CONFIGURACAO and any(ZC.VARIAVEL_CHAVE in m for m in msgs),
                f"{cod.name} {msgs[:1]}")
        env.write_text(f"# comentário\n{ZC.VARIAVEL_CHAVE}={CHAVE_SINTETICA}\n",
                       encoding="utf-8")
        cod, msgs = resultado(ZC.chave_api)
        g.testa(".env fora do .gitignore é recusado (CONFIGURACAO)",
                cod == Saida.CONFIGURACAO and any(".gitignore" in m for m in msgs)
                and not vazou(CHAVE_SINTETICA, *msgs), f"{cod.name} {msgs[:1]}")
        (pasta / ".gitignore").write_text("*.pyc\n.env\n", encoding="utf-8")
        lida = ZC.chave_api()
        g.testa("sem a variável, a chave vem do .env listado no .gitignore",
                lida == CHAVE_SINTETICA, "chave não lida")
        env.unlink()

    srv = Servidor(biblioteca, colecao, itens)
    with _variavel(CHAVE_SINTETICA):
        cod, msgs, saida = _calado(lambda: ZP.copia(cx, ZC.Cliente("web", ZC.chave_api(), srv)))
        erro = Servidor(biblioteca, colecao, itens, falhas={1: (403, {})})
        cod_e, msgs_e, saida_e = _calado(
            lambda: ZP.copia(cx, ZC.Cliente("web", ZC.chave_api(), erro)))
    gravados = [p.read_text(encoding="utf-8", errors="replace")
                for p in pathlib.Path(tmp).rglob("*") if p.is_file()]
    g.testa("chave da API só no cabeçalho, nunca no endereço",
            srv.pedidos and all(c.get("zotero-api-key") == CHAVE_SINTETICA
                                and CHAVE_SINTETICA not in u for _, u, c, _ in srv.pedidos),
            f"{[u for _, u, _, _ in srv.pedidos][:1]}")
    g.testa("chave não impressa nem gravada (sucesso e erro), com os quatro últimos "
            "caracteres no relato",
            cod == Saida.OK and cod_e == Saida.FONTE_EXTERNA and gravados
            and not vazou(CHAVE_SINTETICA, saida, saida_e, *msgs, *msgs_e, *gravados)
            and ZC.mascara(CHAVE_SINTETICA) in saida,
            f"{cod.name}/{cod_e.name}")
    # O detector reprova quando a chave aparece: sem isso, o caso acima nada provaria.
    g.testa("o detector de vazamento reprova saída que contém a chave",
            vazou(CHAVE_SINTETICA, saida + CHAVE_SINTETICA), "detector não achou a chave")
    cod, msgs = resultado(lambda: ZP.grava_json(pathlib.Path(tmp) / "vaza.json",
                                               {"x": CHAVE_SINTETICA}, CHAVE_SINTETICA))
    g.testa("gravação com a chave no conteúdo é recusada, sem arquivo",
            cod == Saida.FONTE_EXTERNA and not (pathlib.Path(tmp) / "vaza.json").exists(),
            f"{cod.name}")


def _copia(cx, g, biblioteca, colecao, itens):
    destino = cx.config.caminho("temporarios.zotero")
    if destino.exists():
        destino.unlink()
    # `data/` é a pasta que a cópia não pode tocar: o cenário "Cópia fora do controle de
    # versão" exige a cópia em `[temporarios] pasta` e nada gravado em `data/`. O estado
    # inclui tamanho e mtime para que sobrescrever arquivo existente também reprove.
    data = pathlib.Path(RAIZ) / "data"

    def estado_data():
        if not data.exists():
            return {}
        return {p.relative_to(data): (p.stat().st_size, p.stat().st_mtime_ns)
                for p in data.rglob("*") if p.is_file()}

    antes = estado_data()
    srv = Servidor(biblioteca, colecao, itens)
    cliente = ZC.Cliente("web", CHAVE_SINTETICA, srv)
    cod, msgs, saida = _calado(lambda: ZP.copia(cx, cliente))
    depois = estado_data()
    doc = json.loads(destino.read_text(encoding="utf-8")) if destino.exists() else {}
    g.testa("primeira cópia: biblioteca, coleção, versão, data e hora e todos os itens "
            "como acrescentados",
            cod == Saida.OK and doc.get("biblioteca") == biblioteca
            and doc.get("colecao") == colecao and doc.get("versao") == srv.versao
            and doc.get("lida_em") and len(doc.get("itens", [])) == len(itens)
            and saida.count("+ acrescentado") == len(itens), f"{cod.name} {msgs[:1]}")
    mudou = (sorted(set(depois) - set(antes))
             + sorted(p for p in set(antes) & set(depois) if antes[p] != depois[p]))
    g.testa("cópia fora do controle de versão: em `[temporarios] pasta`, nada gravado em "
            "`data/`",
            destino.resolve().is_relative_to(
                cx.config.caminho("temporarios.pasta").resolve())
            and antes == depois,
            f"{relativo(destino)}; em data/: {mudou[:3]}")
    alvo, retirado = itens[0], itens[1]
    novo_titulo = alvo["data"]["title"] + " (alterado no autoteste)"
    srv.altera(alvo["key"], title=novo_titulo)
    srv.altera(retirado["key"], collections=[])
    srv.itens["AUTONOVO"] = item_sintetico(900, "10.9999/autoteste.novo", "Item novo",
                                           colecao)
    srv.itens["AUTONOVO"]["key"] = "AUTONOVO"
    cod, msgs, saida = _calado(lambda: ZP.copia(cx, cliente))
    doi_alvo = _doi.normaliza(alvo["data"]["DOI"])
    g.testa("relato entre cópias nomeia o DOI, o campo `titulo` e os dois valores",
            cod == Saida.OK and any(doi_alvo in l and "titulo" in l and novo_titulo[:40] in l
                                    and alvo["data"]["title"][:40] in l
                                    for l in saida.splitlines()), f"{cod.name}")
    g.testa("relato entre cópias nomeia o item retirado e o acrescentado",
            "- retirado: " + _doi.normaliza(retirado["data"]["DOI"]) in saida
            and "+ acrescentado: 10.9999/autoteste.novo" in saida, saida[-200:])


def _campos(g, colecao):
    anais = ZI.campos(item_sintetico(1, "", "Trabalho", colecao, tipo="conferencePaper",
                                    proceedingsTitle="Anais do Autoteste",
                                    extra="DOI: 10.5771/9783956507762-484"))
    g.testa("trabalho em anais: veículo é o título dos anais", anais["veiculo"] ==
            "Anais do Autoteste", f"{anais['veiculo']!r}")
    g.testa("DOI no campo extra é lido", anais["doi"] == "10.5771/9783956507762-484",
            f"{anais['doi']!r}")
    g.testa("DOI com caixa e prefixo de URL normalizado",
            _doi.normaliza("https://doi.org/10.1111/EXSY.12246") == "10.1111/exsy.12246")


def _openalex(cx, g, sementes):
    resp = {"abstract_inverted_index": {"ontologia": [1], "uma": [0]},
            "keywords": [{"display_name": "Ontologia"}, {"display_name": "Ensino"}]}
    sem_resumo = {"abstract_inverted_index": None, "keywords": []}
    dois = [_doi.normaliza(e["doi"]) for e in sementes]
    # A fonte externa só se consulta para item com campo pedido vazio: a cópia sintética do
    # cenário tem resumo, etiquetas e idioma vazios.
    doc = copy.deepcopy(cx.zotero)
    for item in doc["itens"]:
        item["data"]["abstractNote"] = ""
        item["data"]["tags"] = []
        item["data"]["language"] = ""
    consulta = cx.com_zotero(doc)
    # Pendências da OpenAlex só com cache: sem resultado de semente nenhuma, o cache é
    # tratado como ausente; com uma resposta, as demais são "sem resposta" (controle).
    d = consulta.protocolo()
    vazio = SS.pendencias(cx, d)
    g.testa("pendência: cache de `[temporarios] metadados` vazio não relata pendência da OpenAlex",
            not FM.pasta(cx).exists() and not any("OpenAlex" in l for l in vazio),
            f"{vazio[:2]}")
    # O resumo ausente no item se calcula da cópia, com ou sem cache.
    real = cx.protocolo()
    sem_resumo_item = dict(real, sementes=[dict(e, zotero=dict(e["zotero"], resumo=""))
                                           if k == 0 else e
                                           for k, e in enumerate(real["sementes"])])
    alvo0 = sem_resumo_item["sementes"][0]["id"]
    outros = [e for e in sem_resumo_item["sementes"][1:]
              if (e.get("zotero") or {}).get("resumo")]
    linhas0 = SS.pendencias(cx, sem_resumo_item)
    g.testa(f"pendência: sem cache, resumo ausente no item ({alvo0}) se relata da cópia, e o "
            f"da semente com resumo não",
            any(f"semente {alvo0} " in l and "resumo ausente no item" in l for l in linhas0)
            and bool(outros)
            and not any(f"semente {outros[0]['id']} " in l for l in linhas0), f"{linhas0[:2]}")
    um = ctx_metadados(cx, "metadados_uma_resposta")
    FM.pasta(um).mkdir(parents=True)
    (FM.pasta(um) / _doi.nome_arquivo(dois[0])).write_text(json.dumps(resp), encoding="utf-8")
    com_um = SS.pendencias(um, d)
    sem_resposta = {e["id"] for e in sementes[1:]
                    if any(f"semente {e['id']} " in l and "sem resposta da OpenAlex" in l
                           for l in com_um)}
    g.testa("pendência: com uma resposta no cache, as demais sementes ficam \"sem resposta "
            "da OpenAlex\"",
            sem_resposta == {e["id"] for e in sementes[1:]}
            and not any(f"semente {sementes[0]['id']} " in l and "sem resposta" in l
                        for l in com_um), f"{len(sem_resposta)} de {len(sementes) - 1}")
    oa = {dois[0]: resp, dois[2]: resp, dois[3]: resp, dois[4]: 429}
    if len(dois) > 5:
        oa[dois[5]] = resp
    srv = Servidor("", "", [], openalex=oa)
    cod, msgs, _ = _calado(lambda: SS.metadados(consulta, abrir=srv, pausa=0))
    pasta = FM.pasta(cx)
    nomes = {p.name for p in pasta.glob("*.json")} if pasta.exists() else set()
    esperados = {_doi.nome_arquivo(d) for d in (dois[0], dois[2], dois[3])}
    g.testa("OpenAlex: 429 na quinta consulta interrompe as restantes, sem nova tentativa",
            cod == Saida.FONTE_EXTERNA and len(srv.pedidos) == 5
            and any("429" in m and sementes[4]["id"] in m for m in msgs),
            f"{cod.name} {len(srv.pedidos)} pedidos {msgs[:1]}")
    g.testa("OpenAlex: erro não aciona o Crossref (nenhuma consulta a outra fonte)",
            not any("crossref" in u for _, u, _, _ in srv.pedidos))
    g.testa("OpenAlex: respostas 200 gravadas pelo DOI, sem resposta para o 404",
            nomes == esperados, f"{sorted(nomes)}")
    na_pasta = sorted(x for e in ("protocolo", "gestao", "execucao")
                      for x in cx.config.caminho(f"{e}.pasta").rglob("*")
                      if FM.SUBPASTA_OPENALEX in x.parts)
    g.testa("OpenAlex: respostas gravadas em `[temporarios] metadados`/openalex/, nada sob "
            "a pasta de uma entidade versionada",
            pasta == cx.config.caminho("temporarios.metadados") / FM.SUBPASTA_OPENALEX and nomes
            and not na_pasta, f"{pasta} {na_pasta}")
    g.testa("OpenAlex: 404 deixa o marcador `.404` com a data e hora",
            (pasta / FM.marcador(_doi.nome_arquivo(dois[1]))).exists())
    gravada = json.loads((pasta / _doi.nome_arquivo(dois[0])).read_text()) \
        if (pasta / _doi.nome_arquivo(dois[0])).exists() else {}
    g.testa("OpenAlex: resumo reconstruído e palavras-chave lidas",
            FM.resumo_openalex(gravada) == "uma ontologia"
            and FM.palavras_chave_openalex(gravada) == ["Ontologia", "Ensino"])
    g.testa("OpenAlex: sem e-mail nem identificação no pedido",
            all("mailto" not in u and "@" not in u and "from" not in c
                and "@" not in c.get("user-agent", "") for _, u, c, _ in srv.pedidos))
    linhas = SS.pendencias(cx, d)
    alvo = sementes[4]["id"]
    g.testa(f"pendência: consulta interrompida ({alvo}) é \"não consultada ou "
            f"interrompida\", não \"sem registro\" nem \"sem resumo\"",
            any(f"semente {alvo} " in l and "interrompida" in l and "sem registro" not in l
                and "resumo ausente" not in l for l in linhas), f"{linhas[:2]}")
    g.testa(f"pendência: 404 ({sementes[1]['id']}) é \"sem registro na OpenAlex\"",
            any(f"semente {sementes[1]['id']} " in l and "sem registro na OpenAlex" in l
                for l in linhas), f"{linhas[:2]}")

    # Segunda execução: só os DOIs sem resultado registrado.
    srv2 = Servidor("", "", [], openalex={x: sem_resumo for x in dois})
    cod, msgs, _ = _calado(lambda: SS.metadados(consulta, abrir=srv2, pausa=0))
    g.testa(f"segunda execução consulta só as pendentes ({len(dois) - 4} de {len(dois)})",
            cod == Saida.OK and len(srv2.pedidos) == len(dois) - 4
            and all(dois[k] not in urllib.parse.unquote(u) for k in range(4)
                    for _, u, _, _ in srv2.pedidos), f"{cod.name} {len(srv2.pedidos)}")

    # Crossref: só as sem resumo em fonte nenhuma (404 ou resposta sem resumo).
    jats = {"message": {"abstract": "<jats:title>Abstract</jats:title><jats:p>Texto do "
                                    "resumo &amp; mais.</jats:p>"}}
    srv3 = Servidor("", "", [], crossref={dois[1]: jats})
    cod, msgs, _ = _calado(lambda: SS.metadados(consulta, FM.CROSSREF, abrir=srv3, pausa=0))
    consultados = {_doi.normaliza(urllib.parse.unquote(u.split("/works/", 1)[1]))
                   for _, u, _, _ in srv3.pedidos}
    elegiveis = {dois[1]} | set(dois[4:])
    g.testa("Crossref: consulta só as sementes sem resumo na OpenAlex nem no Zotero",
            cod == Saida.OK and consultados == elegiveis
            and all("api.crossref.org" in u for _, u, _, _ in srv3.pedidos),
            f"{cod.name} {sorted(consultados)}")
    cr = json.loads((FM.pasta(cx, FM.CROSSREF) / _doi.nome_arquivo(dois[1])).read_text())
    g.testa("Crossref: resumo JATS reconstruído sem marcação nem título",
            FM.resumo_crossref(cr) == "Texto do resumo & mais.", FM.resumo_crossref(cr))
    linhas = SS.pendencias(consulta, d)
    da_semente = [l for l in linhas if f"semente {sementes[1]['id']} " in l]
    g.testa("pendência: com o resumo do Crossref, a semente não fica sem resumo e o resumo "
            "vai ao Zotero pelo `completar`",
            not any("todas as fontes" in l or "ausente na OpenAlex" in l for l in da_semente)
            and any("disponível na fonte" in l for l in da_semente), f"{da_semente}")
    g.testa("pendência: sem resumo em todas as fontes, fica para o pesquisador no Zotero",
            any(f"semente {alvo} " in l and "resumo ausente em todas as fontes" in l
                and "pesquisador" in l for l in linhas), f"{linhas[:2]}")
    g.testa("completar usa o resumo do Crossref na falta do do da OpenAlex",
            FM.respostas_gravadas(cx, [dois[1]]).get(dois[1], {}).get("resumo")
            == "Texto do resumo & mais.")


def _completar(cx, g, biblioteca, colecao, sementes):
    dois = [_doi.normaliza(e["doi"]) for e in sementes]
    tags15 = [{"tag": f"etiqueta {k}"} for k in range(13)] + [{"tag": "Ontologia"},
                                                              {"tag": "Ensino"}]
    itens = [item_sintetico(k, e["doi"], e["titulo"], colecao)
             for k, e in enumerate(sementes)]
    itens[0]["data"]["abstractNote"] = "Resumo preenchido à mão."
    itens[1]["data"]["tags"] = tags15
    fora = item_sintetico(800, "10.9999/autoteste.fora", "Fora do arquivo", colecao)
    itens.append(fora)
    resp = {"abstract_inverted_index": {"resumo": [1], "outro": [0]},
            "keywords": [{"display_name": x} for x in
                         ("Ontologia", "Ensino", "Currículo", "Didática", "Avaliação")]}
    srv = Servidor(biblioteca, colecao, itens)
    cliente = ZC.Cliente("web", CHAVE_SINTETICA, srv)
    _calado(lambda: ZP.copia(cx, cliente))

    # Clone novo: cópia presente, cache de `[temporarios] metadados` ausente. Nada se grava.
    n_pedidos = len(srv.pedidos)
    cod, msgs, saida = _calado(lambda: SS.completa(cx, cliente, gravar=True))
    escritas = [x for x in srv.pedidos[n_pedidos:] if x[0] in ZC.METODOS_ESCRITA]
    restauracao = cx.config.caminho("temporarios.restauracao")
    g.testa("cache das respostas ausente: o complemento indica `sementes sincronizar --gravar` e "
            "não faz pedido de escrita",
            not FM.pasta(cx).exists() and not escritas and SS.CMD in saida
            and not (restauracao.exists() and any(restauracao.iterdir())),
            f"{cod.name} {len(escritas)} escrita(s) {saida[-200:]!r}")

    # Plano vazio com --gravar (cache só com um marcador de 404) e plano sem --gravar: nenhum
    # ponto de restauração.
    so_404 = ctx_metadados(cx, "metadados_so_404")
    FM.pasta(so_404).mkdir(parents=True)
    (FM.pasta(so_404) / FM.marcador(_doi.nome_arquivo(dois[0]))).write_text(
        "HTTP 404\n", encoding="utf-8")
    _, _, vazio = _calado(lambda: SS.completa(so_404, cliente, gravar=True))
    _, _, sem_gravar = _calado(lambda: SS.completa(so_404, cliente))
    g.testa("plano vazio com --gravar, ou plano sem --gravar, não cria ponto de restauração",
            "Nada a gravar." in vazio and "Sem --gravar" in sem_gravar
            and not (restauracao.exists() and any(restauracao.iterdir())),
            f"{vazio[-80:]!r} {sorted(restauracao.glob('*')) if restauracao.exists() else []}")

    pasta = FM.pasta(cx)
    pasta.mkdir(parents=True, exist_ok=True)
    for d in dois[:3]:
        (pasta / _doi.nome_arquivo(d)).write_text(json.dumps(resp), encoding="utf-8")
    versao = srv.versao
    n_pedidos = len(srv.pedidos)
    cod, msgs, saida = _calado(lambda: SS.completa(cx, cliente))
    g.testa("sem --gravar, nada muda no Zotero e o item fora do arquivo é relatado",
            cod == Saida.OK and len(srv.pedidos) == n_pedidos and srv.versao == versao
            and "10.9999/autoteste.fora" in saida, f"{cod.name} {msgs[:1]}")
    acoes, _, _ = SS.plano(ZP.le_copia(cx.config.caminho("temporarios.zotero")).get("itens") or [],
                          cx.config.valor("metadados.campos"),
                          FM.respostas_gravadas(cx, dois), set(dois))
    primeira = next((x for x in acoes if x["campos"]["doi"] == dois[0]), None)
    g.testa("resumo já preenchido fica fora do plano; as palavras-chave vazias entram",
            primeira is not None and primeira["resumo"] is None
            and primeira["etiquetas"], f"{primeira}")

    cod, msgs, saida = _calado(lambda: SS.completa(cx, cliente, gravar=True))
    it0, it1 = srv.itens[itens[0]["key"]]["data"], srv.itens[itens[1]["key"]]["data"]
    g.testa("com --gravar: resumo preenchido preservado",
            cod == Saida.OK and it0["abstractNote"] == "Resumo preenchido à mão.",
            f"{cod.name} {msgs[:1]}")
    g.testa("com --gravar: as 15 etiquetas do item continuam as mesmas, sem as 5 palavras-chave "
            "da OpenAlex, que só preenchem item sem etiqueta",
            len(it1["tags"]) == 15 and not any(t.get("type") == ZI.ETIQUETA_AUTOMATICA
                                               for t in it1["tags"]),
            f"{len(it1['tags'])}")
    it2 = srv.itens[itens[2]["key"]]["data"]
    g.testa("com --gravar: o item sem etiqueta recebe as palavras-chave como automáticas",
            len(it2["tags"]) == 5
            and all(t.get("type") == ZI.ETIQUETA_AUTOMATICA for t in it2["tags"]),
            f"{len(it2['tags'])}")
    sai = srv.itens[fora["key"]]["data"]
    g.testa("complemento: o item fora do arquivo só se relata e continua na coleção (quem o "
            "retira é o alinhamento)",
            colecao in sai["collections"] and "10.9999/autoteste.fora" in saida,
            f"{sai['collections']}")
    restauracao = list(cx.config.caminho("temporarios.restauracao").glob("*_antes_*.json"))
    g.testa("ponto de restauração guardado em `[temporarios] restauracao` antes da primeira gravação",
            bool(restauracao) and f"Ponto de restauração: {relativo(restauracao[0])}" in saida,
            f"{restauracao} {saida[:200]!r}")

    # Conflito: o item muda "na interface" depois da cópia; a gravação para nele.
    srv2 = Servidor(biblioteca, colecao, [item_sintetico(k, e["doi"], e["titulo"], colecao)
                                         for k, e in enumerate(sementes)])
    cliente2 = ZC.Cliente("web", CHAVE_SINTETICA, srv2)
    _calado(lambda: ZP.copia(cx, cliente2))
    srv2.altera(f"AUTO{1:04d}", title="mudou na interface")
    cod, msgs, _ = _calado(lambda: SS.completa(cx, cliente2, gravar=True))
    gravou_primeiro = bool(srv2.itens["AUTO0000"]["data"]["abstractNote"])
    pararam = [m for _, _, _, m in srv2.pedidos if m is not None]
    g.testa("conflito de versão interrompe: anteriores gravados, saída nomeia o DOI e pede "
            "`sementes sincronizar --gravar`",
            cod == Saida.FONTE_EXTERNA and gravou_primeiro and len(pararam) == 2
            and any(dois[1] in m and ZP.CMD_COPIAR in m for m in msgs),
            f"{cod.name} {len(pararam)} {msgs[:1]}")
    # Limite de uso: 429 no primeiro PATCH interrompe sem nova tentativa.
    srv3 = Servidor(biblioteca, colecao, [item_sintetico(k, e["doi"], e["titulo"], colecao)
                                         for k, e in enumerate(sementes)])
    cliente3 = ZC.Cliente("web", CHAVE_SINTETICA, srv3)
    _calado(lambda: ZP.copia(cx, cliente3))
    srv3.falhas = {len(srv3.pedidos) + 1: (429, {"Retry-After": "30"})}
    cod, msgs, _ = _calado(lambda: SS.completa(cx, cliente3, gravar=True))
    patches = [x for x in srv3.pedidos if x[0] == "PATCH"]
    g.testa("limite de uso (429) interrompe a gravação sem nova tentativa",
            cod == Saida.FONTE_EXTERNA and len(patches) == 1
            and any("429" in m for m in msgs), f"{cod.name} {len(patches)}")


def _complementar_busca(cx, g, biblioteca, colecao, sementes):
    """`registros complementar` com os três alvos, campos parametrizados e proveniência.

    Prova que sem `--gravar` nenhuma fonte externa é consultada nem o Zotero muda; que com
    `--gravar` o resumo vem da OpenAlex e, na falta dele, do Crossref, as palavras-chave só
    entram em item sem etiqueta e o idioma da OpenAlex entra; que campo não pedido não é
    consultado nem gravado; que o `Extra` anterior é preservado e recebe a linha de
    proveniência de cada campo; e que alvo ausente, alvo duplo e campo desconhecido são USO.
    """
    import types                                                    # noqa: PLC0415
    from ..busca import complemento as C                            # noqa: PLC0415

    def item(k, doi, titulo, **campos):
        it = item_sintetico(k, doi, titulo, colecao)
        it["data"].update({"abstractNote": "", "tags": [], "language": ""})
        it["data"].update(campos)
        return it

    dois = [_doi.normaliza(e["doi"]) for e in sementes]
    itens = [
        item(0, dois[0], sementes[0]["titulo"], extra="Nota anterior do pesquisador"),
        item(1, dois[1], sementes[1]["titulo"],
             tags=[{"tag": "Palavra do autor"}, {"tag": "Outra"}]),
        item(2, dois[2], sementes[2]["titulo"], abstractNote="Resumo já preenchido",
             tags=[{"tag": "Já tem"}], language="pt"),
        item(3, "", "Estudo sem DOI"),
    ]
    resp = {"abstract_inverted_index": {"Resumo": [0], "da": [1], "OpenAlex": [2]},
            "keywords": [{"display_name": "Ontologia"}, {"display_name": "Ensino"}],
            "language": "pt"}
    sem_resumo = {"abstract_inverted_index": None,
                  "keywords": [{"display_name": "Currículo"}], "language": "en"}
    crossref = {"message": {"abstract": "<jats:p>Resumo do Crossref</jats:p>"}}
    srv = Servidor(biblioteca, colecao, itens, openalex={dois[0]: resp, dois[1]: sem_resumo},
                   crossref={dois[1]: crossref})
    cli = ZC.Cliente("web", CHAVE_SINTETICA, srv)

    def alvo(**mudou):
        base = {"base": None, "expressao": None, "execucao": None, "colecao": None,
                "item": None, "biblioteca": None, "campos": None, "gravar": False}
        base.update(mudou)
        return types.SimpleNamespace(**base)

    def externos(pedidos):
        return [p for p in pedidos
                if urllib.parse.urlparse(p[1]).netloc in ("api.openalex.org",
                                                          "api.crossref.org")]

    # Sem --gravar: lê o Zotero, mas não consulta fonte externa nem grava.
    n, antes = len(srv.pedidos), srv.versao
    cod, msgs, saida = _calado(lambda: C.complementar(
        cx, alvo(colecao=colecao), cliente=cli, abrir=srv, pausa=0))
    g.testa("complementar sem --gravar: nenhuma fonte externa consultada, nada gravado no "
            "Zotero, e o item sem DOI é contado e listado por título",
            cod == Saida.OK and not externos(srv.pedidos[n:]) and srv.versao == antes
            and "Sem --gravar" in saida and "Itens sem DOI (1)" in saida
            and "Estudo sem DOI" in saida, f"{cod.name} {msgs[:1]} {saida[-200:]!r}")

    # Com --gravar: cada campo vazio recebe o valor da fonte devida; nada é sobrescrito.
    n = len(srv.pedidos)
    cod, msgs, saida = _calado(lambda: C.complementar(
        cx, alvo(colecao=colecao, gravar=True), cliente=cli, abrir=srv, pausa=0))
    d0 = srv.itens[itens[0]["key"]]["data"]
    d1 = srv.itens[itens[1]["key"]]["data"]
    d2 = srv.itens[itens[2]["key"]]["data"]
    linhas0 = (d0.get("extra") or "").splitlines()
    linhas1 = (d1.get("extra") or "").splitlines()
    hoje = __import__("datetime").date.today().isoformat()
    g.testa("complementar com --gravar: resumo e palavras-chave no item vazio; o idioma não é "
            "pedido no padrão e fica como estava",
            cod == Saida.OK and d0["abstractNote"] == "Resumo da OpenAlex"
            and [t["tag"] for t in d0["tags"]] == ["Ontologia", "Ensino"]
            and all(t.get("type") == ZI.ETIQUETA_AUTOMATICA for t in d0["tags"])
            and d0["language"] == "", f"{cod.name} {msgs[:1]} {d0}")
    g.testa("complementar: o `Extra` anterior é preservado e recebe uma linha de "
            "proveniência por campo, com fonte e data",
            linhas0[0] == "Nota anterior do pesquisador"
            and f"rsl-complemento: resumo OpenAlex {hoje}" in linhas0
            and f"rsl-complemento: palavras_chave OpenAlex {hoje}" in linhas0
            and not any("idioma" in l for l in linhas0), f"{linhas0}")
    g.testa("complementar: item com etiquetas não recebe as palavras-chave da OpenAlex, e o "
            "resumo vem do Crossref quando a OpenAlex não o traz",
            [t["tag"] for t in d1["tags"]] == ["Palavra do autor", "Outra"]
            and d1["abstractNote"] == "Resumo do Crossref" and d1["language"] == ""
            and f"rsl-complemento: resumo Crossref {hoje}" in linhas1
            and not any("palavras_chave" in l for l in linhas1), f"{d1}")
    g.testa("complementar: item com os campos preenchidos não muda nem é consultado",
            d2["abstractNote"] == "Resumo já preenchido" and d2["language"] == "pt"
            and d2["tags"] == [{"tag": "Já tem"}] and not d2.get("extra"), f"{d2}")
    pedidos = externos(srv.pedidos[n:])
    g.testa("complementar: uma consulta por DOI, só para o item com campo vazio",
            sum(1 for p in pedidos if urllib.parse.urlparse(p[1]).netloc
                == "api.openalex.org") == 2
            and sum(1 for p in pedidos if urllib.parse.urlparse(p[1]).netloc
                    == "api.crossref.org") == 1, f"{[p[1] for p in pedidos]}")
    restauracao = list(cx.config.caminho("temporarios.restauracao").glob("complementar_*.json"))
    g.testa("complementar com --gravar: ponto de restauração do alvo guardado",
            len(restauracao) == 1 and "Ponto de restauração" in saida,
            f"{restauracao} {saida[-160:]!r}")

    # Limite na OpenAlex: a resposta anterior fica no cache, o Crossref não é consultado,
    # nada se grava no Zotero e a saída nomeia o DOI, o código e o que falta.
    ordenados = sorted([dois[0], dois[1]])
    srv_lim = Servidor(biblioteca, colecao, copy.deepcopy(itens),
                       openalex={ordenados[0]: resp, ordenados[1]: 429},
                       crossref={ordenados[1]: crossref})
    cli_lim = ZC.Cliente("web", CHAVE_SINTETICA, srv_lim)
    cx_lim = ctx_metadados(cx, "metadados_busca_limite")
    versao_antes = srv_lim.versao
    cod, msgs = resultado(lambda: C.complementar(
        cx_lim, alvo(colecao=colecao, gravar=True), cliente=cli_lim, abrir=srv_lim,
        pausa=0))
    g.testa("complementar: 429 na OpenAlex interrompe sem gravar no Zotero, sem Crossref, "
            "e nomeia o DOI, o código e o que falta",
            cod == Saida.FONTE_EXTERNA and srv_lim.versao == versao_antes
            and not any(urllib.parse.urlparse(p[1]).netloc == "api.crossref.org"
                        for p in externos(srv_lim.pedidos))
            and any(ordenados[1] in m and "429" in m and "restantes" in m for m in msgs)
            and FM.estado(cx_lim, FM.OPENALEX, ordenados[0])[0] == "resposta"
            and FM.estado(cx_lim, FM.OPENALEX, ordenados[1])[0] == "não consultada",
            f"{cod.name} {msgs[:1]}")

    # Campo não pedido não é consultado nem gravado.
    srv2 = Servidor(biblioteca, colecao, copy.deepcopy(itens),
                    openalex={dois[0]: resp, dois[1]: sem_resumo},
                    crossref={dois[1]: crossref})
    cli2 = ZC.Cliente("web", CHAVE_SINTETICA, srv2)
    cx2 = ctx_metadados(cx, "metadados_busca_campos")
    cod, msgs, saida = _calado(lambda: C.complementar(
        cx2, alvo(colecao=colecao, campos="palavras_chave", gravar=True),
        cliente=cli2, abrir=srv2, pausa=0))
    e0 = srv2.itens[itens[0]["key"]]["data"]
    e1 = srv2.itens[itens[1]["key"]]["data"]
    g.testa("complementar --campos palavras_chave: só a etiqueta é gravada; resumo e idioma "
            "ficam vazios, e o item com etiqueta não muda",
            cod == Saida.OK and e0["abstractNote"] == "" and e0["language"] == ""
            and [t["tag"] for t in e0["tags"]] == ["Ontologia", "Ensino"]
            and e1["abstractNote"] == "" and e1["tags"] == itens[1]["data"]["tags"]
            and sum(1 for p in externos(srv2.pedidos)
                    if urllib.parse.urlparse(p[1]).netloc == "api.openalex.org") == 1
            and not any(urllib.parse.urlparse(p[1]).netloc == "api.crossref.org"
                        for p in externos(srv2.pedidos)), f"{cod.name} {e0} {e1}")

    # Idioma pedido explicitamente: só ele é gravado, e o resumo fica vazio.
    srv4 = Servidor(biblioteca, colecao, copy.deepcopy(itens),
                    openalex={dois[0]: resp, dois[1]: sem_resumo},
                    crossref={dois[1]: crossref})
    cli4 = ZC.Cliente("web", CHAVE_SINTETICA, srv4)
    cx4 = ctx_metadados(cx, "metadados_busca_idioma")
    cod, msgs, saida = _calado(lambda: C.complementar(
        cx4, alvo(colecao=colecao, campos="idioma", gravar=True),
        cliente=cli4, abrir=srv4, pausa=0))
    f0 = srv4.itens[itens[0]["key"]]["data"]
    f1 = srv4.itens[itens[1]["key"]]["data"]
    g.testa("complementar --campos idioma: só o idioma da OpenAlex é gravado; resumo e "
            "palavras-chave ficam vazios",
            cod == Saida.OK and f0["language"] == "pt" and f0["abstractNote"] == ""
            and not f0["tags"] and f1["language"] == "en" and f1["abstractNote"] == ""
            and not any("resumo" in l or "palavras_chave" in l
                        for l in (f0.get("extra") or "").splitlines()), f"{f0} {f1}")

    # Um item só: o plano e a gravação cobrem só ele.
    srv3 = Servidor(biblioteca, colecao, copy.deepcopy(itens),
                    openalex={dois[0]: resp, dois[1]: sem_resumo},
                    crossref={dois[1]: crossref})
    cli3 = ZC.Cliente("web", CHAVE_SINTETICA, srv3)
    cx3 = ctx_metadados(cx, "metadados_busca_item")
    cod, msgs, saida = _calado(lambda: C.complementar(
        cx3, alvo(item=itens[0]["key"], gravar=True), cliente=cli3, abrir=srv3, pausa=0))
    g.testa("complementar --item: o alvo é um item só",
            cod == Saida.OK and "1 item(ns) no alvo" in saida
            and srv3.itens[itens[0]["key"]]["data"]["abstractNote"] == "Resumo da OpenAlex"
            and srv3.itens[itens[1]["key"]]["data"]["abstractNote"] == "", f"{saida[:200]!r}")

    # Alvo por base: as execuções válidas da EB4 da WoS; a vencida aparece como excluída.
    pasta_reg = cx.config.caminho("temporarios.pasta")
    arq_reg = pasta_reg / "registro_complemento.toml"
    escreve_registro(arq_reg, {"bases": {"BD1": {"base": "wos", "execucoes": [
        {"id": "EB4EX1", "expressao": "EB4", "texto": "T", "filtros": {},
         "data_hora": "2026-01-01T00:00", "retorno": len(itens),
         "registros_lidos": len(itens), "colecao_zotero": colecao,
         "duplicatas_removidas": 0, "duplicatas": [], "status": "valida"},
        {"id": "EB4EX2", "expressao": "EB4", "texto": "T", "filtros": {},
         "data_hora": "2026-01-01T00:01", "retorno": 1, "registros_lidos": 1,
         "colecao_zotero": colecao, "duplicatas_removidas": 0, "duplicatas": [],
         "status": "valida", "estado": "vencido"}]}}})
    cx_base = cx.com_config(Configuracao(
        cx.config.com("execucao.registro", str(arq_reg)), cx.config.arquivo))
    srv_base = Servidor(biblioteca, colecao, copy.deepcopy(itens))
    cli_base = ZC.Cliente("web", CHAVE_SINTETICA, srv_base)
    cod, msgs, saida = _calado(lambda: C.complementar(
        cx_base, alvo(base="wos", expressao="EB4"), cliente=cli_base, abrir=srv_base,
        pausa=0))
    g.testa("complementar wos EB4: o plano cobre a versão ativa da base e a vencida aparece "
            "como excluída",
            cod == Saida.OK
            and "Alvo: execuções válidas de wos (BD1), expressão EB4" in saida
            and "excluída: BD1/EB4EX1 EB4 — versão vencida" in saida
            and f"{len(itens)} item(ns) no alvo" in saida,
            f"{cod.name} {msgs[:1]} {saida[:200]!r}")
    # Desliga o cálculo da versão ativa: as duas execuções entram e a vencida deixa de ser
    # excluída, então o caso acima falharia.
    original_versao = C.versao_ativa
    C.versao_ativa = lambda consultas: (list(consultas), [], [], {})
    try:
        cod_m, _, saida_m = _calado(lambda: C.complementar(
            cx_base, alvo(base="wos", expressao="EB4"), cliente=cli_base, abrir=srv_base,
            pausa=0))
    finally:
        C.versao_ativa = original_versao
    g.testa("complementar: sem o cálculo da versão ativa, a vencida entraria e o caso acima "
            "falharia",
            cod_m == Saida.OK and "excluída:" not in saida_m, saida_m[:200])

    # --execucao inexistente: DADOS com as disponíveis; sem o filtro, o caso passaria.
    cod, msgs = resultado(lambda: C.complementar(
        cx_base, alvo(base="wos", execucao="NAOEXISTE"), cliente=cli_base, abrir=srv_base,
        pausa=0))
    g.testa("complementar --execucao inexistente: DADOS e nomeia as execuções disponíveis",
            cod == Saida.DADOS and any("NAOEXISTE" in m and "EB4EX1" in m and "EB4EX2" in m
                                       for m in msgs), f"{cod.name} {msgs[:1]}")
    original_exec = C._execucoes_da_base
    C._execucoes_da_base = (lambda b_, base, expr, execucao:
                            original_exec(b_, base, expr, None))
    try:
        cod_m, _ = resultado(lambda: C.complementar(
            cx_base, alvo(base="wos", execucao="NAOEXISTE"), cliente=cli_base,
            abrir=srv_base, pausa=0))
    finally:
        C._execucoes_da_base = original_exec
    g.testa("complementar: sem o filtro de --execucao, o caso acima passaria",
            cod_m == Saida.OK, cod_m.name)

    # --item com --biblioteca: a biblioteca escolhida vale, não a das buscas da configuração.
    dado_bib = copy.deepcopy(cx.config.dado)
    dado_bib["zotero"]["search_library"] = "groups/9999999"
    cx_bib = cx.com_config(Configuracao(dado_bib, cx.config.arquivo))
    srv_bib = Servidor(biblioteca, colecao, copy.deepcopy(itens))
    cli_bib = ZC.Cliente("web", CHAVE_SINTETICA, srv_bib)
    cod, msgs, saida = _calado(lambda: C.complementar(
        cx_bib, alvo(item=itens[0]["key"], biblioteca=biblioteca), cliente=cli_bib,
        abrir=srv_bib, pausa=0))
    lido = f"{biblioteca}/items/{itens[0]['key']}"
    g.testa("complementar --item --biblioteca: lê o item na biblioteca escolhida, não na "
            "biblioteca das buscas da configuração",
            cod == Saida.OK and "1 item(ns) no alvo" in saida
            and any(lido in u for _, u, _, _ in srv_bib.pedidos),
            f"{cod.name} {msgs[:1]} {[u for _, u, _, _ in srv_bib.pedidos][:2]}")
    original_bib = C._biblioteca
    C._biblioteca = lambda valor, cfg: cfg.biblioteca("zotero.search_library")
    try:
        cod_m, _ = resultado(lambda: C.complementar(
            cx_bib, alvo(item=itens[0]["key"], biblioteca=biblioteca), cliente=cli_bib,
            abrir=srv_bib, pausa=0))
    finally:
        C._biblioteca = original_bib
    g.testa("complementar: sem o --biblioteca efetivo, o item não seria encontrado e o caso "
            "acima falharia",
            cod_m != Saida.OK, cod_m.name)

    # Alvos e campos inválidos.
    for nome, alvo_ruim, trecho in (
            ("sem alvo", alvo(), "exatamente um alvo"),
            ("dois alvos", alvo(base="wos", item="AUTO0000"), "exatamente um alvo"),
            ("campo desconhecido", alvo(colecao=colecao, campos="autores"),
             "autores")):
        cod, msgs = resultado(lambda: C.complementar(cx, alvo_ruim, cliente=cli,
                                                     abrir=srv, pausa=0))
        g.testa(f"complementar: {nome} reprova com USO e o motivo",
                cod == Saida.USO and any(trecho in m for m in msgs),
                f"{cod.name} {msgs[:1]}")


def _colecao_das_buscas(ctx, g):
    """A coleção das buscas é a chave de `[zotero] search_collection`, conferida na raiz da
    biblioteca de `[zotero] search_library`, sem listar a raiz e sem criar nada."""
    biblioteca = "groups/6781444"

    def contexto(chave):
        dado = copy.deepcopy(ctx.config.dado)
        dado["zotero"].update(search_library=biblioteca, search_collection=chave)
        return ctx.com_config(Configuracao(dado, ctx.config.arquivo))

    srv = ServidorColecoes(biblioteca, {"BUSCAS01": ("buscas", None),
                                        "FILHA001": ("buscas", "BUSCAS01")})
    cli = ZC.Cliente("local", None, srv, _credenciais_sinteticas)
    cod, msgs = resultado(lambda: ZB.colecao_das_buscas(contexto("BUSCAS01"), cli))
    g.testa("coleção das buscas resolvida pela chave, sem listar a raiz",
            cod == Saida.OK
            and ZB.colecao_das_buscas(contexto("BUSCAS01"), cli) == (biblioteca, "BUSCAS01")
            and all(f"/{biblioteca}/collections/BUSCAS01" in u for _, u, _, _ in srv.pedidos),
            f"{cod.name} {msgs[:1]}")
    srv.colecoes.pop("BUSCAS01")
    cod, msgs = resultado(lambda: ZB.colecao_das_buscas(contexto("BUSCAS01"), cli))
    g.testa("reprovou (DADOS): chave da coleção das buscas inexistente, nomeando a chave e a "
            "biblioteca, sem criar",
            cod == Saida.DADOS and any("BUSCAS01" in m and biblioteca in m for m in msgs)
            and not any(m == "POST" for m, _, _, _ in srv.pedidos), f"{cod.name} {msgs[:1]}")
    srv.colecoes["BUSCAS01"] = ("buscas", None)
    cod, msgs = resultado(lambda: ZB.colecao_das_buscas(contexto("FILHA001"), cli))
    g.testa("reprovou (DADOS): chave de subcoleção no lugar da coleção das buscas",
            cod == Saida.DADOS and any("FILHA001" in m and "raiz" in m for m in msgs),
            f"{cod.name} {msgs[:1]}")
    criada = ZB.garante(cli, biblioteca, None, "outra")
    g.testa("`garante` na raiz cria sem coleção-mãe",
            srv.colecoes.get(criada) == ("outra", None), f"{criada}")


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
            raise _erro(url, self.falhas[len(self.pedidos)])
        partes = urllib.parse.urlparse(url)
        q = urllib.parse.parse_qs(partes.query)
        assert q["format"] == ["ris"]
        ini, lim = int(q["start"][0]), int(q["limit"][0])
        corpo = "".join(self.registros[ini:ini + lim])
        return _Resposta(200, corpo.encode("utf-8"),
                         {"Total-Results": str(len(self.registros))})


def _sem_numero(funcao, *a):
    """Chama `funcao` e descarta o número devolvido (resultado() o leria como código)."""
    funcao(*a)


def _obtencao(g, pasta):
    """`obtem_exportacao`: RIS paginado e legível pelo leitor das análises, com o número de
    registros servido; interrupção no meio deixa o anterior intacto, sem arquivo parcial;
    conteúdo com a chave não é gravado."""
    from ..busca.leitores import le_arquivo                       # noqa: PLC0415
    n = ZC.POR_PAGINA + ZC.POR_PAGINA // 2
    regs = [f"TY  - JOUR\nTI  - Registro sintetico {k}\nPY  - 2020\n"
            f"DO  - 10.0000/autoteste.obtencao.{k}\nER  - \n\n" for k in range(n)]
    destino = pasta / "wos" / "3f9a0c1d2e7b.ris"
    srv = ServidorRIS("groups/1", "EXEC0001", regs)
    cod, msgs = resultado(lambda: _sem_numero(ZP.obtem_exportacao,
        ZC.Cliente("local", None, srv, _credenciais_sinteticas), "groups/1", "EXEC0001", destino))
    lidos = le_arquivo(destino) if destino.exists() else []
    g.testa(f"obtenção: {n} registros em duas páginas, gravados e legíveis pelo leitor",
            cod == Saida.OK and len(srv.pedidos) == 2 and len(lidos) == n
            and lidos[-1]["doi"] == f"10.0000/autoteste.obtencao.{n - 1}",
            f"{cod.name} {len(srv.pedidos)} pedidos, {len(lidos)} lidos {msgs[:1]}")
    anterior = destino.read_text(encoding="utf-8")
    falha = ServidorRIS("groups/1", "EXEC0001", regs[:-1], falhas={2: 503})
    cod, msgs = resultado(lambda: _sem_numero(ZP.obtem_exportacao,
        ZC.Cliente("local", None, falha, _credenciais_sinteticas), "groups/1", "EXEC0001",
        destino))
    sobras = [x.name for x in destino.parent.iterdir() if x.name != destino.name]
    g.testa("obtenção interrompida na segunda página: FONTE_EXTERNA, anterior intacto, sem "
            "arquivo parcial nem temporário",
            cod == Saida.FONTE_EXTERNA and destino.read_text(encoding="utf-8") == anterior
            and not sobras and len(falha.pedidos) == 2, f"{cod.name} {sobras}")
    vazia = ServidorRIS("groups/1", "APAGADA1", [])
    nada = pasta / "wos" / "apagada.ris"
    cod, msgs = resultado(lambda: _sem_numero(ZP.obtem_exportacao,
        ZC.Cliente("local", None, vazia, _credenciais_sinteticas), "groups/1", "APAGADA1", nada))
    g.testa("reprovou (DADOS): coleção sem itens (vazia ou apagada, a via local responde 200), "
            "nada gravado", cod == Saida.DADOS and not nada.exists(), f"{cod.name}")
    vaza = ServidorRIS("groups/1", "EXEC0001",
                       [f"TY  - JOUR\nTI  - {CHAVE_SINTETICA}\nER  - \n\n"])
    outro = pasta / "web" / "vaza.ris"
    cod, msgs = resultado(lambda: _sem_numero(ZP.obtem_exportacao,
        ZC.Cliente("web", CHAVE_SINTETICA, vaza), "groups/1", "EXEC0001", outro))
    g.testa("obtenção com a chave no conteúdo: nada gravado",
            cod == Saida.FONTE_EXTERNA and not outro.exists(), f"{cod.name}")
