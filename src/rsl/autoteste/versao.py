"""Autoteste da versão entre idiomas: o marcador "sem equivalente" na leitura, a trava da
etapa 1 do `termos validar --gravar` e a conferência efêmera `--versao`.

Tudo sobre cópias em memória do protocolo, registros em diretório temporário e respostas em
memória: nenhuma requisição de rede é feita. As células, facetas e termos vêm da estrutura
lida do documento corrente, não de literais do texto vigente. Cada regra tem um caso que
falha quando ela é desligada.
"""

import copy
import pathlib
import tempfile
import types

from .. import gramatica as G
from .. import leitura as L
from ..coerencia import relatos_estruturais
from ..geracao import esperada
from ..saida import Saida
from ..termos import registro as R
from ..termos.planejamento import automaticos
from . import conferir_texto, resultado
from .textos import coluna, troca_celula
from .validacao import (_ctx_temp, _quieto, marca_celula, nao_preferido, preferido,
                        rede_falsa, texto_completo)

M = G.M_SEM_EQUIVALENTE
TERMO_AUTOTESTE = "termo do autoteste"


def _rotulo(c):
    return next(r.texto for r in G.LINHAS_CT if r.interno == c)


def _sem_regra(celula, onde, nativa):
    """A leitura com a regra do marcador desligada: a célula vira lista de termos."""
    return L._termos_celula(celula, onde), False


def _com_regra_desligada(funcao):
    original = L._celula_do_quadro
    L._celula_do_quadro = _sem_regra
    try:
        return funcao()
    finally:
        L._celula_do_quadro = original


def _celula_alvo(d):
    """(faceta, linha interna, idioma) de uma célula vazia de idioma que não é o nativo: a
    primeira pendente, ou a primeira vazia."""
    from ..termos.validacao import celulas_pendentes                # noqa: PLC0415
    pend = celulas_pendentes(d)
    if pend:
        f, c, i = pend[0]
        return f, c, i
    nativa = L.lingua_nativa(d["idiomas"])
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            for c in L.LINHAS:
                if i != nativa and not f["linhas"][i][c]:
                    return f, c, i
    return None


