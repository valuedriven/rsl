"""Autoteste de `sementes sincronizar`, sem rede: o servidor simulado de `autoteste.zotero`
faz o papel do Zotero (coleção, busca na biblioteca, criação e PATCH), do Crossref e da
OpenAlex. As sementes vêm do arquivo de sementes corrente, lido sem o casamento com a cópia
(`leitura.sementes_do_arquivo`); os itens e os registros simulados são gerados delas.

Prova, cada caso exigindo a reprovação ou o comportamento esperado:
  - o plano: o item da biblioteca com o DOI é acrescentado; a busca que devolve outro DOI não
    conta como achado; dois itens com o DOI ficam como pendência, sem escolha; o item fora do
    arquivo, com ou sem DOI, é retirado; a coleção alinhada não tem plano;
  - o item novo: pelo Crossref, com sobrenome e prenome e os campos que o tipo admite; pela
    OpenAlex quando o Crossref responde 404; registro sem ano é pendência; erro do Crossref
    diferente de 404 interrompe sem consultar a OpenAlex; a resposta vai ao cache;
  - a gravação: o ensaio não faz pedido de escrita nem grava a cópia; a ordem acrescentar →
    criar → retirar; a retirada só tira a coleção de sementes e não usa DELETE; o conflito
    interrompe sem nova tentativa e sem etapa encadeada; sem nada a alinhar, nenhum ponto de
    restauração;
  - o encadeamento: cópia → metadados (OpenAlex) → resumo pelo Crossref → complemento,
    com o mesmo arquivo de sementes; a pendência para antes dos metadados; a falha da
    OpenAlex para antes do complemento;
  - o arquivo: fora do esquema é PROTOCOLO_ILEGIVEL, e caminho inexistente é DADOS, ambos
    sem pedido ao Zotero.
"""

import copy
import pathlib
import re
import tempfile
import urllib.parse

from .. import doi as _doi
from ..integracoes import metadados as FM
from ..integracoes.zotero import cliente as ZC, item as ZI, copia as ZP
from .. import sincronizacao_sementes as SS
from ..config import Configuracao
from ..leitura import sementes_do_arquivo
from ..saida import Saida
from . import temporarios_em
from ..integracoes.memoria import CHAVE_SINTETICA, Servidor, item_sintetico
from ..integracoes.metadados import Metadados
from .zotero import _calado

OUTRA = "OUTRA001"


def _crossref(titulo, ano=2020, tipo="journal-article", numero="2"):
    m = {"type": tipo, "title": [titulo, f"{titulo} (outro idioma)"],
         "author": [{"family": "Sobrenome", "given": "Prenome"},
                    {"name": "Grupo de Pesquisa"}],
         "container-title": ["Veículo sintético"], "volume": "7", "issue": numero,
         "page": "10-20"}
    if ano:
        m["issued"] = {"date-parts": [[ano, 3, 1]]}
        m["published-online"] = {"date-parts": [[ano, 3, 1]]}
        # A impressa, um ano depois da em linha, como nos registros reais.
        m["published-print"] = {"date-parts": [[ano + 1, 6]]}
    return {"message": m}


def _openalex(titulo, ano=2021):
    r = {"type": "article", "title": titulo,
         "authorships": [{"author": {"display_name": "Nome Único Da Silva"}}],
         "primary_location": {"source": {"display_name": "Fonte da OpenAlex"}},
         "biblio": {"volume": "3", "issue": "1", "first_page": "5", "last_page": "9"}}
    if ano:
        r["publication_year"] = ano
    return r


def _contexto(ctx, tmp):
    dado = copy.deepcopy(ctx.config.dado)
    temporarios_em(dado, pathlib.Path(tmp) / "tmp", zotero="zotero.json")
    dado["zotero"]["acesso"] = "web"
    return ctx.com_config(Configuracao(dado, ctx.config.arquivo)).com_zotero(None)


