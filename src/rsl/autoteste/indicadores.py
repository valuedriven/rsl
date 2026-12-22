"""Autoteste do relatório de indicadores: um cálculo, um registro por indicador, a união, a
marca de defasagem, a leitura da faixa pela estimativa e a ausência de rede.

O ensaio `_sintetico` usa exportações sintéticas, a semente indexada na base e uma amostra
classificada: roda mesmo sem as execuções correntes e fixa o valor esperado de cada
indicador, a união parcial, a amostra parcial, a defasagem, a remoção de cada cálculo e a
exportação lida do cache depois de apagada a base. Os casos seguintes usam os dados
correntes;
sem exportação registrada, só eles não rodam e o autoteste sai PARCIAL. Cada caso que
depende de uma marca prova que ela é necessária: desligada a marca, o caso falha.
"""

import copy
import contextlib
import io
import json
import pathlib
import tempfile
import urllib.error

from ..dominio import comum as C
from ..integracoes.memoria import CHAVE_SINTETICA, sem_rede
from ..integracoes.zotero import cliente as ZC
from ..busca import Busca
from ..busca import indicadores as I
from ..busca import registro as RG
from ..busca import sensibilidade as S
from ..dominio.expressoes import I_EB, satisfaz_em
from ..dominio.termos import FACETA_EXCLUIDOS
from ..busca.derivacao import carrega_facetas, facetas_atingidas
from ..contexto import Contexto
from ..erros import DadosInvalidos, ErroRSL, Reprovado
from ..arquivos import le_toml
from ..memo import Memo
from ..adaptadores import I_EX, da_base
from ..saida import Saida
from ..integracoes.zotero import copia as ZP
from .busca import (_SemResposta, _base_que_compoe, _cenario_sintetico, _em_cache,
                    _ris, _ris_sim, _roda_analise, _titulo_que_satisfaz)
from .fontes import com_registro, contexto_com_exclusao_e_negacao
from . import ident
from . import dado_protocolo as DP, resultado


def _calcula(b):
    return I.calcula(b)


# ---------------------------------------------------------------- ensaio sintético
def _texto_da_direta(comp, expressao):
    """Texto da execução direta de complementar: o vigente da expressão na base; sem consulta
    no procedimento (o piloto de fidelidade não a prevê), um texto fixo do ensaio."""
    try:
        return comp.texto_da_expressao(expressao)
    except Reprovado:
        return f"texto de ensaio da execução direta de {expressao}"


def _fora_do_documento(texto, nome, documento, margem=25):
    """[trecho] de cada ocorrência de `nome` em `texto` cujo entorno não está em `documento`:
    a ocorrência que não é transcrição do documento."""
    fora, i = [], texto.find(nome)
    while i >= 0:
        trecho = texto[max(0, i - margem):i + len(nome) + margem]
        if trecho not in documento:
            fora.append(trecho)
        i = texto.find(nome, i + len(nome))
    return fora


def _ajuda_de_todos_os_comandos():
    """O texto da ajuda de todos os subcomandos, do parser real, montado agora."""
    import argparse                                                # noqa: PLC0415
    from .. import __main__ as M                                   # noqa: PLC0415

    def percorre(p):
        yield p.format_help()
        for a in p._actions:
            if isinstance(a, argparse._SubParsersAction):
                for filho in a.choices.values():
                    yield from percorre(filho)
    ap, _ = M._parser()
    return "\n".join(percorre(ap))


