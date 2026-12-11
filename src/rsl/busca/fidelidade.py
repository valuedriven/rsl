"""Teste de fidelidade: o conjunto derivado localmente comparado com a execução direta da
mesma expressão na base."""

import csv
import io
import pathlib

from ..dominio import comum as C
from ..arquivos import grava
from ..config import relativo
from ..erros import DadosInvalidos, Uso
from ..saida import Saida
from . import Busca
from ..dominio.expressoes import satisfaz_em
from .copias import relata_status
from .derivacao import carrega_facetas, facetas_atingidas
from ..adaptadores import le_exportacao
from ..dados import CMD_IMPORTAR
from .registro import (carrega_consultas, chave_dedup, coleta, consultas_do_corpus,
                       exige_vigentes, identifica, recorta_local, selecao_do_corpus)
from .sensibilidade import registros_da_expressao


def mede_divergencia(b, base, expr, caminho=None, saida=print):
    """Mede a divergência simétrica de uma expressão de conferência numa base, sem imprimir
    nem gravar. É a mesma conta de `fidelidade`, exposta para o dossiê e o panorama não
    reimplementarem a comparação.

    Sem ARQUIVO, a execução direta são as exportações registradas da expressão na base.
    """
    ident = b.exige_expressao(expr)
    bd, sigla = b.exige_bd(base)
    if ident == b.controle:
        raise Uso(f"{b.controle} é a {C.EXPRESSAO_CONTROLE} de sensibilidade, não expressão de conferência: o "
                  f"conjunto dela é superconjunto de {b.executada} e não se deriva da "
                  f"exportação da executada. Use  python3 -m rsl indicadores medir --sensibilidade <base>.")
    if ident == b.executada:
        raise Uso(f"{b.executada} é a executada: o conjunto derivado é ela mesma. Confira "
                  f"uma expressão derivável.")

    data = ""
    _, validas = carrega_consultas(b)
    if caminho is None:
        regs = registros_da_expressao(b, sigla, ident, validas)
        if not regs:
            raise DadosInvalidos(
                f"{sigla} ({bd}) sem execução direta de {ident} registrada. Registre-a "
                f"ou informe o arquivo:\n  {CMD_IMPORTAR} --base {sigla} --expressao {ident} "
                f"--arquivo <arquivo> --retorno <n> --data-hora <data-hora>")
        datas = [c.get("data_hora") for c in validas
                 if c.get("base") == sigla and c.get("expressao") == ident
                 and c.get("data_hora")]
        data = max(datas) if datas else ""
        origem = f"execução registrada de {ident} em {sigla}"
    else:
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

    if saida is print:
        # O relato das execuções lidas e deixadas de fora é parte da saída de
        # `indicadores medir --fidelidade`; o dossiê e o panorama passam uma saída silenciosa.
        lidas = [c for c in consultas_do_corpus(b) if c.get("base") == sigla]
    else:
        lidas_corpus, _ = selecao_do_corpus(b, validas)
        lidas = [c for c in lidas_corpus if c.get("base") == sigla]
    if not lidas:
        raise DadosInvalidos(
            f"{sigla} ({bd}) sem execução de {b.executada} (a executada) registrada: o "
            f"conjunto derivado vem só da executada da mesma base.\n"
            f"  {CMD_IMPORTAR} --base {sigla} --expressao {b.executada} --arquivo <arquivo> "
            f"--retorno <n> --data-hora <data-hora>")
    if not data:
        datas = [c.get("data_hora") for c in lidas if c.get("data_hora")]
        data = max(datas) if datas else ""
    facetas = carrega_facetas(b, [sigla])
    derivado = set()
    for r in identifica(coleta(b, lidas, saida=saida), saida=saida):
        if r["duplicata_de"]:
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
    """Compara, numa base, a execução direta de uma expressão de conferência com o conjunto
    derivado das exportações da executada DAQUELA base. A base é argumento obrigatório: o
    corpus de outra base não entra no derivado, porque a execução direta só pode conter
    registros da sua própria base, e os da outra contariam como divergência.

    Sem ARQUIVO, a execução direta são as exportações registradas da expressão na base."""
    _, sigla = b.exige_bd(base)
    ident = b.exige_expressao(expr)
    if ident not in (b.controle, b.executada):
        # `mede_divergencia` recusa a expressão de controle e a executada com USO; para as demais, a guarda
        # vem antes de ler o conjunto derivado. Com ARQUIVO, só a executada se confere.
        _, validas = carrega_consultas(b)
        exige_vigentes(b, sigla, (b.executada,) if caminho is not None else (b.executada, ident),
                       validas)
    m = mede_divergencia(b, base, expr, caminho)
    sigla, ident = m["base"], m["expressao"]
    direto, derivado = m["direto"], m["derivado"]
    so_direto, so_derivado = m["so_direto"], m["so_derivado"]
    div = m["divergencia"]

    print(f"Base da conferência: {sigla} ({m['bd']}) — o conjunto derivado usa só as "
          f"exportações de {b.executada} desta base.")
    print(f"\nTESTE DE FIDELIDADE — {ident} em {sigla}")
    print(f"  execução direta lida de: {m['origem']}")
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
        return Saida.REPROVADO
    print("\n  APROVADO para esta expressão. Repita para a outra expressão de conferência "
          "antes de aceitar as contagens derivadas.")
    return Saida.OK


def cmd_fidelidade(ctx, a):
    b = Busca(ctx, conferir=True, force=getattr(a, "rebaixar", False))
    codigo = fidelidade(b, a.base, a.expressao, a.arquivo)
    relata_status(ctx)
    return codigo