# ------------------------------------------------------------------- marcador na leitura
def marcador(ctx, g):
    """O marcador sozinho é lido à parte, sem mudar quadro, STR nem registro; ao lado de
    termo, na coluna nativa, e o traço que não é o marcador reprovam com PROTOCOLO_ILEGIVEL;
    a conferência estrutural o conta à parte. Cada recusa, com a regra desligada, deixa de
    reprovar (o caso falharia)."""
    d = ctx.protocolo()
    t = ctx.texto
    alvo = _celula_alvo(d)
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma célula vazia de idioma que não é o nativo")
        return
    f, c, i = alvo
    nativa = L.lingua_nativa(d["idiomas"])

    # Marcador sozinho: lido à parte, com quadro, STR e registro idênticos aos da célula vazia.
    mutante = marca_celula(t, d, f["id"], c, i)
    d2 = ctx.com_texto(mutante).protocolo()
    f2 = next(x for x in d2["tabelas"] if x["id"] == f["id"])
    iguais = all(a["linhas"] == b["linhas"] and a["termos"] == b["termos"]
                 and esperada(a, d["idiomas"]) == esperada(b, d["idiomas"])
                 for a, b in zip(d["tabelas"], d2["tabelas"]))
    g.testa(f"marcador sozinho ({f['ct']}, {_rotulo(c)!r}, {i}): lido como célula sem "
            f"equivalente, fora das listas de termos",
            mutante != t and f2["sem_equivalente"][i] == [c] and not f2["linhas"][i][c],
            f"{f2['sem_equivalente']}")
    g.testa("marcador sozinho: quadro, STR esperada e registro sincronizado idênticos aos da "
            "célula vazia",
            iguais and R.sincroniza(d2, []) == R.sincroniza(d, []))
    d3 = _com_regra_desligada(lambda: ctx.com_texto(mutante).protocolo())
    f3 = next(x for x in d3["tabelas"] if x["id"] == f["id"])
    g.testa("marcador sozinho com a regra desligada: o marcador vira termo (o caso falharia)",
            G.SEM_EQUIVALENTE in f3["linhas"][i][c], f"{f3['linhas'][i][c]}")

    # Conferência estrutural: o marcador contado à parte das vazias.
    linha = next((x for x in relatos_estruturais(d2) if x.startswith(f"{f['ct']} {i}:")), "")
    antes = next((x for x in relatos_estruturais(d) if x.startswith(f"{f['ct']} {i}:")), "")
    rot = _rotulo(c)
    vazias = linha.split("; células vazias: ")[1].split(";")[0] if "células vazias" in linha \
        else ""
    g.testa("conferência estrutural: a célula com o marcador é contada como sem equivalente, "
            "e não como vazia",
            "células sem equivalente" in linha and rot in linha.split("sem equivalente")[-1]
            and rot not in vazias and f"células vazias: " in antes and rot in antes, linha)

    # Recusas.
    executa = conferir_texto(ctx)
    cel_nativa = next(((ff, cc) for ff in d["tabelas"] for cc in L.LINHAS
                       if ff["linhas"][nativa][cc]), (f, c))
    recusas = [
        ("marcador ao lado de termo, separado por vírgula",
         marca_celula(t, d, f["id"], c, i, f"{G.SEM_EQUIVALENTE}, {TERMO_AUTOTESTE}"),
         (M.rotulo, f["ct"], _rotulo(c), i, "ao lado de termo")),
        ("marcador ao lado de termo, sem vírgula",
         marca_celula(t, d, f["id"], c, i, f"{G.SEM_EQUIVALENTE} {TERMO_AUTOTESTE}"),
         (M.rotulo, f["ct"], _rotulo(c), i, "ao lado de termo")),
        ("marcador na coluna da língua nativa",
         marca_celula(t, d, cel_nativa[0]["id"], cel_nativa[1], nativa),
         (M.rotulo, cel_nativa[0]["ct"], _rotulo(cel_nativa[1]), nativa, "língua nativa")),
        ("célula só com hífen", marca_celula(t, d, f["id"], c, i, "-"),
         (M.rotulo, f["ct"], _rotulo(c), G.SEM_EQUIVALENTE)),
        ("célula só com traço meia-risca", marca_celula(t, d, f["id"], c, i, "–"),
         (M.rotulo, f["ct"], _rotulo(c), G.SEM_EQUIVALENTE)),
        ("célula só com dois travessões", marca_celula(t, d, f["id"], c, i, "——"),
         (M.rotulo, f["ct"], _rotulo(c), G.SEM_EQUIVALENTE)),
    ]
    for nome, mut, trechos in recusas:
        g.espera(nome, mut, t, executa, Saida.PROTOCOLO_ILEGIVEL, trechos)
        cod, msgs = _com_regra_desligada(lambda m=mut: resultado(lambda: executa(m)))
        g.testa(f"{nome}, com a regra desligada: não reprova pelo marcador (o caso falharia)",
                not any(M.rotulo in x for x in msgs), f"{cod.name} {msgs[:1]}")


# ------------------------------------------------------------------- trava da etapa 1
def _d_completo(ctx):
    return ctx.com_texto(texto_completo(ctx)).protocolo()


