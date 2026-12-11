"""Autoteste da versão entre idiomas: o marcador "sem equivalente" na leitura, a trava da
etapa 1 do `termos validar --gravar` e a conferência efêmera `versoes validar`.

Tudo sobre cópias em memória do protocolo, registros em diretório temporário e respostas em
memória: nenhuma requisição de rede é feita. As células, facetas e termos vêm da estrutura
lida do documento corrente, não de literais do texto vigente. Cada regra tem um caso que
falha quando ela é desligada.
"""

import copy
import pathlib
import tempfile
import types

from ..dominio.controle_terminologico import (D_MODO, LINHAS, LINHAS_CT, MODO_MANUAL,
                                              M_SEM_EQUIVALENTE, R_DESCRITORES, R_LIVRE,
                                              R_RELACIONADOS, SEM_EQUIVALENTE,
                                              lingua_nativa)
from ..dominio.questoes import I_FCT
from ..termos.consistencia import relatos_estruturais
from ..geracao import diferencas, esperada
from ..markdown import normaliza_termo
from ..erros import Uso
from ..integracoes import tematres as TM
from ..saida import Saida
from ..termos import registro as R
from ..termos.planejamento import automaticos
from ..dominio import controle_terminologico as CT
from . import dado_protocolo as DP
from . import escreve, resultado
from ..integracoes.memoria import rede_falsa
from ..integracoes.tematres import Tematres
from .validacao import (bytes_de, com_celula_vazia, _ctx_temp, grava_textos, le_dos_arquivos,
                        textos_de, _quieto, marca_celula, nao_preferido,
                        preferido, texto_completo)

M = M_SEM_EQUIVALENTE
TERMO_AUTOTESTE = "termo do autoteste"



def pelo_parser(argv):
    """O Namespace do parser real para `argv`; argumento recusado pelo parser vira Uso, como
    na linha de comando."""
    import contextlib                                               # noqa: PLC0415
    import io                                                       # noqa: PLC0415
    from .. import __main__ as M                                    # noqa: PLC0415
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            return M._parser()[0].parse_args(argv)
        except SystemExit as x:
            raise Uso(f"recusado pelo parser: {' '.join(argv)}") from x

def _rotulo(c):
    return next(r.texto for r in LINHAS_CT if r.interno == c)


def _sem_regra(termos, onde, nativa):
    """A leitura com a regra do marcador desligada: a lista é lida como termos."""
    return [x.strip() for x in termos], False


def _com_regra_desligada(funcao):
    original = CT._celula_do_quadro
    CT._celula_do_quadro = _sem_regra
    try:
        return funcao()
    finally:
        CT._celula_do_quadro = original


def _celula_alvo(d):
    """(faceta, linha interna, idioma) de uma célula vazia de idioma que não é o nativo: a
    primeira pendente, ou a primeira vazia."""
    from ..termos.validacao import celulas_pendentes                # noqa: PLC0415
    pend = celulas_pendentes(d)
    if pend:
        f, c, i = pend[0]
        return f, c, i
    nativa = lingua_nativa(d["idiomas"])
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            for c in LINHAS:
                if i != nativa and not f["linhas"][i][c]:
                    return f, c, i
    return None


# ------------------------------------------------------------------- marcador na leitura
def marcador(ctx, g):
    """O marcador sozinho é lido à parte, sem mudar quadro, STR nem registro; ao lado de
    termo, na coluna nativa, e o traço que não é o marcador reprovam com PROTOCOLO_ILEGIVEL;
    a conferência estrutural o conta à parte. Cada recusa, com a regra desligada, deixa de
    reprovar (o caso falharia).

    A base é uma cópia sintética do quadro com uma coluna de idioma sem termo: a célula
    vazia que o documento corrente não tem, e que a leitura admite."""
    ctx = com_celula_vazia(ctx)
    d = ctx.protocolo()
    t = DP.dados(ctx)
    alvo = _celula_alvo(d)
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma célula vazia de idioma que não é o nativo")
        return
    f, c, i = alvo
    nativa = lingua_nativa(d["idiomas"])
    # A base é o quadro com a célula-alvo vazia (o ReT pode já ter posto o marcador nela).
    t = marca_celula(t, d, f["id"], c, i, "")
    d = DP.com_dados(ctx, t).protocolo()
    f = next(x for x in d["tabelas"] if x["id"] == f["id"])

    # Marcador sozinho: lido à parte, com quadro, STR e registro idênticos aos da célula vazia.
    mutante = marca_celula(t, d, f["id"], c, i)
    d2 = DP.com_dados(ctx, mutante).protocolo()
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
    d3 = _com_regra_desligada(lambda: DP.com_dados(ctx, mutante).protocolo())
    f3 = next(x for x in d3["tabelas"] if x["id"] == f["id"])
    g.testa("marcador sozinho com a regra desligada: o marcador vira termo (o caso falharia)",
            SEM_EQUIVALENTE in f3["linhas"][i][c], f"{f3['linhas'][i][c]}")

    # Hífen sozinho: a grafia alternativa do marcador, lida como o travessão.
    hifen = marca_celula(t, d, f["id"], c, i, "-")
    d4 = DP.com_dados(ctx, hifen).protocolo()
    f4 = next(x for x in d4["tabelas"] if x["id"] == f["id"])
    g.testa("hífen sozinho: lido como o marcador, com quadro e registro idênticos aos do "
            "travessão",
            f4["sem_equivalente"][i] == [c] and not f4["linhas"][i][c]
            and all(a["linhas"] == b["linhas"] for a, b in zip(d2["tabelas"], d4["tabelas"]))
            and R.sincroniza(d4, []) == R.sincroniza(d2, []), f"{f4['sem_equivalente']}")
    original = CT.MARCADORES_SEM_EQUIVALENTE
    CT.MARCADORES_SEM_EQUIVALENTE = (SEM_EQUIVALENTE,)
    try:
        cod, msgs = resultado(lambda: DP.conferir_dados(ctx)(hifen))
    finally:
        CT.MARCADORES_SEM_EQUIVALENTE = original
    g.testa("hífen sem a grafia alternativa: reprovaria como traço que não é o marcador (o "
            "caso falharia)", cod == Saida.PROTOCOLO_ILEGIVEL, f"{cod.name} {msgs[:1]}")
    termo_hifen = next((x for ff in d["tabelas"] for ii in d["idiomas"]
                        for x in ff["termos"][ii] if "-" in x), None)
    g.testa("termo com hífen interno continua termo, e não marcador",
            termo_hifen is None or any(termo_hifen in ff["termos"][ii]
                                       for ff in d4["tabelas"] for ii in d4["idiomas"]),
            f"{termo_hifen}")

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
    executa = DP.conferir_dados(ctx)
    cel_nativa = next(((ff, cc) for ff in d["tabelas"] for cc in LINHAS
                       if ff["linhas"][nativa][cc]), (f, c))
    recusas = [
        ("marcador ao lado de termo, separado por vírgula",
         marca_celula(t, d, f["id"], c, i, [SEM_EQUIVALENTE, TERMO_AUTOTESTE]),
         (M.rotulo, f["id"], c, i, "ao lado de termo")),
        ("marcador ao lado de termo, sem vírgula",
         marca_celula(t, d, f["id"], c, i, f"{SEM_EQUIVALENTE} {TERMO_AUTOTESTE}"),
         (M.rotulo, f["id"], c, i, "ao lado de termo")),
        ("marcador na coluna da língua nativa",
         marca_celula(t, d, cel_nativa[0]["id"], cel_nativa[1], nativa),
         (M.rotulo, cel_nativa[0]["id"], cel_nativa[1], nativa, "idioma nativo")),
        ("célula só com dois hífens", marca_celula(t, d, f["id"], c, i, "--"),
         (M.rotulo, f["id"], c, SEM_EQUIVALENTE)),
        ("hífen ao lado de termo, separado por vírgula",
         marca_celula(t, d, f["id"], c, i, ["-", TERMO_AUTOTESTE]),
         (M.rotulo, f["id"], c, i, "ao lado de termo")),
        ("célula só com traço meia-risca", marca_celula(t, d, f["id"], c, i, "–"),
         (M.rotulo, f["id"], c, SEM_EQUIVALENTE)),
        ("célula só com dois travessões", marca_celula(t, d, f["id"], c, i, "——"),
         (M.rotulo, f["id"], c, SEM_EQUIVALENTE)),
    ]
    for nome, mut, trechos in recusas:
        g.espera(nome, mut, t, executa, Saida.PROTOCOLO_ILEGIVEL, trechos)
        cod, msgs = _com_regra_desligada(lambda m=mut: resultado(lambda: executa(m)))
        g.testa(f"{nome}, com a regra desligada: não reprova pelo marcador (o caso falharia)",
                not any(M.rotulo in x for x in msgs), f"{cod.name} {msgs[:1]}")


