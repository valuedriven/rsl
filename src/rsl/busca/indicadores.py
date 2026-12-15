"""Indicadores de qualidade da busca: o cálculo único que o relatório (`indicadores gerar`) e
o dossiê (`projeto avaliar`) consomem.

Cada registro traz a base (ou a união), o conjunto medido, as execuções lidas com a data, o
numerador, o denominador, o valor, o limiar e a sua origem, o estado (`medido`, `parcial`,
`defasado`, `não medido`) e a leitura da regra do protocolo. Indicador sem dado sai `não
medido`, com o motivo; nunca como zero nem como aprovado.

O módulo não reimplementa os cálculos: chama `avalia_recuperacao`, `recupera_sementes`,
`facetas_atingidas`, `mede_divergencia`, a `Leitura` do registro e os leitores do arquivo de
sensibilidade. A marca de defasagem é a mesma para todos os indicadores que leem execução: o
texto registrado difere do vigente na fonte da base.
"""

import datetime
import json
import pathlib
import sys

from ..dominio import comum as C
from ..arquivos import grava
from ..erros import DadosInvalidos
from ..memo import digest
from . import Busca
from .copias import bibliotecas_conferidas, relata_status
from .recuperacao import avalia_recuperacao, recupera_sementes
from ..dominio.expressoes import satisfaz_em
from .derivacao import carrega_facetas, facetas_atingidas
from .fidelidade import mede_divergencia
from .registro import (Leitura, chave_dedup, defasagens_da_leitura, elos_das_execucoes,
                       exige_ativa, exportacao, falta_exportacao, relata_defasagens,
                       une_defasagens, vazia, versao_ativa)
from .sensibilidade import (conta_lacuna, elegivel_de, le_arquivo_sensibilidade)

# Nome com que o registro de integridade descreve cada relação.
EXECUTADA_CONTIDA_CONTROLE = "executada ⊆ controle"


def _quieto(*_):
    """Saída silenciosa: o cálculo não imprime; o relatório imprime."""


def _unicos(regs):
    """Registros únicos pela chave de deduplicação, na ordem de leitura."""
    vistos, saida = set(), []
    for r in regs or []:
        k = chave_dedup(r)
        if k not in vistos:
            vistos.add(k)
            saida.append(r)
    return saida


def _conjunto(regs):
    return {chave_dedup(r) for r in regs or []}


def _consultas(validas, sigla, expr=None):
    return [c for c in validas if c.get("base") == sigla
            and (expr is None or c.get("expressao") == expr)]


def _execucoes(consultas):
    return [{"id": c.get("execucao", ""), "data_hora": c.get("data_hora", "")}
            for c in consultas]


def defasadas(b, consultas):
    """[(base, expressao, motivo)] da marca de defasagem do relatório e do dossiê.

    Vem da `Leitura` das consultas dadas: texto diferente do vigente, sem texto e exportação
    ausente no cache. O motivo indeterminável continua fora, como antes."""
    leitura = Leitura(b, list(consultas or []), [], elos_das_execucoes(b, list(consultas or [])))
    return defasagens_da_leitura(leitura)


def _sem_exportacao(b, consultas):
    """None, ou {"estado", "motivo"} quando alguma das consultas lidas tem exportação ausente
    no cache.

    Execução vazia não conta (não tem exportação a ler), e arquivo vazio existente conta
    disponível: falta é o arquivo inexistente. O caminho da exportação é resolvido aqui, pelo
    mesmo ponto único de `elos_das_execucoes`, para a falta valer do mesmo jeito em qualquer
    indicador — sozinho (`apenas=[...]`, como o dossiê pede) ou no cálculo inteiro. O motivo
    nomeia as execuções sem exportação e o comando que a reobtém, e a causa de texto da
    defasagem (texto diferente do vigente), que também decide o estado: `defasado` quando ela
    couber, senão `nao_medido`. A causa "ausente no cache" não decide estado nem volta ao
    motivo — essa é a falta, já nomeada."""
    faltando = []
    for c in consultas or []:
        if vazia(c) or c.get("exportacao") is not None:
            caminho = c.get("exportacao")
        elif not c.get("identificador"):
            continue
        else:
            try:
                caminho = c["exportacao"] = exportacao(b.config, c)
            except DadosInvalidos:
                continue
        if caminho is not None and not caminho.exists():
            faltando.append((c, caminho))
    if not faltando:
        return None
    motivo = "; ".join(falta_exportacao(caminho, c.get("execucao"))
                       for c, caminho in faltando)
    causas = [f"{s} {e} ({m})" for s, e, m in defasadas(b, consultas)
              if "ausente no cache" not in m]
    if causas:
        motivo = "; ".join(x for x in (motivo, "; ".join(causas)) if x)
    if not motivo:
        return None
    return {"estado": "defasado" if causas else "nao_medido", "motivo": motivo}


def _origem(b, chave):
    return b.d["parametros"][chave]["origem"]


def _uso(b, chave):
    return b.d["parametros"][chave].get("uso", "")


def _registro(base, indicador, conjunto, execucoes=(), numerador=None, denominador=None,
              valor=None, limiar=None, origem="", faixa=None, estado="medido", motivo="",
              leitura="", detalhe="", defasagens=(), amostra_parcial=False):
    return {"base": base, "indicador": indicador, "conjunto": conjunto,
            "execucoes": list(execucoes), "numerador": numerador,
            "denominador": denominador, "valor": valor, "limiar": limiar,
            "origem": origem, "faixa": faixa, "estado": estado, "motivo": motivo,
            "leitura": leitura, "detalhe": detalhe,
            "defasagens": list(defasagens), "amostra_parcial": amostra_parcial}