def _sintetico(ctx, g):
    """Relatório sobre exportações, sementes e amostra sintéticas: um valor esperado por
    indicador, a união parcial, a defasagem e a remoção de cada cálculo.

    A base é a primeira cuja composição se lê; os registros são montados com o vocabulário
    dela, para que a calibração e a fidelidade tenham valores controlados. O ensaio não usa
    os dados correntes: roda também quando eles faltam.
    """
    b0 = Busca(ctx)
    motivos = []
    for base in b0.d["bases"]:
        sigla = base["sigla"]
        try:
            comp = da_base(ctx, b0.d, sigla).composicao
            vocab = carrega_facetas(b0, [sigla])[sigla]
            break
        except ErroRSL as e:
            motivos.append(f"{sigla}: {str(e)[:60]}")
    else:
        g.nao_executa("ensaio sintético: nenhuma base com composição legível — "
                      + "; ".join(motivos), quantos=31)
        return

    titulo2 = _titulo_que_satisfaz(b0, sigla, I._expr_calibracao(b0), vocab)
    if not titulo2:
        g.nao_executa(f"ensaio sintético: {sigla} sem termo em todos os grupos", quantos=31)
        return
    semente = next(e for e in b0.d["sementes"] if sigla in e["bases"])
    sementes_base = sum(1 for e in b0.d["sementes"] if sigla in e["bases"])
    fidelidade = sorted(set(b0.derivaveis) - {I._expr_calibracao(b0)})[0]
    reg_semente = {"titulo": semente["titulo"], "resumo": "", "palavras_chave": "",
                   "base": sigla}
    fac_semente = facetas_atingidas(reg_semente, {sigla: vocab})
    semente_em_calibracao = satisfaz_em(b0.grupos, I._expr_calibracao(b0), fac_semente)
    semente_em_fidelidade = satisfaz_em(b0.grupos, fidelidade, fac_semente)
    calibracao_esperada = 1 + int(semente_em_calibracao)
    # Perda da restrição esperada: os registros da geral fora de toda complementar, pela
    # pertinência independente do casamento local (a semente casa pelo título).
    perda_esperada = 1 + int(not any(satisfaz_em(b0.grupos, c, fac_semente)
                                     for c in b0.complementares))
    bd = b0.bd_de[sigla]
    rec2_doi = "10.0000/autoteste.indicador.rec2"
    perda_doi = "10.0000/autoteste.indicador.perda1"
    ano = b0.ano_min
    # Registro da geral que nenhuma complementar alcança: só as âncoras, sem prática nem
    # fator. O que uma complementar alcança fica fora da perda.
    titulo_ancoras = _titulo_que_satisfaz(b0, sigla, b0.geral, vocab)
    titulo_perda = f"{titulo_ancoras} registro da perda do autoteste"
    fac_perda = facetas_atingidas({"titulo": titulo_perda, "resumo": "", "palavras_chave": "",
                                   "base": sigla}, {sigla: vocab})
    if titulo_ancoras is None or any(satisfaz_em(b0.grupos, c, fac_perda)
                                     for c in b0.complementares):
        g.nao_executa(f"ensaio sintético: {sigla} sem registro que satisfaça só a geral",
                      quantos=31)
        return
    registros = [
        {"titulo": semente["titulo"], "ano": str(ano), "doi": semente["doi"]},
        {"titulo": titulo2, "ano": str(ano + 1), "doi": rec2_doi},
        {"titulo": titulo_perda, "ano": str(ano + 2), "doi": perda_doi},
    ]
    ids = [f["id"] for f in b0.d["facetas"]]
    ancoras = b0.ancoras
    pratica_doi = "10.0000/autoteste.indicador.pratica"
    # Duas entradas completas: a da perda só com as âncoras `true` (lacuna) e a outra com
    # todas as facetas `true` (não lacuna). A terceira, sem facetas, prova a classificação
    # parcial.
    amostra = [
        {"elegivel": "no",
         "facetas": {fid: fid in ancoras for fid in ids}, "nota": "",
         "titulo": titulo_perda, "ano": ano + 2, "doi": perda_doi},
        {"elegivel": "yes",
         "facetas": {fid: True for fid in ids}, "nota": "",
         "titulo": titulo_perda + " com prática", "ano": ano + 2, "doi": pratica_doi},
    ]

    def risco(linhas):
        return _ris_sim((r["titulo"], r["ano"], r["doi"], "kw", "resumo")
                        if r["titulo"] == titulo2
                        else (r["titulo"], r["ano"], r["doi"], "", "")
                        for r in linhas)

    with tempfile.TemporaryDirectory() as tmp:
        pasta = pathlib.Path(tmp)
        # Só a geral se exporta: a perda sai da exportação dela.
        geral = registros
        # A execução direta entra na divergência simétrica: se a semente já casa a
        # expressão derivada, a direta traz só o segundo registro; se não casa, traz os dois.
        direta = [registros[1]] if semente_em_fidelidade else registros[:2]
        for nome, linhas in (("geral.ris", geral), ("direta.ris", direta)):
            (pasta / nome).write_text(risco(linhas), encoding="utf-8")
        registro = {"bases": {bd: {"base": sigla, "execucoes": [
            {"id": ident(I_EX, 1), "expressao": b0.geral,
             "texto": comp.texto_da_expressao(b0.geral),
             "filtros": {}, "data_hora": "2026-01-01T10:00",
             "retorno": len(geral), "registros_lidos": len(geral),
             "colecao_zotero": "AUTOCOL1", "duplicatas_removidas": 0,
             "status": "valida", "arquivo": str(pasta / "geral.ris")},
            {"id": ident(I_EX, 2), "expressao": fidelidade,
             "texto": _texto_da_direta(comp, fidelidade),
             "filtros": {}, "data_hora": "2026-01-01T10:02",
             "retorno": len(direta), "registros_lidos": len(direta),
             "colecao_zotero": "AUTOCOL3", "duplicatas_removidas": 0,
             "status": "valida", "arquivo": str(pasta / "direta.ris")},
        ]}}}
        cfg = _em_cache(ctx, registro, pasta)
        # A leitura viva confere cada cópia pelo ponto único: o primeiro passo é o pedido
        # condicional da biblioteca. O marcador traz a versão do instantâneo (a que o cliente
        # em memória do contexto hermético responde), para o pedido devolver 304 e a cópia
        # ser conferida como atual, sem download.
        doc_inst = json.loads(ctx.config.caminho("temporarios.zotero").read_text(
            encoding="utf-8"))
        versao = int(doc_inst["versao"])
        for e in registro["bases"][bd]["execucoes"]:
            copia = cfg.caminho("temporarios.execucoes") / sigla \
                / f"{e['identificador']}.ris"
            ZP.grava_marcador(copia, {"biblioteca": cfg.biblioteca("zotero.search_library"),
                                      "colecao": e["colecao_zotero"], "via": "web",
                                      "versao_biblioteca": versao,
                                      "lida_em": "2026-01-01T00:00:00-03:00",
                                      "itens": {}, "colecao_chaves": [],
                                      "versao_verificada": versao,
                                      "verificada_em": "2026-01-01T00:00:00-03:00"})
        rel = cfg.execucao("sensibilidade", base=sigla)
        rel.parent.mkdir(parents=True, exist_ok=True)
        rel.write_text(S.texto_sensibilidade(sigla, amostra, link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")
        cx = com_registro(ctx.com_config(cfg), registro)
        base = Busca(cx)
        regs = I.calcula(base)

        # `--copia`: as sementes vêm do instantâneo e as cópias de execução são lidas como
        # estão, sem consultar o Zotero. Sem `--copia`, a leitura viva falha antes do cálculo.
        chamadas_copia = []
        cx_copia = com_registro(
            Contexto(cfg, copia=True).com_integracoes(**sem_rede(chamadas_copia.append)),
            registro)
        regs_copia = I.calcula(Busca(cx_copia))

        def chaves(rs):
            return sorted((str(r["indicador"]), str(r["base"]), repr(r["numerador"]),
                           repr(r["denominador"])) for r in rs)
        g.testa("`indicadores gerar --copia` calcula do instantâneo sem consultar o Zotero",
                chaves(regs_copia) == chaves(regs),
                f"{len(regs_copia)} × {len(regs)}")

        def fechado(req, timeout=None):
            raise urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))

        zotero_fechado = ZC.Cliente("web", CHAVE_SINTETICA, fechado)
        cod, msgs = resultado(
            lambda: I.calcula(Busca(Contexto(cfg, copia=False).com_integracoes(
                zotero=zotero_fechado))))
        g.testa("`indicadores gerar` sem --copia com o Zotero desligado: FONTE_EXTERNA",
                cod == Saida.FONTE_EXTERNA, f"{cod.name} {msgs[:1]}")

        # Comando de relatório com execução defasada: a execução de antes da mudança das
        # STRs aparece no relato da Leitura com a base e a correção, e o comando prossegue.
        # Desligado o relato, o elo some e o caso falharia.
        import types                                                # noqa: PLC0415
        registro_def = copy.deepcopy(registro)
        registro_def["bases"][bd]["execucoes"][0]["texto"] = (
            "texto da execução de antes da mudança das STRs")
        cx_def = com_registro(
            Contexto(cfg, copia=True).com_integracoes(**sem_rede(chamadas_copia.append)),
            registro_def)
        ns = types.SimpleNamespace(base=None, json=False, rebaixar=False, recuperacao=True)

        def comando(funcao):
            return _roda_analise(lambda: funcao(cx_def, ns))

        for rotulo, funcao in (("indicadores gerar", I.cmd_indicadores),
                               ("indicadores medir --recuperacao", I.cmd_medir)):
            cod, out, erro = comando(funcao)
            g.testa(f"execução defasada: `{rotulo}` prossegue, registra no relato o elo do "
                    "texto com a base e a correção, e sai OK",
                    cod == Saida.OK and "Defasagem da cadeia" in out
                    and "texto diferente do vigente" in out
                    and sigla in out and "buscas importar" in out,
                    f"{cod.name} {erro[:120]} {out[-200:]}")
            original = RG.RELATA_DEFASAGENS
            RG.RELATA_DEFASAGENS = False
            try:
                cod_s, out_s, _ = comando(funcao)
            finally:
                RG.RELATA_DEFASAGENS = original
            g.testa(f"execução defasada: sem o relato da Leitura, o elo some em `{rotulo}` "
                    "e o caso falharia (o comando continua OK)",
                    cod_s == Saida.OK and "Defasagem da cadeia" not in out_s,
                    f"{cod_s.name} {out_s[-160:]}")

        # O relatório que `indicadores gerar` grava leva a marca `defasado` do indicador da
        # base defasada: a seção da base é recortada para a marca de outra seção não servir
        # de prova. Sem a marca no arquivo gravado, o relatório esconderia a defasagem.
        relatorio = cfg.saida("indicadores")
        gravado = relatorio.read_text(encoding="utf-8") if relatorio.exists() else ""
        nome_da_base = next(x["nome"] for x in b0.d["bases"] if x["sigla"] == sigla)
        titulo_da_base = f"## {nome_da_base}"
        inicio = gravado.find(titulo_da_base)
        fim = gravado.find("\n## ", inicio + len(titulo_da_base)) if inicio >= 0 else -1
        secao = gravado[inicio:fim if fim >= 0 else len(gravado)] if inicio >= 0 else ""
        g.testa("execução defasada: o relatório gravado por `indicadores gerar` marca "
                "`defasado` o indicador da base defasada",
                inicio >= 0 and "- estado: defasado" in secao,
                f"{relatorio.exists()} {inicio} {secao[-200:]}")

        def um(indicador, nome_base=sigla):
            return next((r for r in regs if r["indicador"] == indicador
                         and r["base"] == nome_base), None)

        ad = um("recuperacao_sementes")
        g.testa(f"sintético: recuperação das sementes 1/{sementes_base}, limiar e origem do protocolo",
                ad is not None and (ad["numerador"], ad["denominador"]) == (1, sementes_base)
                and ad["limiar"] == 0.80 and ad["origem"] == "protocolo", repr(ad))
        cal = um("calibracao")
        g.testa(f"sintético: calibração {calibracao_esperada}/3, descritiva e sem limiar",
                cal is not None
                and (cal["numerador"], cal["denominador"]) == (calibracao_esperada, 3)
                and cal["valor"] == calibracao_esperada / 3 and cal["limiar"] is None,
                repr(cal))
        sen = um("sensibilidade")
        g.testa(f"sintético: sensibilidade {perda_esperada}/3 (perda ÷ geral), sem limiar",
                sen is not None
                and (sen["numerador"], sen["denominador"]) == (perda_esperada, 3)
                and abs(sen["valor"] - perda_esperada / 3) < 1e-9 and sen["limiar"] is None,
                repr(sen))
        ele = um("fracao_elegivel")
        g.testa("sintético: fração elegível 1/2 lida pela faixa",
                ele is not None and (ele["numerador"], ele["denominador"]) == (1, 2)
                and "manter a geral" in ele["leitura"], repr(ele))
        g.testa("sintético: fração elegível declara o alcance dentro da geral",
                ele is not None and "vale dentro da geral" in ele["detalhe"]
                and "restringir a geral à união das complementares" in ele["detalhe"]
                and "elegíveis fora da geral" in ele["detalhe"]
                and "limite superior" not in ele["detalhe"]
                and "recall" not in ele["detalhe"], repr(ele))
        texto_alcance = I.texto_relatorio(base, regs)
        g.testa("sintético: o relatório declara o alcance da fração elegível",
                "A fração elegível vale dentro da geral" in texto_alcance
                and "elegíveis fora da geral" in texto_alcance,
                texto_alcance[-260:])
        # Prova por construção do papel: com o nome declarado trocado, numa cópia, o relatório
        # sintético e a ajuda exibem o nome trocado, e nenhum literal do papel fica de fora.
        ensaio = "expressão-ensaio-do-autoteste"
        declarado = C.PERDA_DA_RESTRICAO
        C.PERDA_DA_RESTRICAO = ensaio
        try:
            texto_trocado = I.texto_relatorio(base, I.calcula(base))
            ajuda_trocada = _ajuda_de_todos_os_comandos()
        finally:
            C.PERDA_DA_RESTRICAO = declarado
        # O relatório transcreve texto do protocolo (a finalidade de cada expressão): o nome
        # declarado que ainda aparece tem de vir de lá, e não de literal do código.
        fora = _fora_do_documento(texto_trocado, declarado, DP.prosa(ctx))
        g.testa("com o nome do papel trocado, o relatório sintético exibe o nome trocado e "
                "não o declarado, salvo onde transcreve o protocolo",
                ensaio in texto_trocado and not fora, f"{fora[:2]}")
        g.testa("com o nome do papel trocado, a ajuda exibe o nome trocado e não o declarado",
                ensaio in ajuda_trocada and declarado not in ajuda_trocada,
                f"{declarado in ajuda_trocada=}")
        lac = um("lacuna_representacao")
        g.testa("sintético: lacuna 1/2, estado medido, sem limiar e com o perfil por faceta",
                lac is not None and (lac["numerador"], lac["denominador"]) == (1, 2)
                and lac["valor"] == 0.5 and lac["limiar"] is None
                and lac["estado"] == "medido"
                and all(f"{fid}=" in lac["detalhe"] for fid in ids), repr(lac))
        g.testa("sintético: a lacuna declara o alcance dentro da perda da restrição e da "
                "literatura alcançada",
                lac is not None and "dentro da perda da restrição" in lac["detalhe"]
                and "fora da geral" in lac["detalhe"], repr(lac))
        g.testa("sintético: o relatório declara o alcance da lacuna",
                "A lacuna de representação vale dentro da perda da restrição" in texto_alcance,
                texto_alcance[-260:])
        from ..avaliacao import registro as R                      # noqa: PLC0415
        medida_sens = R._medida_sensibilidade(cx)
        g.testa("sintético: dossiê usa a fração elegível do relatório em `sensibilidade`",
                ele is not None and medida_sens.valor == ele["valor"], repr(medida_sens))
        ceg = um("fracao_cega")
        g.testa("sintético: fração cega 2/3 (a geral tem três registros, um com resumo e palavras-"
                "chave) com limiar e uso declarado",
                ceg is not None and (ceg["numerador"], ceg["denominador"]) == (2, 3)
                and ceg["limiar"] == 0.15 and ceg["origem"] == "protocolo"
                and "uso declarado" in ceg["leitura"], repr(ceg))
        fid = um("fidelidade")
        g.testa("sintético: fidelidade 1/2 traz o limiar e é reprovada por ele",
                fid is not None and (fid["numerador"], fid["denominador"]) == (1, 2)
                and fid["valor"] == 0.5 and fid["limiar"] is not None
                and "reprovada" in fid["leitura"], repr(fid))
        calibracao_id = I._expr_calibracao(b0)
        g.testa("sintético: a expressão de calibração não entra como fidelidade",
                not any(r["indicador"] == "fidelidade" and f"({calibracao_id})" in r["conjunto"]
                        for r in regs),
                repr([r["conjunto"] for r in regs if r["indicador"] == "fidelidade"]))
        integ = [r for r in regs if r["indicador"] == "integridade" and r["base"] == sigla]
        g.testa("sintético: integridade confere o retorno e a continência da complementar "
                "executada na geral",
                any("retorno" in r["conjunto"] and r["valor"] == 1.0 for r in integ)
                and not any("controle" in r["conjunto"] for r in integ)
                and any(f"{fidelidade} ⊆" in r["conjunto"] and r["valor"] == 1.0
                        for r in integ), repr([(r["conjunto"], r["valor"]) for r in integ]))
        uniao = next((r for r in regs if r["indicador"] == "recuperacao_sementes"
                      and r["base"] is None), None)
        g.testa("sintético: união parcial informa o limite inferior",
                uniao is not None
                and (uniao["numerador"], uniao["denominador"])
                == (1, len(b0.d["sementes"]))
                and uniao["estado"] == "parcial" and "parcial" in uniao["leitura"],
                repr(uniao))
        medida_ad = R._medida_recuperacao_sementes(cx)
        medida_cal = R._medida_calibracao(cx)
        medida_fid = R._medida_fidelidade(cx)
        g.testa("sintético: dossiê e relatório concordam em recuperação das sementes, calibração e "
                "fidelidade",
                medida_ad.valor == uniao["valor"] and medida_cal.valor == cal["valor"]
                and medida_fid.valor == fid["valor"],
                f"{medida_ad.valor!r}/{uniao['valor']!r}; "
                f"{medida_cal.valor!r}/{cal['valor']!r}; "
                f"{medida_fid.valor!r}/{fid['valor']!r}")
        outra = next((r for r in regs if r["indicador"] == "recuperacao_sementes"
                      and r["base"] not in (sigla, None)), None)
        g.testa("sintético: base sem execução sai não medido, com motivo",
                outra is not None and outra["estado"] == "nao_medido"
                and outra["valor"] is None and bool(outra["motivo"]), repr(outra))
        sem_lac = next((r for r in regs if r["indicador"] == "lacuna_representacao"
                        and r["base"] not in (sigla, None)), None)
        g.testa("sintético: base sem amostra sai `não medido`, nomeando o arquivo",
                sem_lac is not None and sem_lac["estado"] == "nao_medido"
                and sem_lac["valor"] is None and ".toml" in sem_lac["motivo"],
                repr(sem_lac))

        # Com a contagem da lacuna ignorando as âncoras, as duas entradas completas contam:
        # 2/2 em vez de 1/2, e o caso acima falharia.
        def sem_ancora(b_, entradas_):
            ids_ = [f["id"] for f in b_.d["facetas"]]
            completas = [x for x in entradas_
                         if all(fid in (x.get("facetas") or {}) for fid in ids_)]
            return (len(completas), len(completas), len(entradas_),
                    {fid: sum(1 for x in completas if x["facetas"][fid]) for fid in ids_},
                    ids_)

        original = I.conta_lacuna
        I.conta_lacuna = sem_ancora
        try:
            sem_ancora_reg = next(r for r in I.calcula(base)
                                  if r["indicador"] == "lacuna_representacao"
                                  and r["base"] == sigla)
        finally:
            I.conta_lacuna = original
        g.testa("sintético: com a lacuna ignorando as âncoras, o caso falharia (2/2 em vez "
                "de 1/2)",
                (sem_ancora_reg["numerador"], sem_ancora_reg["denominador"]) == (2, 2),
                repr(sem_ancora_reg))

        # Amostra parcial: a linha diz parcial e informa a fração classificada.
        rel.write_text(S.texto_sensibilidade(sigla, amostra + [
            {"elegivel": "", "nota": "", "titulo": "Fora da amostra", "ano": ano,
             "doi": "10.0000/x"}], link=f"leitura_sensibilidade_{sigla.lower()}.md"),
            encoding="utf-8")
        parcial = next(r for r in I.calcula(base) if r["indicador"] == "fracao_elegivel"
                       and r["base"] == sigla)
        g.testa("sintético: amostra parcial informa a fração classificada",
                parcial["estado"] == "parcial" and "classificados" in parcial["detalhe"],
                repr(parcial))
        parcial_lac = next(r for r in I.calcula(base)
                           if r["indicador"] == "lacuna_representacao"
                           and r["base"] == sigla)
        g.testa("sintético: lacuna parcial informa a fração classificada e o denominador "
                "das completas",
                parcial_lac["estado"] == "parcial"
                and "2/3 com todas as facetas classificadas" in parcial_lac["detalhe"]
                and (parcial_lac["numerador"], parcial_lac["denominador"]) == (1, 2),
                repr(parcial_lac))
        rel.write_text(S.texto_sensibilidade(sigla, amostra, link=f"leitura_sensibilidade_{sigla.lower()}.md"), encoding="utf-8")

        # Defasagem: o texto registrado da expressão deixa de ser o vigente.
        defasado = copy.deepcopy(registro)
        defasado["bases"][bd]["execucoes"][0]["texto"] = "texto que não é o vigente"
        cx_d = com_registro(cx, defasado)
        regs_d = I.calcula(Busca(cx_d))
        g.testa("sintético: texto diferente do vigente marca os seis indicadores como "
                "defasados",
                all(next((r for r in regs_d if r["indicador"] == nome
                          and r["base"] == sigla), {}).get("estado") == "defasado"
                    for nome in ("recuperacao_sementes", "calibracao", "sensibilidade",
                                 "fracao_elegivel", "lacuna_representacao",
                                 "fidelidade")),
                repr([(r["indicador"], r["estado"]) for r in regs_d
                      if r["base"] == sigla and r["indicador"] in
                      ("recuperacao_sementes", "calibracao", "sensibilidade", "fracao_elegivel",
                       "lacuna_representacao", "fidelidade")]))

        # Partição: o texto vigente é o de qualquer consulta da expressão. A ERIC executa
        # a expressão em quatro consultas; a execução com o texto de uma delas é vigente.
        achado = None
        for base_d in b0.d["bases"]:
            try:
                cpart = da_base(ctx, b0.d, base_d["sigla"]).composicao
            except ErroRSL:
                continue
            for expr_id, e in cpart.expressoes.items():
                textos = [" ".join(str(x.get("texto") or "").split())
                          for x in e["consultas"]]
                if len(textos) > 1 and len(set(textos)) > 1:
                    j = next(k for k, t in enumerate(textos) if t != textos[0])
                    achado = (base_d["sigla"], expr_id, textos[j], textos[0])
                    break
            if achado is not None:
                break
        if achado is None:
            g.nao_executa("partição: nenhuma expressão com consultas vigentes distintas",
                          quantos=3)
        else:
            psigla, pexpr, ptexto, pprimeiro = achado
            vigente = [{"base": psigla, "expressao": pexpr, "execucao": ident(I_EX, 1),
                        "texto": ptexto}]
            fora = [dict(vigente[0], texto="texto que não é o vigente")]
            g.testa("partição: execução com o texto de uma consulta vigente não é defasada",
                    not RG.defasagens(b0, vigente), repr(RG.defasagens(b0, vigente)))
            g.testa("partição: execução fora das consultas vigentes sai defasada, "
                    "nomeando-a",
                    RG.defasagens(b0, fora) == [(psigla, pexpr, ident(I_EX, 1),
                                                 "texto diferente do vigente")]
                    and I.defasadas(b0, fora) == [(psigla, pexpr,
                                                   "texto diferente do vigente")],
                    repr(RG.defasagens(b0, fora)))
            original = RG._textos_vigentes
            RG._textos_vigentes = (lambda _b, _c, _s, _e, _t=pprimeiro: {_t})
            try:
                so_primeira = RG.defasagens(b0, vigente)
            finally:
                RG._textos_vigentes = original
            g.testa("partição: desligado o tratamento das demais consultas, o caso falharia",
                    bool(so_primeira), repr(so_primeira))

        # Cada cálculo desligado tira o registro do indicador da base.
        for nome in I.INDICADORES:
            original = I._FUNCOES[nome]
            I._FUNCOES[nome] = lambda *a, **k: []
            try:
                sem = I.calcula(base)
            finally:
                I._FUNCOES[nome] = original
            g.testa(f"sintético: cálculo de `{nome}` desligado remove o registro da base",
                    not any(r["indicador"] == nome and r["base"] is not None for r in sem),
                    repr([r["indicador"] for r in sem if r["base"] is not None]))

        # Exportação da base apagada: o cache é a fonte; apagá-la não muda os dois comandos.
        def indicadores_de(b_):
            try:
                return I.calcula(b_), "", Saida.OK
            except ErroRSL as e:
                return None, str(e), Saida(e.codigo)

        def sensibilidade_de(b_, sigla_):
            saida = io.StringIO()
            try:
                with contextlib.redirect_stdout(saida):
                    codigo = S.sensibilidade(b_, sigla_)
                return saida.getvalue(), "", codigo
            except ErroRSL as e:
                return saida.getvalue(), str(e), Saida(e.codigo)

        def arquivos():
            return (rel.read_text(encoding="utf-8"),
                    cfg.saida("perda", base=sigla).read_text(encoding="utf-8-sig"),
                    cfg.saida("leitura_sensibilidade", base=sigla).read_text(
                        encoding="utf-8"))

        antes_sens, erro_s, cod_s = sensibilidade_de(Busca(cx), sigla)
        antes_ind, erro_i, cod_i = indicadores_de(Busca(cx))
        antes_arq = arquivos()
        for nome in ("geral.ris", "direta.ris"):
            (pasta / nome).unlink()
        depois_sens, erro_s2, cod_s2 = sensibilidade_de(Busca(cx), sigla)
        depois_ind, erro_i2, cod_i2 = indicadores_de(Busca(cx))
        depois_arq = arquivos()
        g.testa("exportação da base apagada: `indicadores gerar` e `sensibilidade "
                "medir` dão o mesmo resultado de antes, lendo o cache",
                cod_i == Saida.OK and cod_i2 == Saida.OK and cod_s == Saida.OK
                and cod_s2 == Saida.OK and depois_ind == antes_ind
                and cod_s2 == cod_s and depois_arq == antes_arq,
                f"{cod_i.name}/{cod_i2.name} {cod_s.name}/{cod_s2.name} "
                f"{erro_i2[:80]} {erro_s2[:80]}; "
                f"{[a == b for a, b in zip(antes_arq, depois_arq)]}")

        # Controle: sem o cache, os dois comandos prosseguem com o que há e relatam a
        # obtenção — a fonte é o cache, e não o arquivo exportado pela base (já apagado); a
        # exportação ausente é defasagem registrada, não DADOS. O Zotero sem resposta (o
        # cliente de rede substituído por `_SemResposta`) deixa a ausente indisponível sem
        # novo pedido: a conferência falha na primeira cópia, a falta fica guardada no
        # contexto e as demais cópias não geram pedido (spec, "Cópia presente sem resposta").
        chamadas_sem = []
        cx_sem = cx.com_integracoes(zotero=_SemResposta(chamadas_sem.append))
        caches = [cfg.caminho("temporarios.execucoes") / sigla / f"{c['identificador']}.ris"
                  for c in base.registro.consultas() if c["base"] == sigla]
        guardados = [(c, c.read_bytes()) for c in caches]
        for c in caches:
            c.unlink()
        regs_i, erro_i, cod_i = indicadores_de(Busca(cx_sem))
        texto_s, erro_s, cod_s = sensibilidade_de(Busca(cx_sem), sigla)
        for c, conteudo in guardados:
            c.write_bytes(conteudo)
        comando_ex1 = (f"python3 -m rsl buscas obter --base {sigla} --expressao "
                       f"{b0.geral} --execucao {ident(I_EX, 1)}")
        g.testa("exportação da base apagada: sem o cache, os dois comandos prosseguem com o "
                "que há e relatam a obtenção com o comando montado — a fonte é o cache, não "
                "o arquivo exportado pela base",
                cod_i == Saida.OK and cod_s == Saida.OK and regs_i is not None
                and "ausente no cache" in texto_s and comando_ex1 in texto_s
                and len(chamadas_sem) == 1,
                f"{cod_i.name}/{cod_s.name} {texto_s[-120:]} {erro_s[:80]} "
                f"pedidos={len(chamadas_sem)}")

        # Exportação vazia não vira 0,0%: o indicador sai não medido, com motivo.
        def vazia(indice, nome_arquivo, indicadores, rotulo):
            copia = copy.deepcopy(registro)
            execucao = copia["bases"][bd]["execucoes"][indice]
            execucao["registros_lidos"] = 0
            execucao["retorno"] = 0
            ident = execucao["identificador"]
            (cfg.caminho("temporarios.execucoes") / sigla / f"{ident}.ris").write_text(
                "", encoding="utf-8")
            regs_v = I.calcula(Busca(com_registro(cx, copia)), apenas=indicadores)
            g.testa(f"sintético: {rotulo} vazia sai não medido, não como 0,0%",
                    bool(regs_v) and all(r["estado"] == "nao_medido"
                                         and r["valor"] is None and r["motivo"]
                                         for r in regs_v), repr(regs_v))

        vazia(0, "registro_geral_vazio.toml", ["sensibilidade"],
              "exportação da geral")
        vazia(0, "registro_eb4_vazio.toml", ["calibracao", "fracao_cega"],
              "exportação da executada")
        # Só a execução direta de complementar registrada: a união da recuperação das sementes
        # não tem dado, e não é 0,0%.
        so_direta = copy.deepcopy(registro)
        so_direta["bases"][bd]["execucoes"] = [so_direta["bases"][bd]["execucoes"][1]]
        regs_s = I.calcula(Busca(com_registro(cx, so_direta)), apenas=["recuperacao_sementes"])
        uniao_s = next((r for r in regs_s if r["base"] is None), None)
        g.testa("sintético: união sem execução da geral sai não medido",
                uniao_s is not None and uniao_s["estado"] == "nao_medido"
                and uniao_s["valor"] is None and bool(uniao_s["motivo"]), repr(uniao_s))

        # Cache ausente: a exportação da executada some do cache; a recuperação das
        # sementes sai não medida, sem valor, numerador nem leitura, nomeando a execução e
        # o comando de reobtenção — na base e na união.
        def caches_da_executada():
            return [cfg.caminho("temporarios.execucoes") / sigla / f"{c['identificador']}.ris"
                    for c in base.registro.consultas()
                    if c["base"] == sigla and c["expressao"] == b0.geral]

        def sem_cache(funcao):
            guarda = [(c, c.read_bytes()) for c in caches_da_executada()]
            for c in caches_da_executada():
                c.unlink()
            try:
                return funcao()
            finally:
                for c, conteudo in guarda:
                    c.write_bytes(conteudo)

        # O Zotero sem resposta (cliente substituído por `_SemResposta`) deixa a ausente
        # indisponível sem novo pedido: a conferência falha na primeira cópia, a falta fica
        # guardada no contexto e as demais cópias não geram pedido.
        cx_off = cx.com_integracoes(zotero=_SemResposta(lambda nome: None))
        ausente = sem_cache(
            lambda: I.calcula(Busca(cx_off), apenas=["recuperacao_sementes"]))
        base_ausente = next((r for r in ausente if r["base"] == sigla), None)
        uniao_ausente = next((r for r in ausente if r["base"] is None), None)
        g.testa("sintético: cache ausente da executada sai não medido, sem valor, "
                "numerador nem leitura, nomeando a execução e a reobtenção",
                base_ausente is not None and uniao_ausente is not None
                and base_ausente["estado"] == "nao_medido"
                and base_ausente["valor"] is None and base_ausente["numerador"] is None
                and base_ausente["leitura"] == ""
                and f"{bd}/{ident(I_EX, 1)}" in base_ausente["motivo"]
                and comando_ex1 in base_ausente["motivo"]
                and uniao_ausente["estado"] == "nao_medido"
                and uniao_ausente["valor"] is None
                and f"{bd}/{ident(I_EX, 1)}" in uniao_ausente["motivo"]
                and comando_ex1 in uniao_ausente["motivo"],
                repr(base_ausente) + repr(uniao_ausente))

        # Cache ausente e texto defasado: a marca `defasado` se mantém, o valor não sai, e
        # o motivo nomeia a defasagem do texto e a exportação ausente.
        defasado_ausente = copy.deepcopy(registro)
        defasado_ausente["bases"][bd]["execucoes"][0]["texto"] = "texto que não é o vigente"
        cx_da = com_registro(cx_off, defasado_ausente)
        defasados = sem_cache(
            lambda: I.calcula(Busca(cx_da), apenas=["recuperacao_sementes"]))
        base_defasado = next((r for r in defasados if r["base"] == sigla), None)
        g.testa("sintético: cache ausente com texto diferente do vigente sai `defasado`, "
                "sem valor, nomeando a defasagem e a exportação ausente",
                base_defasado is not None and base_defasado["estado"] == "defasado"
                and base_defasado["valor"] is None
                and "texto diferente do vigente" in base_defasado["motivo"]
                and "ausente no cache" in base_defasado["motivo"]
                and f"{bd}/{ident(I_EX, 1)}" in base_defasado["motivo"],
                repr(base_defasado))

        # A guarda do cache é o que impede a falta de exportação de virar 0,0%: com ela, a
        # recuperação sai sem valor; desligada, sai com valor zero e o caso falharia.
        com_guarda = sem_cache(
            lambda: I.calcula(Busca(cx_off), apenas=["recuperacao_sementes"]))
        base_guarda = next((r for r in com_guarda if r["base"] == sigla), None)
        original_guarda = I._sem_exportacao
        I._sem_exportacao = lambda *a, **k: None
        try:
            sem_guarda = sem_cache(
                lambda: I.calcula(Busca(cx_off), apenas=["recuperacao_sementes"]))
        finally:
            I._sem_exportacao = original_guarda
        base_sem_guarda = next((r for r in sem_guarda if r["base"] == sigla), None)
        g.testa("sintético: exportação ausente sai sem valor; a guarda desligada a leria "
                "como 0,0% e o caso falharia",
                base_guarda is not None and base_guarda["estado"] == "nao_medido"
                and base_guarda["valor"] is None
                and base_sem_guarda is not None and base_sem_guarda["valor"] == 0.0,
                repr(base_guarda) + repr(base_sem_guarda))