# ------------------------------------------------------------------- trava da etapa 1
def _d_completo(ctx):
    return DP.com_dados(ctx, texto_completo(ctx)).protocolo()


def trava(ctx, g):
    """Pendências da etapa 1 sobre quadros em memória e a trava do `--gravar` sobre cópias
    temporárias: com pendência, nenhuma requisição, registro e protocolo idênticos e
    REPROVADO; a trava desligada deixaria a rede correr (o caso falharia)."""
    from ..termos import validacao as V                             # noqa: PLC0415
    d = ctx.protocolo()
    dc = _d_completo(ctx)
    nativa = lingua_nativa(dc["idiomas"])
    outros = [i for i in dc["idiomas"] if i != nativa]
    livre = R_LIVRE.interno
    g.testa("língua nativa: o primeiro idioma do cabeçalho do primeiro quadro",
            nativa == dc["idiomas"][0] and dc["parametros"]["idiomas"]["valor"][0] == nativa)
    g.testa("quadro completo (marcador nas células pendentes): sem pendência de idioma",
            V.celulas_pendentes(dc) == [], f"{V.celulas_pendentes(dc)[:2]}")

    f = next((x for x in dc["tabelas"] if x["linhas"][nativa][livre]), None)
    if f is None or not outros:
        g.falha("mutação não aplicada: nenhum QT com termo livre na língua nativa")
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
    ctx_c0 = DP.com_dados(ctx, texto_completo(ctx))
    arv_v = V.pendencias12(ctx_c0, dm)
    nativos = {R.chave(f["id"], nativa, t) for t in f["linhas"][nativa][livre]}
    g.testa("'Termo livre' sem versão: ocorrência do Bloco 1.2, que não trava toda a busca e "
            "pula os termos nativos da linha",
            any(x[0] == "1.2" for x in arv_v.itens) and not V.etapa1_bloqueia(ctx_c0, dm)
            and nativos <= V.termos_pulados(dm, arv_v), f"{[x[0] for x in arv_v.itens]}")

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

    # A trava no comando: registro com termos aguardando consulta, para que a etapa 2 fizesse
    # requisição.
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    aguardando = [t for t in base if automaticos(d, t["faceta"], t["idioma"])][:2]
    for t in aguardando:
        for k in R.CAMPOS_SCRIPT + ("aceite_ReT",):
            t.pop(k, None)
    gravar = types.SimpleNamespace(gravar=True, listar=False)
    pendente = V.celulas_pendentes(d)
    if pendente:
        texto_pend = DP.dados(ctx)
        cel = pendente[0]
    else:
        # Sem célula pendente no corrente: esvazia uma célula preenchida de outro idioma.
        cel, texto_pend = None, None
        for ff in dc["tabelas"]:
            for cc in LINHAS:
                if ff["linhas"][nativa][cc] and ff["linhas"][alvo][cc]:
                    texto_pend = marca_celula(DP.dados(ctx), d, ff["id"], cc, alvo, "")
                    cel = (ff, cc, alvo)
                    break
            if cel:
                break
    if not aguardando or texto_pend is None:
        g.falha("mutação não aplicada: sem termo a consultar ou sem célula pendente")
        return

    def roda(texto_protocolo, desligada=False, registro=None, sem_pulo=False, a=None):
        with tempfile.TemporaryDirectory() as tmp:
            ctx_t, caminho = _ctx_temp(ctx, tmp, escreve(registro or base),
                                       texto_protocolo)
            antes = (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config))
            chamar, feitas = rede_falsa()
            original, original_p = V.etapa1_bloqueia, V.termos_pulados
            if desligada:
                V.etapa1_bloqueia = lambda *a: False
            if sem_pulo:
                V.termos_pulados = lambda *a: set()
            try:
                cod, out = _quieto(lambda: resultado(
                    lambda: V.cmd_buscar(ctx_t.com_integracoes(tematres=Tematres(chamar)), a or gravar)))
            finally:
                V.etapa1_bloqueia, V.termos_pulados = original, original_p
            return cod[0], out, feitas, (bytes_de(caminho),
                                         DP.bytes_em_disco(ctx_t.config)) == antes

    def buscou(feitas, termo):
        return any(x[1] == "search" and normaliza_termo(x[2]) == normaliza_termo(termo)
                   for x in feitas)

    # Célula pendente (Bloco 1.2): a busca corre e pula só os termos nativos da linha, que
    # ficam aguardando consulta.
    ff, cc, ii = cel
    da_linha = list(ff["linhas"][nativa][cc])
    # O registro sincronizado com o quadro da célula esvaziada: sem dessincronia (Bloco 2),
    # que travaria toda a busca.
    base_cel = [({k: v for k, v in t.items() if k not in R.CAMPOS_SCRIPT + ("aceite_ReT",)}
                 if R.chave_de(t) == R.chave(ff["id"], nativa, da_linha[0]) else t)
                for t in R.sincroniza(DP.com_dados(ctx, texto_pend).protocolo(), base,
                                      recalcula=False)]
    linha_k = {R.chave(ff["id"], nativa, t) for t in da_linha}
    fora_k = next((R.chave_de(t) for t in base_cel if R.chave_de(t) not in linha_k
                   and automaticos(d, t["faceta"], t["idioma"])), None)
    for t in base_cel:                 # um termo aguardando fora da linha, para ser consultado
        if R.chave_de(t) == fora_k:
            for k in R.CAMPOS_SCRIPT + ("aceite_ReT",):
                t.pop(k, None)
    cod, out, feitas, iguais = roda(texto_pend, registro=base_cel)
    g.testa(f"célula pendente ({ff['ct']}, {_rotulo(cc)!r}, {ii}): a busca corre para os "
            f"demais termos e pula o termo nativo da linha ({da_linha[0]!r}), nomeando-o",
            bool(feitas) and not buscou(feitas, da_linha[0]) and cod == Saida.OK
            and "pulado" in out and repr(da_linha[0]) in out,
            f"{cod.name} {len(feitas)} {out[:300]}")
    cod, out, feitas, iguais = roda(texto_pend, registro=base_cel, sem_pulo=True)
    g.testa("pulo desligado: o termo nativo da linha da célula pendente seria consultado (o "
            "caso falharia)", buscou(feitas, da_linha[0]), f"{len(feitas)}")

    # Consistência reprovada bloqueia: termo nativo repetido em outra linha do mesmo QT.
    fr = next(x for x in dc["tabelas"] if x["linhas"][nativa][livre])
    rel = R_RELACIONADOS.interno
    termo = fr["linhas"][nativa][livre][0]
    texto_c = texto_completo(ctx)
    atuais = fr["linhas"][nativa][rel]
    repetido = marca_celula(texto_c, dc, fr["id"], rel, nativa, atuais + [termo])
    dr = DP.com_dados(ctx, repetido).protocolo()
    reprova = V.consistencia(DP.com_dados(ctx, repetido), dr)
    g.testa("consistência reprovada (termo em duas linhas do QT): a etapa 1 bloqueia",
            bool(reprova) and V.etapa1_bloqueia(DP.com_dados(ctx, repetido), dr)
            and not V.celulas_pendentes(dr), f"{reprova[:1]}")
    cod, out, feitas, iguais = roda(repetido)
    g.testa("consistência reprovada (Bloco 1.1): o `--gravar` não faz requisição, não grava, "
            "nomeia a ocorrência e dá REPROVADO",
            not feitas and iguais and cod == Saida.REPROVADO and "Bloco 1.1" in out
            and "CONTROLE TERMINOLÓGICO" not in out, f"{cod.name} {len(feitas)}")
    cod, out, feitas, iguais = roda(repetido, desligada=True)
    g.testa("trava global desligada: o `--gravar` faria requisição com a consistência "
            "reprovada (o caso falharia)", bool(feitas) or not iguais, f"{len(feitas)}")
    cod, out, feitas, iguais = roda(texto_c)
    g.testa("contraprova: quadro completo e consistente, o `--gravar` consulta",
            bool(feitas), f"{cod.name} {len(feitas)}")

    # Padronização sem recusa bloqueia; a recusa no registro libera. O termo nativo em
    # minúscula ganha inicial maiúscula (proposta de caixa baixa), com a STR regenerada, para
    # que a única ocorrência dos Blocos 1 e 2 seja a proposta.
    from ..termos import padronizacao as P                          # noqa: PLC0415
    fp, termo_p = next(((x, t) for x in dc["tabelas"] for t in x["linhas"][nativa][livre]
                        if t[:1].islower() and t[:1].upper() != t[:1]
                        and not P.candidatos_singular(t, nativa, {})), (None, None))
    if fp is None:
        g.falha("mutação não aplicada: nenhum termo nativo em minúscula em 'Termo livre'")
        return
    maiusc = termo_p[0].upper() + termo_p[1:]
    texto_p = marca_celula(texto_c, dc, fp["id"], livre, nativa, [
        maiusc if t == termo_p else t for t in fp["linhas"][nativa][livre]])
    texto_p = DP.regrava_strings(ctx, texto_p)
    ctx_p = DP.com_dados(ctx, texto_p)
    dp = ctx_p.protocolo()
    arv_p = V.pendencias12(ctx_p, dp)
    chave_p = R.chave(fp["id"], nativa, termo_p)
    g.testa(f"padronização pendente ({maiusc!r}): a única ocorrência é a do Bloco 1.4, que "
            f"não trava a busca inteira e pula o termo",
            not V.etapa1_bloqueia(ctx_p, dp) and all(x[0] == "1.4" for x in arv_p.itens)
            and V.termos_pulados(dp, arv_p) == {chave_p},
            f"{[(x[0], x[3][:80]) for x in arv_p.itens][:3]}")
    base_p = [({k: v for k, v in t.items() if k not in R.CAMPOS_SCRIPT + ("aceite_ReT",)}
               if R.chave_de(t) == chave_p else t) for t in base]
    cod, out, feitas, iguais = roda(texto_p, registro=base_p)
    g.testa("padronização pendente: o `--gravar` consulta os demais, pula o termo e o nomeia",
            bool(feitas) and not buscou(feitas, termo_p) and cod == Saida.OK
            and "pulado" in out and repr(maiusc) in out, f"{cod.name} {len(feitas)}")
    # Sem `--gravar`: o plano da busca, e não a listagem de `termos validar`.
    so_lista = types.SimpleNamespace(gravar=False, listar=False)
    cod, out, feitas, iguais = roda(texto_p, registro=base_p, a=so_lista)
    plano_ok = (cod == Saida.OK and not feitas and iguais and "plano do `--gravar`" in out
                and "CONTROLE TERMINOLÓGICO" not in out and "pulado" in out
                and repr(maiusc) in out.split("pulado")[-1])
    g.testa("`termos buscar` sem `--gravar`: imprime o plano (a consultar e pulados), sem a "
            "listagem de `termos validar`, sem requisição e sem gravar", plano_ok, out[:300])
    cod, out, feitas, iguais = roda(repetido, a=so_lista)
    g.testa("`termos buscar` sem `--gravar`, com consistência reprovada: o plano diz que o "
            "`--gravar` travaria, nomeia o Bloco 1.1 e dá REPROVADO",
            cod == Saida.REPROVADO and not feitas and iguais and "Bloco 1.1" in out
            and "CONTROLE TERMINOLÓGICO" not in out, f"{cod.name} {out[:300]}")
    original_pl = V._imprime_plano_da_busca
    V._imprime_plano_da_busca = lambda d_, arv_, tabs_, emite: V.listagem(
        ctx, d_, tabs_, emite, comando="buscar")
    try:
        cod, out, feitas, iguais = roda(texto_p, registro=base_p, a=so_lista)
    finally:
        V._imprime_plano_da_busca = original_pl
    g.testa("`termos buscar` sem `--gravar` com a listagem de `termos validar`: seria "
            "detectado (o caso falharia)", "CONTROLE TERMINOLÓGICO" in out)
    recusado = [({**t, "recusa_padronizacao": "nome próprio (autoteste)"}
                 if R.chave_de(t) == chave_p else t) for t in base_p]
    cod, out, feitas, iguais = roda(texto_p, registro=recusado)
    g.testa("padronização recusada no registro: o termo é consultado",
            buscou(feitas, termo_p), f"{cod.name} {len(feitas)} {out[:300]}")
    original_ar = P.achados_e_recusadas
    P.achados_e_recusadas = lambda d_, e_, t_=None: ([], 0)
    try:
        sem_regra = V.termos_pulados(dp, V.pendencias12(ctx_p, dp))
    finally:
        P.achados_e_recusadas = original_ar
    g.testa("padronização fora da trava: a proposta pendente deixaria o termo ser consultado "
            "(o caso falharia)", chave_p not in sem_regra)

    # Versão recém-incluída: o registro fica dessincronizado, e a etapa 2 aguarda a sincronia
    # (`termos validar --gravar`).
    fv = next((x for x in dc["tabelas"] if automaticos(dc, x["id"], alvo)), None)
    if fv is None:
        g.falha("mutação não aplicada: nenhuma faceta com instrumento Automático no idioma")
        return
    nova = "versão recém-incluída do autoteste"
    celula_v = fv["linhas"][alvo][livre]
    texto_v = marca_celula(texto_c, dc, fv["id"], livre, alvo, celula_v + [nova])
    texto_v = DP.regrava_strings(ctx, texto_v)
    dv = DP.com_dados(ctx, texto_v).protocolo()
    ctx_v = DP.com_dados(ctx, texto_v)
    g.testa("versão recém-incluída: a dessincronia do registro (Bloco 2) trava toda a busca, e o quadro "
            "não reprova", not V.consistencia_do_quadro(dv) and V.etapa1_bloqueia(ctx_v, dv))
    cod, out, feitas, iguais = roda(texto_v)
    g.testa("versão recém-incluída: o `--gravar` não faz requisição, não grava, indica "
            "`termos validar --gravar` e dá REPROVADO",
            not feitas and iguais and cod == Saida.REPROVADO
            and "termos validar --gravar" in out and repr(nova) in out,
            f"{cod.name} {len(feitas)}")
    original_dif = R.diferenca
    R.diferenca = lambda d_, l_: ([], [])
    try:
        sem_regra = V.etapa1_bloqueia(ctx_v, dv)
    finally:
        R.diferenca = original_dif
    g.testa("trava da sincronia desligada: a versão recém-incluída deixaria a etapa 2 correr "
            "(o caso falharia)", not sem_regra)

    # Divergência só relatada não bloqueia: termo sem aceite movido para 'Descritores
    # correspondentes' é relatado (validação incompleta), não reprovado.
    desc = R_DESCRITORES.interno
    fd_ = next(x for x in dc["tabelas"] if len(x["linhas"][nativa][livre]) > 1)
    termo_d = fd_["linhas"][nativa][livre][-1]
    texto_d = marca_celula(texto_c, dc, fd_["id"], livre, nativa, [
        t for t in fd_["linhas"][nativa][livre] if t != termo_d])
    d_tmp = DP.com_dados(ctx, texto_d).protocolo()
    texto_d = marca_celula(texto_d, d_tmp, fd_["id"], desc, nativa,
                           fd_["linhas"][nativa][desc] + [termo_d])
    texto_d = DP.regrava_strings(ctx, texto_d)
    sem_aceite = [({k: v for k, v in t.items() if k != "aceite_ReT"}
                   if R.chave_de(t) == R.chave(fd_["id"], nativa, termo_d) else t)
                  for t in base]
    ctx_d = DP.com_dados(ctx, texto_d).com_validacao(escreve(sem_aceite))
    dd = ctx_d.protocolo()
    g.testa(f"divergência só relatada ({termo_d!r} sem aceite em 'Descritores "
            f"correspondentes'): não bloqueia",
            not V.etapa1_bloqueia(ctx_d, dd),
            f"{[x[3][:90] for x in V.pendencias12(ctx_d, dd).itens][:3]}")
    cod, out, feitas, iguais = roda(texto_d, registro=sem_aceite)
    g.testa("divergência só relatada: o `--gravar` executa a etapa 2 e consulta",
            bool(feitas), f"{cod.name} {len(feitas)} {out[:300]}")