def _nao_medido(base, indicador, conjunto, motivo, execucoes=()):
    return _registro(base, indicador, conjunto, execucoes, estado="nao_medido",
                     motivo=motivo)


def _expr_calibracao(b):
    """A expressão que exige todas as facetas (a EB1 do protocolo), ou None."""
    ids = set(b.faceta_de.values())
    candidatas = []
    for nome, grupos in b.grupos.items():
        if {s for grupo in grupos for s in grupo} == ids:
            candidatas.append(nome)
    return sorted(candidatas)[0] if candidatas else None


def _recuperacao_base(b, sigla, validas):
    sementes = [e for e in b.d["sementes"] if sigla in e["bases"]]
    consultas = _consultas(validas, sigla, b.executada)
    conjunto = f"sementes indexadas em {sigla} ({len(sementes)})"
    if not consultas:
        return [_nao_medido(sigla, "recuperacao_sementes", conjunto,
                            f"sem execução de {b.executada} registrada em {sigla}")]
    if not sementes:
        return [_nao_medido(sigla, "recuperacao_sementes", conjunto,
                            "nenhuma semente indexada na base")]
    sem = _sem_exportacao(b, consultas)
    if sem:
        return [_registro(sigla, "recuperacao_sementes", conjunto, _execucoes(consultas),
                          estado=sem["estado"], motivo=sem["motivo"])]
    regs = _registros_unicos(b, sigla, b.executada, validas) or []
    recuperadas = {e["id"] for e, via, _, _ in recupera_sementes(sementes, regs) if via}
    av = avalia_recuperacao(sementes, recuperadas, b.d["limiar"])
    defas = defasadas(b, consultas)
    leitura = ("defasado: a execução registrada difere do texto vigente; não se compara ao "
               "limiar" if defas else
               "a regra de ajuste do protocolo pede revisão da estratégia antes da busca "
               "definitiva" if not av["aprovada"]
               else "a recuperação das sementes atinge o limiar de recuperação das "
                    "sementes")
    return [_registro(sigla, "recuperacao_sementes", conjunto, _execucoes(consultas),
                      numerador=av["recuperadas"], denominador=av["total"],
                      valor=av["proporcao"], limiar=av["limiar"],
                      origem=_origem(b, "limiar_recuperacao_sementes"),
                      estado="defasado" if defas else "medido", leitura=leitura,
                      detalhe="; ".join(f"{s} {e} ({m})" for s, e, m in defas)
                      if defas else "", defasagens=defas)]


def _recuperacao_uniao(b, regs_por_base, execucoes, faltam, consultas):
    sementes = list(b.d["sementes"])
    conjunto = f"sementes com ao menos uma base ({len(sementes)})"
    if not consultas:
        return [_nao_medido(None, "recuperacao_sementes", conjunto,
                            "nenhuma execução da executada registrada")]
    sem = _sem_exportacao(b, consultas)
    if sem:
        return [_registro(None, "recuperacao_sementes", conjunto, execucoes,
                          estado=sem["estado"], motivo=sem["motivo"])]
    recuperadas = set()
    for sigla, regs in regs_por_base.items():
        base_sementes = [e for e in sementes if sigla in e["bases"]]
        recuperadas |= {e["id"] for e, via, _, _ in
                        recupera_sementes(base_sementes, regs) if via}
    av = avalia_recuperacao(sementes, recuperadas, b.d["limiar"])
    defas = defasadas(b, consultas)
    leitura = ("a regra de ajuste do protocolo pede revisão da estratégia antes da busca "
               "definitiva" if not av["aprovada"]
               else "a recuperação das sementes atinge o limiar de recuperação das "
                    "sementes")
    detalhe = "; ".join(f"{s} {e} ({m})" for s, e, m in defas) if defas else ""
    estado = "defasado" if defas else "medido"
    if faltam and not defas:
        estado = "parcial"
        detalhe = ("sem execução registrada em " + ", ".join(faltam)
                   + "; a proporção sobre as bases executadas é limite inferior da união")
        leitura = "parcial: a união não está completa"
    if defas:
        leitura = "defasado: a execução registrada difere do texto vigente"
        if faltam:
            detalhe += "; sem execução registrada em " + ", ".join(faltam)
    return [_registro(None, "recuperacao_sementes", conjunto, execucoes,
                      numerador=av["recuperadas"], denominador=av["total"],
                      valor=av["proporcao"], limiar=av["limiar"],
                      origem=_origem(b, "limiar_recuperacao_sementes"), estado=estado,
                      leitura=leitura, detalhe=detalhe, defasagens=defas)]


def leitura_volume(excede, recuperacao_aprovada):
    """A regra de decisão da escada do protocolo para o volume e a recuperação da união.
    `recuperacao_aprovada` None: a recuperação da união não está medida."""
    if recuperacao_aprovada is None:
        return ("a regra de decisão depende também da recuperação das sementes da união, "
                "não medida")
    if excede and recuperacao_aprovada:
        return "a regra de decisão indica a escada de precisão"
    if excede:
        return ("a regra de decisão indica conflito, a decidir pelo pesquisador por emenda "
                "(capacidade, limiar ou escopo)")
    if not recuperacao_aprovada:
        return "a regra de decisão indica a escada de revocação"
    return "volume dentro da capacidade e recuperação aprovada: a regra não indica ajuste"