def _cenario(sementes, colecao, completo=False):
    """Servidor com a coleção e a biblioteca de um cenário. Sempre: s0 e s6.. na coleção;
    s1 na biblioteca, fora da coleção; na coleção, um item fora do arquivo e um sem DOI. Sem
    `completo`: s2 com dois itens na biblioteca; s3 só com item de DOI que contém o dela (a
    busca por trecho o devolve), e registro de capítulo no Crossref; s4 sem registro no
    Crossref e com registro na OpenAlex; s5 sem ano nas duas fontes. Com `completo`, s2..s5
    têm registro completo no Crossref, e a sincronização não deixa pendência."""
    dois = [_doi.normaliza(e["doi"]) for e in sementes]
    itens = [item_sintetico(k, e["doi"], f"Título sintético {k}", colecao)
             for k, e in enumerate(sementes) if k == 0 or k >= 6]
    itens.append(item_sintetico(1, sementes[1]["doi"], "Na biblioteca, fora da coleção", OUTRA,
                                collections=[OUTRA]))
    fora = item_sintetico(800, "10.9999/autoteste.fora", "Fora do arquivo", colecao,
                          collections=[colecao, OUTRA])
    sem_doi = item_sintetico(801, "", "PDF solto sem DOI", colecao)
    itens += [fora, sem_doi]
    crossref, openalex = {}, {}
    if completo:
        for k in range(2, 6):
            crossref[dois[k]] = _crossref(f"Registro {k}")
    else:
        itens += [item_sintetico(802, sementes[2]["doi"], "Duplicata A", OUTRA,
                                 collections=[OUTRA]),
                  item_sintetico(803, sementes[2]["doi"].upper(), "Duplicata B", OUTRA,
                                 collections=[OUTRA]),
                  item_sintetico(804, sementes[3]["doi"] + "9", "Outro DOI", OUTRA,
                                 collections=[OUTRA])]
        crossref[dois[3]] = _crossref("Capítulo sintético", tipo="book-chapter", numero="4")
        openalex[dois[4]] = _openalex("Registro da OpenAlex")
        crossref[dois[5]] = _crossref("Sem ano no Crossref", ano=None)
        openalex[dois[5]] = _openalex("Sem ano na OpenAlex", ano=None)
    srv = Servidor("", colecao, itens, openalex=openalex, crossref=crossref)
    return srv, fora["key"], sem_doi["key"]


def _servidor(ctx, srv):
    srv.biblioteca = ctx.config.valor("zotero.seeds_library")
    return ZC.Cliente("web", CHAVE_SINTETICA, srv)


def _escritas(srv, inicio=0):
    return [(m, urllib.parse.urlparse(u).path) for m, u, _, _ in srv.pedidos[inicio:]
            if m in ZC.METODOS_ESCRITA]


def _de(p, chave, e):
    return any(x["semente"]["id"] == e["id"] for x in p[chave])


def casos(ctx, g):
    try:
        sementes = sementes_do_arquivo(ctx)
    except Exception as e:                                          # noqa: BLE001
        g.nao_executa(f"arquivo de sementes ilegível ({e})")
        return
    if len(sementes) < 7:
        g.nao_executa("menos de sete sementes: sem como montar o cenário simulado")
        return
    colecao = ctx.config.valor("zotero.seeds_collection")
    with tempfile.TemporaryDirectory() as tmp:
        _plano(_contexto(ctx, tmp), g, sementes, colecao)
    with tempfile.TemporaryDirectory() as tmp:
        _fonte_externa(_contexto(ctx, tmp), g, sementes, colecao)
    with tempfile.TemporaryDirectory() as tmp:
        _gravacao(_contexto(ctx, tmp), g, sementes, colecao)
    with tempfile.TemporaryDirectory() as tmp:
        _alinhada(_contexto(ctx, tmp), g, sementes, colecao)
    with tempfile.TemporaryDirectory() as tmp:
        _conflito(_contexto(ctx, tmp), g, sementes, colecao)
    with tempfile.TemporaryDirectory() as tmp:
        _encadeamento(_contexto(ctx, tmp), g, sementes, colecao)
    with tempfile.TemporaryDirectory() as tmp:
        _arquivo(_contexto(ctx, tmp), g, sementes, colecao, tmp)


