"""Cobertura lexical em dry run (`termos ensaiar`): o que o título, as palavras-chave e o
resumo de cada semente entregam às facetas.

O ensaio só imprime: não grava arquivo. Para cada semente e faceta, imprime os termos da STR
da faceta, com as formas de plural que ela traz, encontrados, cada um marcado com o campo onde apareceu (T título, P
palavras-chave, R resumo), por frase inteira e sem distinguir acento nem caixa. Relata
quantas sementes satisfazem a composição da geral e a da restrição às complementares (a união
delas), cada uma declarada no protocolo, só pelo título e pelos três campos juntos, com as sementes que não a satisfazem, e
lista a faceta alinhada à semente (`alinhamento_facetas`) sem termo em campo nenhum, como
indício de lacuna de vocabulário. Campo que a cópia da coleção não traz é "campo ausente", e
não "sem termo".

Quando o protocolo declara termo em `[excluidos]`, o ensaio procura também os termos da STR
de exclusão e imprime os achados à parte (`excluídos: termo (marcas)`). As composições da
geral e da restrição aplicam a exclusão — termo excluído no título nega a conta só pelo
título, e em qualquer dos três campos nega a conta pelos três campos —, trazem ao lado de
cada contagem a mesma sem a exclusão e listam as sementes que a exclusão retira. A cobertura
lexical pelas facetas âncora não aplica a exclusão. Sem termo em `[excluidos]`, o relato não
muda.

Imprime também a **cobertura lexical das sementes pelas facetas âncora**, sempre sob a marca
"dry run": cada âncora sozinha e a conjunção de todas, com o número e a proporção de sementes
com ao menos um termo da STR de cada faceta exigida nos três campos e só no título, sobre
todas as sementes. A medida é indício calculado sobre as sementes lidas do Zotero, não a
recuperação das sementes de `indicadores medir --recuperacao`, calculada nas exportações das bases, e não
se compara ao limiar de recuperação das sementes.

É ensaio, não execução: as palavras-chave são as atribuídas pela OpenAlex, e não as do autor
nem as da base, e a base pode indexar outros campos. Quem mede é `indicadores medir --recuperacao`; quem
explica uma perda é `indicadores diagnosticar --recuperacao`. O ensaio não é declaração de faceta: o
alinhamento é juízo do pesquisador e não se copia do ensaio.
"""

from .dominio import comum as C
from .dominio.expressoes import (FACETA_EXCLUIDOS, PAPEL_COMPLEMENTARES, PAPEL_GERAL,
                                 exclusao_de)
from .markdown import normaliza
from .saida import Saida, detalhe, registra_resumo

# Campos do ensaio, na ordem do relato: (chave no dicionário da semente, marca, nome).
CAMPOS = (("titulo", "T", "título"), ("palavras_chave", "P", "palavras-chave"),
          ("resumo", "R", "resumo"))


def casa(texto, termos):
    """Termos presentes no texto, por frase inteira, sem distinguir acento ou caixa."""
    alvo = " " + normaliza(texto) + " "
    return [t for t in termos if " " + normaliza(t) + " " in alvo]


def _textos(e, campo):
    """Os textos de um campo da semente: as palavras-chave, uma a uma (o termo não casa
    através de duas); os demais, um texto. Lista vazia é campo ausente."""
    valor = e.get(campo)
    if isinstance(valor, list):
        return [x for x in valor if str(x).strip()]
    return [valor] if str(valor or "").strip() else []


def achados(e, termos):
    """{termo: [marcas dos campos onde apareceu]}, só dos termos encontrados."""
    saida = {}
    for campo, marca, _ in CAMPOS:
        for texto in _textos(e, campo):
            for t in casa(texto, termos):
                if marca not in saida.setdefault(t, []):
                    saida[t].append(marca)
    return saida


def ausentes(e):
    """Nomes dos campos que a cópia não traz para a semente."""
    return [nome for campo, _, nome in CAMPOS if not _textos(e, campo)]