def _volume_uniao(b, regs_por_base, execucoes, faltam, consultas, rec_uniao):
    """Registros únicos da executada na união (a chave da primeira passagem de deduplicação)
    contra `capacidade_filtragem`. Registro sem DOI e sem título não se agrupa: conta um."""
    conjunto = ("registros únicos da executada na união, após a primeira passagem de "
                "deduplicação")
    if not consultas:
        return [_nao_medido(None, "volume_filtragem", conjunto,
                            "nenhuma execução da executada registrada")]
    sem = _sem_exportacao(b, consultas)
    if sem:
        return [_registro(None, "volume_filtragem", conjunto, execucoes,
                          estado=sem["estado"], motivo=sem["motivo"])]
    chaves, sem_chave = set(), 0
    for regs in regs_por_base.values():
        for r in regs:
            if (r.get("doi") or "").strip() or (r.get("titulo") or "").strip():
                chaves.add(chave_dedup(r))
            else:
                sem_chave += 1
    volume = len(chaves) + sem_chave
    cap = b.d["capacidade_filtragem"]
    aprovada = None
    if rec_uniao and rec_uniao["estado"] in ("medido", "parcial") \
            and rec_uniao["valor"] is not None:
        aprovada = rec_uniao["valor"] >= rec_uniao["limiar"]
        # Na união parcial, a proporção é limite inferior: abaixo do limiar não reprova.
        if rec_uniao["estado"] == "parcial" and not aprovada:
            aprovada = None
    leitura = leitura_volume(volume > cap["valor"], aprovada)
    defas = defasadas(b, consultas)
    estado, detalhe = "medido", ""
    if faltam:
        estado = "parcial"
        detalhe = ("sem execução registrada em " + ", ".join(faltam)
                   + "; o volume sobre as bases executadas é limite inferior da união")
    if defas:
        estado = "defasado"
        leitura = "defasado: a execução registrada difere do texto vigente"
        detalhe = "; ".join(x for x in ("; ".join(f"{s} {e} ({m})" for s, e, m in defas),
                                         detalhe) if x)
    return [_registro(None, "volume_filtragem", conjunto, execucoes, numerador=volume,
                      denominador=cap["valor"], valor=volume / cap["valor"],
                      limiar=cap["valor"], origem=cap["origem"], estado=estado,
                      leitura=leitura, detalhe=detalhe, defasagens=defas)]


def _calibracao(b, sigla, validas):
    conjunto = f"registros únicos da executada em {sigla}"
    consultas = _consultas(validas, sigla, b.executada)
    if not consultas:
        return [_nao_medido(sigla, "calibracao", conjunto,
                            f"sem execução de {b.executada} registrada em {sigla}")]
    expr = _expr_calibracao(b)
    if expr is None:
        return [_nao_medido(sigla, "calibracao", conjunto,
                            "protocolo sem expressão que exija todas as facetas")]
    sem = _sem_exportacao(b, consultas)
    if sem:
        return [_registro(sigla, "calibracao", conjunto, _execucoes(consultas),
                          estado=sem["estado"], motivo=sem["motivo"])]
    regs = _registros_unicos(b, sigla, b.executada, validas)
    if not regs:
        return [_nao_medido(sigla, "calibracao", conjunto,
                            "exportação da executada sem registros")]
    for r in regs:
        r["base"] = sigla
    try:
        facetas = carrega_facetas(b, [sigla])
    except Exception as e:                                          # noqa: BLE001
        return [_nao_medido(sigla, "calibracao", conjunto,
                            f"casamento local indisponível: {e}")]
    casam = sum(1 for r in regs
                if expr in b.grupos
                and satisfaz_em(b.grupos, expr,
                                facetas_atingidas(r, facetas, memo=getattr(b, "memo", None))))
    defas = defasadas(b, consultas)
    return [_registro(
        sigla, "calibracao", conjunto, _execucoes(consultas), numerador=casam,
        denominador=len(regs), valor=(casam / len(regs)) if regs else None,
        estado="defasado" if defas else "medido",
        leitura=(f"descritiva: registros da executada que o casamento local reconhece em "
                 f"{expr}; a EB1 é caracterização da interseção, nunca exclusão, e o "
                 f"casamento local só aproxima a base"),
        detalhe="; ".join(f"{s} {e} ({m})" for s, e, m in defas) if defas else "",
        defasagens=defas)]


def _leitura_de(b, consultas):
    """A `Leitura` das consultas dadas: lê o cache e trata a exportação ausente como
    defasagem, sem DADOS. A saída é silenciosa (o cálculo não imprime; o relatório imprime)."""
    consultas = list(consultas)
    return Leitura(b, consultas, [], elos_das_execucoes(b, consultas))


def _registros_unicos(b, sigla, expr, validas):
    """Registros únicos (por chave de deduplicação) de uma expressão numa base, ou None sem
    execução registrada.

    A leitura e a deduplicação são a parte caras dos indicadores; ficam no memo do cálculo
    pela chave de conteúdo — protocolo, consultas, estado das exportações e recorte local da
    base —, de modo que a medida do dossiê e o relatório de indicadores as compartilhem. A
    marca de defasagem e o casamento continuam recalculados a cada chamada, porque o
    autoteste os desliga para provar o caso. A lista volta copiada: os indicadores marcam
    `base` no registro, e um não pode contaminar o outro. Com `conferir`, a conferência das
    cópias lê o mundo a cada chamada e não se cacheia. A exportação ausente no cache é
    defasagem registrada: a leitura prossegue com as que houver, sem DADOS.
    """
    consultas = [c for c in validas
                 if c.get("base") == sigla and c.get("expressao") == expr]
    if not consultas:
        return None
    # Resolve a exportação antes da chave do memo: o estado do arquivo entra nela.
    leitura = _leitura_de(b, consultas)
    memo = getattr(b, "memo", None)
    if memo is None or getattr(b, "conferir", False):
        return _unicos(leitura.registros(saida=_quieto))
    chave = digest({
        "sigla": sigla,
        "expr": expr,
        "d": b.d,
        "validas": validas,
        "arquivos": _estado_das_exportacoes(consultas),
        "recorte": sorted(getattr(b, "_bases_recorte_local", None) or ()),
    })
    guardados = memo.pega("registros_expressao", chave,
                          lambda: _unicos(leitura.registros(saida=_quieto)))
    return [dict(r) for r in guardados]


