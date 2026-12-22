"""Autoteste da leitura calculada das sondagens e do registro em lote (folha de sessão).

Cada caso grava numa cópia, num diretório temporário, da pasta de uma base lida do disco;
as leituras com `relacao` são sintéticas, montadas sobre a primeira sondagem do roteiro, na
cópia em memória da fonte. Cada recusa tem o caso que falha com a regra desligada.
"""

import copy
import pathlib
import tempfile
import tomllib

from ..adaptadores import pasta as F
from .. import adaptadores as AD
from .. import sondagens as SO
from ..config import Configuracao
from ..adaptadores import ordem_das_sondagens
from ..adaptadores import Composicao, sondagens_que_bloqueiam
from ..saida import Saida
from . import acoes_de, temporarios_em
from .fontes import fonte_de, textos_de
from .procedimentos import _codigo, _copia_da_pasta, _desligada, _no_disco

P, U, R, DADOS = (Saida.PROTOCOLO_ILEGIVEL, Saida.USO, Saida.REPROVADO, Saida.DADOS)
QUANDO = "2026-01-01T10:00"
CONFERIR = "os registros abertos trazem as duas palavras (autoteste)"
RET = AD.I_RET.prefixo
SDN = f"{AD.I_SD.prefixo}n"


def _leituras(sinteticas_l3=True):
    """Leituras sintéticas: 1 calculável com `conferir`, 2 inconclusiva, 3 calculável."""
    return [{"resultado": f"{RET}1 positivo", "conclusao": "c1",
             "estado": AD.SITUACAO_MEDICAO,
             "relacao": f"{RET}1 > 0", "conferir": CONFERIR},
            {"resultado": "indecidível", "conclusao": "c2",
             "estado": AD.SITUACAO_NAO_VERIFICADO},
            {"resultado": f"{RET}1 nulo", "conclusao": "c3", "estado": "inexistente",
             **({"relacao": f"{RET}1 = 0"} if sinteticas_l3 else {})}]


class _Ambiente:
    """Cópia da pasta de uma base em `tmp`, sem bloco de resultados, com as saídas e os
    temporários dentro de `tmp`; `contexto(mutar)` muta a fonte, grava os textos dela nos
    arquivos da cópia e devolve um contexto fresco que a lê do disco: a gravação vai ao
    arquivo da cópia e a conferência de `grava` a enxerga."""

    def __init__(self, ctx, tmp):
        self.d = ctx.protocolo()
        self.alvo = _no_disco(ctx, self.d, lambda x: bool(x.get("sondagens")))
        if self.alvo is None:
            return
        cx = _copia_da_pasta(ctx, self.alvo, tmp)
        self.cx = cx.com_config(Configuracao(
            temporarios_em(copy.deepcopy(cx.config.dado), pathlib.Path(tmp) / "tmp"),
            cx.config.arquivo))
        self.reg = pathlib.Path(tmp) / self.alvo / AD.arquivo("sondagens")
        self.roteiro, _ = F.le_bloco(self.reg.read_text(encoding="utf-8"), "autoteste")
        self.reg.write_text(self.roteiro, encoding="utf-8")
        self.dado = fonte_de(self.cx, self.d, self.alvo)
        self.dado.pop(AD.TABELA_RESULTADOS, None)
        self.sd = self.dado["sondagens"][0]
        self.n = len(self.sd["consultas"])

    def contexto(self, mutar=None):
        dado = copy.deepcopy(self.dado)
        if mutar:
            mutar(dado["sondagens"][0])
        for papel, texto in textos_de(dado).items():
            (self.reg.parent / AD.arquivo(papel)).write_text(texto, encoding="utf-8")
        # Contexto novo, sem fontes nem leituras em memória: a fonte sai do disco (a cópia
        # mutada), e `grava` confere contra o texto lido neste mesmo contexto. O estado em
        # memória compartilhado (`_zotero`, consultas, termos, memo) permanece.
        return self.cx._copia(fontes={}, lidos={}, destino=None)

    def limpa(self):
        self.reg.write_text(self.roteiro, encoding="utf-8")

    def gravados(self):
        return F.le_bloco(self.reg.read_text(encoding="utf-8"), "autoteste")[1]


def _com_relacoes(s, l3=True):
    s["leituras"] = _leituras(l3)