def _sintetico_exclusao(ctx, g):
    """Relatório sintético com a STR de exclusão: o registro que casa todas as facetas e
    traz o termo excluído é negado na calibração e no conjunto derivado da fidelidade, e a
    faceta `excluidos` não entra nas contagens nem no relato. Sem STRX, o mesmo cenário
    reproduz o resultado anterior."""
    from .dado_protocolo import sem_exclusao                          # noqa: PLC0415
    ctx = sem_exclusao(ctx)
    QUANTOS = 5
    b0, sigla, motivos = _base_que_compoe(ctx)
    termo_ex = "zzexclusionterm"
    forma_ex = "zzexclusionterms"
    cx_x, _ = contexto_com_exclusao_e_negacao(
        ctx, termo=termo_ex, contagem="irregular", formas=(forma_ex,))
    bx, sigla_x, motivos_x = _base_que_compoe(cx_x)
    problema = None
    if sigla is None or sigla_x is None or sigla_x != sigla:
        problema = ("nenhuma base legível comum aos contextos sem e com STRX — "
                    + "; ".join(motivos + motivos_x))
    if problema is None:
        exprs = I._expr_calibracao(bx)
        derivaveis = sorted(set(bx.derivaveis) - ({exprs} if exprs else set()))
        if exprs is None or exprs != I._expr_calibracao(b0):
            problema = "a expressão de calibração não se leu com a STRX"
        elif not derivaveis:
            problema = "a base não tem expressão derivável de fidelidade"
    if problema is None:
        vocab_x = carrega_facetas(bx, [sigla])[sigla]
        vocab_0 = carrega_facetas(b0, [sigla])[sigla]
        titulo = _titulo_que_satisfaz(bx, sigla, exprs, vocab_x)
        if titulo is None:
            problema = f"a base {sigla} não tem termo em todos os grupos da calibração"
    if problema is not None:
        g.nao_executa(f"STRX sintético: {problema}", quantos=QUANTOS)
        return

    expr_fid = derivaveis[0]
    ids_facetas = [f["id"] for f in b0.d["facetas"]]
    ancoras = set(b0.ancoras)
    ano = b0.ano_min
    reg_ok = {"titulo": titulo, "ano": str(ano), "doi": "10.0000/strx.ok",
              "palavras_chave": "", "resumo": ""}
    reg_ex = {"titulo": titulo + " com o termo excluido", "ano": str(ano + 1),
              "doi": "10.0000/strx.ex", "palavras_chave": "",
              "resumo": f"contexto {termo_ex} no resumo"}

    def linhas(regs):
        return [(r["titulo"], r["ano"], r["doi"], r["palavras_chave"], r["resumo"])
                for r in regs]

    def cenario(cx_base, b_base, rotulo, diretos):
        pasta = pathlib.Path(tmp) / rotulo
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "exec.ris").write_text(_ris_sim(linhas([reg_ok, reg_ex])),
                                        encoding="utf-8")
        (pasta / "fid.ris").write_text(_ris_sim(linhas(diretos)), encoding="utf-8")
        registro = {"bases": {b_base.bd_de[sigla]: {"base": sigla, "execucoes": [
            {"id": ident(I_EX, 1), "expressao": b_base.geral,
             "arquivo": str(pasta / "exec.ris"), "filtros": {},
             "data_hora": "2026-01-01T10:00", "retorno": 2,
             "registros_lidos": 2, "colecao_zotero": "AUTOCOL1",
             "duplicatas_removidas": 0, "status": "valida"},
            {"id": ident(I_EX, 2), "expressao": expr_fid,
             "arquivo": str(pasta / "fid.ris"), "filtros": {},
             "data_hora": "2026-01-01T10:02", "retorno": len(diretos),
             "registros_lidos": len(diretos), "colecao_zotero": "AUTOCOL3",
             "duplicatas_removidas": 0, "status": "valida"},
        ]}}}
        cfg = _em_cache(cx_base, registro, pasta)
        doc_inst = json.loads(cx_base.config.caminho("temporarios.zotero").read_text(
            encoding="utf-8"))
        versao = int(doc_inst["versao"])
        for e in registro["bases"][b_base.bd_de[sigla]]["execucoes"]:
            copia = cfg.caminho("temporarios.execucoes") / sigla \
                / f"{e['identificador']}.ris"
            ZP.grava_marcador(copia, {
                "biblioteca": cfg.biblioteca("zotero.search_library"),
                "colecao": e["colecao_zotero"], "via": "web",
                "versao_biblioteca": versao,
                "lida_em": "2026-01-01T00:00:00-03:00",
                "itens": {}, "colecao_chaves": [],
                "versao_verificada": versao,
                "verificada_em": "2026-01-01T00:00:00-03:00"})
        rel = cfg.execucao("sensibilidade", base=sigla)
        rel.parent.mkdir(parents=True, exist_ok=True)
        amostra = [
            {"elegivel": "no", "facetas": {fid: fid in ancoras for fid in ids_facetas},
             "nota": "", "titulo": "Amostra da perda", "ano": ano,
             "doi": "10.0000/strx.amostra1"},
            {"elegivel": "yes", "facetas": {fid: True for fid in ids_facetas},
             "nota": "", "titulo": "Amostra completa", "ano": ano,
             "doi": "10.0000/strx.amostra2"},
        ]
        rel.write_text(S.texto_sensibilidade(
            sigla, amostra, link=f"leitura_sensibilidade_{sigla.lower()}.md"),
            encoding="utf-8")
        base = Busca(com_registro(cx_base.com_config(cfg), registro))
        return I.calcula(base), base

    with tempfile.TemporaryDirectory() as tmp:
        regs_x, base_x = cenario(cx_x, bx, "com", [reg_ok])
        regs_0, base_0 = cenario(ctx, b0, "sem", [reg_ok, reg_ex])

    fac_x = facetas_atingidas({**reg_ex, "base": sigla}, {sigla: vocab_x})
    fac_0 = facetas_atingidas({**reg_ex, "base": sigla}, {sigla: vocab_0})
    fac_ok = facetas_atingidas({**reg_ok, "base": sigla}, {sigla: vocab_x})
    g.testa("STRX sintético: o grupo `excluidos` entra no vocabulário com o termo e a "
            "forma de número, sem nome; sem STRX o grupo não existe",
            FACETA_EXCLUIDOS in vocab_x
            and vocab_x[FACETA_EXCLUIDOS]["nome"] == ""
            and termo_ex in vocab_x[FACETA_EXCLUIDOS]["termos"]
            and forma_ex in vocab_x[FACETA_EXCLUIDOS]["termos"]
            and FACETA_EXCLUIDOS not in vocab_0,
            str(vocab_x.get(FACETA_EXCLUIDOS)))
    g.testa("STRX sintético: o registro que casa todas as facetas e traz o termo "
            "excluído é negado por `satisfaz_em`; sem STRX ele satisfaz",
            FACETA_EXCLUIDOS in fac_x
            and satisfaz_em(bx.grupos, exprs, fac_ok)
            and not satisfaz_em(bx.grupos, exprs, fac_x)
            and not satisfaz_em(bx.grupos, expr_fid, fac_x)
            and FACETA_EXCLUIDOS not in fac_0
            and satisfaz_em(b0.grupos, exprs, fac_0),
            f"{sorted(fac_x)} {sorted(fac_0)}")
    cal_x = next((r for r in regs_x if r["indicador"] == "calibracao"
                  and r["base"] == sigla), None)
    cal_0 = next((r for r in regs_0 if r["indicador"] == "calibracao"
                  and r["base"] == sigla), None)
    g.testa("STRX sintético: calibração 1/2 (o registro com o termo excluído não conta); "
            "sem STRX a calibração é 2/2",
            cal_x is not None and cal_0 is not None
            and (cal_x["numerador"], cal_x["denominador"]) == (1, 2)
            and cal_x["valor"] == 0.5
            and (cal_0["numerador"], cal_0["denominador"]) == (2, 2)
            and cal_0["valor"] == 1.0,
            f"{cal_x!r} / {cal_0!r}")

    def fidel(regs):
        return next((r for r in regs if r["indicador"] == "fidelidade"
                     and r["base"] == sigla and f"({expr_fid})" in r["conjunto"]), None)

    fid_x, fid_0 = fidel(regs_x), fidel(regs_0)
    g.testa("STRX sintético: fidelidade sem divergência (0/1, o registro excluído fica "
            "fora do derivado); sem STRX a direta é 2/2 e sem divergência",
            fid_x is not None and fid_0 is not None
            and (fid_x["numerador"], fid_x["denominador"]) == (0, 1)
            and fid_x["valor"] == 0.0
            and (fid_0["numerador"], fid_0["denominador"]) == (0, 2)
            and fid_0["valor"] == 0.0,
            f"{fid_x!r} / {fid_0!r}")
    lac = next((r for r in regs_x if r["indicador"] == "lacuna_representacao"
                and r["base"] == sigla), None)
    relatorio = I.texto_relatorio(base_x, regs_x)
    g.testa("STRX sintético: `excluidos` não aparece nas facetas contadas da lacuna, no "
            "detalhe dos indicadores nem no relatório",
            lac is not None and (lac["numerador"], lac["denominador"]) == (1, 2)
            and FACETA_EXCLUIDOS not in lac["detalhe"]
            and all(f"{fid}=" in lac["detalhe"] for fid in ids_facetas)
            and FACETA_EXCLUIDOS not in relatorio
            and all(FACETA_EXCLUIDOS not in (r.get("detalhe") or "")
                    and FACETA_EXCLUIDOS not in (r.get("conjunto") or "")
                    for r in regs_x),
            f"{lac!r} {FACETA_EXCLUIDOS in relatorio}")