def _estado_das_exportacoes(consultas):
    """(caminho, tamanho, mtime) das exportações que a leitura vai abrir: reescrever o
    arquivo muda a chave."""
    saida = []
    for c in consultas:
        caminho = c.get("exportacao")
        if not caminho:
            continue
        try:
            e = pathlib.Path(caminho).stat()
        except OSError:
            saida.append([str(caminho), None, None])
            continue
        saida.append([str(caminho), e.st_size, e.st_mtime_ns])
    return saida


def _sensibilidade(b, sigla, validas):
    conjunto = f"registros únicos da {C.EXPRESSAO_CONTROLE} em {sigla}"
    consultas = _consultas(validas, sigla, b.controle)
    if not consultas:
        return [_nao_medido(sigla, "sensibilidade", conjunto,
                            f"sem execução de {b.controle} registrada em {sigla}")]
    lidas = _consultas(validas, sigla, b.executada) + consultas
    sem = _sem_exportacao(b, lidas)
    if sem:
        return [_registro(sigla, "sensibilidade", conjunto, _execucoes(lidas),
                          estado=sem["estado"], motivo=sem["motivo"])]
    exec_regs = _registros_unicos(b, sigla, b.executada, validas)
    controle_regs = _registros_unicos(b, sigla, b.controle, validas)
    if exec_regs is None or controle_regs is None:
        return [_nao_medido(sigla, "sensibilidade", conjunto,
                            f"a {C.EXPRESSAO_CONTROLE} exige {b.executada} e {b.controle} registradas")]
    exec_chaves = _conjunto(exec_regs)
    controle = _unicos(controle_regs)
    if not controle:
        return [_nao_medido(sigla, "sensibilidade", conjunto,
                            f"exportação da {C.EXPRESSAO_CONTROLE} sem registros")]
    perdidos = [r for r in controle if chave_dedup(r) not in exec_chaves]
    defas = defasadas(b, _consultas(validas, sigla, b.executada) + consultas)
    return [_registro(
        sigla, "sensibilidade", conjunto,
        _execucoes(_consultas(validas, sigla, b.executada) + consultas),
        numerador=len(perdidos), denominador=len(controle),
        valor=(len(perdidos) / len(controle)) if controle else None,
        estado="defasado" if defas else "medido",
        leitura=f"sem limiar: mede o tamanho da perda da {C.EXPRESSAO_CONTROLE}, não a fração elegível",
        detalhe="; ".join(f"{s} {e} ({m})" for s, e, m in defas) if defas else "",
        defasagens=defas)]


def _fracao_elegivel(b, sigla, validas):
    conjunto = "elegíveis ÷ registros classificados da amostra da diferença EB5 − EB4"
    rel = b.config.execucao("sensibilidade", base=sigla)
    if not rel.exists():
        return [_nao_medido(sigla, "fracao_elegivel", conjunto,
                            f"amostra da sensibilidade ausente em {rel.name}")]
    dado = le_arquivo_sensibilidade(rel, b)
    amostra = dado.get("amostra") or []
    if not amostra:
        return [_nao_medido(sigla, "fracao_elegivel", conjunto,
                            "amostra da sensibilidade vazia")]
    total = len(amostra)
    classificados = sum(1 for x in amostra if (x.get("elegivel") or "").strip())
    sim = sum(1 for x in amostra if elegivel_de(x))
    consultas = (_consultas(validas, sigla, b.executada)
                 + _consultas(validas, sigla, b.controle))
    defas = defasadas(b, consultas)
    detalhe = (f"a medida vale dentro da {C.EXPRESSAO_CONTROLE}: estima a fração elegível da perda EB5 − "
               "EB4 e não mede a perda de elegíveis fora de STR1 AND STR2; para a perda "
               "total, é no máximo um limite inferior; amostragem sistemática sobre a perda "
               f"ordenada por título; {classificados}/{total} classificados")
    if defas:
        detalhe += "; " + "; ".join(f"{s} {e} ({m})" for s, e, m in defas)
    baixo, alto = b.limite_sensibilidade
    valor = ((sim / classificados) if classificados else None) if classificados < total \
        else (sim / total if total else None)
    if defas:
        estado = "defasado"
        leitura = ("defasado: a execução registrada difere do texto vigente; não se compara "
                   "à faixa")
    elif classificados < total:
        estado = "parcial"
        leitura = "parcial: a decisão exige a amostra inteira"
    else:
        estado = "medido"
        leitura = leitura_faixa(valor, baixo, alto)
    return [_registro(
        sigla, "fracao_elegivel", conjunto, _execucoes(consultas), numerador=sim,
        denominador=classificados if classificados < total else total, valor=valor,
        faixa=b.limite_sensibilidade, origem=_origem(b, "sensibilidade"),
        estado=estado, leitura=leitura, detalhe=detalhe, defasagens=defas,
        amostra_parcial=classificados < total)]