def trava(ctx, g):
    """Pendências da etapa 1 sobre quadros em memória e a trava do `--gravar` sobre cópias
    temporárias: com pendência, nenhuma requisição, registro e protocolo idênticos e
    REPROVADO; a trava desligada deixaria a rede correr (o caso falharia)."""
    from ..termos import validacao as V                             # noqa: PLC0415
    from ..termos.padronizacao import propostas                     # noqa: PLC0415
    from ..flexao import le_excecoes                                # noqa: PLC0415
    d = ctx.protocolo()
    dc = _d_completo(ctx)
    nativa = L.lingua_nativa(dc["idiomas"])
    outros = [i for i in dc["idiomas"] if i != nativa]
    livre = G.R_LIVRE.interno
    g.testa("língua nativa: o primeiro idioma do cabeçalho do primeiro quadro",
            nativa == dc["idiomas"][0] and dc["parametros"]["idiomas"]["valor"][0] == nativa)
    g.testa("quadro completo (marcador nas células pendentes): sem pendência de idioma",
            V.celulas_pendentes(dc) == [], f"{V.celulas_pendentes(dc)[:2]}")

    f = next((x for x in dc["tabelas"] if x["linhas"][nativa][livre]), None)
    if f is None or not outros:
        g.falha("mutação não aplicada: nenhum CT com termo livre na língua nativa")
        return
    alvo = outros[0]

    def variante(muda):
        dm = copy.deepcopy(dc)
        fm = next(x for x in dm["tabelas"] if x["id"] == f["id"])
        muda(fm)
        return dm, fm

    # Linha nativa vazia: nenhuma pendência na linha.
    def nativa_vazia(fm):
        for i in dm_idiomas:
            fm["linhas"][i][livre] = []
            fm["sem_equivalente"][i] = [x for x in fm["sem_equivalente"][i] if x != livre]
    dm_idiomas = dc["idiomas"]
    dm, _ = variante(nativa_vazia)
    g.testa("linha nativa vazia: nenhuma célula da linha é pendência",
            not any(x[0]["id"] == f["id"] and x[1] == livre for x in V.celulas_pendentes(dm)))

    # "Termo livre" sem versão: pendência.
    def sem_versao(fm):
        fm["linhas"][alvo][livre] = []
        fm["sem_equivalente"][alvo] = [x for x in fm["sem_equivalente"][alvo] if x != livre]
    dm, _ = variante(sem_versao)
    pend = [(x[0]["id"], x[1], x[2]) for x in V.celulas_pendentes(dm)]
    g.testa(f"'Termo livre' sem versão ({f['ct']}, {alvo}): pendência da etapa 1",
            (f["id"], livre, alvo) in pend, f"{pend}")
    g.testa("'Termo livre' sem versão: a etapa 1 bloqueia",
            V.etapa1_bloqueia(ctx.com_texto(texto_completo(ctx)), dm))

    # Marcador libera; desligado (sem o marcador), a pendência volta.
    def com_marcador(fm):
        sem_versao(fm)
        fm["sem_equivalente"][alvo].append(livre)
    dm, _ = variante(com_marcador)
    pend = [(x[0]["id"], x[1], x[2]) for x in V.celulas_pendentes(dm)]
    g.testa("marcador sem equivalente: a célula deixa de ser pendência",
            (f["id"], livre, alvo) not in pend, f"{pend}")

    # Célula parcial: não é pendência, e a listagem declara o limite.
    def parcial(fm):
        fm["linhas"][alvo][livre] = fm["linhas"][alvo][livre][:1] or [TERMO_AUTOTESTE]
    dm, fm = variante(parcial)
    pend = [(x[0]["id"], x[1], x[2]) for x in V.celulas_pendentes(dm)]
    _, out = _quieto(lambda: V.listagem(ctx, dm, R.sincroniza(dm, [])))
    g.testa("célula parcial: não é pendência, e a listagem declara que a completude é por "
            "célula", (f["id"], livre, alvo) not in pend
            and len(fm["linhas"][nativa][livre]) >= len(fm["linhas"][alvo][livre])
            and V.COMPLETUDE_POR_CELULA in out, f"{pend}")

    # Padronização não bloqueia.
    try:
        achados = propostas(dc, le_excecoes(ctx))
    except Exception:                                               # noqa: BLE001
        achados = []
    ctx_c = ctx.com_texto(texto_completo(ctx))
    if achados:
        g.testa("padronização não bloqueia: há proposta, e a etapa 1 não tem pendência",
                not V.etapa1_bloqueia(ctx_c, dc), f"{achados[:1]}")
    else:
        g.nao_executa("o quadro corrente não tem proposta de padronização", quantos=1)

    # A trava no comando: registro com termos aguardando consulta, para que a etapa 2 fizesse
    # requisição.
    base = R.le(ctx.texto_validacao, "registro")
    aguardando = [t for t in base if automaticos(d, t["faceta"], t["idioma"])][:2]
    for t in aguardando:
        for k in R.CAMPOS_SCRIPT + ("parecer_ReT",):
            t.pop(k, None)
    gravar = types.SimpleNamespace(gravar=True, listar=False)
    pendente = V.celulas_pendentes(d)
    if pendente:
        texto_pend = ctx.texto
        cel = pendente[0]
    else:
        # Sem célula pendente no corrente: esvazia uma célula preenchida de outro idioma.
        cel, texto_pend = None, None
        for ff in dc["tabelas"]:
            for cc in L.LINHAS:
                if ff["linhas"][nativa][cc] and ff["linhas"][alvo][cc]:
                    texto_pend = marca_celula(ctx.texto, d, ff["id"], cc, alvo, "")
                    cel = (ff, cc, alvo)
                    break
            if cel:
                break
    if not aguardando or texto_pend is None:
        g.falha("mutação não aplicada: sem termo a consultar ou sem célula pendente")
        return

    def roda(texto_protocolo, desligada=False):
        with tempfile.TemporaryDirectory() as tmp:
            ctx_t, caminho = _ctx_temp(ctx, tmp, R.escreve(base), texto_protocolo)
            proto = ctx_t.config.protocolo()
            antes = (caminho.read_bytes(), proto.read_bytes())
            chamar, feitas = rede_falsa()
            original = V.etapa1_bloqueia
            if desligada:
                V.etapa1_bloqueia = lambda *a: False
            try:
                cod, out = _quieto(lambda: resultado(
                    lambda: V.cmd_validar(ctx_t, gravar, chamar=chamar)))
            finally:
                V.etapa1_bloqueia = original
            return cod[0], out, feitas, (caminho.read_bytes(), proto.read_bytes()) == antes

    cod, out, feitas, iguais = roda(texto_pend)
    ff, cc, ii = cel
    g.testa(f"trava: célula pendente ({ff['ct']}, {_rotulo(cc)!r}, {ii}) → nenhuma "
            f"requisição, registro e protocolo idênticos, REPROVADO",
            not feitas and iguais and cod == Saida.REPROVADO, f"{cod.name} {len(feitas)}")
    g.testa("trava: a listagem nomeia a célula pendente e diz que a etapa 2 aguarda o ReT",
            f"{ff['ct']} ({ff['id']}), {_rotulo(cc)!r}, {ii}" in out
            and "aguarda a decisão do ReT" in out, out[:300])
    cod, out, feitas, iguais = roda(texto_pend, desligada=True)
    g.testa("trava desligada: o `--gravar` faria requisição com a célula pendente (o caso "
            "falharia)", bool(feitas) or not iguais, f"{len(feitas)}")

    # Consistência reprovada bloqueia: termo nativo repetido em outra linha do mesmo CT.
    fr = next(x for x in dc["tabelas"] if x["linhas"][nativa][livre])
    rel = G.R_RELACIONADOS.interno
    termo = fr["linhas"][nativa][livre][0]
    texto_c = texto_completo(ctx)
    atuais = fr["linhas"][nativa][rel]
    repetido = marca_celula(texto_c, dc, fr["id"], rel, nativa, ", ".join(atuais + [termo]))
    dr = ctx.com_texto(repetido).protocolo()
    reprova = V.consistencia(ctx.com_texto(repetido), dr)
    g.testa("consistência reprovada (termo em duas linhas do CT): a etapa 1 bloqueia",
            bool(reprova) and V.etapa1_bloqueia(ctx.com_texto(repetido), dr)
            and not V.celulas_pendentes(dr), f"{reprova[:1]}")
    cod, out, feitas, iguais = roda(repetido)
    g.testa("consistência reprovada: o `--gravar` não faz requisição, não grava e dá "
            "REPROVADO", not feitas and iguais and cod == Saida.REPROVADO,
            f"{cod.name} {len(feitas)}")
    cod, out, feitas, iguais = roda(texto_c)
    g.testa("contraprova: quadro completo e consistente, o `--gravar` consulta",
            bool(feitas), f"{cod.name} {len(feitas)}")

    # Versão recém-incluída: o registro fica dessincronizado, a consistência reprova, e mesmo
    # assim a etapa 2 corre e consulta a versão. Travá-la impediria a consulta.
    fv = next((x for x in dc["tabelas"] if automaticos(dc, x["id"], alvo)), None)
    if fv is None:
        g.falha("mutação não aplicada: nenhuma faceta com instrumento Automático no idioma")
        return
    nova = "versão recém-incluída do autoteste"
    celula_v = fv["linhas"][alvo][livre]
    texto_v = marca_celula(texto_c, dc, fv["id"], livre, alvo, ", ".join(celula_v + [nova]))
    dv = ctx.com_texto(texto_v).protocolo()
    ctx_v = ctx.com_texto(texto_v)
    reprova = V.consistencia(ctx_v, dv)
    g.testa("versão recém-incluída: o registro dessincronizado reprova a consistência, mas não "
            "a do quadro, e a etapa 1 não bloqueia",
            any("dessincronizado" in p for p in reprova) and not V.consistencia_do_quadro(dv)
            and not V.etapa1_bloqueia(ctx_v, dv), f"{reprova[:1]}")
    cod, out, feitas, iguais = roda(texto_v)
    g.testa("versão recém-incluída: o `--gravar` consulta a versão",
            any(x[1] == "search" and x[2] == nova for x in feitas), f"{len(feitas)}")
    original = V.etapa1_bloqueia
    V.etapa1_bloqueia = lambda c, d_: bool(V.consistencia(c, d_)) or bool(
        V.celulas_pendentes(d_))
    try:
        travaria = V.etapa1_bloqueia(ctx_v, dv)
    finally:
        V.etapa1_bloqueia = original
    g.testa("trava pela consistência inteira bloquearia a versão recém-incluída (o caso "
            "falharia)", travaria)