def _volume(g):
    """`volume_filtragem`: registros únicos da união contra a capacidade, com a leitura da
    regra de decisão da escada e a origem da capacidade."""
    class B:
        pass

    def base(capacidade, origem):
        b = B()
        b.d = {"capacidade_filtragem": {"valor": capacidade, "origem": origem}}
        return b

    def regs(n, prefixo):
        return [{"doi": f"10.0000/{prefixo}.{k}", "titulo": f"T {k}"} for k in range(n)]

    def rec(valor, estado="medido"):
        return {"estado": estado, "valor": valor, "limiar": 0.8}

    original = I.defasadas
    I.defasadas = lambda *_a, **_k: []
    try:
        consultas = [{"execucao": "X"}]
        # 400 únicos: 300 numa base e 200 na outra, com 100 em comum.
        por_base = {"a": regs(300, "u"), "b": regs(300, "u")[200:] + regs(100, "v")}
        r = I._volume_uniao(base(2000, "protocolo"), por_base, [], [], consultas,
                            rec(0.5))[0]
        g.testa("volume: 400 únicos sobre 2000, recuperação reprovada → escada de revocação",
                r["numerador"] == 400 and r["denominador"] == 2000
                and "revocação" in r["leitura"], repr(r))
        r = I._volume_uniao(base(300, "protocolo"), por_base, [], [], consultas,
                            rec(0.5))[0]
        g.testa("volume acima da capacidade com recuperação reprovada → conflito do "
                "pesquisador", "conflito" in r["leitura"] and "pesquisador" in r["leitura"],
                r["leitura"])
        r = I._volume_uniao(base(300, "protocolo"), por_base, [], [], consultas,
                            rec(0.9))[0]
        g.testa("volume acima da capacidade com recuperação aprovada → escada de precisão",
                "precisão" in r["leitura"], r["leitura"])
        r = I._volume_uniao(base(2000, "padrão (config.toml)"), por_base, [], [],
                            consultas, rec(0.5))[0]
        g.testa("capacidade pelo padrão sai com a origem `padrão (config.toml)`",
                r["origem"] == "padrão (config.toml)" and r["limiar"] == 2000
                and "padrão (config.toml)" in "\n".join(I._linha(r)), repr(r))
        r = I._volume_uniao(base(2000, "protocolo"), por_base, [], ["c"], consultas,
                            rec(0.5, "parcial"))[0]
        g.testa("união parcial: recuperação abaixo do limiar não decide a regra",
                r["estado"] == "parcial" and "não medida" in r["leitura"], repr(r))
        I.defasadas = lambda *_a, **_k: [("a", ident(I_EB, 4), "texto difere")]
        r = I._volume_uniao(base(2000, "protocolo"), por_base, [], [], consultas,
                            rec(0.5))[0]
        g.testa("execução defasada marca o volume `defasado`", r["estado"] == "defasado",
                repr(r))
    finally:
        I.defasadas = original
    r = I._volume_uniao(base(2000, "protocolo"), {}, [], [], [], None)[0]
    g.testa("sem execução da executada, volume não medido", r["estado"] == "nao_medido",
            repr(r))