def _lacuna(b, sigla, validas):
    """Lacuna de representação na amostra da diferença, por faceta.

    Descritiva: entradas com todas as âncoras `true` e todas as não âncoras `false` sobre as
    entradas com todas as facetas classificadas, com a contagem de `true` por faceta. Não tem
    limiar nem leitura de regra; o alcance é a expressão de controle e a literatura alcançada.
    """
    conjunto = (f"registros da amostra da diferença com todas as facetas classificadas em "
                f"{sigla}")
    rel = b.config.execucao("sensibilidade", base=sigla)
    if not rel.exists():
        return [_nao_medido(sigla, "lacuna_representacao", conjunto,
                            f"amostra da sensibilidade ausente em {rel.name}")]
    dado = le_arquivo_sensibilidade(rel, b)
    amostra = dado.get("amostra") or []
    if not amostra:
        return [_nao_medido(sigla, "lacuna_representacao", conjunto,
                            "amostra da sensibilidade vazia")]
    lacuna, classificadas, total, por_faceta, ids = conta_lacuna(b, amostra)
    consultas = (_consultas(validas, sigla, b.executada)
                 + _consultas(validas, sigla, b.controle))
    defas = defasadas(b, consultas)
    detalhe = (f"a medida vale dentro da {C.EXPRESSAO_CONTROLE} e da literatura alcançada; não mede registros "
               f"fora da {C.EXPRESSAO_CONTROLE}; amostragem sistemática sobre a perda ordenada por "
               f"título; {classificadas}/{total} com todas as facetas classificadas; true "
               "por faceta: " + ", ".join(f"{fid}={por_faceta[fid]}" for fid in ids))
    if defas:
        detalhe += "; " + "; ".join(f"{s} {e} ({m})" for s, e, m in defas)
    if defas:
        estado = "defasado"
        leitura = ("defasado: a execução registrada difere do texto vigente; não se compara "
                   "a limiar")
    elif classificadas < total:
        estado = "parcial"
        leitura = "parcial: a classificação por faceta exige a amostra inteira"
    else:
        estado = "medido"
        leitura = ("descritivo: sem limiar e sem leitura de regra; mede a lacuna dentro da "
                   f"{C.EXPRESSAO_CONTROLE}")
    return [_registro(
        sigla, "lacuna_representacao", conjunto, _execucoes(consultas),
        numerador=lacuna, denominador=classificadas,
        valor=(lacuna / classificadas) if classificadas else None,
        estado=estado, leitura=leitura, detalhe=detalhe, defasagens=defas)]


def _fidelidade(b, sigla, validas):
    conjunto = f"divergência simétrica da derivação em {sigla}"
    registros = []
    # A expressão de calibração (todas as facetas) não é expressão de fidelidade.
    calibracao = _expr_calibracao(b)
    for expr in sorted(b.derivaveis - ({calibracao} if calibracao else set())):
        diretas = _consultas(validas, sigla, expr)
        if not diretas:
            registros.append(_nao_medido(
                sigla, "fidelidade", f"{conjunto} ({expr})",
                "sem piloto de fidelidade: derivada localmente"))
            continue
        consultas = diretas + _consultas(validas, sigla, b.executada)
        sem = _sem_exportacao(b, consultas)
        if sem:
            registros.append(_registro(sigla, "fidelidade", f"{conjunto} ({expr})",
                                       _execucoes(consultas), estado=sem["estado"],
                                       motivo=sem["motivo"]))
            continue
        try:
            medida = mede_divergencia(b, sigla, expr, saida=_quieto)
        except DadosInvalidos as e:
            registros.append(_nao_medido(sigla, "fidelidade", f"{conjunto} ({expr})", str(e)))
            continue
        defas = defasadas(b, consultas)
        reprovada = medida["divergencia"] > b.limite_divergencia
        leitura = ("defasado: a execução registrada difere do texto vigente; não se compara "
                   "ao limiar" if defas else
                   f"a derivação local de {expr} é reprovada nesta base"
                   if reprovada else f"a derivação local de {expr} é aprovada nesta base")
        registros.append(_registro(
            sigla, "fidelidade", f"{conjunto} ({expr})", _execucoes(consultas),
            numerador=len(medida["so_direto"]) + len(medida["so_derivado"]),
            denominador=len(medida["direto"] | medida["derivado"]),
            valor=medida["divergencia"], limiar=b.limite_divergencia,
            origem=_origem(b, "divergencia_fidelidade"),
            estado="defasado" if defas else "medido", leitura=leitura,
            detalhe=(f"casamento local aproxima a base; execução direta de {expr} em "
                     f"{sigla}" + ("; " + "; ".join(f"{s} {e} ({m})" for s, e, m in defas)
                                   if defas else "")),
            defasagens=defas))
    return registros


