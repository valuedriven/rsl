"""Teste de fidelidade: o conjunto derivado localmente comparado com a execução direta da
mesma complementar na base."""

import csv
import io
import pathlib

from .. import achados
from ..dominio import comum as C
from ..arquivos import grava
from ..config import relativo
from ..erros import DadosInvalidos, Uso
from ..saida import Saida, detalhe, registra_resumo, reprova
from . import Busca
from ..dominio.expressoes import satisfaz_em
from .copias import relata_status, resumo_status
from .derivacao import carrega_facetas, facetas_atingidas
from ..adaptadores import le_exportacao
from ..dados import CMD_IMPORTAR
from .registro import (chave_dedup, recorta_local, relata_corpus,
                       relata_defasagens, une_defasagens)


def mede_divergencia(b, base, expr, caminho=None, saida=print):
    """Mede a divergência simétrica de uma complementar numa base, sem imprimir
    nem gravar. É a mesma conta de `fidelidade`, exposta para o dossiê e o panorama não
    reimplementarem a comparação.

    Sem ARQUIVO, a execução direta são as exportações registradas da expressão na base.
    """
    ident = b.exige_expressao(expr)
    bd, sigla = b.exige_bd(base)
    if ident == b.geral:
        raise Uso(f"{b.geral} é a geral: o conjunto derivado é ela mesma. Confira uma "
                  f"complementar: {', '.join(b.complementares)}.")

    data = ""
    leitura_corpus = b.registro.corpus()
    lidas = [c for c in leitura_corpus.execucoes if c.get("base") == sigla]
    if saida is print:
        # O relato das execuções lidas e deixadas de fora é parte da saída de
        # `indicadores medir --fidelidade`; o dossiê e o panorama passam uma saída silenciosa.
        relata_corpus(leitura_corpus, saida)
    if not lidas:
        raise DadosInvalidos(
            f"{sigla} ({bd}) sem execução de {b.geral} (a geral) registrada: o "
            f"conjunto derivado vem só da geral da mesma base.\n"
            f"  {CMD_IMPORTAR} --base {sigla} --expressao {b.geral} --arquivo <arquivo> "
            f"--retorno <n> --data-hora <data-hora>")
    if caminho is None:
        leitura_direta = b.registro.leitura(sigla, ident)
        if not leitura_direta.execucoes:
            raise DadosInvalidos(
                f"{sigla} ({bd}) sem execução direta de {ident} registrada. Registre-a "
                f"ou informe o arquivo:\n  {CMD_IMPORTAR} --base {sigla} --expressao {ident} "
                f"--arquivo <arquivo> --retorno <n> --data-hora <data-hora>")
        if saida is print:
            relata_defasagens(une_defasagens([leitura_corpus, leitura_direta]), saida)
        regs = leitura_direta.registros(saida=saida)
        datas = [c.get("data_hora") for c in leitura_direta.execucoes if c.get("data_hora")]
        data = max(datas) if datas else ""
        origem = f"execução registrada de {ident} em {sigla}"
    else:
        if saida is print:
            relata_defasagens(leitura_corpus.defasagens, saida)
        arq = pathlib.Path(caminho)
        if not arq.exists():
            raise DadosInvalidos(f"Arquivo não encontrado: {arq}")
        regs = le_exportacao(arq)
        regs, _ = recorta_local(b, sigla, regs)
        origem = relativo(arq) if arq.is_absolute() else str(arq)
        data = pathlib.Path(arq).stat().st_mtime if arq.exists() else ""
        if isinstance(data, float):
            import datetime                                       # noqa: PLC0415
            data = datetime.datetime.fromtimestamp(data).isoformat(timespec="seconds")
    direto = {chave_dedup(r) for r in regs}
    if not direto:
        raise DadosInvalidos("Nenhum registro lido da execução direta.")

    if not data:
        datas = [c.get("data_hora") for c in lidas if c.get("data_hora")]
        data = max(datas) if datas else ""
    facetas = carrega_facetas(b, [sigla])
    derivado = set()
    for r in leitura_corpus.identificados(saida=saida, relatar=False):
        # Seleciona só pela base: `duplicata_de` marca a repetição do mesmo registro em
        # outra base lida antes, e o registro comum às duas conta no derivado de cada uma;
        # a repetição dentro da base já se resolve no conjunto de `chave_dedup`.
        if r.get("base") != sigla:
            continue
        fac = facetas_atingidas(r, facetas, memo=getattr(b, "memo", None))
        if satisfaz_em(b.grupos, ident, fac):
            derivado.add(chave_dedup(r))

    so_direto = direto - derivado
    so_derivado = derivado - direto
    uniao = direto | derivado
    div = (len(so_direto) + len(so_derivado)) / len(uniao) if uniao else 0
    return {"base": sigla, "bd": bd, "expressao": ident, "origem": origem, "data": data,
            "direto": direto, "derivado": derivado, "so_direto": so_direto,
            "so_derivado": so_derivado, "divergencia": div}


