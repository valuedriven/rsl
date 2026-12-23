"""Autoteste do controle terminológico: planejamento, cliente TemaTres e precedência,
similaridade, pré-checagem, registro por termo e sincronia, congelamento, linha esperada
pelo aceite do ReT, comandos `validar` e `buscar` (listagem e gravação) e as fases de padronização e de
outros idiomas.

Tudo sobre cópias em memória do protocolo, registros em memória ou em diretório temporário e
respostas em memória: nenhuma requisição de rede é feita. As respostas TemaTres de ensaio
reproduzem as formas capturadas nas sondagens de 2026-11-24. Cada regra tem um caso que
falha quando ela é desligada.
"""

import contextlib
import copy
import io
import json
import pathlib
import tempfile
import tomllib
import types

from ..dominio.controle_terminologico import (D_MODO, I_CT, LINHAS_CT, MARCADOR_IDIOMA,
                                              MODO_AUTOMATICO, MODO_MANUAL,
                                              R_DESCRITORES, R_LIVRE, R_RELACIONADOS,
                                              SEM_EQUIVALENTE, instrumentos_do_termo)
from ..dominio.expressoes import I_STR
from ..dominio.questoes import I_FCT
from ..termos import esquema as TE
from ..erros import FonteExterna
from ..markdown import normaliza
from ..saida import Saida, em_verboso, largura
from ..termos import consistencia as CN
from ..termos import registro as R
from ..termos.planejamento import automaticos, manuais
from ..integracoes import tematres as TM
from ..integracoes.memoria import METADADOS, VAZIO, rede_falsa
from ..integracoes.tematres import Tematres
from ..integracoes.tematres import item_exato
from . import ident, escreve
from . import dado_protocolo as DP

DATA = "2026-01-01T00:00:00-03:00"



def _consultavel(t):
    """A tabela é de termo consultável: o termo excluído não se consulta, e a tabela dele não
    admite os campos da consulta (`CAMPOS_EXCLUIDOS`)."""
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    return t["faceta"] != FACETA_EXCLUIDOS

def preferido(rotulo, ident=1):
    return {"result": {str(ident): {"term_id": ident, "string": rotulo,
                                    "no_term_string": False}}}


def nao_preferido(entrada, rotulo, ident=2):
    return {"result": {str(ident): {"term_id": ident, "string": rotulo,
                                    "no_term_string": entrada}}}


def ocorrencias_do_termo(linhas, termo, idioma=None):
    """As linhas de ocorrência sob o nó do termo na listagem por bloco, QT e termo
    ("'tesauro' (pt)"), em qualquer fase; com `idioma`, só o nó desse idioma."""
    alvo = f"{termo!r} ({idioma})" if idioma else None
    saida, dentro = [], False
    for x in "\n".join(linhas).split("\n"):
        recuo = len(x) - len(x.lstrip())
        if recuo <= 4 and x.strip():
            dentro = recuo == 4 and (x.strip() == alvo if alvo
                                     else x.strip().startswith(f"{termo!r} ("))
            continue
        if dentro:
            saida.append(x.strip())
    return saida


def _quieto(funcao):
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        r = funcao()
    return r, saida.getvalue()


def _par_automatico(d):
    """(faceta, idioma, [instrumentos]) com dois ou mais `Automático` planejados."""
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            insts = automaticos(d, f["id"], idioma)
            if len(insts) >= 2 and f["termos"][idioma]:
                return f, idioma, insts
    return None


# ----------------------------------------------------------------------- planejamento
def casos(ctx, g):
    """Sobre o protocolo e cópias alteradas: todos os instrumentos da faceta são
    planejados, instrumento cuja coluna FCTs perde a faceta não é, só nos idiomas que o
    instrumento cobre, o endereço resolvido por idioma, e o modo `Manual` separado do
    `Automático`."""
    D, d = DP.dados(ctx), ctx.protocolo()

    def planejados(dd, fid):
        return {i["sigla"] for idioma in dd["idiomas"]
                for i in instrumentos_do_termo(dd, fid, idioma)}

    por_faceta = d["instrumentos_por_faceta"]
    fid = max(por_faceta, key=lambda f: len(por_faceta[f]))
    declarados = {i["sigla"] for i in por_faceta[fid] if set(i["idiomas"]) & set(d["idiomas"])}
    g.testa(f"faceta com vários instrumentos ({fid}) planeja todos",
            len(declarados) > 1 and planejados(d, fid) == declarados,
            f"declarados {sorted(declarados)}, planejados {sorted(planejados(d, fid))}")

    if len(por_faceta[fid]) < 2:
        g.falha(f"instrumento retirado de {fid}: a faceta não tem dois instrumentos")
    else:
        sigla = por_faceta[fid][-1]["sigla"]
        mutante = DP.copia(D)
        i_ = DP.instrumento(mutante, sigla)
        i_["facetas"] = [f for f in i_["facetas"] if f != fid]
        dm = DP.com_dados(ctx, mutante).protocolo()
        g.testa(f"faceta {fid} retirada das facetas de {sigla}: {sigla} não é planejado",
                mutante != D and sigla not in planejados(dm, fid)
                and planejados(dm, fid) == planejados(d, fid) - {sigla},
                f"planejados {sorted(planejados(dm, fid))}")

    dm = copy.deepcopy(d)
    inst = dm["instrumentos_por_faceta"][fid][0]
    so = inst["idiomas"][0]
    inst["idiomas"] = [so]
    fora = [i for i in dm["idiomas"] if i != so]
    g.testa(f"{inst['sigla']} restrito a {so} só é planejado em {so}",
            bool(fora)
            and inst["sigla"] in {i["sigla"] for i in instrumentos_do_termo(dm, fid, so)}
            and all(inst["sigla"] not in {i["sigla"] for i in instrumentos_do_termo(dm, fid, x)}
                    for x in fora))

    # Endereço resolvido por idioma, sobre cópia com o marcador no Caminho.
    multi = max(d["instrumentos"].values(), key=lambda i: len(i["idiomas"]))
    if len(multi["idiomas"]) < 2:
        g.falha("endereço por idioma: nenhum instrumento com dois idiomas")
    else:
        sigla = multi["sigla"]
        base = "https://exemplo.invalid/servico/"
        mutante = DP.copia(D)
        DP.instrumento(mutante, sigla)["caminho"] = f"{base}{MARCADOR_IDIOMA}/services.php"
        dm = DP.com_dados(ctx, mutante).protocolo()
        fid_m = dm["instrumentos"][sigla]["facetas"][0]
        for idioma in multi["idiomas"]:
            enderecos = [i["endereco"] for i in instrumentos_do_termo(dm, fid_m, idioma)
                         if i["sigla"] == sigla]
            outros = [x for x in multi["idiomas"] if x != idioma]
            g.testa(f"{sigla}: termo em {idioma} resolve para /{idioma}/services.php",
                    enderecos == [f"{base}{idioma}/services.php"]
                    and not any("{" in e or any(f"/{o}/" in e for o in outros)
                                for e in enderecos),
                    f"instrumento {sigla}, idioma {idioma}: {enderecos}")
    unico = next((i for i in d["instrumentos"].values()
                  if MARCADOR_IDIOMA not in i["caminho"]), None)
    if unico is None:
        g.falha("endereço único: nenhum instrumento sem marcador no Caminho")
    else:
        enderecos = {i["endereco"] for x in unico["idiomas"]
                     for i in instrumentos_do_termo(d, unico["facetas"][0], x)
                     if i["sigla"] == unico["sigla"]}
        g.testa(f"{unico['sigla']}: Caminho sem marcador é o endereço de todos os idiomas",
                enderecos == {unico["caminho"]}, f"{sorted(enderecos)}")

    # Modo manual, sobre cópia do dado: o primeiro instrumento da faceta troca de modo.
    sigla = por_faceta[fid][0]["sigla"]
    modo_doc = {v: c for c, v in D_MODO.valores.items()}
    novo = MODO_AUTOMATICO if d["instrumentos"][sigla]["modo"] == MODO_MANUAL \
        else MODO_MANUAL
    mutante = DP.copia(D)
    DP.instrumento(mutante, sigla)["modo"] = modo_doc[novo]
    dm = DP.com_dados(ctx, mutante).protocolo()
    idiomas_f = [x for x in dm["idiomas"] if instrumentos_do_termo(dm, fid, x)]
    ms = {i["sigla"] for x in idiomas_f for i in manuais(dm, fid, x)}
    autos = {i["sigla"] for x in idiomas_f for i in automaticos(dm, fid, x)}
    g.testa(f"cópia com {sigla} em {modo_doc[novo]}: manual e automático separados, sem "
            f"instrumento nos dois",
            mutante != D and bool(ms) and bool(autos) and not ms & autos,
            f"manuais {sorted(ms)}, automáticos {sorted(autos)}")

    resposta = {"result": {
        "1": {"term_id": 157, "string": "sistemas de organização do conhecimento"},
        "2": {"term_id": 613, "string": "organização do conhecimento"}}}
    achado = item_exato(resposta, "organização do conhecimento")
    g.testa("TemaTres: identificador do item que casou, não o primeiro da resposta",
            achado[:2] == ("organização do conhecimento", "613"), f"devolveu {achado}")
    g.testa("TemaTres: sem casamento exato não há identificador",
            item_exato(resposta, "conhecimento") == (None, None, None))


# ------------------------------------------- cliente, precedência, similaridade e rede
def cliente(ctx, g):
    """Interpretação da resposta TemaTres, precedência com parada no primeiro descritor,
    desfechos da similaridade sem recomendação, página anti-robô e pré-checagem do
    endereço com interrupção por fonte externa."""
    from ..termos import consulta as C                              # noqa: PLC0415
    from ..integracoes.tematres import FORMA_NAO_PREFERIDO, FORMA_PREFERIDO  # noqa: PLC0415
    from ..integracoes import tematres as T_                        # noqa: PLC0415
    try:
        ctx.integracoes.tematres.rede(ctx.config)(
            "https://exemplo.invalid/services.php", "fetchVocabularyData", "")
        recusada = False
    except AssertionError:
        recusada = True
    except Exception:                                               # noqa: BLE001
        recusada = False
    g.testa("rede real recusada no autoteste: a chamada ao instrumento externo reprova sem "
            "requisição (o caso que a esquecesse de simular a rede falharia)", recusada)

    eric = {"result": {
        "104": {"term_id": 104, "string": "Academic Accommodations (Disabilities)",
                "no_term_string": "Accommodations for Disabled (Educational Settings)"},
        "6259": {"term_id": 6259, "string": "Demonstrations (Educational)",
                 "no_term_string": False},
        "107": {"term_id": 107, "string": "Access to Education",
                "no_term_string": "Educational Access"}}}
    got = item_exato(eric, "demonstrations (educational)")
    g.testa("TemaTres (payload de consulta): rótulo preferido, forma preferido",
            got == ("Demonstrations (Educational)", "6259", FORMA_PREFERIDO), f"{got}")
    got = item_exato(eric, "Educational  access")
    g.testa("TemaTres (payload de consulta): rótulo não preferido devolve o preferido e o "
            "identificador dele, forma não preferido",
            got == ("Access to Education", "107", FORMA_NAO_PREFERIDO), f"{got}")
    g.testa("TemaTres: o `string` de uma entrada de não preferido não conta como casamento "
            "do preferido", item_exato(eric, "access to education")[0] is None)
    g.testa("TemaTres: só a forma plural na resposta não casa",
            item_exato(preferido("learning environments"), "learning environment")[0] is None)

    for corpo in ("<html><title>Just a moment...</title></html>",
                  "<p>Verifying your browser before accessing the site</p>"):
        try:
            TM.sem_bloqueio(corpo, "https://exemplo.invalid/services.php")
            g.falha(f"página anti-robô não interrompeu: {corpo[:40]!r}")
        except FonteExterna as e:
            g.ok(f"página anti-robô interrompe (FonteExterna): {str(e)[:70]}")
    g.testa("corpo JSON TemaTres não é tomado por bloqueio",
            TM.sem_bloqueio('{"resume": {"status": "available"}}', "u").startswith("{"))

    d = ctx.protocolo()
    par = _par_automatico(d)
    if par is None:
        g.falha("precedência: nenhuma faceta e idioma com dois instrumentos Automático")
        return
    f, idioma, insts = par
    a, b = insts[0], insts[1]
    ea, eb = a["endereco"], b["endereco"]
    termo = f["termos"][idioma][0]
    nome = f"{termo!r} ({f['id']}, {idioma}; {a['sigla']} antes de {b['sigla']})"

    def consulta(respostas, parada=True):
        chamar, feitas = rede_falsa(respostas)
        return C.consulta_termo(termo, insts, chamar, parada), feitas

    def consultou(feitas, end):
        return any(e == end and t != "fetchVocabularyData" for e, t, _ in feitas)

    sa, sb = a["sigla"], b["sigla"]
    so_a = {(ea, "search", termo): preferido(termo.title())}
    r, feitas = consulta(so_a)
    caso_parada = (r["classificacao_recomendada"] == R.REC_DESCRITOR
                   and r["termos_localizados"] == [f"{termo.title()} ({sa})"]
                   and not consultou(feitas, eb))
    g.testa(f"precedência: descritor no primeiro instrumento para a busca — {nome}",
            caso_parada, f"{r} {feitas}")
    r, feitas = consulta(so_a, parada=False)
    g.testa("precedência: com a parada desligada, o segundo instrumento é consultado (o caso "
            "falharia)", consultou(feitas, eb), f"{feitas}")

    sug = {"result": {"9": {"term_id": 9, "string": f"{termo} xyz", "no_term_string": False}},
           "resume": {"cant_result": 1}}
    r, feitas = consulta({(ea, "suggestDetails", termo): sug,
                          (eb, "search", termo): preferido(termo)})
    g.testa("precedência: descritor só no segundo; as sugestões do primeiro não entram",
            r["classificacao_recomendada"] == R.REC_DESCRITOR
            and r["termos_localizados"] == [f"{termo} ({sb})"], f"{r}")

    r, feitas = consulta({(ea, "search", termo): nao_preferido(termo, "Conceito Preferido"),
                          (eb, "suggestDetails", termo): sug})
    g.testa("precedência: sinônimo sem descritor consulta todos, recomenda sinônimo e põe o "
            "preferido primeiro, com o instrumento; as sugestões dos demais seguem",
            r["classificacao_recomendada"] == R.REC_SINONIMO and consultou(feitas, eb)
            and r["termos_localizados"] == [f"Conceito Preferido ({sa})",
                                          f"{termo} xyz ({sb})"], f"{r}")

    r, feitas = consulta({})
    g.testa("precedência: nenhum descritor e nada devolvido — todos consultados, "
            "`termos_localizados` é `[\"sem sugestões\"]`",
            r["classificacao_recomendada"] == R.REC_SEM_SUGESTOES and consultou(feitas, ea)
            and consultou(feitas, eb)
            and r["termos_localizados"] == [R.SEM_SUGESTOES], f"{r}")

    similaridade(g, C, a)
    rede(ctx, g, C)


def similaridade(g, C, inst):
    """Desfechos da consulta por prefixo sobre um instrumento: nenhum gera recomendação."""
    end, sigla = inst["endereco"], inst["sigla"]
    eric_tm = {"result": {"1021": {"term_id": "1021", "string": "Teaching Methods",
                                   "no_term_string": False, "order": 3}},
               "resume": {"cant_result": 1}}
    unesco_tm = {"result": {
        "6885": {"term_id": "6885", "string": "Self instruction",
                 "no_term_string": "Self teaching methods", "order": 1},
        "6859": {"term_id": "6859", "string": "Teaching method innovations",
                 "no_term_string": False, "order": 2},
        "6917": {"term_id": "6917", "string": "Teaching methods", "no_term_string": False,
                 "order": 3}}, "resume": {"cant_result": 3}}
    so_np = {"result": {"6885": unesco_tm["result"]["6885"]}}
    meio = {"result": {"7816": {"term_id": "7816", "string": "Organização do Ambiente "
                                "Educacional", "no_term_string": False}}}
    sem_forma = {"result": {"9": {"term_id": 9, "string": "Ontology"}}}

    def roda(termo, respostas):
        chamar, feitas = rede_falsa(respostas)
        return C.consulta_termo(termo, [inst], chamar), feitas

    casos_ = [
        ("item único", "teaching method", {(end, "suggestDetails"): eric_tm},
         [f"Teaching Methods ({sigla})"]),
        ("item único por entrada não preferida: sugere o preferido", "self teaching",
         {(end, "suggestDetails"): so_np}, [f"Self instruction ({sigla})"]),
        ("item único com o termo no meio do rótulo", "ambiente educacional",
         {(end, "suggestDetails"): meio},
         [f"Organização do Ambiente Educacional ({sigla})"]),
        ("vários itens, sem escolha, do mais ao menos semelhante ao termo buscado",
         "teaching method", {(end, "suggestDetails"): unesco_tm},
         [f"Teaching methods ({sigla})", f"Teaching method innovations ({sigla})",
          f"Self instruction ({sigla})"]),
        ("sem item", "x y", {}, [R.SEM_SUGESTOES]),
        ("casamento exato sem a forma informada", "ontology",
         {(end, "search"): sem_forma}, [f"Ontology ({sigla})"]),
    ]

    def avalia():
        falhas = []
        for rotulo, termo, respostas, esperado in casos_:
            r, _ = roda(termo, respostas)
            esperada_cls = (R.REC_SEM_SUGESTOES if esperado == [R.SEM_SUGESTOES]
                            else R.REC_SUGESTAO)
            if (r["classificacao_recomendada"] != esperada_cls
                    or r["termos_localizados"] != esperado):
                falhas.append((rotulo, r))
        return falhas

    falhas = avalia()
    for rotulo, *_ in casos_:
        falhou = next((r for x, r in falhas if x == rotulo), None)
        g.testa(f"similaridade: {rotulo} → `termos_localizados`, sem recomendação de linha",
                falhou is None, f"{falhou}")
    original = C.proposta_da_similaridade
    C.proposta_da_similaridade = lambda s: R.REC_DESCRITOR if len(s) == 1 else None
    try:
        desligada = avalia()
    finally:
        C.proposta_da_similaridade = original
    g.testa("similaridade: quando o item único gera recomendação, os casos falham (o caso "
            "falharia)", any(x == "item único" for x, _ in desligada), f"{desligada}")
    r, feitas = roda("teaching methods", {(end, "search"): preferido("Teaching Methods")})
    g.testa("similaridade: casamento exato não consulta o prefixo",
            r["classificacao_recomendada"] == R.REC_DESCRITOR
            and "suggestDetails" not in [t for _, t, _ in feitas], f"{feitas}")


def novas_tentativas(ctx, g, C, chamar_stub):
    """Nova tentativa só no erro de rede transitório: classificação do cliente HTTP, reset
    seguido de sucesso, reset persistente com o teto e esperas crescentes, bloqueio sem
    repetição, zero desligando e configuração só no cliente real. Cada caso tem o controle
    que reprovaria a regra errada (repetir toda `FonteExterna`, ou não repetir nada)."""
    from ..erros import FonteTransitoria                            # noqa: PLC0415
    from ..integracoes.memoria import erros_de_rede                 # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    from ..config import Configuracao                               # noqa: PLC0415

    sim, nao = erros_de_rede()
    errados = ([repr(e) for e in sim if not TM.transitorio(e)]
               + [repr(e) for e in nao if TM.transitorio(e)])
    g.testa("classificação: reset, encerramento, tempo esgotado, EOF do TLS e leitura "
            "incompleta são transitórios; DNS, recusa e certificado não", not errados,
            f"{errados}")
    # A classificação chega à exceção: `requisicao` com o `abrir` que levanta o erro.
    def tipo_levantado(erro):
        def abrir(*a, **k):
            raise erro
        try:
            TM.requisicao("http://localhost/services.php", abrir=abrir)
        except FonteExterna as e:
            return type(e)
    g.testa("requisicao: reset sobe como FonteTransitoria, DNS como FonteExterna simples",
            tipo_levantado(sim[0]) is FonteTransitoria
            and tipo_levantado(nao[0]) is FonteExterna,
            f"{tipo_levantado(sim[0])} {tipo_levantado(nao[0])}")

    def roteiro(*falhas):
        """`chamar` que levanta as falhas em ordem e depois responde; conta as chamadas."""
        fila, feitas = list(falhas), []

        def chamar(end, task, arg):
            feitas.append(task)
            if fila:
                raise fila.pop(0)
            return f"{end}?task={task}", {"ok": True}
        return chamar, feitas

    def executa(chamar, novas, espera=5.0):
        esperas, avisos = [], []
        original_sleep, original_sorteio = TM.time.sleep, TM.random.random
        TM.time.sleep, TM.random.random = esperas.append, lambda: 0.0
        try:
            rede_ = TM.Rede(chamar, pausa=0, novas_tentativas=novas, espera=espera,
                           avisa=avisos.append)
            rede_.prechecados.add("e")
            try:
                rede_("e", "search", "x")
                erro = None
            except FonteExterna as e:
                erro = e
        finally:
            TM.time.sleep, TM.random.random = original_sleep, original_sorteio
        return erro, esperas, avisos, rede_.feitas

    def T(msg="reset"):
        return FonteTransitoria(msg)

    chamar, feitas = roteiro(T())
    erro, esperas, avisos, _ = executa(chamar, 2)
    g.testa("reset seguido de sucesso: a consulta segue, uma nova tentativa avisada",
            erro is None and len(feitas) == 2 and esperas == [5.0] and len(avisos) == 1,
            f"{erro} {feitas} {esperas} {avisos}")
    chamar, feitas = roteiro(T(), T(), T(), T())
    erro, esperas, avisos, registradas = executa(chamar, 2)
    g.testa("reset persistente: três requisições, esperas 5 e 10 s, FonteExterna com o "
            "número de novas tentativas",
            isinstance(erro, FonteExterna) and len(feitas) == 3 and esperas == [5.0, 10.0]
            and "2 nova(s) tentativa(s)" in str(erro) and len(registradas) == 3,
            f"{erro} {feitas} {esperas}")
    chamar, feitas = roteiro(FonteExterna("limite excedido (HTTP 429)"))
    erro, esperas, _, _ = executa(chamar, 2)
    g.testa("429 (FonteExterna simples) não é repetido",
            isinstance(erro, FonteExterna) and len(feitas) == 1 and esperas == [],
            f"{erro} {feitas}")
    chamar, feitas = roteiro(T())
    erro, esperas, _, _ = executa(chamar, 0)
    g.testa("novas tentativas zero: o reset interrompe na primeira requisição, mensagem "
            "original", isinstance(erro, FonteTransitoria) and len(feitas) == 1
            and str(erro) == "reset", f"{erro} {feitas}")
    g.testa("espera da tentativa: dobra a cada uma e soma até 50 % sorteados",
            [TM.espera_da_tentativa(5.0, k, lambda: 1.0) for k in (1, 2)] == [7.5, 15.0])
    cfg = ctx.config
    dado = cfg.com("termos.novas_tentativas", 1)
    dado["termos"]["espera_nova_tentativa"] = 3.0
    cfg_t = Configuracao(dado, cfg.arquivo)
    g.testa("novas tentativas da configuração no cliente real e nenhuma no injetado",
            Tematres().tentativas(cfg_t) == (1, 3.0)
            and Tematres(chamar_stub).tentativas(cfg_t) == (0, 0.0),
            f"{Tematres().tentativas(cfg_t)} {Tematres(chamar_stub).tentativas(cfg_t)}")


def rede(ctx, g, C):
    """Pré-checagem antes da primeira consulta a cada endereço e interrupção por fonte
    externa sem nova requisição, sobre `consulta_pendentes` e respostas em memória."""
    from ..config import Configuracao                               # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    cfg = ctx.config
    cfg_pausa = Configuracao(cfg.com("termos.pausa", 2.5), cfg.arquivo)
    chamar_stub, _ = rede_falsa()
    g.testa("pausa da rede: valor de `[termos] pausa` no cliente real e zero no injetado",
            Tematres().pausa(cfg_pausa) == 2.5
            and Tematres(chamar_stub).pausa(cfg) == 0,
            f"{Tematres().pausa(cfg_pausa)} "
            f"{Tematres(chamar_stub).pausa(cfg)}")
    # A pausa é esperada entre requisições, e não antes da primeira; o `sleep` é trocado
    # para não esperar de fato.
    def esperas_de(pausa):
        esperas = []
        original_sleep = TM.time.sleep
        TM.time.sleep = esperas.append
        try:
            rede_ = TM.Rede(lambda end, task, arg: (f"{end}?task={task}", {}), pausa=pausa)
            rede_("e", "search", "x")
            rede_("e", "search", "y")
        finally:
            TM.time.sleep = original_sleep
        return esperas

    esperas_25, esperas_0 = esperas_de(2.5), esperas_de(0)
    g.testa("pausa configurada: 2,5 s entre requisições, nenhuma espera antes da primeira",
            esperas_25 == [2.5, 2.5], f"{esperas_25}")
    g.testa("pausa zero: requisições em sequência, sem espera",
            esperas_0 == [], f"{esperas_0}")
    novas_tentativas(ctx, g, C, chamar_stub)
    d = ctx.protocolo()
    tabelas = R.sincroniza(d, [])
    alvo = [t for t in tabelas if automaticos(d, t["faceta"], t["idioma"])]
    if len(alvo) < 4:
        g.falha("rede: menos de quatro termos com instrumento Automático")
        return
    gravacoes = []

    def roda(chamar, tabs):
        try:
            V.consulta_pendentes(d, tabs, TM.Rede(chamar, pausa=0),
                                 lambda: gravacoes.append(len([t for t in tabs
                                                               if R.consultado(t)])),
                                 emite=lambda x: None)
            return None
        except FonteExterna as e:
            return str(e)

    primeiro = automaticos(d, alvo[0]["faceta"], alvo[0]["idioma"])[0]["endereco"]
    chamar, feitas = rede_falsa(falhas={(primeiro, "fetchVocabularyData"): "erro de rede"})
    tabs = copy.deepcopy(tabelas)
    erro = roda(chamar, tabs)
    g.testa("pré-checagem: erro de rede nos metadados interrompe antes de qualquer termo, "
            "sem segunda requisição",
            erro is not None and "pré-checagem" in erro and len(feitas) == 1
            and not any(R.consultado(t) for t in tabs), f"{erro} {feitas}")
    g.testa("pré-checagem: a primeira requisição a um endereço é a dos metadados",
            feitas[:1] == [(primeiro, "fetchVocabularyData", "")], f"{feitas[:1]}")

    # 429 na busca do terceiro termo: os dois anteriores ficam gravados, o terceiro fica
    # aguardando consulta sem resultado parcial, e nenhuma requisição segue a falha.
    terceiro = alvo[2]
    insts3 = automaticos(d, terceiro["faceta"], terceiro["idioma"])
    chamar, feitas = rede_falsa(
        falhas={(insts3[-1]["endereco"], "search", terceiro["termo_informado"]):
                "limite excedido (HTTP 429)"})
    tabs = copy.deepcopy(tabelas)
    gravacoes.clear()
    erro = roda(chamar, tabs)
    t3 = next(t for t in tabs if R.chave_de(t) == R.chave_de(terceiro))
    g.testa("429 no terceiro termo: os dois anteriores consultados e gravados, o terceiro "
            "aguardando consulta, sem resultado parcial",
            erro is not None and "429" in erro and insts3[-1]["sigla"] in erro
            and repr(terceiro["termo_informado"]) in erro
            and [R.consultado(t) for t in tabs[:tabs.index(t3)]
                 if automaticos(d, t["faceta"], t["idioma"])] == [True, True]
            and set(t3) == set(R.CAMPOS_ID) and gravacoes and gravacoes[-1] == 2,
            f"{erro} {t3} {gravacoes}")
    g.testa("429: nenhuma requisição depois da falha",
            feitas[-1][1:] == ("search", terceiro["termo_informado"]), f"{feitas[-2:]}")

    # Recusa na pré-checagem do segundo endereço: nada depois dela.
    enderecos = list(dict.fromkeys(i["endereco"] for t in alvo
                                   for i in automaticos(d, t["faceta"], t["idioma"])))
    if len(enderecos) < 2:
        g.falha("pré-checagem: o protocolo não tem dois endereços")
        return
    chamar, feitas = rede_falsa(falhas={(enderecos[1], "fetchVocabularyData"):
                                        "bloqueio (HTTP 403)"})
    tabs = copy.deepcopy(tabelas)
    erro = roda(chamar, tabs)
    g.testa("pré-checagem recusada no segundo endereço: para ali, sem tentar outro "
            "endereço, e o já consultado fica gravado",
            erro is not None and "403" in erro
            and feitas[-1] == (enderecos[1], "fetchVocabularyData", "")
            and sum(1 for e, t, _ in feitas if t == "fetchVocabularyData") == 2,
            f"{erro} {feitas[-2:]}")