def _fracao_cega(b, sigla, validas):
    conjunto = f"registros da exportação da executada em {sigla}"
    consultas = _consultas(validas, sigla, b.executada)
    if not consultas:
        return [_nao_medido(sigla, "fracao_cega", conjunto,
                            f"sem execução de {b.executada} registrada em {sigla}")]
    sem = _sem_exportacao(b, consultas)
    if sem:
        return [_registro(sigla, "fracao_cega", conjunto, _execucoes(consultas),
                          estado=sem["estado"], motivo=sem["motivo"])]
    regs = _unicos(_leitura_de(b, consultas).registros(saida=_quieto))
    if not regs:
        return [_nao_medido(sigla, "fracao_cega", conjunto,
                            "exportação da executada sem registros")]
    sem_resumo = [r for r in regs if not (r.get("resumo") or "").strip()]
    sem_palavras = [r for r in regs if not (r.get("palavras_chave") or "").strip()]
    cegos = [r for r in regs if not (r.get("resumo") or "").strip()
             and not (r.get("palavras_chave") or "").strip()]
    valor = len(cegos) / len(regs) if regs else None
    defas = defasadas(b, consultas)
    uso = _uso(b, "fracao_cega")
    leitura = ("defasado: a execução registrada difere do texto vigente; não se compara ao "
               "limiar" if defas else
               f"uso declarado na tabela: {uso}" if uso
               else "uso não declarado no protocolo")
    detalhe = (f"sem resumo: {len(sem_resumo)}; sem palavras-chave: {len(sem_palavras)}; "
               f"sem os dois: {len(cegos)}")
    if defas:
        detalhe += "; " + "; ".join(f"{s} {e} ({m})" for s, e, m in defas)
    return [_registro(
        sigla, "fracao_cega", conjunto, _execucoes(consultas), numerador=len(cegos),
        denominador=len(regs), valor=valor, limiar=b.d["parametros"]["fracao_cega"]["valor"],
        origem=_origem(b, "fracao_cega"), estado="defasado" if defas else "medido",
        leitura=leitura, detalhe=detalhe, defasagens=defas)]


def _integridade(b, sigla, validas):
    registros = []
    consultas = _consultas(validas, sigla)
    if not consultas:
        return [_nao_medido(sigla, "integridade", f"execuções registradas em {sigla}",
                            f"sem execução registrada em {sigla}")]
    sem = _sem_exportacao(b, consultas)
    if sem:
        return [_registro(sigla, "integridade", f"execuções registradas em {sigla}",
                          _execucoes(consultas), estado=sem["estado"],
                          motivo=sem["motivo"])]
    retornos = [c for c in consultas if c.get("retorno_declarado") is not None]
    divergentes = [c for c in retornos
                   if int(c.get("retorno_declarado") or 0) != int(c.get("registros_lidos") or 0)]
    detalhe = "; ".join(
        f"{c['execucao']}: retorno {c.get('retorno_declarado')} × lidos "
        f"{c.get('registros_lidos')}"
        + (f" — justificativa: {c.get('justificativa_divergencia')}"
           if c.get("justificativa_divergencia") else "")
        for c in divergentes)
    if not retornos:
        registros.append(_nao_medido(
            sigla, "integridade", f"retorno exibido × registros lidos em {sigla}",
            "nenhuma execução com retorno declarado"))
    else:
        registros.append(_registro(
            sigla, "integridade", f"retorno exibido × registros lidos em {sigla}",
            _execucoes(consultas), numerador=len(retornos) - len(divergentes),
            denominador=len(retornos),
            valor=(len(retornos) - len(divergentes)) / len(retornos), estado="medido",
            leitura=("retorno confere com os registros lidos" if not divergentes
                     else "retorno diverge dos registros lidos"),
            detalhe=detalhe))

    exec_regs = _registros_unicos(b, sigla, b.executada, validas)
    controle_regs = _registros_unicos(b, sigla, b.controle, validas)
    if exec_regs is None:
        registros.append(_nao_medido(
            sigla, "integridade", f"{EXECUTADA_CONTIDA_CONTROLE} em {sigla}",
            f"sem execução de {b.executada} registrada"))
    elif controle_regs is None:
        registros.append(_nao_medido(
            sigla, "integridade", f"{EXECUTADA_CONTIDA_CONTROLE} em {sigla}",
            f"sem execução de {b.controle} registrada"))
    else:
        exec_chaves, controle_chaves = _conjunto(exec_regs), _conjunto(controle_regs)
        fora = sorted(exec_chaves - controle_chaves)
        registros.append(_registro(
            sigla, "integridade", f"{EXECUTADA_CONTIDA_CONTROLE} em {sigla}",
            _execucoes(_consultas(validas, sigla, b.executada)
                       + _consultas(validas, sigla, b.controle)),
            numerador=len(exec_chaves) - len(fora), denominador=len(exec_chaves),
            valor=((len(exec_chaves) - len(fora)) / len(exec_chaves))
            if exec_chaves else None, estado="medido",
            leitura=("relação verificada" if not fora else
                     f"relação violada: {len(fora)} registro(s) fora, {fora[:5]}"),
            detalhe="; ".join(fora)))

    for expr in sorted(b.derivaveis):
        diretas = _consultas(validas, sigla, expr)
        if not diretas or exec_regs is None:
            registros.append(_nao_medido(
                sigla, "integridade", f"{expr} ⊆ {b.executada} em {sigla}",
                "derivada localmente"))
            continue
        diretos = _conjunto(_registros_unicos(b, sigla, expr, validas) or [])
        if not diretos:
            registros.append(_nao_medido(
                sigla, "integridade", f"{expr} ⊆ {b.executada} em {sigla}",
                f"exportação direta de {expr} sem registros"))
            continue
        exec_chaves = _conjunto(exec_regs)
        fora = sorted(diretos - exec_chaves)
        registros.append(_registro(
            sigla, "integridade", f"{expr} ⊆ {b.executada} em {sigla}",
            _execucoes(diretas + _consultas(validas, sigla, b.executada)),
            numerador=len(diretos) - len(fora), denominador=len(diretos),
            valor=(len(diretos) - len(fora)) / len(diretos), estado="medido",
            leitura=("relação verificada" if not fora else
                     f"relação violada: {len(fora)} registro(s) fora, {fora[:5]}"),
            detalhe="; ".join(fora)))
    return registros


