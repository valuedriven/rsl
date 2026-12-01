"""Fase de outros idiomas: candidatos, nos demais idiomas do quadro, para os termos
consultados na execução com `--gravar`.

Para cada termo consultado nesta execução com recomendação, e para cada outro idioma do
quadro em que a faceta tem instrumento `Automático`, consulta-se o instrumento de origem para
conhecer as relações do termo e procura-se, no instrumento do idioma-alvo, a forma de cada
relação. O tipo da relação importa: USE/UP é outro rótulo do mesmo conceito e TR é conceito
vizinho, e ambos sugerem "Termos sinônimos ou relacionados"; TG/TE são vizinhos hierárquicos
e não sugerem linha; o rótulo preferido sugere "Descritores correspondentes". Sem relação nem
casamento, não há grupo sugerido: "Termo livre" é decisão do ReT.

Os candidatos são impressos e nunca gravados, nem no registro nem no protocolo: ainda não são
termos do quadro. A inclusão é ato do pesquisador.
"""

from .. import gramatica as G
from ..markdown import normaliza
from . import tematres
from .planejamento import automaticos

TIPOS_RELACAO = (("USE/UP", "fetchAlt"), ("TG", "fetchUp"), ("TE", "fetchDown"),
                 ("TR", "fetchRelated"))
GRUPO_DESCRITORES = G.R_DESCRITORES.texto
GRUPO_RELACIONADOS = G.R_RELACIONADOS.texto
SEM_CANDIDATO = ("nenhum candidato por casamento exato; a ausência é da consulta, que é pela "
                 "forma, e não do conceito; nenhum termo livre é sugerido")


def _relacoes_da_origem(d, fid, origem, termo, chamar):
    """(pontes, conceito) do termo de origem: o rótulo preferido do conceito e as suas
    relações, colhidas dos instrumentos `Automático` da faceta na língua de origem. Sem
    casamento exato, a única ponte é o próprio termo, com tipo `termo`."""
    pontes, conceito = [], None
    for i in automaticos(d, fid, origem):
        _, achado = chamar(i["endereco"], "search", termo)
        rotulo, cid, _ = tematres.item_exato(achado, termo)
        if cid is None:
            continue
        conceito = conceito or rotulo
        pontes.append(("rótulo preferido", rotulo or termo, i["sigla"]))
        for tipo, tarefa in TIPOS_RELACAO:
            _, p = chamar(i["endereco"], tarefa, cid)
            valores = tematres.achata(p, {"term", "string", "value", "nombre", "label"})
            for valor in dict.fromkeys(v for v in valores
                                       if tematres.norm(v) != tematres.norm(rotulo or termo)):
                pontes.append((tipo, valor, i["sigla"]))
    if not pontes:
        pontes = [("termo", termo, None)]
    vistos, unicas = set(), []
    for p in pontes:
        k = (p[0], normaliza(p[1]))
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


def candidatos(d, fid, alvo, pontes, chamar):
    """Candidatos da língua-alvo: para cada ponte e cada instrumento `Automático` do
    idioma-alvo, o casamento exato do rótulo. Deduplicado por instrumento e conceito; o grupo
    mais forte prevalece."""
    por_chave = {}
    for i in automaticos(d, fid, alvo):
        for tipo, rotulo_ponte, sigla_ponte in pontes:
            _, achado = chamar(i["endereco"], "search", rotulo_ponte)
            rotulo, cid, forma_ = tematres.item_exato(achado, rotulo_ponte)
            if rotulo is None:
                continue
            tipo_final, grupo = _grupo(tipo, forma_)
            cand = {"instrumento": i["sigla"], "rotulo": rotulo, "id": cid,
                    "forma": forma_, "tipo": tipo_final, "grupo": grupo,
                    "fonte": sigla_ponte, "ponte": rotulo_ponte}
            k = (i["sigla"], cid or normaliza(rotulo))
            if k not in por_chave or _peso(cand) > _peso(por_chave[k]):
                por_chave[k] = cand
    return list(por_chave.values())


def propostas(d, consultados, chamar, emite):
    """Emite, para cada (faceta, idioma, termo) consultado com recomendação, os candidatos
    em cada outro idioma do quadro. Não grava. FonteExterna sobe sem nova tentativa."""
    for fid, origem, termo in consultados:
        f = next(x for x in d["tabelas"] if x["id"] == fid)
        alvos = [a for a in d["idiomas"] if a != origem and automaticos(d, fid, a)]
        if not alvos:
            continue
        pontes, conceito = _relacoes_da_origem(d, fid, origem, termo, chamar)
        cab = f"{termo!r} ({fid}, {origem})"
        if conceito:
            cab += f", conceito de origem {conceito!r}"
        emite(cab)
        for alvo in alvos:
            no_quadro = {normaliza(x) for x in f["termos"][alvo]}
            cands = candidatos(d, fid, alvo, pontes, chamar)
            if not cands:
                emite(f"    {alvo}: {SEM_CANDIDATO}")
                continue
            for c in cands:
                ident = f" [{c['id']}]" if c["id"] else " [sem identificador]"
                grupo = c["grupo"] or "nenhum (a linha é decisão do ReT)"
                ja = " — já consta do quadro" if normaliza(c["rotulo"]) in no_quadro else ""
                emite(f"    {alvo}: [{c['instrumento']}] {c['rotulo']}{ident} — tipo: "
                      f"{c['tipo']}; grupo sugerido: {grupo}; ponte: {c['ponte']!r}"
                      + (f" em {c['fonte']}" if c["fonte"] else "") + ja)