def alinhadas(e):
    """Facetas alinhadas à semente."""
    return list(e.get("alinhamento_facetas") or {})


def ensaio(d):
    """[(semente, {faceta: {termo: [marcas]}})], na ordem das sementes. Com termo em
    `[excluidos]`, os achados incluem a faceta de exclusão, que o relato apresenta à parte."""
    por_faceta = {fid: v["termos"] for fid, v in d["strings"].items()
                  if fid != FACETA_EXCLUIDOS}
    termos_excluidos = (d["strings"].get(FACETA_EXCLUIDOS) or {}).get("termos") or []
    if exclusao_de(d) and termos_excluidos:
        por_faceta[FACETA_EXCLUIDOS] = termos_excluidos
    return [(e, {f: achados(e, ts) for f, ts in por_faceta.items()}) for e in d["sementes"]]


def _termo_excluido(pf, so_titulo):
    """A semente traz termo excluído no campo pertinente à conta: título, na conta só pelo
    título; qualquer dos três campos, na conta pelos três campos."""
    achados_excluidos = pf.get(FACETA_EXCLUIDOS, {})
    return any(("T" in m) if so_titulo else bool(m) for m in achados_excluidos.values())


def satisfaz(pf, grupos, so_titulo, exclusao=False):
    """A semente satisfaz a composição: cada grupo tem faceta com termo (no título, ou em
    qualquer dos três campos). Com `exclusao`, termo excluído no título (na conta só pelo
    título) ou em qualquer campo (pelos três campos) nega a pertinência."""
    if exclusao and _termo_excluido(pf, so_titulo):
        return False
    def tem(f):
        return any(("T" in m) if so_titulo else bool(m) for m in pf.get(f, {}).values())
    return all(any(tem(f) for f in g) for g in grupos)


def composicoes_ancora(d):
    """[(rótulo, grupos, facetas)] das composições âncora, na ordem do protocolo: cada
    faceta âncora sozinha e a conjunção de todas. Com uma só âncora, a conjunção coincide
    com ela e não se repete."""
    ancoras = list(d.get("ancoras") or [])
    comps = [(a, [[a]], [a]) for a in ancoras]
    if len(ancoras) > 1:
        comps.append((" AND ".join(ancoras), [[a] for a in ancoras], ancoras))
    return comps


def _falha_com_marca(e, facetas):
    """A semente que falha, com a marca das facetas relevantes em `alinhamento_facetas`."""
    alinhada = [f for f in facetas if f in alinhadas(e)]
    return f"{e['id']} (alinhada: {', '.join(alinhada)})" if alinhada else e["id"]


MARCA_DRY_RUN = "cobertura lexical (dry run)"


def _grupos(d, nome):
    """Grupos de facetas da composição de `nome`, lidos do protocolo."""
    faceta_de = {v["id"]: fid for fid, v in d["strings"].items()
                 if fid != FACETA_EXCLUIDOS}
    return [[faceta_de[x] for x in g] for g in d["expressoes"][nome]]


def _sem_termo(pf, grupos):
    """Facetas da composição que a semente não traz em campo algum, na ordem."""
    sem = []
    for grupo in grupos:
        for f in grupo:
            if not pf.get(f) and f not in sem:
                sem.append(f)
    return sem


def satisfaz_alguma(pf, composicoes, so_titulo, exclusao=False):
    """A semente satisfaz a união: alguma das composições, com a exclusão quando pedida."""
    return any(satisfaz(pf, grupos, so_titulo, exclusao) for grupos in composicoes)


def _falha_da_uniao(e, pf, comps):
    """A semente que não satisfaz: as facetas sem termo na composição (a primeira, se houver
    várias)."""
    sem = _sem_termo(pf, comps[0])
    return f"{e['id']} (sem termo: {', '.join(sem)})" if sem else e["id"]