INDICADORES = ("recuperacao_sementes", "calibracao", "sensibilidade", "fracao_elegivel",
               "lacuna_representacao", "fracao_cega", "fidelidade", "integridade")
# Indicadores só da união, sem cálculo por base.
INDICADORES_UNIAO = ("volume_filtragem",)
_FUNCOES = {
    "recuperacao_sementes": _recuperacao_base,
    "calibracao": _calibracao,
    "sensibilidade": _sensibilidade,
    "fracao_elegivel": _fracao_elegivel,
    "lacuna_representacao": _lacuna,
    "fracao_cega": _fracao_cega,
    "fidelidade": _fidelidade,
    "integridade": _integridade,
}


def calcula(b, sigla=None, apenas=None):
    """Lista de registros de indicador, por base (na ordem da tabela) e a união.

    Com `sigla`, só aquela base; com `apenas`, só os indicadores nomeados (o dossiê pede um
    de cada vez). O cálculo não imprime. A execução selecionada vem da versão ativa do
    registro; a exportação ausente no cache é defasagem registrada, não DADOS.
    """
    nomes = list(apenas or INDICADORES + INDICADORES_UNIAO)
    por_base = [n for n in nomes if n in _FUNCOES]
    da_uniao = sigla is None and any(n in nomes for n in ("recuperacao_sementes",
                                                           "volume_filtragem"))
    todas = b.registro.consultas()
    ativas, _, _, sem_ativa = versao_ativa(todas)
    exige_ativa(sem_ativa)
    validas = ativas
    bases = [base for base in b.d["bases"] if sigla is None or base["sigla"] == sigla]
    registros, regs_por_base, execucoes, faltam, consultas_uniao = [], {}, [], [], []
    for base in bases:
        s = base["sigla"]
        if da_uniao:
            consultas = _consultas(validas, s, b.executada)
            if consultas:
                regs_por_base[s] = (_registros_unicos(b, s, b.executada, validas)
                                    or [])
                execucoes += _execucoes(consultas)
                consultas_uniao += consultas
            else:
                regs_por_base[s] = []
                faltam.append(s)
        for nome in por_base:
            registros += _FUNCOES[nome](b, s, validas)
    if da_uniao:
        rec = _recuperacao_uniao(b, regs_por_base, execucoes, faltam, consultas_uniao)
        if "recuperacao_sementes" in nomes:
            registros += rec
        if "volume_filtragem" in nomes:
            registros += _volume_uniao(b, regs_por_base, execucoes, faltam,
                                       consultas_uniao, rec[0])
    return registros


# ------------------------------------------------------------------------- relatório
def leitura_faixa(valor, baixo, alto):
    """A leitura da faixa de sensibilidade pela estimativa, sem intervalo.

    Abaixo do limite inferior, manter; acima do superior, reconsiderar; dentro, inconclusivo.
    A comparação é estrita: o valor no limite fica inconclusivo.
    """
    if valor is None:
        return "não medido: amostra vazia"
    if valor < baixo:
        return f"a regra indica manter a EB4 ({valor:.1%} < {baixo:.0%})"
    if valor > alto:
        return f"a regra indica reconsiderar a EB4 ({valor:.1%} > {alto:.0%})"
    return (f"inconclusivo: {valor:.1%} na faixa {baixo:.0%}–{alto:.0%}; requer análise "
            f"qualitativa dos elegíveis, das razões de não recuperação e da viabilidade de "
            f"ampliar a EB4")


def _pct(valor):
    return "—" if valor is None else f"{valor:.1%}"


def _linha(registro):
    valor = _pct(registro["valor"])
    if registro["numerador"] is not None and registro["denominador"]:
        valor = (f"{registro['numerador']}/{registro['denominador']} = {valor}")
    elif not registro["denominador"]:
        valor = "—"
    limiar = "—"
    if registro["indicador"] == "volume_filtragem" and registro["denominador"]:
        # Volume contra capacidade: contagem de registros, não proporção.
        valor = (f"{registro['numerador']} registros de {registro['denominador']} "
                 f"(`capacidade_filtragem`)")
        limiar = f"{registro['limiar']} registros [{registro['origem']}]"
    elif registro["limiar"] is not None:
        if isinstance(registro["limiar"], list):
            limiar = " a ".join(_pct(x) for x in registro["limiar"])
        else:
            limiar = _pct(registro["limiar"])
        if registro["origem"]:
            limiar += f" [{registro['origem']}]"
    elif registro["faixa"] is not None:
        limiar = "faixa " + " a ".join(_pct(x) for x in registro["faixa"])
        if registro["origem"]:
            limiar += f" [{registro['origem']}]"
    execs = ", ".join(f"{e['id']} ({e['data_hora'] or 'sem data'})"
                      for e in registro["execucoes"]) or "—"
    partes = [f"- **{registro['indicador']}** — {registro['conjunto']}",
              f"  - execuções: {execs}",
              f"  - valor: {valor}",
              f"  - limiar: {limiar}",
              f"  - estado: {registro['estado']}"]
    if registro["leitura"]:
        partes.append(f"  - leitura: {registro['leitura']}")
    if registro["motivo"]:
        partes.append(f"  - motivo: {registro['motivo']}")
    if registro["detalhe"]:
        partes.append(f"  - detalhe: {registro['detalhe']}")
    return partes


