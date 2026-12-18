"""Fase de outros idiomas: candidatos, nos demais idiomas do quadro, para os termos
consultados na execução com `--gravar`.

Para cada termo consultado nesta execução com recomendação, e para o termo livre da língua
nativa (de que se admitem sinônimos nas demais línguas), e para cada outro idioma do
quadro em que a faceta tem instrumento `Automático`, consulta-se o instrumento de origem para
conhecer as relações do termo e procura-se, no instrumento do idioma-alvo, a forma de cada
relação. O tipo da relação importa: USE/UP é outro rótulo do mesmo conceito e TR é conceito
vizinho, e ambos sugerem "Termos sinônimos ou relacionados"; TG/TE são vizinhos hierárquicos
e não sugerem linha; o rótulo preferido sugere "Descritores correspondentes". Sem relação nem
casamento, não há grupo sugerido: "Termo livre" é decisão do ReT.

Os candidatos são impressos e nunca gravados, nem no registro nem no protocolo: ainda não são
termos do quadro. A inclusão é ato do pesquisador, e o termo se registra em caixa baixa. A
mesma coleta, restrita ao idioma de uma célula pendente e partindo dos termos nativos da
linha, é a sugestão de `termos sugerir`.
"""

from ..dominio.controle_terminologico import R_DESCRITORES, R_RELACIONADOS
from ..markdown import normaliza_termo
from ..integracoes import tematres
from .planejamento import automaticos

TIPOS_RELACAO = (("USE/UP", "fetchAlt"), ("TG", "fetchUp"), ("TE", "fetchDown"),
                 ("TR", "fetchRelated"))
GRUPO_DESCRITORES = R_DESCRITORES.texto
GRUPO_RELACIONADOS = R_RELACIONADOS.texto
SEM_CANDIDATO = ("nenhum candidato por casamento exato; a ausência é da consulta, que é pela "
                 "forma, e não do conceito; nenhum termo livre é sugerido")


def _relacoes_da_origem(d, fid, origem, termo, rede):
    """(pontes, conceito) do termo de origem: o rótulo preferido do conceito e as suas
    relações, colhidas dos instrumentos `Automático` da faceta na língua de origem. Sem
    casamento exato, a única ponte é o próprio termo, com tipo `termo`."""
    pontes, conceito = [], None
    for i in automaticos(d, fid, origem):
        _, achado = rede(i["endereco"], "search", termo)
        rotulo, cid, _ = tematres.item_exato(achado, termo)
        if cid is None:
            continue
        conceito = conceito or rotulo
        pontes.append(("rótulo preferido", rotulo or termo, i["sigla"]))
        for tipo, tarefa in TIPOS_RELACAO:
            _, p = rede(i["endereco"], tarefa, cid)
            valores = tematres.achata(p, {"term", "string", "value", "nombre", "label"})
            for valor in dict.fromkeys(v for v in valores
                                       if tematres.norm(v) != tematres.norm(rotulo or termo)):
                pontes.append((tipo, valor, i["sigla"]))
    if not pontes:
        pontes = [("termo", termo, None)]
    vistos, unicas = set(), []
    for p in pontes:
        k = (p[0], normaliza_termo(p[1]))
        if k not in vistos:
            vistos.add(k)
            unicas.append(p)
    return unicas, conceito


def _grupo(tipo, forma_):
    """Grupo sugerido pela relação que produziu o candidato (docstring do módulo)."""
    if forma_ == tematres.FORMA_NAO_PREFERIDO:
        return "USE/UP", GRUPO_RELACIONADOS
    if tipo in ("rótulo preferido", "termo"):
        return "rótulo preferido", GRUPO_DESCRITORES
    if tipo in ("USE/UP", "TR"):
        return tipo, GRUPO_RELACIONADOS
    return tipo, None


def _peso(cand):
    return {GRUPO_DESCRITORES: 2, GRUPO_RELACIONADOS: 1}.get(cand["grupo"], 0)


