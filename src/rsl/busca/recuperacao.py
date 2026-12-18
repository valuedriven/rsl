"""Recuperação das sementes, sobre as consultas registradas."""

from ..dominio import comum as C
from ..dominio.expressoes import exclusao_de
from ..dominio.termos import FACETA_EXCLUIDOS
from ..dados import CMD_IMPORTAR
from ..erros import DadosInvalidos
from ..markdown import normaliza
from ..saida import Saida
from ..adaptadores import SEPARADOR_VALORES, arquivo as nome_do_arquivo
from . import Busca
from .copias import relata_status
from .registro import (EXPURGADA, MOTIVO_CONFERENCIA, Leitura, exige_ativa,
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


def _junta(b, leituras):
    """A `Leitura` de várias bases: as execuções e as deixadas de fora juntas, com as
    defasagens da união sem repetição."""
    return Leitura(b, [c for leitura in leituras for c in leitura.execucoes],
                   [par for leitura in leituras for par in leitura.fora],
                   une_defasagens(leituras))


def consultas_da_recuperacao(b):
    """(Leitura da executada, Leitura da expressão de controle): as execuções lidas de cada
    uma, com o relato das lidas e das deixadas de fora.

    Por base, só a execução mais recente de cada expressão entra (as partes com a maior data
    e hora); a anterior ainda ativa fica de fora com o motivo. As execuções diretas das
    expressões de conferência ficam de fora como no corpus. As defasagens da união — a STR, o
    procedimento e a execução fora do vigente, além da exportação ausente no cache — são
    relatadas uma vez, e a leitura prossegue com o que há. DADOS só quando nenhuma execução
    da executada está registrada; sem execução da expressão de controle, ela volta vazia."""
    leituras_exec, leituras_ctrl = [], []
    for base in b.d["bases"]:
        sigla = base["sigla"]
        leituras_exec.append(b.registro.leitura(sigla, b.executada))
        leituras_ctrl.append(b.registro.leitura(sigla, b.controle))
    executada = _junta(b, leituras_exec)
    controle = _junta(b, leituras_ctrl)
    for rotulo, leitura in (
            (f"expressão executada, {b.executada}; decide a passagem", executada),
            (f"{C.EXPRESSAO_CONTROLE}, {b.controle}; recuperação informativa", controle)):
        print(f"Execuções lidas ({rotulo}):")
        for c in leitura.execucoes:
            print(_linha_execucao(c))
        if not leitura.execucoes:
            print("  nenhuma registrada")
        if leitura.fora:
            print("  deixadas de fora:")
            for c, motivo in leitura.fora:
                print("  " + _linha_execucao(c, motivo))
    todas = [c for c in b.registro.consultas() if c.get("estado") != EXPURGADA]
    ativas, _, _, sem_ativa = versao_ativa(todas)
    exige_ativa(sem_ativa)
    conferencia = [c for c in ativas
                   if c.get("expressao") not in (b.executada, b.controle)]
    if conferencia:
        print("Execuções registradas deixadas de fora da recuperação:")
        for c in conferencia:
            print(_linha_execucao(c, MOTIVO_CONFERENCIA))
    relata_defasagens(une_defasagens([executada, controle]))
    if not executada.execucoes:
        raise DadosInvalidos(
            f"nenhuma execução de {b.executada} (a executada) registrada em "
            f"`{nome_do_arquivo('execucoes')}` das pastas das bases: a recuperação que decide "
            f"a passagem é a da executada.\n"
            f"  {CMD_IMPORTAR} --base <base> --expressao {b.executada} --arquivo <arquivo> "
            f"--retorno <n> --data-hora <data-hora>")
    return executada, controle


def _unicos(leitura):
    return [r for r in leitura.identificados(relatar=False) if not r["duplicata_de"]]


def registros_unicos(b):
    """Registros únicos da executada (a execução mais recente de cada base), com o relato das
    lidas; DADOS se nenhum registro foi lido."""
    executada, _ = consultas_da_recuperacao(b)
    return exige_registros(_unicos(executada))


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


def _situacao_no_controle(item):
    """A situação da semente na expressão de controle, para a coluna ao lado da executada."""
    if item is None:
        return "não medida"
    _, via, registros, prefixo = item
    if via:
        return f"OK ({', '.join(sorted({r.get('base', '?') for r in registros}))}, pelo {via})"
    return "prefixo sem DOI; conferir à mão" if prefixo else "não recuperada"


def recuperacao(b):
    """Mede recall: quantos dos estudos-semente aparecem na exportação. NÃO aplica o
    recorte temporal — o conjunto-semente valida o desenho da busca, não os critérios de
    elegibilidade.

    Relata a recuperação das sementes na executada, sobre o conjunto, e a compara ao limiar:
    é a que decide a passagem. Relata à parte, com o mesmo casamento, a recuperação na expressão de controle,
    informativa: não se compara ao limiar nem muda o código de saída; sem execução da expressão de controle
    registrada, é não medida. Em cada base, só a execução mais recente de cada expressão é
    lida. A semente conta como recuperada por casamento exato de título ou pelo DOI, e o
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
    executada, controle = consultas_da_recuperacao(b)
    print(f"\nLeitura da executada ({b.executada}):")
    regs = exige_registros(_unicos(executada))
    regs_controle = None
    if controle and controle.execucoes:
        print(f"\nLeitura da {C.EXPRESSAO_CONTROLE} ({b.controle}):")
        regs_controle = _unicos(controle)
    no_controle = ({item[0]["id"]: item for item in recupera_sementes(sementes, regs_controle)}
                if regs_controle is not None else {})

    z = b.d["zotero"]
    from ..integracoes.zotero.copia import origem_das_sementes                          # noqa: PLC0415
    unicos_controle = (f"{len(regs_controle)} na {C.EXPRESSAO_CONTROLE}" if regs_controle is not None
                    else "controle não medida")
    print(f"\nRECUPERAÇÃO DAS SEMENTES — {len(sementes)} estudos, "
          f"{len(regs)} registros únicos na executada, {unicos_controle} (sementes: "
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
        controle_txt = f"  │ controle: {_situacao_no_controle(no_controle.get(e['id']))}"
        if via:
            recuperadas.add(e["id"])
            bases = ", ".join(sorted({r.get("base", "?") for r in registros}))
            print(f"  [OK ] {e['id']:>4}. {e['ano']} "
                  f"{e['titulo'][:48]:<50} {bases} — pelo {via}{controle_txt}")
        elif prefixo:
            indicios.add(e["id"])
            bases = ", ".join(sorted({r.get("base", "?") for r in prefixo}))
            print(f"  [? ] {e['id']:>4}. {e['ano']} "
                  f"{e['titulo'][:48]:<50} {bases} — prefixo sem DOI; conferir à mão"
                  f"{controle_txt}")
        else:
            print(f"  [   ] {e['id']:>4}. {e['ano']} "
                  f"{e['titulo'][:48]:<50} esperado em: {', '.join(e['bases'])}{controle_txt}")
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
    if regs_controle is None:
        print(f"\n  RECUPERAÇÃO DAS SEMENTES NA {C.EXPRESSAO_CONTROLE.upper()} ({b.controle}), INFORMATIVA — não medida: "
              f"nenhuma execução da {C.EXPRESSAO_CONTROLE} registrada")
    else:
        da_controle = {i for i, (_, via, _, _) in no_controle.items() if via}
        av_s = avalia_recuperacao(sementes, da_controle, b.d["limiar"])
        print(f"\n  RECUPERAÇÃO DAS SEMENTES NA {C.EXPRESSAO_CONTROLE.upper()} ({b.controle}), INFORMATIVA — "
              f"{av_s['recuperadas']}/{av_s['total']} sementes recuperadas = "
              f"{av_s['proporcao']:.1%}")
        print("    não decide a passagem nem se compara ao limiar")
        ind_s = sorted(i for i, (_, via, _, prefixo) in no_controle.items()
                       if not via and prefixo)
        if ind_s:
            print(f"    indício por prefixo na {C.EXPRESSAO_CONTROLE}, NÃO contabilizado: {', '.join(ind_s)}")
    if indicios:
        print(f"\n  INDÍCIO POR PREFIXO — {len(indicios)} semente(s) NÃO contabilizada(s): "
              f"{', '.join(sorted(indicios))}")
        print("    prefixo de título sem o DOI da semente não é acerto: conferir à mão.")
    if indicios_exclusao:
        print(f"\n  INDÍCIO DE PERDA PELA EXCLUSÃO — {len(indicios_exclusao)} semente(s) "
              f"NÃO contabilizada(s):")
        for sid in sorted(indicios_exclusao):
            termos = ", ".join(f"{t!r}" for t in indicios_exclusao[sid])
            print(f"    {sid}: título, resumo ou palavras-chave casam {termos} da STRX; "
                  f"rever `[excluidos]` sem alterá-lo")
    print("\n  ATENÇÃO: a razão acima é sobre as sementes informadas. A indexação declarada de")
    print("  cada semente é o campo `bases` do arquivo de sementes; semente ausente por não ser")
    print("  indexada não conta contra a string. Cada ausência acima exige diagnóstico")
    print("  (`indicadores diagnosticar --recuperacao <base>`): qual termo a teria alcançado?")
    return Saida.OK


def cmd_recuperacao(ctx, a=None):
    b = Busca(ctx, force=getattr(a, "rebaixar", False) if a else False)
    codigo = recuperacao(b)
    relata_status(ctx)
    return codigo