class _SemGravacao:
    """Registra toda tentativa de gravar arquivo enquanto ativa: `open` em modo de escrita,
    `Path.write_text`/`write_bytes` e o `grava_atomico` do módulo de indicadores."""

    def __enter__(self):
        import builtins
        import pathlib
        self.tentativas = []
        self._open, self._wt, self._wb = builtins.open, pathlib.Path.write_text, \
            pathlib.Path.write_bytes
        self._grava = I.grava
        nota = self.tentativas.append

        def abre(arquivo, modo="r", *a, **k):
            if any(c in modo for c in "wax+"):
                nota(str(arquivo))
                raise OSError("gravação proibida no autoteste")
            return self._open(arquivo, modo, *a, **k)

        def proibe(caminho, *_a, **_k):
            nota(str(caminho))
            raise OSError("gravação proibida no autoteste")
        builtins.open = abre
        pathlib.Path.write_text = pathlib.Path.write_bytes = proibe
        I.grava = proibe
        return self

    def __exit__(self, *_):
        import builtins
        import pathlib
        builtins.open = self._open
        pathlib.Path.write_text, pathlib.Path.write_bytes = self._wt, self._wb
        I.grava = self._grava
        return False


def casos(ctx, g):
    _volume(g)
    # A guarda tem de pegar a gravação, ou a prova abaixo não protege nada.
    with _SemGravacao() as guarda:
        try:
            I.grava("arquivo-do-autoteste", "x")
        except OSError:
            pass
    g.testa("a guarda de gravação reprova uma gravação (o caso abaixo falharia)",
            guarda.tentativas == ["arquivo-do-autoteste"], repr(guarda.tentativas))
    _sintetico(ctx, g)
    _sintetico_exclusao(ctx, g)
    chamadas_rede = []
    # Os casos seguintes usam os dados sintéticos: registro e cache das execuções na pasta do
    # caso, com as sementes sintéticas. O Zotero é o cliente em memória do contexto hermético:
    # a conferência das cópias sintéticas responde "atual" (o marcador e o instantâneo têm a
    # mesma versão), e a leitura pelo ponto único faz o pedido condicional e reaproveita a
    # cópia, sem baixar. Metadados e TemaTres ficam espionados: o cálculo não os consulta.
    dados_reais = tempfile.TemporaryDirectory()
    ctx, _ = _cenario_sintetico(ctx, pathlib.Path(dados_reais.name))
    espiao = sem_rede(chamadas_rede.append)
    b = Busca(ctx.com_integracoes(metadados=espiao["metadados"], tematres=espiao["tematres"]))
    cliente_da_busca = b.ctx.integracoes.zotero()
    antes_pedidos = len(cliente_da_busca.pedidos)
    antes_ris = cliente_da_busca.ris_baixados

    # A base inteira é calculada uma vez; a prova da marca desligada recalcula só o
    # indicador afetado, sobre a mesma base. O contador prova que a execução completa não
    # se repete.
    calculos_inteiros = []
    original_calcula = I.calcula

    def conta_calculo(base, apenas=None, **kw):
        if apenas is None:
            calculos_inteiros.append(1)
        return original_calcula(base, apenas=apenas, **kw)

    I.calcula = conta_calculo
    try:
        with _SemGravacao() as guarda:
            registros = _calcula(b)
    except DadosInvalidos as e:
        g.nao_executa(f"sem exportação registrada: {e}", quantos=24)
        return
    finally:
        I.calcula = original_calcula
    pedidos = cliente_da_busca.pedidos[antes_pedidos:]
    g.testa("o cálculo do relatório consulta o Zotero só pelo ponto único — o pedido "
            "condicional de cada cópia, com a atual reaproveitada e nada baixado — e não "
            "toca metadados nem TemaTres",
            not chamadas_rede and bool(pedidos)
            and not any("format=ris" in c for _, c, _ in pedidos)
            and cliente_da_busca.ris_baixados == antes_ris,
            f"{chamadas_rede[:1]} {len(pedidos)} pedido(s) "
            f"{cliente_da_busca.ris_baixados - antes_ris} baixa(s)")
    g.testa("o cálculo dos indicadores, volume e regra da escada incluídos, não grava "
            "arquivo: só o relatório o faz", not guarda.tentativas, repr(guarda.tentativas))

    nomes = {r["indicador"] for r in registros}
    g.testa("o relatório traz os indicadores por base e os da união",
            nomes == set(I.INDICADORES + I.INDICADORES_UNIAO), repr(sorted(nomes)))
    g.testa("há uma seção por base e a união da recuperação das sementes",
            any(r["base"] is None and r["indicador"] == "recuperacao_sementes" for r in registros)
            and len({r["base"] for r in registros if r["base"] is not None}) >= 1,
            repr(sorted({r["base"] for r in registros}, key=lambda x: x or "")))

    calib = [r for r in registros if r["indicador"] == "calibracao"
             and r["valor"] is not None]
    g.testa("calibração é descritiva, sem limiar",
            bool(calib) and all(r["limiar"] is None for r in calib),
            repr([(r["base"], r["valor"], r["limiar"]) for r in calib]))
    sens = [r for r in registros if r["indicador"] == "sensibilidade"
            and r["valor"] is not None]
    g.testa("sensibilidade não tem limiar",
            bool(sens) and all(r["limiar"] is None for r in sens),
            repr([(r["base"], r["limiar"]) for r in sens]))
    lac = [r for r in registros if r["indicador"] == "lacuna_representacao"]
    g.testa("a lacuna de representação não tem limiar",
            bool(lac) and all(r["limiar"] is None for r in lac), repr(lac[:1]))

    # A amostra parcial da WoS está sobre execução defasada: a defasagem prevalece. Para
    # provar o estado parcial, o cálculo do indicador afetado roda com a marca de defasagem
    # desligada — não a base inteira.
    anterior_defas = I.defasadas
    I.defasadas = lambda *_: []
    I.calcula = conta_calculo
    try:
        sem_defas = I.calcula(b, apenas=["fracao_elegivel"])
    finally:
        I.defasadas = anterior_defas
        I.calcula = original_calcula
    parcial = [r for r in sem_defas if r["estado"] == "parcial"]
    g.testa("fração elegível parcial informa a fração classificada",
            any("classificados" in r["detalhe"] for r in parcial), repr(parcial[:1]))
    g.testa("só uma execução calcula a base inteira; a marca desligada recalcula só o "
            "indicador afetado",
            len(calculos_inteiros) == 1, f"{len(calculos_inteiros)} cálculos da base inteira")
    cega = [r for r in registros if r["indicador"] == "fracao_cega"
            and r["valor"] is not None]
    g.testa("fração cega traz o limiar, a origem e a leitura (uso declarado ou defasagem)",
            bool(cega) and all(r["limiar"] == b.d["parametros"]["fracao_cega"]["valor"]
                               and r["origem"] == "protocolo"
                               and ("uso declarado" in r["leitura"]
                                    or "defasado" in r["leitura"]) for r in cega),
            repr([(r["base"], r["limiar"], r["leitura"][:40]) for r in cega]))
    fid_todos = [r for r in registros if r["indicador"] == "fidelidade"]
    g.testa("fidelidade traz o limiar e a leitura da regra, ou sai não medido com motivo "
            "quando não há execução derivável ativa",
            bool(fid_todos) and all(
                (r["limiar"] is not None and r["leitura"]) if r["valor"] is not None
                else (r["estado"] == "nao_medido" and bool(r["motivo"]))
                for r in fid_todos),
            repr([(r["base"], r["valor"], r["limiar"], r["estado"]) for r in fid_todos]))
    g.testa("integridade traz o retorno e a continência entre execuções",
            any("retorno" in r["conjunto"] for r in registros if r["indicador"] == "integridade")
            and any("⊆" in r["conjunto"] for r in registros
                    if r["indicador"] == "integridade"),
            repr([r["conjunto"] for r in registros if r["indicador"] == "integridade"]))

    nao_medidos = [r for r in registros if r["estado"] == "nao_medido"]
    g.testa("indicador sem dado sai não medido, com motivo, e não como zero",
            bool(nao_medidos) and all(r["motivo"] and r["valor"] is None
                                      for r in nao_medidos), repr(nao_medidos[:1]))

    com_limiar = [r for r in registros if r["limiar"] is not None]
    g.testa("todo limiar traz a origem do parâmetro",
            bool(com_limiar) and all(r["origem"] in ("protocolo",
                                                     f"padrão ({b.config.nome})")
                                     for r in com_limiar), repr(com_limiar[:1]))

    def com_defasagem(lista):
        return [r for r in lista if r["estado"] == "defasado"]

    # A execução defasada do dado corrente não é prova de conferência, é medição: a marca é
    # provada pelos casos sintéticos (`registro_def` e os que desligam `I.defasadas`).
    sem_marca = sem_defas
    g.testa("com a marca de defasagem desligada, o caso falha (nenhum defasado)",
            not com_defasagem(sem_marca), repr(com_defasagem(sem_marca)[:1]))

    # Leitura da faixa pela estimativa: abaixo, acima e dentro; desligada, o caso falha.
    baixo, alto = b.limite_sensibilidade
    g.testa("leitura da faixa: abaixo do limite inferior indica restrição admissível",
            "restrição admissível" in I.leitura_faixa(baixo / 2, baixo, alto),
            I.leitura_faixa(baixo / 2, baixo, alto))
    g.testa("leitura da faixa: acima do limite superior indica manter a geral",
            "manter a geral" in I.leitura_faixa(alto + (1 - alto) / 2, baixo, alto),
            I.leitura_faixa(alto + (1 - alto) / 2, baixo, alto))
    g.testa("leitura da faixa: dentro indica inconclusivo",
            "inconclusivo" in I.leitura_faixa((baixo + alto) / 2, baixo, alto),
            I.leitura_faixa((baixo + alto) / 2, baixo, alto))
    antiga = I.leitura_faixa
    I.leitura_faixa = lambda *_: "inconclusivo"
    try:
        desligada = I.leitura_faixa(baixo / 2, baixo, alto)
    finally:
        I.leitura_faixa = antiga
    g.testa("com a leitura pela estimativa desligada, o caso 'abaixo' falha",
            "restrição admissível" not in desligada, desligada)

    # Sem rede: o cálculo do relatório não abre URL nem chama o cliente do Zotero. O
    # primeiro cálculo real já roda sob a guarda e produz o relatório.

    texto = I.texto_relatorio(b, registros)
    g.testa("o relatório traz as seções das bases, a união e o que não foi medido",
            all(base["sigla"] in texto or base["nome"] in texto for base in b.d["bases"])
            and "## União" in texto and "## Não medido" in texto,
            texto[:120])

    # O relatório nomeia a versão conferida e a hora da conferência de cada biblioteca.
    anterior_status = getattr(b.ctx, "_copias_status", None)
    setattr(b.ctx, "_copias_status", [
        {"biblioteca": "groups/AUTOTESTE", "versao": 4321,
         "verificada_em": "2026-01-02T03:04:05-03:00"}])
    texto_d7 = I.texto_relatorio(b, registros)
    linha_zotero = ("- Zotero groups/AUTOTESTE: versão 4321, conferida em "
                    "2026-01-02T03:04:05-03:00")
    g.testa("relatório nomeia a versão conferida e a hora da conferência de cada biblioteca "
            "do Zotero", linha_zotero in texto_d7, texto_d7[:300])
    original_bib = I.bibliotecas_conferidas
    I.bibliotecas_conferidas = lambda _ctx: {}
    try:
        sem_bib = I.texto_relatorio(b, registros)
    finally:
        I.bibliotecas_conferidas = original_bib
    g.testa("sem a versão conferida, a linha do Zotero desaparece e o caso acima falharia",
            linha_zotero not in sem_bib, sem_bib[:300])
    if anterior_status is None:
        b.ctx.__dict__.pop("_copias_status", None)
    else:
        setattr(b.ctx, "_copias_status", anterior_status)

    # Mesmo valor nos dois relatórios: o dossiê consome os mesmos registros.
    from ..avaliacao import registro as R
    uniao = next((r for r in registros if r["indicador"] == "recuperacao_sementes"
                  and r["base"] is None), None)
    medida = R._medida_recuperacao_sementes(ctx)
    g.testa("recuperação das sementes do dossiê é o mesmo valor do relatório",
            uniao is not None and medida.valor == uniao["valor"],
            f"{getattr(medida, 'valor', None)!r} × {uniao['valor'] if uniao else None!r}")
    calib_pior = min((r for r in registros if r["indicador"] == "calibracao"
                      and r["valor"] is not None), key=lambda r: r["valor"], default=None)
    medida_calib = R._medida_calibracao(ctx)
    g.testa("calibração do dossiê é a pior base do relatório",
            calib_pior is not None and medida_calib.valor == calib_pior["valor"],
            f"{getattr(medida_calib, 'valor', None)!r} × "
            f"{calib_pior['valor'] if calib_pior else None!r}")
    medida_sens = R._medida_sensibilidade(ctx)
    g.testa("sensibilidade parcial no dossiê informa a fração classificada",
            medida_sens.estado == "parcial" and "classificados" in medida_sens.detalhe,
            f"{medida_sens.estado}: {(medida_sens.detalhe or '')[:100]}")

    # Calibração no dossiê: o critério B08 é exibido, tem a verificação `calibracao` e não
    # move o índice da seção.
    from ..avaliacao import comandos as AC
    from ..avaliacao import rubrica as RUB
    rubrica = RUB.carrega(ctx)
    secao = next((s for s in rubrica.secoes if s.id == "busca"), None)
    criterio = next((c for c in (secao.criterios if secao else [])
                     if c.id == "B08"), None)
    if secao is None or criterio is None:
        g.falha("critério B08 de calibração ausente da seção 'busca'")
        return
    g.testa("B08 é medida com a verificação `calibracao`",
            criterio.tipo == "medida" and criterio.verificacao == "calibracao",
            f"{criterio.tipo} {criterio.verificacao}")
    _, estados, detalhes, _ = AC.avalia(ctx, rubrica)
    secao_sem = copy.deepcopy(secao)
    secao_sem.criterios = [c for c in secao_sem.criterios if c.id != "B08"]
    com, _, _, _ = RUB.indice_secao(secao, estados)
    sem, _, _, _ = RUB.indice_secao(secao_sem, estados)
    g.testa("calibração é exibida e o índice da seção não muda por causa dela",
            estados.get("B08") in (RUB.MEDIDO, RUB.SEM_DADO) and com == sem,
            f"B08 {estados.get('B08')!r}; índice {com!r} × {sem!r}; "
            f"{(detalhes.get('B08') or '')[:60]}")

    # Memo da leitura da execução que a calibração e a recuperação compartilham: a chave
    # cobre o arquivo; reescrever a exportação com outro conteúdo muda o resultado. Sem a
    # chave, o segundo caso receberia a leitura velha.
    class _Base:
        _bases_recorte_local = frozenset()
        bases_recorte_local = frozenset()
        ano_min, ano_max = 1900, 2100
        memo = Memo()

    with tempfile.TemporaryDirectory() as tmp:
        caminho = pathlib.Path(tmp) / "memo.ris"
        caminho.write_text(_ris([("Primeiro", 2020, "10.0000/memo.um")]), encoding="utf-8")
        validas = [{"id": "autoteste-memo", "base": "wos", "expressao": ident(I_EB, 4),
                    "exportacao": caminho, "registros_lidos": 1}]
        base_memo = _Base()
        base_memo.d = ctx.protocolo()
        antes_m = I._registros_unicos(base_memo, "wos", ident(I_EB, 4), validas)
        caminho.write_text(_ris([("Segundo", 2021, "10.0000/memo.dois")]), encoding="utf-8")
        depois_m = I._registros_unicos(base_memo, "wos", ident(I_EB, 4), validas)
        g.testa("memo da leitura da execução: reescrever a exportação muda o resultado da "
                "calibração",
                (antes_m or [{}])[0].get("titulo") == "Primeiro"
                and (depois_m or [{}])[0].get("titulo") == "Segundo",
                f"{(antes_m or [{}])[0].get('titulo')!r} × "
                f"{(depois_m or [{}])[0].get('titulo')!r}")

    # Leitura de TOML guardada por processo (`le_toml`): cada chamada recebe cópia nova, e
    # texto diferente dá leitura diferente. Se o cache devolvesse o próprio dado guardado, a
    # alteração feita por um chamador apareceria na leitura seguinte do mesmo texto.
    texto_t = 'lista = ["a"]\n[tabela]\nchave = "v"\n'
    primeira = le_toml(texto_t)
    primeira["lista"].append("intrusa")
    primeira["tabela"]["chave"] = "alterada"
    segunda = le_toml(texto_t)
    outro = le_toml(texto_t.replace('"v"', '"w"'))
    g.testa("leitura de TOML guardada: alterar o dado devolvido não altera a leitura "
            "seguinte, e outro texto dá outra leitura",
            segunda == {"lista": ["a"], "tabela": {"chave": "v"}}
            and outro["tabela"]["chave"] == "w",
            f"{segunda!r} × {outro!r}")