# ------------------------------------------------------- conferência efêmera da versão
def versao(ctx, g):
    """`versoes validar` sobre respostas em memória: descritor, entrada não preferida, só prefixo
    (sem linha), já no quadro, idioma só manual, 429 sem nova tentativa; nunca grava, nunca
    sugere "Termo livre" nem linha por prefixo; argumentos fora da forma dão USO sem
    requisição."""
    from ..erros import FonteExterna                                # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    d = ctx.protocolo()
    nativa = lingua_nativa(d["idiomas"])
    par = next(((f, i) for f in d["tabelas"] for i in d["idiomas"]
                if i != nativa and automaticos(d, f["id"], i)), None)
    if par is None:
        g.falha("mutação não aplicada: nenhuma faceta com instrumento Automático fora da "
                "língua nativa")
        return
    f, idioma = par
    insts = automaticos(d, f["id"], idioma)
    end = insts[0]["endereco"]
    antes_projeto = DP.bytes_em_disco(ctx.config)
    cand = "candidato do autoteste"

    def ns(valores, gravar=False, listar=False):
        """A linha de comando de `termos validar --versao`, com a opção que o parser recusa."""
        fid, idioma, *termos = valores
        argv = (["termos", "validar", "--versao", "--faceta", fid, "--idioma", idioma]
                + (["--termo", *termos] if termos else [])
                + (["--gravar"] if gravar else []) + (["--listar"] if listar else []))
        return argv

    def roda(valores, respostas=None, falhas=None, ctx_base=None, a=None):
        """(código, saída, requisições, arquivos idênticos)."""
        with tempfile.TemporaryDirectory() as tmp:
            ctx_t, caminho = _ctx_temp(ctx_base or ctx, tmp, ctx.texto_validacao,
                                       DP.dados(ctx_base or ctx))
            antes = (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config))
            chamar, feitas = rede_falsa(respostas, falhas)
            (cod, msgs), out = _quieto(lambda: resultado(
                lambda: V.cmd_versoes(ctx_t.com_integracoes(tematres=Tematres(chamar)), pelo_parser(a or ns(valores)))))
            iguais = (bytes_de(caminho), DP.bytes_em_disco(ctx_t.config)) == antes
        return cod, out + "\n".join(msgs), feitas, iguais

    saidas = []
    cod, out, feitas, iguais = roda([f["id"], idioma, cand],
                                    {(end, "search", cand): preferido(cand)})
    saidas.append(out)
    g.testa("`versoes validar`, descritor: sugere 'Descritores correspondentes', com o instrumento e o "
            "termo encontrado, e nada é gravado",
            cod == Saida.OK and f"linha sugerida: {R_DESCRITORES.texto!r}" in out
            and R.sugerido(cand, insts[0]["sigla"]) in out and iguais, out[-300:])
    pref = "preferido do autoteste"
    cod, out, feitas, iguais = roda([f["id"], idioma, cand],
                                    {(end, "search", cand): nao_preferido(cand, pref)})
    saidas.append(out)
    g.testa("`versoes validar`, entrada não preferida: sugere 'Termos sinônimos ou relacionados' e "
            "nomeia o preferido",
            f"linha sugerida: {R_RELACIONADOS.texto!r}" in out and pref in out and iguais,
            out[-300:])
    pref_prefixo = cand + " prolongado"
    respostas_prefixo = {(end, "suggestDetails", cand): preferido(pref_prefixo, 7)}
    cod, out_prefixo, feitas, iguais = roda([f["id"], idioma, cand], respostas_prefixo)
    saidas.append(out_prefixo)
    g.testa("`versoes validar`, só prefixo: nenhuma linha sugerida, a sugestão só como informação, e a "
            "ausência atribuída à consulta",
            "linha sugerida:" not in out_prefixo and pref_prefixo in out_prefixo
            and "nenhuma linha é sugerida" in out_prefixo and "não do conceito" in out_prefixo
            and iguais, out_prefixo[-300:])
    ja = next(((ff, r) for ff in d["tabelas"] for r in LINHAS_CT
               if ff["linhas"][idioma][r.interno]), None)
    if ja is None:
        g.falha("mutação não aplicada: nenhum termo no quadro do idioma")
    else:
        termo = ja[0]["linhas"][idioma][ja[1].interno][0]
        cod, out, feitas, iguais = roda([f["id"], idioma, termo])
        saidas.append(out)
        g.testa("`versoes validar`, já no quadro: nomeia a faceta e a linha em que o candidato está",
                f"já consta do quadro: {ja[0]['id']}, {idioma}, {ja[1].texto!r}" in out
                and iguais, out[-300:])
    # Candidato flexionado: `versoes validar` recomenda a forma base.
    from ..dominio.termos import plural_por_regra                           # noqa: PLC0415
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
        g.testa("`versoes validar`, candidato flexionado: recomenda a forma base, sem gravar",
                f"forma base recomendada {base_v!r}" in out and iguais, out[-300:])
        cod, out, feitas, iguais = roda([f["id"], idioma, base_v])
        g.testa("`versoes validar`, candidato na forma base: nenhuma recomendação de forma base",
                "forma base recomendada" not in out, out[-300:])
    cod, out, feitas, iguais = roda([f["id"], idioma, cand], falhas={(end, "search"): "HTTP 429"})
    buscas = [x for x in feitas if x[1] == "search"]
    g.testa("`versoes validar`, HTTP 429: FONTE_EXTERNA, sem nova tentativa e sem gravar",
            cod == Saida.FONTE_EXTERNA and len(buscas) == 1 and iguais, f"{cod.name} {feitas}")
    g.testa("`versoes validar`: pré-checagem do endereço antes da primeira consulta",
            bool(feitas) and feitas[0][1] == "fetchVocabularyData", f"{feitas[:2]}")

    # Idioma só manual: todos os Automático da faceta no idioma passam a Manual.
    modo_doc = {v: c for c, v in D_MODO.valores.items()}
    texto_m = DP.dados(ctx)
    for i in insts:
        DP.instrumento(texto_m, i["sigla"])["modo"] = modo_doc[MODO_MANUAL]
    ctx_m = DP.com_dados(ctx, texto_m)
    if automaticos(ctx_m.protocolo(), f["id"], idioma):
        g.falha("mutação não aplicada: a faceta continua com instrumento Automático")
    else:
        cod, out, feitas, iguais = roda([f["id"], idioma, cand], ctx_base=ctx_m)
        saidas.append(out)
        g.testa("`versoes validar`, idioma só manual: validação manual, nenhuma requisição, nenhuma "
                "linha sugerida",
                cod == Saida.OK and "validação é manual" in out and not feitas
                and "linha sugerida:" not in out and iguais, out[-300:])

    # Nunca "Termo livre", nunca linha por prefixo, nunca grava.
    g.testa("`versoes validar` nunca sugere 'Termo livre' como linha",
            not any(f"linha sugerida: {R_LIVRE.texto!r}" in x for x in saidas))
    g.testa("`versoes validar` do autoteste não toca o protocolo do projeto",
            DP.bytes_em_disco(ctx.config) == antes_projeto)
    original = V.linha_sugerida
    V.linha_sugerida = lambda campos: original(campos) or R_LIVRE.texto
    try:
        _, out, _, _ = roda([f["id"], idioma, cand], respostas_prefixo)
    finally:
        V.linha_sugerida = original
    g.testa("`versoes validar` sugerindo 'Termo livre' seria detectado (o caso falharia)",
            f"linha sugerida: {R_LIVRE.texto!r}" in out)
    V.linha_sugerida = lambda campos: original(campos) or (
        R_RELACIONADOS.texto if campos.get("termos_localizados") else None)
    try:
        _, out, _, _ = roda([f["id"], idioma, cand], respostas_prefixo)
    finally:
        V.linha_sugerida = original
    g.testa("`versoes validar` sugerindo linha por prefixo seria detectado (o caso falharia)",
            "linha sugerida:" in out)
    conf = V.confere_versao

    def grava_e_confere(d_, fid, idi, termos, chamar, emite=print, ctx_=None):
        R.grava(V_ctx[0].caminhos_termos, [])
        return conf(d_, fid, idi, termos, chamar, emite, ctx_)
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, ctx.texto_validacao, DP.dados(ctx))
        V_ctx = [ctx_t]
        antes = bytes_de(caminho)
        V.confere_versao = grava_e_confere
        try:
            _quieto(lambda: resultado(lambda: V.cmd_versoes(
                ctx_t.com_integracoes(tematres=Tematres(rede_falsa()[0])), pelo_parser(ns([f["id"], idioma, cand])))))
        finally:
            V.confere_versao = conf
        g.testa("`versoes validar` que gravasse o registro seria detectado (o caso falharia)",
                bytes_de(caminho) != antes)

    # Argumentos fora da forma: USO, sem requisição.
    recusas = [
        ("idioma nativo", ns([f["id"], nativa, cand])),
        ("idioma fora do cabeçalho", ns([f["id"], "xx", cand])),
        ("faceta inexistente", ns([I_FCT.prefixo + "99", idioma, cand])),
        ("nenhum termo", ns([f["id"], idioma])),
        ("combinado com --gravar", ns([f["id"], idioma, cand], gravar=True)),
        ("combinado com --listar", ns([f["id"], idioma, cand], listar=True)),
    ]
    for nome, a in recusas:
        cod, out, feitas, iguais = roda(None, {(end, "search", cand): preferido(cand)}, a=a)
        g.testa(f"`versoes validar`, {nome}: USO, sem requisição e sem gravar",
                cod == Saida.USO and not feitas and iguais, f"{cod.name} {len(feitas)}")


