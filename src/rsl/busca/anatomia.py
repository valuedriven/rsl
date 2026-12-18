"""Anatomia da perda: por que a base não devolveu cada semente esperada.

A consulta de cada nível é montada da mesma composição que gerou as consultas executadas:
(1) só os DOIs das sementes diagnosticadas; (2) mais as cláusulas de filtro; (3) mais a
a expressão de controle sem proximidade; (4) mais a expressão de controle; (5) mais a executada. O nível cuja expressão tem
execução registrada é lido da exportação, filtrado pelos DOIs, e não se submete. A causa de
cada semente é o primeiro nível em que o DOI dela desaparece.

A submissão é manual, no navegador do pesquisador (AGENTS.md §9). Este módulo só monta o
roteiro, lê as exportações que ele trouxer e atribui a causa.
"""

import csv
import datetime
import io
import pathlib
import re

from .. import achados
from ..dominio.comum import normaliza
from ..arquivos import grava
from ..erros import DadosInvalidos, Reprovado, Uso
from ..adaptadores import da_base, grupo_de_dois
from ..saida import Saida
from . import Busca
from .copias import relata_status
from .recuperacao import casa_sementes
from ..adaptadores import le_exportacao
from .registro import relata_defasagens, une_defasagens

CAUSA_NAO_INDEXADA = "não indexada"
CAUSA_FILTRO = "filtro"
CAUSA_ANCORAS = "âncoras"
CAUSA_PROXIMIDADE = "proximidade"
CAUSA_EXCLUSAO = "exclusão"
CAUSA_FACETA = "faceta não âncora"
CAUSA_PRESENTE = "presente na executada"
CAUSAS = (CAUSA_NAO_INDEXADA, CAUSA_FILTRO, CAUSA_ANCORAS, CAUSA_PROXIMIDADE,
          CAUSA_EXCLUSAO, CAUSA_FACETA)
NIVEL_EXCLUSAO = "X"


def _ordem_nivel(nivel):
    """Chave de ordenação dos níveis: o `X` fica entre o 4 e o 5."""
    return 4.5 if nivel == NIVEL_EXCLUSAO else float(nivel)


def selecao(b, sigla, sementes=None, leitura=None):
    """Sementes perdidas na base: as esperadas que a executada DESTA base não recupera por
    título exato, separadas entre as que têm DOI (diagnosticáveis) e as que não têm.

    O casamento é feito sobre todos os registros da executada na base, e não sobre os
    registros únicos do corpus: no corpus, a semente recuperada só em outra base contaria
    como recuperada aqui, e a cópia desta base, marcada como duplicata, sumiria. A leitura
    vem da `Leitura` (as últimas informações disponíveis, com a defasagem registrada)."""
    sementes = b.d["sementes"] if sementes is None else sementes
    esperadas = [s for s in sementes if sigla in s["bases"]]
    leitura = leitura or b.registro.leitura(sigla, b.executada)
    if not leitura.execucoes:
        raise DadosInvalidos(f"{sigla}: sem execução registrada de {b.executada} (a "
                             f"executada); sem ela não se sabe que sementes a base perdeu")
    regs = leitura.registros()
    recuperadas = {e["id"] for e, exatas, _ in casa_sementes(esperadas, regs) if exatas}
    perdidas = [s for s in esperadas if s["id"] not in recuperadas]
    com_doi = [s for s in perdidas if normaliza(s.get("doi"))]
    sem_doi = [s for s in perdidas if not normaliza(s.get("doi"))]
    return {"esperadas": esperadas, "recuperadas": sorted(recuperadas),
            "diagnosticaveis": com_doi, "sem_doi": sem_doi}


def filtros_de_interface(fonte):
    """Critérios de destino `interface`: o filtro a aplicar na página, com o rótulo."""
    return [{"rotulo": c["rotulo"], "como": c.get("como", "")}
            for c in fonte["dado"]["criterios"] if c["destino"] == "interface"]