def leitura_calculada(ctx, g):
    with tempfile.TemporaryDirectory() as tmp:
        A = _Ambiente(ctx, tmp)
        if A.alvo is None:
            g.falha("mutação não aplicada: nenhuma base com sondagem")
            return
        sd, n, alvo, d = A.sd["id"], A.n, A.alvo, A.d

        # Gramática: cada reprovação com PROTOCOLO_ILEGIVEL, nomeando a sondagem e a
        # leitura; com `valida_relacoes` desligada, o caso falharia.
        def reprova(nome, mutar, trechos):
            cx = A.contexto(mutar)
            cod, texto = _codigo(lambda: F.le_fonte(cx, d, alvo))
            ok = cod == P and all(x in texto for x in trechos)
            g.testa(f"reprovou (PROTOCOLO_ILEGIVEL): {nome} [{alvo}]", ok,
                    f"{cod.name} {texto[-160:]}")
            cod2, texto2 = _desligada(F, "valida_relacoes", lambda *a: None,
                                      lambda: F.le_fonte(cx, d, alvo))
            g.testa(f"com `valida_relacoes` desligada, o caso falharia: {nome} [{alvo}]",
                    not (cod2 == P and all(x in texto2 for x in trechos)),
                    f"{cod2} {texto2[-120:]}")

        def leitura(k, **campos):
            def mutar(s):
                _com_relacoes(s)
                s["leituras"][k - 1].update(campos)
            return mutar
        reprova("relação cita consulta inexistente",
                leitura(1, relacao=f"{RET}{n + 1} > 0"),
                (sd, "leitura 1", f"{RET}{n + 1}"))
        reprova("relação na leitura inconclusiva", leitura(2, relacao=f"{RET}1 >= 0"),
                (sd, "leitura 2", "inconclusiva"))
        reprova("operador fora do conjunto", leitura(1, relacao=f"{RET}1 == 0"),
                (sd, "leitura 1", "'=='"))
        reprova("relação que não se lê", leitura(1, relacao=f"{RET}1 + 1 > 0"),
                (sd, "leitura 1", "não se lê"))

        def conferir_sem_relacao(s):
            _com_relacoes(s)
            s["leituras"][2].pop("relacao")
            s["leituras"][2]["conferir"] = "x"
        reprova("`conferir` sem `relacao`", conferir_sem_relacao, (sd, "leitura 3",
                                                                    "`conferir` sem"))
        cod, texto = _codigo(lambda: F.le_fonte(A.contexto(_com_relacoes), d, alvo))
        g.testa(f"relações válidas e `conferir` não reprovam [{alvo}]", cod == Saida.OK,
                f"{cod.name} {texto[-160:]}")

        # Registro: leitura calculada, conferência, rebaixamento, ambiguidade.
        def registro(mutar=_com_relacoes, retornos=None, leitura=None, conferido=False,
                     observacao="", mensagens=()):
            A.limpa()
            cx = A.contexto(mutar)
            cod, texto = _codigo(lambda: SO.registra(
                cx, alvo, sd, retornos or [1] * n, leitura, QUANDO, observacao=observacao,
                mensagens=list(mensagens), conferido=conferido))
            r = A.gravados()
            return cod, texto, (r[0] if r else None)

        def gravou(nome, esperado_leitura, origem, **k):
            cod, texto, r = registro(**k)
            g.testa(f"registro com a leitura {esperado_leitura} {origem}: {nome}",
                    cod == Saida.OK and r is not None and r["leitura"] == esperado_leitura
                    and r.get("leitura_origem") == origem and r["selo"] == F.selo_de(r),
                    f"{cod.name} {r} {texto[-160:]}")

        def recusou(nome, codigo, trechos, funcao, substituta, **k):
            cod, texto, r = registro(**k)
            g.testa(f"registro recusado ({codigo.name}), nada gravado: {nome}",
                    cod == codigo and r is None and all(x in texto for x in trechos),
                    f"{cod.name} {texto[-200:]}")
            original = getattr(SO, funcao)
            setattr(SO, funcao, substituta)
            try:
                cod2, _t, r2 = registro(**k)
            finally:
                setattr(SO, funcao, original)
            g.testa(f"com `{funcao}` desligada, o caso falharia: {nome}",
                    not (cod2 == codigo and r2 is None), f"{cod2.name} {r2}")

        gravou("conferida", 1, AD.LEITURA_CALCULADA, conferido=True)
        gravou("sem `conferir`, dispensa --conferido", 3, AD.LEITURA_CALCULADA,
               retornos=[0] * n)
        gravou("mensagem da interface leva à inconclusiva", 2, AD.LEITURA_CALCULADA,
               mensagens=[("1", "No results matched your query.")])
        gravou("--leitura igual à calculada", 3, AD.LEITURA_CALCULADA, retornos=[0] * n,
               leitura=3)
        gravou("conferência qualitativa que falhou: inconclusiva com --observacao", 2,
               AD.LEITURA_DECLARADA, leitura=2, observacao="registros sem a segunda palavra")
        gravou("roteiro sem `relacao` em toda leitura: declarada", 3, AD.LEITURA_DECLARADA,
               mutar=lambda s: _com_relacoes(s, l3=False), leitura=3)
        declarada = lambda sd_, s, ret, leitura, *a, **k: (leitura or 1,  # noqa: E731
                                                           AD.LEITURA_DECLARADA)
        recusou("leitura calculada com `conferir`, sem --conferido", U,
                ("--conferido", CONFERIR), "leitura_do_registro", declarada)
        recusou("--leitura contra o cálculo, que não é a inconclusiva", R,
                ("--leitura 3", "(1)"), "leitura_do_registro", declarada, leitura=3,
                conferido=True, observacao="x")
        recusou("rebaixamento à inconclusiva sem --observacao", R, ("--observacao",),
                "leitura_do_registro", declarada, leitura=2)

        def ambiguo(s):
            _com_relacoes(s)
            s["leituras"][2]["relacao"] = f"{RET}1 >= 0"
        recusou("roteiro ambíguo: duas relações verificadas", R, ("[1, 3]", "ambíguo"),
                "leitura_calculada", lambda sd_, s, ret, msg, *a, **k: 1, mutar=ambiguo,
                conferido=True)
        recusou("roteiro sem `relacao` em toda leitura e sem --leitura", U, ("--leitura",),
                "leitura_do_registro", declarada, mutar=lambda s: _com_relacoes(s, l3=False))

        def acoes_do_registro(**k):
            A.limpa()
            cx = A.contexto(k.get("mutar", _com_relacoes))
            return acoes_de(lambda: SO.registra(
                cx, alvo, sd, k.get("retornos") or [1] * n, k.get("leitura"), QUANDO,
                observacao=k.get("observacao", ""),
                mensagens=list(k.get("mensagens", ())),
                conferido=k.get("conferido", False)))
        cod, _txt, acoes = acoes_do_registro(leitura=3, conferido=True, observacao="x")
        g.testa("`--leitura` contra o cálculo declara corrigir `--leitura` ou `relacao` e "
                f"repetir `buscas sondar --base {alvo} --sondagem {sd}` com `--gravar`",
                cod == R and len(acoes) == 1
                and "corrigir `--leitura` para a calculada (1)" in acoes[0]
                and "ajustar a `relacao`" in acoes[0]
                and f"sondagens.toml` e repetir o registro com `python3 -m rsl buscas sondar "
                    f"--base {alvo} --sondagem {sd}" in acoes[0]
                and "--data-hora <data-hora> --gravar`" in acoes[0],
                f"{cod.name} {acoes!r}")
        cod, _txt, acoes = acoes_do_registro(conferido=True, mutar=ambiguo)
        g.testa("roteiro ambíguo declara corrigir a `relacao` das leituras e repetir "
                f"`buscas sondar --base {alvo} --sondagem {sd}` com `--gravar`",
                cod == R and len(acoes) == 1
                and "corrigir a `relacao` das leituras para que sejam mutuamente "
                    "exclusivas" in acoes[0]
                and f"sondagens.toml` e repetir o registro com `python3 -m rsl buscas sondar "
                    f"--base {alvo} --sondagem {sd}" in acoes[0]
                and "--data-hora <data-hora> --gravar`" in acoes[0],
                f"{cod.name} {acoes!r}")
        A.limpa()


