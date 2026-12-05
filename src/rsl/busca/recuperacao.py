"""Recuperação das sementes, sobre as consultas registradas."""

from .. import doi as _doi
from ..markdown import normaliza
from ..saida import Saida
from . import Busca
from .copias import relata_status
from .registro import coleta, consultas_do_corpus, exige_registros, identifica


def chave_titulo(t):
    """Título normalizado para casamento: sem acento, caixa ou pontuação."""
    return normaliza(t)


def casa_titulo(idx, chave):
    """Casamento exato e candidatos por prefixo. Prefixo é indício, não recuperação."""
    if not chave:
        return [], []
    exatas = idx.get(chave)
    if exatas:
        return exatas, []
    prefixo = [r for k, v in idx.items() if k.startswith(chave[:60]) for r in v]
    return [], prefixo


def avalia_recuperacao(sementes, recuperadas, limiar):
    """Contagem e decisão sobre o conjunto. `recuperadas` é o conjunto de IDs recuperados.

    Um numerador e um denominador: a proporção e a comparação com o limiar, que é a que
    decide a passagem. Não se exibe intervalo (decisão do pesquisador, 2026-12-02).
    """
    ids = [e["id"] for e in sementes if e["id"] in recuperadas]
    total = len(sementes)
    proporcao = len(ids) / total if total else 0.0
    return {"total": total, "recuperadas": len(ids), "ids": ids, "proporcao": proporcao,
            "aprovada": total > 0 and proporcao >= limiar, "limiar": limiar}


def registros_unicos(b):
    """Registros únicos do corpus: só as execuções da executada, com o relato das lidas."""
    return [r for r in exige_registros(identifica(coleta(b, consultas_do_corpus(b))))
            if not r["duplicata_de"]]


def casa_sementes(sementes, regs):
    """[(semente, casamentos exatos, candidatos por prefixo)], na ordem das sementes."""
    idx = {}
    for r in regs:
        idx.setdefault(chave_titulo(r.get("titulo")), []).append(r)
    return [(e, *casa_titulo(idx, chave_titulo(e["titulo"]))) for e in sementes]


VIA_TITULO, VIA_DOI, VIA_AMBOS = "título", "DOI", "título e DOI"


def recupera_sementes(sementes, regs):
    """[(semente, via, registros, prefixo)], na ordem das sementes.

    A semente é recuperada por casamento exato de título ou pelo DOI (caixa baixa, sem
    prefixo de URL) de um registro da exportação; `via` diz por qual dos dois, ou pelos
    dois, e é "" quando não foi recuperada. `prefixo` só traz candidatos quando a semente
    não foi recuperada: o casamento por prefixo confirmado pelo DOI conta pelo DOI, e o sem
    DOI continua sendo só indício.
    """
    por_doi = {}
    for r in regs:
        chave = _doi.normaliza(r.get("doi"))
        if chave:
            por_doi.setdefault(chave, []).append(r)
    saida = []
    for e, exatas, prefixo in casa_sementes(sementes, regs):
        pelo_doi = por_doi.get(_doi.normaliza(e.get("doi")), []) if e.get("doi") else []
        via = (VIA_AMBOS if exatas and pelo_doi else VIA_TITULO if exatas
               else VIA_DOI if pelo_doi else "")
        registros = exatas + [r for r in pelo_doi if r not in exatas]
        saida.append((e, via, registros, [] if via else prefixo))
    return saida


def recuperacao(b):
    """Mede recall: quantos dos estudos-semente aparecem na exportação. NÃO aplica o
    recorte temporal — o conjunto-semente valida o desenho da busca, não os critérios de
    elegibilidade.

    Relata uma única recuperação das sementes, sobre o conjunto, e a compara ao limiar: é a
    que decide a passagem. A semente conta como recuperada por
    casamento exato de título ou pelo DOI, e o relato diz por qual. A indexação declarada de
    cada semente é o campo `bases` do arquivo de sementes: ausência por falta de indexação
    não é falha da string, e `recuperacao diagnosticar` separa as causas de cada perda.

    A recuperação das sementes abaixo do limiar é relatada, sem reprovar; o conjunto vazio já
    reprova na leitura do arquivo de sementes.
    """
    sementes = b.d["sementes"]
    regs = registros_unicos(b)

    z = b.d["zotero"]
    print(f"\nRECUPERAÇÃO DAS SEMENTES — {len(sementes)} estudos, "
          f"{len(regs)} registros únicos (cópia da coleção do Zotero: versão {z['versao']}, "
          f"lida em {z['lida_em']})\n")
    recuperadas, indicios = set(), set()
    for e, via, registros, prefixo in recupera_sementes(sementes, regs):
        if via:
            recuperadas.add(e["id"])
            bases = ", ".join(sorted({r.get("base", "?") for r in registros}))
            print(f"  [OK ] {e['id']:>4}. {e['ano']} "
                  f"{e['titulo'][:48]:<50} {bases} — pelo {via}")
        elif prefixo:
            indicios.add(e["id"])
            bases = ", ".join(sorted({r.get("base", "?") for r in prefixo}))
            print(f"  [? ] {e['id']:>4}. {e['ano']} "
                  f"{e['titulo'][:48]:<50} {bases} — prefixo sem DOI; conferir à mão")
        else:
            print(f"  [   ] {e['id']:>4}. {e['ano']} "
                  f"{e['titulo'][:48]:<50} esperado em: {', '.join(e['bases'])}")

    av = avalia_recuperacao(sementes, recuperadas, b.d["limiar"])
    print(f"\n  RECUPERAÇÃO DAS SEMENTES — {av['recuperadas']}/{av['total']} sementes "
          f"recuperadas = {av['proporcao']:.1%}")
    print(f"    limiar do protocolo: {av['limiar']:.0%} — "
          f"{'APROVADA' if av['aprovada'] else 'REPROVADA'}; esta é a recuperação das "
          f"sementes que decide a passagem")
    if indicios:
        print(f"\n  INDÍCIO POR PREFIXO — {len(indicios)} semente(s) NÃO contabilizada(s): "
              f"{', '.join(sorted(indicios))}")
        print("    prefixo de título sem o DOI da semente não é acerto: conferir à mão.")
    print("\n  ATENÇÃO: a razão acima é sobre as sementes informadas. A indexação declarada de")
    print("  cada semente é o campo `bases` do arquivo de sementes; semente ausente por não ser")
    print("  indexada não conta contra a string. Cada ausência acima exige diagnóstico")
    print("  (`recuperacao diagnosticar <base>`): qual termo a teria alcançado?")
    return Saida.OK


def cmd_recuperacao(ctx, a=None):
    b = Busca(ctx, conferir=True, force=getattr(a, "force", False) if a else False)
    codigo = recuperacao(b)
    relata_status(ctx)
    return codigo