def monta_niveis(b, sigla, sementes):
    """(fonte, composição, níveis) do diagnóstico, na ordem cumulativa.

    Cada nível é {nivel, texto, expressao, texto_expressao, rotulo}: `expressao` é o
    identificador da expressão cuja execução registrada pode ser lida, ou None quando o nível
    se submete; `texto_expressao`, o texto vigente dela, que a execução registrada tem de
    trazer para ser lida.
    Base sem `[composicao] doi` ou com a expressão de controle/executada particionada reprova.
    """
    base = da_base(b.ctx, b.d, sigla)
    fonte, comp = base.fonte, base.composicao
    modelo = fonte.get("doi")
    if not modelo:
        raise Reprovado(
            f"{sigla}: a fonte não declara `[composicao] doi`; sem o modelo da "
            f"restrição a um DOI a perda não se diagnostica "
            f"(`{fonte['arquivo']}`)",
            acao=achados.ORIENTACAO[achados.FONTE_DA_BASE]([sigla], b.config))
    dois = grupo_de_dois(modelo, sementes)[0]
    niveis = [{"nivel": 1, "texto": dois, "expressao": None, "rotulo": "só os DOIs"}]

    filtros = list(comp.clausulas)
    texto2 = dois + ("" if not filtros else " AND " + " AND ".join(filtros))
    niveis.append({"nivel": 2, "texto": texto2, "expressao": None,
                   "rotulo": "mais as cláusulas de filtro"})

    tem_exclusao = bool(getattr(comp, "exclusao", None))
    controle = comp.texto_da_expressao(b.controle)
    controle_sem = (comp.texto_da_expressao(b.controle, sem_exclusao=True)
                    if tem_exclusao else controle)
    executada = comp.texto_da_expressao(b.executada)
    if fonte["proximidade"] is not None:
        sem = comp.texto_da_expressao(b.controle, sem_proximidade=True)
        sem_sem = (comp.texto_da_expressao(b.controle, sem_proximidade=True,
                                           sem_exclusao=True)
                   if tem_exclusao else sem)
        niveis.append({"nivel": 3, "texto": f"{dois} AND {sem_sem}", "expressao": None,
                       "rotulo": "mais as âncoras, sem proximidade"
                                 + (" e sem exclusão" if tem_exclusao else "")})
        nivel4 = {"nivel": 4, "texto": f"{dois} AND {controle_sem}", "expressao": None,
                  "rotulo": "mais a proximidade"
                            + (" sem exclusão" if tem_exclusao else "")}
        if not tem_exclusao:
            nivel4.update(expressao=b.controle, texto_expressao=controle)
        niveis.append(nivel4)
        if tem_exclusao:
            niveis.append({"nivel": NIVEL_EXCLUSAO, "texto": f"{dois} AND {controle}",
                           "expressao": b.controle, "texto_expressao": controle,
                           "rotulo": "mais a exclusão"})
    else:
        # Sem proximidade, os níveis 3 e 4 coincidem: um só nível de âncoras.
        nivel3 = {"nivel": 3, "texto": f"{dois} AND {controle_sem}", "expressao": None,
                  "rotulo": "mais as âncoras (a base não declara proximidade)"
                            + (" sem exclusão" if tem_exclusao else "")}
        if not tem_exclusao:
            nivel3.update(expressao=b.controle, texto_expressao=controle)
        niveis.append(nivel3)
        if tem_exclusao:
            niveis.append({"nivel": NIVEL_EXCLUSAO, "texto": f"{dois} AND {controle}",
                           "expressao": b.controle, "texto_expressao": controle,
                           "rotulo": "mais a exclusão"})
    niveis.append({"nivel": 5, "texto": f"{dois} AND {executada}", "expressao": b.executada,
                   "texto_expressao": executada, "rotulo": "mais a executada"})
    return fonte, comp, niveis


def leitura_registrada(b, sigla, nivel, leitura):
    """{origem, registros, arquivos, datas} da execução registrada do nível, ou None.

    O nível cuja expressão tem execução registrada é lido com o que há, ainda que a execução
    esteja defasada: a defasagem é registrada no relato, não impede a leitura (D4).
    """
    if nivel["expressao"] is None or not leitura.execucoes:
        return None
    regs = leitura.registros()
    consultas = leitura.execucoes
    return {"origem": ", ".join(c["execucao"] for c in consultas),
            "registros": regs,
            "arquivos": [b.config.relativo(c["exportacao"]) if c.get("exportacao") else "—"
                         for c in consultas],
            "datas": [c.get("data_hora", "") for c in consultas if c.get("data_hora")]}