def texto_relatorio(b, registros):
    """Relatório em Markdown: uma seção por base, a união e os não medidos."""
    agora = datetime.datetime.now().isoformat(timespec="seconds")
    z = b.d["zotero"]
    from ..integracoes.zotero.copia import origem_das_sementes                          # noqa: PLC0415
    linhas = ["# Indicadores de qualidade da busca", "",
              f"- cálculo: {agora}",
              f"- sementes: {origem_das_sementes(z)}"]
    conferidas = bibliotecas_conferidas(b.ctx)
    for biblioteca, info in sorted(conferidas.items()):
        linhas.append(f"- Zotero {biblioteca}: versão {info['versao']}, conferida em "
                      f"{info['conferida_em']}")
    linhas += ["- protocolo: " + ", ".join(b.ctx.caminhos_do_protocolo.values()), ""]
    nomes = [base["sigla"] for base in b.d["bases"]]
    for nome in nomes + [None]:
        secao = registros if nome is None else [r for r in registros if r["base"] == nome]
        if nome is None:
            secao = [r for r in registros if r["base"] is None]
            titulo = "União"
        else:
            titulo = next(base["nome"] for base in b.d["bases"] if base["sigla"] == nome)
        medidos = [r for r in secao if r["estado"] != "nao_medido"]
        nao_medidos = [r for r in secao if r["estado"] == "nao_medido"]
        if not medidos and not nao_medidos:
            continue
        linhas += [f"## {titulo}", ""]
        if not medidos:
            linhas += ["Nenhum indicador medido nesta seção; o motivo está em "
                       "\"Não medido\".", ""]
        for r in medidos:
            linhas += _linha(r) + [""]
    faltando = [r for r in registros if r["estado"] == "nao_medido"]
    linhas += ["## Não medido", ""]
    if not faltando:
        linhas.append("Nenhum indicador ficou sem medição.")
    for r in faltando:
        onde = r["base"] or "união"
        linhas.append(f"- {onde} — {r['indicador']} — {r['conjunto']}: "
                      f"{r['motivo'] or 'sem dado'}")
    linhas += ["", f"A fração elegível vale dentro da {C.EXPRESSAO_CONTROLE}: estima a fração elegível da "
                   "perda EB5 − EB4 e não mede a perda de elegíveis fora de STR1 AND STR2; "
                   "para a perda total, é no máximo um limite inferior.",
               f"A lacuna de representação vale dentro da {C.EXPRESSAO_CONTROLE} e da literatura alcançada: "
               f"mede a amostra classificada e não registros fora da {C.EXPRESSAO_CONTROLE}.", "",
               "O relatório não decide: repete a leitura da regra do protocolo. A "
               "decisão é do pesquisador.", ""]
    return "\n".join(linhas)


def _leituras_do_relatorio(b, sigla=None):
    """As `Leitura` das expressões que o relatório lê: a executada, a expressão de controle e
    as deriváveis, em cada base (ou só na `sigla`)."""
    leituras = []
    for base in b.d["bases"]:
        s = base["sigla"]
        if sigla is not None and s != sigla:
            continue
        vistos = set()
        for expr in (b.executada, b.controle, *sorted(b.derivaveis)):
            if expr in vistos:
                continue
            vistos.add(expr)
            leituras.append(b.registro.leitura(s, expr))
    return leituras


def cmd_indicadores(ctx, a=None):
    b = Busca(ctx, conferir=True, force=getattr(a, "rebaixar", False) if a else False)
    sigla = getattr(a, "base", None) if a is not None else None
    if sigla:
        _, sigla = b.exige_bd(sigla)
    relata_defasagens(une_defasagens(_leituras_do_relatorio(b, sigla)))
    registros = calcula(b, sigla)
    if getattr(a, "json", False):
        relata_status(ctx, saida=lambda linha: print(linha, file=sys.stderr))
    else:
        relata_status(ctx)
    texto = texto_relatorio(b, registros)
    caminho = b.config.saida("indicadores")
    grava(caminho, texto)
    if getattr(a, "json", False):
        print(json.dumps(registros, ensure_ascii=False, indent=2, default=str))
    else:
        print(texto)
        print(f"Relatório gravado em {caminho}.")
    return 0


def cmd_medir(ctx, a=None):
    """`indicadores medir`: com `--recuperacao`, `--fidelidade` ou `--sensibilidade`, o
    indicador do atributo escolhido."""
    if getattr(a, "recuperacao", False):
        from .recuperacao import cmd_recuperacao                      # noqa: PLC0415
        return cmd_recuperacao(ctx, a)
    if getattr(a, "fidelidade", False):
        from .fidelidade import cmd_fidelidade                         # noqa: PLC0415
        return cmd_fidelidade(ctx, a)
    from .sensibilidade import cmd_sensibilidade                       # noqa: PLC0415
    return cmd_sensibilidade(ctx, a)


def cmd_diagnosticar(ctx, a=None):
    """`indicadores diagnosticar`: com `--recuperacao`, a anatomia da perda; com
    `--sensibilidade`, a análise da amostra classificada."""
    if getattr(a, "recuperacao", False):
        from .anatomia import cmd_diagnosticar as diagnostica_perda  # noqa: PLC0415
        return diagnostica_perda(ctx, a)
    from .simulacao import cmd_diagnosticar as diagnostica_amostra  # noqa: PLC0415
    return diagnostica_amostra(ctx, a)