def composicao(d, ens, nomes):
    """(linhas, ids satisfeitos) da composição de `nomes`, lida do protocolo. Um nome só é a
    expressão; vários são a união (a restrição às complementares). Com termo em
    `[excluidos]`, a exclusão é aplicada às contas e o relato traz ao lado a conta sem ela."""
    nomes = [nomes] if isinstance(nomes, str) else list(nomes)
    comps = [_grupos(d, x) for x in nomes]
    rotulo = nomes[0] if len(nomes) == 1 else "a restrição às complementares (" + ", ".join(nomes) + ")"
    n = len(ens)
    tem_exclusao = bool(exclusao_de(d))
    tres_sem = [e for e, pf in ens if satisfaz_alguma(pf, comps, False)]
    titulo_sem = [e for e, pf in ens if satisfaz_alguma(pf, comps, True)]
    tres = [e for e, pf in ens if satisfaz_alguma(pf, comps, False, tem_exclusao)]
    titulo = [e for e, pf in ens if satisfaz_alguma(pf, comps, True, tem_exclusao)]
    sem_titulo = f" ({len(titulo_sem)} sem a exclusão)" if tem_exclusao else ""
    sem_tres = f" ({len(tres_sem)} sem a exclusão)" if tem_exclusao else ""
    L = [f"Composição de {rotulo}: {len(titulo)} de {n} sementes a satisfazem só pelo título"
         f"{sem_titulo}; {len(tres)} de {n}, pelos três campos juntos{sem_tres}."]
    falham = [e for e, pf in ens if not satisfaz_alguma(pf, comps, False, tem_exclusao)]
    if falham:
        L.append("  não a satisfazem: " + "; ".join(
            _falha_da_uniao(e, pf, comps) for e, pf in ens if e in falham))
    if tem_exclusao:
        retiradas = [(e, pf) for e, pf in ens
                     if (satisfaz_alguma(pf, comps, False)
                         and not satisfaz_alguma(pf, comps, False, True))
                     or (satisfaz_alguma(pf, comps, True)
                         and not satisfaz_alguma(pf, comps, True, True))]
        if retiradas:
            L.append(f"Sementes que a exclusão retira (composição de {rotulo}):")
            for e, pf in retiradas:
                achados_excluidos = ", ".join(
                    f"{t} ({','.join(m)})"
                    for t, m in pf.get(FACETA_EXCLUIDOS, {}).items())
                L.append(f"  {e['id']} — {achados_excluidos}")
    return L, {e["id"] for e in tres}


def cobertura(d, ens):
    """Linhas da cobertura lexical (dry run) das sementes pelas facetas âncora."""
    n = len(ens)
    L = [f"{MARCA_DRY_RUN} — sementes pelas facetas âncora (termo da STR no título, nas "
         "palavras-chave ou no resumo; é indício calculado sobre as sementes, não a "
         "recuperação das sementes de `indicadores medir --recuperacao`, e não se compara ao limiar de "
         "recuperação das sementes):"]
    for rotulo, grupos, facetas in composicoes_ancora(d):
        tres = [e for e, pf in ens if satisfaz(pf, grupos, False)]
        titulo = [e for e, pf in ens if satisfaz(pf, grupos, True)]
        p_tres = len(tres) / n if n else 0.0
        p_titulo = len(titulo) / n if n else 0.0
        L.append(f"  {rotulo} — {len(tres)} de {n} sementes ({p_tres:.1%}) pelos três "
                 f"campos; {len(titulo)} de {n} ({p_titulo:.1%}) só pelo título "
                 f"(dry run).")
        falham = [e for e, pf in ens if not satisfaz(pf, grupos, False)]
        if falham:
            L.append("    falham (dry run): "
                     + "; ".join(_falha_com_marca(e, facetas) for e in falham))
    sem_resumo = sum(1 for e, _ in ens if "resumo" in ausentes(e))
    sem_palavras = sum(1 for e, _ in ens if "palavras-chave" in ausentes(e))
    L.append(f"  Campo ausente na cópia (dry run): resumo em {sem_resumo} de {n}; "
             f"palavras-chave em {sem_palavras} de {n} — a falta de termo nesses campos não é "
             f"resultado.")
    return L