# ------------------------------------------------- linha esperada e conferência cruzada
def classificacao(ctx, g):
    """Regra da linha esperada sobre recomendação e aceite, e a conferência cruzada QT ×
    registro, sobre registros em memória e cópias do protocolo."""
    from ..coerencia import conferir, relatos                       # noqa: PLC0415
    from ..termos import decisao as D                               # noqa: PLC0415
    from . import registro_coerente, resultado                      # noqa: PLC0415
    t, d = DP.dados(ctx), ctx.protocolo()
    livre, desc, rel = (r.interno for r in LINHAS_CT)
    f = next((x for x in d["tabelas"] for i in d["idiomas"] if x["linhas"][i][livre]), None)
    if f is None:
        g.falha("nenhum termo em 'Termo livre'")
        return
    idioma = next(i for i in d["idiomas"] if f["linhas"][i][livre])
    termo = f["linhas"][idioma][livre][0]
    fid = f["id"]
    ident = {"faceta": fid, "idioma": idioma, "termo_informado": termo}

    def linha(**campos):
        return D.esperada(D.linhas_esperadas(d, [{**ident, **campos}]), fid, idioma, termo)

    casos_ = [
        ("`aceite_ReT = true` + `descritor` → Descritores correspondentes",
         dict(classificacao_recomendada="descritor", aceite_ReT=True), desc),
        ("`aceite_ReT = true` + `sinônimo` → Termos sinônimos ou relacionados",
         dict(classificacao_recomendada="sinônimo", aceite_ReT=True), rel),
        ("`aceite_ReT = false` + `descritor` → sem linha esperada",
         dict(classificacao_recomendada="descritor", aceite_ReT=False), None),
        ("aceite ausente + `descritor` → sem linha esperada",
         dict(classificacao_recomendada="descritor"), None),
        ("`aceite_ReT = true` sem recomendação → sem linha esperada", dict(aceite_ReT=True),
         None),
    ]

    def avalia():
        return [(r, linha(**c)) for r, c, e in casos_ if linha(**c) != e]
    erradas = avalia()
    for rotulo, _, _ in casos_:
        g.testa(f"linha esperada: {rotulo}", rotulo not in [x for x, _ in erradas],
                f"{erradas}")
    g.testa("linha esperada: registro ausente → sem linha esperada",
            D.esperada(D.linhas_esperadas(d, None), fid, idioma, termo) is None)
    original = D.aceito
    D.aceito = lambda tab: R.aceite(tab) is not None
    try:
        desligada = avalia()
    finally:
        D.aceito = original
    g.testa("linha esperada: com `aceite_ReT = false` tratado como `true`, o caso do aceite "
            "recusado falha (o caso falharia)",
            any("`aceite_ReT = false`" in x for x, _ in desligada), f"{desligada}")
    escrito = escreve([{**ident, "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA, "aceite_ReT": True,
                          "termo_adotado": "x"}])
    texto_fora = R.Textos(escrito.termos.replace(
        "aceite_ReT = true", 'aceite_ReT = "aceito"'))
    cod, msgs = resultado(lambda: R.le(texto_fora, "registro"))
    g.testa("linha esperada: `aceite_ReT` fora do domínio reprova a leitura do arquivo de "
            "termos (PROTOCOLO_ILEGIVEL), nomeando o valor",
            cod == Saida.PROTOCOLO_ILEGIVEL and "'aceito'" in msgs[0]
            and "não é booleano" in msgs[0], f"{cod.name} {msgs[:1]}")

    # Conferência cruzada: o registro coerente com o quadro, com a tabela do termo trocada.
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)

    def com(em_dia=False, **campos):
        tabs = [({**ident, **campos} if R.chave_de(x) == R.chave_de(ident) else x)
                for x in base]

        def confere(m):
            cx = DP.com_dados(ctx, m).com_validacao(escreve(tabs))
            return conferir(procedimentos_em_dia(cx) if em_dia else cx)
        return confere

    def cel(texto, linha_, funcao, idioma_=idioma):
        return DP.edita_celula(texto, fid, linha_, idioma_, funcao)
    sem_termo = lambda c: [x for x in c if x != termo]  # noqa: E731
    movido = cel(cel(t, livre, sem_termo), desc, lambda c: c + [termo])
    REP = Saida.REPROVADO
    g.espera("validação completa: termo com `aceite_ReT = true` sem recomendação movido para Descritores",
             movido, t, com(aceite_ReT=True, consultado_em=DATA, origem_da_consulta=R.ORIGEM_AUTOMATICA,
                            termos_localizados=[R.SEM_SUGESTOES]), REP,
             (repr(termo), "não há `aceite_ReT = true` + `descritor`", "pelo registro da validação"))
    cod, msgs = resultado(lambda: com()(movido))
    ctx_i = DP.com_dados(ctx, movido).com_validacao(escreve(
        [(ident if R.chave_de(x) == R.chave_de(ident) else x) for x in base]))
    g.testa("validação incompleta (um termo sem aceite): termo em Descritores sem `aceite_ReT = true` + "
            "`descritor` é relatado, sem reprovar",
            not any("não há `aceite_ReT = true` + `descritor`" in m for m in msgs)
            and any("validação incompleta" in x and repr(termo) in x
                    and "não há `aceite_ReT = true` + `descritor`" in x
                    for x in relatos(ctx_i, ctx_i.protocolo())), f"{cod.name} {msgs[:2]}")
    from ..termos.consistencia import validacao_completa            # noqa: PLC0415
    g.testa("validação completa só com aceite em todo termo do quadro",
            validacao_completa(d, base) and not validacao_completa(d, None)
            and not validacao_completa(d, [x for x in base if R.chave_de(x) !=
                                           R.chave_de(ident)] + [ident]))
    original = validacao_completa
    CN.validacao_completa = lambda dd, tt: True
    try:
        cod_d, msgs_d = resultado(lambda: com()(movido))
    finally:
        CN.validacao_completa = original
    g.testa("com a condição de validação completa desligada, o termo sem aceite reprova "
            "(o caso da validação incompleta falharia)",
            any("não há `aceite_ReT = true` + `descritor`" in m for m in msgs_d), f"{msgs_d[:1]}")
    g.espera("termo com `não` + `descritor` movido para Descritores", movido, t,
             com(classificacao_recomendada="descritor", aceite_ReT=False), REP,
             (repr(termo), "não há `aceite_ReT = true` + `descritor`"))
    g.espera("`aceite_ReT = true` + `descritor` ainda em Termo livre", DP.igual(t), t,
             com(classificacao_recomendada="descritor", aceite_ReT=True), REP,
             (repr(termo), f"a linha esperada é {R_DESCRITORES.texto!r}"))
    cod, msgs = resultado(
        lambda: com(em_dia=True, classificacao_recomendada="descritor", aceite_ReT=True)(movido))
    g.testa("`aceite_ReT = true` + `descritor` na linha de descritores: nenhuma reprovação de "
            "classificação, só a STR em outra ordem (procedimentos regenerados para o quadro "
            "editado, que isolam a ordem do selo)",
            bool(msgs) and all("ordem diferente" in m for m in msgs), f"{cod.name} {msgs[:2]}")

    editorial = cel(cel(t, livre, sem_termo), rel, lambda c: c + [termo])
    cod, msgs = resultado(lambda: com()(editorial))
    # Sem aceite: o aceite sem recomendação não é relatado (`relato_da_classificacao`).
    ctx_e = DP.com_dados(ctx, editorial).com_validacao(escreve(
        [(ident if R.chave_de(x) == R.chave_de(ident) else x) for x in base]))
    g.testa("termo sem aceite em 'Termos sinônimos ou relacionados' não reprova pela "
            "classificação e vai ao relato",
            editorial != t and not any("a linha esperada" in m and repr(termo) in m
                                       for m in msgs)
            and any("editorial" in x and repr(termo) in x
                    for x in relatos(ctx_e, ctx_e.protocolo())), f"{cod.name} {msgs[:2]}")
    g.espera("`aceite_ReT = true` + `descritor` em 'Termos sinônimos ou relacionados'", editorial, t,
             com(classificacao_recomendada="descritor", aceite_ReT=True), REP,
             (repr(termo), f"a linha esperada é {R_DESCRITORES.texto!r}"))
    tabs_r = [({**ident, "classificacao_recomendada": "sinônimo", "aceite_ReT": True}
               if R.chave_de(x) == R.chave_de(ident) else x) for x in base]
    ctx_r = ctx.com_validacao(escreve(tabs_r))
    cod, msgs = resultado(lambda: conferir(ctx_r))
    g.testa("`aceite_ReT = true` + `sinônimo` ainda em 'Termo livre' não reprova e vai ao relato",
            not any("a linha esperada" in m and repr(termo) in m for m in msgs)
            and any("recomenda 'Termos sinônimos ou relacionados'" in x and repr(termo) in x
                    for x in relatos(ctx_r, ctx_r.protocolo())), f"{cod.name} {msgs[:2]}")

    variante = termo.upper() if termo.upper() != termo else termo.lower()
    duplicado = cel(t, livre, lambda c: c + [variante] if c else [termo, variante])
    cod, msgs = resultado(lambda: com()(duplicado))
    na_str = sum(1 for x in d["strings"][fid]["literais"]
                 if x.casefold() == termo.casefold())
    g.testa("termo repetido na mesma célula do QT reprova, e a STR traz a forma uma vez",
            duplicado != t and na_str == 1
            and any("repetido na linha" in m and repr(termo) in m for m in msgs),
            f"{cod.name} {na_str} na STR {msgs[:2]}")
    repetido = cel(t, desc, lambda c: [termo])
    g.espera("termo em duas linhas do mesmo QT e idioma", repetido, t, com(), REP,
             (repr(termo), "mais de uma linha", f["ct"]))
    g.espera("aceite_ReT fora do domínio no registro", DP.igual(t), t,
             lambda m: conferir(DP.com_dados(ctx, m).com_validacao(
                 (lambda e: R.Textos(e.termos.replace(
                     "\naceite_ReT = true", '\naceite_ReT = "aceito"', 1)))(escreve(base)))),
             Saida.PROTOCOLO_ILEGIVEL, ("não é booleano", "'aceito'"))
    g.espera("registro ilegível", DP.igual(t), t,
             lambda m: conferir(DP.com_dados(ctx, m).com_validacao(
                 R.Textos('[[termos]]\nidioma = "pt"\n'))),
             Saida.PROTOCOLO_ILEGIVEL, ("falta o campo obrigatório", "faceta"))
    outro = next((i for i in d["idiomas"] if i != idioma), None)
    if outro:
        mesma = cel(t, livre, lambda c: c + [termo], outro)
        cod, msgs = resultado(lambda: com()(mesma))
        g.testa("mesma forma em Termo livre de dois idiomas reprova como duplicata, e a "
                "forma consta uma única vez do QT",
                mesma != t and any("duplicata no QT" in m and repr(termo) in m for m in msgs),
                f"{cod.name} {msgs[:1]}")

        # Remoção da duplicata: a linha vence o idioma, e o acento distingue entre idiomas.
        from .. import coerencia as CO                              # noqa: PLC0415
        from ..termos import quadro as Q                            # noqa: PLC0415
        d_dup = copy.deepcopy(d)
        fd = next(x for x in d_dup["tabelas"] if x["id"] == fid)
        fd["linhas"][idioma][livre] = [x for x in fd["linhas"][idioma][livre]
                                       if x != termo]
        fd["linhas"][idioma][rel] = fd["linhas"][idioma][rel] + [termo]
        fd["linhas"][outro][desc] = fd["linhas"][outro][desc] + [termo]
        plano = Q.planeja(d_dup, [])
        g.testa("duplicata: a linha vence o idioma — sobrevive a de 'Descritores "
                "correspondentes' no idioma não nativo, e a de 'Termos sinônimos ou "
                "relacionados' no nativo é retirada",
                termo in plano.linhas[fid][outro][desc]
                and termo not in plano.linhas[fid][idioma][rel]
                and any("retirar" in x and "duplicata de" in x for x in plano.aplicaveis),
                f"{plano.linhas[fid][outro][desc]} / {plano.linhas[fid][idioma][rel]}")
        original_prio = CN.PRIORIDADE_LINHA
        CN.PRIORIDADE_LINHA = {k: -v for k, v in original_prio.items()}
        try:
            invertida = Q._retiradas(fd, d_dup["idiomas"])
        finally:
            CN.PRIORIDADE_LINHA = original_prio
        g.testa("precedência desligada: com a linha invertida, a ocorrência nativa de "
                "'Termos sinônimos ou relacionados' sobreviveria (o caso falharia)",
                any(s[2] == termo and s[0] == idioma and s[1] == rel
                    and r[2] == termo and r[0] == outro and r[1] == desc
                    for s, r in invertida), f"{invertida}")

        # Acento preservado entre idiomas: a grafia que só difere no acento é outra forma.
        acentuada, sem_acento = "grafía do autoteste", "grafia do autoteste"
        fd["linhas"][idioma][rel] = [x for x in fd["linhas"][idioma][rel]
                                     if x not in (termo, sem_acento)] + [sem_acento]
        fd["linhas"][outro][desc] = [x for x in fd["linhas"][outro][desc]
                                     if x not in (termo, acentuada)] + [acentuada]
        ret = Q._retiradas(fd, d_dup["idiomas"])
        g.testa("duplicata: o acento preservado entre idiomas distingue a forma — a grafia "
                "que só difere no acento não é retirada",
                not any(x[2] in (acentuada, sem_acento) for par in ret for x in par),
                f"{ret}")
        original_mf = CN.mesma_forma
        CN.mesma_forma = lambda a, ia, b, ib: normaliza(a) == normaliza(b)
        try:
            sem_acento_ret = Q._retiradas(fd, d_dup["idiomas"])
        finally:
            CN.mesma_forma = original_mf
        g.testa("acento ignorado: com a comparação sem acento entre idiomas, a grafia que "
                "só difere no acento seria retirada (o caso falharia)",
                any(x[2] in (acentuada, sem_acento) for par in sem_acento_ret for x in par),
                f"{sem_acento_ret}")

        # Cadeia: uma terceira ocorrência não pode unir duas formas distintas. A ponta
        # acentuada (Descritores, es) e a não acentuada (Termo livre, pt) diferem entre
        # idiomas; a intermediária (Relacionados, es) é a mesma forma das duas e sai.
        d_cad = copy.deepcopy(d)
        fc = next(x for x in d_cad["tabelas"] if x["id"] == fid)
        cad_pt, cad_es = "taxonomia corrente", "taxonomía corrente"
        for i in d_cad["idiomas"]:
            for c in (livre, rel, desc):
                fc["linhas"][i][c] = [x for x in fc["linhas"][i][c]
                                      if x not in (cad_pt, cad_es)]
        fc["linhas"][idioma][livre] = fc["linhas"][idioma][livre] + [cad_pt]
        fc["linhas"][outro][rel] = fc["linhas"][outro][rel] + [cad_pt]
        fc["linhas"][outro][desc] = fc["linhas"][outro][desc] + [cad_es]
        ret_cad = Q._retiradas(fc, d_cad["idiomas"])
        removidas_cad = {(r[2], r[0], r[1]) for _, r in ret_cad}
        g.testa("duplicata: a cadeia não une formas distintas — a intermediária sai e as "
                "duas pontas, que o acento distingue, sobrevivem",
                (cad_pt, outro, rel) in removidas_cad
                and (cad_es, outro, desc) not in removidas_cad
                and (cad_pt, idioma, livre) not in removidas_cad
                and sum(r[2] in (cad_pt, cad_es) for _, r in ret_cad) == 1,
                f"{ret_cad}")
        probs_cad = [str(x) for x in CN.problemas_duplicata(d_cad) if "corrente" in str(x)]
        g.testa("duplicata: na cadeia, a detecção relata a intermediária só com a ponta da "
                "mesma forma, sem arrastar a forma distinta da outra ponta",
                len(probs_cad) == 1 and probs_cad[0].count(repr(cad_pt)) == 1,
                f"{probs_cad}")

        def _uniao(ocorrencias_, prioridade_, nativa_=None):
            """O agrupamento por união (o que a cadeia tinha), só para a contraprova."""
            n_ = len(ocorrencias_)
            pai = list(range(n_))

            def raiz(x):
                while pai[x] != x:
                    pai[x] = pai[pai[x]]
                    x = pai[x]
                return x

            for a in range(n_):
                for b in range(a + 1, n_):
                    if CN.mesma_forma(ocorrencias_[a][2], ocorrencias_[a][0],
                                      ocorrencias_[b][2], ocorrencias_[b][0]):
                        ra, rb = raiz(a), raiz(b)
                        if ra != rb:
                            pai[rb] = ra
            grupos = {}
            for k in range(n_):
                grupos.setdefault(raiz(k), []).append(k)
            saida = []
            for idxs in grupos.values():
                if len(idxs) < 2:
                    continue
                sob = min(idxs, key=lambda k: (prioridade_[ocorrencias_[k][1]],
                                               0 if ocorrencias_[k][0] == nativa_ else 1, k))
                saida.append((ocorrencias_[sob],
                              [ocorrencias_[k] for k in idxs if k != sob]))
            return saida

        original_grupos = CN.grupos_duplicata
        CN.grupos_duplicata = _uniao
        try:
            ret_uniao = Q._retiradas(fc, d_cad["idiomas"])
        finally:
            CN.grupos_duplicata = original_grupos
        g.testa("cadeia desligada: com o agrupamento por união, a intermediária arrastaria a "
                "forma distinta da outra ponta (o caso falharia)",
                sum(r[2] in (cad_pt, cad_es) for _, r in ret_uniao) == 2,
                f"{ret_uniao}")

    # Registro ausente: validação incompleta; o termo em Descritores é relatado.
    em_desc = [(ff, i, x) for ff in d["tabelas"] for i in d["idiomas"]
               for x in ff["linhas"][i][desc]]
    cod, msgs = resultado(lambda: conferir(ctx.com_validacao(None)))
    ctx_a = ctx.com_validacao(None)
    rel_a = relatos(ctx_a, ctx_a.protocolo())
    g.testa("registro ausente: a ausência é um problema só, e o termo em Descritores é "
            "relatado como validação incompleta, sem reprovar",
            bool(em_desc) and not any("não há `aceite_ReT = true` + `descritor`" in m for m in msgs)
            and all(any(repr(x) in r and "validação incompleta" in r for r in rel_a)
                    for _, _, x in em_desc)
            and sum("arquivo de termos ausente" in m for m in msgs) == 1,
            f"{cod.name} {msgs[:2]}")

    # O documento corrente não tem célula vazia no quadro: a base do autoteste é uma cópia
    # sintética com uma coluna de idioma sem termo, que não muda STR, procedimentos nem
    # registro.
    ctx_v = com_celula_vazia(ctx)
    dv = ctx_v.protocolo()
    vazias = [(x["id"], i, c) for x in dv["tabelas"] for i in dv["idiomas"]
              for c in (desc, rel) if not x["linhas"][i][c]]
    cod, msgs = resultado(lambda: conferir(procedimentos_em_dia(ctx_v)))
    g.testa("célula vazia no QT não reprova (cópia sintética com célula vazia aprova)",
            bool(vazias) and cod == Saida.OK, f"{len(vazias)} vazias, {cod.name} {msgs[:1]}")


# --------------------------------------------------------- conferência estrutural do QT
def estruturais(ctx, g):
    """Contagem por faceta e idioma, pareamento por forma normalizada entre idiomas, limite
    lexical declarado e o caso desligado: a conferência não reprova."""
    from ..coerencia import conferir, relatos                      # noqa: PLC0415
    from . import resultado                                        # noqa: PLC0415

    d = ctx.protocolo()
    linhas = relatos(ctx, d)
    texto = "\n".join(linhas)
    f = d["tabelas"][0]
    i = d["idiomas"][0]
    contagem = ", ".join(f"{r.texto} {len(f['linhas'][i][r.interno])}" for r in LINHAS_CT)
    vazias = any(not f["linhas"][i][r.interno] for r in LINHAS_CT)
    g.testa("conferência estrutural: contagem por linha e células vazias",
            contagem in texto and (not vazias or "células vazias" in texto), contagem)

    # Pareamento entre idiomas, sobre cópias do quadro em memória: a mesma grafia em
    # linhas diferentes é relatada; a grafia que só difere no acento (taxonomia pt,
    # taxonomía es) é outra forma e não é relatada.
    nativa, outra = d["idiomas"][0], d["idiomas"][-1]
    livre, rel = R_LIVRE.interno, R_RELACIONADOS.interno

    def com_par(forma_nativa, forma_outra):
        dc = copy.deepcopy(d)
        fc = dc["tabelas"][0]
        fc["linhas"][nativa][livre] = fc["linhas"][nativa][livre] + [forma_nativa]
        fc["linhas"][outra][rel] = fc["linhas"][outra][rel] + [forma_outra]
        return dc
    iguais = CN.formas_entre_idiomas(com_par("forma do autoteste", "forma do autoteste"))
    g.testa("conferência entre idiomas: a mesma grafia em linhas diferentes é relatada, com "
            "a grafia e a linha de cada idioma",
            any("'forma do autoteste'" in x and R_LIVRE.texto in x
                and R_RELACIONADOS.texto in x for x in iguais), f"{iguais}")
    acentos = CN.formas_entre_idiomas(com_par("taxonomia do autoteste",
                                              "taxonomía do autoteste"))
    g.testa("conferência entre idiomas: a grafia que só difere no acento é outra forma, e "
            "não é relatada",
            not any("autoteste" in x for x in acentos), f"{acentos}")
    original = CN.grafia_entre_idiomas
    CN.grafia_entre_idiomas = normaliza
    try:
        sem = CN.formas_entre_idiomas(com_par("taxonomia do autoteste", "taxonomía do autoteste"))
    finally:
        CN.grafia_entre_idiomas = original
    g.testa("comparando sem os acentos, a grafia com acento diferente seria relatada (o caso "
            "falharia)", any("autoteste" in x for x in sem), f"{sem}")
    juntos = [x for x in linhas if "fatores de rendimento escolar" in x
              and "educational environment" in x]
    g.testa("conferência estrutural: declara o limite lexical e não pareia formas "
            "diferentes do mesmo conceito",
            "A conferência entre idiomas é LEXICAL" in texto and not juntos, f"{juntos[:1]}")
    sem = relatos(ctx, d, estrutural=False)
    g.testa("conferência estrutural: desligada, a contagem e o pareamento faltam (o caso "
            "falharia)",
            "A conferência entre idiomas é LEXICAL" not in sem
            and not any("aparece em linhas diferentes entre idiomas" in x for x in sem))
    cod, msgs = resultado(lambda: conferir(ctx))
    g.testa("conferência estrutural não reprova: nenhuma mensagem dela em documentos "
            "validar",
            not any("células vazias" in m or "aparece em linhas diferentes" in m for m in msgs),
            f"{cod.name} {msgs[:1]}")