def dois_dos_registros(regs):
    """Conjunto de DOIs normalizados dos registros."""
    return {normaliza(r.get("doi")) for r in regs if normaliza(r.get("doi"))}


def _milhar(n):
    return f"{n:,}".replace(",", ".")


def roteiro(b, sigla, fonte, niveis, lidos, teto, sementes, sem_doi, motivos=None):
    """Imprime o roteiro sem gravar: sementes, texto de cada nível, origem e chamada."""
    dois = {normaliza(s.get("doi")) for s in sementes}
    print(f"\nANATOMIA DA PERDA — {sigla} ({b.bd_de.get(sigla, '?')})")
    print(f"  Sementes diagnosticadas: {', '.join(s['id'] for s in sementes)}")
    for s in sementes:
        print(f"    {s['id']}: {s['doi']}")
    if sem_doi:
        print(f"  Não diagnosticáveis por DOI (sem DOI no arquivo de sementes): "
              f"{', '.join(s['id'] for s in sem_doi)}")
    interface = filtros_de_interface(fonte)
    for n in niveis:
        lido = lidos.get(n["nivel"])
        if lido:
            quantos = len(dois_dos_registros(lido["registros"]) & dois)
            origem = (f"lido de {lido['origem']}"
                      f"{' em ' + ', '.join(sorted(set(lido['datas']))) if lido['datas'] else ''}"
                      f" ({quantos} de {len(dois)} DOIs encontrados)")
        else:
            motivo = (motivos or {}).get(n["nivel"])
            origem = "a submeter" + (f" ({motivo})" if motivo else "")
        print(f"\n  Nível {n['nivel']} — {n['rotulo']} — {origem} — "
              f"{_milhar(len(n['texto']))} caracteres")
        print(n["texto"])
        if teto is not None and len(n["texto"]) > teto:
            print(f"  AVISO: {_milhar(len(n['texto']))} caracteres, acima do teto de "
                  f"{_milhar(teto)} declarado na fonte; a base pode recusar.")
        if n["nivel"] == 2 and interface:
            print("  Filtros a aplicar na interface (além do texto):")
            for f in interface:
                print(f"    - {f['rotulo']}: {f['como']}")
    submetidos = [n for n in niveis if not lidos.get(n["nivel"])]
    if submetidos:
        print("\n  Para registrar o resultado:")
        partes = ["python3 -m rsl indicadores diagnosticar --recuperacao " + sigla]
        for n in submetidos:
            partes.append(f"    --retorno {n['nivel']} <retorno do nível {n['nivel']}> --exportacao "
                          f"{n['nivel']} <arquivo do nível {n['nivel']}>")
        partes.append("    --data-hora <AAAA-MM-DDTHH:MM>")
        print(" \\\n".join(partes))
        print("  (`--exportacao` só quando o retorno for maior que zero.)")
    else:
        print("\n  Todos os níveis vêm de execução registrada: nada a submeter.")
    print("\n  A submissão é manual, no navegador, com o acesso institucional; uma consulta "
          "por vez, e parada imediata diante de captcha, aviso de atividade atípica ou "
          "bloqueio.")


MAPA_CAUSA = {1: CAUSA_NAO_INDEXADA, 2: CAUSA_FILTRO, 3: CAUSA_ANCORAS,
              4: CAUSA_PROXIMIDADE, NIVEL_EXCLUSAO: CAUSA_EXCLUSAO, 5: CAUSA_FACETA}


def _data(texto):
    try:
        return datetime.datetime.fromisoformat(texto)
    except (TypeError, ValueError):
        raise Uso(f"--data-hora {texto!r} não é ISO 8601 (AAAA-MM-DDTHH:MM)") from None