def _plano(cx, g, sementes, colecao):
    srv, fora, sem_doi = _cenario(sementes, colecao)
    cli = _servidor(cx, srv)
    s = sementes
    resultado = {}
    cod, msgs, saida = _calado(lambda: resultado.setdefault(
        "p", SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), pausa=0)))
    p = resultado.get("p")
    if cod != Saida.OK or p is None:
        g.falha(f"ensaio do cenário com pendências: {cod.name} {msgs[:1]}")
        return
    g.testa("ensaio: nenhum pedido de escrita ao Zotero, nenhuma cópia gravada e nenhuma "
            "etapa encadeada",
            not _escritas(srv) and not cx.config.caminho("temporarios.zotero").exists()
            and "não rodaram" in saida and "== cópia da coleção" not in saida,
            f"{_escritas(srv)} {saida[-160:]!r}")
    g.testa("ensaio: o plano nomeia a semente, o DOI e a ação prevista",
            f"{s[1]['id']} {s[1]['doi']}: acrescentar" in saida
            and f"{s[3]['id']} {s[3]['doi']}: criar" in saida, saida[:300])
    acrescentado = next((x for x in p["acrescentar"] if x["semente"]["id"] == s[1]["id"]),
                        None)
    g.testa("item da biblioteca fora da coleção: acrescentar, sem criar",
            acrescentado is not None and acrescentado["campos"]["chave_item"] == "AUTO0001"
            and not _de(p, "criar", s[1]), f"{p['acrescentar']}")
    g.testa("busca que devolve outro DOI (trecho) não conta como achado: a semente é criada",
            _de(p, "criar", s[3]) and not _de(p, "acrescentar", s[3]),
            f"acrescentar {[x['semente']['id'] for x in p['acrescentar']]}")
    dup = next((x for x in p["pendencia"] if x["semente"]["id"] == s[2]["id"]), None)
    g.testa("dois itens da biblioteca com o DOI: pendência com as duas chaves, nenhum escolhido",
            dup is not None and "AUTO0802" in dup["motivo"] and "AUTO0803" in dup["motivo"]
            and not _de(p, "acrescentar", s[2]) and not _de(p, "criar", s[2]), f"{dup}")
    retirar = {x["campos"]["chave_item"] for x in p["retirar"]}
    g.testa("item fora do arquivo e item sem DOI: os dois a retirar",
            retirar == {fora, sem_doi}, f"{sorted(retirar)}")
    g.testa("item sem DOI listado pela chave e pelo título",
            f"item {sem_doi} (sem DOI): retirar" in saida and "PDF solto sem DOI" in saida,
            saida[-300:])
    cap = next((x for x in p["criar"] if x["semente"]["id"] == s[3]["id"]), None)
    d = (cap or {}).get("dado") or {}
    g.testa("item novo pelo Crossref: tipo, título, autores com sobrenome e prenome, ano, "
            "veículo, volume, páginas, DOI e a coleção de sementes",
            cap is not None and cap["fonte"] == "Crossref" and d.get("itemType") == "bookSection"
            and d.get("title") == "Capítulo sintético"
            and d.get("creators", [{}])[0] == {"creatorType": "author", "lastName": "Sobrenome",
                                               "firstName": "Prenome"}
            and d.get("date") == "2021" and d.get("bookTitle") == "Veículo sintético"
            and d.get("volume") == "7" and d.get("pages") == "10-20"
            and d.get("DOI") == s[3]["doi"] and d.get("collections") == [colecao], f"{d}")
    so_online = FM.registro_crossref({"message": {"issued": {"date-parts": [[2019, 5]]},
                                                 "published-online": {"date-parts": [[2019]]}}})
    g.testa("ano do Crossref: o da publicação impressa quando há (aqui, 2021, e não 2020 da "
            "em linha); sem ela, o de `issued`",
            d.get("date") == "2021" and so_online["ano"] == 2019,
            f"{d.get('date')} {so_online['ano']}")
    g.testa("campos admitidos pelo tipo: o capítulo não leva `issue` nem `publicationTitle`, e "
            "o descarte do número se relata",
            "issue" not in d and "publicationTitle" not in d
            and any("descartado" in n for n in (cap or {}).get("notas", [])), f"{d}")
    oa = next((x for x in p["criar"] if x["semente"]["id"] == s[4]["id"]), None)
    g.testa("Crossref 404: o item vem da OpenAlex (nome único no criador), e o relato nomeia a "
            "fonte",
            oa is not None and oa["fonte"] == "OpenAlex"
            and oa["dado"]["creators"][0].get("name") == "Nome Único Da Silva"
            and f"{s[4]['id']} {s[4]['doi']}: criar item (journalArticle) pelo registro da "
                "OpenAlex" in saida, f"{oa}")
    ano = next((x for x in p["pendencia"] if x["semente"]["id"] == s[5]["id"]), None)
    g.testa("registro sem ano no Crossref nem na OpenAlex: pendência com o campo, sem item",
            ano is not None and "ano" in ano["motivo"] and not _de(p, "criar", s[5]),
            f"{ano}")
    cache = FM.pasta(cx, FM.CROSSREF)
    g.testa("respostas da criação no cache `[temporarios] metadados`, pelo nome do DOI; o 404, com o "
            "marcador",
            (cache / _doi.nome_arquivo(s[3]["doi"])).exists()
            and (cache / FM.marcador(_doi.nome_arquivo(s[4]["doi"]))).exists()
            and (FM.pasta(cx, FM.OPENALEX) / _doi.nome_arquivo(s[4]["doi"])).exists(),
            f"{sorted(x.name for x in cache.glob('*'))}")
    n = len(srv.pedidos)
    _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), pausa=0))
    fontes = [u for _, u, _, _ in srv.pedidos[n:]
              if urllib.parse.urlparse(u).netloc in ("api.crossref.org", "api.openalex.org")]
    g.testa("segundo ensaio: o registro já no cache não se consulta de novo", not fontes,
            f"{fontes[:2]}")