# --------------------------------------------- orientação dos achados e relato da classificação
def orientacao(ctx, g):
    """Todo tipo de achado com ação tem orientação, e o tipo novo sem entrada falha; a
    orientação é uma por tipo, não por ocorrência, não existe para medida e não muda o
    código de saída."""
    from .. import achados as A                                    # noqa: PLC0415
    from .. import adaptadores as AD                               # noqa: PLC0415
    from ..coerencia import cmd_conferir, conferir                 # noqa: PLC0415
    forma_sd = f"{AD.I_SD.prefixo}n"

    esperados = {A.CLASSIFICACAO: ("termos validar --gravar",),
                 A.FLEXAO_ORFA: ("[protocolo] termos",),
                 A.FORA_DA_LISTA: (ctx.config.valor("protocolo.termos"), "`subconjuntos`",
                                   "`reducao`", "buscas gerar --base eric --gravar"),
                 A.PROCEDIMENTO_DIFERENTE: ("buscas gerar --base eric --gravar",),
                 A.PROTOCOLO_LEGIVEL_DEFASADO: ("protocolo gerar --gravar", "[protocolo]"),
                 A.SONDAGEM_SEM_ELEMENTO: ("buscas/eric/sondagens.toml", "`elementos`",
                                           'apura = "retorno"'),
                 A.SONDAGEM_SEM_RESULTADO: (f"buscas sondar --base eric --sondagem "
                                            f"<{forma_sd}>",
                                            "--retorno", "--folha", "--lote")}
    for tipo, trechos in esperados.items():
        texto = " ".join(A.orientacao([A.Relato("x", tipo, "eric")], cfg=ctx.config))
        g.testa(f"orientação do tipo {tipo}: nomeia o que ajustar e o comando",
                bool(texto) and all(t in texto for t in trechos), texto)
    tres = [A.Relato(f"órfã {n}", A.FLEXAO_ORFA) for n in range(3)]
    g.testa("orientação: uma só por tipo, e não por ocorrência",
            len(A.orientacao(tres)) == 1, f"{A.orientacao(tres)}")
    duas_sondagens = [A.Relato(f"eric: sondagem {sd} sem resultado registrado",
                               A.SONDAGEM_SEM_RESULTADO, "eric")
                      for sd in (f"{AD.I_SD.prefixo}11", f"{AD.I_SD.prefixo}22")]
    linhas_duas = A.formata_bloco("RELATOS (não reprovam):", duas_sondagens, ctx.config)
    setas = [x.strip() for x in linhas_duas if x.strip().startswith("→")]
    texto_bloco = " ".join(x.strip() for x in linhas_duas)
    g.testa("orientação: duas sondagens sem resultado trazem uma só orientação",
            len(setas) == 1
            and all(t in texto_bloco for t in ("buscas sondar", "--retorno", "--folha",
                                               "--lote")),
            f"{linhas_duas}")
    misto = [A.Relato("a", A.FLEXAO_ORFA), A.Relato("b", A.CLASSIFICACAO),
             A.Relato("c", A.FLEXAO_ORFA)]
    g.testa("orientação: na ordem em que os tipos aparecem no bloco",
            [t.split(":")[0] for t in A.orientacao(misto)] == ["exceção de flexão órfã",
                                                               "classificação"],
            f"{A.orientacao(misto)}")
    medida = [A.Relato("m", t) for t in sorted(A.SEM_ACAO)] + [A.Relato("sem tipo")]
    g.testa("orientação: o bloco só de medida não traz orientação",
            A.orientacao(medida) == [], f"{A.orientacao(medida)}")
    g.testa("orientação: a tabela e a lista de medida não se sobrepõem",
            not set(A.ORIENTACAO) & A.SEM_ACAO)
    achados_medida = [
        A.Relato(f"eric: cobertura de {ident(I_FCT, 1)} — STR visual 1/1 termos",
                 A.COBERTURA, "eric"),
        A.Relato("eric: contagem por idioma", A.CONTAGEM_REDUNDANTE, "eric")]
    with em_verboso(True):
        bloco_medida = A.formata_bloco("RELATOS (não reprovam):", achados_medida,
                                       ctx.config)
    g.testa("bloco RELATOS só de medida, no modo verboso, traz o bloco e não traz orientação",
            bloco_medida and bloco_medida[0] == "RELATOS (não reprovam):"
            and not any(x.strip().startswith("→") for x in bloco_medida),
            f"{bloco_medida}")
    with em_verboso(False):
        vazio_medida = A.formata_bloco("RELATOS (não reprovam):", achados_medida,
                                       ctx.config)
    g.testa("bloco RELATOS só de medida no modo enxuto fica vazio, sem cabeçalho",
            vazio_medida == [], f"{vazio_medida}")
    orfas = [A.Relato(f"exceção de flexão órfã: 'orfã{n}' (pt) não está em nenhuma STR",
                      A.FLEXAO_ORFA) for n in range(3)]
    bloco_orfas = A.formata_bloco("RELATOS (não reprovam):", orfas, ctx.config)
    setas_orfas = [x.strip() for x in bloco_orfas if x.strip().startswith("→")]
    texto_orfas = " ".join(x.strip() for x in bloco_orfas)
    g.testa("orientação de órfãs: três exceções trazem uma só orientação, nomeando "
            "`[protocolo] termos`",
            len(setas_orfas) == 1 and "[protocolo] termos" in texto_orfas,
            f"{bloco_orfas}")
    def levanta(funcao):
        try:
            funcao()
        except ValueError as e:
            return str(e)
        return ""
    erro = levanta(lambda: A.Relato("tipo novo", "tipo_novo_sem_entrada"))
    g.testa("tipo novo de achado sem orientação e fora da medida falha, nomeando o tipo",
            "tipo_novo_sem_entrada" in erro, f"{erro!r}")
    sem_entrada = {t: f for t, f in A.ORIENTACAO.items() if t != A.FLEXAO_ORFA}
    erro = levanta(lambda: A.orientacao(tres, sem_entrada))
    g.testa("tipo com ação sem entrada na tabela falha, nomeando o tipo",
            A.FLEXAO_ORFA in erro, f"{erro!r}")
    erro = levanta(lambda: A.Problema("sem tipo nem ação"))
    g.testa("Problema REPROVADO sem tipo com orientação e sem ação falha na criação",
            "exige tipo com orientação" in erro, f"{erro!r}")
    erro = levanta(lambda: A.Problema("só medida", tipo=A.COBERTURA))
    g.testa("Problema REPROVADO de tipo de medida sem ação falha na criação",
            "exige tipo com orientação" in erro, f"{erro!r}")
    g.testa("Problema REPROVADO aceita tipo com orientação ou ação própria, e outro "
            "código não exige ação",
            A.Problema("com tipo", tipo=A.CLASSIFICACAO).acao is None
            and A.Problema("com ação", acao="corrigir").acao == "corrigir"
            and A.Problema("dado", Saida.DADOS).acao is None)
    from ..erros import Reprovado                                # noqa: PLC0415
    erro = levanta(lambda: Reprovado("sem ação"))
    g.testa("Reprovado sem ação falha na criação", "exige ação corretiva" in erro, f"{erro!r}")
    g.testa("Reprovado com ação guarda a ação", Reprovado("com ação", "corrigir").acao == "corrigir")

    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = cmd_conferir(ctx)
    g.testa("a orientação não altera o código de saída de `documentos validar`",
            codigo == conferir(ctx).codigo, f"{codigo}")
    from .. import coerencia as CO                                  # noqa: PLC0415
    from ..saida import (ACAO_NAO_DECLARADA, TITULO_ACOES,              # noqa: PLC0415
                         acoes as acoes_do_coletor, bloco_acoes, em_acoes, garante_acao,
                         linha_final)
    reprovado = CO.Resultado([A.Problema("problema de ensaio", tipo=A.CLASSIFICACAO)])
    original = CO.conferir
    CO.conferir = lambda c: reprovado
    saida = io.StringIO()
    with em_acoes():
        try:
            with contextlib.redirect_stdout(saida):
                codigo = cmd_conferir(ctx)
        finally:
            CO.conferir = original
        acoes_coletadas = acoes_do_coletor()
    texto = saida.getvalue()
    bloco_problemas = texto.split("PROBLEMAS:", 1)[-1] if "PROBLEMAS:" in texto else ""
    bloco_acoes_txt = "\n".join(bloco_acoes(acoes_coletadas))
    bloco_problemas_junto = " ".join(bloco_problemas.split())
    bloco_acoes_junto = " ".join(bloco_acoes_txt.split())
    g.testa("bloco PROBLEMAS sem orientação: as ações ficam para o bloco AÇÕES CORRETIVAS "
            "e o código de saída continua o da conferência",
            codigo == Saida.REPROVADO and "problema de ensaio" in texto
            and "→" not in bloco_problemas
            and "termos validar --gravar" not in bloco_problemas_junto
            and "AÇÕES CORRETIVAS" in bloco_acoes_txt
            and "termos validar --gravar" in bloco_acoes_junto,
            f"{codigo} {texto!r} {acoes_coletadas!r}")
    for codigo in (Saida.DADOS, Saida.PROTOCOLO_ILEGIVEL):
        res = A.Resultado([A.Problema("falha de ensaio", codigo, tipo=A.CLASSIFICACAO)])
        with em_acoes():
            A.registra_acoes(res, ctx.config)
            coletadas = acoes_do_coletor()
        g.testa(f"registra_acoes registra a ação de {codigo.name} sem o aviso de ação não "
                "declarada",
                bool(coletadas) and not any(ACAO_NAO_DECLARADA in x for x in coletadas),
                f"{coletadas!r}")

    # Defeito injetado: `Problema(..., Saida.DADOS)` sem tipo nem ação não gera ação, e a
    # saída em DADOS que dele resulta é reprovada pela conferência de apresentação.
    from .interface import confere_acao                               # noqa: PLC0415
    p_dado = A.Problema("dado sem tipo nem ação", Saida.DADOS)
    with em_acoes():
        A.registra_acoes(A.Resultado([p_dado]), ctx.config)
        garante_acao()
        coletadas_dado = acoes_do_coletor()
    texto_dado = "\n".join(["RESUMO", "  - conferido", *bloco_acoes(coletadas_dado),
                              linha_final(Saida.DADOS)])
    achados_dado = confere_acao("comando DADOS sem ação", Saida.DADOS, texto_dado)
    norm = lambda texto: " ".join(str(texto).split())                 # noqa: E731
    g.testa("Problema DADOS sem tipo nem ação: `acoes_de` não devolve ação e a saída em "
            "DADOS sem ação é reprovada nomeando o comando",
            A.acoes_de([p_dado], ctx.config) == []
            and any("comando DADOS sem ação" in x
                    and norm(ACAO_NAO_DECLARADA) in norm(x) for x in achados_dado)
            and confere_acao("comando DADOS sem ação", Saida.DADOS, texto_dado,
                             ligada=False) == [],
            f"{A.acoes_de([p_dado], ctx.config)} {achados_dado!r} {texto_dado!r}")

    # Comando que captura `DadosInvalidos` registra a ação e sai com o bloco de ações
    # contendo ação real, sem o aviso de defeito do script.
    from ..avaliacao import comandos as CMD_AV                        # noqa: PLC0415
    casos_dados = (
        ("projeto avaliar", lambda cx_: CMD_AV.cmd_avaliar(
            cx_, types.SimpleNamespace(json=False, ligada=True))),
        ("projeto mostrar --dependencias --componente", lambda cx_: CMD_AV.cmd_impacto(
            cx_, types.SimpleNamespace(json=False))),
        ("projeto validar --dependencias", lambda cx_: CMD_AV.cmd_cascata(
            cx_, types.SimpleNamespace(json=False))))
    for nome_comando, executa_comando in casos_dados:
        cx_dado = ctx.com_avaliacao("")
        with em_acoes() as coletor_dado:
            buf_dado = io.StringIO()
            with contextlib.redirect_stdout(buf_dado):
                codigo_dado = executa_comando(cx_dado)
        bloco_dado = " ".join("\n".join(bloco_acoes(coletor_dado)).split())
        g.testa(f"`{nome_comando}` retorna DADOS por DadosInvalidos capturado, com bloco de "
                "ações e ação real",
                codigo_dado == Saida.DADOS and bool(coletor_dado)
                and not any(ACAO_NAO_DECLARADA in x for x in coletor_dado)
                and TITULO_ACOES in bloco_dado
                and "repetir o comando" in bloco_dado,
                f"{codigo_dado} {coletor_dado!r} {bloco_dado!r}")

    # Ponta a ponta: o termo da STR retirado da lista de uma base chega a `problemas_bases`
    # com o tipo "fora da lista" e a sigla, e a orientação nomeia o arquivo de termos, onde se
    # inclui a base em `subconjuntos` ou se declara a redução.
    from ..adaptadores import da_base                                 # noqa: PLC0415
    from ..dominio.termos import le_excecoes                               # noqa: PLC0415
    from ..cobertura import cobertura_base                         # noqa: PLC0415
    d = ctx.protocolo()
    excecoes = le_excecoes(ctx)
    achado = None
    for b in d["bases"]:
        base = da_base(ctx, d, b["sigla"]).derivado
        for k, bloco in enumerate(base["facetas"]):
            if bloco.get("radical") or not bloco["termos"]:
                continue
            mutante = {**base, "facetas": [dict(x) for x in base["facetas"]]}
            mutante.pop("_memo_chave", None)
            retirado = mutante["facetas"][k]["termos"][0]
            mutante["facetas"][k]["termos"] = mutante["facetas"][k]["termos"][1:]
            achados = [p for p in cobertura_base(mutante, d, excecoes)
                       if repr(retirado) in p and getattr(p, "tipo", None) == A.FORA_DA_LISTA]
            if achados:
                achado = (b["sigla"], retirado, mutante)
                break
        if achado:
            break
    if achado is None:
        g.falha("nenhum termo de bloco de base cuja retirada gere o achado fora da lista")
    else:
        sigla, retirado, mutante = achado
        original = CO.cobertura_base
        CO.cobertura_base = lambda base, dd, ex: (cobertura_base(mutante, dd, ex)
                                                  if base["base"]["sigla"] == sigla
                                                  else original(base, dd, ex))
        try:
            probs = CO.problemas_bases(ctx, d, igualdade=False)
        finally:
            CO.cobertura_base = original
        alvo = [p for p in probs if repr(retirado) in p and p.tipo == A.FORA_DA_LISTA
                and p.sigla == sigla]
        texto = " ".join(A.orientacao(alvo, cfg=ctx.config))
        g.testa(f"termo {retirado!r} retirado da lista de {sigla}: o problema chega com o "
                f"tipo fora da lista e a orientação nomeia o arquivo de termos",
                bool(alvo) and ctx.config.valor("protocolo.termos") in texto
                and "`subconjuntos`" in texto and "`reducao`" in texto
                and f"buscas gerar --base {sigla} --gravar" in texto, f"{probs[:2]}")
        texto_prob = "\n".join(A.formata_bloco("PROBLEMAS:", probs, ctx.config,
                                                 com_orientacao=False))
        texto_acoes = "\n".join(bloco_acoes(A.acoes_de(probs, ctx.config)))
        texto_acoes_junto = " ".join(texto_acoes.split())
        g.testa(f"termo {retirado!r} fora da lista: o bloco PROBLEMAS não traz orientação "
                "e o bloco AÇÕES CORRETIVAS traz uma só vez a orientação com as duas saídas "
                "e `buscas gerar --base SIGLA --gravar`",
                "→" not in texto_prob
                and "AÇÕES CORRETIVAS" in texto_acoes
                and texto_acoes_junto.count(f"buscas gerar --base {sigla} --gravar") == 1
                and all(t in texto_acoes_junto for t in (ctx.config.valor("protocolo.termos"),
                                                          "`subconjuntos`", "`reducao`")),
                f"{texto_prob[-200:]!r} // {texto_acoes!r}")


def forma_dos_blocos(ctx, g):
    """A forma textual dos blocos agrupa por base, põe ação antes de medida, quebra na largura
    em uso sem perder texto, resume a cobertura completa em uma linha e traz a orientação
    ao fim; o achado de base sem o prefixo da sigla reprova, e a omissão de um achado é
    detectada nomeando-o."""
    from .. import achados as A                                    # noqa: PLC0415
    from .. import coerencia as CO                                 # noqa: PLC0415
    d = ctx.protocolo()
    sigla_a, sigla_b = d["bases"][0]["sigla"], d["bases"][1]["sigla"]
    medida = A.Relato(f"{sigla_a}: cobertura de ensaio — STR visual 1/1 termos",
                      A.COBERTURA, sigla_a)
    acao = A.Relato(f"{sigla_a}: sondagem de ensaio sem elemento",
                    A.SONDAGEM_SEM_ELEMENTO, sigla_a)
    longa = A.Relato(
        f"{sigla_b}: " + " ".join(f"palavra{n:02d}" for n in range(1, 31)) + " fim",
        A.COBERTURA, sigla_b)
    solto = A.Relato("relato sem base de ensaio", A.COBERTURA)
    achados = [medida, solto, acao, longa]
    with em_verboso(True):
        linhas = A.formata_bloco("RELATOS (não reprovam):", achados, ctx.config)

    def indexa(predicado):
        return next(i for i, x in enumerate(linhas) if predicado(x))

    ia = indexa(lambda x: x.strip() == f"{sigla_a}:")
    ib = indexa(lambda x: x.strip() == f"{sigla_b}:")
    i_solto = indexa(lambda x: "relato sem base de ensaio" in x)
    i_acao = indexa(lambda x: "sondagem de ensaio sem elemento" in x)
    i_medida = indexa(lambda x: "cobertura de ensaio" in x)
    g.testa("forma textual: achados sem base antes dos grupos, e um grupo por sigla",
            i_solto < ia < i_acao < i_medida < ib, f"{i_solto} {ia} {i_acao} {i_medida} {ib}")
    conteudo_a = [x.strip().removeprefix("- ").strip() for x in linhas[ia + 1:ib]]
    g.testa("forma textual: o grupo não repete a sigla no texto de cada achado",
            all(not x.startswith(f"{sigla_a}: ") for x in conteudo_a), f"{conteudo_a}")
    with em_verboso(True):
        linhas_sem = A.formata_bloco("PROBLEMAS:", achados, ctx.config, com_orientacao=False)
    g.testa("bloco PROBLEMAS sem orientação: nenhuma seta no bloco e as ações em `acoes_de`",
            linhas_sem and not any(x.strip().startswith("→") for x in linhas_sem)
            and bool(A.acoes_de(achados, ctx.config)),
            f"{linhas_sem}")

    def texto_das_linhas(linhas_):
        partes = []
        for x in linhas_:
            s = x.strip()
            if s.startswith("- "):
                s = s[2:]
            elif s.startswith("→ "):
                s = s[2:]
            partes.append(s)
        return " ".join(partes)

    def falhas_da_forma(linhas_, lista):
        texto_ = texto_das_linhas(linhas_)
        falhas = []
        for a in lista:
            s = getattr(a, "sigla", None)
            esperado = str(a)[len(s) + 2:] if s else str(a)
            if esperado not in texto_:
                falhas.append(f"achado ausente: {esperado}")
        return falhas

    g.testa(f"forma textual: quebra em até {largura()} colunas, sem cortar texto",
            max(len(x) for x in linhas) <= largura()
            and not falhas_da_forma(linhas, achados),
            f"largura {max(len(x) for x in linhas)}; {falhas_da_forma(linhas, achados)}")
    g.testa("forma textual: achado de 180 caracteres ocupa mais de uma linha e o texto "
            "completo é recuperável juntando as linhas",
            len([x for x in linhas if "palavra" in x]) > 1
            and not falhas_da_forma(linhas, [longa]),
            f"{[len(x) for x in linhas]}")

    esperado_medida = str(medida)[len(sigla_a) + 2:]
    sem_ultimo = [a for a in achados if a is not medida]
    with em_verboso(True):
        linhas_mut = A.formata_bloco("RELATOS (não reprovam):", sem_ultimo, ctx.config)
    falhas_mut = falhas_da_forma(linhas_mut, achados)
    g.testa("forma textual: descartar o último achado de um grupo é detectado, nomeando o "
            "achado ausente",
            any(f"achado ausente: {esperado_medida}" == x for x in falhas_mut),
            f"{falhas_mut}")

    reais = CO.relatos_bases(ctx, d)
    with em_verboso(True):
        linhas_reais = A.formata_bloco("RELATOS (não reprovam):", reais, ctx.config)
    por_sigla = {}
    for r in reais:
        if r.tipo == A.COBERTURA and getattr(r, "dados", None):
            por_sigla.setdefault(r.sigla, []).append(r)
    siglas = {b["sigla"] for b in d["bases"]}

    def bloco_da_base(s):
        inicio = next(i for i, x in enumerate(linhas_reais) if x.strip() == f"{s}:")
        fim = next((i for i in range(inicio + 1, len(linhas_reais))
                    if linhas_reais[i].strip().removesuffix(":") in siglas), len(linhas_reais))
        return linhas_reais[inicio + 1:fim]

    for sigla, rs in por_sigla.items():
        bloco = bloco_da_base(sigla)
        texto_ = texto_das_linhas(bloco)
        # A cobertura é por faceta da questão; a STRX não tem relato de cobertura.
        facetas_da_questao = [k for k in d["strings"] if _consultavel({"faceta": k})]
        completa = len(rs) == len(facetas_da_questao) and all(
            r.dados["descobertos"] == 0 and r.dados["cobertos"] == r.dados["esperados"]
            and all(v["fora"] == 0 for v in r.dados["classes"].values()) for r in rs)
        facetas = [r.dados["faceta"] for r in rs]
        classes = list(dict.fromkeys(
            c for r in rs for c, v in r.dados["classes"].items() if v["esperados"]))
        if completa:
            g.testa(f"cobertura completa de {sigla}: uma linha só, nomeando facetas e "
                    f"classes",
                    texto_.count("cobertura") == 1
                    and all(f in texto_ for f in facetas)
                    and all(c in texto_ for c in classes),
                    f"{texto_[:200]!r}")
        else:
            g.testa(f"cobertura incompleta de {sigla}: o relato continua por faceta",
                    texto_.count("cobertura de") == len(rs), f"{texto_[:200]!r}")

    original = CO.relatos_bases
    ensaio = A.Relato(f"{sigla_a}: sondagem de ensaio sem elemento",
                      A.SONDAGEM_SEM_ELEMENTO, sigla_a)
    CO.relatos_bases = lambda c, dd: [ensaio]
    saida = io.StringIO()
    try:
        with contextlib.redirect_stdout(saida):
            codigo_orient = CO.cmd_validar_buscas(ctx)
    finally:
        CO.relatos_bases = original
    texto_saida = " ".join(saida.getvalue().split())
    g.testa("bloco RELATOS de `buscas validar` traz a orientação do achado com ação, "
            "nomeando o arquivo de sondagens da base, `elementos` e a alternativa",
            "RELATOS (não reprovam):" in texto_saida
            and f"{sigla_a}:" in texto_saida
            and "→ " in texto_saida and 'apura = "retorno"' in texto_saida
            and "elementos" in texto_saida and "sondagens.toml" in texto_saida
            and f"{sigla_a}: sondagem de ensaio" not in texto_saida,
            texto_saida[:300])
    original_orient = A.orientacao
    A.orientacao = lambda *a, **k: []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            codigo_sem_orient = CO.cmd_validar_buscas(ctx)
    finally:
        A.orientacao = original_orient
    g.testa("bloco RELATOS de `buscas validar`: a orientação não altera o código de saída",
            codigo_orient == codigo_sem_orient,
            f"{codigo_orient} != {codigo_sem_orient}")

    # Relato só de medida: ausente no modo enxuto, presente com `--verbose`, e o código de
    # saída é o mesmo nos dois modos.
    medida_ensaio = A.Relato(f"{sigla_a}: cobertura de ensaio — STR visual 1/1 termos",
                             A.COBERTURA, sigla_a)
    textos_medida, codigos_medida = {}, {}
    try:
        for verb in (False, True):
            saida_medida = io.StringIO()
            with em_verboso(verb), contextlib.redirect_stdout(saida_medida):
                CO.relatos_bases = lambda c, dd: [medida_ensaio]
                codigos_medida[verb] = CO.cmd_validar_buscas(ctx)
            textos_medida[verb] = saida_medida.getvalue()
    finally:
        CO.relatos_bases = original
    g.testa("relato de medida: ausente no modo enxuto e presente com `--verbose`",
            "cobertura de ensaio" not in textos_medida[False]
            and "RELATOS (não reprovam):" not in textos_medida[False]
            and "cobertura de ensaio" in textos_medida[True]
            and "RELATOS (não reprovam):" in textos_medida[True],
            f"enxuto={textos_medida[False]!r} verboso={textos_medida[True]!r}")
    g.testa("relato de medida: o código de saída é o mesmo nos dois modos",
            codigos_medida[False] == codigos_medida[True],
            f"{codigos_medida[False]} != {codigos_medida[True]}")

    def levanta(funcao):
        try:
            funcao()
        except ValueError as e:
            return str(e)
        return ""

    with em_verboso(True):
        erro = levanta(lambda: A.formata_bloco(
            "RELATOS (não reprovam):",
            [A.Relato("sem prefixo", A.COBERTURA, sigla_a)], ctx.config))
    g.testa("achado de base sem o prefixo da sigla reprova, nomeando a sigla",
            sigla_a in erro and f"{sigla_a}: " in erro, f"{erro!r}")