# ------------------------------------------------------- conferência efêmera da versão
def versao(ctx, g):
    """`--versao` sobre respostas em memória: descritor, entrada não preferida, só prefixo
    (sem linha), já no quadro, idioma só manual, 429 sem nova tentativa; nunca grava, nunca
    sugere "Termo livre" nem linha por prefixo; argumentos fora da forma dão USO sem
    requisição."""
    from ..erros import FonteExterna                                # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    d = ctx.protocolo()
    nativa = L.lingua_nativa(d["idiomas"])
    par = next(((f, i) for f in d["tabelas"] for i in d["idiomas"]
                if i != nativa and automaticos(d, f["id"], i)), None)
    if par is None:
        g.falha("mutação não aplicada: nenhuma faceta com instrumento Automático fora da "
                "língua nativa")
        return
    f, idioma = par
    insts = automaticos(d, f["id"], idioma)
    end = insts[0]["endereco"]
    protocolo_projeto = ctx.config.caminho("protocolo")
    antes_projeto = protocolo_projeto.read_bytes()
    cand = "candidato do autoteste"

    def ns(valores, gravar=False, listar=False):
        return types.SimpleNamespace(versao=valores, gravar=gravar, listar=listar)

    def roda(valores, respostas=None, falhas=None, ctx_base=None, a=None):
        """(código, saída, requisições, arquivos idênticos)."""
        with tempfile.TemporaryDirectory() as tmp:
            ctx_t, caminho = _ctx_temp(ctx_base or ctx, tmp, ctx.texto_validacao,
                                       (ctx_base or ctx).texto)
            proto = ctx_t.config.protocolo()
            antes = (caminho.read_bytes(), proto.read_bytes())
            chamar, feitas = rede_falsa(respostas, falhas)
            (cod, msgs), out = _quieto(lambda: resultado(
                lambda: V.cmd_validar(ctx_t, a or ns(valores), chamar=chamar)))
            iguais = (caminho.read_bytes(), proto.read_bytes()) == antes
        return cod, out + "\n".join(msgs), feitas, iguais

    saidas = []
    cod, out, feitas, iguais = roda([f["id"], idioma, cand],
                                    {(end, "search", cand): preferido(cand)})
    saidas.append(out)
    g.testa("--versao, descritor: sugere 'Descritores correspondentes', com o instrumento e o "
            "termo encontrado, e nada é gravado",
            cod == Saida.OK and f"linha sugerida: {G.R_DESCRITORES.texto!r}" in out
            and R.sugerido(cand, insts[0]["sigla"]) in out and iguais, out[-300:])
    pref = "preferido do autoteste"
    cod, out, feitas, iguais = roda([f["id"], idioma, cand],
                                    {(end, "search", cand): nao_preferido(cand, pref)})
    saidas.append(out)
    g.testa("--versao, entrada não preferida: sugere 'Termos sinônimos ou relacionados' e "
            "nomeia o preferido",
            f"linha sugerida: {G.R_RELACIONADOS.texto!r}" in out and pref in out and iguais,
            out[-300:])
    pref_prefixo = cand + " prolongado"
    respostas_prefixo = {(end, "suggestDetails", cand): preferido(pref_prefixo, 7)}
    cod, out_prefixo, feitas, iguais = roda([f["id"], idioma, cand], respostas_prefixo)
    saidas.append(out_prefixo)
    g.testa("--versao, só prefixo: nenhuma linha sugerida, a sugestão só como informação, e a "
            "ausência atribuída à consulta",
            "linha sugerida:" not in out_prefixo and pref_prefixo in out_prefixo
            and "nenhuma linha é sugerida" in out_prefixo and "não do conceito" in out_prefixo
            and iguais, out_prefixo[-300:])
    ja = next(((ff, r) for ff in d["tabelas"] for r in G.LINHAS_CT
               if ff["linhas"][idioma][r.interno]), None)
    if ja is None:
        g.falha("mutação não aplicada: nenhum termo no quadro do idioma")
    else:
        termo = ja[0]["linhas"][idioma][ja[1].interno][0]
        cod, out, feitas, iguais = roda([f["id"], idioma, termo])
        saidas.append(out)
        g.testa("--versao, já no quadro: nomeia a faceta e a linha em que o candidato está",
                f"já consta do quadro: {ja[0]['id']}, {idioma}, {ja[1].texto!r}" in out
                and iguais, out[-300:])
    # Candidato flexionado: o --versao recomenda a forma base.
    from ..flexao import plural_por_regra                           # noqa: PLC0415
    from ..termos.padronizacao import singular                      # noqa: PLC0415
    base_v = {"en": "learning environment", "es": "entorno educativo",
              "pt": "ambiente escolar"}.get(idioma, "")
    try:
        plural_v = plural_por_regra(base_v, idioma)
    except Exception:                                               # noqa: BLE001
        plural_v = None
    if not plural_v or singular(plural_v, idioma, {}) != base_v:
        g.falha(f"mutação não aplicada: sem plural decidível de {base_v!r} ({idioma})")
    else:
        cod, out, feitas, iguais = roda([f["id"], idioma, plural_v])
        g.testa("--versao, candidato flexionado: recomenda a forma base, sem gravar",
                f"forma base recomendada {base_v!r}" in out and iguais, out[-300:])
        cod, out, feitas, iguais = roda([f["id"], idioma, base_v])
        g.testa("--versao, candidato na forma base: nenhuma recomendação de forma base",
                "forma base recomendada" not in out, out[-300:])
    cod, out, feitas, iguais = roda([f["id"], idioma, cand], falhas={(end, "search"): "HTTP 429"})
    buscas = [x for x in feitas if x[1] == "search"]
    g.testa("--versao, HTTP 429: FONTE_EXTERNA, sem nova tentativa e sem gravar",
            cod == Saida.FONTE_EXTERNA and len(buscas) == 1 and iguais, f"{cod.name} {feitas}")
    g.testa("--versao: pré-checagem do endereço antes da primeira consulta",
            bool(feitas) and feitas[0][1] == "fetchVocabularyData", f"{feitas[:2]}")

    # Idioma só manual: todos os Automático da faceta no idioma passam a Manual.
    Lc = d["locais"]
    k = coluna(ctx.texto, Lc["cabecalho_instrumentos"], G.T_INSTRUMENTOS.colunas[2])
    modo_doc = {v: c for c, v in G.D_MODO.valores.items()}
    texto_m = ctx.texto
    for i in insts:
        texto_m = troca_celula(texto_m, Lc["instrumento"][i["sigla"]], k,
                               modo_doc[G.MODO_MANUAL])
    ctx_m = ctx.com_texto(texto_m)
    if automaticos(ctx_m.protocolo(), f["id"], idioma):
        g.falha("mutação não aplicada: a faceta continua com instrumento Automático")
    else:
        cod, out, feitas, iguais = roda([f["id"], idioma, cand], ctx_base=ctx_m)
        saidas.append(out)
        g.testa("--versao, idioma só manual: validação manual, nenhuma requisição, nenhuma "
                "linha sugerida",
                cod == Saida.OK and "validação é manual" in out and not feitas
                and "linha sugerida:" not in out and iguais, out[-300:])

    # Nunca "Termo livre", nunca linha por prefixo, nunca grava.
    g.testa("--versao nunca sugere 'Termo livre' como linha",
            not any(f"linha sugerida: {G.R_LIVRE.texto!r}" in x for x in saidas))
    g.testa("--versao do autoteste não toca o protocolo do projeto",
            protocolo_projeto.read_bytes() == antes_projeto)
    original = V.linha_sugerida
    V.linha_sugerida = lambda campos: original(campos) or G.R_LIVRE.texto
    try:
        _, out, _, _ = roda([f["id"], idioma, cand], respostas_prefixo)
    finally:
        V.linha_sugerida = original
    g.testa("--versao sugerindo 'Termo livre' seria detectado (o caso falharia)",
            f"linha sugerida: {G.R_LIVRE.texto!r}" in out)
    V.linha_sugerida = lambda campos: original(campos) or (
        G.R_RELACIONADOS.texto if campos.get("termos_recomendados") else None)
    try:
        _, out, _, _ = roda([f["id"], idioma, cand], respostas_prefixo)
    finally:
        V.linha_sugerida = original
    g.testa("--versao sugerindo linha por prefixo seria detectado (o caso falharia)",
            "linha sugerida:" in out)
    conf = V.confere_versao

    def grava_e_confere(d_, fid, idi, termos, chamar, emite=print, ctx_=None):
        R.grava(pathlib.Path(V_ctx[0].config.caminho("dados.validacao")), [])
        return conf(d_, fid, idi, termos, chamar, emite, ctx_)
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, ctx.texto_validacao, ctx.texto)
        V_ctx = [ctx_t]
        antes = caminho.read_bytes()
        V.confere_versao = grava_e_confere
        try:
            _quieto(lambda: resultado(lambda: V.cmd_validar(
                ctx_t, ns([f["id"], idioma, cand]), chamar=rede_falsa()[0])))
        finally:
            V.confere_versao = conf
        g.testa("--versao que gravasse o registro seria detectado (o caso falharia)",
                caminho.read_bytes() != antes)

    # Argumentos fora da forma: USO, sem requisição.
    recusas = [
        ("idioma nativo", ns([f["id"], nativa, cand])),
        ("idioma fora do cabeçalho", ns([f["id"], "xx", cand])),
        ("faceta inexistente", ns([G.I_FCT.prefixo + "99", idioma, cand])),
        ("nenhum termo", ns([f["id"], idioma])),
        ("combinado com --gravar", ns([f["id"], idioma, cand], gravar=True)),
        ("combinado com --listar", ns([f["id"], idioma, cand], listar=True)),
    ]
    for nome, a in recusas:
        cod, out, feitas, iguais = roda(None, {(end, "search", cand): preferido(cand)}, a=a)
        g.testa(f"--versao, {nome}: USO, sem requisição e sem gravar",
                cod == Saida.USO and not feitas and iguais, f"{cod.name} {len(feitas)}")