def _pares(lista, nome, niveis):
    """{nível: valor} de `--retorno`/`--exportacao N VALOR`; o nível é inteiro ou `X`;
    nível repetido ou inexistente sai com USO."""
    saida = {}
    for n, valor in lista:
        if n != NIVEL_EXCLUSAO:
            try:
                n = int(n)
            except (TypeError, ValueError):
                raise Uso(f"--{nome} {n}: o nível é um número inteiro ou "
                          f"{NIVEL_EXCLUSAO}") from None
        if nome == "retorno":
            try:
                valor = int(valor)
            except (TypeError, ValueError):
                raise Uso(f"--{nome} {n} {valor!r}: o retorno é um número "
                          f"inteiro") from None
        if n not in niveis:
            raise Uso(f"--{nome} {n}: só existem os níveis {niveis}")
        if n in saida:
            raise Uso(f"--{nome} {n}: nível repetido")
        saida[n] = valor
    return saida


def _resultados(cfg, sigla, niveis, lidos, retornos, exportacoes, data_hora, sementes):
    """Resultados conferidos dos níveis: {nível: {origem, retorno, arquivo, data_hora,
    registros, dois}}. Falta, sobra ou divergência sai com DADOS; incoerência, REPROVADO."""
    quando = _data(data_hora)
    numeros = [n["nivel"] for n in niveis]
    diagnosticados = {normaliza(s.get("doi")) for s in sementes}
    retornos = _pares(retornos, "retorno", numeros)
    exportacoes = _pares(exportacoes, "exportacao", numeros)
    for n in numeros:
        if n in lidos and (n in retornos or n in exportacoes):
            raise DadosInvalidos(f"nível {n} é lido de {lidos[n]['origem']} e não se "
                                 f"submete; retire `--retorno {n}` e `--exportacao {n}`")
        if n not in lidos and n not in retornos:
            raise DadosInvalidos(f"nível {n} sem --retorno: todo nível submetido exige o "
                                 f"retorno exibido")
    resultados = {}
    for n in niveis:
        numero = n["nivel"]
        if numero in lidos:
            lido = lidos[numero]
            todos = dois_dos_registros(lido["registros"])
            dois = todos & diagnosticados
            resultados[numero] = {
                "nivel": numero, "origem": f"execução {lido['origem']}",
                "retorno": len(dois), "arquivo": "; ".join(lido["arquivos"]),
                "data_hora": "; ".join(lido["datas"]), "registros": lido["registros"],
                "dois": dois}
            continue
        k = retornos[numero]
        if k < 0:
            raise Uso(f"--retorno {numero} {k}: retorno negativo não existe")
        if k == 0 and numero in exportacoes:
            raise DadosInvalidos(f"nível {numero} com retorno 0 e --exportacao "
                                 f"{exportacoes[numero]!r}: retorno zero não tem exportação; "
                                 f"confira o retorno exibido")
        if k > 0 and numero not in exportacoes:
            raise DadosInvalidos(f"nível {numero} com retorno {k} e sem --exportacao: toda "
                                 f"exportação que devolve registro se lê")
        if k > 0:
            arq = pathlib.Path(exportacoes[numero])
            arq = arq if arq.is_absolute() else cfg.raiz / arq
            if not arq.exists():
                raise DadosInvalidos(f"nível {numero}: exportação {exportacoes[numero]!r} "
                                     f"não existe")
            regs = le_exportacao(arq)
            if len(regs) != k:
                raise DadosInvalidos(f"nível {numero}: retorno {k} e {len(regs)} registro(s) "
                                     f"lido(s) de {cfg.relativo(arq)}")
            nome_arq = cfg.relativo(arq)
        else:
            regs, nome_arq = [], ""
        resultados[numero] = {"nivel": numero, "origem": "submetido", "retorno": k,
                              "arquivo": nome_arq, "data_hora": data_hora,
                              "registros": regs, "dois": dois_dos_registros(regs)}
    return resultados, quando


def _acao_submissao(sigla, numero):
    """Ação corretiva de uma submissão de nível incoerente: conferir o roteiro montado."""
    alvo = sigla or "<sigla>"
    return (f"conferir a consulta submetida no nível {numero} de {alvo} contra o roteiro de "
            f"`{achados.CMD} indicadores diagnosticar --recuperacao --base {alvo}` e repetir "
            f"a submissão — a submissão na base é execução do pesquisador")