def relata(d):
    """Linhas do ensaio seco."""
    ids_facetas = [f["id"] for f in d["facetas"]]
    ens = ensaio(d)
    L = ["Ensaio seco — termos de cada faceta, com o campo onde apareceram (T título, "
         "P palavras-chave, R resumo):"]
    for e, pf in ens:
        falta = ausentes(e)
        marca = f"  [{', '.join(f'{x} ausente' for x in falta)}]" if falta else ""
        L.append(f"  {e['id']:>4} {e['chave']}{marca}")
        for f in ids_facetas:
            termos = pf.get(f, {})
            texto = ", ".join(f"{t} ({','.join(m)})" for t, m in termos.items()) or "—"
            L.append(f"         {f}: {texto}")
        achados_excluidos = pf.get(FACETA_EXCLUIDOS, {})
        if achados_excluidos:
            L.append("         excluídos: " + ", ".join(
                f"{t} ({','.join(m)})" for t, m in achados_excluidos.items()))
        lacuna = [f for f in alinhadas(e) if not pf.get(f)]
        if lacuna and falta:
            L.append(f"         alinhada sem termo nos campos presentes ({', '.join(falta)} "
                     f"ausente: não é indício de lacuna): {', '.join(lacuna)}")
        elif lacuna:
            L.append(f"         alinhada sem termo em campo nenhum (indício de lacuna de "
                     f"vocabulário): {', '.join(lacuna)}")
    L.append("")
    L_exec, satisfeitas_geral = composicao(d, ens, d[PAPEL_GERAL])
    L += L_exec
    complementares = list(d.get(PAPEL_COMPLEMENTARES) or [])
    if complementares:
        L_rest, satisfeitas_rest = composicao(d, ens, complementares)
        L += L_rest
        grupos_geral = _grupos(d, d[PAPEL_GERAL])
        perdidas = [(e, pf) for e, pf in ens
                    if e["id"] in satisfeitas_geral and e["id"] not in satisfeitas_rest]
        if perdidas:
            L.append(f"Sementes que a {C.PERDA_DA_RESTRICAO} perderia (a geral as alcança, "
                     "nenhuma complementar):")
            ancoras = set(d.get("ancoras") or [])
            for e, pf in perdidas:
                sem = [f for f in _sem_termo(pf, grupos_geral) if f not in ancoras]
                L.append(f"  {e['id']} — facetas não âncora sem termo: "
                         f"{', '.join(sem) if sem else '—'}")
    L += [""] + cobertura(d, ens)
    ressalva = ("É ensaio, não execução: as palavras-chave vêm da OpenAlex (atribuídas por ela), e "
                "não do autor nem da base, e a base pode indexar outros campos. A composição "
                "ignora a proximidade e os campos que cada base indexa.")
    if exclusao_de(d):
        ressalva += (" As composições da geral e da restrição aplicam a exclusão declarada em "
                     "`[excluidos]`: termo excluído no título nega a conta só pelo título; em "
                     "qualquer dos três campos, nega a conta pelos três campos. A cobertura "
                     "lexical pelas facetas âncora não aplica a exclusão.")
    ressalva += (" A cobertura lexical (dry run) é calculada sobre as sementes do Zotero; não é "
                 "a recuperação das sementes de `indicadores medir --recuperacao`, calculada nas "
                 "exportações das bases, e não se compara ao limiar de recuperação das sementes.")
    L.append(ressalva)
    return L


def cmd_ensaiar(ctx, a=None):
    from .busca.copias import relata_status                    # noqa: PLC0415
    d = ctx.protocolo()
    copia = d.get("zotero")
    if copia:
        from .integracoes.zotero.copia import origem_das_sementes                # noqa: PLC0415
        detalhe(f"Sementes: {origem_das_sementes(copia)}.")
    registra_resumo(f"medido: ensaio seco de {len(d['sementes'])} semente(s) por faceta "
                    f"e cobertura lexical; nada foi gravado")
    print("\n".join(relata(d)))
    relata_status(ctx)
    return Saida.OK
