"""Recuperação das sementes, sobre as consultas registradas."""

from ..dominio import comum as C
from ..dominio.expressoes import ID_STR_EXCLUIDOS, exclusao_de
from ..dominio.termos import FACETA_EXCLUIDOS
from ..dados import CMD_IMPORTAR
from ..erros import DadosInvalidos
from ..markdown import normaliza
from ..saida import Saida, detalhe, registra_resumo
from ..adaptadores import SEPARADOR_VALORES, arquivo as nome_do_arquivo
from . import Busca
from .copias import relata_status, resumo_status
from .registro import (EXPURGADA, MOTIVO_DIRETA, Leitura, exige_ativa,
                       exige_registros, relata_defasagens, une_defasagens,
                       versao_ativa)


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


def _linha_execucao(c, motivo=""):
    return (f"  {c['execucao']}  {c['base']} {c['expressao']}  {c.get('data_hora') or '?'}"
            + (f" — {motivo}" if motivo else ""))


def consultas_da_recuperacao(b):
    """A `Leitura` da geral: as execuções lidas, com o relato das lidas e das deixadas de fora.

    Por base, só a execução mais recente da geral entra (as partes com a maior data e hora); a
    anterior ainda ativa fica de fora com o motivo. As execuções diretas das complementares
    ficam de fora como no corpus. As defasagens — a STR, o procedimento e a execução fora do
    vigente, além da exportação ausente no cache — são relatadas uma vez, e a leitura prossegue
    com o que há. DADOS só quando nenhuma execução da geral está registrada."""
    leituras = [b.registro.leitura(base["sigla"], b.geral) for base in b.d["bases"]]
    geral = Leitura(b, [c for leitura in leituras for c in leitura.execucoes],
                    [par for leitura in leituras for par in leitura.fora],
                    une_defasagens(leituras))
    detalhe(f"Execuções lidas (geral, {b.geral}; decide a passagem):")
    for c in geral.execucoes:
        detalhe(_linha_execucao(c))
    if not geral.execucoes:
        detalhe("  nenhuma registrada")
    if geral.fora:
        detalhe("  deixadas de fora:")
        for c, motivo in geral.fora:
            detalhe("  " + _linha_execucao(c, motivo))
    todas = [c for c in b.registro.consultas() if c.get("estado") != EXPURGADA]
    ativas, _, _, sem_ativa = versao_ativa(todas)
    exige_ativa(sem_ativa)
    diretas = [c for c in ativas if c.get("expressao") != b.geral]
    if diretas:
        detalhe("Execuções registradas deixadas de fora da recuperação:")
        for c in diretas:
            detalhe(_linha_execucao(c, MOTIVO_DIRETA))
    relata_defasagens(une_defasagens([geral]))
    if not geral.execucoes:
        raise DadosInvalidos(
            f"nenhuma execução de {b.geral} (a geral) registrada em "
            f"`{nome_do_arquivo('execucoes')}` das pastas das bases: a recuperação que decide "
            f"a passagem é a da geral.\n"
            f"  {CMD_IMPORTAR} --base <base> --expressao {b.geral} --arquivo <arquivo> "
            f"--retorno <n> --data-hora <data-hora>")
    return geral


def _unicos(leitura):
    return [r for r in leitura.identificados(relatar=False) if not r["duplicata_de"]]


def registros_unicos(b):
    """Registros únicos da geral (a execução mais recente de cada base), com o relato das
    lidas; DADOS se nenhum registro foi lido."""
    return exige_registros(_unicos(consultas_da_recuperacao(b)))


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
        chave = C.normaliza(r.get("doi"))
        if chave:
            por_doi.setdefault(chave, []).append(r)
    saida = []
    for e, exatas, prefixo in casa_sementes(sementes, regs):
        pelo_doi = por_doi.get(C.normaliza(e.get("doi")), []) if e.get("doi") else []
        via = (VIA_AMBOS if exatas and pelo_doi else VIA_TITULO if exatas
               else VIA_DOI if pelo_doi else "")
        registros = exatas + [r for r in pelo_doi if r not in exatas]
        saida.append((e, via, registros, [] if via else prefixo))
    return saida