def _fonte_externa(cx, g, sementes, colecao):
    srv, _, _ = _cenario(sementes, colecao)
    srv.crossref[_doi.normaliza(sementes[4]["doi"])] = 500
    cli = _servidor(cx, srv)
    cod, msgs, _ = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), gravar=True,
                                                 pausa=0))
    alvo = sementes[4]["doi"]
    pediu_oa = [u for _, u, _, _ in srv.pedidos if "api.openalex.org" in u
                and _doi.normaliza(alvo) in _doi.normaliza(urllib.parse.unquote(u))]
    g.testa("reprovou (FONTE_EXTERNA): erro 500 do Crossref, sem consultar a OpenAlex para a "
            "semente e sem pedido de escrita",
            cod == Saida.FONTE_EXTERNA and not pediu_oa and not _escritas(srv)
            and any(sementes[4]["id"] in m and "500" in m for m in msgs),
            f"{cod.name} {len(pediu_oa)} {msgs[:1]}")


def _gravacao(cx, g, sementes, colecao):
    srv, fora, sem_doi = _cenario(sementes, colecao, completo=True)
    cli = _servidor(cx, srv)
    restauracao = cx.config.caminho("temporarios.restauracao")
    marcos = {}

    def ao_pedir(metodo, caminho):
        if metodo in ZC.METODOS_ESCRITA and "primeira" not in marcos:
            marcos["primeira"] = sorted(restauracao.glob("*_antes_*.json")) \
                if restauracao.exists() else []
    srv.ao_pedir = ao_pedir
    cod, msgs, saida = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), gravar=True,
                                                     pausa=0))
    escritas = _escritas(srv)
    b = srv.biblioteca
    esperadas = ([("PATCH", f"/{b}/items/AUTO0001")] + [("POST", f"/{b}/items")] * 4
                 + sorted([("PATCH", f"/{b}/items/{fora}"), ("PATCH", f"/{b}/items/{sem_doi}")]))
    alinhamento = escritas[:1] + escritas[1:5] + sorted(escritas[5:7])
    g.testa("com --gravar: acrescentar → criar → retirar, um pedido por item, nenhum DELETE",
            cod == Saida.OK and alinhamento == esperadas
            and not any(m == "DELETE" for m, _ in escritas), f"{cod.name} {escritas[:8]} "
                                                             f"{msgs[:1]}")
    g.testa("ponto de restauração guardado antes do primeiro pedido de escrita",
            bool(marcos.get("primeira")), f"{marcos}")
    acr = srv.itens["AUTO0001"]["data"]["collections"]
    g.testa("acréscimo preserva a outra coleção do item", sorted(acr) == sorted([OUTRA, colecao]),
            f"{acr}")
    sai = srv.itens[fora]["data"]["collections"]
    g.testa("retirada tira só a coleção de sementes: o item continua na biblioteca e na outra "
            "coleção", fora in srv.itens and sai == [OUTRA], f"{sai}")
    criados = [srv.itens[k]["data"] for k in srv.criados]
    g.testa("criação com um item por pedido e `Zotero-Write-Token`, na coleção de sementes",
            len(criados) == 4 and all(d["collections"] == [colecao] for d in criados)
            and all(len(c) == 1 and "zotero-write-token" in h
                    for m, _, h, c in srv.pedidos if m == "POST"), f"{len(criados)}")
    doc = ZP.le_copia(cx.config.caminho("temporarios.zotero"))
    na_copia = {ZI.campos(i)["doi"] for i in doc["itens"]}
    dois = {_doi.normaliza(e["doi"]) for e in sementes}
    g.testa("encadeamento completo: a cópia regravada tem só as sementes do arquivo",
            na_copia == dois and "== cópia da coleção" in saida
            and "== complemento do Zotero" in saida, f"{len(na_copia)} {saida[-200:]!r}")