def relatorio(ctx, g):
    """A listagem por bloco, QT e termo; `termos validar --gravar` sincroniza o registro sem
    rede; a sugestão do registro e a dos instrumentos (`termos sugerir`) para a
    célula pendente; a substituição só por plural dispensada; a caixa baixa. Cada regra com
    um caso que falha quando ela é desligada."""
    from ..termos import padronizacao as P                          # noqa: PLC0415
    from ..termos import quadro as Q                                # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    from .validacao import ocorrencias_do_termo                     # noqa: PLC0415
    d = ctx.protocolo()
    nativa = lingua_nativa(d["idiomas"])
    base = R.le(ctx.texto_validacao, ctx.caminhos_termos)

    # Uma célula pendente de idioma, com instrumento Automático no idioma dela.
    cel = None
    for ff in d["tabelas"]:
        for cc in LINHAS:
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
    dp = DP.com_dados(ctx, texto_pend).protocolo()
    sai = ff["linhas"][ii][cc][0]                   # o termo que a célula esvaziada tinha

    # 1. Árvore: o termo sob o QT, com a língua, e a ocorrência sob a língua.
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, caminho = _ctx_temp(ctx, tmp, escreve(base), texto_pend)
        chamar_l, _ = rede_falsa()          # a célula pendente seria consultada: rede simulada
        cod, out = _quieto(lambda: resultado(lambda: V.cmd_validar(
            ctx_t.com_integracoes(tematres=Tematres(chamar_l)), types.SimpleNamespace(gravar=False, listar=False))))
        linhas = out.split("\n")
        sob = ocorrencias_do_termo(linhas, sai, ii)
        g.testa("listagem por bloco, QT e termo: a tabela que perdeu o termo do quadro sai no "
                "bloco 2, "
                "sob o termo e o idioma, com a sugestão",
                f"{ff['ct']} ({ff['id']})" in out
                and "Bloco 2 — sincronia do registro" in out
                and any("sem termo no quadro" in x and "sugestão" in x for x in sob),
                f"{sob} {out[:300]}")
        plano = "\n".join(x for x in linhas if not x.startswith(" "))
        g.testa("a forma plana (ocorrência sem o nó do termo) seria detectada (o caso "
                "falharia)", not ocorrencias_do_termo(plano.split("\n"), sai, ii), plano[:200])

        # 2. Sugestão do registro para a célula pendente: a tabela órfã do mesmo QT e idioma.
        no = f"linha {_rotulo(cc)!r}"
        bloco = out[out.find(no):]
        g.testa("célula pendente: a tabela do registro do mesmo QT e idioma sem termo no quadro "
                "é sugerida, em caixa baixa, com o aviso de que sai no próximo `--gravar`",
                f"sugestão (registro): {P.caixa_baixa(sai)!r}" in bloco
                and "sai do registro" in bloco and "termos sugerir" in bloco,
                bloco[:400])
        outra = [t for t in R.le(ctx_t.texto_validacao, ctx_t.caminhos_termos)]
        for t in outra:
            if R.chave_de(t) == R.chave(ff["id"], ii, sai):
                t["idioma"] = nativa if ii != nativa else ii
        g.testa("a tabela de outro idioma não é sugerida para a célula (o caso falharia se a "
                "regra não filtrasse o idioma)",
                not any(sai in x for x in V.sugestoes_do_registro(dp, outra, ff, ii)),
                f"{V.sugestoes_do_registro(dp, outra, ff, ii)}")

        # 3. `termos validar --gravar` consulta só a célula pendente e sincroniza o registro.
        antes_proto = DP.bytes_em_disco(ctx_t.config)
        chamar, feitas = rede_falsa()
        cod, out = _quieto(lambda: resultado(lambda: V.cmd_validar(
            ctx_t.com_integracoes(tematres=Tematres(chamar)), types.SimpleNamespace(gravar=True, listar=False))))
        gravadas = le_dos_arquivos(caminho)
        nativas = {t for c in LINHAS for t in ff["linhas"][nativa][c]}
        buscados = {arg for _, task, arg in feitas if task == "search"}
        d_depois = DP.com_dados(ctx_t, DP.em_disco(ctx_t.config)).protocolo()
        celula_depois = next(x for x in d_depois["tabelas"]
                             if x["id"] == ff["id"])["linhas"][ii][cc]
        g.testa("`termos validar --gravar`: consulta só a célula pendente (a partir dos "
                "termos nativos da linha), o registro fica sincronizado com o quadro e a "
                "tabela órfã sai",
                bool(buscados) and buscados <= nativas
                and R.diferenca(dp, gravadas) == ([], [])
                and R.chave(ff["id"], ii, sai) not in R.por_chave(gravadas)
                and "sem busca" in out, f"{feitas[:2]} {R.diferenca(dp, gravadas)}")
        g.testa("`termos validar --gravar` sem candidato seguro: a célula continua pendente",
                not celula_depois, f"{celula_depois} {sorted(buscados)}")
        g.testa("`termos validar --gravar` com célula pendente não é travado: a trava é da "
                "busca", cod[0] != Saida.REPROVADO or "etapa 2 não executada" not in out,
                f"{cod[0].name}")
        # Sem ação no quadro, o `--gravar` regrava só as STRs divergentes do quadro
        # (validacao-terminologica, "Regeneração das STRs divergentes no `--gravar`"): a
        # célula esvaziada torna a STR da faceta divergente. Medido logo depois do
        # `validar`, antes de o `buscar` rodar sobre a mesma cópia.
        depois = DP.em_disco(ctx_t.config)
        esperado = DP.regrava_strings(ctx, texto_pend) if diferencas(dp) else texto_pend
        g.testa("`termos validar --gravar` sem ação no quadro: o quadro fica idêntico e só as "
                "STRs divergentes são regravadas, com a regravação relatada",
                depois == esperado
                and DP.com_dados(ctx_t, depois).protocolo()["tabelas"] == dp["tabelas"]
                and (not diferencas(dp) or "regravada(s) nesta execução" in out),
                f"protocolo {'igual' if DP.bytes_em_disco(ctx_t.config) == antes_proto else 'alterado'}"
                f" ao de entrada; igual ao esperado: {depois == esperado}")
        ctx_t2 = ctx_t.com_validacao(escreve(gravadas))
        tabs = R.sincroniza(dp, gravadas)
        alvo_t = next((t for t in tabs if automaticos(dp, t["faceta"], t["idioma"])), None)
        if alvo_t is not None:
            for k in R.CAMPOS_SCRIPT + ("aceite_ReT",):
                alvo_t.pop(k, None)
            grava_textos(caminho, escreve(tabs))
            ctx_t2 = ctx_t.com_validacao(escreve(tabs))
        chamar, feitas = rede_falsa()
        cod, out = _quieto(lambda: resultado(lambda: V.cmd_buscar(
            ctx_t2.com_integracoes(tematres=Tematres(chamar)), types.SimpleNamespace(gravar=True, listar=False))))
        linha_n = ff["linhas"][nativa][cc]
        g.testa("no mesmo estado, `termos buscar --gravar` não é travado pela célula pendente: "
                "corre e pula os termos nativos da linha dela",
                cod[0] == Saida.OK and "etapa 2 não executada" not in out
                and not any(x[1] == "search" and x[2] in linha_n for x in feitas),
                f"{cod[0].name} {len(feitas)}")

        # 3b. Candidato seguro: impresso sem `--gravar` e incluído na célula com `--gravar`;
        # sem célula pendente, nenhuma requisição.
        from ..markdown import normaliza                            # noqa: PLC0415
        cand_p = "candidato seguro do autoteste"
        src_p = automaticos(dp, ff["id"], nativa)
        dst_p = automaticos(dp, ff["id"], ii)
        termo_p = next((t for t in ff["linhas"][nativa][cc] if t), None)
        if not src_p or not dst_p or not termo_p:
            g.falha("mutação não aplicada: sem instrumento ou termo nativo para a inclusão")
        else:
            respostas_p = {(src_p[0]["endereco"], "search", termo_p): preferido(termo_p, 1),
                           (src_p[0]["endereco"], "fetchRelated", "1"):
                               {"result": {"1": {"string": cand_p}}}}
            for inst in dst_p:
                respostas_p[(inst["endereco"], "search", cand_p)] = preferido(cand_p, 12)

            def validar(ctx_x, gravar):
                chamar_x, feitas_x = rede_falsa(respostas_p)
                cod_x, out_x = _quieto(lambda: resultado(lambda: V.cmd_validar(
                    ctx_x.com_integracoes(tematres=Tematres(chamar_x)), types.SimpleNamespace(gravar=gravar, listar=False))))
                return cod_x, out_x, chamar_x, feitas_x

            with tempfile.TemporaryDirectory() as tmp_p:
                ctx_p, cam_p = _ctx_temp(ctx, tmp_p, escreve(base), texto_pend)
                antes_p = (bytes_de(cam_p), DP.bytes_em_disco(ctx_p.config))
                cod_p, out_p, _, feitas_p = validar(ctx_p, gravar=False)
                buscados_p = {arg for _, task, arg in feitas_p if task == "search"}
                g.testa("`termos validar` sem `--gravar` com célula pendente: consulta só a "
                        "célula e os termos nativos dela, imprime o candidato e não grava",
                        bool(buscados_p) and cand_p in out_p
                        and buscados_p <= set(ff["linhas"][nativa][cc]) | {cand_p}
                        and (bytes_de(cam_p), DP.bytes_em_disco(ctx_p.config))
                        == antes_p, f"{cod_p[0].name} {out_p[-200:]}")
                cod_p, out_p, _, _ = validar(ctx_p, gravar=True)
                d_p = DP.com_dados(ctx_p, 
                    DP.em_disco(ctx_p.config)).protocolo()
                cel_p = next(x for x in d_p["tabelas"]
                             if x["id"] == ff["id"])["linhas"][ii][cc]
                g.testa("`termos validar --gravar` com candidato seguro: inclui o candidato "
                        "na célula pendente",
                        any(normaliza(x) == normaliza(cand_p) for x in cel_p), f"{cel_p}")

                # Contraprova: sem a inclusão, a célula continuaria vazia.
                original_inc = V._inclusoes
                V._inclusoes = lambda d_, c_: []
                try:
                    with tempfile.TemporaryDirectory() as tmp_q:
                        ctx_q, _ = _ctx_temp(ctx, tmp_q, escreve(base), texto_pend)
                        _, _, _, _ = validar(ctx_q, gravar=True)
                        d_q = DP.com_dados(ctx_q, 
                            DP.em_disco(ctx_q.config)).protocolo()
                        cel_q = next(x for x in d_q["tabelas"]
                                     if x["id"] == ff["id"])["linhas"][ii][cc]
                finally:
                    V._inclusoes = original_inc
                g.testa("sem a inclusão, a célula pendente continuaria vazia (o caso "
                        "falharia)", not cel_q, f"{cel_q}")

            # Sem célula pendente no documento, `validar` não faz requisição.
            with tempfile.TemporaryDirectory() as tmp_n:
                ctx_n, _ = _ctx_temp(ctx, tmp_n, escreve(base), DP.dados(ctx))
                _, _, _, feitas_n = validar(ctx_n, gravar=False)
                sem_pendente = not V.celulas_pendentes(ctx_n.protocolo())
            g.testa("`termos validar` sem célula pendente: nenhuma requisição",
                    sem_pendente and not feitas_n,
                    f"{len(feitas_n)}")

        # 4. `termos sugerir`: candidatos no idioma da célula, nada gravado.
        nat = dp["tabelas"][[x["id"] for x in dp["tabelas"]].index(ff["id"])]
        termo_n = nat["linhas"][nativa][cc][0]
        src = automaticos(dp, ff["id"], nativa)
        dst = automaticos(dp, ff["id"], ii)
        respostas = {(src[0]["endereco"], "search", termo_n): preferido(termo_n, 1),
                     (src[0]["endereco"], "fetchRelated", "1"):
                         {"result": {"1": {"string": "Ponte TR"}}}}
        for i in dst:
            respostas[(i["endereco"], "search", "Ponte TR")] = preferido("Ponte TR", 12)
        chamar, feitas = rede_falsa(respostas)
        antes = (bytes_de(caminho), DP.bytes_em_disco(ctx_t2.config))
        cod, out = _quieto(lambda: resultado(lambda: V.cmd_sugerir(
            ctx_t2.com_integracoes(tematres=Tematres(chamar)), pelo_parser(["termos", "sugerir"]))))
        bloco = out[out.find(no):]
        g.testa("`termos sugerir`: com a célula pendente, consulta e imprime o "
                "candidato no idioma da célula, com a caixa baixa (a sigla fica), e nada é gravado",
                bool(feitas) and "Ponte TR" in bloco and f"de {termo_n!r} ({nativa})" in bloco
                and "'ponte TR'" in bloco
                and (bytes_de(caminho), DP.bytes_em_disco(ctx_t2.config)) == antes,
                bloco[:1500])
        n_feitas = len(feitas)
        cod, _ = _quieto(lambda: resultado(lambda: V.cmd_sugerir(
            ctx_t2.com_integracoes(tematres=Tematres(chamar)), pelo_parser(["termos", "sugerir", "--gravar"]))))
        g.testa("`termos sugerir --gravar`: USO, sem consulta",
                cod[0] == Saida.USO and len(feitas) == n_feitas, f"{cod[0].name}")

    # 5. Substituição só pelo plural: dispensada; sem a regra, seria aplicada.
    from ..dominio.termos import Indecidivel, formas                        # noqa: PLC0415
    f0, t0, plural = d["tabelas"][0], None, None
    for t in f0["termos"][nativa]:
        try:
            plural = next((x for x, _ in formas(t, nativa, {}) if x != t), None)
        except Indecidivel:
            plural = None
        if plural and P.singular(plural, nativa, {}) == t:
            t0 = t
            break
        plural = None
    if plural is None:
        g.falha(f"mutação não aplicada: sem plural regular de {t0!r}")
    else:
        tabs = R.sincroniza(d, base)
        alvo = next(t for t in tabs if R.chave_de(t) == R.chave(f0["id"], nativa, t0))
        alvo.update({"aceite_ReT": True, "termo_adotado": plural.capitalize()})
        plano = Q.planeja(d, tabs)
        g.testa("substituição pelo plural do termo do quadro: dispensada, o quadro fica na "
                "forma sem flexão",
                any(t0 in x and "dispensada" in x for x in plano.dispensadas)
                and not any(f"substituir {t0!r}" in x for x in plano.aplicaveis),
                f"{plano.aplicaveis} {plano.dispensadas}")
        original = P.singular
        P.singular = lambda *a: None
        try:
            plano2 = Q.planeja(d, tabs)
        finally:
            P.singular = original
        g.testa("sem a dispensa, a substituição pelo plural seria aplicada, em caixa baixa (o "
                "caso falharia)",
                any(f"substituir {t0!r} por {plural!r}" in x for x in plano2.aplicaveis),
                f"{plano2.aplicaveis}")

    # 6. Casamento pela forma base: o descritor do instrumento no plural.
    from ..termos import consulta as C                              # noqa: PLC0415
    inst = [{"sigla": "tbci", "endereco": "u"}]
    for via, resp in (("search", {("u", "search", "tesauro"): preferido("tesauros", 7)}),
                      ("suggestDetails", {("u", "suggestDetails", "tesauro"):
                                          preferido("tesauros", 7)})):
        chamar, _ = rede_falsa(resp)
        campos = C.consulta_termo("tesauro", inst, TM.Rede(chamar, pausa=0), idioma="pt")
        g.testa(f"casamento pela forma base ({via}): 'tesauro' casa com o descritor 'tesauros' "
                f"do instrumento e recebe a recomendação descritor",
                campos.get("recomendacao") == R.REC_DESCRITOR
                and campos["termos_localizados"] == ["tesauros (tbci)"], f"{campos}")
        original = C.variante_de_numero
        C.variante_de_numero = lambda *a, **k: (lambda x, y: False)
        try:
            chamar, _ = rede_falsa(resp)
            sem = C.consulta_termo("tesauro", inst, TM.Rede(chamar, pausa=0), idioma="pt")
        finally:
            C.variante_de_numero = original
        g.testa(f"sem o casamento pela forma base ({via}), 'tesauro' ficaria sem recomendação "
                f"(o caso falharia)", not sem.get("recomendacao"), f"{sem}")
    chamar, _ = rede_falsa({("u", "search", "tesauro"): preferido("tesauro", 8),
                            ("u", "search", "tesauros"): preferido("tesauros", 7)})
    campos = C.consulta_termo("tesauro", inst, TM.Rede(chamar, pausa=0), idioma="pt")
    g.testa("casamento pela grafia vem antes da variante de número",
            campos.get("termos_localizados") == ["tesauro (tbci)"], f"{campos}")
    tab = {"faceta": "FCT1", "idioma": "pt", "termo_informado": "tesauro", "consultado_em": "x",
           "termos_localizados": ["tesauros (tbci)", "tesauros facetados (tbci)"],
           "aceite_ReT": True}
    g.testa("consulta anterior ao casamento pela forma base: a tabela sem recomendação com "
            "o plural do termo é apontada para reconsulta",
            V.variante_registrada(tab, {}) == "tesauros"
            and V.variante_registrada({**tab, "recomendacao": R.REC_DESCRITOR}, {}) is None,
            f"{V.variante_registrada(tab, {})}")
    adotavel = {**tab, "recomendacao": R.REC_DESCRITOR, "termos_localizados": ["tesauros (tbci)"]}
    g.testa("termo recomendado na forma base: o descritor no plural dá `termo_recomendado` "
            "no singular, e nada é adotado",
            R.recomendado(dict(adotavel)) == "tesauro" and R.adota(dict(adotavel)) is None,
            f"{R.recomendado(dict(adotavel))}")
    gravado = {**adotavel, "termo_recomendado": "tesauros"}
    g.testa("adoção: o termo recomendado gravado que é só o plural do termo não é adotado (o "
            "quadro fica na forma base); sem a restrição, seria",
            R.adota(dict(gravado)) is None
            and R.adota(dict(gravado), restrita=False) == "tesauros")