def sondagens_em_lote(ctx, g):
    with tempfile.TemporaryDirectory() as tmp:
        A = _Ambiente(ctx, tmp)
        if A.alvo is None:
            g.falha("mutação não aplicada: nenhuma base com sondagem")
            return
        sd, n, alvo = A.sd["id"], A.n, A.alvo
        cx = A.contexto(_com_relacoes)
        destino = cx.config.saida("folha_sondagens", base=alvo)
        fonte = F.le_fonte(cx, A.d, alvo)
        todas = list(fonte["sondagens"])

        # Folha: as sem resultado, na ordem da §7; a pasta da base não muda.
        comp = Composicao(cx, A.d, fonte, lastro=False)
        ordem_s7 = ordem_das_sondagens(fonte["sondagens"], prioridade=set(
            sondagens_que_bloqueiam(fonte, comp)))
        pasta = A.reg.parent
        antes = {p.name: p.read_bytes() for p in pasta.iterdir()}
        cod, texto = _codigo(lambda: SO.folha(cx, alvo))
        folha = tomllib.loads(destino.read_text(encoding="utf-8")) if destino.is_file() \
            else {}
        ordem = [x["sondagem"] for x in folha.get("sondagens", [])]
        g.testa(f"folha das pendentes: todas as sondagens, na ordem da §7, e a pasta da base "
                f"não muda [{alvo}]",
                cod == Saida.OK and folha.get("base") == alvo and ordem == ordem_s7
                and {p.name: p.read_bytes() for p in pasta.iterdir()} == antes,
                f"{cod.name} {ordem} {texto[-160:]}")
        item = next((x for x in folha.get("sondagens", []) if x["sondagem"] == sd), {})
        g.testa("a folha traz o texto de cada consulta, os campos a preencher e o `conferir`",
                len(item.get("consultas", [])) == n
                and set(SO.CAMPOS_DA_FOLHA) <= set(item)
                and CONFERIR in destino.read_text(encoding="utf-8"), f"{sorted(item)}")
        texto_folha = destino.read_text(encoding="utf-8")
        cod, texto = _codigo(lambda: SO.folha(cx, alvo))
        g.testa("folha existente protegida: USO nomeando --substituir, e nada muda",
                cod == U and "--substituir" in texto
                and destino.read_text(encoding="utf-8") == texto_folha,
                f"{cod.name} {texto[-120:]}")
        cod, _ = _desligada(SO, "recusa_folha_existente", lambda *a: None,
                            lambda: SO.folha(cx, alvo))
        g.testa("com a proteção da folha desligada, o caso falharia", cod != U, f"{cod}")
        cod, _ = _codigo(lambda: SO.folha(cx, alvo, [todas[-1]], substituir=True))
        so_uma = [x["sondagem"] for x in tomllib.loads(
            destino.read_text(encoding="utf-8"))["sondagens"]]
        g.testa(f"--folha {SDN} --substituir grava só a sondagem pedida",
                cod == Saida.OK and so_uma == [todas[-1]], f"{cod.name} {so_uma}")

        # Lote: preenche duas sondagens e deixa as demais em branco.
        def preenche(itens):
            linhas = [f'base = "{alvo}"', ""]
            for it in itens:
                linhas.append("[[sondagens]]")
                for k, v in it.items():
                    linhas.append(f"{k} = {SO._valor(v)}")
                linhas.append("")
            destino.write_text("\n".join(linhas), encoding="utf-8")
            return str(destino)
        outra = next((x for x in todas if x != sd), None)
        n_outra = len(fonte["sondagens"][outra]["consultas"]) if outra else 0
        k_inc = SO.leitura_inconclusiva(fonte["sondagens"][outra]) if outra else 0
        brancas = [x for x in todas if x not in (sd, outra)]
        validos = [{"sondagem": sd, "retorno": [0] * n, "data_hora": QUANDO}]
        if outra:
            validos.append({"sondagem": outra, "retorno": [1] * n_outra,
                            "data_hora": QUANDO, "leitura": k_inc,
                            "observacao": "autoteste"})
        validos += [{"sondagem": x, "retorno": []} for x in brancas]

        escritas = []
        original = SO.grava

        def conta(*a, **k):
            escritas.append(a)
            return original(*a, **k)
        A.limpa()
        cx = A.contexto(_com_relacoes)
        arq = preenche(validos)
        SO.grava = conta
        try:
            cod, texto = _codigo(lambda: SO.lote(cx, alvo, arq))
        finally:
            SO.grava = original
        r = {x["sondagem"]: x for x in A.gravados()}
        esperado = {sd} | ({outra} if outra else set())
        g.testa(f"lote aceito: as preenchidas numa só gravação, com a leitura calculada "
                f"[{alvo}]", cod == Saida.OK and set(r) == esperado and len(escritas) == 1
                and r[sd]["leitura"] == 3
                and r[sd]["leitura_origem"] == AD.LEITURA_CALCULADA,
                f"{cod.name} {sorted(r)} {len(escritas)} {texto[-200:]}")
        g.testa("lote aceito: lista as sondagens ignoradas, sem retorno",
                not brancas or all(x in texto for x in brancas) and "Ignoradas" in texto,
                texto[:200])

        # Recusa conjunta: nada gravado, todas listadas, o código mais grave.
        A.limpa()
        cx = A.contexto(_com_relacoes)
        recusados = [dict(validos[0], retorno=[0] * (n + 1)),
                     {"sondagem": f"{AD.I_SD.prefixo}999", "retorno": [1],
                      "data_hora": QUANDO}] + validos[1:]
        arq = preenche(recusados)
        cod, texto = _codigo(lambda: SO.lote(cx, alvo, arq))
        g.testa("lote com recusas: nada gravado, cada recusa listada, código mais grave "
                "(PROTOCOLO_ILEGIVEL sobre USO)",
                cod == P and A.gravados() == [] and sd in texto
                and f"{AD.I_SD.prefixo}999" in texto, f"{cod.name} {texto[-200:]}")
        A.limpa()
        cx = A.contexto(_com_relacoes)
        arq = preenche([dict(validos[0], retorno=[0] * (n + 1))] + validos[1:])
        cod, texto = _codigo(lambda: SO.lote(cx, alvo, arq))
        g.testa("lote com uma recusa (retornos a menos ou a mais): USO e nada gravado",
                cod == U and A.gravados() == [] and sd in texto, f"{cod.name} {texto[-200:]}")
        # Sem a recusa conjunta, as válidas seriam gravadas: prova com o registro individual
        # sem o tudo-ou-nada (uma gravação por sondagem aceita).
        A.limpa()
        cx = A.contexto(_com_relacoes)
        originais = SO.prepara

        def prepara_isolada(*a, **k):
            try:
                p = originais(*a, **k)
            except Exception:
                raise
            SO.grava(cx, F.le_fonte(cx, A.d, alvo), [p])
            return p
        SO.prepara = prepara_isolada
        try:
            _codigo(lambda: SO.lote(cx, alvo, arq))
        finally:
            SO.prepara = originais
        g.testa("com a gravação por sondagem, sem o tudo ou nada, o caso falharia",
                A.gravados() != [], f"{A.gravados()}")

        # Uso: --lote com id de sondagem ou opção individual; sem id nem --folha nem --lote.
        A.limpa()
        cx = A.contexto(_com_relacoes)
        arq = preenche(validos)
        cod, texto = _codigo(lambda: SO.sonda(cx, alvo, sd, lote_=arq))
        g.testa(f"--lote com {SDN} sai com USO, nada gravado",
                cod == U and SDN in texto and A.gravados() == [], f"{cod.name} {texto}")
        cod, texto = _codigo(lambda: SO.sonda(cx, alvo, None, retornos=[1], lote_=arq))
        g.testa("--lote com --retorno sai com USO, nada gravado",
                cod == U and "--retorno" in texto and A.gravados() == [], f"{cod.name}")
        cod, _ = _desligada(SO, "recusa_lote_com_individual", lambda *a, **k: None,
                            lambda: SO.sonda(cx, alvo, sd, lote_=arq))
        A.limpa()
        cx = A.contexto(_com_relacoes)
        g.testa(f"com a recusa do lote com {SDN} desligada, o caso falharia", cod != U,
                f"{cod}")
        cod, texto = _codigo(lambda: SO.sonda(cx, alvo, None))
        g.testa(f"sigla sem {SDN}, --folha nem --lote sai com USO, nomeando os três",
                cod == U and all(x in texto for x in (SDN, "--folha", "--lote")),
                f"{cod.name} {texto}")
        A.limpa()