def confere_coerencia(resultados, sementes, sigla=None):
    """Cada nível só com DOIs diagnosticados e contido no anterior; a violação reprova,
    porque a consulta submetida não foi a montada."""
    diagnosticados = {normaliza(s.get("doi")) for s in sementes}
    anterior = None
    for numero in sorted(resultados, key=_ordem_nivel):
        dois = resultados[numero]["dois"]
        estranhos = sorted(dois - diagnosticados)
        if estranhos:
            raise Reprovado(
                f"nível {numero}: DOI(s) fora das sementes diagnosticadas — "
                f"{', '.join(estranhos)}; a consulta submetida não é a montada",
                acao=_acao_submissao(sigla, numero))
        if anterior is not None:
            reaparecem = sorted((dois - anterior) & diagnosticados)
            if reaparecem:
                raise Reprovado(
                    f"nível {numero}: DOI(s) ausentes do nível anterior e "
                    f"presentes neste — {', '.join(reaparecem)}; a base mudou "
                    f"entre as submissões ou a consulta não é a montada",
                    acao=_acao_submissao(sigla, numero))
        anterior = dois


def _registro_do_doi(resultados, doi):
    """O registro do nível 1 com o DOI, para ler ano, idioma e tipo documental."""
    for r in resultados[min(resultados, key=_ordem_nivel)]["registros"]:
        if normaliza(r.get("doi")) == doi:
            return r
    return {}


def atribui(resultados, sementes, quando, datas_lidas):
    """Uma linha por semente: presença em cada nível, causa e observação.

    A causa é o primeiro nível em que o DOI da semente desaparece; presente em todos, a
    semente já está na executada e o casamento por título da recuperação falhou.
    """
    numeros = sorted(resultados, key=_ordem_nivel)
    linhas = []
    for s in sementes:
        doi = normaliza(s.get("doi"))
        presenca = {n: doi in resultados[n]["dois"] for n in numeros}
        if all(presenca.values()):
            causa = CAUSA_PRESENTE
            obs = ("divergência com o casamento por título da recuperação: o DOI está na "
                   "executada")
        else:
            primeiro = next(n for n in numeros if not presenca[n])
            causa = MAPA_CAUSA[primeiro]
            if causa == CAUSA_NAO_INDEXADA:
                obs = ("sugere que a base não indexa a semente: conferir o campo `bases` do "
                       "arquivo de sementes (o comando não o altera)")
            elif causa == CAUSA_FILTRO:
                reg = _registro_do_doi(resultados, doi)
                partes = [f"{k}: {reg.get(k)}" for k in ("ano", "idioma", "tipo")
                          if reg.get(k)]
                obs = ("identificar o critério que a exclui — "
                       + (", ".join(partes) if partes else "exportação sem ano, idioma ou tipo"))
            elif causa == CAUSA_EXCLUSAO:
                obs = ("sugere rever os termos de `[excluidos]`: a exclusão retira a semente "
                       "da consulta (o comando não os altera)")
            elif causa == CAUSA_PROXIMIDADE:
                obs = ""
            elif causa == CAUSA_FACETA:
                obs = ""
            else:
                obs = ""
        datas = {d[:10] for d in datas_lidas if d}
        if causa == CAUSA_PROXIMIDADE and datas and quando.date().isoformat() not in datas:
            obs = (obs + "; " if obs else "") + (
                f"a conferir: a execução lida é de {', '.join(sorted(datas))} e a submissão "
                f"de {quando.date().isoformat()}; a base pode ter indexado o estudo depois")
        linhas.append({"semente": s["id"], "doi": s.get("doi", ""), "presenca": presenca,
                       "causa": causa, "observacao": obs})
    return linhas