def relato_da_classificacao(ctx, g):
    """O termo aceito sem recomendação não é relatado, o sem aceite continua relatado, e
    `documentos validar` e `termos validar` relatam o mesmo conjunto."""
    from .. import coerencia as CO                                 # noqa: PLC0415
    from .. import achados as A                                    # noqa: PLC0415
    from ..termos import decisao as D                              # noqa: PLC0415
    from ..termos.validacao import secao_classificacao             # noqa: PLC0415
    from . import registro_coerente                                # noqa: PLC0415

    d = ctx.protocolo()
    rel = R_RELACIONADOS.interno
    f = next((x for x in d["tabelas"] for i in d["idiomas"] if x["linhas"][i][rel]), None)
    if f is None:
        g.falha("nenhum termo em 'Termos sinônimos ou relacionados'")
        return
    idioma = next(i for i in d["idiomas"] if f["linhas"][i][rel])
    termo = f["linhas"][idioma][rel][0]
    ident = {"faceta": f["id"], "idioma": idioma, "termo_informado": termo}
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)

    def com(**campos):
        tabs = [({**ident, **campos} if R.chave_de(x) == R.chave_de(ident) else x)
                for x in base]
        return ctx.com_validacao(escreve(tabs))

    def da_classificacao(c):
        return [x for x in CO.relatos(c, d) if x.tipo == A.CLASSIFICACAO]

    def secao(c, relata=None):
        linhas = []
        with em_verboso(True):
            secao_classificacao(c, d, linhas.append, relata)
        return [x[4:] for x in linhas if x.startswith("  - ")], linhas

    def cita(xs):
        return [x for x in xs if repr(termo) in x and f["id"] in x]

    c_aceito, c_sem = com(aceite_ReT=True, consultado_em=DATA, origem_da_consulta=R.ORIGEM_AUTOMATICA), com(consultado_em=DATA, origem_da_consulta=R.ORIGEM_AUTOMATICA)
    g.testa("aceito sem recomendação: o termo não é relatado por `documentos validar`",
            not cita(da_classificacao(c_aceito)), f"{cita(da_classificacao(c_aceito))}")
    g.testa("sem aceite: o termo continua relatado por `documentos validar`",
            bool(cita(da_classificacao(c_sem))), f"{da_classificacao(c_sem)[:1]}")
    g.testa("aceito sem recomendação: o termo não é relatado por `termos validar`",
            not cita(secao(c_aceito)[0]))
    g.testa("sem aceite: o termo continua relatado por `termos validar`",
            bool(cita(secao(c_sem)[0])))
    for rotulo, c in (("aceito", c_aceito), ("sem aceite", c_sem)):
        g.testa(f"os dois comandos relatam o mesmo conjunto ({rotulo})",
                sorted(secao(c)[0]) == sorted(da_classificacao(c)),
                f"{secao(c)[0][:1]} × {da_classificacao(c)[:1]}")
    original = D.aceitos_sem_recomendacao
    D.aceitos_sem_recomendacao = lambda tabelas: set()
    try:
        regra_desligada = cita(da_classificacao(c_aceito))
    finally:
        D.aceitos_sem_recomendacao = original
    g.testa("com a regra do aceito sem recomendação desligada, o termo é relatado (o caso "
            "falharia)", bool(regra_desligada))

    def sem_a_regra(ctx_, d_):
        D.aceitos_sem_recomendacao = lambda tabelas: set()
        try:
            return CN.relatos_classificacao(ctx_, d_)
        finally:
            D.aceitos_sem_recomendacao = original
    g.testa("um dos comandos com regra diferente diverge do outro, e a comparação o acusa "
            "(o caso falharia)",
            sorted(secao(c_aceito, sem_a_regra)[0]) != sorted(da_classificacao(c_aceito)))

    livre = R_LIVRE.interno
    fl = next((x for x in d["tabelas"] for i in d["idiomas"] if x["linhas"][i][livre]), None)
    if fl is None:
        g.falha("nenhum termo em 'Termo livre'")
    else:
        il = next(i for i in d["idiomas"] if fl["linhas"][i][livre])
        tl = fl["linhas"][il][livre][0]
        id_l = {"faceta": fl["id"], "idioma": il, "termo_informado": tl}
        c_l = ctx.com_validacao(escreve(
            [({**id_l, "classificacao_recomendada": "sinônimo", "aceite_ReT": True,
               "termos_localizados": ["Preferido (eric)"],
               "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA}
              if R.chave_de(x) == R.chave_de(id_l) else x) for x in base]))
        do_termo = [x for x in da_classificacao(c_l) if repr(tl) in x]
        g.testa("`true` + `sinônimo` em 'Termo livre': os dois comandos relatam a mesma "
                "linha, e nenhum reprova por ela",
                len(do_termo) == 1 and do_termo[0] in secao(c_l)[0]
                and sorted(secao(c_l)[0]) == sorted(da_classificacao(c_l))
                and not any(repr(tl) in m for m in CO.conferir(c_l)),
                f"{do_termo} × {secao(c_l)[0][:1]}")

    # Termo só com sugestões: não é pendência de aceite nem é relatado, com qualquer aceite.
    sug = {"termos_localizados": ["Termo sugerido (eric)"], "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA}
    c_rec = com(classificacao_recomendada="descritor", termos_localizados=["Termo sugerido (eric)"],
                consultado_em=DATA, origem_da_consulta=R.ORIGEM_AUTOMATICA)

    def aceites_a_dar(c):
        from ..termos.validacao import listagem                    # noqa: PLC0415
        linhas = []
        with contextlib.redirect_stdout(io.StringIO()):
            listagem(c, d, R.sincroniza(d, R.le(c.texto_validacao, c.caminhos_termos)),
                     emite=linhas.append)
        # O termo é nó da árvore e a ocorrência vem na linha seguinte: o termo pendente é a
        # diferença entre o mesmo registro sem decisão e com a decisão `false`.
        return sum("aceite a dar" in x for x in linhas)

    def a_dar(c):
        decidido = c.com_validacao(escreve(
            [({**x, "aceite_ReT": False} if R.chave_de(x) == R.chave_de(ident) else x)
             for x in R.le(c.texto_validacao, c.caminhos_termos)]))
        return aceites_a_dar(c) - aceites_a_dar(decidido)

    def avalia():
        saida = {}
        for rotulo_, campos in (("recusada", {"aceite_ReT": False}), ("sem aceite", {}),
                                ("aceita", {"aceite_ReT": True})):
            c = com(**sug, **campos)
            tabs = R.le(c.texto_validacao, c.caminhos_termos)
            saida[rotulo_] = (cita(da_classificacao(c)), cita(secao(c)[0]),
                              [x for x in D.sem_aceite(d, tabs) if R.chave_de(x) == R.chave_de(ident)],
                              [R.adota(dict(x)) for x in tabs
                               if R.chave_de(x) == R.chave_de(ident)])
        return saida

    ligada = avalia()
    for rotulo_ in ("recusada", "sem aceite", "aceita"):
        relato_, secao_, falta_, _ = ligada[rotulo_]
        g.testa(f"sugestão {rotulo_}: o termo não é relatado por nenhum dos comandos nem "
                f"conta como sem aceite", not (relato_ or secao_ or falta_),
                f"{relato_[:1]} {secao_[:1]} {falta_[:1]}")
    g.testa("sugestão recusada ou sem aceite: nada é adotado",
            not any(ligada[k][3] != [None] for k in ("recusada", "sem aceite")))
    g.testa("sugestão sem aceite: não entra nos aceites a dar da listagem",
            a_dar(com(**sug)) == 0)
    g.testa("termo com recomendação sem aceite continua relatado, sem aceite e entre os "
            "aceites a dar",
            bool(cita(da_classificacao(c_rec))) and a_dar(c_rec) == 1
            and any(R.chave_de(x) == R.chave_de(ident)
                    for x in D.sem_aceite(d, R.le(c_rec.texto_validacao, c_rec.caminhos_termos))))
    from ..avaliacao.registro import _medida_controle_terminologico as medida  # noqa: PLC0415

    def indicador_igual():
        return (medida(com(**sug)).valor
                == medida(com(**sug, aceite_ReT=False)).valor)
    g.testa("sugestão sem aceite: o indicador de controle terminológico a conta como feita, "
            "igual à recusada", indicador_igual())
    original_s = D.so_sugestoes
    D.so_sugestoes = lambda tabela: False
    try:
        desligada = avalia()
        listada = a_dar(com(**sug))
        indicador_desligado = indicador_igual()
    finally:
        D.so_sugestoes = original_s
    g.testa("com o predicado desligado, o indicador conta a sugestão sem aceite como não "
            "feita (o caso falharia)", not indicador_desligado)
    for rotulo_ in ("recusada", "sem aceite"):
        relato_, secao_, falta_, _ = desligada[rotulo_]
        g.testa(f"com o predicado desligado, a sugestão {rotulo_} é relatada ou conta como sem "
                f"aceite (o caso falharia)", bool(relato_ or secao_ or falta_))
    g.testa("com o predicado desligado, a sugestão sem aceite entra nos aceites a dar (o caso "
            "falharia)", listada == 1)

    # `classificacao_recomendada`: sempre gravado no termo consultado, derivado quando falta,
    # coerente com `termos_localizados`, e `sugestão` nunca impõe linha.
    from ..dominio import termos as DT                              # noqa: PLC0415
    from ..erros import ProtocoloInvalido                           # noqa: PLC0415

    def classificacao_de(c):
        tabs = R.le(c.texto_validacao, c.caminhos_termos)
        return next(x for x in tabs if R.chave_de(x) == R.chave_de(ident))

    c_sug, c_nada = com(**sug), com(termos_localizados=[R.SEM_SUGESTOES], consultado_em=DATA,
                                    origem_da_consulta=R.ORIGEM_AUTOMATICA)
    g.testa("campo ausente no termo consultado: derivado `sugestão` com itens e `sem "
            "sugestões` sem item",
            classificacao_de(c_sug)["classificacao_recomendada"] == R.REC_SUGESTAO
            and classificacao_de(c_nada)["classificacao_recomendada"] == R.REC_SEM_SUGESTOES,
            f"{classificacao_de(c_sug)} {classificacao_de(c_nada)}")
    gravado = "\n".join(R.linhas_da_consulta(classificacao_de(c_sug)))
    g.testa("campo derivado é gravado no termo consultado só com sugestões",
            'classificacao_recomendada = "sugestão"' in gravado, gravado)
    original_cs = R.CAMPOS_SCRIPT
    R.CAMPOS_SCRIPT = tuple(c for c in original_cs if c != "classificacao_recomendada")
    try:
        omitido = "\n".join(R.linhas_da_consulta(classificacao_de(c_sug)))
    finally:
        R.CAMPOS_SCRIPT = original_cs
    g.testa("Campo omitido na gravação: sem o campo entre os do script, o termo só com "
            "sugestões sairia sem ele (o caso falharia)",
            "classificacao_recomendada" not in omitido, omitido)
    for rotulo_, campos_ in (("`sem sugestões` com itens", {"classificacao_recomendada": "sem sugestões", **sug}),
                             ("`sugestão` sem item", {"classificacao_recomendada": "sugestão",
                                                      "termos_localizados": [R.SEM_SUGESTOES],
                                                      "consultado_em": DATA,
                                                      "origem_da_consulta": R.ORIGEM_AUTOMATICA}),
                             ("`descritor` sem item", {"classificacao_recomendada": "descritor",
                                                       "termos_localizados": [R.SEM_SUGESTOES],
                                                       "consultado_em": DATA,
                                                       "origem_da_consulta": R.ORIGEM_AUTOMATICA})):
        try:
            c_inc = com(**campos_)
            R.le(c_inc.texto_validacao, c_inc.caminhos_termos)
            erro_ = None
        except ProtocoloInvalido as e:
            erro_ = str(e)
        g.testa(f"valor incoerente com `termos_localizados` ({rotulo_}) reprova na leitura, "
                f"nomeando o termo e o valor",
                bool(erro_) and repr(termo) in erro_ and campos_["classificacao_recomendada"] in erro_,
                f"{erro_}")
    original_cc = DT._confere_classificacao
    DT._confere_classificacao = lambda *a, **k: None
    try:
        c_inc = com(**{"classificacao_recomendada": "sem sugestões", **sug})
        R.le(c_inc.texto_validacao, c_inc.caminhos_termos)
        lido_ = True
    except ProtocoloInvalido:
        lido_ = False
    finally:
        DT._confere_classificacao = original_cc
    g.testa("sem a conferência de coerência, o valor incoerente seria lido (o caso falharia)",
            lido_)
    tab_sug = {**classificacao_de(c_sug), "aceite_ReT": True}
    g.testa("Sugestão tratada como descritor: `sugestão` com aceite `true` não impõe linha "
            "nem entra nos termos relatados pela linha",
            D.linha_da_tabela(tab_sug) is None and D.so_sugestoes(tab_sug)
            and D.linhas_esperadas(d, [tab_sug]) == {}, f"{D.linha_da_tabela(tab_sug)}")
    original_ld = dict(D._LINHA_DA_RECOMENDACAO)
    D._LINHA_DA_RECOMENDACAO[R.REC_SUGESTAO] = D._LINHA_DA_RECOMENDACAO[R.REC_DESCRITOR]
    try:
        tratada = D.linha_da_tabela(tab_sug)
    finally:
        D._LINHA_DA_RECOMENDACAO.clear()
        D._LINHA_DA_RECOMENDACAO.update(original_ld)
    g.testa("Sugestão tratada como descritor: com `sugestão` tratada como `descritor`, a linha "
            "seria imposta (o caso falharia)", tratada is not None, f"{tratada}")

    tudo = escreve([{**ident_t, **({"aceite_ReT": True, "consultado_em": DATA,
                                    "origem_da_consulta": R.ORIGEM_AUTOMATICA}
                                   if _consultavel(ident_t) else {})}
                      for ident_t in ({"faceta": t["faceta"], "idioma": t["idioma"],
                                       "termo_informado": t["termo_informado"]}
                                      for t in base)])
    itens, linhas = secao(ctx.com_validacao(tudo))
    g.testa("seção vazia: traz \"— sem ocorrências\" e nenhuma linha de relato",
            not itens and any("— sem ocorrências" in x for x in linhas), f"{linhas[:2]}")
    g.testa("seção com ocorrência: traz a orientação e não traz \"— sem ocorrências\"",
            not any("— sem ocorrências" in x for x in secao(c_sem)[1])
            and any("termos validar --gravar" in x for x in secao(c_sem)[1]))


# ------------------------------------------------ registro por termo, sincronia, congelamento
def registros(ctx, g):
    """Forma do registro (ida e volta, campo desconhecido, chave repetida,
    domínios), sincronia com o quadro, a reprovação do registro dessincronizado em
    `documentos validar`, e o congelamento."""
    from ..coerencia import conferir                               # noqa: PLC0415
    from . import resultado                                        # noqa: PLC0415
    d = ctx.protocolo()

    tabela = {"faceta": ident(I_FCT, 1), "idioma": "pt", "termo_informado": 'ontologia "aspas" \\ #',
              "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA,
              "classificacao_recomendada": "sinônimo", "termos_localizados": ["rótulo\ncom quebra (tbci)", 'outro "termo" (eric)'],
              "aceite_ReT": True, "termo_adotado": "ontologia"}
    textos_t = R.escreve([tabela])
    lido = R.le(textos_t, "registro")
    g.testa("TOML ida e volta, no arquivo de termos, com acento, aspas, barra invertida, quebra "
            "de linha, `#` e a lista `termos_localizados`; a consulta e a decisão no mesmo "
            "arquivo",
            lido == [tabela] and "aceite_ReT = true" in textos_t.termos
            and "termos_localizados" in textos_t.termos, f"{lido!r}"[:300])
    texto_t = textos_t.termos
    g.testa("registro: `termos_localizados` é gravado antes de `classificacao_recomendada`",
            texto_t.index("termos_localizados =") < texto_t.index("classificacao_recomendada ="))
    itens = ["Self instruction (unesco)", "Teaching method innovations (unesco)",
             "Teaching methods (unesco)"]
    g.testa("ordenação: do mais ao menos semelhante ao termo buscado, pela grafia",
            R.ordena("teaching method", itens) == list(reversed(itens)),
            f"{R.ordena('teaching method', itens)}")
    g.testa("ordenação: o termo recomendado (fixo) fica em primeiro",
            R.ordena("teaching method", itens, fixo=1)[0] == itens[0])
    g.testa("ordenação desligada: a ordem do serviço difere da esperada (o caso falharia)",
            itens != list(reversed(itens)))
    base_ad = {"faceta": ident(I_FCT, 1), "idioma": "pt", "termo_informado": "ontologia", "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA,
               "classificacao_recomendada": R.REC_SINONIMO,
               "termos_localizados": ["modelo ontológico (tbci)", "ontologia formal (tbci)"]}
    t1 = {**base_ad, "aceite_ReT": True}
    t2 = {**base_ad, "aceite_ReT": True, "termo_adotado": "escolha do ReT"}
    t3 = {**base_ad, "aceite_ReT": False}
    t4 = {**base_ad, "termos_localizados": [R.SEM_SUGESTOES], "aceite_ReT": True}
    # Sem recomendação: a lista é só de sugestões por similaridade (como `taxonomia` →
    # `taxonomias`); forma igual à do termo (como `ontology` → `Ontology`).
    sem_rec = {k: v for k, v in base_ad.items() if k != "classificacao_recomendada"}
    t5 = {**sem_rec, "aceite_ReT": True}
    t6 = {**base_ad, "classificacao_recomendada": R.REC_DESCRITOR, "aceite_ReT": True,
          "termos_localizados": ["Ontologia (tbci)"]}
    t8 = {**base_ad}                       # aceite ausente
    g.testa("termo_recomendado: com recomendação, o primeiro item, sem o instrumento",
            R.recomendado({**base_ad}) == "modelo ontológico")
    g.testa("termo_recomendado: sem recomendação, o mais próximo de `termo_informado` pela "
            "grafia", R.recomendado(dict(sem_rec)) == "ontologia formal",
            f"{R.recomendado(dict(sem_rec))}")
    g.testa("termo_recomendado: sem sugestões, o próprio `termo_informado`",
            R.recomendado({"faceta": ident(I_FCT, 1), "idioma": "pt", "termo_informado": "ontologia",
                           "termos_localizados": [R.SEM_SUGESTOES]}) == "ontologia")
    grupo = {"faceta": ident(I_FCT, 1), "idioma": "en", "termo_informado": "ontology",
             "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA, "classificacao_recomendada": R.REC_DESCRITOR,
             "termos_localizados": ["Ontology (unesco)", "Ontologies (eric)"]}
    g.testa("termo_recomendado: grupo da recomendação — com `descritor`, o primeiro item "
            "(`ontology`), e não `Ontologies` da consulta anterior",
            R.recomendado(dict(grupo)) == "ontology", f"{R.recomendado(dict(grupo))}")
    proxima = {"faceta": ident(I_FCT, 1), "idioma": "pt", "termo_informado": "taxonomia",
               "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA, "aceite_ReT": True,
               "termos_localizados": ["Taxonomias (unesco)"]}
    g.testa("termo_recomendado: sugestão mais próxima adotada — `Taxonomias (unesco)` dá "
            "`taxonomia`, na forma base e em caixa baixa, e nada é adotado",
            R.recomendado(dict(proxima)) == "taxonomia"
            and R.adota(R.atualiza(dict(proxima))) is None, f"{R.recomendado(dict(proxima))}")
    varios = {"faceta": ident(I_FCT, 3), "idioma": "en", "termo_informado": "teaching method",
              "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA,
              "termos_localizados": ["Teaching methods (unesco)",
                                     "Teaching method innovations (unesco)",
                                     "Self instruction (unesco)"]}
    g.testa("termo_recomendado: vários itens sem recomendação — o mais próximo, na forma "
            "base e em caixa baixa (`teaching method`)",
            R.recomendado(dict(varios)) == "teaching method", f"{R.recomendado(dict(varios))}")
    original_fb = R._forma_base
    R._forma_base = lambda rotulo, tabela, excecoes: rotulo
    try:
        sem_fb = R.recomendado(dict(varios)), R.recomendado(dict(proxima))
    finally:
        R._forma_base = original_fb
    g.testa("termo_recomendado sem a forma base e a caixa baixa: ficaria a forma do "
            "instrumento (o caso falharia)", sem_fb == ("Teaching methods", "Taxonomias"),
            f"{sem_fb}")
    auto = {"faceta": ident(I_FCT, 1), "idioma": "pt", "termo_informado": "ontologia",
            "termos_localizados": [R.SEM_SUGESTOES]}
    R.atualiza(auto)
    g.testa("`termo_recomendado`: `atualiza` preenche `aceite_ReT = true` no termo sem "
            "sugestões e não sobrescreve decisão já dada",
            auto.get("termo_recomendado") == "ontologia" and auto.get("aceite_ReT") is True
            and R.atualiza({"termo_informado": "x", "termos_localizados": [R.SEM_SUGESTOES],
                            "aceite_ReT": False}).get("aceite_ReT") is False)
    g.testa("adoção: `aceite_ReT = true`, recomendação e termo adotado vazio → adota o termo "
            "recomendado, sem o instrumento",
            R.adota(t1) == "modelo ontológico" and t1["termo_adotado"] == "modelo ontológico",
            f"{t1}")
    g.testa("adoção: não sobrescreve o termo adotado pelo ReT, nem adota com "
            "`aceite_ReT = false` ou ausente, ou sem sugestões",
            R.adota(t2) is None and t2["termo_adotado"] == "escolha do ReT"
            and R.adota(t3) is None and "termo_adotado" not in t3
            and R.adota(dict(t8)) is None and "termo_adotado" not in t8
            and R.adota(t4) is None and "termo_adotado" not in t4)
    g.testa("adoção: sem recomendação, adota o termo mais próximo pela semelhança",
            R.adota(dict(t5)) == "ontologia formal", f"{t5}")
    g.testa("adoção: termo recomendado de forma igual à do termo, pela normalização, não "
            "adota", R.adota(dict(t6)) is None, f"{t6}")
    g.testa("adoção sem as restrições: o termo de forma igual seria adotado e o sem "
            "recomendação adotaria o mais próximo (o caso falharia)",
            R.adota(dict(t5), restrita=False) == "ontologia formal"
            and R.adota(dict(t6), restrita=False) == "ontologia")
    t7 = {**base_ad, "classificacao_recomendada": R.REC_DESCRITOR, "aceite_ReT": True,
          "termos_localizados": ["Ontologias Formais (tbci)", "UNESCO thesaurus (tbci)"]}
    g.testa("adoção: o termo adotado se registra em caixa baixa (decisão do pesquisador)",
            R.adota(dict(t7)) == "ontologias formais", f"{t7}")
    from ..termos import padronizacao as P_                         # noqa: PLC0415
    original_cb = P_.caixa_baixa
    P_.caixa_baixa = lambda t: t
    try:
        sem_caixa = R.adota(dict(t7))
    finally:
        P_.caixa_baixa = original_cb
    g.testa("adoção sem a caixa baixa: o termo seria adotado com maiúsculas (o caso falharia)",
            sem_caixa == "Ontologias Formais", f"{sem_caixa}")
    g.testa("registro: o instrumento do termo recomendado sai do primeiro sugerido",
            R.instrumento(tabela) == "tbci"
            and R.instrumento({"termos_localizados": ["Demonstrations (Educational) (eric)"],
                               "classificacao_recomendada": "descritor"}) == "eric"
            and R.instrumento({"termos_localizados": ["x (eric)"]}) == "")
    g.testa("tabela só com a identificação é termo aguardando consulta",
            not R.consultado(R.le(escreve([{"faceta": ident(I_FCT, 1), "idioma": "pt",
                                              "termo_informado": "x"}]), "registro")[0]))
    consultada = R.bloco_novo({"faceta": ident(I_FCT, 1), "idioma": "pt", "termo_informado": "x",
                               "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA,
                               "termos_localizados": [R.SEM_SUGESTOES]})
    aguardando = R.bloco_novo({"faceta": ident(I_FCT, 1), "idioma": "pt", "termo_informado": "x"})
    g.testa("arquivo de termos: a tabela do termo consultado traz a consulta e "
            "`termo_adotado = \"\"`, sem `aceite_ReT` (sem sugestões a consulta é só a data e a "
            "origem); a do termo aguardando consulta, só a identificação",
            'termo_adotado = ""' in consultada and "aceite_ReT" not in consultada
            and "consultado_em" in consultada and "consultado_em" not in aguardando
            and "termo_adotado" not in aguardando and "aceite_ReT" not in aguardando
            and R.aceite(R.le(R.Textos(consultada), "registro")[0]) is True
            and not R.consultado(R.le(R.Textos(aguardando), "registro")[0]),
            consultada[-120:])
    so_id = f'[[termos]]\nfaceta = "{ident(I_FCT, 1)}"\nidioma = "pt"\ntermo = "ontologia"\n'
    defeitos = [
        ("campo desconhecido `decisao_ReT`", so_id + 'decisao_ReT = "descritor"\n',
         ("campo desconhecido", "decisao_ReT", "termos[1]")),
        ("chave repetida", so_id + "\n" + so_id.replace("ontologia", "Ontologia"),
         ("tabela repetida", "termos[2]", "'Ontologia'")),
        ("chave de topo `decisoes`",
         f'[[decisoes]]\nfaceta = "{ident(I_FCT, 1)}"\nidioma = "pt"\ntermo = "x"\n'
         'instrumento = "tbci"\n',
         ("chave desconhecida", "decisoes")),
        ("consulta sem origem", so_id + f'consultado_em = "{DATA}"\n',
         ("`consultado_em` sem `origem_da_consulta`", "termos[1]", "'ontologia'")),
        ("identificação ausente",
         f'[[termos]]\nfaceta = "{ident(I_FCT, 1)}"\ntermo = "x"\n',
         ("falta o campo obrigatório", "idioma")),
        ("recomendação `termo livre`", so_id + 'classificacao_recomendada = "termo livre"\n',
         ("fora do domínio", "'descritor'", "'sinônimo'", "termos[1]")),
        ("origem fora do domínio",
         so_id + f'consultado_em = "{DATA}"\norigem_da_consulta = "manualx"\n',
         ("fora do domínio", "origem_da_consulta", "'manualx'", "termos[1]")),
        ("origem sem consulta", so_id + 'origem_da_consulta = "manual"\n',
         ("`origem_da_consulta` sem `consultado_em`", "termos[1]", "'ontologia'")),
        ("`termos_localizados` que não é lista", so_id + 'termos_localizados = "x"\n',
         ("`termos_localizados` não é lista", "termos[1]")),
        ("campo fora do esquema", so_id + 'campo_alheio = "x"\n',
         ("campo desconhecido", "campo_alheio")),
    ]
    for rotulo, texto, trechos in defeitos:
        cod, msgs = resultado(lambda texto=texto: R.le(R.Textos(texto), "registro"))
        g.testa(f"arquivo de termos: {rotulo} reprova com PROTOCOLO_ILEGIVEL, nomeando a tabela",
                cod == Saida.PROTOCOLO_ILEGIVEL and all(x in msgs[0] for x in trechos),
                f"{cod.name} {msgs[:1]}")
        try:
            tomllib.loads(texto)
            sintaxe = True
        except tomllib.TOMLDecodeError:
            sintaxe = False
        g.testa(f"registro: {rotulo} é TOML válido — sem a validação da forma, passaria (o "
                f"caso falharia)", sintaxe)
    termos_aceite = (f'[[termos]]\nfaceta = "{ident(I_FCT, 1)}"\nidioma = "pt"\n'
                     'termo = "ontologia"\naceite_ReT = true\n')
    lido = R.le(R.Textos(termos_aceite), "registro")
    g.testa("arquivo de termos: `aceite_ReT = true` é lido como booleano verdadeiro, sem "
            "consulta", lido[0].get("aceite_ReT") is True and not R.consultado(lido[0]),
            f"{lido}")
    manual = R.le(R.Textos(so_id + f'consultado_em = "{DATA}"\norigem_da_consulta = "manual"\n'),
                 "registro")
    g.testa("registro: `origem_da_consulta = \"manual\"` com `consultado_em` é lida e "
            "preservada", manual[0].get("origem_da_consulta") == R.ORIGEM_MANUAL, f"{manual}")
    texto_origem = R.escreve([{**tabela, "consultado_em": DATA,
                               "origem_da_consulta": R.ORIGEM_MANUAL}]).termos
    corpo_origem = texto_origem[texto_origem.index("[[termos]]\n"):]
    g.testa("arquivo de termos: `origem_da_consulta` é gravada depois de `consultado_em`",
            corpo_origem.index("consultado_em =")
            < corpo_origem.index("origem_da_consulta =")
            < corpo_origem.index("termos_localizados ="), texto_origem[-300:])
    dois = so_id + "\n" + so_id.replace('"pt"', '"es"')
    cod, msgs = resultado(lambda: len(R.le(R.Textos(dois), "registro")) and None)
    g.testa("registro: a mesma forma em dois idiomas são duas tabelas, sem chave repetida",
            cod == Saida.OK and len(R.le(R.Textos(dois), "registro")) == 2,
            f"{cod.name} {msgs[:1]}")

    # Sincronização, sobre o quadro corrente.
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    quadro = list(R.termos_do_quadro(d))
    fid, idioma, termo = quadro[0]
    fid2, idioma2, termo2 = quadro[1]
    fora = {"faceta": fid, "idioma": idioma, "termo_informado": "termo retirado do autoteste",
            "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA, "aceite_ReT": True}
    preservada = {"faceta": fid2, "idioma": idioma2, "termo_informado": termo2.upper(),
                  "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_MANUAL,
                  "termos_localizados": ["Y (x)"],
                  "classificacao_recomendada": "descritor", "aceite_ReT": False}
    lidas = [x for x in base if R.chave_de(x) not in {R.chave(fid, idioma, termo),
                                                     R.chave(fid2, idioma2, termo2)}]
    lidas += [fora, preservada]
    sinc = R.sincroniza(d, lidas)
    chaves = [R.chave_de(x) for x in sinc]
    nova = next((x for x in sinc if R.chave_de(x) == R.chave(fid, idioma, termo)), None)
    mantida = next((x for x in sinc if R.chave_de(x) == R.chave(fid2, idioma2, termo2)), {})
    g.testa("sincronia: termo acrescentado ao quadro ganha tabela aguardando consulta",
            nova is not None and set(nova) == set(R.CAMPOS_ID), f"{nova}")
    g.testa("sincronia: tabela de termo retirado do quadro sai, com o aceite que tivesse",
            R.chave_de(fora) not in chaves)
    g.testa("sincronia: uma tabela por termo do quadro, na ordem do protocolo",
            chaves == list(dict.fromkeys(R.chave(*x) for x in quadro)))
    g.testa("sincronia: campos preservados, com a grafia do quadro, inclusive "
            "`aceite_ReT = false`",
            mantida.get("termo_informado") == termo2
            and mantida.get("aceite_ReT") is False
            and all(mantida.get(c) == preservada[c] for c in
                    ("consultado_em", "origem_da_consulta", "termos_localizados",
                     "classificacao_recomendada", "aceite_ReT")),
            f"{mantida}")
    mesma = [(f_["id"], i) for f_ in d["tabelas"] for i in d["idiomas"]]
    duas = next(((a, b, x) for x in {normaliza(t) for _, _, t in quadro}
                 for a in mesma for b in mesma
                 if a < b and a[0] == b[0] and
                 R.chave(a[0], a[1], x) in chaves and R.chave(b[0], b[1], x) in chaves), None)
    g.testa("sincronia: a mesma forma em dois idiomas tem duas tabelas",
            duas is not None, "nenhuma forma em dois idiomas no quadro corrente")
    desligada = R.sincroniza(d, lidas, ligada=False)
    g.testa("sincronia desligada: o termo retirado permanece no registro (o caso falharia)",
            R.chave_de(fora) in [R.chave_de(x) for x in desligada])

    # Caminho manual: listagem e ação sobre o quadro, sem reconsulta.
    from ..termos import validacao as V                              # noqa: PLC0415
    tabs_manual = R.sincroniza(d, [])
    alvo_manual = next(t for t in tabs_manual
                       if automaticos(d, t["faceta"], t["idioma"]))
    adotado_manual = alvo_manual["termo_informado"] + " ajustado"
    alvo_manual.update({"consultado_em": DATA,
                        "origem_da_consulta": R.ORIGEM_MANUAL,
                        "termos_localizados": [R.sugerido(alvo_manual["termo_informado"], "x")],
                        "classificacao_recomendada": R.REC_DESCRITOR, "aceite_ReT": True,
                        "termo_adotado": adotado_manual})
    saida_manual = []
    V.listagem(ctx, d, tabs_manual, saida_manual.append)
    linha_manual = " ".join(ocorrencias_do_termo(saida_manual, alvo_manual["termo_informado"],
                                                 alvo_manual["idioma"]))
    g.testa("listagem: `origem_da_consulta = \"manual\"` é nomeada consulta manual, sem "
            "confundi-la com a automática",
            "consulta manual" in linha_manual
            and "não pela consulta automática" in linha_manual,
            linha_manual or "sem linha")
    acoes_manual = V.acoes(d, tabs_manual)
    g.testa("ações sobre o quadro: o termo manual é adotado como qualquer termo consultado",
            any(f"substituir {alvo_manual['termo_informado']!r} por "
                f"{adotado_manual!r}" in x for x in acoes_manual), f"{acoes_manual}")
    g.testa("termo manual com `consultado_em` não volta a ser consultado",
            alvo_manual not in V.pendentes(d, tabs_manual))

    cod, msgs = resultado(lambda: conferir(ctx.com_validacao(escreve(lidas))))
    g.testa("documentos validar reprova o registro dessincronizado, nomeando o termo "
            "ausente e a tabela excedente",
            cod == Saida.REPROVADO
            and any("ausente do arquivo de termos" in m and repr(termo) in m for m in msgs)
            and any("sem termo no quadro" in m and repr(fora["termo_informado"]) in m for m in msgs),
            f"{cod.name} {msgs[:2]}")
    cod, msgs = resultado(lambda: conferir(ctx))
    g.testa("documentos validar não reprova o registro sincronizado",
            not any("dessincronizado" in m for m in msgs), f"{msgs[:1]}")

    congelamento(ctx, g)


def congelamento(ctx, g):
    """Termo consultado não volta à consulta; o interrompido não recebe `consultado_em`;
    o reconsultado a pedido volta; o congelado em instrumento que deixou de ser planejado é
    relatado sem reconsulta; a mudança de `Caminho` não reabre termo."""
    from ..termos import consulta as C                              # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    d = ctx.protocolo()
    tabelas = R.sincroniza(d, [])
    autos = [t for t in tabelas if automaticos(d, t["faceta"], t["idioma"])]
    if len(autos) < 3:
        g.falha("congelamento: menos de três termos com instrumento Automático")
        return
    congelado, reconsulta, novo = autos[0], autos[1], autos[2]
    for t in tabelas:
        if t is not novo:
            insts_t = automaticos(d, t["faceta"], t["idioma"])
            t.update({"consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA, "classificacao_recomendada": "descritor",
                      "termos_localizados": [R.sugerido(t["termo_informado"], insts_t[0]["sigla"]
                                                      if insts_t else "x")],
                      "aceite_ReT": True})
    for c in R.CAMPOS_SCRIPT:
        reconsulta.pop(c, None)
    antes = copy.deepcopy(congelado)

    def roda(tabs, congelamento_=True):
        chamar, feitas = rede_falsa()
        V.consulta_pendentes(d, tabs, TM.Rede(chamar, pausa=0), lambda: None,
                             emite=lambda x: None, congelamento=congelamento_)
        return {a for _, t, a in feitas if t == "search"}

    tabs = copy.deepcopy(tabelas)
    buscados = roda(tabs)
    tc = next(t for t in tabs if R.chave_de(t) == R.chave_de(congelado))
    tr = next(t for t in tabs if R.chave_de(t) == R.chave_de(reconsulta))
    g.testa("congelamento: termo com `consultado_em` não é consultado e a tabela fica "
            "idêntica", congelado["termo_informado"] not in buscados and tc == antes, f"{buscados}")
    g.testa("congelamento: termo com os campos do script apagados volta a ser consultado",
            reconsulta["termo_informado"] in buscados and R.consultado(tr), f"{buscados}")
    g.testa("congelamento: termo novo é consultado", novo["termo_informado"] in buscados)
    tn = next(t for t in tabs if R.chave_de(t) == R.chave_de(novo))
    g.testa("termo novo consultado sem sugestões recebe `aceite_ReT = true`",
            tn.get("termos_localizados") == [R.SEM_SUGESTOES] and R.aceite(tn) is True,
            f"{tn}")
    tabs = copy.deepcopy(tabelas)
    next(t for t in tabs if R.chave_de(t) == R.chave_de(novo))["aceite_ReT"] = False
    roda(tabs)
    tn = next(t for t in tabs if R.chave_de(t) == R.chave_de(novo))
    g.testa("o aceite automático não sobrescreve aceite já dado",
            R.aceite(tn) is False, f"{tn}")
    buscados = roda(copy.deepcopy(tabelas), congelamento_=False)
    g.testa("congelamento desligado: o termo congelado volta a ser consultado (o caso "
            "falharia)", congelado["termo_informado"] in buscados)

    # Termo interrompido: o primeiro instrumento devolve sinônimo, o segundo falha.
    par = _par_automatico(d)
    if par:
        f, idioma, insts = par
        termo = f["termos"][idioma][0]
        tabs = [{"faceta": f["id"], "idioma": idioma, "termo_informado": termo}]
        chamar, feitas = rede_falsa(
            {(insts[0]["endereco"], "search", termo): nao_preferido(termo, "Outro")},
            {(insts[1]["endereco"], "search", termo): "limite excedido (HTTP 429)"})
        try:
            V.consulta_pendentes(d, tabs, TM.Rede(chamar, pausa=0), lambda: None,
                                 emite=lambda x: None)
            interrompeu = False
        except FonteExterna:
            interrompeu = True
        g.testa("termo interrompido: sem `consultado_em` e sem o resultado parcial do "
                "primeiro instrumento",
                interrompeu and set(tabs[0]) == set(R.CAMPOS_ID), f"{tabs[0]}")

    # Congelado em instrumento que deixou de ser planejado: relatado, não reconsultado.
    tabs = copy.deepcopy(tabelas)
    alvo = next(t for t in tabs if R.chave_de(t) == R.chave_de(congelado))
    alvo["termos_localizados"] = [R.sugerido(alvo["termo_informado"], "instrumento-retirado")]
    saida = []
    V.listagem(ctx, d, tabs, saida.append)
    texto = "\n".join(saida)
    g.testa("congelado em instrumento que já não é planejado: a listagem o aponta, sem "
            "reconsulta",
            "CONGELADO em instrumento que já não é planejado" in texto
            and repr(alvo["termo_informado"]) in texto
            and alvo not in V.pendentes(d, tabs), texto[-300:])
    from ..__main__ import _parser                                  # noqa: PLC0415
    _, grupos_ = _parser()
    sub_ = next(x for x in grupos_["termos"]._actions if x.choices)
    ajuda = " ".join(sub_.choices["buscar"].format_help().split())
    g.testa("a ajuda de `termos buscar` declara o limite: mudança de Caminho e acréscimo "
            "de instrumento não reabrem termo",
            "mudança de Caminho" in ajuda and "acréscimo de instrumento" in ajuda, ajuda[:300])
    ajuda_v = " ".join(sub_.choices["validar"].format_help().split())
    g.testa("a ajuda de `termos validar` mostra `--gravar` e `--listar`, não pede base, "
            "declara que sem `--gravar` nada é gravado e a consulta é das células pendentes "
            "de idioma, e descreve as ações do `--gravar`",
            "--gravar" in ajuda_v and "--listar" in ajuda_v and "--base" not in ajuda_v
            and "Sem --gravar, nada é gravado" in ajuda_v
            and "células pendentes de idioma" in ajuda_v
            and all(x in ajuda_v for x in ("duplicatas", "termo recomendado", "substituição",
                                           "mudança para a linha esperada", "STRs")),
            ajuda_v[:400])

    # Congelado sem recomendação, com sugestão de instrumento que deixou de ser planejado:
    # também relatado, sem reconsulta.
    tabs = copy.deepcopy(tabelas)
    alvo = next(t for t in tabs if R.chave_de(t) == R.chave_de(congelado))
    alvo.pop("classificacao_recomendada", None)
    alvo["termos_localizados"] = [R.sugerido("sugestão", "instrumento-retirado")]
    saida = []
    V.listagem(ctx, d, tabs, saida.append)
    texto = "\n".join(saida)
    linha_alvo = " ".join(ocorrencias_do_termo(saida, alvo["termo_informado"], alvo["idioma"]))
    g.testa("congelado sem recomendação, com sugestão de instrumento que já não é planejado: "
            "a listagem o aponta, sem reconsulta",
            "CONGELADO em instrumento que já não é planejado" in linha_alvo
            and "instrumento-retirado" in linha_alvo
            and alvo not in V.pendentes(d, tabs), linha_alvo or texto[-300:])
    original_siglas = R.siglas
    R.siglas = lambda t: {R.instrumento(t)} - {""}
    try:
        saida = []
        V.listagem(ctx, d, tabs, saida.append)
    finally:
        R.siglas = original_siglas
    linha_alvo = " ".join(ocorrencias_do_termo(saida, alvo["termo_informado"], alvo["idioma"]))
    g.testa("só pelo instrumento recomendado, a sugestão de instrumento retirado não seria "
            "relatada (o caso falharia)",
            "CONGELADO" not in linha_alvo, linha_alvo)

    # Mudança de Caminho não reabre termo congelado.
    t = DP.dados(ctx)
    sigla = automaticos(d, congelado["faceta"], congelado["idioma"])[0]["sigla"]
    mutante = DP.copia(t)
    DP.instrumento(mutante, sigla)["caminho"] = "https://outro-endereco.invalid/services.php"
    dm = DP.com_dados(ctx, mutante).protocolo()
    g.testa("mudança de Caminho não reabre termo congelado",
            mutante != t and not any(R.chave_de(x) == R.chave_de(congelado)
                                     for x in V.pendentes(dm, tabelas)))
    g.testa("com o congelamento desligado, a mudança de Caminho reabriria o termo (o caso "
            "falharia)",
            any(R.chave_de(x) == R.chave_de(congelado)
                for x in V.pendentes(dm, tabelas, congelamento=False)))


# ----------------------------------------------------- comandos validar e buscar
def marca_celula(D, d, fid, linha, idioma, valor=SEM_EQUIVALENTE):
    """Cópia de `D` (o dado do protocolo) com a célula (faceta, linha interna, idioma) do
    quadro trocada por `valor`: uma lista de termos, um elemento só, ou "" (lista vazia)."""
    termos = ([valor] if valor else []) if isinstance(valor, str) else list(valor)
    return DP.edita_celula(D, fid, linha, idioma, lambda _: termos)


IDIOMA_SINTETICO = "xx"


def _idioma_livre(d):
    """Um código de idioma fora do quadro, para a coluna sintética não colidir com uma real."""
    idiomas = set(d["idiomas"])
    codigo, k = IDIOMA_SINTETICO, 0
    while codigo in idiomas:
        k += 1
        codigo = f"{IDIOMA_SINTETICO}{k}"
    return codigo


def _acrescenta_idioma_vazio(D, idioma):
    """Cópia de `D` com um idioma a mais em cada quadro, sem termo em linha alguma.

    O idioma sem termo não muda a STR, os procedimentos nem o registro, e dá à base do
    autoteste a célula vazia que a leitura admite. Entra no fim de cada linha, sem deslocar
    os idiomas correntes.
    """
    m = DP.copia(D)
    for q in m["controle_terminologico"]["quadros"]:
        for r in LINHAS_CT:
            q[r.interno][idioma] = []
    return m


def procedimentos_em_dia(cx):
    """Contexto com os procedimentos regenerados em memória para o quadro de `cx`, como
    `buscas gerar --gravar` depois de editar o quadro. O caso que muda dado do quadro mas
    mede outra coisa (ordem da STR, célula vazia) o usa para isolar o que mede: o selo do
    quadro continua na conferência e tem os seus próprios casos (`--grupo geracao` e a
    defasagem do quadro). Base cuja fonte não se lê fica como está."""
    from ..adaptadores import gera_base                              # noqa: PLC0415
    from ..erros import ProtocoloInvalido, Reprovado                 # noqa: PLC0415
    dx = cx.protocolo()
    novos = {}
    for b in dx["bases"]:
        try:
            novos[b["sigla"]] = gera_base(cx, dx, b["sigla"])[2]
        except (ProtocoloInvalido, Reprovado):
            continue
    return cx.com_procedimentos(novos)


def com_celula_vazia(ctx, idioma=None):
    """Contexto com um idioma sem termo: a célula vazia da base do autoteste.

    O documento corrente não tem célula vazia no quadro e não é o caso de criá-la nele; a
    cópia sintética a tem e continua coerente, porque um idioma sem termo não muda STR,
    procedimentos nem registro. O idioma é um código livre do quadro (`xx`, `xx1`, …), para
    não colidir com um real."""
    d = ctx.protocolo()
    return DP.com_dados(ctx, _acrescenta_idioma_vazio(
        DP.dados(ctx), idioma if idioma is not None else _idioma_livre(d)))


def texto_completo(ctx):
    """O dado do protocolo da base com o marcador "sem equivalente" em cada célula pendente
    de idioma: a etapa 1 sem pendência, para que o `--gravar` do autoteste chegue à etapa 2.
    O marcador não muda o quadro, a STR nem o registro."""
    from ..termos.validacao import celulas_pendentes                # noqa: PLC0415
    d = ctx.protocolo()
    D = DP.dados(ctx)
    for f, c, i in celulas_pendentes(d):
        D = marca_celula(D, d, f["id"], c, i)
    return D


def _ctx_temp(ctx, pasta, textos_registro, texto_protocolo=None):
    """Contexto com o arquivo de termos (que traz a consulta) e uma cópia do protocolo (o
    da base com a etapa 1 completa, `texto_completo`, ou o dado `texto_protocolo`) em
    diretório temporário: o `--gravar` do autoteste nunca toca os arquivos do projeto. As
    pastas de `[protocolo]` e `[execucao]` são copiadas para dentro de `pasta`, e os arquivos
    do protocolo que valem são os da cópia. `textos_registro`: `registro.Textos` (ou None,
    sem arquivo). Devolve o contexto e os `registro.Caminhos`."""
    from ..config import Configuracao                               # noqa: PLC0415
    from ..contexto import Contexto                                 # noqa: PLC0415
    from . import copia_da_entidade                                 # noqa: PLC0415
    pasta = pathlib.Path(pasta)
    dado = copy.deepcopy(ctx.config.dado)
    # Os casos deste contexto provam a leitura do instantâneo (`--copia`) ou do registro,
    # não o modo cache: a chave da base fica falsa, e a conferência do cache não entra.
    dado["temporarios"]["usar_cache"] = False
    copia_da_entidade(dado, "protocolo", pasta / "protocolo")
    copia_da_entidade(dado, "execucao", pasta / "execucao")
    cfg = Configuracao(dado, ctx.config.arquivo)
    caminhos = R.Caminhos(cfg.caminho("protocolo.termos"))
    if textos_registro is not None:
        for c, t in zip(caminhos, textos_registro):
            if t is not None:
                c.parent.mkdir(parents=True, exist_ok=True)
                c.write_text(t, encoding="utf-8")
    D = texto_completo(ctx) if texto_protocolo is None else texto_protocolo
    DP.grava(cfg, D)
    novo = Contexto(cfg)
    novo.arquivos_do_protocolo   # lidos já: a edição que o caso faz depois é "durante a execução"
    return novo, caminhos


def textos_de(caminhos):
    """Os textos dos dois arquivos em disco (`registro.Textos`); None é arquivo ausente."""
    return R.Textos(*[c.read_text(encoding="utf-8") if c.exists() else None
                      for c in caminhos])


def bytes_de(caminhos):
    """Os bytes dos dois arquivos em disco (de um arquivo, se `caminhos` é um só caminho), para
    provar que nada foi regravado."""
    if isinstance(caminhos, pathlib.Path):
        return caminhos.read_bytes()
    return tuple(c.read_bytes() if c.exists() else None for c in caminhos)


def le_dos_arquivos(caminhos):
    """O registro lido dos dois arquivos em disco (a visão combinada)."""
    return R.le(textos_de(caminhos), caminhos)


def grava_textos(caminhos, textos):
    """Escreve `textos` (`registro.Textos`) nos dois arquivos; None apaga o arquivo."""
    for c, t in zip(caminhos, textos):
        if t is None:
            c.unlink(missing_ok=True)
        else:
            c.write_text(t, encoding="utf-8")


def comando(ctx, g):
    """`termos validar`: a listagem não faz requisição nem grava, `--listar` é o mesmo que
    sem opção, `--gravar` consulta só os pendentes, grava sincronizado e a cada N termos,
    não altera o protocolo, e a listagem traz as ações pendentes e o código da fase 1."""
    from ..termos import consulta as C                              # noqa: PLC0415
    from ..integracoes import tematres as T                              # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    from . import resultado                                         # noqa: PLC0415
    d = ctx.protocolo()
    listar = types.SimpleNamespace(gravar=False, listar=False)
    listar2 = types.SimpleNamespace(gravar=False, listar=True)
    gravar = types.SimpleNamespace(gravar=True, listar=False)

    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, ctx.texto_validacao)
        ctx_t.zotero  # a origem das sementes é relatada uma vez, antes das duas capturas
        antes = bytes_de(caminho)
        original = T.chamada

        def proibida(*a, **k):
            raise AssertionError("requisição na listagem")
        T.chamada = proibida
        try:
            with em_verboso(True):
                cod1, out1 = _quieto(lambda: V.cmd_validar(ctx_t, listar))
                cod2, out2 = _quieto(lambda: V.cmd_validar(ctx_t, listar2))
            fez = False
        except AssertionError:
            fez = True
        finally:
            T.chamada = original
        g.testa("listagem sem parâmetro: nenhuma requisição e nenhum arquivo alterado",
                not fez and bytes_de(caminho) == antes)
        g.testa("listagem: `--listar` é o mesmo que sem parâmetro",
                not fez and out1 == out2 and cod1 == cod2 == Saida.OK, f"{cod1} {cod2}")
        quieto = next((t for t in R.le(ctx.texto_validacao, ctx.caminhos_termos)
                       if R.sem_sugestoes(t) and R.decidido(t)), None)
        linhas1 = out1.split("\n")
        blocos = [x for x in linhas1 if x.startswith("Bloco")]
        vazias = [x for n, x in enumerate(linhas1) if x.startswith("Bloco")
                  and not x.endswith("— sem ocorrências")
                  and not (n + 1 < len(linhas1) and linhas1[n + 1].startswith("  QT"))]
        g.testa("listagem enxuta: o resumo e só as pendências, com os blocos e subblocos sempre "
                "presentes (o vazio com \"sem ocorrências\") e sem o termo sem pendência",
                "CONTROLE TERMINOLÓGICO" in out1 and not vazias
                and [x.split(" ")[1] for x in blocos] == ["1.1", "1.2", "1.3", "1.4", "2", "3"]
                and quieto is not None and repr(quieto["termo_informado"]) not in out1, out1[:300])
        # Contraprova do detector: uma listagem que fizesse uma requisição seria pega.
        listagem = V.listagem
        T.chamada = proibida
        V.listagem = lambda *a, **k: T.chamada("u", "search", "x")
        try:
            _quieto(lambda: V.cmd_validar(ctx_t, listar))
            pegou = False
        except AssertionError:
            pegou = True
        finally:
            T.chamada, V.listagem = original, listagem
        g.testa("listagem com rede: uma requisição na listagem seria detectada (o caso "
                "falharia)", pegou)

    # --gravar: registro com alguns termos aguardando consulta e um termo excedente.
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    for t in base:
        if not R.consultado(t) and _consultavel(t):
            t.update({"consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA})
    aguardando = [t for t in base if automaticos(d, t["faceta"], t["idioma"])][:3]
    for t in aguardando:
        for c in R.CAMPOS_SCRIPT + ("aceite_ReT",):
            t.pop(c, None)
    fora = {"faceta": base[0]["faceta"], "idioma": base[0]["idioma"],
            "termo_informado": "termo fora do quadro", "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA}
    # Um termo com recomendação de forma diferente da do quadro: o único a adotar. Os demais
    # com `ok` + recomendação trazem a própria forma e não são adotados.
    pend = {R.chave_de(x) for x in aguardando}
    adotavel = next((t for t in base if t.get("classificacao_recomendada") and R.aceite(t) is True
                     and R.chave_de(t) not in pend), None)
    if adotavel is not None:
        # Com contagem `nao_contavel`: ela acompanha a tabela transferida ao termo adotado, e a
        # STR regravada na mesma execução tem de usá-la (o termo adotado sai sem plural).
        adotavel["contagem"], adotavel["origem"] = "nao_contavel", "autoteste: termo não contável"
        adotavel["termos_localizados"] = [R.sugerido("forma recomendada diferente",
                                                      "autoteste")]
        adotavel.pop("termo_adotado", None)     # a adoção só vale com `termo_adotado` vazio
    alvo = aguardando[0]
    insts = automaticos(d, alvo["faceta"], alvo["idioma"])
    with tempfile.TemporaryDirectory() as tmp:
        # A busca corre com o registro sincronizado: a dessincronia (Bloco 2) a travaria.
        ctx_t, caminho = _ctx_temp(ctx, tmp, escreve(base))
        antes_proto = DP.bytes_em_disco(ctx.config)
        antes_t = DP.bytes_em_disco(ctx_t.config)
        chamar, feitas = rede_falsa({(insts[0]["endereco"], "search", alvo["termo_informado"]):
                                     preferido(alvo["termo_informado"])})
        cod_b, out_b = _quieto(lambda: V.cmd_buscar(ctx_t.com_integracoes(tematres=Tematres(chamar)), gravar))
        g.testa("`termos buscar --gravar`: consulta e grava o registro, sem a listagem nem a "
                "sincronização de `termos validar`, e indica o comando",
                cod_b == Saida.OK and "CONTROLE TERMINOLÓGICO" not in out_b
                and "termos validar" in out_b
                and DP.bytes_em_disco(ctx_t.config) == antes_t,
                out_b[-300:])
        # As ações sobre o quadro são de `termos validar --gravar`, sem rede; o termo
        # excedente entra depois da busca, para que a sincronia o retire.
        grava_textos(caminho, escreve(le_dos_arquivos(caminho) + [fora], textos_de(caminho)))
        ctx_v = ctx_t.com_validacao(textos_de(caminho))
        chamar_v, feitas_v = rede_falsa()
        cod, out = _quieto(lambda: V.cmd_validar(ctx_v.com_integracoes(tematres=Tematres(chamar_v)), gravar))
        out = out_b + out
        gravadas = le_dos_arquivos(caminho)
        texto_t = DP.em_disco(ctx_t.config)
        d_t = DP.com_dados(ctx_t, texto_t).protocolo()
        buscados = {a for _, t, a in feitas if t == "search"}
        g.testa("`--gravar`: só os termos aguardando consulta vão à rede",
                buscados <= {t["termo_informado"] for t in aguardando}
                and {t["termo_informado"] for t in aguardando} <= buscados, f"{sorted(buscados)}")
        g.testa("`--gravar`: o registro gravado fica sincronizado com o quadro, sem o termo "
                "excedente",
                R.diferenca(d_t, gravadas) == ([], []), f"{R.diferenca(d_t, gravadas)}")
        ga = next(t for t in gravadas if R.chave_de(t) == R.chave_de(alvo))
        g.testa("`--gravar`: descritor gravado com o termo e o instrumento em "
                "`termos_localizados` e a data, e os campos do pesquisador vazios",
                ga.get("classificacao_recomendada") == R.REC_DESCRITOR
                and ga.get("termos_localizados") == [R.sugerido(alvo["termo_informado"],
                                                              insts[0]["sigla"])]
                and R.consultado(ga)
                and ga.get("aceite_ReT") is None and not ga.get("termo_adotado"), f"{ga}")
        sem = [t for t in gravadas if R.chave_de(t) in {R.chave_de(x) for x in aguardando[1:]}]
        g.testa("`--gravar`: termo consultado sem sugestões recebe `[\"sem sugestões\"]` e o "
                "aceite `true`",
                sem and all(t.get("termos_localizados") == [R.SEM_SUGESTOES]
                            and t.get("aceite_ReT") is True for t in sem), f"{sem}")
        novo = "forma recomendada diferente"
        transferida = next((t for t in gravadas
                            if R.chave_de(t) == R.chave(adotavel["faceta"],
                                                        adotavel["idioma"], novo)), None)
        g.testa("`--gravar`: aceite true com recomendação de forma diferente → o termo "
                "recomendado é adotado, e a saída o relata",
                adotavel is not None and "termo adotado (termo recomendado" in out, out[:300])
        g.testa("`--gravar`: o termo adotado substitui o termo no quadro do protocolo, na "
                "mesma linha, e a tabela é transferida (consulta e aceite mantidos, termo "
                "adotado esvaziado, sem nova consulta)",
                transferida is not None and R.consultado(transferida)
                and R.aceite(transferida) is True
                and not transferida.get("termo_adotado")
                and novo not in buscados
                and any(novo in f_["linhas"][adotavel["idioma"]][c]
                        for f_ in d_t["tabelas"] if f_["id"] == adotavel["faceta"]
                        for c in f_["linhas"][adotavel["idioma"]])
                and not any(R.chave(f_["id"], i, x) == R.chave_de(adotavel)
                            for f_ in d_t["tabelas"] for i in d_t["idiomas"]
                            for x in f_["termos"][i]), f"{transferida}")
        from ..geracao import diferencas                            # noqa: PLC0415
        from ..dominio.termos import le_excecoes                    # noqa: PLC0415
        exc_t = le_excecoes(ctx_t.com_validacao(textos_de(caminho)))
        g.testa("`--gravar`: as STRs do protocolo são regeneradas do quadro editado",
                not diferencas(d_t, exc_t),
                str([(k, v["acrescentar"][:3], v["retirar"][:3], v["indecidiveis"][:1])
                     for k, v in sorted(diferencas(d_t, exc_t).items())]))
        g.testa("`--gravar`: o termo adotado traz a contagem `nao_contavel` e a STR regravada "
                "na mesma execução é a esperada com ela (sem o plural do termo adotado)",
                exc_t.get((novo, adotavel["idioma"]), {}).get("tipo") == "nao_contavel"
                and not diferencas(d_t, exc_t),
                f"{exc_t.get((novo, adotavel['idioma']))}")
        # Contraprova: com a regravação lendo o arquivo de termos anterior (a correção
        # desligada), o termo adotado sai com plural e a STR difere da esperada.
        from ..termos import registro as RG                         # noqa: PLC0415
        original_ctx = RG.ctx_com_termos_gravados
        RG.ctx_com_termos_gravados = lambda c, tabs: c
        try:
            with tempfile.TemporaryDirectory() as tmp2:
                ctx_c, caminho_c = _ctx_temp(ctx, tmp2, escreve(base))
                _quieto(lambda: V.cmd_validar(
                    ctx_c.com_validacao(textos_de(caminho_c)).com_integracoes(
                        tematres=Tematres(rede_falsa()[0])), gravar))
                d_c = DP.com_dados(ctx_c, DP.em_disco(ctx_c.config)).protocolo()
                dif_c = diferencas(d_c, le_excecoes(ctx_c.com_validacao(textos_de(caminho_c))))
        finally:
            RG.ctx_com_termos_gravados = original_ctx
        g.testa("`--gravar`: a regravação da STR com o arquivo de termos anterior deixa o "
                "plural do termo adotado (o caso falharia sem a correção)", bool(dif_c),
                f"{sorted(dif_c)}")

        g.testa("`--gravar` do autoteste não toca o protocolo do projeto",
                DP.bytes_em_disco(ctx.config) == antes_proto)
        g.testa("`--gravar`: a listagem é impressa ao fim, com o registro gravado e o que "
                "foi aplicado ao quadro",
                "(gravado nesta execução, sem busca)" in out
                and "aplicado ao quadro do protocolo nesta execução" in out
                and not feitas_v, out[-300:])
        g.testa("`--gravar`: o código de saída é o da fase 1",
                cod == V.consistencia(DP.com_dados(ctx_t, texto_t)
                                      .com_validacao(escreve(gravadas)), d_t).codigo
                and cod == Saida.OK,
                f"{cod}")

    # Gravação a cada N termos e ao fim.
    tabs = R.sincroniza(d, [])
    pend = V.pendentes(d, tabs)
    contagens = []
    original = V.GRAVA_A_CADA
    V.GRAVA_A_CADA = 2
    try:
        chamar, _ = rede_falsa()
        V.consulta_pendentes(d, tabs, TM.Rede(chamar, pausa=0),
                             lambda: contagens.append(sum(R.consultado(t) for t in tabs)),
                             emite=lambda x: None)
    finally:
        V.GRAVA_A_CADA = original
    esperado = list(range(2, len(pend) + 1, 2)) + [len(pend)]
    g.testa("`--gravar`: gravação a cada N termos e ao fim", contagens == esperado,
            f"{contagens[:5]}… esperado {esperado[:5]}…")

    # Arquivo de termos editado durante a execução (spec, D3/D4): o `--gravar` recusa com
    # `FonteMudou` (REPROVADO), nomeia o arquivo e não grava.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, escreve(base))
        grava_textos(caminho, escreve(le_dos_arquivos(caminho) + [fora],
                                      textos_de(caminho)))
        m = ctx_t.com_validacao(textos_de(caminho))
        m.texto_validacao        # a leitura registrada nos alvos, como a execução a faria
        m = m.com_destino_em_memoria()
        editado = "# editado pelo pesquisador durante a execução\n"
        m._destino["termos"] = editado
        relativo_t = ctx_t.config.relativo(ctx_t.config.caminho("protocolo.termos"))
        from ..erros import FonteMudou                             # noqa: PLC0415
        recusou = None
        try:
            V.cmd_validar(m.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar)
        except FonteMudou as e:
            recusou = str(e)
        g.testa("`--gravar` com o arquivo de termos editado no meio: `FonteMudou` (REPROVADO) "
                "nomeia o arquivo e nada é gravado",
                recusou is not None and relativo_t in recusou
                and m._destino["termos"] == editado
                and m._lidos["termos"] == textos_de(caminho).termos, f"{recusou!r}")
        # Demonstração (por construção): sem a conferência, a recusa não dispara e a
        # gravação passa; a troca é desfeita em seguida.
        from ..contexto import Contexto                             # noqa: PLC0415
        original_confere = Contexto._mesmo_texto
        Contexto._mesmo_texto = staticmethod(lambda lido, corrente: True)
        aceitou = False
        try:
            with tempfile.TemporaryDirectory() as tmp2:
                ctx_t2, caminho2 = _ctx_temp(ctx, tmp2, escreve(base))
                grava_textos(caminho2, escreve(le_dos_arquivos(caminho2) + [fora],
                                               textos_de(caminho2)))
                m2 = ctx_t2.com_validacao(textos_de(caminho2))
                m2.texto_validacao
                m2 = m2.com_destino_em_memoria()
                m2._destino["termos"] = editado
                V.cmd_validar(m2.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar)
                aceitou = True
        except FonteMudou:
            aceitou = False
        finally:
            # Sem o envoltório, a classe ficaria com a comparação como método comum (o acesso
            # pela classe devolve a função, não o descritor `staticmethod`).
            Contexto._mesmo_texto = staticmethod(original_confere)
        g.testa("sem a conferência do arquivo de termos, o `--gravar` passaria mesmo com o "
                "arquivo editado (o caso da recusa reprova)", aceitou,
                "ainda recusou sem a conferência")

    # Ações pendentes no quadro e código da fase 1.
    livre = R_LIVRE.interno
    f = next(x for x in d["tabelas"] for i in d["idiomas"] if x["linhas"][i][livre])
    idioma = next(i for i in d["idiomas"] if f["linhas"][i][livre])
    termo = f["linhas"][idioma][livre][0]
    tabs = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    for t in tabs:
        if R.chave_de(t) == R.chave(f["id"], idioma, termo):
            t.update({"consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA, "termos_localizados": [R.sugerido(termo, "x")],
                      "classificacao_recomendada": "descritor", "aceite_ReT": True,
                      "termo_adotado": termo + " ajustado"})
    acoes = V.acoes(d, tabs)
    ajustado = termo + " ajustado"
    g.testa("ações sobre o quadro: substituir pelo termo adotado e, já com ele, mover de "
            "linha, no QT e idioma",
            f"substituir {termo!r} por {ajustado!r} no {f['ct']} {idioma}" in acoes
            and any(x.startswith(f"mover {ajustado!r} de {R_LIVRE.texto!r} para "
                                 f"{R_DESCRITORES.texto!r}") for x in acoes), f"{acoes}")
    cod, out = _quieto(lambda: V.listagem(ctx.com_validacao(escreve(tabs)), d, tabs))
    g.testa("listagem: a fase 1 que reprova dá REPROVADO, e as ações aparecem",
            cod == Saida.REPROVADO and "substituir" in out, f"{cod}")
    cod, _ = _quieto(lambda: V.listagem(ctx, d, R.le(ctx.texto_validacao, ctx.caminhos_termos)))
    g.testa("listagem: fase 1 sem problema dá OK", cod == Saida.OK, f"{cod}")

    # Duplicata: `termos buscar --gravar` é travado sem requisição; `termos validar --gravar`
    # retira a duplicata mesmo com a etapa 1 reprovada só por ela, e revalida.
    outro = next((i for i in d["idiomas"] if i != idioma), None)
    if outro:
        texto_dup = DP.edita_celula(DP.dados(ctx), f["id"], livre, outro,
                                    lambda c: c + [termo])
        d_dup = DP.com_dados(ctx, texto_dup).protocolo()
        probs = V.consistencia_do_quadro(d_dup)
        if not any(CN.MARCA_DUPLICATA in str(x) for x in probs):
            g.falha("duplicata: a cópia do protocolo não criou a duplicata")
        else:
            with tempfile.TemporaryDirectory() as tmp:
                ctx_d, _ = _ctx_temp(ctx, tmp, escreve(base), texto_dup)
                chamar_d, feitas_d = rede_falsa()
                cod_d, out_d = _quieto(lambda: V.cmd_buscar(ctx_d.com_integracoes(tematres=Tematres(chamar_d)), gravar))
                g.testa("duplicata: `termos buscar --gravar` é travado, sem requisição, e "
                        "nomeia a duplicata",
                        cod_d == Saida.REPROVADO and not feitas_d
                        and "duplicata no QT" in out_d, f"{cod_d.name} {len(feitas_d)}")
                cod_v, out_v = _quieto(lambda: V.cmd_validar(ctx_d.com_integracoes(tematres=Tematres(chamar_d)), gravar))
                # O contexto guarda o protocolo lido no início do comando: o estado gravado
                # lê-se do arquivo, não do cache.
                d_depois = DP.com_dados(ctx_d, DP.em_disco(ctx_d.config)).protocolo()
                tabelas_d = le_dos_arquivos(ctx_d.caminhos_termos)
                g.testa("duplicata: `termos validar --gravar` a retira mesmo com a etapa 1 "
                        "reprovada só por ela, revalida e deixa o registro sincronizado",
                        cod_v == Saida.OK
                        and not V.consistencia_do_quadro(d_depois)
                        and R.diferenca(d_depois, tabelas_d) == ([], []),
                        f"{cod_v.name} consistencia={list(V.consistencia_do_quadro(d_depois))} "
                        f"diferenca={R.diferenca(d_depois, tabelas_d)} {out_v[-200:]}")
                # Contraprova: sem a retirada, a duplicata continua reprovando e o protocolo
                # não é editado.
                original_so = V._so_duplicata
                V._so_duplicata = lambda dd: False
                try:
                    with tempfile.TemporaryDirectory() as tmp2:
                        ctx_r, _ = _ctx_temp(ctx, tmp2, escreve(base), texto_dup)
                        antes_r = DP.bytes_em_disco(ctx_r.config)
                        _, out_r = _quieto(lambda: V.cmd_validar(ctx_r.com_integracoes(tematres=Tematres(chamar_d)), gravar))
                        igual = DP.bytes_em_disco(ctx_r.config) == antes_r
                finally:
                    V._so_duplicata = original_so
                g.testa("remover-duplicata desligado: com a etapa 1 reprovada só por "
                        "duplicata, o protocolo não seria editado (o caso falharia)",
                        igual and "não é editado" in out_r, out_r[-200:])

    # Escolha por base no arquivo de termos (`reducao`, `subconjuntos`): `termos validar --gravar`
    # a preserva no termo que fica e a retira com o termo que sai do quadro. Os valores
    # esperados são literais, lidos do arquivo gravado com `tomllib`. O `--gravar` passa por
    # `grava` -> `sincroniza_texto_termos`, que mantém o bloco do termo que fica byte a byte
    # (só a consulta passa por `_com_consulta`). O controle sabota esse caminho: `_com_consulta`
    # devolve o bloco mantido sem as linhas `reducao`/`subconjuntos`. A entrada é montada fora
    # do controle e conferida com os campos antes do `--gravar`, de modo que o controle só
    # reprova pela perda no `--gravar`.
    tabs_e = R.sincroniza(d, [])
    fica = tabs_e[0]
    sai = next((t for t in tabs_e if R.chave_de(t) != R.chave_de(fica)), None)
    if sai is None:
        g.falha("escolha por base: o quadro tem um só termo")
        return
    texto_e = DP.dados(ctx)
    for c, v in list(DP.quadro(texto_e, sai["faceta"]).items()):
        if isinstance(v, dict) and sai["idioma"] in v:
            texto_e = DP.edita_celula(texto_e, sai["faceta"], c, sai["idioma"],
                                      lambda l: [x for x in l if R.normaliza_termo(x)
                                                 != R.normaliza_termo(sai["termo_informado"])])
    d_e = DP.com_dados(ctx, texto_e).protocolo()
    if any(R.chave_de(t) == R.chave_de(sai) for t in R.sincroniza(d_e, [])):
        g.falha("escolha por base: a cópia do protocolo não retirou o termo")
        return
    escolha_fica = {"reducao": {"eric": "motivo do pesquisador"},
                    "subconjuntos": {"eric": [f"{ident(I_STR, 1)}b"]}}
    escolha_sai = {"reducao": {"wos": "outro motivo"},
                   "subconjuntos": {"wos": [f"{ident(I_STR, 2)}a"]}}

    def com_escolha(base_t, escolhas):
        """`base_t` com a escolha por base nas tabelas dos termos citados (chave -> campos)."""
        return [{**t, **escolhas[R.chave_de(t)]} if R.chave_de(t) in escolhas else t
                for t in base_t]

    registro_e = escreve(com_escolha(R.sincroniza(d, []),
                                     {R.chave_de(fica): escolha_fica,
                                      R.chave_de(sai): escolha_sai}))
    entrada_e = tomllib.loads(registro_e.termos).get("termos", [])

    def sem_escolha(bloco, t, tabela):
        """`_com_consulta` sabotado: o bloco mantido volta sem `reducao`/`subconjuntos`."""
        linhas = original_cc(bloco, t, tabela).splitlines(keepends=True)
        campos = R._campos_do_bloco(linhas)
        for inicio, fim in sorted((campos[c] for c in ("reducao", "subconjuntos")
                                   if c in campos), reverse=True):
            del linhas[inicio:fim]
        return "".join(linhas)

    original_cc = R._com_consulta

    def gravado(controle=False):
        """O que `termos validar --gravar` deixa no arquivo de termos, lido com `tomllib`."""
        if controle:
            R._com_consulta = sem_escolha
        try:
            with tempfile.TemporaryDirectory() as tmp_e:
                ctx_e, cam_e = _ctx_temp(ctx, tmp_e, registro_e, texto_e)
                chamar_e, _ = rede_falsa()
                _quieto(lambda: V.cmd_validar(ctx_e.com_integracoes(tematres=Tematres(chamar_e)),
                                              gravar))
                return tomllib.loads(cam_e.termos.read_text(encoding="utf-8")).get("termos", [])
        finally:
            R._com_consulta = original_cc

    def da_chave(tabelas, t):
        return next((x for x in tabelas if R.chave(x.get("faceta"), x.get("idioma"),
                                                    x.get("termo")) == R.chave_de(t)), None)

    def preserva(tabelas):
        mantida, retirada = da_chave(tabelas, fica), da_chave(tabelas, sai)
        return (mantida is not None and retirada is None
                and mantida.get("reducao") == escolha_fica["reducao"]
                and mantida.get("subconjuntos") == escolha_fica["subconjuntos"])

    lida = da_chave(entrada_e, fica)
    entrada_ok = (lida is not None and lida.get("reducao") == escolha_fica["reducao"]
                  and lida.get("subconjuntos") == escolha_fica["subconjuntos"])
    e = gravado()
    g.testa("`--gravar`: a escolha por base (`reducao`, `subconjuntos`) fica no termo "
            "mantido e sai com o termo retirado do quadro", preserva(e),
            f"{da_chave(e, fica)} {da_chave(e, sai)}")
    e_c = gravado(controle=True)
    g.testa("`--gravar` que regrava o bloco mantido sem `reducao`/`subconjuntos`: com a "
            "entrada trazendo a escolha, o termo mantido a perderia (o caso falharia)",
            entrada_ok and not preserva(e_c), f"entrada={lida} gravado={da_chave(e_c, fica)}")

    # Instrumento Manual: pendência derivada do protocolo, sem consulta.
    from ..dados import cmd_pendencias                              # noqa: PLC0415
    sigla = insts[0]["sigla"]
    modo_doc = {v: c for c, v in D_MODO.valores.items()}
    manual = DP.dados(ctx)
    DP.instrumento(manual, sigla)["modo"] = modo_doc[MODO_MANUAL]
    ctx_m = DP.com_dados(ctx, manual)
    dm = ctx_m.protocolo()
    if dm["instrumentos"][sigla]["modo"] != MODO_MANUAL:
        g.falha("instrumento Manual: a cópia do protocolo não mudou o modo")
        return
    tabs = R.sincroniza(dm, [])
    chamar, feitas = rede_falsa()
    V.consulta_pendentes(dm, tabs, TM.Rede(chamar, pausa=0), lambda: None,
                         emite=lambda x: None)
    end_manual = {i["endereco"] for x in dm["idiomas"] for f_ in dm["tabelas"]
                  for i in manuais(dm, f_["id"], x)}
    g.testa("instrumento Manual não é consultado pelo `--gravar`",
            not any(e in end_manual and e not in {i["endereco"] for x in dm["idiomas"]
                                                  for f_ in dm["tabelas"]
                                                  for i in automaticos(dm, f_["id"], x)}
                    for e, _, _ in feitas), f"{sorted(end_manual)}")
    _, out = _quieto(lambda: cmd_pendencias(ctx_m))
    com_manual = sum(1 for t in R.sincroniza(dm, R.le(ctx.texto_validacao, ctx.caminhos_termos))
                     if manuais(dm, t["faceta"], t["idioma"]) and not R.decidido(t))
    g.testa("pendencias mostrar deriva a pendência manual do protocolo",
            com_manual == 0 or f"{com_manual} termo(s) pendente de validação manual" in out,
            out[:200])
    saida = []
    V.listagem(ctx_m.com_validacao(escreve(tabs)), dm, tabs, saida.append)
    g.testa("listagem mostra a pendência de validação manual",
            f"pendente de validação manual em {sigla}" in "\n".join(saida))


def sem_consulta(ctx, g):
    """`termos validar --sem-consulta`: listagem sem requisição, com a célula pendente
    mantida e a remissão a `termos sugerir`; `--sem-consulta --gravar` é USO; com uma rede
    que falha a qualquer requisição, a listagem termina sem FONTE_EXTERNA e a contraprova
    sem `--sem-consulta` falha na coleta."""
    from ..termos import validacao as V                             # noqa: PLC0415
    from ..dominio.controle_terminologico import lingua_nativa      # noqa: PLC0415
    from . import resultado                                         # noqa: PLC0415
    d = ctx.protocolo()
    nativa = lingua_nativa(d["idiomas"])
    cel = None
    for ff in d["tabelas"]:
        for r in LINHAS_CT:
            cc = r.interno
            for ii in d["idiomas"]:
                if (ii != nativa and ff["linhas"][nativa][cc] and ff["linhas"][ii][cc]
                        and automaticos(d, ff["id"], ii) and automaticos(d, ff["id"], nativa)):
                    cel = (ff, cc, ii)
                    break
            if cel:
                break
        if cel:
            break
    if cel is None:
        g.falha("mutação não aplicada: nenhuma célula de outro idioma com instrumento "
                "Automático nos dois idiomas")
        return
    ff, cc, ii = cel
    texto_pend = marca_celula(DP.dados(ctx), d, ff["id"], cc, ii, "")
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    ns_sem = types.SimpleNamespace(gravar=False, listar=False, sem_consulta=True, json=False)
    ns_sem_json = types.SimpleNamespace(gravar=False, listar=False, sem_consulta=True,
                                        json=True)
    ns_gravar = types.SimpleNamespace(gravar=True, listar=False, sem_consulta=True)
    ns_versao = types.SimpleNamespace(gravar=False, listar=False, sem_consulta=True,
                                      versao=True)

    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, escreve(base), texto_pend)
        antes = (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config))
        feitas = []

        def falha_qualquer(end, task, arg):
            feitas.append((end, task, arg))
            raise FonteExterna("rede falha a qualquer requisição")

        ctx_f = ctx_t.com_integracoes(tematres=Tematres(falha_qualquer))
        cod, out = _quieto(lambda: resultado(lambda: V.cmd_validar(ctx_f, ns_sem)))
        cod_j, out_j = _quieto(lambda: resultado(lambda: V.cmd_validar(ctx_f, ns_sem_json)))
        doc = json.loads(out_j) if cod_j[0] != Saida.FONTE_EXTERNA and out_j else None
        linha = next((x for x in out.split("\n") if "instrumentos não consultados" in x), "")
        g.testa("`--sem-consulta` com célula pendente: nenhuma requisição, a célula segue "
                "pendente, sem candidatos, com a indicação de que os instrumentos não foram "
                "consultados e a remissão a `termos sugerir`",
                not feitas and cod[0] != Saida.FONTE_EXTERNA
                and "célula vazia" in out and "instrumentos não consultados" in linha
                and "termos sugerir" in linha
                and (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config)) == antes,
                f"{cod[0].name} feitas={len(feitas)} linha={linha!r}")
        g.testa("`--sem-consulta --json`: a mesma listagem e o mesmo código, com a indicação "
                "de que os instrumentos não foram consultados",
                not feitas and doc is not None
                and doc["codigo"] == int(cod[0])
                and any("instrumentos não consultados" in x and "termos sugerir" in x
                        for x in doc["saida"]), f"{cod_j[0].name} {out_j[:200]!r}")

        # Sem consulta com gravar (e com versao): USO, sem requisição nem gravação.
        for nome, ns in (("--gravar", ns_gravar), ("--versao", ns_versao)):
            cod_u, _ = _quieto(lambda: resultado(lambda: V.cmd_validar(ctx_f, ns)))
            msgs_u = cod_u[1]
            g.testa(f"`--sem-consulta {nome}`: USO, sem requisição e sem gravar",
                    cod_u[0] == Saida.USO and msgs_u and "--sem-consulta" in msgs_u[0]
                    and not feitas
                    and (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config)) == antes,
                    f"{cod_u[0].name} {msgs_u[:1]}")

        # Contraprova: sem `--sem-consulta`, a coleta bate na rede que falha e termina
        # FONTE_EXTERNA; com `--sem-consulta`, a listagem termina sem FONTE_EXTERNA.
        ns_consulta = types.SimpleNamespace(gravar=False, listar=False, sem_consulta=False)
        feitas.clear()
        cod_c, out_c = _quieto(lambda: resultado(lambda: V.cmd_validar(ctx_f, ns_consulta)))
        g.testa("sem `--sem-consulta`, a coleta com a rede que falha termina FONTE_EXTERNA "
                "(o caso falharia se `--sem-consulta` ainda coletasse)",
                cod_c[0] == Saida.FONTE_EXTERNA and bool(feitas)
                and cod[0] != Saida.FONTE_EXTERNA,
                f"{cod_c[0].name} feitas={len(feitas)} sem={cod[0].name}")


def manifesto(ctx, g):
    """O gancho de falha, o manifesto passivo em `[temporarios] pasta` e o caminho manual do
    termo interrompido: nada de rede além das respostas em memória."""
    from ..config import Configuracao                            # noqa: PLC0415
    from ..dominio.controle_terminologico import lingua_nativa  # noqa: PLC0415
    from ..termos import consulta as C                          # noqa: PLC0415
    from ..termos import manifesto as M                         # noqa: PLC0415
    from ..integracoes import tematres as T                          # noqa: PLC0415
    from ..termos import validacao as V                         # noqa: PLC0415
    from . import resultado, temporarios_em                     # noqa: PLC0415
    d = ctx.protocolo()
    # As contagens do arquivo de termos acompanham o registro: sem elas, a STR do quadro não
    # se gera (plural indecidível) e o `--gravar` reprova por outro motivo.
    contagens = [{c: t[c] for c in R.CAMPOS_ID + R.CAMPOS_TERMOS if c in t}
                 for t in R.le(ctx.texto_validacao, ctx.caminhos_termos)]
    tabelas = R.sincroniza(d, contagens)
    autos = [t for t in tabelas if automaticos(d, t["faceta"], t["idioma"])]
    if len(autos) < 4:
        g.falha("manifesto: menos de quatro termos com instrumento Automático")
        return
    # Os termos que o `termos buscar --gravar` pularia por ocorrência dos Blocos 1.2 a 1.4
    # não são consultados: ficam fora do caso.
    pular0 = V.termos_pulados(d, V.pendencias12(ctx, d, tabelas))
    livres = [t for t in autos if R.chave_de(t) not in pular0]
    if len(livres) < 4:
        g.falha("manifesto: menos de quatro termos consultáveis sem ocorrência dos Blocos 1.2 a 1.4")
        return
    pendentes_ = livres[:3]
    for t in autos[:autos.index(pendentes_[0])]:
        t["consultado_em"] = DATA
        t["origem_da_consulta"] = R.ORIGEM_AUTOMATICA
    base = escreve(tabelas)
    insts = [automaticos(d, t["faceta"], t["idioma"]) for t in pendentes_]
    alvo = pendentes_[2]
    falha = {(insts[2][-1]["endereco"], "search", alvo["termo_informado"]):
             "limite excedido (HTTP 429)"}
    gravar = types.SimpleNamespace(gravar=True, listar=False)
    listar = types.SimpleNamespace(gravar=False, listar=False)
    pausa = 0

    def lista_de_manifestos(ctx_t):
        return sorted(ctx_t.config.caminho("temporarios.pasta")
                      .glob("consulta_manual_termos_*.md"))

    def contexto_em(pasta):
        ctx_t, caminho = _ctx_temp(ctx, pasta, base)
        dado = temporarios_em(copy.deepcopy(ctx_t.config.dado),
                              pathlib.Path(pasta) / "tmp")
        return (ctx_t.com_config(Configuracao(dado, ctx_t.config.arquivo))
                .com_zotero(ctx.zotero)), caminho

    # 1.1 — o gancho recebe o termo interrompido, as restantes, o erro e o histórico.
    lista_spy = V.pendentes(d, copy.deepcopy(tabelas))
    k_alvo = next(i for i, x in enumerate(lista_spy)
                  if R.chave_de(x) == R.chave_de(alvo))
    restantes_esperadas = [R.chave_de(x) for x in lista_spy[k_alvo + 1:]]
    spy = []
    chamar, feitas = rede_falsa(falhas=falha)
    try:
        V.consulta_pendentes(d, copy.deepcopy(tabelas), TM.Rede(chamar, pausa=pausa),
                             lambda: None, emite=lambda x: None,
                             ao_falhar=lambda *a: spy.append(a))
        erro = None
    except FonteExterna as e:
        erro = e
    ultimo = spy[0][3][-1] if spy and spy[0][3] else None
    g.testa("gancho de falha: recebe o termo interrompido, as tabelas restantes, o erro e a "
            "última requisição, sem requisição depois da falha",
            erro is not None and spy and R.chave_de(spy[0][0]) == R.chave_de(alvo)
            and [R.chave_de(x) for x in spy[0][1]] == restantes_esperadas
            and isinstance(spy[0][2], FonteExterna)
            and "429" in str(spy[0][2])
            and ultimo == (insts[2][-1]["endereco"], "search", alvo["termo_informado"])
            and {a for _, t, a in feitas if t == "search"}
            == {x["termo_informado"] for x in lista_spy[:k_alvo + 1]}, f"{spy} {feitas[-2:]}")

    # 1.2/1.3 — falha no terceiro termo: manifesto gravado, registro dos dois primeiros.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = contexto_em(tmp)
        chamar, feitas = rede_falsa(falhas=falha)
        try:
            _quieto(lambda: V.cmd_buscar(ctx_t.com_integracoes(tematres=Tematres(chamar)), gravar))
            erro_busca = None
        except FonteExterna as e:
            erro_busca = str(e)
        arqs = lista_de_manifestos(ctx_t)
        texto = arqs[0].read_text(encoding="utf-8") if arqs else ""
        interrompida, _, restantes = texto.partition("## Requisições restantes")
        g.testa("manifesto: a falha no terceiro termo termina com FONTE_EXTERNA e grava um "
                "único arquivo com data e hora no nome",
                erro_busca is not None and len(arqs) == 1
                and arqs[0].name.startswith("consulta_manual_termos_")
                and arqs[0].suffix == ".md", f"{erro_busca} {[a.name for a in arqs]}")
        g.testa("manifesto: a requisição interrompida abre o arquivo, com a URL que falhou",
                f"| {alvo['termo_informado']} |" in interrompida
                and T.url(insts[2][-1]["endereco"], "search", alvo["termo_informado"])
                in interrompida, interrompida[-300:])
        g.testa("manifesto: as requisições restantes vêm na ordem do quadro, e os termos já "
                "gravados não constam do arquivo",
                f"| {pendentes_[0]['termo_informado']} |" not in texto
                and f"| {pendentes_[1]['termo_informado']} |" not in texto
                and (not restantes or "search" in restantes),
                texto[:400])
        g.testa("manifesto: a causa HTTP 429 avisa que a execução manual só ocorre depois de "
                "cessada a restrição", "restrição" in texto and "HTTP 429" in texto)
        g.testa("manifesto: nenhuma quarta requisição é feita",
                feitas[-1][1:] == ("search", alvo["termo_informado"]), f"{feitas[-2:]}")
        gravadas = le_dos_arquivos(caminho)
        primeiras = [t for t in gravadas
                     if R.chave_de(t) in {R.chave_de(x) for x in pendentes_[:2]}]
        g.testa("manifesto: os dois primeiros termos continuam gravados, com origem "
                "automática, e o interrompido fica aguardando consulta",
                len(primeiras) == 2
                and all(R.consultado(t) and R.origem(t) == R.ORIGEM_AUTOMATICA
                        for t in primeiras)
                and not any(c in next(t for t in gravadas
                                      if R.chave_de(t) == R.chave_de(alvo))
                            for c in R.CAMPOS_SCRIPT),
                f"{primeiras}")

        # 3.1 — preenchimento manual do terceiro e adoção por `termos validar --gravar`.
        t3 = next(t for t in gravadas if R.chave_de(t) == R.chave_de(alvo))
        t3.update({"consultado_em": DATA, "origem_da_consulta": R.ORIGEM_MANUAL,
                   "termos_localizados": ["forma manual (manual)"],
                   "termo_recomendado": "forma manual",
                   "classificacao_recomendada": R.REC_DESCRITOR, "aceite_ReT": True,
                   "termo_adotado": "forma manual adotada"})
        grava_textos(caminho, escreve(gravadas, textos_de(caminho)))
        # Contexto novo: o texto do registro fica em memória por execução.
        ctx_manual = ctx_t.com_validacao(textos_de(caminho))
        antes = lista_de_manifestos(ctx_t)
        chamar, feitas = rede_falsa()
        cod, out = _quieto(lambda: V.cmd_buscar(ctx_manual.com_integracoes(tematres=Tematres(chamar)), gravar))
        buscados = {a for _, t, a in feitas if t == "search"}
        g.testa("termo manual: a leitura aceita e o `termos buscar --gravar` seguinte não o "
                "reconsulta nem grava manifesto",
                cod == Saida.OK and alvo["termo_informado"] not in buscados
                and lista_de_manifestos(ctx_t) == antes,
                f"{cod.name} {sorted(buscados)[:3]}")
        ctx_v = ctx_manual.com_validacao(textos_de(caminho))
        cod_v, out_v = _quieto(lambda: V.cmd_validar(ctx_v.com_integracoes(tematres=Tematres(chamar)), gravar))
        protocolo_t = DP.texto_em_disco(ctx_t.config)
        g.testa("termo manual: `termos validar --gravar` aplica ao quadro a adoção do termo "
                "manual, como em qualquer termo consultado",
                cod_v == Saida.OK and "forma manual adotada" in protocolo_t
                and "aplicado ao quadro do protocolo nesta execução" in out_v,
                f"{cod_v.name} {out_v[-200:]}")

    # Cabeçalho e alternativas, sem rede: instrumento interrompido, prefixo e restrição.
    erro_fonte = FonteExterna("limite excedido (HTTP 429)")
    historico = [(insts[0][0]["endereco"], "search", pendentes_[0]["termo_informado"])]
    cabecalho = M.texto(d, pendentes_[0], pendentes_[1:], erro_fonte, historico, 0)
    g.testa("manifesto: o cabeçalho nomeia o instrumento interrompido",
            any(linha.startswith("- Termo e instrumento interrompidos")
                and insts[0][0]["sigla"] in linha
                for linha in cabecalho.splitlines()), cabecalho[:400])
    g.testa("manifesto: a consulta por prefixo (`suggestDetails`) aparece como alternativa "
            "para os termos restantes, sem substituir a consulta principal",
            "Alternativa por prefixo" in cabecalho
            and "não substitui a consulta principal" in cabecalho
            and T.url(insts[1][0]["endereco"], "suggestDetails",
                      pendentes_[1]["termo_informado"]) in cabecalho,
            cabecalho[-600:])
    captcha = M.texto(d, pendentes_[0], [], FonteExterna("página com marca de captcha"), [], 0)
    proibido = M.texto(d, pendentes_[0], [], FonteExterna("bloqueio (HTTP 403)"), [], 0)
    g.testa("manifesto: captcha e HTTP 403 também avisam que a execução manual só ocorre "
            "depois de cessada a restrição",
            "restrição" in captcha and "restrição" in proibido)

    # Sem falha: nenhum manifesto. Sem `--gravar`: nenhuma requisição e nenhum manifesto.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = contexto_em(tmp)
        chamar, feitas = rede_falsa()
        cod, _ = _quieto(lambda: V.cmd_buscar(ctx_t.com_integracoes(tematres=Tematres(chamar)), gravar))
        g.testa("manifesto: todos os termos consultados sem falha não grava manifesto",
                cod == Saida.OK and not lista_de_manifestos(ctx_t), cod.name)
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = contexto_em(tmp)
        chamar, feitas = rede_falsa()
        _quieto(lambda: V.cmd_buscar(ctx_t.com_integracoes(tematres=Tematres(chamar)), listar))
        g.testa("manifesto: o plano sem `--gravar` não faz requisição nem grava manifesto",
                not feitas and not lista_de_manifestos(ctx_t))

    # Falha ao gravar o manifesto não mascara a FONTE_EXTERNA.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = contexto_em(tmp)
        original = V.M.grava
        V.M.grava = lambda *a, **k: (_ for _ in ()).throw(OSError("permissão negada"))
        try:
            chamar, feitas = rede_falsa(falhas=falha)
            cod, msgs = resultado(lambda: V.cmd_buscar(ctx_t.com_integracoes(tematres=Tematres(chamar)), gravar))
        finally:
            V.M.grava = original
        g.testa("manifesto: falha ao gravar termina com FONTE_EXTERNA, nomeia a causa "
                "original e a falha do arquivo, sem mascarar o erro",
                cod == Saida.FONTE_EXTERNA and "429" in msgs[0]
                and "permissão negada" in msgs[0] and "manifesto" in msgs[0], f"{msgs[:1]}")
        gravadas = le_dos_arquivos(caminho)
        g.testa("manifesto: a falha de escrita mantém o registro já gravado",
                len([t for t in gravadas if R.consultado(t)]) == 2, f"{gravadas[:3]}")

    # Outros comandos que consultam não gravam manifesto.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = contexto_em(tmp)
        chamar, feitas = rede_falsa(falhas=falha)
        resultado(lambda: V.cmd_validar(ctx_t.com_integracoes(tematres=Tematres(chamar)), gravar))
        g.testa("manifesto: `termos validar --gravar` não grava manifesto de consulta manual",
                not lista_de_manifestos(ctx_t))
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = contexto_em(tmp)
        nao_nativa = next(i for i in d["idiomas"] if i != lingua_nativa(d["idiomas"]))
        termo = d["tabelas"][0]["termos"][nao_nativa][0]
        chamar, feitas = rede_falsa(falhas={(insts[0][0]["endereco"], "search"): "erro de rede"})
        resultado(lambda: V.cmd_versoes(
            ctx_t.com_integracoes(tematres=Tematres(chamar)), types.SimpleNamespace(faceta=d["tabelas"][0]["id"], idioma=nao_nativa,
                                         termo=[termo])))
        g.testa("manifesto: `versoes validar` não grava manifesto de consulta manual",
                not lista_de_manifestos(ctx_t))

    # Contraprova: sem o gancho, a mesma falha não grava arquivo.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = contexto_em(tmp)
        chamar, feitas = rede_falsa(falhas=falha)
        try:
            V.consulta_pendentes(d, R.le(base, "registro"), TM.Rede(chamar, pausa=pausa),
                                 lambda: None, emite=lambda x: None)
        except FonteExterna:
            pass
        g.testa("manifesto: com o gancho desligado, a mesma falha não grava arquivo (o caso "
                "falharia)", not lista_de_manifestos(ctx_t))


# ------------------------------------------------ edição do quadro pelo --gravar
def edicao(ctx, g):
    """`--gravar` aplica ao quadro a substituição e o movimento, sobre cópias temporárias:
    substituição que repetiria termo fica a decidir à mão; protocolo mudado durante a
    execução não é gravado; quadro relido diferente do planejado não é gravado (contraprova
    da releitura); sem ação, o protocolo fica idêntico byte a byte."""
    from ..termos import quadro as Q                                # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    d = ctx.protocolo()
    gravar = types.SimpleNamespace(gravar=True, listar=False)
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    livre, desc = R_LIVRE.interno, R_DESCRITORES.interno
    f = next(x for x in d["tabelas"] for i in d["idiomas"]
             if x["linhas"][i][livre] and x["linhas"][i][desc])
    idioma = next(i for i in d["idiomas"] if f["linhas"][i][livre] and f["linhas"][i][desc])
    termo, existente = f["linhas"][idioma][livre][0], f["linhas"][idioma][desc][0]

    def com(**campos):
        tabs = [dict(t) for t in base]
        for t in tabs:
            if R.chave_de(t) == R.chave(f["id"], idioma, termo):
                t.update(campos)
        return tabs

    # Sem ação: o protocolo fica idêntico byte a byte.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = _ctx_temp(ctx, tmp, escreve(base))
        antes = DP.bytes_em_disco(ctx_t.config)
        _quieto(lambda: V.cmd_validar(ctx_t.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
        g.testa("`--gravar` sem ação sobre o quadro: o protocolo fica idêntico",
                DP.bytes_em_disco(ctx_t.config) == antes)

    # A seção das STRs e a regeneração sem ação no quadro: a STR editada à mão é relatada
    # sem reprovar e o `--gravar` a corrige, sem tocar no quadro.
    from .. import geracao as GE                                    # noqa: PLC0415
    from ..coerencia import conferir                                # noqa: PLC0415
    from . import resultado                                        # noqa: PLC0415
    listar = types.SimpleNamespace(gravar=False, listar=False)
    fid1, fidn = d["facetas"][0]["id"], d["facetas"][-1]["id"]
    inventado = "termo inventado na STR do autoteste"
    limpo = texto_completo(ctx)
    editado = DP.copia(limpo)
    s1 = DP.string(editado, fid1)
    s1["string"] = s1["string"].replace('("', f'("{inventado}" OR "', 1)
    if editado == limpo:
        g.falha("mutação não aplicada: STR com termo editado à mão")
    else:
        with em_verboso(True):
            cod_limpo, out_limpo = _quieto(
                lambda: V.cmd_validar(DP.com_dados(ctx, limpo), listar))
            cod_e, out_e = _quieto(
                lambda: V.cmd_validar(DP.com_dados(ctx, editado), listar))
        g.testa("seção das STRs sem diferença: diz que as STRs do protocolo são as geradas "
                "do quadro",
                "nenhuma diferença" in out_limpo, out_limpo[-200:])
        g.testa("seção das STRs: a STR editada à mão é relatada, com `expressoes gerar` para o "
                "detalhe, sem mudar o código de saída",
                inventado in out_e and "expressoes gerar" in out_e and cod_e == cod_limpo,
                f"{cod_e.name} {out_e[-300:]}")
        original_secao = V.secao_strs
        V.secao_strs = lambda *a, **k: None
        try:
            _, out_sem = _quieto(lambda: V.cmd_validar(DP.com_dados(ctx, editado), listar))
        finally:
            V.secao_strs = original_secao
        g.testa("seção das STRs desligada: a diferença não apareceria na listagem (o caso "
                "falharia)", inventado not in out_sem, out_sem[-200:])
        with tempfile.TemporaryDirectory() as tmp:
            ctx_n, caminho_n = _ctx_temp(ctx, tmp, ctx.texto_validacao,
                                         texto_protocolo=editado)
            antes_p, antes_r = DP.bytes_em_disco(ctx_n.config), bytes_de(caminho_n)
            _, out_n = _quieto(lambda: V.cmd_validar(ctx_n, listar))
            g.testa("seção das STRs sem `--gravar`: relata a diferença e não altera o "
                    "protocolo nem o registro",
                    inventado in out_n and DP.bytes_em_disco(ctx_n.config) == antes_p
                    and bytes_de(caminho_n) == antes_r, out_n[-200:])

        with tempfile.TemporaryDirectory() as tmp:
            ctx_t, _ = _ctx_temp(ctx, tmp, ctx.texto_validacao, texto_protocolo=editado)
            d_antes = DP.com_dados(ctx, editado).protocolo()
            cod, out = _quieto(lambda: V.cmd_validar(ctx_t.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
            depois = DP.em_disco(ctx_t.config)
            d_depois = DP.com_dados(ctx, depois).protocolo()
            g.testa("`--gravar` sem ação no quadro regenera a STR divergente, relata a "
                    "contagem e deixa o quadro idêntico",
                    depois == limpo and cod == Saida.OK and "regravada(s)" in out
                    and [x["linhas"] for x in d_antes["tabelas"]]
                    == [x["linhas"] for x in d_depois["tabelas"]], out[-300:])
            cod_c, msgs = resultado(lambda: conferir(
                DP.com_dados(ctx_t, depois).com_validacao(ctx.texto_validacao)))
            g.testa("`documentos validar` deixa de reprovar a STR regenerada",
                    not any("difere da STR gerada" in m for m in msgs),
                    f"{cod_c.name} {msgs[:1]}")
        with tempfile.TemporaryDirectory() as tmp:
            ctx_r, _ = _ctx_temp(ctx, tmp, ctx.texto_validacao, texto_protocolo=editado)
            original_dif = GE.diferencas
            GE.diferencas = lambda dd, excecoes=None: {}
            try:
                _quieto(lambda: V.cmd_validar(ctx_r.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
            finally:
                GE.diferencas = original_dif
            g.testa("regeneração desligada: a STR editada permaneceria (o caso falharia)",
                    DP.em_disco(ctx_r.config) == editado)

    # Atribuição única violada: a regeneração das STRs é recusada e o protocolo não muda.
    idioma0 = d["idiomas"][0]
    termo_f1 = next(x for x in d["tabelas"] if x["id"] == fid1)["linhas"][idioma0][livre][0]
    dup = DP.edita_celula(limpo, fidn, livre, idioma0, lambda c: c + [termo_f1])
    if fid1 == fidn or dup == limpo:
        g.falha("mutação não aplicada: termo em duas facetas do quadro")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            ctx_a, _ = _ctx_temp(ctx, tmp, ctx.texto_validacao, texto_protocolo=dup)
            cod, out = _quieto(lambda: V.cmd_validar(ctx_a.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
            g.testa("atribuição única violada: a gravação é recusada, a saída nomeia o termo e "
                    "as duas facetas, o protocolo não muda e o código é REPROVADO",
                    cod == Saida.REPROVADO and DP.em_disco(ctx_a.config) == dup
                    and repr(termo_f1) in out and fid1 in out and fidn in out
                    and "atribuição única" in out, f"{cod.name} {out[-300:]}")
        with tempfile.TemporaryDirectory() as tmp:
            ctx_a, _ = _ctx_temp(ctx, tmp, ctx.texto_validacao, texto_protocolo=dup)
            original_at = GE.problemas_atribuicao
            GE.problemas_atribuicao = lambda dd: []
            try:
                _quieto(lambda: V.cmd_validar(ctx_a.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
            finally:
                GE.problemas_atribuicao = original_at
            g.testa("sem a trava da atribuição única, o protocolo seria gravado (o caso "
                    "falharia)", DP.em_disco(ctx_a.config) != dup)

    # Protocolo mudado durante a execução, com a STR divergente e sem ação no quadro.
    if editado != limpo:
        with tempfile.TemporaryDirectory() as tmp:
            ctx_m, _ = _ctx_temp(ctx, tmp, ctx.texto_validacao, texto_protocolo=editado)
            proto = DP.caminhos(ctx_m.config)["expressoes"]
            alterado = (ctx_m.arquivos_do_protocolo["expressoes"]
                        + "\n# linha acrescentada durante a execução\n")
            proto.write_text(alterado, encoding="utf-8")
            cod, out = _quieto(lambda: V.cmd_validar(ctx_m.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
            g.testa("STR divergente com o protocolo mudado durante a execução: nada é gravado, "
                    "a saída pede nova execução e o código é REPROVADO",
                    proto.read_text(encoding="utf-8") == alterado
                    and "mudou durante a execução" in out and cod == Saida.REPROVADO,
                    out[-300:])
        with tempfile.TemporaryDirectory() as tmp:
            ctx_m, _ = _ctx_temp(ctx, tmp, ctx.texto_validacao, texto_protocolo=editado)
            proto = DP.caminhos(ctx_m.config)["expressoes"]
            proto.write_text(alterado, encoding="utf-8")
            from ..contexto import Contexto                             # noqa: PLC0415
            original_confere = Contexto._mesmo_texto
            Contexto._mesmo_texto = staticmethod(lambda lido, corrente: True)
            try:
                _quieto(lambda: V.cmd_validar(ctx_m.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
            finally:
                Contexto._mesmo_texto = staticmethod(original_confere)
            g.testa("sem a conferência do protocolo alterado, a STR seria gravada (o caso "
                    "falharia)",
                    DP.em_disco(ctx_m.config)["expressoes"] == limpo["expressoes"])

    # Substituição pelo termo que já consta do mesmo QT: nem aplicada nem proposta (duplicaria
    # o termo; o sinônimo convive com o descritor dele).
    tabs = com(termo_adotado=existente)
    plano = Q.planeja(d, tabs)
    g.testa("substituição pelo termo que já consta do mesmo QT: nem aplicada nem proposta a "
            "decidir à mão, e o termo fica",
            not any(x.startswith(f"substituir {termo!r}") for x in plano.aplicaveis)
            and not any(x.startswith(f"substituir {termo!r}") for x in plano.a_decidir)
            and termo in plano.linhas[f["id"]][idioma][livre], f"{plano.a_decidir}")
    original = Q.ja_no_mesmo_ct
    Q.ja_no_mesmo_ct = lambda ja, f_: False
    try:
        plano_sem = Q.planeja(d, tabs)
    finally:
        Q.ja_no_mesmo_ct = original
    g.testa("sem a regra do mesmo QT, a substituição duplicada seria proposta (o caso "
            "falharia)",
            any(x.startswith(f"substituir {termo!r}") for x in plano_sem.a_decidir),
            f"{plano_sem.a_decidir}")
    tabs_r = com(termo_adotado=existente, classificacao_recomendada=R.REC_SINONIMO, aceite_ReT=True,
                 termos_localizados=[R.sugerido(existente.capitalize(), "autoteste")],
                 consultado_em=DATA, origem_da_consulta=R.ORIGEM_AUTOMATICA)
    g.testa("adoção pelo termo recomendado que já consta do mesmo QT: não proposta",
            V.no_mesmo_ct(d, next(t for t in tabs_r if R.chave_de(t)
                                  == R.chave(f["id"], idioma, termo)),
                          R.rotulo(R.sugerido(existente.capitalize(), "autoteste"))))
    # Em outro QT: a troca violaria a atribuição única, e fica a decidir à mão.
    outro = next((x for x in d["tabelas"] if x["id"] != f["id"] and x["termos"][idioma]), None)
    if outro is None:
        g.falha("mutação não aplicada: nenhum outro QT com termo no idioma")
    else:
        de_outro = outro["termos"][idioma][0]
        plano = Q.planeja(d, com(termo_adotado=de_outro))
        g.testa("substituição pelo termo que já consta de outro QT: a decidir à mão, não "
                "aplicada (a regra do mesmo QT não a cala)",
                not any(x.startswith(f"substituir {termo!r}") for x in plano.aplicaveis)
                and any(x.startswith(f"substituir {termo!r}") and "decidir à mão" in x
                        for x in plano.a_decidir), f"{plano.a_decidir}")

    # Parecer `não` em "Descritores correspondentes": a decidir à mão.
    tabs = [dict(t) for t in base]
    for t in tabs:
        if R.chave_de(t) == R.chave(f["id"], idioma, existente):
            t["aceite_ReT"] = False
    plano = Q.planeja(d, tabs)
    g.testa("termo em Descritores com `aceite_ReT = false`: a linha fica a decidir à mão, "
            "sem movimento", any(repr(existente) in x and "`aceite_ReT = false`" in x
                                  for x in plano.a_decidir)
            and existente in plano.linhas[f["id"]][idioma][desc], f"{plano.a_decidir}")

    # Substituição aplicável, com o protocolo mudado durante a execução: nada gravado nele.
    tabs = com(termo_adotado=termo + " adotado")
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, escreve(tabs))
        proto = DP.caminhos(ctx_t.config)["controle_terminologico"]
        alterado = (ctx_t.arquivos_do_protocolo["controle_terminologico"]
                    + "\n# linha acrescentada durante a execução\n")
        proto.write_text(alterado, encoding="utf-8")
        cod, out = _quieto(lambda: V.cmd_validar(ctx_t.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
        g.testa("protocolo mudado durante a execução: nada é gravado nele, e a listagem diz "
                "por quê", proto.read_text(encoding="utf-8") == alterado
                and "mudou durante a execução" in out, out[-300:])
        reg = le_dos_arquivos(caminho)
        g.testa("protocolo não gravado: a tabela não é transferida, e o termo adotado fica",
                any(R.chave_de(t) == R.chave(f["id"], idioma, termo)
                    and t.get("termo_adotado") == termo + " adotado" for t in reg))

    # Contraprova da releitura: texto escrito que não diz o que o plano diz.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = _ctx_temp(ctx, tmp, escreve(tabs))
        antes = DP.bytes_em_disco(ctx_t.config)
        original = Q.toml_com
        Q.toml_com = lambda texto, d_, linhas: texto
        try:
            cod, out = _quieto(lambda: V.cmd_validar(ctx_t.com_integracoes(tematres=Tematres(rede_falsa()[0])), gravar))
        finally:
            Q.toml_com = original
        g.testa("releitura: o quadro escrito diferente do planejado não é gravado (o caso "
                "falharia sem a releitura)",
                DP.bytes_em_disco(ctx_t.config) == antes
                and "difere do planejado" in out, out[-300:])


# ------------------------------------------------ padronização e outros idiomas
def fases(ctx, g):
    """Fase 2 sobre quadros em memória (plural entre singulares, hífen divergente, caixa,
    número indecidível) e no quadro corrente sem gravar; fase 3 sobre respostas em memória
    (candidatos com identificador, tipo e grupo; sem candidato; 429) sem gravar nada."""
    from ..dominio.termos import le_excecoes                                # noqa: PLC0415
    from ..termos import consulta as C                              # noqa: PLC0415
    from ..termos import idiomas as I                               # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    from ..termos.padronizacao import propostas                     # noqa: PLC0415

    def quadro(termos, idioma="pt"):
        linhas = {r.interno: [] for r in LINHAS_CT}
        linhas[R_LIVRE.interno] = termos
        return {"idiomas": [idioma],
                "tabelas": [{"id": ident(I_FCT, 1), "ct": ident(I_CT, 1),
                             "linhas": {idioma: linhas}, "termos": {idioma: termos}}]}

    achados = propostas(quadro(["taxonomia", "ontologias", "tesauro", "folksonomia"]), {})
    g.testa("padronização: plural entre singulares propõe o singular",
            any("número" in x and "'ontologias'" in x and "'ontologia'" in x
                for x in achados), f"{achados}")
    achados = propostas(quadro(["ontologias", "taxonomias"]), {})
    g.testa("padronização: todo termo flexionado recebe a forma base recomendada, mesmo sem "
            "maioria no singular (a regra da maioria não o apontaria)",
            all(any("número" in x and f"{p!r}: número" in x and f"recomendada {b!r}" in x
                    for x in achados)
                for p, b in (("ontologias", "ontologia"), ("taxonomias", "taxonomia"))),
            f"{achados}")
    achados = propostas(quadro(["ontologia", "taxonomia"]), {})
    g.testa("padronização: termo na forma base não é relatado por número",
            not any("número" in x for x in achados), f"{achados}")
    achados = propostas(quadro(["ensino-aprendizagem", "ensino aprendizagem", "didática"]), {})
    g.testa("padronização: hífen divergente aponta as duas formas e propõe uma",
            any("hífen" in x and "'ensino-aprendizagem'" in x and "'ensino aprendizagem'" in x
                for x in achados), f"{achados}")
    achados = propostas(quadro(["Taxonomia", "ontologia", "tesauro", "folksonomia"]), {})
    g.testa("padronização: caixa destoante propõe a minúscula",
            any("caixa" in x and "'Taxonomia'" in x and "'taxonomia'" in x
                for x in achados), f"{achados}")
    achados = propostas(quadro(["Taxonomia", "Ontologia", "UNESCO", "eLearning"]), {})
    g.testa("padronização: todo termo com inicial maiúscula recebe a caixa baixa recomendada, "
            "mesmo sem maioria em minúsculas (a regra da maioria não o apontaria); sigla e "
            "maiúscula interna ficam",
            all(any("caixa" in x and f"{t!r}:" in x and f"recomendada {b!r}" in x
                    for x in achados)
                for t, b in (("Taxonomia", "taxonomia"), ("Ontologia", "ontologia")))
            and not any("'UNESCO'" in x or "'eLearning'" in x for x in achados), f"{achados}")
    achados = propostas(quadro(["thesaurus", "corpus", "analysis", "process",
                                "teaching methods"], "en"), {})
    g.testa("padronização: singular terminado em -us/-ss/-is em inglês não recebe falsa forma "
            "base ('thesauru'), e o plural regular continua recomendado",
            not any("thesauru'" in x or "'corpu'" in x or "'analysi'" in x or "'proces'" in x
                    for x in achados)
            and any("'teaching methods': número" in x and "'teaching method'" in x
                    for x in achados),
            f"{achados}")
    achados = propostas(quadro(["ensino e aprendizagens", "ontologia", "tesauro",
                                "folksonomia"]), {})
    g.testa("padronização: número indecidível (termo com conjunção) não é relatado",
            not any("número" in x for x in achados), f"{achados}")
    achados = propostas(quadro(["Ontologias", "tesauro", "folksonomia"]), {})
    g.testa("padronização: o número se decide sobre a caixa baixa — `Ontologias` recebe a "
            "forma base `ontologia` e a caixa baixa",
            any("número" in x and "recomendada 'ontologia'" in x for x in achados)
            and any("caixa" in x and "'Ontologias'" in x for x in achados), f"{achados}")
    from ..termos import padronizacao as P_i                        # noqa: PLC0415
    dq_i = quadro(["fatores de rendimento escolar", "tesauro"])
    achados = propostas(dq_i, {})
    g.testa("padronização: plural de forma base indecidível pela regra é apontado, com os "
            "candidatos, e `termos padronizar` não o troca",
            any("indecidível" in x and "'fator de rendimento escolar'" in x
                and "'fatore de rendimento escolar'" in x for x in achados)
            and not any("fatores" in x for x in P_i.plano(dq_i, [], {}).aplicaveis),
            f"{achados}")
    original_cs = P_i.candidatos_singular
    P_i.candidatos_singular = lambda *a: set()
    try:
        sem_regra = propostas(dq_i, {})
    finally:
        P_i.candidatos_singular = original_cs
    g.testa("plural indecidível sem a regra de apontá-lo: ficaria fora da listagem (o caso "
            "falharia)", not any("indecidível" in x for x in sem_regra), f"{sem_regra}")

    d = ctx.protocolo()
    # A proposta na listagem e a trava são provadas em memória, em "aplicação e recusa da
    # padronização" e na trava da etapa 1: não dependem de o quadro corrente ter proposta.

    # Fase 3, com respostas em memória.
    caso = None
    for f in d["tabelas"]:
        for origem in d["idiomas"]:
            src = automaticos(d, f["id"], origem)
            alvos = [a for a in d["idiomas"] if a != origem and automaticos(d, f["id"], a)]
            if src and alvos and f["termos"][origem]:
                caso = (f, origem, alvos, f["termos"][origem][0], src)
                break
        if caso:
            break
    if caso is None:
        g.falha("outros idiomas: nenhuma faceta com instrumento Automático em dois idiomas")
        return
    f, origem, alvos, termo, src = caso
    alvo = alvos[0]
    dst = automaticos(d, f["id"], alvo)
    respostas = {(src[0]["endereco"], "search", termo): preferido(termo, 1),
                 (src[0]["endereco"], "fetchAlt", "1"): {"result": {"1": {"string": "Ponte UP"}}},
                 (src[0]["endereco"], "fetchRelated", "1"):
                     {"result": {"1": {"string": "Ponte TR"}}}}
    for i in dst:
        respostas[(i["endereco"], "search", termo)] = preferido(termo, 10)
        respostas[(i["endereco"], "search", "Ponte UP")] = nao_preferido("Ponte UP",
                                                                         "Candidato", 11)
        respostas[(i["endereco"], "search", "Ponte TR")] = preferido("Ponte TR", 12)
    chamar, feitas = rede_falsa(respostas)
    linhas = []
    I.propostas(d, [(f["id"], origem, termo)], TM.Rede(chamar, pausa=0), linhas.append)
    texto = "\n".join(linhas)
    g.testa("outros idiomas: candidatos com identificador, instrumento, tipo e grupo "
            "sugerido",
            f"{alvo}: [{dst[0]['sigla']}]" in texto and "[10]" in texto
            and "grupo sugerido: Descritores correspondentes" in texto
            and "tipo: USE/UP" in texto and "tipo: TR" in texto
            and "grupo sugerido: Termos sinônimos ou relacionados" in texto, texto[:600])
    chamar, _ = rede_falsa()
    linhas = []
    I.propostas(d, [(f["id"], origem, termo)], TM.Rede(chamar, pausa=0), linhas.append)
    texto = "\n".join(linhas)
    g.testa("outros idiomas: sem candidato, diz que a ausência é da consulta e não sugere "
            "termo livre",
            "nenhum candidato" in texto and "não do conceito" in texto
            and "grupo sugerido" not in texto, texto[:300])
    chamar, feitas = rede_falsa(falhas={(src[0]["endereco"], "search", termo):
                                        "limite excedido (HTTP 429)"})
    try:
        I.propostas(d, [(f["id"], origem, termo)], TM.Rede(chamar, pausa=0), lambda x: None)
        parou = False
    except FonteExterna:
        parou = True
    g.testa("outros idiomas: 429 para sem nova requisição",
            parou and feitas[-1][1] == "search" and len(feitas) == 2, f"{feitas}")

    # Pelo comando: o registro e o protocolo ficam sem os candidatos.
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    for t in filter(_consultavel, base):
        t.setdefault("consultado_em", DATA)
        t.setdefault("origem_da_consulta", R.ORIGEM_AUTOMATICA)
    alvo_t = next(t for t in base if R.chave_de(t) == R.chave(f["id"], origem, termo))
    for c in R.CAMPOS_SCRIPT:
        alvo_t.pop(c, None)
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, escreve(base))
        chamar, _ = rede_falsa(respostas)
        cod, out = _quieto(lambda: V.cmd_buscar(
            ctx_t.com_integracoes(tematres=Tematres(chamar)), types.SimpleNamespace(gravar=True, listar=False)))
        gravado_t = textos_de(caminho)
        gravado = "".join(x or "" for x in gravado_t)
        g.testa("outros idiomas pelo `--gravar`: candidatos impressos, e o registro não "
                "ganha tabela nem campo para eles",
                "Candidato" in out and "Candidato" not in gravado and "Ponte" not in gravado
                and R.diferenca(d, R.le(gravado_t, "registro")) == ([], [])
                and "Candidato" not in DP.texto_em_disco(ctx_t.config),
                out[-400:])


# ------------------------------------------------- aplicação da padronização ao quadro
def padronizacao_aplicada(ctx, g):
    """`termos padronizar` sobre cópias temporárias: sem `--gravar`, nada muda; com ele, a
    caixa e a forma base são aplicadas sem rede, a troca só de caixa conserva a tabela, a de
    número põe a forma base aguardando consulta, e ficam sem troca o termo com recusa e a
    forma já no QT (a listagem diz que fica a decidir à mão). Cada regra tem um caso que
    falha quando ela é desligada. Também o plural com exceção declarada, apontado porque o
    controle não usa o arquivo de flexões."""
    from ..dominio.termos import EXC_NAO_CONTAVEL, formas, le_excecoes     # noqa: PLC0415
    from ..geracao import diferencas, regrava_toml                  # noqa: PLC0415
    from .. import arquivos as A                                    # noqa: PLC0415
    from ..dominio.controle_terminologico import lingua_nativa  # noqa: PLC0415
    from ..termos import padronizacao as P                          # noqa: PLC0415
    from ..termos import quadro as Q                                # noqa: PLC0415
    from ..integracoes import tematres as T                              # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415

    # O controle terminológico não usa o arquivo de flexões (decisão de 2026-12-07): o plural
    # com exceção declarada é apontado.
    linhas = {r.interno: [] for r in LINHAS_CT}
    linhas[R_LIVRE.interno] = ["teaching methods", "didactics"]
    dq = {"idiomas": ["en"],
          "tabelas": [{"id": ident(I_FCT, 1), "ct": ident(I_CT, 1),
                       "linhas": {"en": linhas},
                       "termos": {"en": linhas[R_LIVRE.interno]}}]}
    exc = {("teaching methods", "en"): {"tipo": TE.EXC_IRREGULAR,
                                        "formas": ["teaching methodss"]}}
    try:
        do_projeto = le_excecoes(ctx)
    except Exception:                                               # noqa: BLE001
        do_projeto = {}
    g.testa("o controle terminológico não usa o arquivo de flexões: nenhuma exceção chega à "
            "padronização, embora o arquivo declare exceções",
            V._excecoes(ctx) == {} and bool(do_projeto), f"{len(do_projeto)}")
    achados = P.propostas(dq, V._excecoes(ctx))
    com_arquivo = P.propostas(dq, exc)
    g.testa("plural com exceção declarada é apontado: `teaching methods` recebe a forma base "
            "`teaching method`; com o arquivo de flexões, a exceção o esconderia (o caso "
            "falharia)",
            any("recomendada 'teaching method'" in x for x in achados)
            and not any("recomendada 'teaching method'" in x for x in com_arquivo),
            f"{achados} / {com_arquivo}")

    # O termo com hífen é um termo único (decisão de 2026-12-07): nem repete a grafia com
    # espaço nem as palavras que o compõem; `termos padronizar` não retira nenhum deles, e a
    # diferença de hífen fica no Bloco 1 como proposta.
    from ..markdown import normaliza as normaliza_geral             # noqa: PLC0415

    def quadro_h(termos):
        lh = {r.interno: [] for r in LINHAS_CT}
        lh[R_LIVRE.interno] = termos
        return {"idiomas": ["pt"],
                "tabelas": [{"id": ident(I_FCT, 1), "ct": ident(I_CT, 1),
                             "linhas": {"pt": lh}, "termos": {"pt": termos}}]}

    def avalia_h():
        dh = quadro_h(["ensino-aprendizagem", "ensino aprendizagem", "didática"])
        dp_ = quadro_h(["ensino-aprendizagem", "ensino", "aprendizagem"])
        ph, pp = P.plano(dh, [], {}), P.plano(dp_, [], {})
        return (not CN.problemas_repeticao(dh) and not ph.aplicaveis
                and not CN.problemas_repeticao(dp_) and not pp.aplicaveis
                and not P.propostas(dp_, {})
                and any("hífen" in x for x in P.propostas(dh, {})))
    g.testa("termo com hífen é termo único: `ensino-aprendizagem` não repete `ensino "
            "aprendizagem` nem `ensino` e `aprendizagem`; nada é retirado, e o hífen fica como "
            "proposta no Bloco 1", avalia_h())
    original_nt = CN.normaliza_termo
    CN.normaliza_termo = normaliza_geral
    try:
        sem_regra = avalia_h()
    finally:
        CN.normaliza_termo = original_nt
    g.testa("hífen tratado como espaço: a grafia com espaço seria repetição e retirada (o caso "
            "falharia)", not sem_regra)

    # Quadro mutado: caixa (Tc), número (pl → tn), recusa (Tr) e forma já no QT (px ao lado
    # de tx).
    texto_c = texto_completo(ctx)
    dc = DP.com_dados(ctx, texto_c).protocolo()
    nativa = lingua_nativa(dc["idiomas"])
    livre, rel = R_LIVRE.interno, R_RELACIONADOS.interno
    excecoes = V._excecoes(ctx)          # o mesmo que o comando usa
    todos = {normaliza(t) for f in dc["tabelas"] for i in dc["idiomas"]
             for c in LINHAS_CT for t in f["linhas"][i][c.interno]}

    def plural_de(t):
        try:
            p = next((x for x, _ in formas(t, nativa, excecoes) if x != t), None)
        except Exception:                                           # noqa: BLE001
            return None
        return p if p and normaliza(p) not in todos and \
            P.singular(p, nativa, excecoes) == t else None

    cands = [(f, t) for f in dc["tabelas"] for t in f["linhas"][nativa][livre]
             if t[:1].islower() and t[:1].upper() != t[:1] and t == t.lower()
             and not P.candidatos_singular(t, nativa, excecoes)]   # sem proposta própria
    com_plural = [(f, t, p) for f, t in cands if (p := plural_de(t))]
    if len(com_plural) < 2 or len(cands) < 4:
        g.falha("mutação não aplicada: termos nativos em minúscula, com plural regular, "
                "insuficientes")
        return
    (fn, tn, pl), (fx, tx, px) = com_plural[0], com_plural[1]
    resto = [(f, t) for f, t in cands if t not in (tn, tx)]
    (fc, tc), (fr, tr) = resto[0], resto[1]
    Tc, Tr = tc[0].upper() + tc[1:], tr[0].upper() + tr[1:]
    texto = texto_c
    for f, velho, novo in ((fc, tc, Tc), (fr, tr, Tr), (fn, tn, pl)):
        d_ = DP.com_dados(ctx, texto).protocolo()
        atual = next(x for x in d_["tabelas"] if x["id"] == f["id"])
        texto = marca_celula(texto, d_, f["id"], livre, nativa, [
            novo if x == velho else x for x in atual["linhas"][nativa][livre]])
    d_ = DP.com_dados(ctx, texto).protocolo()
    atual = next(x for x in d_["tabelas"] if x["id"] == fx["id"])
    texto = marca_celula(texto, d_, fx["id"], rel, nativa, atual["linhas"][nativa][rel] + [px])
    cx_texto = DP.com_dados(ctx, texto)
    # Os termos `pl`, no quadro no lugar do singular, e `px`, ao lado dele, já estão no plural,
    # e a regra não decide o -s final: a STR só se gera com a contagem declarada, como o
    # pesquisador faria. `px` também a exige: se `tx` é declarado não contável, `px` não é
    # reconhecido como forma de número dele.
    com_contagem = le_excecoes(cx_texto)
    for p in (pl, px):
        com_contagem[(p, nativa)] = {"tipo": EXC_NAO_CONTAVEL,
                                     "origem": "autoteste: o termo do quadro já está no plural"}
    texto["expressoes"] = tomllib.loads(regrava_toml(
        A.documento(texto["expressoes"]), cx_texto.protocolo(), com_contagem))
    dm = DP.com_dados(ctx, texto).protocolo()
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    for t in base:                     # a consulta de `tn` passa a ser a do plural `pl`
        if R.chave_de(t) == R.chave(fn["id"], nativa, tn):
            t["termo_informado"] = pl
            t["contagem"], t["origem"] = EXC_NAO_CONTAVEL, "autoteste: já no plural"
    tabelas = R.sincroniza(dm, base, excecoes=excecoes)
    for t in tabelas:
        if R.chave_de(t) == R.chave(fr["id"], nativa, Tr):
            t["recusa_padronizacao"] = "nome próprio (autoteste)"
        if R.chave_de(t) == R.chave(fx["id"], nativa, px):
            t["contagem"], t["origem"] = EXC_NAO_CONTAVEL, "autoteste: já no plural"
    registro = escreve(tabelas)

    def roda(gravar):
        with tempfile.TemporaryDirectory() as tmp:
            ctx_t, caminho = _ctx_temp(ctx, tmp, registro, texto)
            antes = (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config))
            feitas = []
            original = T.chamada
            T.chamada = lambda *a, **k: feitas.append(a)
            try:
                cod, out = _quieto(lambda: V.cmd_padronizar(
                    ctx_t, types.SimpleNamespace(gravar=gravar)))
            finally:
                T.chamada = original
            depois = (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config))
            return (cod, out, feitas, antes == depois,
                    le_dos_arquivos(caminho),
                    DP.com_dados(ctx_t, DP.em_disco(ctx_t.config)).protocolo())

    cod, out, feitas, iguais, _, _ = roda(False)
    g.testa("`termos padronizar` sem `--gravar`: lista as trocas, nenhum arquivo alterado e "
            "nenhuma requisição",
            iguais and not feitas and f"trocar {Tc!r} por {tc!r}" in out
            and f"trocar {pl!r} por {tn!r}" in out and f"trocar {Tr!r}" not in out,
            out[:400])
    g.testa("listagem: a proposta de caixa no Bloco 1 indica `termos padronizar --gravar`, e "
            "a recusa entra na contagem do resumo",
            "Bloco 1" in out and f"{Tc!r}" in out and CMD_PAD in out
            and "proposta(s) de padronização recusada(s)" in out
            and f"    {Tr!r} ({nativa})" not in out, out[:400])
    cod, out, feitas, iguais, gravadas, d2 = roda(True)
    # As contagens que valem para a STR regenerada são as do registro gravado: a tabela da
    # forma base nasce sem a contagem que o termo no plural trazia.
    exc_gravadas = le_excecoes(ctx.com_validacao(escreve(gravadas, ctx.texto_validacao)))
    f2 = {f["id"]: f for f in d2["tabelas"]}
    cel = lambda fid, c: f2[fid]["linhas"][nativa][c]               # noqa: E731
    por = R.por_chave(gravadas)
    g.testa("`termos padronizar --gravar`: nenhuma requisição, a caixa e a forma base "
            "aplicadas ao quadro, e as STRs regeneradas",
            not feitas and tc in cel(fc["id"], livre) and Tc not in cel(fc["id"], livre)
            and tn in cel(fn["id"], livre) and pl not in cel(fn["id"], livre)
            and not diferencas(d2, exc_gravadas), f"{len(feitas)} {cod.name}")

    def caixa_conserva(por_):
        t = por_.get(R.chave(fc["id"], nativa, tc), {})
        return R.consultado(t) and R.aceite(t) is True

    def numero_aguarda(por_):
        t = por_.get(R.chave(fn["id"], nativa, tn))
        return t is not None and not R.consultado(t) \
            and R.chave(fn["id"], nativa, pl) not in por_

    g.testa("troca só de caixa: a tabela do termo conserva consulta e aceite",
            caixa_conserva(por), f"{por.get(R.chave(fc['id'], nativa, tc))}")
    g.testa("troca de número: a forma base entra aguardando consulta, e a tabela do plural "
            "sai", numero_aguarda(por), f"{por.get(R.chave(fn['id'], nativa, tn))}")
    injetado = dict(por)
    injetado[R.chave(fc["id"], nativa, tc)] = {"faceta": fc["id"], "idioma": nativa,
                                               "termo_informado": tc}
    injetado[R.chave(fn["id"], nativa, tn)] = {**por[R.chave(fn["id"], nativa, tn)],
                                               "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA}
    g.testa("tabela perdida na caixa ou transferida no número seriam detectadas (o caso "
            "falharia)", not caixa_conserva(injetado) and not numero_aguarda(injetado))
    g.testa("recusa: o termo recusado fica sem troca, e a tabela conserva "
            "`recusa_padronizacao`",
            Tr in cel(fr["id"], livre)
            and por.get(R.chave(fr["id"], nativa, Tr), {}).get("recusa_padronizacao"),
            f"{cel(fr['id'], livre)}")
    g.testa("forma já no QT: a troca não é aplicada, e a listagem diz que fica a decidir à mão",
            px in cel(fx["id"], rel) and tx in cel(fx["id"], livre)
            and any(repr(px) in x and "decidir à mão" in x for x in out.split("\n")),
            out[-400:])
    g.testa("`termos padronizar --gravar` não adota termo nem grava aceite",
            not any(t.get("termo_adotado") for t in gravadas)
            and all(R.aceite(t) == R.aceite(R.por_chave(tabelas).get(R.chave_de(t), {}))
                    for t in gravadas if R.chave_de(t) in R.por_chave(tabelas)))

    aguardando_r = [{"faceta": fr["id"], "idioma": nativa, "termo_informado": Tr,
                     "recusa_padronizacao": "nome próprio (autoteste)"}]

    def preserva():
        regravada = R.le(escreve(R.sincroniza(dm, aguardando_r, excecoes=excecoes)),
                         "registro")
        return R.por_chave(regravada).get(R.chave(fr["id"], nativa, Tr), {}).get(
            "recusa_padronizacao") == "nome próprio (autoteste)"
    original_ret = R.CAMPOS_RET
    R.CAMPOS_RET = tuple(c for c in original_ret if c != "recusa_padronizacao")
    try:
        sem_regra = preserva()
    finally:
        R.CAMPOS_RET = original_ret
    g.testa("recusa sobrevive à regravação do registro, inclusive na tabela aguardando "
            "consulta; sem a regra, sairia (o caso falharia)", preserva() and not sem_regra)
    from . import resultado                                         # noqa: PLC0415
    escrito_r = escreve(aguardando_r)
    cod_r, msgs_r = resultado(lambda: R.le(R.Textos(escrito_r.termos.replace(
        '"nome próprio (autoteste)"', "true")), "registro"))
    g.testa("recusa não textual reprova a leitura do arquivo de termos (PROTOCOLO_ILEGIVEL), "
            "nomeando o campo",
            cod_r == Saida.PROTOCOLO_ILEGIVEL and "recusa_padronizacao" in msgs_r[0],
            f"{cod_r.name} {msgs_r[:1]}")

    original_rec = P.recusas
    P.recusas = lambda t: set()
    try:
        sem_recusa = P.plano(dm, tabelas, excecoes)
    finally:
        P.recusas = original_rec
    g.testa("recusa ignorada: a troca do termo recusado seria aplicada (o caso falharia)",
            any(f"trocar {Tr!r}" in x for x in sem_recusa.aplicaveis))
    original_pres, original_dup = P._presente, Q.duplicata
    P._presente, Q.duplicata = (lambda *a: False), (lambda *a: False)
    try:
        sem_ct = P.plano(dm, tabelas, excecoes)
    finally:
        P._presente, Q.duplicata = original_pres, original_dup
    g.testa("forma já no QT desligada: a troca de `px` seria aplicada (o caso falharia)",
            any(f"trocar {px!r}" in x for x in sem_ct.aplicaveis))
    original_chamada, original_plano = T.chamada, P.plano
    T.chamada = lambda *a, **k: (_ for _ in ()).throw(AssertionError("requisição"))
    P.plano = lambda *a, **k: T.chamada("u", "search", "x")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            ctx_t, _ = _ctx_temp(ctx, tmp, registro, texto)
            _quieto(lambda: V.cmd_padronizar(ctx_t, types.SimpleNamespace(gravar=True)))
        pegou = False
    except AssertionError:
        pegou = True
    finally:
        T.chamada, P.plano = original_chamada, original_plano
    g.testa("padronização com rede: uma requisição seria detectada (o caso falharia)", pegou)


CMD_PAD = "termos padronizar --gravar"


# ------------------------------------------------------------ termos excluídos
def excluidos(ctx, g):
    """Termos excluídos no arquivo de termos, na sincronização e na listagem: campo fora do
    esquema reprova nomeando tabela e campo; a contagem irregular é lida por `le_excecoes`;
    `termos validar --gravar` cria a tabela sem consulta e `protocolo validar --termos`
    reprova antes, nomeando a tabela que falta; a listagem mostra o excluído à parte, sem
    requisição; caixa alta reprova na leitura, e padronização, consistência e planejamento
    não o veem."""
    from ..dominio.controle_terminologico import R_LIVRE                # noqa: PLC0415
    from ..dominio.termos import (FACETA_EXCLUIDOS, ORIGEM_TERMO,   # noqa: PLC0415
                                  le_excecoes, formas)
    from ..termos import consistencia as CN                             # noqa: PLC0415
    from ..termos import decisao as DE                                   # noqa: PLC0415
    from ..termos import padronizacao as P                             # noqa: PLC0415
    from ..termos import quadro as Q                                   # noqa: PLC0415
    from ..termos import registro as R                                 # noqa: PLC0415
    from ..termos import validacao as V                                # noqa: PLC0415
    from ..integracoes import tematres as T                          # noqa: PLC0415
    from ..coerencia import cmd_validar_protocolo                      # noqa: PLC0415
    from ..erros import ProtocoloInvalido                              # noqa: PLC0415
    from . import resultado, escreve                                   # noqa: PLC0415

    d = ctx.protocolo()
    idiomas = list(d["idiomas"])
    from ..markdown import normaliza_termo                             # noqa: PLC0415
    usados = {normaliza_termo(t) for f in d["tabelas"] for i in idiomas
              for t in f["termos"][i]}

    def livre(base, idioma=None):
        x, n = base, 1
        while normaliza_termo(x) in usados:
            n += 1
            x = f"{base} {n}"
        return x
    livre_pt = livre("termo excluido de ensaio")
    livre_en = livre("termo excluded de ensaio")
    livre_es = livre("termino excluido de ensayo")

    # --- 1.2: campos admitidos, campos proibidos e contagem irregular
    base_ex = ('[[termos]]\nfaceta = "excluidos"\nidioma = "en"\ntermo = "child"\n')
    proibidos = (("termo_recomendado", '"child"'),
                 ("consultado_em", '"2026-01-01T00:00:00-03:00"'),
                 ("origem_da_consulta", '"automatica"'),
                 ("termos_localizados", '["child"]'),
                 ("classificacao_recomendada", '"descritor"'),
                 ("recusa_padronizacao", '"em analise"'),
                 ("termo_adotado", '"child"'),
                 ("aceite_ReT", "true"),
                 ("equivale", '["child (pt)"]'),
                 ("reducao", f'{{ "{ident(I_FCT, 1)}" = "motivo" }}'),
                 ("subconjuntos", f'{{ "{ident(I_FCT, 1)}" = ["S1"] }}'))
    faltam = []
    for campo, valor in proibidos:
        try:
            R.le(R.Textos(base_ex + f"{campo} = {valor}\n"), "teste")
            faltam.append(f"{campo}: aceito")
        except ProtocoloInvalido as e:
            texto_erro = str(e)
            if not all(x in texto_erro for x in ("termos[1]", "'child'", "excluidos", campo)):
                faltam.append(f"{campo}: mensagem sem tabela/campo ({texto_erro[:80]})")
    g.testa("tabela de termo excluído reprova campo de consulta/decisão nomeando tabela e "
            "campo",
            not faltam, repr(faltam))
    from ..dominio import termos as DT                               # noqa: PLC0415
    original_campos = DT.CAMPOS_EXCLUIDOS
    DT.CAMPOS_EXCLUIDOS = original_campos + ("termo_recomendado",)
    try:
        lido_sem = R.le(R.Textos(base_ex + 'termo_recomendado = "child"\n'), "teste")
        erro_sem = None
    except ProtocoloInvalido as e:
        lido_sem, erro_sem = None, str(e)
    finally:
        DT.CAMPOS_EXCLUIDOS = original_campos
    g.testa("com a lista de campos admitidos ampliada, o campo proibido deixa de reprovar "
            "(o caso falharia)",
            erro_sem is None and len(lido_sem) == 1
            and lido_sem[0].get("termo_recomendado") == "child",
            erro_sem or repr(lido_sem))

    texto_child = base_ex + ('contagem = "irregular"\nformas = ["children"]\n'
                             'origem = "autoteste"\nnota_escopo = "fora da busca"\n')
    try:
        exc = le_excecoes(ctx.com_termos(texto_child))
        erro_leitura = None
    except ProtocoloInvalido as e:
        exc, erro_leitura = None, str(e)
    g.testa("tabela de termo excluído lê a contagem irregular e a flexão produz `children`",
            erro_leitura is None and formas("child", "en", exc) == [("children", ORIGEM_TERMO)],
            f"{erro_leitura or formas('child', 'en', exc)}")

    # --- 1.1/1.2: sincronização com [excluidos] e criação da tabela
    D = texto_completo(ctx)
    D["controle_terminologico"]["excluidos"] = {"en": ["child rearing"]}
    ctx_ex = DP.com_dados(ctx, D)
    cod_p, out_p = _quieto(lambda: cmd_validar_protocolo(
        ctx_ex, types.SimpleNamespace(termos_atributo=True)))
    g.testa("`protocolo validar --termos` reprova antes da gravação, nomeando a tabela do "
            "excluído que falta",
            cod_p == Saida.REPROVADO and "child rearing" in out_p and "excluidos" in out_p
            and "ausente do arquivo de" in out_p, out_p[-300:])

    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminhos = _ctx_temp(ctx_ex, tmp, ctx_ex.texto_validacao, D)
        original_chamada = T.chamada

        def proibida(*a, **k):
            raise AssertionError("requisição")
        T.chamada = proibida
        try:
            cod_g, out_g = _quieto(lambda: V.cmd_validar(
                ctx_t, types.SimpleNamespace(gravar=True, listar=False)))
            pediu = False
        except AssertionError:
            pediu = True
        finally:
            T.chamada = original_chamada
        gravado = le_dos_arquivos(caminhos)
        t_ex = [t for t in gravado if t["faceta"] == FACETA_EXCLUIDOS]
        g.testa("`termos validar --gravar` cria a tabela do excluído sem campo de consulta e "
                "sem requisição",
                not pediu and cod_g == Saida.OK and len(t_ex) == 1
                and t_ex[0] == {"faceta": "excluidos", "idioma": "en",
                                "termo_informado": "child rearing"}
                and "tabela acrescentada — 'child rearing' (excluidos, en)" in out_g,
                f"{cod_g.name} pediu={pediu} {t_ex} {out_g[:200]}")
        ctx_depois = ctx_t.com_validacao(textos_de(caminhos))
        cod_d, out_d = _quieto(lambda: cmd_validar_protocolo(
            ctx_depois, types.SimpleNamespace(termos_atributo=True)))
        g.testa("depois de `termos validar --gravar`, `protocolo validar --termos` aprova a "
                "tabela do excluído",
                cod_d == Saida.OK and "child rearing" not in out_d, f"{cod_d.name} {out_d[:200]}")

        # Sincronização preserva os campos admitidos e retira a tabela sem termo no quadro.
        D_child = texto_completo(ctx)
        D_child["controle_terminologico"]["excluidos"] = {"en": ["child"]}
        d_child = DP.com_dados(ctx, D_child).protocolo()
        lidas_child = R.le(R.Textos(texto_child), "teste")
        tabs_child = R.sincroniza(d_child, lidas_child)
        tab_child = [t for t in tabs_child if t["faceta"] == FACETA_EXCLUIDOS]
        g.testa("`sincroniza` preserva contagem, formas, origem e nota_escopo do excluído, "
                "sem campo de consulta",
                len(tab_child) == 1
                and all(tab_child[0].get(c) == valor for c, valor in
                        (("contagem", "irregular"), ("formas", ["children"]),
                         ("origem", "autoteste"), ("nota_escopo", "fora da busca")))
                and not any(c in tab_child[0] for c in
                            R.CAMPOS_SCRIPT + ("aceite_ReT", "termo_adotado",
                                               "termo_recomendado", "classificacao_recomendada",
                                               "recusa_padronizacao")),
                repr(tab_child))
        religado = R.le(R.escreve(tabs_child), "teste")
        t_relido = [t for t in religado if t["faceta"] == FACETA_EXCLUIDOS]
        g.testa("a tabela do excluído regravada relê com os mesmos campos admitidos",
                len(t_relido) == 1 and t_relido[0].get("contagem") == "irregular"
                and t_relido[0].get("formas") == ["children"]
                and t_relido[0].get("origem") == "autoteste"
                and t_relido[0].get("nota_escopo") == "fora da busca",
                repr(t_relido))
        tabs_sem = R.sincroniza(ctx.protocolo(), lidas_child)
        # O protocolo corrente pode ter os seus próprios excluídos: o caso confere a tabela
        # de "child", que saiu de `[excluidos]`, e não a ausência de qualquer excluído.
        def de_child(tabs):
            return any(t["faceta"] == FACETA_EXCLUIDOS and t["termo_informado"] == "child"
                       for t in tabs)
        g.testa("`sincroniza` retira a tabela do excluído que saiu de `[excluidos]`",
                de_child(lidas_child) and not de_child(tabs_sem))
        escrito_sem = R.escreve(tabs_sem, R.Textos(texto_child))
        relido_sem = R.le(escrito_sem, "teste")
        g.testa("`escreve` retira do texto a tabela do excluído que saiu do quadro",
                not de_child(relido_sem)
                and 'termo = "child"' not in (escrito_sem.termos or ""))

    # --- 1.3: listagem, sem requisição, e funções que ignorem o excluído
    D2 = texto_completo(ctx)
    D2["controle_terminologico"]["excluidos"] = {"es": [livre_es]}
    ctx_es = DP.com_dados(ctx, D2)
    d_es = ctx_es.protocolo()
    reg_es = escreve(R.sincroniza(d_es, R.le(ctx_es.texto_validacao,
                                             ctx_es.caminhos_termos)),
                     ctx_es.texto_validacao)
    ctx_sync = ctx_es.com_validacao(reg_es)
    original_chamada = T.chamada
    T.chamada = lambda *a, **k: (_ for _ in ()).throw(AssertionError("requisição"))
    try:
        cod_l, out_l = _quieto(lambda: V.cmd_validar(
            ctx_sync, types.SimpleNamespace(gravar=False, listar=False)))
        pediu_l = False
    except AssertionError:
        pediu_l = True
    finally:
        T.chamada = original_chamada
    pos_sec = out_l.find("TERMOS EXCLUÍDOS")
    pos_termo = out_l.find(livre_es)
    g.testa("`termos validar` não faz requisição para o excluído e o mostra só na seção de "
            "excluídos, por idioma",
            not pediu_l and cod_l == Saida.OK and pos_sec >= 0
            and pos_termo > pos_sec and out_l.count(livre_es) == 1
            and f"es: {livre_es!r}" in out_l,
            f"{cod_l.name} pediu={pediu_l} pos={pos_sec}/{pos_termo} "
            f"count={out_l.count(livre_es)} {out_l[:250]}")
    pos_sec2 = out_l.find("TERMOS EXCLUÍDOS")
    g.testa("a seção dos excluídos não traz estado de consulta",
            "aguardando consulta" not in out_l[pos_sec2:pos_sec2 + 200]
            and "sem aceite" not in out_l[pos_sec2:pos_sec2 + 200]
            and "TERMOS EXCLUÍDOS" in out_l, out_l[pos_sec2:pos_sec2 + 200])

    # Funções internas de padronização, consistência, idiomas e quadro ignoram o excluído.
    lh = {r.interno: [] for r in LINHAS_CT}
    lh[R_LIVRE.interno] = ["childs"]
    d_no_qt = {"idiomas": ["en"],
               "tabelas": [{"id": ident(I_FCT, 1), "ct": ident(I_CT, 1),
                            "linhas": {"en": lh}, "termos": {"en": ["childs"]}}]}
    lh2 = {r.interno: [] for r in LINHAS_CT}
    d_ex_sint = {"idiomas": ["en"],
                 "tabelas": [{"id": ident(I_FCT, 1), "ct": ident(I_CT, 1),
                              "linhas": {"en": lh2}, "termos": {"en": []}}],
                 "excluidos": {"en": ["childs"]}}
    tabs_ex_sint = R.sincroniza(d_ex_sint, [])
    propostas_qt = P.propostas(d_no_qt, {})
    propostas_ex = P.propostas(d_ex_sint, {})
    plano_ex = P.plano(d_ex_sint, tabs_ex_sint, {})
    plano_q = Q.planeja(d_ex_sint, tabs_ex_sint, {})
    g.testa("padronização e consistência veem o termo no quadro e não veem o mesmo termo "
            "excluído",
            any("child" in x for x in propostas_qt)
            and not any("childs" in x for x in propostas_ex)
            and not any("childs" in x for x in plano_ex.aplicaveis)
            and not CN.problemas_repeticao(d_ex_sint)
            and not CN.problemas_duplicata(d_ex_sint)
            and not any("childs" in x[3] for x in plano_q.por_termo)
            and not DE.sem_aceite(d_ex_sint, tabs_ex_sint),
            f"{propostas_qt} / {propostas_ex} / {plano_q.por_termo}")
    chamadas_idiomas = []
    idiomas_props = []
    from ..termos import idiomas as I                                 # noqa: PLC0415
    t_ex_cons = {"faceta": "excluidos", "idioma": "en", "termo_informado": "childs",
                 "consultado_em": DATA, "origem_da_consulta": R.ORIGEM_AUTOMATICA}
    I.propostas(d_ex_sint, [("excluidos", "en", "childs", None)],
                lambda *a, **k: chamadas_idiomas.append(a) or (200, {}), idiomas_props.append)
    g.testa("outros idiomas não consultam rede nem propõem nada para o excluído",
            not chamadas_idiomas and not idiomas_props, f"{chamadas_idiomas} {idiomas_props}")
    g.testa("o excluído não está entre os termos sem aceite",
            not any(t["faceta"] == FACETA_EXCLUIDOS
                    for t in DE.sem_aceite(d_ex_sint, [t_ex_cons])))

    # --- caixa alta na leitura e padronização ignora o excluído
    D_up = texto_completo(ctx)
    cap = livre_pt[:1].upper() + livre_pt[1:]
    D_up["controle_terminologico"]["excluidos"] = {idiomas[0]: [cap]}
    ctx_up = DP.com_dados(ctx, D_up)
    cod_u, msgs_u = resultado(lambda: ctx_up.protocolo())
    g.testa("termo em caixa alta em `[excluidos]` reprova na leitura do controle "
            "terminológico, nomeando a seção, o idioma e o termo",
            cod_u == Saida.PROTOCOLO_ILEGIVEL
            and all(x in " ".join(msgs_u) for x in ("[excluidos]", idiomas[0], cap, "caixa alta")),
            f"{cod_u.name} {msgs_u[:1]}")
    cod_pad, msgs_pad = resultado(lambda: _quieto(
        lambda: V.cmd_padronizar(ctx_up, types.SimpleNamespace(gravar=False))))
    g.testa("`termos padronizar` não propõe padronização para o termo em caixa alta: a "
            "leitura reprova antes",
            cod_pad == Saida.PROTOCOLO_ILEGIVEL
            and all(x in " ".join(msgs_pad) for x in ("[excluidos]", cap)),
            f"{cod_pad.name} {msgs_pad[:1]}")