def fidelidade(b, base, expr, caminho=None):
    """Compara, numa base, a execução direta de uma complementar com o conjunto
    derivado das exportações da geral DAQUELA base. A base é argumento obrigatório: o
    corpus de outra base não entra no derivado, porque a execução direta só pode conter
    registros da sua própria base, e os da outra contariam como divergência.

    Sem ARQUIVO, a execução direta são as exportações registradas da expressão na base."""
    _, sigla = b.exige_bd(base)
    ident = b.exige_expressao(expr)
    m = mede_divergencia(b, base, expr, caminho)
    sigla, ident = m["base"], m["expressao"]
    direto, derivado = m["direto"], m["derivado"]
    so_direto, so_derivado = m["so_direto"], m["so_derivado"]
    div = m["divergencia"]

    detalhe(f"Base da conferência: {sigla} ({m['bd']}) — o conjunto derivado usa só as "
            f"exportações de {b.geral} desta base.")
    print(f"\nTESTE DE FIDELIDADE — {ident} em {sigla}")
    detalhe(f"  execução direta lida de: {m['origem']}")
    print(f"  execução direta na base : {len(direto)}")
    print(f"  conjunto derivado       : {len(derivado)}")
    print(f"  só na execução direta   : {len(so_direto)}")
    print(f"  só no conjunto derivado : {len(so_derivado)}")
    print(f"  divergência simétrica   : {div:.1%}  (limite: {b.limite_divergencia:.0%})")
    rel = b.config.saida("fidelidade", base=sigla, expressao=ident)
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter=";")
    w.writerow(["chave", "situacao"])
    for k in sorted(so_direto):
        w.writerow([k, "só na execução direta"])
    for k in sorted(so_derivado):
        w.writerow([k, "só no conjunto derivado"])
    grava(rel, buf.getvalue(), encoding="utf-8-sig")
    print(f"  divergências listadas em {relativo(rel)}")
    if div > b.limite_divergencia:
        print("\n  REPROVADO. A derivação não pode ser aceita: volte às execuções separadas "
              "por expressão e registre emenda ao protocolo.")
        registra_resumo(f"medido: fidelidade de {ident} em {sigla}; divergência {div:.1%} "
                        f"acima do limite de {b.limite_divergencia:.0%} "
                        f"({len(so_direto)} só na direta, {len(so_derivado)} só no derivado)")
        return reprova(
            f"rever as execuções separadas por expressão (divergências em "
            f"`{relativo(rel)}`) e a emenda ao protocolo — decisão do pesquisador, com as "
            f"alternativas na skill `avaliar-busca` — e repetir `{achados.CMD} indicadores "
            f"medir --fidelidade --base {sigla} --expressao {ident}`")
    detalhe("\n  APROVADO para esta expressão. Repita para as demais complementares "
            "antes de aceitar as contagens derivadas.")
    registra_resumo(f"medido: fidelidade de {ident} em {sigla}; divergência {div:.1%} "
                    f"dentro do limite de {b.limite_divergencia:.0%} "
                    f"({len(so_direto)} só na direta, {len(so_derivado)} só no derivado)")
    return Saida.OK


def cmd_fidelidade(ctx, a):
    b = Busca(ctx, force=getattr(a, "rebaixar", False))
    codigo = fidelidade(b, a.base, a.expressao, a.arquivo)
    relata_status(ctx)
    status = resumo_status(ctx)
    if status:
        registra_resumo(status)
    return codigo