def _grava(b, sigla, niveis, resultados, linhas):
    """Grava `[saidas] anatomia` e `[saidas] anatomia_consultas`."""
    numeros = sorted(resultados, key=_ordem_nivel)
    rel = b.config.saida("anatomia", base=sigla)
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter=";")
    w.writerow(["semente", "doi"] + [f"nivel_{n}" for n in numeros]
               + ["causa", "observacao"])
    for linha in linhas:
        w.writerow([linha["semente"], linha["doi"]]
                   + ["sim" if linha["presenca"][n] else "" for n in numeros]
                   + [linha["causa"], linha["observacao"]])
    grava(rel, buf.getvalue(), encoding="utf-8-sig")
    cons = b.config.saida("anatomia_consultas", base=sigla)
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter=";")
    w.writerow(["nivel", "texto", "origem", "retorno", "arquivo", "data_hora"])
    for n in numeros:
        r = resultados[n]
        w.writerow([n, next(x["texto"] for x in niveis if x["nivel"] == n),
                    r["origem"], r["retorno"], r["arquivo"], r["data_hora"]])
    grava(cons, buf.getvalue(), encoding="utf-8-sig")
    return rel, cons


def diagnosticar(b, base, retornos=(), exportacoes=(), data_hora=None, sementes=None):
    """Roteiro (sem resultado) ou resultado do diagnóstico da perda numa base."""
    bd, sigla = b.exige_bd(base)
    leitura_exec = b.registro.leitura(sigla, b.executada)
    sel = selecao(b, sigla, sementes, leitura=leitura_exec)
    if not sel["diagnosticaveis"]:
        if sel["sem_doi"]:
            print(f"Não diagnosticáveis por DOI (sem DOI no arquivo de sementes): "
                  f"{', '.join(s['id'] for s in sel['sem_doi'])}")
        print(f"Nenhuma perda a diagnosticar em {sigla} ({bd}): todas as sementes esperadas "
              f"nesta base foram recuperadas por título exato.")
        return Saida.OK
    fonte, comp, niveis = monta_niveis(b, sigla, sel["diagnosticaveis"])
    lidos = {}
    leituras = [leitura_exec]
    for n in niveis:
        if n["expressao"] is None:
            continue
        if n["expressao"] == b.executada:
            leitura = leitura_exec
        else:
            leitura = b.registro.leitura(sigla, n["expressao"])
            leituras.append(leitura)
        lido = leitura_registrada(b, sigla, n, leitura)
        if lido:
            lidos[n["nivel"]] = lido
    relata_defasagens(une_defasagens(leituras))
    if not retornos and not exportacoes and not data_hora:
        roteiro(b, sigla, fonte, niveis, lidos, fonte["teto"], sel["diagnosticaveis"],
                sel["sem_doi"], {})
        return Saida.OK
    if not data_hora:
        raise DadosInvalidos("falta --data-hora: com resultado, a data e a hora da "
                             "submissão são obrigatórias, ISO 8601")
    resultados, quando = _resultados(b.config, sigla, niveis, lidos, retornos, exportacoes,
                                     data_hora, sel["diagnosticaveis"])
    confere_coerencia(resultados, sel["diagnosticaveis"], sigla)
    datas = sorted({d for r in resultados.values() if r["origem"].startswith("execução")
                    for d in r["data_hora"].split("; ") if d})
    linhas = atribui(resultados, sel["diagnosticaveis"], quando, datas)
    rel, cons = _grava(b, sigla, niveis, resultados, linhas)
    print(f"\nANATOMIA DA PERDA — {sigla} ({bd})")
    for linha in linhas:
        print(f"  {linha['semente']:>4}  {linha['causa']:<22} {linha['observacao']}")
    if datas and quando.date().isoformat() not in {d[:10] for d in datas}:
        print(f"\n  AVISO: execuções lidas de {', '.join(sorted({d[:10] for d in datas}))}; "
              f"submissão de {quando.date().isoformat()}. A base pode ter mudado entre elas.")
    print(f"\n  Sementes por causa: "
          + "; ".join(f"{c}: {sum(1 for x in linhas if x['causa'] == c)}"
                      for c in CAUSAS + (CAUSA_PRESENTE,)
                      if any(x["causa"] == c for x in linhas)))
    print(f"  Resultado em {b.config.relativo(rel)}; consultas em {b.config.relativo(cons)}.")
    return Saida.OK


def cmd_diagnosticar(ctx, a):
    b = Busca(ctx, force=getattr(a, "rebaixar", False))
    codigo = diagnosticar(b, a.base, a.retorno or (), a.exportacao or (), a.data_hora)
    relata_status(ctx)
    return codigo
