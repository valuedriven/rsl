"""Escolha do termo por base: a forma radical derivada, os subconjuntos e a redução.

Os termos de cada base moram na tabela do termo, no arquivo de termos (`reducao` e
`subconjuntos`, por base); a pasta da base só declara a estrutura (`[[radical]]` e
`[[subconjuntos]]`: id, faceta, campo, rótulo). `completa` devolve a fonte com as listas
montadas dali, e o resto da leitura (composição, derivado, procedimento, cobertura) as lê onde
sempre leu: `radical[i]["termos"]`, `subconjuntos[i]["termos"]` e `reducao`.

A forma radical de uma faceta é derivada: os termos da STR da faceta, nos idiomas que a base
declara para ela, que nenhum outro termo da STR alcança pelas classes de derivação declaradas
(`morfologia`: mesma forma de número; `radical`: o termo contido noutro), menos os reduzidos.
"""

from . import esquema as A
from ..dominio import termos as TE
from ..geracao import idiomas_do_termo
from ..markdown import normaliza_termo


def _alcanca(classes, raiz, termo):
    """O termo `raiz` alcança `termo` pelas classes de derivação declaradas."""
    from ..cobertura import _mesmo_termo, _radical_alcanca                # noqa: PLC0415
    return ((A.DERIVACAO_RADICAL in classes and _radical_alcanca(termo, raiz))
            or (A.DERIVACAO_MORFOLOGIA in classes and _mesmo_termo(termo, raiz)))


def _literais(d, dado, fid):
    """Termos da STR da faceta, na ordem da STR, nos idiomas que a base declara para ela."""
    idiomas = dado["cobertura"]["idiomas"].get(fid, [])
    idioma_de = idiomas_do_termo(d, fid)
    return [t for t in d["strings"][fid]["literais"]
            if any(i in idiomas for i in idioma_de.get(t, []))]


def forma_radical(d, dado, fid, reduzidos):
    """Termos da forma radical da faceta: os da STR que nenhum outro alcança, menos os
    reduzidos. Quando dois se alcançam entre si, fica o primeiro da STR."""
    classes = set(dado["cobertura"].get("derivacoes") or [])
    vistos = [t for t in _literais(d, dado, fid) if normaliza_termo(t) not in reduzidos]
    saida = []
    for n, x in enumerate(vistos):
        coberto = False
        for m, r in enumerate(vistos):
            if m == n or normaliza_termo(r) == normaliza_termo(x) or not _alcanca(classes, r, x):
                continue
            # Alcance mútuo (mesmo termo em duas grafias): o primeiro da STR fica.
            if _alcanca(classes, x, r) and n < m:
                continue
            coberto = True
            break
        if not coberto:
            saida.append(x)
    return saida


def completa(ctx, d, sigla, dado, doc):
    """Monta, em `dado`, os `termos` de cada `[[radical]]` e `[[subconjuntos]]` e a lista
    `reducao` da base, a partir do arquivo de termos. A escolha por base já foi conferida
    (`_valida_escolha_por_base`)."""
    termos, _ = TE.le_termos_texto(ctx.texto_termos, doc)
    idiomas = dado["cobertura"]["idiomas"]
    dado["reducao"] = [{"faceta": t["faceta"], "termo": t["termo"], "motivo": t["reducao"][sigla]}
                       for t in termos if sigla in t.get("reducao", {})]
    reduzidos = {}
    for r in dado["reducao"]:
        reduzidos.setdefault(r["faceta"], set()).add(normaliza_termo(r["termo"]))
    # Cópias das tabelas: `dado` pode partilhar as dela com o texto lido da pasta da base.
    if "subconjuntos" in dado:
        dado["subconjuntos"] = [
            {**s, "termos": [t["termo"] for t in termos
                             if t["faceta"] == s["faceta"]
                             and t["idioma"] in idiomas.get(s["faceta"], [])
                             and s["id"] in t.get("subconjuntos", {}).get(sigla, [])]}
            for s in dado["subconjuntos"]]
    if "radical" in dado:
        dado["radical"] = [
            {**r, "termos": forma_radical(d, dado, r["faceta"],
                                          reduzidos.get(r["faceta"], set()))}
            for r in dado["radical"]]
    return dado