def candidatos(d, fid, alvo, pontes, rede):
    """Candidatos da língua-alvo: para cada ponte e cada instrumento `Automático` do
    idioma-alvo, o casamento exato do rótulo. Deduplicado por instrumento e conceito; o grupo
    mais forte prevalece."""
    por_chave = {}
    for i in automaticos(d, fid, alvo):
        for tipo, rotulo_ponte, sigla_ponte in pontes:
            _, achado = rede(i["endereco"], "search", rotulo_ponte)
            rotulo, cid, forma_ = tematres.item_exato(achado, rotulo_ponte)
            if rotulo is None:
                continue
            tipo_final, grupo = _grupo(tipo, forma_)
            cand = {"instrumento": i["sigla"], "rotulo": rotulo, "id": cid,
                    "forma": forma_, "tipo": tipo_final, "grupo": grupo,
                    "fonte": sigla_ponte, "ponte": rotulo_ponte}
            k = (i["sigla"], cid or normaliza_termo(rotulo))
            if k not in por_chave or _peso(cand) > _peso(por_chave[k]):
                por_chave[k] = cand
    return list(por_chave.values())


def _percorre(d, pedidos, rede):
    """Gera ("cab", texto) para cada termo de origem e ("cand", faceta, origem, termo, alvo,
    texto) para cada candidato (ou ausência de candidato) em cada idioma-alvo. `pedidos`:
    (faceta, origem, termo[, alvos]); sem alvos, todos os outros idiomas do quadro."""
    from .padronizacao import caixa_baixa                           # noqa: PLC0415
    for pedido in pedidos:
        fid, origem, termo = pedido[:3]
        restritos = pedido[3] if len(pedido) > 3 else None
        f = next((x for x in d["tabelas"] if x["id"] == fid), None)
        if f is None:
            continue                    # termo excluído ou faceta que não é do quadro
        alvos = [a for a in d["idiomas"] if a != origem and automaticos(d, fid, a)
                 and (restritos is None or a in restritos)]
        if not alvos:
            continue
        pontes, conceito = _relacoes_da_origem(d, fid, origem, termo, rede)
        cab = f"{termo!r} ({fid}, {origem})"
        if conceito:
            cab += f", conceito de origem {conceito!r}"
        yield ("cab", cab)
        for alvo in alvos:
            no_quadro = {normaliza_termo(x) for x in f["termos"][alvo]}
            cands = candidatos(d, fid, alvo, pontes, rede)
            if not cands:
                yield ("cand", fid, origem, termo, alvo, SEM_CANDIDATO, None)
                continue
            for c in cands:
                ident = f" [{c['id']}]" if c["id"] else " [sem identificador]"
                grupo = c["grupo"] or "nenhum (a linha é decisão do ReT)"
                ja = " — já consta do quadro" if normaliza_termo(c["rotulo"]) in no_quadro else ""
                baixa = caixa_baixa(c["rotulo"])
                forma = (f"; no quadro, em caixa baixa: {baixa!r}" if baixa != c["rotulo"]
                         else "")
                yield ("cand", fid, origem, termo, alvo,
                       f"[{c['instrumento']}] {c['rotulo']}{ident} — tipo: {c['tipo']}; grupo "
                       f"sugerido: {grupo}; ponte: {c['ponte']!r}"
                       + (f" em {c['fonte']}" if c["fonte"] else "") + forma + ja, c)


def coleta(d, pedidos, rede):
    """[(faceta, origem, termo, alvo, texto)] dos candidatos em outros idiomas (`_percorre`).
    Não grava. FonteExterna sobe sem nova tentativa."""
    return [x[1:6] for x in _percorre(d, pedidos, rede) if x[0] == "cand"]


def coleta_detalhada(d, pedidos, rede):
    """[(faceta, origem, termo, alvo, texto, candidato)] como `coleta`, com o candidato
    estruturado (`None` sem candidato), para a inclusão do `--gravar` de `termos validar`."""
    return [x[1:7] for x in _percorre(d, pedidos, rede) if x[0] == "cand"]


def propostas(d, consultados, rede, emite):
    """Emite, para cada (faceta, idioma, termo) consultado, os candidatos em cada outro
    idioma do quadro. Não grava. FonteExterna sobe sem nova tentativa."""
    for x in _percorre(d, consultados, rede):
        if x[0] == "cab":
            emite(x[1])
        else:
            emite(f"    {x[4]}: {x[5]}")