def _alinhada(cx, g, sementes, colecao):
    itens = [item_sintetico(k, e["doi"], f"Título {k}", colecao)
             for k, e in enumerate(sementes)]
    srv = Servidor("", colecao, itens)
    cli = _servidor(cx, srv)
    cod, msgs, saida = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), pausa=0))
    g.testa("coleção alinhada: o plano diz que não há alinhamento a fazer",
            cod == Saida.OK and "não há alinhamento a fazer" in saida, f"{cod.name} {msgs[:1]}")
    cod, msgs, saida = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), gravar=True,
                                                     pausa=0))
    restauracao = cx.config.caminho("temporarios.restauracao")
    g.testa("nada a alinhar com --gravar: nenhum ponto de restauração, e as etapas encadeadas "
            "rodam",
            cod == Saida.OK and "== cópia da coleção" in saida
            and not (restauracao.exists() and any(restauracao.glob("*_antes_*.json"))),
            f"{cod.name} {msgs[:1]}")


def _conflito(cx, g, sementes, colecao):
    srv, fora, _ = _cenario(sementes, colecao, completo=True)
    cli = _servidor(cx, srv)
    feito = {}

    def ao_pedir(metodo, caminho):
        if metodo == "PATCH" and caminho.endswith(fora) and not feito:
            feito["sim"] = True
            srv.altera(fora, title="mudou na interface")
    srv.ao_pedir = ao_pedir
    cod, msgs, saida = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), gravar=True,
                                                     pausa=0))
    ultimo = srv.pedidos[-1]
    g.testa("conflito na retirada: FONTE_EXTERNA no item, os anteriores gravados e nomeados, "
            "sem nova tentativa nem etapa encadeada",
            cod == Saida.FONTE_EXTERNA and ultimo[0] == "PATCH" and ultimo[1].endswith(fora)
            and sum(1 for m, u, _, _ in srv.pedidos if m == "PATCH" and u.endswith(fora)) == 1
            and any("10.9999/autoteste.fora" in m and _doi.normaliza(sementes[1]["doi"]) in m
                    for m in msgs)
            and "== cópia da coleção" not in saida, f"{cod.name} {msgs[:1]}")
    srv2, _, _ = _cenario(sementes, colecao, completo=True)
    srv2.recusa_criacao = True
    cod, msgs, _ = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=_servidor(cx, srv2), metadados=Metadados(srv2)), gravar=True, pausa=0))
    posts = [x for x in srv2.pedidos if x[0] == "POST"]
    g.testa("criação recusada (`failed`): FONTE_EXTERNA, sem novo pedido",
            cod == Saida.FONTE_EXTERNA and len(posts) == 1
            and any("campo recusado" in m for m in msgs), f"{cod.name} {len(posts)} {msgs[:1]}")