def recuperacao(b):
    """Mede recall: quantos dos estudos-semente aparecem na exportação. NÃO aplica o
    recorte temporal — o conjunto-semente valida o desenho da busca, não os critérios de
    elegibilidade.

    Relata a recuperação das sementes na geral, sobre o conjunto, e a compara ao limiar:
    é a que decide a passagem. Não há recuperação de outra expressão. Em cada base, só a
    execução mais recente da geral é lida. A semente conta como recuperada por casamento exato de título ou pelo DOI, e o
    relato diz por qual. A indexação declarada de cada semente é o campo `bases` do arquivo
    de sementes: ausência por falta de indexação não é falha da string, e `recuperacao
    diagnosticar` separa as causas de cada perda.

    Com a STR de exclusão, a semente não recuperada cujo título, resumo ou palavras-chave
    casam termo dela é apontada como indício de perda pela exclusão, com o termo casado,
    sem mudar a contagem.

    A recuperação das sementes abaixo do limiar é relatada, sem reprovar; o conjunto vazio já
    reprova na leitura do arquivo de sementes.
    """
    sementes = b.d["sementes"]
    detalhe(f"\nLeitura da geral ({b.geral}):")
    regs = exige_registros(_unicos(consultas_da_recuperacao(b)))

    z = b.d["zotero"]
    from ..integracoes.zotero.copia import origem_das_sementes                          # noqa: PLC0415
    print(f"\nRECUPERAÇÃO DAS SEMENTES — {len(sementes)} estudos, "
          f"{len(regs)} registros únicos na geral (sementes: "
          f"{origem_das_sementes(z)})\n")
    exclusao = exclusao_de(b.d)
    vocabulos = {}

    def _casa_exclusao(e):
        """Termos da STRX que casam o título, o resumo ou as palavras-chave da semente."""
        from .derivacao import carrega_facetas, segmentos_do                # noqa: PLC0415
        kw = e.get("palavras_chave")
        if isinstance(kw, (list, tuple)):
            kw = SEPARADOR_VALORES.join(str(x) for x in kw)
        trechos = segmentos_do({"titulo": e.get("titulo") or "",
                                "resumo": e.get("resumo") or "",
                                "palavras_chave": kw or ""})
        casados = []
        for sigla in e.get("bases") or []:
            if sigla not in vocabulos:
                vocabulos[sigla] = carrega_facetas(b, [sigla])[sigla]
            grupo = vocabulos[sigla].get(FACETA_EXCLUIDOS)
            if not grupo:
                continue
            for t, p in zip(grupo["termos"], grupo["padroes"]):
                if t not in casados and any(p.search(tr) for tr in trechos):
                    casados.append(t)
        return casados

    recuperadas, indicios = set(), set()
    indicios_exclusao = {}
    for e, via, registros, prefixo in recupera_sementes(sementes, regs):
        if via:
            recuperadas.add(e["id"])
            bases = ", ".join(sorted({r.get("base", "?") for r in registros}))
            detalhe(f"  [OK ] {e['id']:>4}. {e['ano']} "
                    f"{e['titulo'][:48]:<50} {bases} — pelo {via}")
        elif prefixo:
            indicios.add(e["id"])
            bases = ", ".join(sorted({r.get("base", "?") for r in prefixo}))
            detalhe(f"  [? ] {e['id']:>4}. {e['ano']} "
                    f"{e['titulo'][:48]:<50} {bases} — prefixo sem DOI; conferir à mão"
                    f"")
        else:
            detalhe(f"  [   ] {e['id']:>4}. {e['ano']} "
                    f"{e['titulo'][:48]:<50} esperado em: {', '.join(e['bases'])}")
        if not via and exclusao:
            casados = _casa_exclusao(e)
            if casados:
                indicios_exclusao[e["id"]] = casados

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
    if indicios_exclusao:
        print(f"\n  INDÍCIO DE PERDA PELA EXCLUSÃO — {len(indicios_exclusao)} semente(s) "
              f"NÃO contabilizada(s):")
        for sid in sorted(indicios_exclusao):
            termos = ", ".join(f"{t!r}" for t in indicios_exclusao[sid])
            print(f"    {sid}: título, resumo ou palavras-chave casam {termos} da "
                  f"{ID_STR_EXCLUIDOS}; rever `[excluidos]` sem alterá-lo")
    print("\n  ATENÇÃO: a razão acima é sobre as sementes informadas. A indexação "
          "declarada de cada semente é o campo `bases` do arquivo de sementes; semente "
          "ausente por não ser indexada não conta contra a string. Cada ausência acima "
          "exige diagnóstico (`indicadores diagnosticar --recuperacao <base>`): qual "
          "termo a teria alcançado?")
    registra_resumo(f"medido: recuperação das sementes; {av['recuperadas']}/{av['total']} "
                    f"({av['proporcao']:.1%}) "
                    f"{'APROVADA' if av['aprovada'] else 'REPROVADA'} contra o limiar de "
                    f"{av['limiar']:.0%}; {len(regs)} registro(s) único(s) da geral")
    return Saida.OK


def cmd_recuperacao(ctx, a=None):
    b = Busca(ctx, force=getattr(a, "rebaixar", False) if a else False)
    codigo = recuperacao(b)
    relata_status(ctx)
    status = resumo_status(ctx)
    if status:
        registra_resumo(status)
    return codigo