def _encadeamento(cx, g, sementes, colecao):
    # Pendência: s2 com dois itens na biblioteca; o resto se resolve.
    srv, _, _ = _cenario(sementes, colecao, completo=True)
    srv.itens["AUTO0802"] = item_sintetico(802, sementes[2]["doi"], "Duplicata A", OUTRA,
                                           collections=[OUTRA])
    srv.itens["AUTO0803"] = item_sintetico(803, sementes[2]["doi"], "Duplicata B", OUTRA,
                                           collections=[OUTRA])
    cli = _servidor(cx, srv)
    cod, msgs, saida = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), gravar=True,
                                                     pausa=0))
    oa = [u for _, u, _, _ in srv.pedidos if "api.openalex.org" in u]
    g.testa("pendência depois do alinhamento: DADOS, nomeando a semente; a cópia é regravada e "
            "a etapa de metadados não roda",
            cod == Saida.DADOS and any(sementes[2]["id"] in m for m in msgs)
            and cx.config.caminho("temporarios.zotero").exists() and not oa
            and "== metadados pela OpenAlex" not in saida, f"{cod.name} {len(oa)} {msgs[:1]}")

    # Falha da OpenAlex na etapa de metadados: o complemento não roda.
    srv2, _, _ = _cenario(sementes, colecao, completo=True)
    srv2.openalex[_doi.normaliza(sementes[0]["doi"])] = 500
    cod, msgs, saida = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=_servidor(cx, srv2), metadados=Metadados(srv2)), gravar=True,
                                                     pausa=0))
    depois = [k for k, x in enumerate(srv2.pedidos) if "api.openalex.org" in x[1]]
    patch_depois = [x for x in srv2.pedidos[(depois or [0])[-1]:] if x[0] == "PATCH"]
    g.testa("falha da OpenAlex: FONTE_EXTERNA nomeando a etapa de metadados, e o "
            "complemento do Zotero não roda",
            cod == Saida.FONTE_EXTERNA and bool(depois) and not patch_depois
            and any('etapa "metadados pela OpenAlex"' in m for m in msgs)
            and "== complemento do Zotero" not in saida, f"{cod.name} {msgs[:1]}")

    # O mesmo arquivo de sementes em todas as etapas: só as três primeiras sementes.
    texto = cx.texto_sementes
    inicios = [m.start() for m in re.finditer(r"(?m)^\[\[sementes\]\]", texto)]
    parcial = texto[:inicios[3]] if len(inicios) > 3 else None
    if parcial is None:
        g.falha("mutação não aplicada: arquivo de sementes com só as três primeiras")
        return
    srv3, _, _ = _cenario(sementes, colecao, completo=True)
    cx3 = cx.com_sementes(parcial, "sementes_parciais.toml")
    cod, msgs, saida = _calado(lambda: SS.sincronizar(cx3.com_integracoes(zotero=_servidor(cx, srv3), metadados=Metadados(srv3)), gravar=True,
                                                     pausa=0))
    doc = ZP.le_copia(cx.config.caminho("temporarios.zotero"))
    g.testa("o arquivo de sementes da execução chega às etapas encadeadas: a cópia e o "
            "complemento com só as três sementes dele",
            cod == Saida.OK and len(doc["itens"]) == 3
            and "== complemento do Zotero" in saida, f"{cod.name} {msgs[:1]}")


def _arquivo(cx, g, sementes, colecao, tmp):
    srv, _, _ = _cenario(sementes, colecao)
    cli = _servidor(cx, srv)
    texto = cx.texto_sementes
    sem_doi = re.sub(r'(?m)^doi\s*=.*\n', "", texto, count=1)
    cod, msgs, _ = _calado(lambda: SS.sincronizar(cx.com_sementes(sem_doi).com_integracoes(zotero=cli, metadados=Metadados(srv)), pausa=0))
    g.testa("reprovou (PROTOCOLO_ILEGIVEL): semente sem `doi`, nomeando a semente e o campo, "
            "sem pedido ao Zotero",
            sem_doi != texto and cod == Saida.PROTOCOLO_ILEGIVEL and not srv.pedidos
            and any(sementes[0]["id"] in m and "doi" in m for m in msgs),
            f"{cod.name} {len(srv.pedidos)} {msgs[:1]}")
    cod, msgs, _ = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), caminho="nao_existe.toml", pausa=0))
    g.testa("reprovou (DADOS): --sementes inexistente, nomeando o caminho, sem pedido ao Zotero",
            cod == Saida.DADOS and not srv.pedidos
            and any("nao_existe.toml" in m for m in msgs), f"{cod.name} {msgs[:1]}")
    externo = pathlib.Path(tmp) / "sementes.toml"
    externo.write_text(texto, encoding="utf-8")
    cod, msgs, _ = _calado(lambda: SS.sincronizar(cx.com_integracoes(zotero=cli, metadados=Metadados(srv)), caminho=str(externo), pausa=0))
    g.testa("reprovou (DADOS): --sementes fora da raiz do projeto, sem pedido ao Zotero",
            cod == Saida.DADOS and not srv.pedidos and any("fora da raiz" in m for m in msgs),
            f"{cod.name} {msgs[:1]}")
    _, aviso = SS.arquivo_de_sementes(cx, cx.config.valor("protocolo.sementes"))
    _, outro = SS.arquivo_de_sementes(cx, "config.toml")
    g.testa("--sementes com o arquivo configurado não avisa; com outro, o aviso nomeia os dois",
            aviso is None and outro is not None and "config.toml" in outro
            and cx.config.valor("protocolo.sementes") in outro, f"{aviso} {outro}")
