"""Autoteste da fonte, da geração, das sondagens e da flexão (alternativa B).

Cada defeito é injetado numa cópia em memória da fonte de uma base (`fontes.py`), do
arquivo de exceções ou num diretório temporário (registro de sondagem, gravação), nunca na
pasta corrente. A base de cada caso é escolhida pela estrutura da fonte.
"""

import contextlib
import copy
import io
import json
import pathlib
import re
import tempfile
import tomllib

from ..dominio.controle_terminologico import MARCADOR_DOI
from ..dominio.expressoes import I_EB
from ..dominio.fontes import I_BD
from ..dominio.questoes import I_FCT
from ..dominio.revocacao import CATEGORIAS_MINIMAS, I_DEGRAU_P, I_DEGRAU_R
from ..dominio.sementes import I_SE
from ..adaptadores import I_EX
from .. import adaptadores as A
from ..config import RAIZ as C_RAIZ, Configuracao
from ..dados import (problemas_citacoes_execucoes,
                     problemas_citacoes_sondagens)
from ..erros import ErroRSL
from ..dominio.termos import (Indecidivel, le_excecoes, orfas, plural_por_regra,
                              selo_do_quadro)
from ..adaptadores import (da_base, _ensaio_derivacoes, _ensaio_flexoes, gera, gera_base,
                           imprime_sondagem, inicia, le_fonte, problemas_igualdade,
                           variantes_previstas)
from ..saida import Saida
from .. import dados as DA
from . import acoes_de, ident
from ..adaptadores import pasta as F
from ..adaptadores import capacidades as CA
from ..adaptadores import composicao as CO
from ..adaptadores import composicao as PC
from ..adaptadores import inicio as IN
from ..adaptadores import procedimento as PR
from .. import sondagens as SO
from ..sondagens import registra, problemas_sondagens_registradas
from .dado_protocolo import sem_exclusao
from .fontes import (base_com, com_arquivos, com_fonte, contexto_com_exclusao,
                     contexto_com_exclusao_e_negacao, divide, fonte_de, registro_com_sondagem,
                     resultado_sintetico, selado, sem_negacao, textos_de)

P, U, DADOS = Saida.PROTOCOLO_ILEGIVEL, Saida.USO, Saida.DADOS


def _codigo(funcao):
    """(código, texto) de uma chamada, com a saída padrão recolhida."""
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            r = funcao()
    except ErroRSL as e:
        return Saida(e.codigo), str(e)
    cod = r if isinstance(r, Saida) else Saida.OK
    return cod, out.getvalue()


def _desligada(modulo, nome, substituta, funcao):
    """(código, texto) de `funcao` com a validação `modulo.nome` trocada por `substituta`.
    Exceção que não é do pacote também conta como o caso não reprovar como devia: vem
    com código None e o texto da exceção."""
    original = getattr(modulo, nome)
    setattr(modulo, nome, substituta)
    try:
        return _codigo(funcao)
    except Exception as e:  # noqa: BLE001 — sem a validação, o leitor pode quebrar adiante
        return None, f"{type(e).__name__}: {e}"
    finally:
        setattr(modulo, nome, original)


def _nada(*_a, **_k):
    return None


def _pelo_parser(argv):
    """(Namespace, saída) do parser real para `argv`; recusa do parser vira (None, saída)."""
    from ..__main__ import _parser                                  # noqa: PLC0415
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            return _parser()[0].parse_args(argv), out.getvalue()
        except SystemExit:
            return None, out.getvalue()


def _registro_capturado(cx, sigla, sd, n, k):
    """O texto gravado da consulta `k` (índice 0) pelo registro de `sd` sobre a fonte em
    memória de `cx`, com a gravação no destino em memória: nada se grava em disco. None se o
    registro não gravou."""
    d = cx.protocolo()
    # `lidos` recomeça: o texto que um registro anterior gravou na mesma fonte, e que o
    # contexto copiado guarda como lido, não é o ponto de partida deste.
    cx = com_arquivos(cx, sigla, textos_de(fonte_de(cx, d, sigla)))._copia(lidos={})
    le_fonte(cx, d, sigla)
    cx = cx.com_destino_em_memoria()
    antes = cx._destino.get(("fonte", sigla, "sondagens"))
    _codigo(lambda: registra(cx, sigla, sd, [1] * n, 1, "2026-01-01T10:00",
                             saida=lambda *_: None))
    gravado = cx._destino.get(("fonte", sigla, "sondagens"))
    if gravado is None or gravado == antes:
        return None
    resultados = F.le_bloco(gravado, "autoteste")[1]
    r = next((x for x in resultados if x["sondagem"] == sd), None)
    return r["consultas"][k]["texto"] if r else None


def _com_config(ctx, **valores):
    cfg = ctx.config
    for chave, valor in valores.items():
        cfg = Configuracao(cfg.com(chave, valor), cfg.arquivo)
    return ctx.com_config(cfg)


# ------------------------------------------------------------------------ fonte
def _no_disco(ctx, d, condicao=lambda x: True):
    """Sigla da primeira base lida do disco (sem cópia em memória, como o lastro sintético)
    cuja fonte satisfaz `condicao`; None se nenhuma."""
    return base_com(ctx, d, condicao) if not ctx._fontes else next(
        (b["sigla"] for b in d["bases"] if b["sigla"] not in ctx._fontes
         and condicao(fonte_de(ctx, d, b["sigla"]))), None)


def _copia_da_pasta(ctx, sigla, tmp):
    """Contexto com `[execucao] buscas` numa cópia, em `tmp`, da pasta da base `sigla`
    lida do disco; as demais bases não existem na cópia."""
    import shutil                                                    # noqa: PLC0415
    shutil.copytree(C_RAIZ / ctx.config.busca(sigla), pathlib.Path(tmp) / sigla)
    return _com_config(ctx, **{"execucao.buscas": f"{tmp}/{{sigla}}"})


def fonte(ctx, g):
    d = ctx.protocolo()
    alvo = base_com(ctx, d, lambda x: bool(x.get("sondagens"))
                    and any(s.get("sondagem") for s in x["sintaxe"]))
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma base com sondagem declarada")
        return
    dado0 = fonte_de(ctx, d, alvo)

    def caso(nome, mutar=None, trechos=(), codigo=P, desliga=None, cx=None):
        """O defeito reprova com `codigo` e os `trechos`; com a validação `desliga` da
        leitura da fonte (`pasta.py`; nome, ou (nome, substituta)) desligada, o mesmo caso
        falharia."""
        if cx is None:
            dado = copy.deepcopy(dado0)
            if mutar:
                mutar(dado)
            if dado == dado0:
                g.falha(f"mutação não aplicada: {nome}")
                return
            cx = com_fonte(ctx, alvo, dado)
        trechos = (trechos,) if isinstance(trechos, str) else trechos

        def reprova(cod, texto):
            return cod == codigo and all(x in texto for x in trechos)
        cod, texto = _codigo(lambda: le_fonte(cx, d, alvo))
        faltam = [x for x in trechos if x not in texto]
        g.testa(f"reprovou ({codigo.name}): {nome} [{alvo}]", reprova(cod, texto),
                f"{cod.name}, faltou {faltam} — {texto[-160:]}")
        if desliga is None:
            return
        funcao, substituta = desliga if isinstance(desliga, tuple) else (desliga, _nada)
        # `elemento_existente` e `_forma_do_texto` são chamados de dentro de `capacidades`;
        # as demais validações, de dentro de `pasta`.
        modulo = CA if funcao in ("elemento_existente", "_forma_do_texto") else F
        cod2, texto2 = _desligada(modulo, funcao, substituta, lambda: le_fonte(cx, d, alvo))
        g.testa(f"com `{funcao}` desligada, o caso falharia: {nome} [{alvo}]",
                not reprova(cod2, texto2), f"{cod2} — {texto2[-160:]}")

    # Campo fora do esquema da [cobertura]: reprova como campo desconhecido, pela regra geral
    # do esquema, e não é lido em silêncio.
    caso("campo fora do esquema na [cobertura]",
         lambda x: x["cobertura"].__setitem__("campo_alheio", "x"),
         trechos=("campo desconhecido", "'campo_alheio'"), desliga="valida_esquema")

    # Adaptador: capacidade desconhecida, elemento inexistente, estado transcrito.
    elemento0 = dado0["sintaxe"][0]["elemento"]
    caso("capacidade desconhecida no [adaptador]",
         lambda x: x["adaptador"].__setitem__("sinonimos", {"elemento": elemento0}),
         trechos=("desconhecido", "sinonimos"))
    cap0 = next(iter(dado0["adaptador"]), None)
    if cap0:
        caso("capacidade com elemento inexistente",
             lambda x: x["adaptador"][cap0].__setitem__(
                 "elemento", "Elemento inventado pelo autoteste"),
             trechos=(cap0, "Elemento inventado pelo autoteste", "não existe"),
             desliga="elemento_existente")
        caso("capacidade com estado transcrito",
             lambda x: x["adaptador"][cap0].__setitem__("estado", A.ESTADO_MEDIDO),
             trechos=(cap0, "campo calculado `estado`", "calculado"),
             desliga="valida_esquema")
        caso("capacidade sem elemento",
             lambda x: x["adaptador"][cap0].pop("elemento"),
             trechos=(cap0, "`elemento`"), desliga="valida_esquema")
    else:
        g.falha("mutação não aplicada: base sem capacidade declarada")
    caso("classe de derivação fora do domínio",
         lambda x: x["cobertura"].__setitem__("derivacoes", ["flexao"]),
         trechos=("flexao", "fora do domínio"))
    dado_c = copy.deepcopy(dado0)
    dado_c["cobertura"]["derivacoes"] = list(
        dict.fromkeys(list(dado_c["cobertura"].get("derivacoes") or [])
                      + [A.DERIVACAO_MORFOLOGIA, A.DERIVACAO_PADRAO]))
    cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, dado_c), d, alvo))
    g.testa(f"classes `morfologia` e `padrao` são admitidas [{alvo}]",
            cod == Saida.OK, f"{cod.name} {texto[-120:]}")
    sem_radical = base_com(ctx, d, lambda x: not x.get("radical"))
    if sem_radical:
        for classes in ([A.DERIVACAO_PADRAO], []):
            dado_s = fonte_de(ctx, d, sem_radical)
            dado_s["cobertura"]["derivacoes"] = list(classes)
            _, comp_s, _ = gera_base(com_fonte(ctx, sem_radical, dado_s), d, sem_radical)
            g.testa(f"classes {classes or 'nenhuma'} governam o adaptador [{sem_radical}]",
                    comp_s.classes == set(classes)
                    and (classes or not comp_s.flexoes),
                    f"classes {sorted(comp_s.classes)}, {len(comp_s.flexoes)} forma(s) de número")
    else:
        g.falha("mutação não aplicada: base sem radical para testar classes")

    # Redução: a forma derivada de um termo reduzido não entra na string da base.
    fid_red = ident(I_FCT, 3)
    alvo_red = base_com(ctx, d, lambda x: "pt" in x["cobertura"]["idiomas"].get(fid_red, []))
    if fid_red in d["strings"] and alvo_red:
        d_red = copy.deepcopy(d)
        termo_red = "práticas autotestes"
        d_red["strings"][fid_red]["literais"].append(termo_red)
        tabela_red = next(f for f in d_red["tabelas"] if f["id"] == fid_red)
        tabela_red["linhas"]["pt"]["livre"].append(termo_red)
        dado_red = fonte_de(ctx, d, alvo_red)
        dado_red["cobertura"]["derivacoes"] = list(dict.fromkeys(
            list(dado_red["cobertura"].get("derivacoes") or []) + [A.DERIVACAO_SINGULAR]))
        # A redução é do termo, no arquivo de termos: a tabela do termo traz a base e o motivo.
        ctx_red = ctx.com_termos(
            ctx.texto_termos.rstrip("\n") + f'\n\n[[termos]]\nfaceta = "{fid_red}"\n'
            f'idioma = "pt"\ntermo = "{termo_red}"\n'
            f'reducao = {{ {alvo_red} = "redução desta base" }}\n')
        _, comp_red, _ = gera_base(com_fonte(ctx_red, alvo_red, dado_red), d_red, alvo_red)
        g.testa(f"variante de termo reduzido não entra na string da base [{alvo_red}]",
                "prática autoteste" not in comp_red.strings[fid_red]["termos"],
                f"{comp_red.strings[fid_red]['termos'][-3:]}")
    else:
        g.falha(f"mutação não aplicada: base com {fid_red} em pt para testar a redução")

    # Capacidade não verificada: lida e não aplicada (o estado é calculado do elemento).
    nv = next(((b["sigla"], c, x) for b in d["bases"]
               for c, x in le_fonte(ctx, d, b["sigla"])["capacidades"].items()
               if x["situacao"] == A.SITUACAO_NAO_VERIFICADO), None)
    if nv:
        sigla_nv, cap_nv, x_nv = nv
        g.testa(f"capacidade de elemento não verificado é lida com estado calculado "
                f"`nao_verificado` [{sigla_nv}: {cap_nv}]",
                x_nv["estado"] == A.ESTADO_NAO_VERIFICADO, f"{x_nv}")
    else:
        g.nao_executa("capacidade de elemento não verificado: nenhuma na base corrente",
                      quantos=1)

    # Situação de elemento e regra: calculada com sondagem, declarada sem ela.
    i_sd = next(k for k, s in enumerate(dado0["sintaxe"]) if s.get("sondagem"))
    i_dec = next(k for k, s in enumerate(dado0["sintaxe"]) if not s.get("sondagem"))
    outra = next(b["id"] for b in d["bases"] if b["sigla"] != alvo)
    categoria = dado0["sintaxe"][0]["categoria"]
    criterio_sem = next((k for k, c in enumerate(dado0["criterios"])
                         if c["destino"] not in A.DESTINOS_COM_CLAUSULA), 0)
    k_inc = next(i for i, x in enumerate(dado0["sondagens"][0]["leituras"])
                 if x["estado"] == A.SITUACAO_NAO_VERIFICADO)

    caso("situação fora do domínio",
         lambda x: x["sintaxe"][i_dec].update(situacao="medido"), trechos="fora do domínio",
         desliga="valida_esquema")
    caso("campo desconhecido", lambda x: x["cobertura"].update(plurais="explícito"),
         trechos="campo desconhecido", desliga="valida_esquema")
    caso("modelo de DOI sem o marcador {doi}",
         lambda x: x["composicao"].update(doi="DO="),
         trechos=("composicao", "doi", MARCADOR_DOI), desliga="_marcador_do_doi")
    caso("categoria esquecida",
         lambda x: x.update(sintaxe=[s for s in x["sintaxe"] if s["categoria"] != categoria]),
         trechos=categoria, desliga="_categorias_minimas")
    caso("situação transcrita no elemento com sondagem",
         lambda x: x["sintaxe"][i_sd].update(situacao=A.SITUACAO_MEDICAO),
         trechos=(dado0["sintaxe"][i_sd]["elemento"], "calculada do resultado"),
         desliga="_situacao_transcrita")
    caso("medição declarada sem sondagem",
         lambda x: x["sintaxe"][i_dec].update(situacao=A.SITUACAO_MEDICAO),
         trechos=(dado0["sintaxe"][i_dec]["elemento"], "medição só existe por resultado"),
         desliga="_medicao_declarada")
    caso("citação declarada no elemento (campo calculado)",
         lambda x: x["sintaxe"][i_sd].update(citacao=f"{outra}/autoteste"),
         trechos=("campo calculado `citacao`",), desliga="valida_esquema")
    caso("elemento sem sondagem nem situação",
         lambda x: x["sintaxe"][i_dec].pop("situacao"),
         trechos=(dado0["sintaxe"][i_dec]["elemento"], "sem `sondagem` nem `situacao`"))
    caso("não verificado declarado sem motivo",
         lambda x: (x["sintaxe"][i_dec].update(situacao=A.SITUACAO_NAO_VERIFICADO),
                    x["sintaxe"][i_dec].pop("sem_sondagem", None)),
         trechos="sem `sondagem` nem `sem_sondagem`", desliga="_motivo_do_nao_verificado")
    caso("situação documental sem fonte",
         lambda x: (x["sintaxe"][i_dec].update(situacao="oficial"),
                    x["sintaxe"][i_dec].pop("fonte", None)),
         trechos=(dado0["sintaxe"][i_dec]["elemento"], "sem `fonte`"),
         desliga="_fonte_da_situacao")
    caso("filtro na consulta sem cláusula",
         lambda x: (x["criterios"][criterio_sem].update(destino="consulta"),
                    x["criterios"][criterio_sem].pop("clausula", None)),
         trechos="`clausula`", desliga="_clausula_do_filtro")
    # A cláusula vem de um critério que já a declara: a da base-alvo ou, se ela não tem
    # nenhum, a da primeira base da tabela que tenha. Sem nenhuma, o caso não executa.
    def tem_clausula(x):
        return any(c["destino"] in A.DESTINOS_COM_CLAUSULA for c in x.get("criterios", []))

    com_clausula = alvo if tem_clausula(dado0) else base_com(ctx, d, tem_clausula)
    if com_clausula is None:
        g.nao_executa("cláusula com conector na borda: nenhuma base com critério de "
                      "destino " + " ou ".join(A.DESTINOS_COM_CLAUSULA), quantos=1)
    else:
        dado_c = fonte_de(ctx, d, com_clausula)
        k = next(i for i, c in enumerate(dado_c["criterios"])
                 if c["destino"] in A.DESTINOS_COM_CLAUSULA)
        dado_c["criterios"][k]["clausula"] = "AND " + dado_c["criterios"][k]["clausula"]
        cx = com_fonte(ctx, com_clausula, dado_c)
        cod, texto = _codigo(lambda: le_fonte(cx, d, com_clausula))
        g.testa(f"reprovou ({P.name}): cláusula com conector na borda [{com_clausula}]",
                cod == P and "conector na borda" in texto, f"{cod.name} — {texto[-160:]}")
        cod, texto = _desligada(F, "_conector_na_borda", _nada,
                                lambda: le_fonte(cx, d, com_clausula))
        g.testa(f"com `_conector_na_borda` desligada, o caso falharia: cláusula com conector "
                f"na borda [{com_clausula}]",
                not (cod == P and "conector na borda" in texto), f"{cod} — {texto[-160:]}")
    # Destino `local`: só no critério de intervalo temporal do protocolo.
    ids_recorte = {x["id"] for x in d["criterios"]
                   if x["dimensao"] == ctx.config.valor("conferencia.dimensao_recorte")}
    k_rec = next((k for k, c in enumerate(dado0["criterios"])
                  if set(c["ids"]) <= ids_recorte
                  and c["destino"] != A.DESTINO_LOCAL), None)
    if k_rec is None:
        k_rec = next((k for k, c in enumerate(dado0["criterios"])
                      if set(c["ids"]) <= ids_recorte), None)
    if k_rec is None:
        g.falha("mutação não aplicada: base sem critério de intervalo temporal")
    else:
        dado_l = copy.deepcopy(dado0)
        dado_l["criterios"][k_rec]["destino"] = A.DESTINO_LOCAL
        dado_l["criterios"][k_rec].pop("clausula", None)
        cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, dado_l), d, alvo))
        g.testa(f"recorte com destino `local` é aceito [{alvo}]", cod == Saida.OK,
                f"{cod.name} — {texto[-160:]}")
    k_fora = next((k for k, c in enumerate(dado0["criterios"])
                   if not set(c["ids"]) <= ids_recorte), None)
    if k_fora is None:
        g.falha("mutação não aplicada: base sem critério fora do intervalo temporal")
    else:
        caso("destino `local` em critério fora do intervalo temporal",
             lambda x: (x["criterios"][k_fora].update(destino=A.DESTINO_LOCAL),
                        x["criterios"][k_fora].pop("clausula", None)),
             trechos=("/".join(dado0["criterios"][k_fora]["ids"]), A.DESTINO_LOCAL,
                      "intervalo temporal"),
             desliga="_local_do_recorte")

    prosa = A.T_PROSA.chave
    obrig = A.PROSA_OBRIGATORIA

    def na_prosa(campo, texto):
        return lambda x: x[prosa].__setitem__(campo, texto)
    caso("campo de `[prosa]` de nome errado", na_prosa("variante", "x\n"),
         trechos=("variante", "admitidos"), desliga="valida_esquema")
    caso(f"falta `[prosa] {obrig}`", lambda x: x[prosa].pop(obrig),
         trechos=f"`{obrig}`", desliga="valida_esquema")
    caso("título que quebra o esqueleto", na_prosa(obrig, "Texto.\n## Passos\n"),
         trechos=(f"[{prosa}].{obrig}", "linha 2"), desliga=("_valida_prosa", lambda prosa, doc: prosa))
    caso("título de nível 4 em `[prosa]`", na_prosa(obrig, "#### Passo\n"),
         trechos=(f"[{prosa}].{obrig}", "linha 1"), desliga=("_valida_prosa", lambda prosa, doc: prosa))
    caso("título de nível 6 em `[prosa]`", na_prosa(obrig, "Texto.\n###### Passo\n"),
         trechos=(f"[{prosa}].{obrig}", "linha 2"), desliga=("_valida_prosa", lambda prosa, doc: prosa))
    _variantes_da_fonte(ctx, g, d, alvo, dado0, caso)
    caso("linha `- Execução:` em campo de `[prosa]`",
         na_prosa(obrig, f"{A.LINHA_EXECUCAO} única\n"),
         trechos=(f"[{prosa}].{obrig}", A.LINHA_EXECUCAO), desliga=("_valida_prosa", lambda prosa, doc: prosa))
    caso("marca PENDENTE lista todas as ocorrências",
         lambda x: (x["cobertura"].update(teto=A.PENDENTE),
                    x["composicao"].update(aspas=A.PENDENTE),
                    x[prosa].update({obrig: f"Texto.\n{A.PENDENTE}\n"})),
         trechos=("3 marca(s)", f"{prosa}.{obrig}:2", A.arquivo("estrategia")),
         desliga=("pendentes", lambda dado: []))
    caso("sondagem que lista elemento inexistente",
         lambda x: x["sondagens"][0]["elementos"].append("Elemento inventado pelo autoteste"),
         trechos="Elemento inventado pelo autoteste", desliga="_elementos_da_sondagem")
    caso("sondagem sem leitura inconclusiva",
         lambda x: x["sondagens"][0]["leituras"][k_inc].update(
             estado="inexistente"), trechos="inconclusiva",
         desliga="_leitura_inconclusiva")
    caso("sondagem sem consulta", lambda x: x["sondagens"][0].update(consultas=[]),
         trechos="exige ao menos 1", desliga="valida_esquema")

    def ciclo(x):
        a = x["sondagens"][0]
        b = copy.deepcopy(a)
        b["id"] = f"{A.I_SD.prefixo}{len(x['sondagens']) + 1}"
        b["depende_de"] = [a["id"]]
        b["elementos"] = []
        a["depende_de"] = [b["id"]]
        x["sondagens"].append(b)
    caso("ciclo em depende_de", ciclo, trechos="ciclo", desliga="_ciclo")

    # Pasta da base: arquivo editável ausente, tabela no arquivo errado, pasta ausente.
    pasta = ctx.config.busca(alvo)
    partes = divide(dado0)
    for papel in A.ARQUIVOS_EDITAVEIS:
        caso(f"arquivo editável ausente ({A.arquivo(papel)})",
             cx=com_arquivos(ctx, alvo, {**partes, papel: None}),
             trechos=(f"{pasta}/{A.arquivo(papel)}",))
    com_criterio = dict(partes, adaptador=dict(partes["adaptador"],
                                               criterios=partes["estrategia"]["criterios"]))
    caso("critério no adaptador.toml", cx=com_arquivos(ctx, alvo, com_criterio),
         trechos=("[[criterios]]", A.arquivo("adaptador"), f"pertence a "
                                                           f"{A.arquivo('estrategia')}"),
         desliga="tabela_no_arquivo")
    nota_fora = dict(partes, estrategia=dict(partes["estrategia"], prosa=dict(
        partes["estrategia"].get(prosa, {}), notas_sintaxe="Nota no lugar errado.\n")))
    caso("`[prosa] notas_sintaxe` na estratégia", cx=com_arquivos(ctx, alvo, nota_fora),
         trechos=("notas_sintaxe", f"pertence a {A.arquivo('adaptador')}"),
         desliga="tabela_no_arquivo")
    with tempfile.TemporaryDirectory() as tmp:
        cx = _com_config(ctx, **{"execucao.buscas": f"{tmp}/{{sigla}}"})
        cod, texto = _codigo(lambda: le_fonte(cx, d, alvo))
        g.testa(f"pasta da base ausente reprova, nomeando a base e o caminho [{alvo}]",
                cod == P and f"{tmp}/{alvo}" in texto and alvo in texto,
                f"{cod.name} {texto[-160:]}")

    # Pasta fechada (documentos validar): cópia esquecida na pasta da base e pasta de tipo
    # ao lado das pastas das bases.
    from .. import coerencia as CO                                   # noqa: PLC0415
    esquecida = f"{pasta}/estrategia_antiga.toml"
    cx = com_arquivos(ctx, alvo, partes, estranhos=[esquecida])
    ach = [str(x) for x in CO.problemas_pastas(cx, d) if esquecida in str(x)]
    g.testa(f"cópia esquecida na pasta da base reprova, nomeando o arquivo [{alvo}]",
            bool(ach) and ach[0].startswith(f"{alvo}:"), f"{ach[:1]}")
    original = CO.fora_da_pasta
    CO.fora_da_pasta = lambda *a: []
    try:
        ach = [str(x) for x in CO.problemas_pastas(cx, d) if esquecida in str(x)]
    finally:
        CO.fora_da_pasta = original
    g.testa("com `fora_da_pasta` desligada, o caso da cópia esquecida falharia", not ach,
            f"{ach[:1]}")
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        for b in d["bases"]:
            (raiz / b["sigla"]).mkdir()
        cx = _com_config(ctx, **{"execucao.buscas": f"{tmp}/{{sigla}}"})
        limpa = [str(x) for x in CO.problemas_pastas(cx, d)]
        (raiz / "adaptadores").mkdir()
        (raiz / "adaptadores" / f"adaptador_{alvo}.toml").write_text("x = 1\n")
        suja = [str(x) for x in CO.problemas_pastas(cx, d) if "adaptadores" in str(x)]
        g.testa("pasta `adaptadores/` ao lado das pastas das bases reprova, nomeando a pasta",
                not limpa and bool(suja) and "não corresponde a base do protocolo" in suja[0],
                f"{limpa[:1]} {suja[:1]}")

    # Início de base nova: recusado fora do protocolo e com pasta existente; cria a pasta
    # com os três arquivos editáveis, sem o procedimento.
    cod, texto = _codigo(lambda: inicia(ctx, "base-inexistente-autoteste"))
    g.testa("`base iniciar` recusa base fora do protocolo", cod == U, texto[-120:])
    # Contraprova: com a recusa desligada, a chamada não para na recusa de escopo (segue até
    # falhar adiante, ou gravar na pasta apontada pela configuração temporária).
    with tempfile.TemporaryDirectory() as tmp:
        cx = _com_config(ctx, **{"execucao.buscas": f"{tmp}/{{sigla}}"})
        cod, texto = _desligada(IN, "_base_no_protocolo", _nada,
                                lambda: inicia(cx, "base-inexistente-autoteste",
                                               saida=lambda *_: None))
    g.testa("com `_base_no_protocolo` desligada, o caso falharia: `iniciar` de base fora do "
            "protocolo", cod != U, f"{cod} — {texto[-120:]}")
    with tempfile.TemporaryDirectory() as tmp:
        cx = _com_config(ctx, **{"execucao.buscas": f"{tmp}/{{sigla}}"})
        criada = pathlib.Path(tmp) / alvo
        cod_plano, texto_plano = _codigo(lambda: inicia(cx, alvo, gravar=False))
        g.testa(f"`buscas iniciar --base {alvo}` sem --gravar mostra o plano e não cria a "
                f"pasta [{alvo}]",
                cod_plano == Saida.OK and not criada.exists()
                and "nada foi criado" in texto_plano, f"{cod_plano.name} {texto_plano[-120:]}")
        cod, texto = _codigo(lambda: inicia(cx, alvo))
        nomes = sorted(x.name for x in criada.iterdir()) if criada.is_dir() else []
        cod2, texto2 = _codigo(lambda: le_fonte(cx, d, alvo))
        lidos = {papel: tomllib.loads((criada / A.arquivo(papel)).read_text(encoding="utf-8"))
                 for papel in A.ARQUIVOS_EDITAVEIS} if criada.is_dir() else {}
        sementes = [x["doi"] for x in d["sementes"] if alvo in x["bases"]]
        g.testa(f"`base iniciar` cria a pasta com os três arquivos editáveis, sem "
                f"o procedimento, e a base reprova pela marca [{alvo}]",
                cod == Saida.OK and nomes == sorted(A.arquivo(p_) for p_ in
                                                     A.ARQUIVOS_EDITAVEIS)
                and cod2 == P and A.PENDENTE in texto2, f"{cod.name} {nomes} {texto2[-120:]}")
        if lidos:
            adapt, sond, estr = (lidos[p_] for p_ in A.ARQUIVOS_EDITAVEIS)
            g.testa(f"o que vem em cada arquivo: um elemento por categoria mínima com sondagem "
                    f"{A.PENDENTE}, as capacidades com elemento {A.PENDENTE}, sondagens sem "
                    f"roteiro nem bloco, um critério por critério do protocolo e uma semente "
                    f"por semente da base [{alvo}]",
                    [x["categoria"] for x in adapt["sintaxe"]] == list(CATEGORIAS_MINIMAS)
                    and all(x["sondagem"] == A.PENDENTE for x in adapt["sintaxe"])
                    and all(x["elemento"] == A.PENDENTE for x in adapt["adaptador"].values())
                    and sond == {}
                    and A.BLOCO_RESULTADOS_INICIO not in (criada / A.arquivo("sondagens"))
                    .read_text(encoding="utf-8")
                    and len(estr["criterios"]) == len(d["criterios"])
                    and estr["cobertura"]["plural"] == A.PLURAL_EXPLICITO
                    and [x["doi"] for x in estr.get("sementes", [])] == sementes
                    and estr[prosa] == {obrig: A.PENDENTE},
                    f"{sorted(adapt)} {sond} {sorted(estr)}")
        else:
            g.falha(f"`base iniciar` não criou a pasta [{alvo}]")
        cod3, texto3 = _codigo(lambda: inicia(cx, alvo))
        g.testa(f"`base iniciar` recusa a pasta já existente [{alvo}]",
                cod3 == U and "já existe" in texto3 and f"{tmp}/{alvo}" in texto3,
                texto3[-120:])
        # Contraprova da pasta existente: numa pasta existente e vazia apontada pela
        # configuração, desligada a recusa, a criação a substitui e grava os três arquivos.
        with tempfile.TemporaryDirectory() as tmp2:
            cx4 = _com_config(ctx, **{"execucao.buscas": f"{tmp2}/{{sigla}}"})
            existente = pathlib.Path(tmp2) / alvo
            existente.mkdir(parents=True)
            cod4, texto4 = _desligada(IN, "_fonte_inexistente", _nada,
                                      lambda: inicia(cx4, alvo, saida=lambda *_: None))
            escritos = sorted(x.name for x in existente.iterdir())
        g.testa(f"com `_fonte_inexistente` desligada, o caso falharia: `iniciar` "
                f"sobrescreveria a pasta existente [{alvo}]",
                cod4 == Saida.OK and escritos == sorted(A.arquivo(p_)
                                                        for p_ in A.ARQUIVOS_EDITAVEIS),
                f"{cod4} {escritos}")


    # Negação é capacidade declarada na sintaxe, com operador, campo e forma na composição.
    # A base sem negação é construída (`sem_negacao`), e não procurada no projeto.
    base_neg = base_com(ctx, d, lambda x: True)
    if base_neg is None:
        g.falha("mutação não aplicada: nenhuma base com fonte")
    else:
        dado_n = sem_negacao(fonte_de(ctx, d, base_neg))
        el_neg = "Negação por AND NOT no campo TITLE-ABS-KEY"
        neg_of = {"operador": "AND NOT", "campo": "TITLE-ABS-KEY", "forma": "envolve"}

        def com_negacao(dado, situacao, elemento=el_neg):
            dado["sintaxe"].append(
                {"elemento": elemento, "categoria": "negacao", "situacao": situacao,
                 **({"fonte": "https://exemplo/autoteste"} if situacao == "oficial"
                    else {"sem_sondagem": "autoteste"})})
            dado["composicao"]["negacao"] = dict(neg_of)

        dado_of = copy.deepcopy(dado_n)
        com_negacao(dado_of, "oficial")
        cx_of = com_fonte(ctx, base_neg, dado_of)
        cod, texto = _codigo(lambda: le_fonte(cx_of, d, base_neg))
        fonte_of = le_fonte(cx_of, d, base_neg) if cod == Saida.OK else {}
        cap_of = (fonte_of.get("capacidades") or {}).get("negacao") or {}
        g.testa(f"negação oficial: capacidade documentada com o elemento declarado "
                f"[{base_neg}]",
                cod == Saida.OK and cap_of.get("estado") == A.ESTADO_DOCUMENTADO
                and cap_of.get("elemento") == el_neg
                and fonte_of.get("negacao") == neg_of
                and fonte_of["dado"]["adaptador"]["negacao"]["elemento"] == el_neg,
                f"{cod.name} {cap_of} {texto[-120:]}")
        dado_nv = copy.deepcopy(dado_n)
        el_nv = "Negação por prefixo - no ERIC"
        com_negacao(dado_nv, "nao_verificado", el_nv)
        dado_nv["composicao"]["negacao"] = {"operador": "-", "campo": "title:",
                                            "forma": "prefixa"}
        cx_nv = com_fonte(ctx, base_neg, dado_nv)
        cod, texto = _codigo(lambda: le_fonte(cx_nv, d, base_neg))
        fonte_nv = le_fonte(cx_nv, d, base_neg) if cod == Saida.OK else {}
        cap_nv = (fonte_nv.get("capacidades") or {}).get("negacao") or {}
        g.testa(f"negação sem verificação: capacidade não verificada [{base_neg}]",
                cod == Saida.OK and cap_nv.get("estado") == A.ESTADO_NAO_VERIFICADO
                and cap_nv.get("elemento") == el_nv, f"{cod.name} {cap_nv} {texto[-120:]}")
        dado_ex = copy.deepcopy(dado_n)
        com_negacao(dado_ex, "oficial")
        dado_ex["composicao"]["negacao"]["operador"] = "EXCEPT"
        cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, base_neg, dado_ex), d, base_neg))
        g.testa(f"operador de negação fora do domínio reprova nomeando base e valor "
                f"[{base_neg}]",
                cod == P and base_neg in texto and "EXCEPT" in texto
                and "negacao" in texto, f"{cod.name} {texto[-160:]}")


# ------------------------------------------------------------------------ citação da semente
def citacao_por_doi(ctx, g):
    """A fonte cita semente pelo DOI, não pelo `id`: a renumeração das sementes leva cada
    observação e cada marcador ao `id` novo; e cada defeito da citação (tabela com `id`, DOI
    ausente, DOI de outra base, DOI repetido, `SEn` na prosa, marcador com DOI ausente)
    reprova, provando-se com a regra desligada."""
    d = ctx.protocolo()
    alvo = base_com(ctx, d, lambda x: bool(x.get("sementes")) and any(
        F.MARCADOR_SEMENTE.search(t) for t in (x.get("prosa") or {}).values()))
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma base cita semente pelo DOI na fonte")
        return
    dado0 = fonte_de(ctx, d, alvo)
    prosa0 = dado0.get(A.T_PROSA.chave) or {}
    campo, texto_prosa = next(
        ((n, t) for n, t in prosa0.items() if F.MARCADOR_SEMENTE.search(t)), (None, None))
    doi0 = F.normaliza(dado0["sementes"][0]["doi"])
    antigo = next(s["id"] for s in d["sementes"] if F.normaliza(s["doi"]) == doi0)

    def caso(nome, mutar=None, trechos=(), codigo=P, desliga=None):
        dado = copy.deepcopy(dado0)
        if mutar:
            mutar(dado)
        if dado == dado0:
            g.falha(f"mutação não aplicada: {nome}")
            return
        cx = com_fonte(ctx, alvo, dado)
        trechos_ = (trechos,) if isinstance(trechos, str) else trechos
        reprova = lambda cod, texto: (cod == codigo
                                      and all(x in texto for x in trechos_))
        cod, texto = _codigo(lambda: le_fonte(cx, d, alvo))
        g.testa(f"reprovou ({codigo.name}): {nome} [{alvo}]", reprova(cod, texto),
                f"{cod.name}, faltou {[x for x in trechos_ if x not in texto]} — "
                f"{texto[-160:]}")
        if desliga is None:
            return
        cod2, texto2 = _desligada(F, desliga, _nada, lambda: le_fonte(cx, d, alvo))
        g.testa(f"com `{desliga}` desligada, o caso falharia: {nome} [{alvo}]",
                not reprova(cod2, texto2), f"{cod2} — {texto2[-160:]}")

    # Renumerar todas as sementes numa cópia: a fonte não muda, e a saída acompanha o `id`
    # novo, na tabela da §5 e no marcador da prosa.
    desloc = 100
    d2 = copy.deepcopy(d)
    for s in d2["sementes"]:
        s["id"] = f"{I_SE.prefixo}{int(s['id'][len(I_SE.prefixo):]) + desloc}"
    mapa = {F.normaliza(s["doi"]): s["id"] for s in d2["sementes"]}
    _, _, texto = gera_base(com_fonte(ctx, alvo, dado0), d2, alvo)
    for s in dado0["sementes"]:
        doi = F.normaliza(s["doi"])
        novo = mapa[doi]
        velho = next(x["id"] for x in d["sementes"]
                     if F.normaliza(x["doi"]) == doi)
        linha = next((l for l in texto.splitlines() if l.startswith(f"| {novo} |")), "")
        g.testa(f"observação da semente {velho} acompanha a renumeração para {novo} [{alvo}]",
                bool(linha) and s["observacao"] in linha
                and texto.count(s["observacao"]) == 1 and f"| {velho} |" not in texto,
                f"{linha[:100]}")
    if texto_prosa:
        esperado = F.semente_no_texto(texto_prosa.strip("\n"), mapa)
        g.testa(f"marcador de `{campo}` é trocado pelo `id` novo na renumeração [{alvo}]",
                esperado in texto and not F.MARCADOR_SEMENTE.search(texto),
                f"{esperado[:100]}")

    # Defeitos da citação: tabela pelo `id` e DOIs que não resolvem na base.
    caso("campo fora do esquema em [[sementes]]",
         lambda x: x["sementes"][0].__setitem__("campo_alheio", "x"),
         trechos=("campo desconhecido", "campo_alheio"), desliga="valida_esquema")
    caso("DOI ausente do arquivo de sementes",
         lambda x: x["sementes"][0].__setitem__("doi", "10.9999/autoteste.nao.existe"),
         trechos=("10.9999/autoteste.nao.existe", "não está no arquivo de sementes"),
         desliga="sementes_da_fonte")
    outra = next(s for s in d["sementes"] if alvo not in s["bases"])
    caso("DOI de semente de outra base",
         lambda x: x["sementes"][0].__setitem__("doi", outra["doi"]),
         trechos=(outra["doi"], alvo, "`bases`"), desliga="sementes_da_fonte")
    caso("DOI repetido na fonte",
         lambda x: x["sementes"].append(copy.deepcopy(x["sementes"][0])),
         trechos=(dado0["sementes"][0]["doi"], "repetido"), desliga="sementes_da_fonte")

    # Defeitos da prosa: identificador por extenso e marcador com DOI ausente.
    if campo is None:
        g.nao_executa("prosa com marcador de semente: nenhuma base corrente", quantos=3)
        return
    caso("`SEn` por extenso na prosa",
         lambda x: x[A.T_PROSA.chave].__setitem__(campo, f"Ver {antigo}."),
         trechos=(campo, antigo, "por extenso"), desliga="semente_na_prosa")
    caso("marcador de semente com DOI ausente",
         lambda x: x[A.T_PROSA.chave].__setitem__(
             campo, "{semente:10.9999/autoteste.nao.existe}"),
         trechos=(campo, "10.9999/autoteste.nao.existe", "fora do arquivo de sementes"),
         desliga="semente_na_prosa")


# ------------------------------------------------------------------------ geração
def geracao(ctx, g):
    d = ctx.protocolo()
    executada = d["expressao_geral"]
    part = base_com(ctx, d, lambda x: x["execucao"]["forma"] == "particionada"
                    and isinstance(x["cobertura"]["teto"], int))
    if part is None:
        g.falha("mutação não aplicada: nenhuma base particionada com teto")
    else:
        dado0 = fonte_de(ctx, d, part)

        def com(mutar):
            x = copy.deepcopy(dado0)
            mutar(x)
            return com_fonte(ctx, part, x)

        # A partição se torna necessária por construção: o teto passa a ficar um caractere
        # abaixo da maior consulta gerada. Sem isso, o caso dependeria do comprimento
        # corrente das STRs, que pode caber no teto declarado.
        _, comp0, _ = gera_base(ctx, d, part)
        justo = max(len(c["texto"]) for e in comp0.expressoes.values()
                    for c in e["consultas"]) - 1

        def unica(x):
            x["execucao"].update(forma="unica")
            x["cobertura"]["teto"] = justo
        cod, texto, acoes = acoes_de(lambda: gera_base(com(unica), d, part))
        g.testa(f"forma única com partição necessária reprova [{part}]",
                cod == Saida.REPROVADO and 'forma = "unica"' in texto
                and any(f"corrigir a estratégia da base {part} em" in a
                        and "estrategia.toml" in a
                        and f"buscas gerar --base {part} --gravar" in a for a in acoes),
                f"{texto[-140:]} {acoes!r}")
        cod, texto, acoes = acoes_de(lambda: gera_base(com(
            lambda x: x["cobertura"].update(teto=50)), d, part))
        g.testa(f"âncoras acima do teto reprovam [{part}]",
                cod == Saida.REPROVADO and "âncoras" in texto
                and any(f"corrigir a estratégia da base {part} em" in a
                        and f"buscas gerar --base {part} --gravar" in a for a in acoes),
                f"{texto[-140:]} {acoes!r}")
        _, comp, _ = gera_base(ctx, d, part)
        cons = comp.expressoes[executada]["consultas"]
        teto = dado0["cobertura"]["teto"]
        maior = max(len(c["texto"]) for e in comp.expressoes.values() for c in e["consultas"])
        g.testa(f"partição respeita o teto e conserva os termos [{part}]",
                maior <= teto and len(cons) > 1, f"maior {maior}, teto {teto}")

    # Linha condicionada ao estatuto e derivada sem bloco.
    alvo = d["bases"][0]["sigla"]
    dado = fonte_de(ctx, d, alvo)
    fidel = [e for e in dado["execucao"]["expressoes"] if e["id"] != executada]
    for e in fidel:
        e["estatuto"] = "derivada"
    cx = com_fonte(ctx, alvo, dado)
    _, comp, texto = gera_base(cx, d, alvo)
    g.testa(f"sem expressão de fidelidade, sem a linha de fidelidade e sem linha de "
            f"sensibilidade [{alvo}]",
            "**Fidelidade:**" not in texto and "**Sensibilidade:**" not in texto,
            "linha de fidelidade presente")
    if fidel:
        dado_f = fonte_de(ctx, d, alvo)
        for e in dado_f["execucao"]["expressoes"]:
            if e["id"] == fidel[0]["id"]:
                e["estatuto"] = "fidelidade"
        _, comp_f, texto_f = gera_base(com_fonte(ctx, alvo, dado_f), d, alvo)
        g.testa(f"complementar com piloto de fidelidade declarado: linha de fidelidade e "
                f"bloco próprio [{alvo}]",
                "**Fidelidade:**" in texto_f and comp_f.expressoes[fidel[0]["id"]]["consultas"],
                "sem linha ou sem bloco")
    else:
        g.nao_executa("nenhuma complementar declarada na base", quantos=1)
    g.testa(f"expressão derivada sem bloco [{alvo}]",
            all(not comp.expressoes[e["id"]]["consultas"] for e in fidel))
    sem_prox = "estrategia_de_proximidade" not in dado[A.T_PROSA.chave]
    g.testa(f"subseção sem fonte não aparece [{alvo}]",
            not sem_prox or "### Estratégia de proximidade" not in texto)

    # Ensaio: variante do engine e forma de número, cada uma com a origem. A classe `padrao`
    # é acrescentada só na cópia; a fonte corrente não muda.
    dado_d = fonte_de(ctx, d, alvo)
    dado_d["cobertura"]["derivacoes"] = list(
        dict.fromkeys(list(dado_d["cobertura"].get("derivacoes") or [])
                      + [A.DERIVACAO_PADRAO]))
    _, comp_d, _ = gera_base(com_fonte(ctx, alvo, dado_d), d, alvo)
    linhas_d = _ensaio_derivacoes(comp_d)
    linhas_f = _ensaio_flexoes(comp_d)
    g.testa(f"ensaio mostra variante do engine com origem [{alvo}]",
            bool(comp_d.derivacoes) and any("padrão" in x for x in linhas_d),
            f"{linhas_d[:1] or 'sem variante'}")
    g.testa(f"ensaio mostra forma de número com origem [{alvo}]",
            any("(regra)" in x or "(exceção)" in x for x in linhas_f),
            f"{linhas_f[:1] or 'sem forma de número'}")

    # Enquanto o vocabulário controlado não está medido nem documentado, os blocos de busca
    # são livres (sem campo de descritor).
    eric = next((b["sigla"] for b in d["bases"]
                 if (le_fonte(ctx, d, b["sigla"])["capacidades"].get("vocabulario_controlado")
                     or {}).get("estado") not in (None, *A.ESTADOS_APLICAVEIS)), None)
    if eric:
        _, _, texto_eric = gera_base(ctx, d, eric)
        secao3 = texto_eric.split(A.ESQUELETO["s3"], 1)[1].split(A.ESQUELETO["s4"], 1)[0]
        g.testa(f"vocabulário controlado sem lastro: blocos livres, sem `descriptor:` [{eric}]",
                "descriptor:" not in secao3, "descriptor: presente na §3")
    else:
        g.nao_executa("blocos livres: nenhuma base com vocabulário controlado sem lastro",
                      quantos=1)

    # Capacidade não declarada: a composição usa campo, e a fonte sem `campo` reprova.
    alvo_campo = base_com(ctx, d, lambda x: any(c["campo"] for c in x["composicao"]["facetas"]))
    if alvo_campo:
        dado_x = fonte_de(ctx, d, alvo_campo)
        dado_x["adaptador"].pop("campo", None)
        cod, texto = _codigo(lambda: gera_base(com_fonte(ctx, alvo_campo, dado_x), d, alvo_campo))
        g.testa(f"capacidade de campo não declarada reprova [{alvo_campo}]",
                cod == P and "campo" in texto and "não declarada" in texto.lower(),
                f"{cod.name} {texto[-140:]}")
    else:
        g.falha("mutação não aplicada: capacidade de campo não declarada")
    alvo_part = base_com(ctx, d, lambda x: x["execucao"]["forma"] == "particionada")
    if alvo_part:
        dado_x = fonte_de(ctx, d, alvo_part)
        dado_x["adaptador"].pop("particao", None)
        cod, texto = _codigo(lambda: gera_base(com_fonte(ctx, alvo_part, dado_x), d, alvo_part))
        g.testa(f"capacidade de partição não declarada reprova [{alvo_part}]",
                cod == P and "particao" in texto, f"{cod.name} {texto[-140:]}")
    else:
        g.falha("mutação não aplicada: capacidade de partição não declarada")

    # Sete seções, na ordem, cada uma com o seu número; como executar e variantes na §6;
    # sondagens na §7; a §1 com a tabela de sintaxe e a de capacidades.
    _, comp_a, texto_a = gera_base(ctx, d, alvo)
    titulos = re.findall(r"^## .+$", texto_a, re.M)
    g.testa(f"os títulos de nível 2 são as sete seções, na ordem [{alvo}]",
            tuple(titulos) == A.SECOES_DO_PROCEDIMENTO, f"{titulos}")

    def secao_n(texto, n):
        return texto.split(A.ESQUELETO[f"s{n}"], 1)[1].split("\n## ", 1)[0] \
            if A.ESQUELETO[f"s{n}"] in texto else ""
    s1, s4, s6, s7 = (secao_n(texto_a, n) for n in (1, 4, 6, 7))
    g.testa(f"\"Como executar\" e \"Variantes previstas\" na §6, e não na §4 [{alvo}]",
            A.ESQUELETO["s6_como"] in s6 and A.ESQUELETO["s6_como"] not in s4
            and A.LINHA_EXECUCAO in s6 and A.LINHA_EXECUCAO not in s4
            and (A.ESQUELETO["s6_variantes"] in s6 or not dado["prosa"].get("variantes")))
    # A §2 apresenta o destino pelo texto da gramática; o recorte local é o caso que a
    # geração não teria como exercitar pela fonte corrente se a base não o declarasse.
    ids_recorte = {x["id"] for x in d["criterios"]
                   if x["dimensao"] == ctx.config.valor("conferencia.dimensao_recorte")}
    k_local = next((k for k, c in enumerate(dado["criterios"])
                    if set(c["ids"]) <= ids_recorte), None)
    if k_local is None:
        g.falha("mutação não aplicada: base sem critério de intervalo temporal")
    else:
        dado_l = copy.deepcopy(dado)
        dado_l["criterios"][k_local]["destino"] = A.DESTINO_LOCAL
        dado_l["criterios"][k_local].pop("clausula", None)
        _, _, texto_l = gera_base(com_fonte(ctx, alvo, dado_l), d, alvo)
        s2 = secao_n(texto_l, 2)
        g.testa(f"a §2 apresenta o destino `local` pelo ano do registro exportado [{alvo}]",
                A.DESTINO_TEXTO[A.DESTINO_LOCAL] in s2, f"{s2[-240:]!r}")
    caps_a = le_fonte(ctx, d, alvo)["capacidades"]
    g.testa(f"a §1 traz a tabela de capacidades, com o estado calculado e o elemento, e "
            f"nenhum roteiro de sondagem [{alvo}]",
            A.ESQUELETO["s1_capacidades"] in s1 and "#### " not in s1
            and all(f"| {c} | {x['estado']} | {x['elemento'].replace('|', chr(92) + '|')} |"
                    in s1 for c, x in caps_a.items()), f"{s1[-300:]!r}")
    g.testa(f"as sondagens ficam na §7 [{alvo}]",
            (A.ESQUELETO["s7_sondagens"] in s7 or A.ESQUELETO["s7_registradas"] in s7)
            and A.ESQUELETO["s7_sondagens"] not in s1)

    # Estado calculado da capacidade: cada mapeamento da situação do elemento.
    base_e = _no_disco(ctx, d, lambda x: bool(x.get("adaptador")))
    dado_e = fonte_de(ctx, d, base_e)
    el_dec = next(x for x in dado_e["sintaxe"] if not x.get("sondagem"))
    for situacao, estado in A.ESTADO_DA_SITUACAO.items():
        if situacao == A.SITUACAO_MEDICAO:
            continue                    # medição só por resultado (caso abaixo)
        x = copy.deepcopy(dado_e)
        e_ = next(y for y in x["sintaxe"] if y["elemento"] == el_dec["elemento"])
        e_.update(situacao=situacao, fonte="autoteste", sem_sondagem="autoteste")
        x["adaptador"]["stemming"] = {"elemento": el_dec["elemento"]}
        cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, base_e, x), d, base_e))
        obtido = le_fonte(com_fonte(ctx, base_e, x), d, base_e)["capacidades"]["stemming"] \
            ["estado"] if cod == Saida.OK else texto[-100:]
        g.testa(f"elemento `{situacao}` dá capacidade `{estado}` [{base_e}]",
                obtido == estado, f"{obtido}")
    el_sd = next((y for y in dado_e["sintaxe"] if y.get("sondagem")), None)
    if el_sd:
        sd_ = next(y for y in dado_e["sondagens"] if y["id"] == el_sd["sondagem"])
        k_m = next((i for i, y in enumerate(sd_["leituras"], 1)
                    if y["estado"] == A.SITUACAO_MEDICAO), None)
        x = copy.deepcopy(dado_e)
        x[A.TABELA_RESULTADOS] = [r for r in x.get(A.TABELA_RESULTADOS, [])
                                  if r.get("sondagem") != sd_["id"]]
        x["adaptador"]["stemming"] = {"elemento": el_sd["elemento"]}
        sem = le_fonte(com_fonte(ctx, base_e, x), d, base_e)
        x[A.TABELA_RESULTADOS].append(resultado_sintetico(sd_, k_m))
        com = le_fonte(com_fonte(ctx, base_e, x), d, base_e)
        el_com = next(y for y in com["dado"]["sintaxe"] if y["elemento"] == el_sd["elemento"])
        el_sem = next(y for y in sem["dado"]["sintaxe"] if y["elemento"] == el_sd["elemento"])
        g.testa(f"sondagem sem resultado: elemento `nao_verificado`, sem citação, e a "
                f"capacidade `nao_verificado` [{base_e}]",
                el_sem["situacao"] == A.SITUACAO_NAO_VERIFICADO and "citacao" not in el_sem
                and sem["capacidades"]["stemming"]["estado"] == A.ESTADO_NAO_VERIFICADO)
        g.testa(f"sondagem com resultado de medição: elemento `medicao` com a citação do "
                f"resultado, e a capacidade `medido` [{base_e}]",
                el_com["situacao"] == A.SITUACAO_MEDICAO
                and el_com.get("citacao") == f"{com['bd']}/{x[A.TABELA_RESULTADOS][-1]['id']}"
                and com["capacidades"]["stemming"]["estado"] == A.ESTADO_MEDIDO,
                f"{el_com}")
        k_i = next(i for i, y in enumerate(sd_["leituras"], 1)
                   if y["estado"] == A.SITUACAO_NAO_VERIFICADO)
        x[A.TABELA_RESULTADOS][-1] = resultado_sintetico(sd_, k_i)
        inc = le_fonte(com_fonte(ctx, base_e, x), d, base_e)
        el_inc = next(y for y in inc["dado"]["sintaxe"] if y["elemento"] == el_sd["elemento"])
        g.testa(f"leitura inconclusiva: elemento `nao_verificado`, com a citação do resultado "
                f"[{base_e}]", el_inc["situacao"] == A.SITUACAO_NAO_VERIFICADO
                and el_inc.get("citacao") == f"{inc['bd']}/{x[A.TABELA_RESULTADOS][-1]['id']}")
    else:
        g.falha("mutação não aplicada: elemento com sondagem para o estado calculado")

    # Bloqueio: a estratégia que usa capacidade sem lastro reprova (aspas sem lastro), e a
    # capacidade documentada se aplica. Na base corrente, a de aspas em todo termo.
    base_q = base_com(ctx, d, lambda x: x["composicao"]["aspas"] == A.ASPAS_TODO_TERMO
                      and "frase" in (x.get("adaptador") or {}))
    if base_q is None:
        g.falha("mutação não aplicada: base com aspas em todo termo e capacidade `frase`")
    else:
        dado_q = fonte_de(ctx, d, base_q)
        el_f = dado_q["adaptador"]["frase"]["elemento"]
        item_f = next(y for y in dado_q["sintaxe"] + dado_q.get("regras_de_montagem", [])
                      if el_f in (y.get("elemento"), y.get("texto")))
        if item_f.get("sondagem"):
            dado_q[A.TABELA_RESULTADOS] = [r for r in dado_q.get(A.TABELA_RESULTADOS, [])
                                           if r.get("sondagem") != item_f["sondagem"]]
        else:
            item_f.update(situacao=A.SITUACAO_NAO_VERIFICADO, sem_sondagem="autoteste")
        cx_q = com_fonte(ctx, base_q, dado_q)
        cod, texto = _codigo(lambda: gera(cx_q, [base_q], gravar=True))
        g.testa(f"aspas sem lastro: `base gerar` reprova, nomeando `frase`, o campo "
                f"da composição e a sondagem, e não grava [{base_q}]",
                cod == P and "'frase'" in texto and "[composicao] aspas" in texto
                and (item_f.get("sondagem") or "sem sondagem") in texto
                and "Nada foi gravado" in texto, f"{cod.name} {texto[-200:]}")
        cod2, texto2 = _desligada(CO, "_exige_capacidade", _nada,
                                  lambda: gera_base(cx_q, d, base_q))
        g.testa(f"com o bloqueio desligado, o caso das aspas sem lastro falharia [{base_q}]",
                cod2 == Saida.OK, f"{cod2} {texto2[-120:]}")
        cod3, texto3 = _codigo(lambda: PR.imprime_sondagem(
            cx_q, base_q, item_f.get("sondagem") or dado_q["sondagens"][0]["id"]))
        g.testa(f"base bloqueada ainda imprime o roteiro da sondagem que a desbloqueia "
                f"[{base_q}]", cod3 == Saida.OK and "#### " in texto3, f"{cod3.name}")
        if item_f.get("sondagem"):
            bq = da_base(cx_q, d, base_q, lastro=False)
            s7_q = "\n".join(PR.roteiro(bq.fonte, bq.comp))
            g.testa(f"a §7 não traz a sondagem que bloqueia a base; o roteiro dela sai por "
                    f"`sondagem executar` [{base_q}]",
                    f"#### {item_f['sondagem']}" not in s7_q,
                    s7_q[:300])
    doc_ = next((b["sigla"] for b in d["bases"]
                 if (le_fonte(ctx, d, b["sigla"])["capacidades"].get("campo") or {})
                 .get("estado") == A.ESTADO_DOCUMENTADO), None)
    if doc_ is None:
        g.falha("mutação não aplicada: base com `campo` documentado")
    else:
        cod, texto = _codigo(lambda: gera_base(ctx, d, doc_))
        atual = ctx.procedimento(doc_, ctx.config.procedimento(doc_))
        g.testa(f"capacidade documentada aplicada: o campo entra na geração, e o "
                f"procedimento sai igual ao gravado [{doc_}]",
                cod == Saida.OK and atual is not None and gera_base(ctx, d, doc_)[2] == atual,
                f"{cod.name} {texto[-120:]}")
    nao_usada = next((b["sigla"] for b in d["bases"]
                      if (le_fonte(ctx, d, b["sigla"])["capacidades"]
                          .get("vocabulario_controlado") or {}).get("estado")
                      == A.ESTADO_NAO_VERIFICADO), None)
    if nao_usada:
        cod, texto = _codigo(lambda: gera_base(ctx, d, nao_usada))
        g.testa(f"capacidade não usada pela estratégia, sem lastro, não reprova [{nao_usada}]",
                cod == Saida.OK, f"{cod.name} {texto[-120:]}")
    else:
        g.nao_executa("capacidade não usada sem lastro: nenhuma base com "
                      "`vocabulario_controlado` não verificado", quantos=1)

    # Gravação: ensaio, gravação, igualdade, edição à mão, gravação interrompida, numa cópia
    # da pasta de uma base lida do disco.
    disco = _no_disco(ctx, d)
    with tempfile.TemporaryDirectory() as tmp:
        cx = _copia_da_pasta(ctx, disco, tmp)
        dx = cx.protocolo()
        arq = pathlib.Path(tmp) / disco / A.arquivo("procedimento")
        arq.unlink(missing_ok=True)
        cod, texto, acoes = acoes_de(lambda: gera(cx, [disco]))
        g.testa(f"ensaio não grava [{disco}]", not arq.exists() and "Ensaio" in texto
                and acoes == [f"executar `python3 -m rsl buscas gerar --base {disco} --gravar`"],
                f"{texto[-120:]} {acoes!r}")
        _codigo(lambda: gera(cx, [disco], gravar=True))
        _, _, esperado = gera_base(cx, dx, disco)
        g.testa(f"gravado é o gerado, em `{A.arquivo('procedimento')}` da pasta da base "
                f"[{disco}]", arq.is_file() and arq.read_text(encoding="utf-8") == esperado)
        g.testa(f"procedimento em dia não reprova na igualdade [{disco}]",
                not [x for s_, x in problemas_igualdade(cx, dx) if s_ == disco])
        # Selo do quadro: no aviso; igual com comentário e reordenação das tabelas; muda com
        # o termo retirado; procedimento sem selo reprova nomeando a base e o comando.
        selo = PR.selo_gravado(esperado)
        g.testa(f"aviso do procedimento traz o selo do quadro atual [{disco}]",
                selo is not None and selo == selo_do_quadro(cx, dx), f"{selo}")
        partes = cx.texto_termos.split("\n[[")
        reordenado = partes[0] + "".join("\n[[" + t for t in reversed(partes[1:]))
        cx_c = (cx.com_termos(reordenado + "\n# comentário do autoteste\n")
                .com_arquivo("controle_terminologico",
                             cx.arquivos_do_protocolo["controle_terminologico"]
                             + "\n# comentário do autoteste\n"))
        g.testa(f"selo igual com comentário e reordenação das tabelas [{disco}]",
                len(partes) > 2 and reordenado != cx.texto_termos
                and selo_do_quadro(cx_c) == selo, f"{selo_do_quadro(cx_c)} {selo}")
        exc = le_excecoes(cx)
        palavra = next((k for k, e in exc.items() if e["tipo"] in ("irregular", "vetada")), None)
        if palavra is None:
            g.nao_executa("selo muda com a contagem alterada: nenhuma contagem com formas",
                          quantos=1)
        else:
            antes = f'contagem = "{exc[palavra]["tipo"]}"'
            outra = "vetada" if "irregular" in antes else "irregular"
            mudado = cx.texto_termos.replace(antes, f'contagem = "{outra}"', 1)
            g.testa(f"selo muda com a contagem alterada [{disco}]",
                    antes in cx.texto_termos and selo_do_quadro(cx.com_termos(mudado)) != selo,
                    f"{antes}")
        sem_selo = re.sub(r" Selo do quadro: [0-9a-f]{16}\.", "", esperado)
        arq.write_text(sem_selo, encoding="utf-8")
        pi = [x for s_, x in problemas_igualdade(cx, dx) if s_ == disco]
        g.testa(f"procedimento sem selo reprova, nomeando o comando de geração [{disco}]",
                bool(pi) and "sem o selo" in pi[0]
                and f"buscas gerar --base {disco} --gravar" in pi[0], f"{pi[:1]}")
        arq.write_text(esperado.replace(f"Selo do quadro: {selo}.",
                                        "Selo do quadro: " + "0" * 16 + "."), encoding="utf-8")
        pi = [x for s_, x in problemas_igualdade(cx, dx) if s_ == disco]
        g.testa(f"procedimento com selo diferente reprova [{disco}]",
                bool(pi) and "selo" in pi[0], f"{pi[:1]}")
        arq.write_text(esperado, encoding="utf-8")
        bloco = re.search(r"```\n(.+?)\n```", esperado, re.S)
        editado = esperado.replace(bloco.group(1), bloco.group(1) + ' OR "autoteste"', 1)
        arq.write_text(editado, encoding="utf-8")
        pi = [x for s_, x in problemas_igualdade(cx, dx) if s_ == disco]
        g.testa(f"termo acrescentado à mão reprova na igualdade [{disco}]",
                bool(pi) and f"buscas gerar --base {disco} --gravar" in pi[0], f"{pi[:1]}")
        prosa = esperado.replace(A.ESQUELETO["s5"], A.ESQUELETO["s5"] + " (editada)", 1)
        arq.write_text(prosa, encoding="utf-8")
        g.testa(f"prosa editada no procedimento reprova [{disco}]",
                bool([x for s_, x in problemas_igualdade(cx, dx) if s_ == disco]))
        from .. import arquivos as GE                                    # noqa: PLC0415
        original = GE.os.replace

        def falha(*a):
            raise OSError("falha simulada pelo autoteste")
        GE.os.replace = falha
        try:
            with contextlib.suppress(OSError):
                _codigo(lambda: gera(cx, [disco], gravar=True))
        finally:
            GE.os.replace = original
        g.testa(f"gravação interrompida deixa o arquivo intacto [{disco}]",
                arq.read_text(encoding="utf-8") == prosa)


    # Destino em memória: a gravação do procedimento vai ao dict, nunca ao disco. O
    # procedimento antigo em memória força a diferença, e portanto a gravação.
    alvo_m = d["bases"][0]["sigla"]
    caminho_m = ctx.config.raiz / ctx.config.procedimento(alvo_m)
    disco_antes = caminho_m.read_bytes() if caminho_m.exists() else None
    mem_p = ctx.com_procedimentos({alvo_m: "procedimento antigo do autoteste\n"}) \
        .com_destino_em_memoria()
    cod, texto = _codigo(lambda: gera(mem_p, [alvo_m], gravar=True, saida=lambda *_: None))
    disco_depois = caminho_m.read_bytes() if caminho_m.exists() else None
    g.testa(f"destino em memória: a gravação do procedimento vai ao dict e não toca o disco "
            f"[{alvo_m}]",
            ("procedimento", alvo_m) in mem_p._destino and disco_depois == disco_antes
            and mem_p.procedimento(alvo_m, ctx.config.procedimento(alvo_m))
            == mem_p._destino[("procedimento", alvo_m)],
            f"{cod.name} {texto[-160:]}")

    # STRX, negação e partição: os cenários de `geracao-dos-procedimentos` sobre cópias em
    # memória do protocolo e da fonte. Sem STRX, a capacidade não é exigida nem aplicada.
    if "en" not in d["idiomas"]:
        g.falha("mutação não aplicável: exclusão — o quadro não tem o idioma en")
    else:
        excluido = "child rearing"
        cx_ex, d_ex = contexto_com_exclusao(ctx)
        # O cenário sem exclusão é construído, e não suposto do projeto.
        ctx0 = sem_exclusao(ctx)
        d0 = ctx0.protocolo()
        bloco_not = f'AND NOT TITLE-ABS-KEY("{excluido}" OR "child rearings")'

        def clausula_de(dado):
            return next((c["clausula"] for c in dado["criterios"]
                         if c.get("clausula")), None)

        def declara_negacao(dado, operador="AND NOT", campo="TITLE-ABS-KEY",
                            forma="envolve"):
            """Declara a negação na cópia da fonte e devolve o elemento que a sustenta: o
            do `[adaptador]` quando a fonte já declara a capacidade, senão o sintético."""
            decl = (dado.get("adaptador") or {}).get("negacao")
            existente = next((s for s in dado.get("sintaxe") or []
                              if s.get("categoria") == "negacao"), None)
            if decl:
                el = decl["elemento"]
            elif existente is not None:
                el = existente["elemento"]
            else:
                el = f"Negacao por AND NOT no campo {campo}"
                dado["sintaxe"].append({
                    "elemento": el, "categoria": "negacao", "situacao": "oficial",
                    "fonte": "https://exemplo/autoteste"})
            dado["composicao"]["negacao"] = {"operador": operador, "campo": campo,
                                             "forma": forma}
            return el

        base_sem = base_com(cx_ex, d_ex, lambda x: x["execucao"]["forma"] == "unica")
        if base_sem is None:
            g.falha("mutação não aplicada: base de execução única")
        else:
            mem_ex = com_fonte(cx_ex, base_sem, sem_negacao(fonte_de(cx_ex, d_ex, base_sem))) \
                .com_destino_em_memoria()
            antes = dict(mem_ex._destino)
            cod, texto, acoes = acoes_de(lambda: gera(
                mem_ex, [base_sem], gravar=True, saida=lambda *_: None))
            g.testa(f"STRX com base sem negação reprova sem gravar [{base_sem}]",
                    cod == Saida.REPROVADO and mem_ex._destino == antes
                    and any(f"base {base_sem}" in a and "negação" in a
                            and "verificada" in a for a in acoes),
                    f"{cod.name} {acoes!r} {texto[-160:]}")
            cx_0sem = com_fonte(ctx0, base_sem, sem_negacao(fonte_de(ctx0, d0, base_sem)))
            cod, texto, _ = acoes_de(lambda: gera_base(cx_0sem, d0, base_sem))
            g.testa(f"sem STRX, base sem negação não reprova [{base_sem}]",
                    cod == Saida.OK, f"{cod.name} {texto[-120:]}")

        base_sc = base_com(cx_ex, d_ex, lambda x: any(
            c.get("campo") == "TITLE-ABS-KEY" for c in x["composicao"]["facetas"]))
        if base_sc is None:
            base_sc = base_com(cx_ex, d_ex, lambda x: x["execucao"]["forma"] == "unica")
        if base_sc is None:
            g.falha("mutação não aplicada: base sem negação para a STRX")
        else:
            dado_sc = fonte_de(cx_ex, d_ex, base_sc)
            el_sc = declara_negacao(dado_sc)
            _, comp_sc, texto_sc = gera_base(com_fonte(cx_ex, base_sc, dado_sc), d_ex,
                                             base_sc)
            cons4 = comp_sc.expressoes[executada]["consultas"]
            cons5 = [c for k in d_ex["expressoes_complementares"]
                     for c in comp_sc.expressoes[k]["consultas"]]
            cl_sc = clausula_de(dado_sc)
            g.testa(f"Scopus com exclusão: bloco da geral e das complementares com bloco com a negação antes das "
                    f"cláusulas [{base_sc}]",
                    all(bloco_not in c["texto"] and (cl_sc is None or
                        c["texto"].index(bloco_not) < c["texto"].index(cl_sc))
                        for c in cons4 + cons5),
                    f"{(cons4 + cons5)[:1]}")
            linha_neg = next((x for x in texto_sc.splitlines()
                              if x.startswith("| negacao |")), "")
            bloco_s3 = re.search(
                r"### `STRX` — string `#X` — excluidos\n\n```\n(.+?)\n```",
                texto_sc, re.S)
            grupo_s3 = bloco_s3.group(1) if bloco_s3 else ""
            g.testa(f"procedimento traz a linha `negacao` na §1 e o bloco da STRX na §3 "
                    f"[{base_sc}]",
                    "documentado" in linha_neg and el_sc in linha_neg
                    and "TITLE-ABS-KEY" in grupo_s3 and excluido in grupo_s3
                    and "child rearings" in grupo_s3,
                    f"{linha_neg!r} — {grupo_s3!r}")

            # Sem STRX, a negação declarada não altera as consultas geradas.
            dado_ns = fonte_de(ctx0, d0, base_sc)
            declara_negacao(dado_ns)
            _, comp_ns, _ = gera_base(com_fonte(ctx0, base_sc, dado_ns), d0, base_sc)
            _, comp_sem, _ = gera_base(ctx0, d0, base_sc)
            g.testa(f"sem termo excluído, as consultas ficam idênticas e sem negação "
                    f"[{base_sc}]",
                    all(c["texto"] == c0["texto"] and bloco_not not in c0["texto"]
                        and " NOT " not in c0["texto"]
                        for k in (executada, *d0["expressoes_complementares"])
                        for c, c0 in zip(comp_ns.expressoes[k]["consultas"],
                                         comp_sem.expressoes[k]["consultas"])),
                    f"{comp_ns.expressoes[executada]['consultas'][:1]}")

            # Prefixo `-`: em cada termo do grupo, antes das cláusulas.
            dado_m = fonte_de(cx_ex, d_ex, base_sc)
            dado_m["sintaxe"].append({
                "elemento": "Negação por prefixo - no campo title:",
                "categoria": "negacao", "situacao": "oficial",
                "fonte": "https://exemplo/autoteste"})
            dado_m["composicao"]["negacao"] = {
                "operador": "-", "campo": "title:", "forma": "prefixa"}
            _, comp_m, _ = gera_base(com_fonte(cx_ex, base_sc, dado_m), d_ex, base_sc)
            cons_m = comp_m.expressoes[executada]["consultas"]
            bloco_m = '-title:"child rearing" AND -title:"child rearings"'
            cl_m = clausula_de(dado_m)
            g.testa(f"prefixo - aplica cada termo e antecede as cláusulas [{base_sc}]",
                    all(bloco_m in c["texto"] and "-title:(" not in c["texto"]
                        and (cl_m is None or c["texto"].index(bloco_m) <
                             c["texto"].index(cl_m)) for c in cons_m),
                    f"{cons_m[:1]}")

        # Partição: a exclusão inteira em cada consulta e contada no teto.
        if part is None:
            g.nao_executa("partição com exclusão: nenhuma base particionada com teto",
                          quantos=1)
        else:
            dado_p = fonte_de(cx_ex, d_ex, part)
            declara_negacao(dado_p)
            fonte_p, comp_p, _ = gera_base(com_fonte(cx_ex, part, dado_p), d_ex, part)
            cons_p = comp_p.expressoes[executada]["consultas"]
            maior_p = max(len(c["texto"]) for e in comp_p.expressoes.values()
                          for c in e["consultas"])
            g.testa(f"partição com exclusão: grupo inteiro em cada consulta e no teto "
                    f"[{part}]",
                    len(cons_p) > 1 and all(bloco_not in c["texto"] for c in cons_p)
                    and maior_p <= fonte_p["teto"],
                    f"{len(cons_p)} consultas, maior {maior_p}, teto {fonte_p['teto']}")

        # Negação não medida: com STRX, reprova indicando a sondagem da negação.
        base_sd = part or base_com(cx_ex, d_ex, lambda x: bool(x.get("sondagens")))
        if base_sd is None:
            g.nao_executa("negação não medida: nenhuma base com sondagens", quantos=1)
        else:
            el_nv = "Negação por prefixo - no ERIC"
            dado_r = sem_negacao(fonte_de(cx_ex, d_ex, base_sd))
            sds = dado_r.get("sondagens") or []
            if not sds:
                g.nao_executa("negação não medida: base sem sondagens", quantos=1)
            else:
                sd_id = (f"{A.I_SD.prefixo}"
                         f"{max(int(s['id'][len(A.I_SD.prefixo):]) for s in sds) + 1}")
                sd_nova = copy.deepcopy(sds[0])
                sd_nova["id"] = sd_id
                sd_nova["elementos"] = [el_nv]
                dado_r["sondagens"].append(sd_nova)
                dado_r["sintaxe"].append({
                    "elemento": el_nv, "categoria": "negacao", "sondagem": sd_id})
                dado_r["composicao"]["negacao"] = {
                    "operador": "-", "campo": "title:", "forma": "prefixa"}
                cod, texto, acoes = acoes_de(lambda: gera_base(
                    com_fonte(cx_ex, base_sd, dado_r), d_ex, base_sd))
                g.testa(f"STRX com negação não medida reprova indicando a sondagem "
                        f"[{base_sd}]",
                        cod == Saida.REPROVADO and sd_id in texto
                        and f"buscas sondar --base {base_sd} --sondagem {sd_id}" in texto
                        and "--retorno" in texto and f"base {base_sd}" in texto
                        and any("negação" in a for a in acoes),
                        f"{cod.name} {texto[-220:]}")


def _variantes_da_fonte(ctx, g, d, alvo, dado0, caso):
    """`[[variantes]]`: classe, degrau da escada, disparo, categoria sustentada e forma."""
    vs = dado0.get("variantes") or []
    sem_valida = ("_valida_variantes", lambda v, *_a: v)
    k_deg = next((k for k, v in enumerate(vs) if v.get("degrau")), None)
    k_sem = next((k for k, v in enumerate(vs) if not v.get("degrau")), None)
    if k_deg is None or k_sem is None or not d.get("escada"):
        g.falha(f"mutação não aplicada: [{alvo}] sem variante com e sem degrau, ou sem escada")
        return
    titulo = vs[k_deg]["titulo"]
    ultimo_p = [x["degrau"] for x in d["escada"] if x["classe"] == "precisao"][-1]
    fora = f"{I_DEGRAU_P.prefixo}{int(ultimo_p[1:]) + 5}"
    caso("degrau fora da escada",
         lambda x: x["variantes"][k_deg].update(classe="precisao", degrau=fora,
                                                 disparo="volume"),
         trechos=(titulo, fora, "admitidos", ultimo_p), desliga=sem_valida)
    caso("disparo incoerente com a classe",
         lambda x: x["variantes"][k_deg].update(classe="precisao", degrau=ultimo_p,
                                                 disparo="recuperacao_sementes"),
         trechos=(titulo, "recuperacao_sementes", "volume"), desliga=sem_valida)
    caso("degrau de outra classe",
         lambda x: x["variantes"][k_deg].update(classe="revocacao", degrau=ultimo_p,
                                                 disparo="recuperacao_sementes"),
         trechos=(titulo, ultimo_p, "fora da escada"), desliga=sem_valida)
    caso("revocação sem degrau",
         lambda x: (x["variantes"][k_deg].pop("degrau"),
                    x["variantes"][k_deg].update(classe="revocacao",
                                                  disparo="recuperacao_sementes")),
         trechos=(titulo, "falta o `degrau`"), desliga=sem_valida)
    caso("degrau em contingência",
         lambda x: x["variantes"][k_sem].update(classe="contingencia", degrau=ident(I_DEGRAU_R, 1),
                                                 disparo="teto_retorno"),
         trechos=(vs[k_sem]["titulo"], "proibido"), desliga=sem_valida)
    caso("título de variante repetido",
         lambda x: x["variantes"][k_sem].update(titulo=titulo),
         trechos=(titulo, "repetido"), desliga=sem_valida)
    caso("título na forma da variante",
         lambda x: x["variantes"][k_deg].update(forma="Texto.\n#### Camada 3\n"),
         trechos=(titulo, "`forma`", "linha 2"), desliga=sem_valida)
    caso("linha `- Execução:` na forma da variante",
         lambda x: x["variantes"][k_deg].update(forma=f"Texto.\n{A.LINHA_EXECUCAO} única\n"),
         trechos=(titulo, "`forma`", "linha 2", A.LINHA_EXECUCAO),
         desliga=("_forma_do_texto", _nada))
    caso("classe fora do domínio",
         lambda x: x["variantes"][k_deg].update(classe="ajuste"),
         trechos=("ajuste", "fora do domínio"), desliga="valida_esquema")

    # Degrau cuja categoria não tem elemento com situação diferente de `inexistente`.
    v = vs[k_deg]
    categoria = next(x["categoria"] for x in d["escada"] if x["degrau"] == v["degrau"])
    sintaxe = [dict(s, situacao="inexistente") if s["categoria"] == categoria
               else dict(s, situacao=s.get("situacao", "oficial")) for s in dado0["sintaxe"]]
    cod, texto = _codigo(lambda: F._valida_variantes([v], d["escada"], sintaxe, alvo))
    g.testa(f"reprovou ({P.name}): degrau sem sintaxe na base [{alvo}]",
            cod == P and v["degrau"] in texto and categoria in texto, f"{cod.name} — {texto[-160:]}")
    cod, texto = _codigo(lambda: F._valida_variantes([v], d["escada"], [
        dict(s, situacao=s.get("situacao", "oficial")) for s in dado0["sintaxe"]], alvo))
    g.testa(f"com a categoria sustentada, o mesmo degrau aprova [{alvo}]", cod == Saida.OK,
            f"{cod.name} — {texto[-160:]}")

    # Aceitações: contingência sem degrau; duas variantes no mesmo degrau.
    def aceita(nome, mutar):
        x = copy.deepcopy(dado0)
        mutar(x)
        cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, x), d, alvo))
        g.testa(f"{nome} é aceita [{alvo}]", cod == Saida.OK, f"{cod.name} — {texto[-160:]}")
    aceita("contingência sem degrau", lambda x: x["variantes"].append(
        {"titulo": "Contingência do autoteste", "classe": "contingencia",
         "disparo": "teto_retorno", "forma": "Texto.\n"}))
    aceita("segunda variante no mesmo degrau", lambda x: x["variantes"].append(
        dict(copy.deepcopy(v), titulo="Segunda do autoteste")))

    # `[protocolo] revocacao` sem a escada: a leitura aprova, sem escada, e a variante de
    # revocação ou precisão reprova por degrau sem escada.
    from . import dado_protocolo as DP                              # noqa: PLC0415
    sem = DP.dados(ctx)
    sem["revocacao"].pop("escada", None)
    sem["revocacao"].pop("escada_regra", None)
    sem["revocacao"].pop("escada_ordem", None)
    cod_l, texto_l = _codigo(lambda: DP.com_dados(ctx, sem).protocolo())
    d_sem = DP.com_dados(ctx, sem).protocolo() if cod_l == Saida.OK else None
    g.testa("`[protocolo] revocacao` sem a escada de ajuste: a leitura aprova, sem escada",
            d_sem is not None and d_sem["escada"] is None and d_sem["orientacao"],
            f"{cod_l.name} — {texto_l[-160:]}")
    if d_sem is not None:
        cod, texto = _codigo(lambda: le_fonte(DP.com_dados(ctx, sem), d_sem, alvo))
        g.testa(f"reprovou ({P.name}): degrau sem escada no protocolo [{alvo}]",
                cod == P and "sem escada" in texto and "[protocolo] revocacao" in texto,
                f"{cod.name} — {texto[-160:]}")


def variantes_geradas(ctx, g):
    """§6 "Variantes previstas": ordem pela escada, disparo sem valor, negação, ausência."""
    d = ctx.protocolo()
    escada = d.get("escada")
    if not escada:
        g.falha("mutação não aplicada: protocolo sem escada")
        return
    rev = [x for x in escada if x["classe"] == "revocacao"]
    pre = [x for x in escada if x["classe"] == "precisao"]
    r3, p1, p3 = rev[min(2, len(rev) - 1)], pre[0], pre[min(2, len(pre) - 1)]

    def var(titulo, x, disparo):
        return {"titulo": titulo, "classe": x["classe"], "degrau": x["degrau"],
                "disparo": disparo, "forma": f"Forma de {titulo}.\n"}
    vs = [var("Terceira da precisão", p3, "volume"), var("Primeira da precisão", p1, "volume"),
          var("Da revocação", r3, "recuperacao_sementes")]
    L = "\n".join(PR.variantes_previstas(d, {"dado": {"variantes": vs}}))
    pos = {t: L.find(t) for t in ("#### Revocação", "Da revocação", "#### Precisão",
                                  "Primeira da precisão", "Terceira da precisão")}
    g.testa("§6: revocação antes da precisão e, na precisão, a ordem da escada, não a da "
            "declaração", all(v >= 0 for v in pos.values())
            and list(pos.values()) == sorted(pos.values()), repr(pos))
    g.testa("§6: título da variante com o degrau e o ajuste da escada",
            f"{p1['degrau']} ({p1['ajuste'].rstrip('.')}): Primeira da precisão" in L,
            L[:200])
    cap = str(d["capacidade_filtragem"]["valor"])
    g.testa("§6: disparo por volume cita `capacidade_filtragem` e o comando, sem o número",
            "`capacidade_filtragem`" in L and "projeto mostrar --configuracao" in L and cap not in L, cap)
    g.testa("§6: abre com a orientação geral do protocolo",
            d["orientacao"]["geral"] in L.split("#### ")[0], L[:200])
    neg = next((x for x in pre if A.NEGACAO.search(x["ajuste"])), None)
    if neg is None:
        g.falha("mutação não aplicada: escada sem degrau de negação")
    else:
        Ln = "\n".join(PR.variantes_previstas(d, {"dado": {"variantes": [
            var("Negação do autoteste", neg, "volume")]}}))
        Lp = "\n".join(PR.variantes_previstas(d, {"dado": {"variantes": [
            var("Sem negação", p1, "volume")]}}))
        g.testa("§6: o degrau do `NOT` exige listar e inspecionar os registros retirados, e só "
                "ele", A.TEXTO_FIXO["s6_negacao"] in Ln and A.TEXTO_FIXO["s6_negacao"] not in Lp)
    g.testa("§6: base sem variantes não traz a subseção",
            PR.variantes_previstas(d, {"dado": {}}) == [])


# ------------------------------------------------------------------------ sondagens
def sondagens(ctx, g):
    d = ctx.protocolo()
    alvo = _no_disco(ctx, d, lambda x: bool(x.get("sondagens")))
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma base com sondagem")
        return
    dado = fonte_de(ctx, d, alvo)
    sd = dado["sondagens"][0]
    n = len(sd["consultas"])
    T = A.TABELA_RESULTADOS
    # Campo fora do esquema no roteiro: reprova pela regra de campo desconhecido, nomeando a
    # sondagem.
    com_alheio = copy.deepcopy(dado)
    com_alheio["sondagens"][0]["campo_alheio"] = ["x"]
    cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, com_alheio), d, alvo))
    g.testa(f"campo fora do esquema no roteiro reprova com PROTOCOLO_ILEGIVEL, nomeando "
            f"{sd['id']} e o campo [{alvo}]",
            cod == P and "campo desconhecido" in texto and "campo_alheio" in texto
            and f"({sd['id']})" in texto, f"{cod.name} {texto[-160:]}")

    # O que a sondagem apura: os quatro cenários, com a prova de que desligar a reprovação
    # da sondagem de retorno com elemento faz o caso falhar.
    from ..coerencia import relatos_bases                             # noqa: PLC0415
    from .. import achados as AH                                      # noqa: PLC0415
    vazia = next((x for x in dado["sondagens"] if not x["elementos"]), None)
    if vazia is None:
        g.falha("mutação não aplicada: nenhuma sondagem sem elemento")
    else:
        def com_sondagem(mutar):
            mut = copy.deepcopy(dado)
            s_ = next(x for x in mut["sondagens"] if x["id"] == vazia["id"])
            mutar(s_)
            return mut

        def relata(mut):
            return any(getattr(x, "tipo", None) == AH.SONDAGEM_SEM_ELEMENTO
                       and vazia["id"] in str(x)
                       for x in relatos_bases(com_fonte(ctx, alvo, mut), d))

        retorno = com_sondagem(lambda x: x.__setitem__("apura", "retorno"))
        g.testa(f"sondagem de retorno sem elemento não é relatada como sem elemento "
                f"[{alvo}]", not relata(retorno), "")
        sintaxe = com_sondagem(lambda x: x.pop("apura", None))
        g.testa(f"sondagem de sintaxe sem elemento é relatada como sem elemento "
                f"[{alvo}]", relata(sintaxe), "")
        com_elemento = copy.deepcopy(dado)
        com_elemento["sondagens"][0]["apura"] = "retorno"
        cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, com_elemento), d, alvo))
        g.testa(f"reprovou (PROTOCOLO_ILEGIVEL): sondagem de retorno com elemento "
                f"[{alvo}]",
                cod == P and sd["id"] in texto and "apura" in texto
                and "elementos" in texto, f"{cod.name} {texto[-160:]}")
        cod2, texto2 = _desligada(
            F, "_elementos_da_sondagem", _nada,
            lambda: le_fonte(com_fonte(ctx, alvo, com_elemento), d, alvo))
        g.testa("com `_elementos_da_sondagem` desligada, o caso da sondagem de retorno "
                "com elemento falharia", not (cod2 == P and sd["id"] in texto2
                                              and "apura" in texto2),
                f"{cod2} — {texto2[-160:]}")
        fora = com_sondagem(lambda x: x.__setitem__("apura", "volume"))
        cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, fora), d, alvo))
        g.testa(f"reprovou (PROTOCOLO_ILEGIVEL): valor de apura fora do domínio [{alvo}]",
                cod == P and vazia["id"] in texto and "apura" in texto
                and "domínio" in texto, f"{cod.name} {texto[-160:]}")
    # Relato da sondagem sem resultado registrado, sobre cópia mutada do `sondagens.toml`:
    # retorno pendente, sintaxe pendente, sondagem registrada não relatada, restrição por
    # base e código de saída inalterado; e a prova de que restringir o relato à sondagem de
    # sintaxe faz o caso do retorno falhar.
    from .. import coerencia as COER                                  # noqa: PLC0415
    from types import SimpleNamespace                                 # noqa: PLC0415

    def dado_de(sigla):
        try:
            return copy.deepcopy(fonte_de(ctx, d, sigla))
        except LookupError:
            return {}

    outra = next((b["sigla"] for b in d["bases"]
                  if b["sigla"] != alvo and dado_de(b["sigla"]).get("sondagens")), None)
    if outra is None:
        g.falha("mutação não aplicada: menos de duas bases com sondagem")
    else:
        def sem_resultado(x, sd_):
            x[A.TABELA_RESULTADOS] = [r for r in x.get(A.TABELA_RESULTADOS, [])
                                       if r.get("sondagem") != sd_]

        def com_sem_resultado(sigla, sd_):
            x = dado_de(sigla)
            sem_resultado(x, sd_)
            return com_fonte(ctx, sigla, x)

        def relata_sr(cx, sigla, sd_):
            esperado = f"{sigla}: sondagem {sd_} sem resultado registrado"
            return any(getattr(x, "tipo", None) == AH.SONDAGEM_SEM_RESULTADO
                       and str(x) == esperado for x in COER.relatos_bases(cx, d))

        dado_w = dado_de(alvo)
        feitas_w = {r.get("sondagem") for r in dado_w.get(A.TABELA_RESULTADOS, [])}
        retornos = [s_["id"] for s_ in dado_w.get("sondagens", [])
                    if s_.get("apura") == "retorno"]
        sd_ret = next((sd_ for sd_ in retornos if sd_ not in feitas_w),
                      retornos[0] if retornos else None)
        if sd_ret is None:
            g.falha(f"mutação não aplicada: {alvo} sem sondagem de retorno")
        else:
            cx_ret = com_sem_resultado(alvo, sd_ret)
            g.testa(f"sondagem de retorno sem resultado é relatada como sem resultado "
                    f"registrado [{alvo}/{sd_ret}]",
                    relata_sr(cx_ret, alvo, sd_ret), "")

            def tem_sintaxe_registrada(sigla):
                x = dado_de(sigla)
                feitas = {r.get("sondagem") for r in x.get(A.TABELA_RESULTADOS, [])}
                return any(s_.get("apura", "sintaxe") == "sintaxe" and s_.get("elementos")
                           and s_["id"] in feitas for s_ in x.get("sondagens", []))

            sigla_e = next((s_ for s_ in ("eric", outra, alvo)
                            if tem_sintaxe_registrada(s_)), None)
            if sigla_e is None:
                g.falha("mutação não aplicada: nenhuma sondagem de sintaxe registrada")
            else:
                dado_e = dado_de(sigla_e)
                feitas_e = {r.get("sondagem") for r in dado_e.get(A.TABELA_RESULTADOS, [])}
                candidatas = [s_["id"] for s_ in dado_e["sondagens"]
                              if s_.get("apura", "sintaxe") == "sintaxe"
                              and s_.get("elementos") and s_["id"] in feitas_e]
                escolhida = None
                for sd_ in candidatas:
                    cx_sin = com_sem_resultado(sigla_e, sd_)
                    try:
                        da_base(cx_sin, d, sigla_e).derivado
                    except Exception:                                   # noqa: BLE001
                        continue              # sem resultado sustenta capacidade lida
                    escolhida = sd_
                    break
                g.testa(f"sondagem de sintaxe sem resultado é relatada como sem resultado "
                        f"registrado [{sigla_e}/{escolhida}]",
                        escolhida is not None
                        and relata_sr(com_sem_resultado(sigla_e, escolhida),
                                      sigla_e, escolhida),
                        f"{candidatas[:4]}")

            ids_w = [s_["id"] for s_ in dado_w.get("sondagens", [])]
            sd_reg = next((sd_ for sd_ in (f"{A.I_SD.prefixo}9", *ids_w)
                           if sd_ in feitas_w and sd_ != sd_ret), None)
            g.testa(f"sondagem com resultado vigente não é relatada como sem resultado "
                    f"[{alvo}/{sd_reg}]",
                    sd_reg is not None and not relata_sr(cx_ret, alvo, sd_reg), f"{sd_reg}")

            dado_o = dado_de(outra)
            feitas_o = {r.get("sondagem") for r in dado_o.get(A.TABELA_RESULTADOS, [])}
            sd_out = next((s_["id"] for s_ in dado_o.get("sondagens", [])
                           if s_["id"] not in feitas_o),
                          next((s_["id"] for s_ in dado_o.get("sondagens", [])
                                if s_["id"] in feitas_o), None))
            if sd_out is None:
                g.falha(f"mutação não aplicada: {outra} sem sondagem")
            else:
                sem_resultado(dado_o, sd_out)
                cx_dois = com_fonte(cx_ret, outra, dado_o)
                _, texto_base = _codigo(lambda: COER.cmd_validar_buscas(
                    cx_dois, SimpleNamespace(base=outra, json=True)))
                try:
                    relatos_base = json.loads(texto_base).get("relatos", [])
                except (TypeError, ValueError):
                    relatos_base = []
                esperado_out = f"{outra}: sondagem {sd_out} sem resultado registrado"
                esperado_alvo = f"{alvo}: sondagem {sd_ret} sem resultado registrado"
                g.testa(f"`buscas validar --base {outra}` relata só a sondagem da base",
                        esperado_out in relatos_base
                        and esperado_alvo not in relatos_base,
                        f"{relatos_base[:4]}")

                cod_com, _ = _codigo(lambda: COER.cmd_validar_buscas(
                    cx_dois, SimpleNamespace(base=None, json=True)))
                original_rb = COER.relatos_bases
                COER.relatos_bases = lambda c, dd: [
                    x for x in original_rb(c, dd)
                    if getattr(x, "tipo", None) != AH.SONDAGEM_SEM_RESULTADO]
                try:
                    cod_sem, _ = _codigo(lambda: COER.cmd_validar_buscas(
                        cx_dois, SimpleNamespace(base=None, json=True)))
                finally:
                    COER.relatos_bases = original_rb
                g.testa("o relato da sondagem sem resultado não altera o código de saída",
                        cod_com == cod_sem, f"{cod_com.name} != {cod_sem.name}")

                cond = COER._sem_resultado_registrado
                COER._sem_resultado_registrado = lambda fonte, sd_: (
                    fonte["sondagens"][sd_].get("apura", "sintaxe") == "sintaxe"
                    and cond(fonte, sd_))
                try:
                    sobrou = relata_sr(cx_ret, alvo, sd_ret)
                finally:
                    COER._sem_resultado_registrado = cond
                g.testa("com o relato restrito à sondagem de sintaxe, o caso da sondagem "
                        "de retorno falharia", not sobrou, f"{sobrou}")
    import hashlib                                                   # noqa: PLC0415
    from . import temporarios_em                                     # noqa: PLC0415
    bd = next(b["id"] for b in d["bases"] if b["sigla"] == alvo)
    with tempfile.TemporaryDirectory() as tmp:
        temporarios = pathlib.Path(tmp) / "tmp"
        cx = _copia_da_pasta(ctx, alvo, tmp)
        cx = cx.com_config(Configuracao(
            temporarios_em(copy.deepcopy(cx.config.dado), temporarios), cx.config.arquivo))
        reg = pathlib.Path(tmp) / alvo / A.arquivo("sondagens")
        original_texto = reg.read_text(encoding="utf-8")
        roteiro0, resultados0 = F.le_bloco(original_texto, "autoteste")
        # Arquivo sem bloco de resultados: o registro o cria.
        reg.write_text(roteiro0, encoding="utf-8")
        sem_bloco = reg.read_text(encoding="utf-8")
        # Contexto novo, sem cópia em memória: a edição do arquivo por fora do `ctx.grava`
        # deixou a leitura anterior defasada, e a conferência `FonteMudou` da gravação
        # recusaria; a próxima leitura vem do disco.
        cx = cx._copia(fontes={}, lidos={}, destino=None)
        quando = "2026-01-01T10:00"

        def tenta(nome, codigo, trecho=None, **k):
            arg = dict(retornos=[1] * n, leitura=1, data_hora=quando,
                       mensagens=[], exportacao=None)
            arg.update(k)
            antes = reg.read_text(encoding="utf-8")
            cod, texto = _codigo(lambda: registra(
                cx, alvo, sd["id"], arg["retornos"], arg["leitura"], arg["data_hora"],
                mensagens=arg["mensagens"], exportacao=arg["exportacao"]))
            g.testa(f"registro recusado ({codigo.name}): {nome}", cod == codigo
                    and reg.read_text(encoding="utf-8") == antes
                    and (trecho is None or trecho in texto), f"{cod.name} {texto[-160:]}")
            reg.write_text(antes, encoding="utf-8")
            return cod

        tenta("sem data e hora", U, data_hora=None)
        tenta("retornos em número diferente das consultas", U, retornos=[1] * (n + 1))
        tenta("leitura inexistente", U, leitura=len(sd["leituras"]) + 1)
        tenta("mensagem de consulta inexistente", U, f"consulta {n + 1}",
              mensagens=[(str(n + 1), "No results matched your query.")])
        em_data = f"{ctx.config.valor('execucao.pasta')}/{A.I_SD.prefixo}8.ris"
        tenta("exportação fora de `[temporarios] pasta`", U, "[temporarios] pasta",
              exportacao=em_data)
        original = SO.exportacao_nos_temporarios
        SO.exportacao_nos_temporarios = lambda cfg, a: (
            (C_RAIZ / a).resolve(), (C_RAIZ / a).resolve().parent)
        try:
            cod, _ = _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando,
                                              exportacao=em_data))
        finally:
            SO.exportacao_nos_temporarios = original
        reg.write_text(sem_bloco, encoding="utf-8")
        cx = cx._copia(fontes={}, lidos={}, destino=None)
        g.testa("com a recusa da exportação fora dos temporários desligada, o caso da "
                "exportação em data/ falharia", cod != U, cod.name)
        tenta("exportação que não existe", DADOS,
              exportacao=str(temporarios / "sondagens" / "nao-existe.ris"))
        cod, texto = _codigo(lambda: registra(cx, alvo, f"{A.I_SD.prefixo}999", [1], 1,
                                              quando))
        g.testa("registro recusado: sondagem inexistente no roteiro",
                cod == P and reg.read_text(encoding="utf-8") == sem_bloco,
                f"{cod.name} {texto[-120:]}")
        raiz1 = f"{sd['id'].lower()}-2026-01-01"
        raiz2 = f"{sd['id'].lower()}-2026-01-02"

        def le():
            return F.le_bloco(reg.read_text(encoding="utf-8"), "autoteste")[1]

        def arquivos():
            return sorted(p_.relative_to(tmp).as_posix()
                          for p_ in pathlib.Path(tmp).rglob("*") if p_.is_file())

        antes_arq = arquivos()
        cod, saida_r = _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando,
                                                mensagens=[(str(n), "No results matched "
                                                                    "your query.")]))
        r = le()
        g.testa("registro sem arquivo de evidência: gravado no bloco, e nenhum arquivo se "
                "cria", cod == Saida.OK and arquivos() == antes_arq and len(r) == 1,
                f"{cod.name} {arquivos()}")
        g.testa("bloco criado no fim do arquivo, com o roteiro anterior intacto",
                reg.read_text(encoding="utf-8").startswith(sem_bloco)
                and A.BLOCO_RESULTADOS_INICIO in reg.read_text(encoding="utf-8"))
        cons = r[0]["consultas"]
        g.testa("mensagem da interface: a consulta K traz a mensagem, ao lado do texto e do "
                "retorno, e as demais não", cons[n - 1].get("mensagem")
                == "No results matched your query."
                and all("mensagem" not in c for c in cons[:n - 1])
                and {"texto", "retorno"} <= set(cons[n - 1]), f"{cons}")
        g.testa("o resultado registrado traz o selo",
                r[0].get("selo") == F.selo_de(r[0]),
                f"{sorted(r[0])}")
        g.testa("a saída mostra a citação e a situação calculada, sem \"mudança a aplicar\"",
                f"{bd}/{raiz1}" in saida_r and "Situação calculada" in saida_r
                and "Mudança a aplicar" not in saida_r, saida_r[-200:])
        pr = problemas_sondagens_registradas(cx, cx.protocolo())
        g.testa("registro criado por `sondagem executar` é aceito pela conferência",
                not pr, f"{pr[:1]}")
        _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando))
        ids = [x["id"] for x in le()]
        g.testa("registro substitui a mesma sondagem no mesmo dia, com o mesmo id",
                ids == [raiz1], f"{ids}")
        _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, "2026-01-02T10:00"))
        ids = [x["id"] for x in le()]
        g.testa("sondagem refeita em outro dia substitui a anterior, com id novo",
                ids == [raiz2], f"{ids}")
        # Id com sufixo aceito: refeita na mesma data, o resultado mantém o id que a fonte
        # cita; em outra data, ganha o id novo.
        sufixado_ac = sorted(A.IDS_COM_SUFIXO_ACEITOS)[0]
        r_ = selado(dict(le()[0], id=sufixado_ac, data_hora=quando))
        reg.write_text(SO.texto_com_bloco(sem_bloco, [r_], "autoteste"), encoding="utf-8")
        cx = cx._copia(fontes={}, lidos={}, destino=None)
        _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando))
        ids = [x["id"] for x in le()]
        g.testa("refeita na mesma data mantém o id do resultado vigente, inclusive o id com sufixo "
                "com sufixo", ids == [sufixado_ac], f"{ids}")
        original = SO.id_do_registro
        SO.id_do_registro = lambda lista, sd_, q: f"{sd_.lower()}-{q.date().isoformat()}"
        try:
            _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando))
        finally:
            SO.id_do_registro = original
        ids = [x["id"] for x in le()]
        g.testa("sem a manutenção do id, o id com sufixo aceito seria trocado (o caso falharia)",
                ids == [raiz1], f"{ids}")

        # Roteiro preservado byte a byte: o registro sobre o arquivo corrente, com os
        # comentários e o alinhamento do roteiro, muda só o bloco.
        reg.write_text(original_texto, encoding="utf-8")
        cx = cx._copia(fontes={}, lidos={}, destino=None)
        _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, "2026-01-03T10:00"))
        depois = reg.read_text(encoding="utf-8")
        g.testa("roteiro preservado byte a byte: o arquivo muda só dentro do bloco",
                depois.startswith(roteiro0) and depois != original_texto
                and F.le_bloco(depois, "x")[0] == roteiro0, depois[:120])

        def reescreve_tudo(texto, resultados, doc):
            """Gravação que reescreve o arquivo inteiro a partir do dado lido (perde os
            comentários do roteiro)."""
            roteiro, _ = F.le_bloco(texto, doc)
            sem_comentarios = "".join(x for x in roteiro.splitlines(keepends=True)
                                      if not x.lstrip().startswith("#"))
            return sem_comentarios + "\n" + SO.texto_do_bloco(resultados)
        reg.write_text(original_texto, encoding="utf-8")
        cx = cx._copia(fontes={}, lidos={}, destino=None)
        original = SO.texto_com_bloco
        SO.texto_com_bloco = reescreve_tudo
        try:
            _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, "2026-01-03T10:00"))
        finally:
            SO.texto_com_bloco = original
        depois = reg.read_text(encoding="utf-8")
        g.testa("com a gravação reescrevendo o arquivo inteiro, o caso do roteiro preservado "
                "falharia", not depois.startswith(roteiro0) or "#" not in roteiro0,
                depois[:120])
        # Bloco adulterado: um resultado editado à mão recusa o registro com DADOS.
        reg.write_text(original_texto, encoding="utf-8")
        if resultados0:
            adulterado = copy.deepcopy(resultados0)
            adulterado[0]["consultas"][0]["retorno"] += 1
            reg.write_text(roteiro0 + "\n" + SO.texto_do_bloco(adulterado), encoding="utf-8")
            tenta("bloco adulterado (resultado editado à mão)", DADOS,
                  adulterado[0]["id"])
        else:
            g.nao_executa("bloco adulterado: a base não tem resultado registrado", quantos=1)
        # Bloco fora da forma: marcador de fim ausente recusa com DADOS.
        reg.write_text(original_texto.replace(A.BLOCO_RESULTADOS_FIM, "") if resultados0
                       else sem_bloco + A.BLOCO_RESULTADOS_INICIO + "\n", encoding="utf-8")
        tenta("bloco de resultados sem o marcador de fim", DADOS, "marcador de fim")

        # Exportação: hash e contagens calculados do arquivo; a conferência compara o SHA-256
        # só com o arquivo presente.
        reg.write_text(sem_bloco, encoding="utf-8")
        cx = cx._copia(fontes={}, lidos={}, destino=None)
        exp = temporarios / "sondagens" / alvo / "SD_autoteste.ris"
        exp.parent.mkdir(parents=True, exist_ok=True)
        exp.write_text("TY  - JOUR\nTI  - Primeiro\nAB  - resumo\nKW  - termo\n"
                       "DO  - 10.0000/autoteste.1\nER  - \n\nTY  - JOUR\nTI  - Segundo\n"
                       "ER  - \n", encoding="utf-8")
        cod, texto = _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando,
                                              exportacao=str(exp)))
        e_ = le()[0].get("exportacao")
        esperado = {"arquivo": f"sondagens/{alvo}/SD_autoteste.ris",
                    "sha256": hashlib.sha256(exp.read_bytes()).hexdigest(), "registros": 2,
                    "com_titulo": 2, "com_resumo": 1, "com_palavras_chave": 1, "com_doi": 1}
        g.testa("exportação: nome relativo aos temporários, SHA-256 e contagens calculados do "
                "arquivo", cod == Saida.OK and e_ == esperado, f"{cod.name} {e_}")
        sha = "SHA-256"
        dx = cx.protocolo()
        g.testa("exportação presente e inalterada: a conferência não reprova pelo hash",
                not [x for x in problemas_sondagens_registradas(cx, dx) if sha in x])
        exp.write_text(exp.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        alterada = [x for x in problemas_sondagens_registradas(cx, dx) if sha in x]
        g.testa("exportação alterada: a conferência reprova, nomeando o resultado e o arquivo",
                len(alterada) == 1 and raiz1 in alterada[0] and exp.name in alterada[0],
                f"{alterada}")
        original = SO.exportacao_divergente
        SO.exportacao_divergente = lambda *a: None
        try:
            desligada_ = [x for x in problemas_sondagens_registradas(cx, dx) if sha in x]
        finally:
            SO.exportacao_divergente = original
        g.testa("com a conferência do hash desligada, a exportação alterada passa (o caso "
                "falharia)", not desligada_, f"{desligada_[:1]}")
        exp.unlink()
        g.testa("exportação ausente (num clone): a conferência não reprova por isso",
                not [x for x in problemas_sondagens_registradas(cx, dx) if sha in x])

        # Caminho da linha de comando (`buscas sondar`): retornos como pares CONSULTA
        # RETORNO e exportação como arquivo único; sem opções, imprime o roteiro.
        reg.write_text(sem_bloco, encoding="utf-8")
        cx = cx._copia(fontes={}, lidos={}, destino=None)

        def cli(*argv):
            a_, saida_p = _pelo_parser(["buscas", "sondar", "--base", alvo,
                                        "--sondagem", sd["id"], *argv])
            if a_ is None:
                return U, saida_p
            return _codigo(lambda: SO.cmd_executar(cx, a_))

        antes_cli = reg.read_text(encoding="utf-8")
        cod, texto = cli()
        g.testa("buscas sondar sem --retorno imprime o roteiro, sem confundir a exportação "
                "ausente com opção dada",
                cod == Saida.OK and f"#### {sd['id']} —" in texto
                and reg.read_text(encoding="utf-8") == antes_cli, f"{cod.name} {texto[-160:]}")

        valores = [11 + k for k in range(n)]
        completos = [(k + 1, valores[k]) for k in range(n)]
        opcoes = lambda pares: [x for par in pares                  # noqa: E731
                                for x in ("--retorno", str(par[0]), str(par[1]))]
        cod, texto = cli(*opcoes(list(reversed(completos))), "--leitura", "1",
                         "--data-hora", quando, "--gravar")
        r_cli = le()[0] if le() else {}
        g.testa("buscas sondar mapeia --retorno CONSULTA RETORNO pela consulta indicada, em "
                "qualquer ordem",
                cod == Saida.OK and [c.get("retorno") for c in r_cli.get("consultas", [])]
                == valores, f"{cod.name} {r_cli.get('consultas')} {texto[-160:]}")

        exp2 = temporarios / "sondagens" / alvo / "SD_cli.ris"
        exp2.parent.mkdir(parents=True, exist_ok=True)
        exp2.write_text("TY  - JOUR\nTI  - Primeiro\nER  - \n", encoding="utf-8")
        cod, texto = cli(*opcoes(completos), "--leitura", "1", "--data-hora", quando,
                         "--exportacao", str(exp2), "--gravar")
        e_cli = le()[0].get("exportacao") if le() else None
        g.testa("buscas sondar aceita --exportacao ARQUIVO único e grava o hash",
                cod == Saida.OK and e_cli is not None
                and e_cli.get("arquivo") == f"sondagens/{alvo}/SD_cli.ris"
                and e_cli.get("registros") == 1, f"{cod.name} {e_cli} {texto[-160:]}")

        antes_rec = reg.read_text(encoding="utf-8")
        for nome, pares, trechos in (
                ("consulta repetida", completos + [completos[0]], ("repetida", "1")),
                ("consulta faltando", completos[:-1], ("faltam", str(n))),
                ("consulta inexistente", completos[:-1] + [(n + 1, 0)],
                 ("não existe", str(n + 1)))):
            cod, texto = cli(*opcoes(pares), "--leitura", "1", "--data-hora", quando)
            g.testa(f"buscas sondar recusa {nome} em --retorno, sem gravar",
                    cod == U and all(x in texto for x in trechos)
                    and reg.read_text(encoding="utf-8") == antes_rec,
                    f"{cod.name} {texto[-160:]}")

        original_ret = SO.retornos_por_consulta
        SO.retornos_por_consulta = lambda sd_, s_, ret: list(ret)
        try:
            cod2, _ = cli(*opcoes(completos), "--leitura", "1", "--data-hora", quando,
                          "--gravar")
            r2 = le()[0] if le() else {}
        finally:
            SO.retornos_por_consulta = original_ret
        g.testa("com a normalização dos pares desligada, o caso do retorno por consulta falharia",
                not (cod2 == Saida.OK and [c.get("retorno") for c in r2.get("consultas", [])]
                     == valores), f"{cod2.name} {r2.get('consultas')}")

    # Conferência do resultado registrado (`dados validar`), sobre o bloco de uma base com
    # um resultado sintético válido.
    sigla, dado_r = registro_com_sondagem(ctx, d)
    if dado_r is None:
        g.falha("mutação não aplicada: nenhum resultado de sondagem montável")
        return
    bd0 = next(b["id"] for b in d["bases"] if b["sigla"] == sigla)

    def problemas(x):
        return problemas_sondagens_registradas(com_fonte(ctx, sigla, x), d)
    antes = problemas(dado_r)
    g.testa(f"resultado registrado válido aprova [{sigla}]", not antes, f"{antes[:1]}")

    def mutado(mutar, selar=True):
        mut = copy.deepcopy(dado_r)
        mutar(mut[T])
        if selar:
            mut[T] = [selado(x) if isinstance(x, dict) else x for x in mut[T]]
        return mut

    def confere(nome, mutar, trecho, selar=True):
        probs = problemas(mutado(mutar, selar))
        g.testa(f"reprovou: {nome} [{sigla}]", any(trecho in x for x in probs),
                f"problemas {probs[:1]}")

    def desligada(nome, modulo, funcao, substituta, mutar, trecho, selar=True):
        """Com a validação `modulo.funcao` trocada por `substituta` (desligada), o mesmo
        defeito passa: o caso falharia."""
        mut = mutado(mutar, selar)
        original = getattr(modulo, funcao)
        setattr(modulo, funcao, substituta)
        try:
            probs = problemas(mut)
        finally:
            setattr(modulo, funcao, original)
        g.testa(f"com a {nome} desligada, o defeito passa (o caso falharia) [{sigla}]",
                not any(trecho in x for x in probs), f"problemas {probs[:1]}")

    def inexistente(lista):
        lista[-1]["sondagem"] = f"{A.I_SD.prefixo}999"
    confere("resultado de sondagem inexistente no roteiro", inexistente, "não existe no roteiro")
    confere("id de resultado repetido na base",
            lambda lista: lista.append(copy.deepcopy(lista[-1])), "repetido")
    confere("mesma sondagem repetida na base",
            lambda lista: lista.append(dict(copy.deepcopy(lista[-1]),
                                            id=f"{lista[-1]['id'][:-1]}9")),
            "um resultado por sondagem")

    def retirado(lista):
        lista[-1]["estado"] = A.SITUACAO_MEDICAO
    confere("campo `estado`, que vem do roteiro", retirado, "fora do esquema")
    confere("campo `campo_alheio`, nomeando o resultado e o campo",
            lambda lista: lista[-1].update(campo_alheio=["x"]), "campo_alheio")
    desligada("recusa de campo fora do esquema", SO, "campos_fora_do_esquema",
              lambda *a: [], retirado, "fora do esquema")
    confere("leitura que não é inteiro",
            lambda lista: lista[-1].update(leitura="um"), "leitura 'um'")
    confere("leitura que não é nenhuma das declaradas",
            lambda lista: lista[-1].update(leitura=99), "leitura 99")
    confere("`leitura_origem` fora do domínio",
            lambda lista: lista[-1].update(leitura_origem="presumida"),
            "`leitura_origem` = 'presumida' fora do domínio")
    desligada("recusa de `leitura_origem` fora do domínio", SO, "origem_fora_do_dominio",
              lambda *a: None, lambda lista: lista[-1].update(leitura_origem="presumida"),
              "`leitura_origem`")
    for origem in (A.LEITURA_CALCULADA, A.LEITURA_DECLARADA):
        probs = problemas(mutado(lambda lista, o=origem: lista[-1].update(leitura_origem=o)))
        g.testa(f"`leitura_origem` = {origem!r} aprova [{sigla}]", not probs, f"{probs[:1]}")

    def retorno_editado(lista):
        lista[-1]["consultas"][0]["retorno"] += 1
    confere("retorno editado à mão (selo divergente)", retorno_editado, "selo", selar=False)
    desligada("reprovação do selo divergente", SO, "selo_divergente", lambda *a: False,
              retorno_editado, "selo", selar=False)

    # Resultado ainda não levado à fonte: não há o que levar; a situação sai calculada.
    id_r = dado_r[T][-1]["sondagem"]
    sd_r = next(x for x in dado_r["sondagens"] if x["id"] == id_r)
    k_med = next((i for i, x in enumerate(sd_r["leituras"], 1)
                  if x["estado"] == A.SITUACAO_MEDICAO), None)
    if k_med is None:
        g.falha(f"mutação não aplicada: {sd_r['id']} sem leitura de medição")
    else:
        med = mutado(lambda lista: lista[-1].update(leitura=k_med))
        cx_m = com_fonte(ctx, sigla, med)
        el = sd_r["elementos"][0]

        def situacao_de(cx_):
            f_ = le_fonte(cx_, d, sigla)
            return next(x for x in f_["dado"]["sintaxe"]
                        + f_["dado"].get("regras_de_montagem", [])
                        if el in (x.get("elemento"), x.get("texto")))["situacao"]
        g.testa(f"resultado ainda não levado à fonte: o elemento já tem a situação "
                f"`medicao` calculada, e a conferência não reprova por isso [{sigla}]",
                situacao_de(cx_m) == A.SITUACAO_MEDICAO and not problemas(med),
                f"{situacao_de(cx_m)} {problemas(med)[:1]}")
        original = F.situacao_calculada
        F.situacao_calculada = lambda item, *a: (A.SITUACAO_NAO_VERIFICADO, None)
        try:
            sem_calculo = situacao_de(cx_m)
        finally:
            F.situacao_calculada = original
        g.testa(f"com o cálculo da situação desligado, o caso falharia: o elemento volta a "
                f"`nao_verificado` [{sigla}]", sem_calculo == A.SITUACAO_NAO_VERIFICADO,
                sem_calculo)

    confere("id fora da forma de resultado de sondagem",
            lambda lista: lista[-1].update(id=ident(I_EX, 9)), "fora da forma")
    desligada("forma do id", A, "e_id_de_sondagem", lambda *a: True,
              lambda lista: lista[-1].update(id=ident(I_EX, 9)), "fora da forma")
    sufixado = f"{dado_r[T][-1]['id'].split('-')[0]}-2026-01-01-7"
    confere("id com sufixo fora dos aceitos",
            lambda lista: lista[-1].update(id=sufixado), "fora da forma")
    nao_aceitos = [i for i in sorted(A.IDS_COM_SUFIXO_ACEITOS) if not A.e_id_de_sondagem(i)]
    g.testa("os ids com sufixo aceitos têm a forma de resultado de sondagem",
            not nao_aceitos, f"{nao_aceitos}")

    # Bloco fora da forma na leitura: [[resultados]] antes do marcador reprova com DADOS.
    disco = _no_disco(ctx, d, lambda x: bool(x.get(T)))
    if disco:
        bruta = ctx.fonte_bruta(disco, ctx.config.fonte(disco))
        texto_s = bruta["arquivos"]["sondagens"]
        rot, res = F.le_bloco(texto_s, "x")
        fora = rot + SO.texto_do_resultado(res[0]) + "\n" + SO.texto_do_bloco(res[1:])
        cx_f = com_arquivos(ctx, disco, dict(bruta["arquivos"], sondagens=fora))
        cod, texto = _codigo(lambda: le_fonte(cx_f, d, disco))
        g.testa(f"[[resultados]] fora do bloco reprova com DADOS, nomeando a linha [{disco}]",
                cod == DADOS and "fora do bloco" in texto and "linha" in texto,
                f"{cod.name} {texto[-140:]}")
    else:
        g.nao_executa("resultado fora do bloco: nenhuma base com resultado registrado",
                      quantos=1)

    # Citação de sondagem: resolve só no bloco de resultados da própria base, roteada pela
    # forma do id; a de execução, só no registro das execuções.
    rid = dado_r[T][-1]["id"]
    outra = next((b["id"] for b in d["bases"] if b["id"] != bd0), f"{I_BD.prefixo}99")

    def na_nota(linha, funcao, *arquivos, sem_resultado=False):
        """Problemas de `funcao` só na nota injetada (as demais citações da fonte real não
        entram)."""
        x = copy.deepcopy(dado_r)
        x["sintaxe"][0]["nota"] = linha
        if sem_resultado:
            x[T] = [r_ for r_ in x[T] if r_["id"] != rid]
        cx_ = com_fonte(ctx, sigla, x)
        return [str(y) for y in funcao(cx_, d, *arquivos) if "(sintaxe[1].nota)" in str(y)]

    cs = problemas_citacoes_sondagens
    g.testa(f"citação de sondagem registrada aprova, sem o registro das execuções [{sigla}]",
            not na_nota(f"medido ({bd0}/{rid})", cs),
            f"{na_nota(f'medido ({bd0}/{rid})', cs)[:1]}")
    inexistente = f"{A.I_SD.prefixo.lower()}99-2026-01-01"
    inex = na_nota(f"medido ({bd0}/{inexistente})", cs)
    g.testa(f"reprovou: citação de sondagem inexistente no bloco, nomeando a referência e o "
            f"{A.arquivo('sondagens')} [{sigla}]",
            bool(inex) and inexistente in inex[0]
            and A.arquivo("sondagens") in inex[0],
            f"{inex[:1]}")
    g.testa(f"reprovou: citação de sondagem de outra base [{sigla}]",
            any("outra base" in x for x in na_nota(f"medido ({outra}/{rid})", cs)))
    g.testa(f"reprovou: menção ao {A.arquivo('sondagens')} sem citação [{sigla}]",
            bool(na_nota(f"apurada por medição, com as sondagens no "
                         f"`{A.arquivo('sondagens')}`", cs)))
    from ..busca.registro import Registro                        # noqa: PLC0415
    # O registro de ensaio parte do cenário (`cx`), nunca do `ctx` da montagem: os dois
    # registros abaixo são só dado em memória, e a leitura do registro real é conferida pelo
    # caso estático da independência.
    cx = com_fonte(ctx, sigla, dado_r)
    so_exec = Registro(cx, d["bases"], {bd0: {"execucoes": [{"id": rid}]}})
    vazio = Registro(cx, d["bases"], {})
    g.testa(f"reprovou: citação de sondagem existente só no registro das execuções [{sigla}]",
            bool(na_nota(f"medido ({bd0}/{rid})", cs, sem_resultado=True))
            and not na_nota(f"medido ({bd0}/{rid})", problemas_citacoes_execucoes, so_exec))
    g.testa(f"citação de sondagem não é procurada no registro das execuções [{sigla}]",
            not na_nota(f"medido ({bd0}/{rid})", problemas_citacoes_execucoes, vazio))
    g.testa(f"citação de execução não é procurada no bloco de resultados [{sigla}]",
            not na_nota(f"medido ({bd0}/EX-autoteste)", cs))
    g.testa(f"reprovou: citação de execução existente só no bloco de resultados [{sigla}]",
            bool(na_nota(f"medido ({bd0}/EX-autoteste)", problemas_citacoes_execucoes,
                         vazio)))

    # Ordem do roteiro por dependência.
    _, _, texto = gera_base(ctx, d, alvo)
    ordem = re.findall(rf"^#### ({A.I_SD.prefixo}\d+)", texto, re.M)
    pos = {s_: k for k, s_ in enumerate(ordem)}
    viola = [(s_["id"], x) for s_ in dado["sondagens"] for x in s_.get("depende_de", [])
             if pos.get(x, -1) > pos.get(s_["id"], -1)]
    g.testa(f"roteiro em ordem de dependência [{alvo}]", not viola, f"{viola}")

    # Sondagem registrada: sai do roteiro e entra na tabela das registradas da §7, e a
    # dependência dela vem marcada. Resultado sintético, de uma sondagem da qual outra
    # dependa, se houver.
    bd_a = next(b["id"] for b in d["bases"] if b["sigla"] == alvo)
    deps = [(s_["id"], x) for s_ in dado["sondagens"] for x in s_.get("depende_de", [])]
    sd_r = deps[0][1] if deps else dado["sondagens"][0]["id"]
    s_r = next(x for x in dado["sondagens"] if x["id"] == sd_r)
    # Só o resultado da sondagem de que outra depende: a dependente fica no roteiro.
    com_res = copy.deepcopy(dado)
    com_res[T] = [resultado_sintetico(s_r, 1)]
    rid_r = com_res[T][-1]["id"]
    sem_res = copy.deepcopy(dado)
    sem_res[T] = []
    def texto_sem_bloqueio(x):
        """O procedimento composto sem exigir lastro (a cópia sem resultados bloqueia a
        base, e o caso é o da §7)."""
        return da_base(com_fonte(ctx, alvo, x), d, alvo, lastro=False).texto
    com_r = texto_sem_bloqueio(com_res)
    sem_r = texto_sem_bloqueio(sem_res)
    s7_com = com_r.split(A.ESQUELETO["s7"], 1)[1]
    tabela = s7_com.split(A.ESQUELETO["s7_registradas"], 1)[-1] \
        if A.ESQUELETO["s7_registradas"] in s7_com else ""
    conclusao = s_r["leituras"][0]["conclusao"]
    g.testa(f"sondagem registrada sai do roteiro e entra na tabela da §7, com a citação "
            f"[{alvo}]",
            f"#### {sd_r} —" not in com_r and f"| {sd_r} |" in tabela
            and f"({bd_a}/{rid_r})" in tabela and conclusao in tabela
            and f"#### {sd_r} —" in sem_r, f"{sd_r}: {tabela[:160]!r}")
    g.testa(f"sem sondagem registrada, sem a subseção das registradas [{alvo}]",
            A.ESQUELETO["s7_registradas"] not in sem_r
            and A.ESQUELETO["s7_sondagens"] in sem_r)
    if deps:
        g.testa(f"dependência de sondagem registrada marcada \"(registrada)\" [{alvo}]",
                f"{sd_r} (registrada)" in com_r and f"{sd_r} (registrada)" not in sem_r)
    else:
        g.nao_executa("dependência registrada: nenhuma sondagem com `depende_de`", quantos=1)

    # Sondagem sem elemento verificado (medição de retorno): o roteiro não traz a linha dos
    # elementos vazia; com elemento, traz.
    base_v = da_base(ctx, d, alvo)
    sd_v = next((k for k, v in base_v.fonte["sondagens"].items() if v["elementos"]), None)
    if sd_v is None:
        g.nao_executa("linha dos elementos: nenhuma sondagem com elemento verificado",
                      quantos=1)
    else:
        com_el = "\n".join(base_v.roteiro(sd_v))
        fonte_v = copy.deepcopy(base_v.fonte)
        fonte_v["sondagens"][sd_v]["elementos"] = []
        # A fonte com a lista vazia não passa pela validação da gramática (a sintaxe exige o
        # elemento); o roteiro é composto direto sobre a cópia, como o caso quer provar.
        sem_el = "\n".join(PR.roteiro_da_sondagem(
            fonte_v, PC.Composicao(ctx, d, fonte_v, lastro=False), sd_v))
        g.testa(f"sondagem sem elemento verificado não traz a linha dos elementos [{alvo}]",
                "**Elementos verificados:**" in com_el
                and "**Elementos verificados:**" not in sem_el, sem_el[:160])

    # Roteiro de sondagem registrada sob pedido: `sondagem executar` sem `--retorno` imprime o
    # roteiro, com o resultado, e nada grava; com `--retorno`, registra no bloco. A gravação
    # vai ao destino em memória, sem tocar no disco.
    def com_roteiro(x):
        cx_ = com_arquivos(ctx, alvo, textos_de(x))
        le_fonte(cx_, d, alvo)
        return cx_.com_destino_em_memoria()

    def gravado_em(cx_):
        return cx_._destino.get(("fonte", alvo, "sondagens"))

    cx = com_roteiro(com_res)
    antes = gravado_em(cx)
    cod, texto = _codigo(lambda: SO.sonda(cx, alvo, sd_r))
    g.testa(f"`sondagem executar` sem `--retorno` imprime o roteiro completo com o resultado, "
            f"sem gravar [{alvo}]",
            cod == Saida.OK and f"#### {sd_r} —" in texto
            and f"({bd_a}/{rid_r})" in texto and gravado_em(cx) == antes,
            f"{cod.name} {texto[:120]!r}")
    cx0 = com_roteiro(sem_res)
    antes0 = gravado_em(cx0)
    cod, texto = _codigo(lambda: SO.sonda(cx0, alvo, sd_r))
    g.testa(f"`sondagem executar` sem `--retorno`, antes da sondagem: roteiro sem resultado, "
            f"sem gravar [{alvo}]",
            cod == Saida.OK and f"#### {sd_r} —" in texto
            and f"({bd_a}/" not in texto and gravado_em(cx0) == antes0,
            f"{cod.name} {texto[:120]!r}")
    cod, texto = _codigo(lambda: SO.sonda(cx, alvo, f"{A.I_SD.prefixo}999"))
    g.testa(f"`sondagem executar` de sondagem inexistente sai com USO, nomeando-a e a base "
            f"[{alvo}]", cod == U and f"{A.I_SD.prefixo}999" in texto and alvo in texto,
            f"{cod.name} {texto[-120:]}")
    def sem_retorno():
        return SO.sonda(cx0, alvo, sd_r, leitura=1, data_hora="2026-12-02T10:00",
                        saida=lambda *_: None)
    cod, texto = _codigo(sem_retorno)
    g.testa(f"opção de registro sem `--retorno` sai com USO, nomeando `--leitura` e "
            f"`--data-hora`, sem gravar [{alvo}]",
            cod == U and "--leitura" in texto and "--data-hora" in texto
            and gravado_em(cx0) == antes0, f"{cod.name} {texto[-160:]}")
    cod, texto = _desligada(SO, "recusa_registro_sem_retorno", _nada, sem_retorno)
    g.testa(f"com `recusa_registro_sem_retorno` desligada, o caso falharia: a opção de "
            f"registro vira impressão silenciosa [{alvo}]", cod != U, f"{cod}")
    n_r = len(s_r["consultas"])
    cxl = com_roteiro(sem_res)
    antes_r = gravado_em(cxl)
    cod, texto = _codigo(lambda: SO.sonda(cxl, alvo, sd_r, [1] * n_r, 1,
                                          "2026-12-02T10:00", saida=lambda *_: None))
    gravado = gravado_em(cxl)
    registrados = F.le_bloco(gravado, "autoteste")[1] if gravado else []
    g.testa(f"`sondagem executar` com `--retorno` registra o resultado no bloco [{alvo}]",
            cod == Saida.OK and gravado != antes_r
            and any(r.get("sondagem") == sd_r and r.get("data_hora") == "2026-12-02T10:00"
                    for r in registrados),
            f"{cod.name} {(gravado or '')[-120:]!r}")

    # Arquivo de sondagens editado durante o registro (spec "Arquivo de sondagens editado
    # durante o registro de uma sondagem"): o destino em memória alterado depois da leitura
    # recusa com `FonteMudou` (REPROVADO), nomeia o arquivo e deixa o destino com a edição
    # do pesquisador; nada é gravado.
    cxm = com_roteiro(sem_res)
    alvo_sondagens = ("fonte", alvo, "sondagens")
    lido_s = cxm._lidos[alvo_sondagens]
    editado_sondagens = lido_s + "# editado pelo pesquisador durante a execução\n"
    cxm._destino[alvo_sondagens] = editado_sondagens
    from ..erros import FonteMudou                             # noqa: PLC0415
    recusou = None
    try:
        SO.sonda(cxm, alvo, sd_r, [1] * n_r, 1, "2026-12-02T10:00", saida=lambda *_: None)
    except FonteMudou as e:
        recusou = str(e)
    g.testa(f"`sondagem executar` com o arquivo de sondagens editado no meio: `FonteMudou` "
            f"(REPROVADO) nomeia `{A.arquivo('sondagens')}` e nada é gravado, o destino "
            f"ficando com a edição do pesquisador [{alvo}]",
            recusou is not None and A.arquivo("sondagens") in recusou
            and "nada foi gravado" in recusou
            and cxm._destino[alvo_sondagens] == editado_sondagens,
            f"{recusou!r}")
    # Demonstração (por construção): sem a conferência, a recusa não dispara e a gravação
    # passaria, cobrindo a edição do pesquisador; a troca é desfeita em seguida.
    from ..contexto import Contexto                             # noqa: PLC0415
    original_confere = Contexto._mesmo_texto
    Contexto._mesmo_texto = staticmethod(lambda lido, corrente: True)
    passou = False
    try:
        cxd = com_roteiro(sem_res)
        cxd._destino[alvo_sondagens] = editado_sondagens
        SO.sonda(cxd, alvo, sd_r, [1] * n_r, 1, "2026-12-02T10:00", saida=lambda *_: None)
        passou = cxd._destino[alvo_sondagens] != editado_sondagens
    except FonteMudou:
        passou = False
    finally:
        # Sem o envoltório, a classe ficaria com a comparação como método comum (o acesso
        # pela classe devolve a função, não o descritor `staticmethod`).
        Contexto._mesmo_texto = staticmethod(original_confere)
    g.testa(f"sem a conferência do arquivo de sondagens, o registro passaria mesmo com o "
            f"arquivo editado (o caso da recusa reprova) [{alvo}]", passou,
            "ainda recusou sem a conferência")


# ------------------------------------------------------------------------ flexão
def flexao(ctx, g):
    d = ctx.protocolo()
    regulares = [("situational factor", "en", "situational factors"),
                 ("prática pedagógica", "pt", "práticas pedagógicas"),
                 ("método de ensino", "pt", "métodos de ensino"),
                 ("situación de aprendizaje", "es", "situaciones de aprendizaje"),
                 # o adjetivo que segue o núcleo concorda com ele e não é recusado
                 ("modelo conceitual", "pt", "modelos conceituais")]
    for termo, idioma, esperado in regulares:
        try:
            obtido = plural_por_regra(termo, idioma)
        except Indecidivel as e:
            obtido = f"indecidível: {e.motivo}"
        g.testa(f"plural por regra: {termo!r} ({idioma}) → {esperado!r}",
                obtido == esperado, obtido)
    for termo, idioma in [("situação de uso", "pt"), ("educational", "en"),
                          ("educacional", "pt"), ("educativo", "es"),
                          ("teaching and learning", "en")]:
        try:
            plural_por_regra(termo, idioma)
            g.falha(f"indecidível aceito pela regra: {termo!r} ({idioma})")
        except Indecidivel as e:
            g.ok(f"indecidível recusado: {termo!r} ({idioma}) — {e.motivo}")

    # Termo indecidível sem contagem declarada reprova a geração.
    alvo = d["bases"][0]["sigla"]
    cod, texto, acoes = acoes_de(lambda: gera_base(ctx.com_termos(""), d, alvo))
    g.testa(f"flexão indecidível sem contagem declarada reprova a geração [{alvo}]",
            cod == Saida.REPROVADO and "indecidível" in texto
            and any("declarar a contagem" in a
                    and f"buscas gerar --base {alvo} --gravar" in a for a in acoes),
            f"{cod.name} {texto[-120:]} {acoes!r}")

    def declaracao(nome, texto, trecho):
        cod, msg = _codigo(lambda: le_excecoes(ctx.com_termos(texto)))
        g.testa(f"contagem inválida reprova: {nome}", cod == P and trecho in msg,
                f"{cod.name} {msg[-120:]}")
    um = (f'[[termos]]\nfaceta = "{ident(I_FCT, 1)}"\nidioma = "en"\n'
          'termo = "education"\n')
    declaracao("sem origem", um + 'contagem = "nao_contavel"\n', "origem")
    declaracao("contagem fora do domínio", um + 'contagem = "raro"\norigem = "x"\n',
               "fora do domínio")
    declaracao("tabela repetida", (um + 'contagem = "nao_contavel"\norigem = "x"\n') * 2,
               "repetida")
    declaracao("irregular sem formas", um + 'contagem = "irregular"\norigem = "x"\n', "formas")
    declaracao("nao_contavel com formas",
               um + 'contagem = "nao_contavel"\norigem = "x"\nformas = ["x"]\n',
               "não tem `formas`")
    declaracao("`formas` sem `contagem`", um + 'formas = ["x"]\n', "`formas` sem `contagem`")
    declaracao("`origem` sem `contagem`", um + 'origem = "x"\n', "`origem` sem `contagem`")
    # `[[termos]]` é exigida no arquivo que não é vazio: as palavras vão depois dela.
    pal = um + '\n[[palavras]]\nforma = "education"\nidioma = "en"\n'
    declaracao("palavra repetida no idioma",
               pal + 'contagem = "nao_contavel"\norigem = "x"\n' + pal[len(um):]
               + 'contagem = "nao_contavel"\norigem = "x"\n', "repetida")
    declaracao("palavra com `origem` vazia", pal + 'contagem = "nao_contavel"\norigem = ""\n',
               "origem")
    e = le_excecoes(ctx.com_termos(f'[[termos]]\nfaceta = "{ident(I_FCT, 1)}"\nidioma = "en"\n'
                                   'termo = "termo-orfao-autoteste"\n'
                                   'contagem = "nao_contavel"\norigem = "x"\n'))
    g.testa("contagem de termo órfão é relatada", orfas(e, d) == [("termo-orfao-autoteste", "en")])
    g.testa("contagem de termo escrito à mão na fonte (subconjunto, curada) não é órfã",
            orfas(e, d, {"termo-orfao-autoteste"}) == [])
    g.testa("arquivo de termos ausente: nenhuma contagem declarada",
            le_excecoes(ctx.com_termos("")) == {} and not le_excecoes(ctx.com_termos("")).palavras)
    precedencia(ctx, g, d)
    relatos(ctx, g, d)


def _termo_e_palavra(d):
    """(faceta, locução, idioma, palavra principal) de uma locução do quadro de duas ou mais
    palavras em inglês, que a precedência prova; None se o quadro não tem."""
    for f in d["tabelas"]:
        for t in f["termos"]["en"]:
            if len(t.split()) >= 2 and " " in t and "-" not in t.split()[-1]:
                from ..dominio.termos import Indecidivel, plural_por_regra  # noqa: PLC0415
                try:
                    plural_por_regra(t, "en")
                except Indecidivel:
                    continue
                return f["id"], t, "en", t.split()[-1].lower()
    return None


def precedencia(ctx, g, d):
    """O termo prevalece sobre a palavra principal, e a palavra, sobre a regra; a origem da
    forma diz qual valeu. Cada precedência tem o caso que falha quando ela é desligada."""
    from ..dominio import termos as FX                               # noqa: PLC0415
    achado = _termo_e_palavra(d)
    if achado is None:
        g.nao_executa("o quadro não tem locução em inglês de plural decidível pela regra")
        return
    fid, termo, idioma, w = achado
    regra = FX.plural_por_regra(termo, idioma)
    bloco_t = (f'[[termos]]\nfaceta = "{fid}"\nidioma = "{idioma}"\ntermo = "{termo}"\n'
               'contagem = "irregular"\nformas = ["forma do termo"]\norigem = "autoteste"\n')
    bloco_p = (f'[[palavras]]\nforma = "{w}"\nidioma = "{idioma}"\n'
               'contagem = "nao_contavel"\norigem = "autoteste"\n')
    bloco_pi = (f'[[palavras]]\nforma = "{w}"\nidioma = "{idioma}"\n'
                'contagem = "irregular"\nformas = ["forma da palavra"]\n'
                'origem = "autoteste"\n')

    ancora = (f'[[termos]]\nfaceta = "{fid}"\nidioma = "{idioma}"\n'
              'termo = "termo-ancora-autoteste"\n\n')

    def lida(texto):
        return le_excecoes(ctx.com_termos(ancora + texto if texto else ""))
    nada, so_p, so_pi, so_t, ambas = (lida(""), lida(bloco_p), lida(bloco_pi), lida(bloco_t),
                                       lida(bloco_t + "\n" + bloco_p))
    g.testa("precedência: sem declaração, a regra, com origem `regra`",
            FX.formas(termo, idioma, nada) == [(regra, FX.ORIGEM_REGRA)])
    g.testa("precedência: a palavra principal não contável vale para a locução",
            FX.formas(termo, idioma, so_p) == [] and FX.nao_contavel(termo, idioma, so_p))
    obtido = FX.formas(termo, idioma, so_pi)
    g.testa("precedência: a palavra principal irregular troca só a palavra, com origem "
            "`palavra <palavra>`",
            len(obtido) == 1 and obtido[0][0].endswith("forma da palavra")
            and obtido[0][1] == f"{FX.ORIGEM_PALAVRA} {w}", f"{obtido}")
    g.testa("precedência: a contagem do termo vale, com origem `termo`",
            FX.formas(termo, idioma, so_t) == [("forma do termo", FX.ORIGEM_TERMO)])
    g.testa("precedência: o termo prevalece sobre a palavra principal",
            FX.formas(termo, idioma, ambas) == [("forma do termo", FX.ORIGEM_TERMO)]
            and not FX.nao_contavel(termo, idioma, ambas))

    class SemTermo(FX.Excecoes):
        def get(self, *a, **k):
            return None
    sem_termo = SemTermo(palavras=ambas.palavras)
    g.testa("precedência do termo desligada: a palavra valeria sobre o termo (o caso "
            "falharia)", FX.formas(termo, idioma, sem_termo) == [], f"{FX.formas(termo, idioma, sem_termo)}")
    original = FX._da_palavra
    FX._da_palavra = lambda *a: (None, None)
    try:
        sem_palavra = FX.formas(termo, idioma, so_p)
    finally:
        FX._da_palavra = original
    g.testa("precedência da palavra desligada: a regra valeria no lugar da palavra (o caso "
            "falharia)", sem_palavra == [(regra, FX.ORIGEM_REGRA)], f"{sem_palavra}")


def relatos(ctx, g, d):
    """O arquivo de termos declara de mais ou de menos sem reprovar: a contagem de termo que
    repete a da palavra principal é `redundante`, e a palavra cujas locuções declaram todas a
    mesma contagem é `candidata`."""
    from ..dominio import termos as FX                               # noqa: PLC0415
    achado = _termo_e_palavra(d)
    if achado is None:
        g.nao_executa("o quadro não tem locução em inglês para os relatos de contagem")
        return
    fid, termo, idioma, w = achado

    def nt(termo_, contagem="nao_contavel"):
        return (f'[[termos]]\nfaceta = "{fid}"\nidioma = "{idioma}"\ntermo = "{termo_}"\n'
                f'contagem = "{contagem}"\norigem = "autoteste"\n')
    palavra = (f'[[palavras]]\nforma = "{w}"\nidioma = "{idioma}"\n'
               'contagem = "nao_contavel"\norigem = "autoteste"\n')

    ancora = (f'[[termos]]\nfaceta = "{fid}"\nidioma = "{idioma}"\n'
              'termo = "termo-ancora-autoteste"\n\n')

    def tipos(texto):
        return [t for t, _ in FX.relatos_de_contagem(ctx.com_termos(ancora + texto), d)]
    g.testa("relato `redundante`: contagem do termo igual à da palavra principal",
            "redundante" in tipos(nt(termo) + "\n" + palavra), f"{tipos(nt(termo) + palavra)}")
    g.testa("sem relato `redundante` quando a contagem do termo difere da da palavra",
            "redundante" not in tipos(nt(termo, "vetada").replace(
                'contagem = "vetada"', 'contagem = "vetada"\nformas = ["x"]') + "\n" + palavra))
    original = FX._da_palavra
    FX._da_palavra = lambda *a: (None, None)
    try:
        sem_palavra = tipos(nt(termo) + "\n" + palavra)
    finally:
        FX._da_palavra = original
    g.testa("relato `redundante` sem a leitura da palavra principal: não sairia (o caso "
            "falharia)", "redundante" not in sem_palavra, f"{sem_palavra}")
    grupos = {}
    for f in d["tabelas"]:
        for t in f["termos"][idioma]:
            if len(t.split()) >= 2:
                grupos.setdefault(FX.principal(t, idioma), []).append((f["id"], t))
    par = next(((p, v) for p, v in sorted(grupos.items()) if len(v) >= 2), None)
    if par is None:
        g.nao_executa("nenhuma palavra principal tem duas locuções no quadro: o relato "
                      "`candidata` não tem do que partir", quantos=2)
        return
    palavra_p, locs = par
    texto = "\n".join(
        f'[[termos]]\nfaceta = "{fi}"\nidioma = "{idioma}"\ntermo = "{t}"\n'
        'contagem = "nao_contavel"\norigem = "autoteste"\n' for fi, t in locs)
    g.testa("relato `candidata`: duas locuções da mesma palavra com a mesma contagem",
            "candidata" in tipos(texto), f"{tipos(texto)}")
    decl = (f'[[palavras]]\nforma = "{palavra_p}"\nidioma = "{idioma}"\n'
            'contagem = "nao_contavel"\norigem = "autoteste"\n')
    g.testa("sem relato `candidata` com a palavra já declarada em `[[palavras]]`",
            "candidata" not in tipos(texto + "\n" + decl), f"{tipos(texto + decl)}")


# ------------------------------------------------------- consulta de sondagem por referência
def _consultas(dado):
    """[(índice da sondagem, índice da consulta, consulta)] de todas as sondagens."""
    return [(i, k, c) for i, s in enumerate(dado.get("sondagens", []))
            for k, c in enumerate(s["consultas"])]


def _onde(dado, i, k):
    return (dado["sondagens"][i]["id"], f"consulta {k + 1}")


def _tokens(texto):
    return re.findall(r'"[^"]+"|[^\s()]+', texto)


def referencias(ctx, g):
    """Consulta por referência (`expressao`): a recusa na leitura da fonte, a resolução na
    composição e o texto resolvido no registro. As bases vêm da estrutura das fontes."""
    from .. import sondagens as SO
    d = ctx.protocolo()

    def acha(cond):
        """(sigla, dado, i, k) da primeira consulta que satisfaz `cond`."""
        for b in d["bases"]:
            dado = fonte_de(ctx, d, b["sigla"])
            for i, k, c in _consultas(dado):
                if cond(dado, c):
                    return b["sigla"], dado, i, k
        return None

    def simples(dado, c):
        return "expressao" in c and not any(x in c for x in ("consulta",) + A.TRANSFORMACOES)

    def le(sigla, dado):
        cx = com_fonte(ctx, sigla, dado)
        return lambda: le_fonte(cx, d, sigla)

    def compoe(sigla, dado, classe=None):
        cx = com_fonte(ctx, sigla, dado)
        return lambda: (classe or PC.Composicao)(cx, d, le_fonte(cx, d, sigla))

    def reprova(nome, funcao, trechos, sigla):
        cod, texto = _codigo(funcao)
        faltam = [x for x in trechos if x not in texto]
        g.testa(f"reprovou (PROTOCOLO_ILEGIVEL): {nome} [{sigla}]", cod == P and not faltam,
                f"{cod.name}, faltou {faltam} — {texto[-160:]}")

    ref = acha(simples)
    if ref is None:
        g.falha("mutação não aplicada: nenhuma consulta por referência sem transformação")
        return
    sigla, dado0, i, k = ref
    sd, cons = _onde(dado0, i, k)
    lit = acha(lambda x, c: "texto" in c)

    def muda(base, mutar):
        sig, dado = base
        x = copy.deepcopy(dado)
        mutar(x)
        if x == dado:
            g.falha("mutação não aplicada")
        return sig, x

    base_ref = (sigla, dado0)

    # -- camada da fonte (leitura)
    def na_ref(**mud):
        def mutar(x):
            c = x["sondagens"][i]["consultas"][k]
            for chave, valor in mud.items():
                if valor is None:
                    c.pop(chave, None)
                else:
                    c[chave] = valor
        return muda(base_ref, mutar)
    reprova("`texto` e `expressao` juntos", le(*na_ref(texto="TS=(x)")),
            (sd, cons, "juntos"), sigla)
    reprova("nem `texto` nem `expressao`", le(*na_ref(expressao=None)),
            (sd, cons, "nem `texto` nem `expressao`"), sigla)
    fora = f"{I_EB.prefixo}{len(d['expressoes']) + 1}"
    reprova("expressão inexistente", le(*na_ref(expressao=fora)), (sd, cons, fora), sigla)
    reprova("`metade` com parte fora de {1, 2}",
            le(*na_ref(metade={"faceta": d["facetas"][0]["id"], "parte": 3})),
            (sd, cons, "parte 3"), sigla)
    reprova("`metade` de faceta inexistente",
            le(*na_ref(metade={"faceta": ident(I_FCT, 99), "parte": 1})),
            (sd, cons, ident(I_FCT, 99)), sigla)
    reprova("`metade` fora da forma", le(*na_ref(metade={"faceta": d["facetas"][0]["id"]})),
            (sd, cons, "exige `faceta`"), sigla)
    sem = acha(lambda x, c: isinstance(x["composicao"]["proximidade"], str))
    if sem is None:
        g.falha("mutação não aplicada: nenhuma base sem proximidade com sondagem")
    else:
        s2, dado2, i2, k2 = sem

        def sem_prox(x):
            c = x["sondagens"][i2]["consultas"][k2]
            c.pop("texto", None)
            c.update(expressao=d["expressao_geral"], sem_proximidade=True)
        reprova("`sem_proximidade` na base sem proximidade",
                le(*muda((s2, dado2), sem_prox)),
                (_onde(dado2, i2, k2)[0], "sem_proximidade"), s2)
    if lit is None:
        g.falha("mutação não aplicada: nenhuma consulta literal")
    else:
        s3, dado3, i3, k3 = lit
        b3 = (s3, dado3)
        sd3, cons3 = _onde(dado3, i3, k3)
        cor = next((f["cor"] for f in dado3["composicao"]["facetas"] if f.get("cor")), None)

        def prosa(texto):
            return muda(b3, lambda x: x["sondagens"][i3]["consultas"][k3].update(texto=texto))
        reprova("consulta em prosa com identificador de expressão",
                le(*prosa(f"o bloco de {d['expressao_geral']} no {A.LOCUCAO_REFERENCIA}")),
                (sd3, cons3, repr(d["expressao_geral"]), "expressao"), s3)
        reprova("consulta em prosa com a locução", le(*prosa(f"copiar do "
                                                             f"{A.LOCUCAO_REFERENCIA}")),
                (sd3, cons3, A.LOCUCAO_REFERENCIA), s3)
        if cor:
            reprova("consulta em prosa com a cor de uma faceta",
                    le(*prosa(f"a faceta {cor} inteira")), (sd3, cons3, cor), s3)
        reprova("`consulta` declarada com `texto`",
                le(*muda(b3, lambda x: x["sondagens"][i3]["consultas"][k3].update(
                    consulta=A.CONSULTA_MAIS_LONGA))), (sd3, cons3, "só se declaram"), s3)
        cod, texto = _codigo(le(*b3))
        g.testa(f"consulta literal comum não reprova [{s3}]", cod == Saida.OK, texto[-120:])
        # Conferência de marcas desligada: a consulta em prosa passaria (o caso falharia).
        original = F.marcas_de_referencia
        F.marcas_de_referencia = lambda *a: []
        try:
            cod, _ = _codigo(le(*prosa(f"o bloco de {d['expressao_geral']} no "
                                       f"{A.LOCUCAO_REFERENCIA}")))
        finally:
            F.marcas_de_referencia = original
        g.testa(f"com a conferência de marcas desligada, a consulta em prosa passa (o caso "
                f"falharia) [{s3}]", cod == Saida.OK, cod.name)

    # -- camada da composição (resolução). Sem o resultado da sondagem: o bloco da expressão
    # fica na §4 e a consulta resolvida sai no roteiro da sondagem (`sondagem executar`), que é a
    # via da sondagem que bloqueia a base. Composta sem exigir lastro, porque a sondagem pode
    # sustentar capacidade.
    sem_res_sd = copy.deepcopy(base_ref[1])
    sem_res_sd[A.TABELA_RESULTADOS] = [r for r in sem_res_sd.get(A.TABELA_RESULTADOS, [])
                                       if r.get("sondagem") != sd]
    cx0 = com_fonte(ctx, sigla, sem_res_sd)
    base0 = da_base(cx0, d, sigla, lastro=False)
    fonte0, comp0 = base0.fonte, base0.comp
    texto0 = base0.texto
    alvo = dado0["sondagens"][i]["consultas"][k]["expressao"]
    bloco = comp0.expressoes[alvo]["consultas"][0]["texto"]
    resolvido = comp0.sondagens[sd][k]["texto"]
    roteiro_sd = "\n".join(base0.roteiro(sd))
    g.testa(f"consulta por referência igual ao bloco de {alvo} na §4, e a resolvida no "
            f"roteiro da sondagem [{sigla}]",
            resolvido == bloco and f"```\n{bloco}\n```" in texto0.split(
                A.ESQUELETO["s4"])[1] and f"```\n{resolvido}\n```" in roteiro_sd,
            f"{len(resolvido)} × {len(bloco)}")

    # Strings alteradas: o bloco da sondagem acompanha a composição, sem edição da fonte.
    marca = "zzstringalterada"

    class Alterada(PC.Composicao):
        def _parte(self, fid, campo_q):
            p = super()._parte(fid, campo_q)
            return dict(p, termos=list(p["termos"]) + [marca])

    def acompanha(classe):
        comp = compoe(*base_ref, classe=classe)()
        novo = comp.expressoes[alvo]["consultas"][0]["texto"]
        r = comp.sondagens[sd][k]["texto"]
        return marca in novo and novo != bloco and r == novo
    g.testa(f"com as strings alteradas, a consulta por referência acompanha {alvo} [{sigla}]",
            acompanha(Alterada))

    class Congelada(Alterada):
        def resolve(self, sd_, k_, c):
            r = super().resolve(sd_, k_, c)
            return dict(r, texto=resolvido) if sd_ == sd and k_ == k + 1 else r
    g.testa(f"com a consulta congelada no texto anterior, o caso falharia [{sigla}]",
            not acompanha(Congelada))
    sem_bloco =next((e for e, x in comp0.expressoes.items() if not x["consultas"]), None)

    def derivada(x):
        x["sondagens"][i]["consultas"][k]["expressao"] = alvo
        next(e for e in x["execucao"]["expressoes"] if e["id"] == alvo)["estatuto"] = "derivada"
    if sem_bloco is None:
        reprova("expressão sem bloco na base", compoe(*muda(base_ref, derivada)),
                (sd, cons, "não tem bloco"), sigla)
    else:
        reprova("expressão sem bloco na base", compoe(*na_ref(expressao=sem_bloco)),
                (sd, cons, "não tem bloco"), sigla)

    longa = acha(lambda x, c: c.get("consulta") == A.CONSULTA_MAIS_LONGA)
    if longa is None:
        # Nenhuma fonte real referencia a consulta mais longa de expressão particionada: o
        # caso a declara na cópia, trocando a consulta de uma sondagem pela referência
        # `mais_longa` à primeira expressão que a base particiona.
        for b_ in d["bases"]:
            dado_l = fonte_de(ctx, d, b_["sigla"])
            comp_l = compoe(b_["sigla"], dado_l)()
            alvo_l = next((e for e, x in comp_l.expressoes.items()
                           if len({len(c["texto"]) for c in x["consultas"]}) > 1), None)
            achada = next(((i_, k_) for i_, k_, c in _consultas(dado_l)
                           if "expressao" not in c and "texto" in c), None)
            if alvo_l is None or achada is None:
                continue
            i_, k_ = achada
            c_ = dado_l["sondagens"][i_]["consultas"][k_]
            c_.pop("texto")
            c_.update(expressao=alvo_l, consulta=A.CONSULTA_MAIS_LONGA)
            longa = (b_["sigla"], dado_l, i_, k_)
            break
    if longa is None:
        g.falha("mutação não aplicada: nenhuma consulta `mais_longa`")
    else:
        s4, dado4, i4, k4 = longa
        b4 = (s4, dado4)
        sd4, cons4 = _onde(dado4, i4, k4)
        comp4 = compoe(*b4)()
        e4 = dado4["sondagens"][i4]["consultas"][k4]["expressao"]
        cs = comp4.expressoes[e4]["consultas"]
        maior = max(len(c["texto"]) for c in cs)
        primeira = next(c for c in cs if len(c["texto"]) == maior)
        r4 = comp4.sondagens[sd4][k4]
        g.testa(f"`mais_longa` é a primeira consulta de maior comprimento de {e4} [{s4}]",
                len(cs) > 1 and r4["texto"] == primeira["texto"]
                and f"consulta {primeira['id']}" in r4["origem"], r4["origem"])

        def na4(**mud):
            return muda(b4, lambda x: x["sondagens"][i4]["consultas"][k4].update(mud))
        reprova("expressão de várias consultas sem `consulta`",
                compoe(*muda(b4, lambda x: x["sondagens"][i4]["consultas"][k4].pop(
                    "consulta"))), (sd4, cons4, "declarar `consulta`"), s4)
        reprova("consulta inexistente na expressão", compoe(*na4(consulta="999z")),
                (sd4, cons4, "'999z' não existe"), s4)
        reprova("transformação em expressão de várias consultas",
                compoe(*na4(metade={"faceta": d["facetas"][0]["id"], "parte": 1})),
                (sd4, cons4, "consulta única"), s4)

    prox = acha(lambda x, c: c.get("sem_proximidade"))
    if prox is None:
        g.falha("mutação não aplicada: nenhuma consulta com `sem_proximidade`")
    else:
        s5, dado5, i5, k5 = prox
        b5 = (s5, dado5)
        sd5, cons5 = _onde(dado5, i5, k5)
        comp5 = compoe(*b5)()
        c5 = dado5["sondagens"][i5]["consultas"][k5]
        teste = comp5.expressoes[c5["expressao"]]["consultas"][0]["texto"]
        controle = comp5.sondagens[sd5][k5]["texto"]
        p = comp5.fonte["proximidade"]
        op = f" {p['operador']}/{p['distancia']} "
        g.testa(f"`sem_proximidade` difere do teste só no operador [{s5}]",
                controle != teste and teste.count(op) == 1
                and teste.replace(op, " AND ") == controle, f"{controle[:80]}")

        class SemEfeito(PC.Composicao):
            def _ancoras(self, partes, sem_proximidade=False, distancia=None):
                return super()._ancoras(partes, False, distancia)
        reprova("com a composição que ignora `sem_proximidade`, a transformação sem efeito",
                compoe(*b5, classe=SemEfeito), (sd5, cons5, "não muda a consulta"), s5)

        # Teto: a resolução reprova o texto acima do teto (composição que o alonga).
        def teto_justo(x):
            # O teto cabe a consulta de cada expressão e a de cada consulta resolvida de
            # sondagem, menos a `sem_proximidade`, que o caso alonga.
            outras = [len(t["texto"]) for sd_, ts in comp5.sondagens.items()
                      for k_, t in enumerate(ts) if (sd_, k_) != (sd5, k5)]
            x["cobertura"]["teto"] = max([len(c["texto"]) for e in comp5.expressoes.values()
                                          for c in e["consultas"]] + outras)

        class Alonga(PC.Composicao):
            # Só a consulta `sem_proximidade` se alonga: o caso mede a dela.
            def _transformada(self, ident, onde, sem_prox, *a, **k):
                t = super()._transformada(ident, onde, sem_prox, *a, **k)
                return t + " " * (self.fonte["teto"] or 0) if sem_prox else t
        reprova("consulta resolvida acima do teto",
                compoe(*muda(b5, teto_justo), classe=Alonga), (sd5, cons5, "passa do teto"),
                s5)

    met = acha(lambda x, c: c.get("metade"))
    if met is None:
        g.falha("mutação não aplicada: nenhuma consulta com `metade`")
    else:
        s6, dado6, i6, _ = met
        b6 = (s6, dado6)
        sd6 = dado6["sondagens"][i6]["id"]
        cs6 = dado6["sondagens"][i6]["consultas"]
        partes = {c["metade"]["parte"]: k for k, c in enumerate(cs6) if c.get("metade")}
        fid = next(c["metade"]["faceta"] for c in cs6 if c.get("metade"))
        e6 = next(c["expressao"] for c in cs6 if c.get("metade"))

        def confere_metades(classe=None):
            comp6 = compoe(*b6, classe=classe)()
            termos = [PC.literal(t, comp6.aspas) for t in comp6.strings[fid]["termos"]]
            inteira = comp6.expressoes[e6]["consultas"][0]["texto"]
            da = [[t for t in _tokens(comp6.sondagens[sd6][partes[n]]["texto"]) if t in termos]
                  for n in sorted(partes)]
            return (sorted(partes) == list(A.METADE_PARTES) and all(da)
                    and da[0] + da[1] == termos
                    and [t for t in _tokens(inteira) if t in termos] == termos)
        g.testa(f"`metade`: a união das partes é a string da faceta {fid}, em ordem [{s6}]",
                confere_metades())

        class SemMetade(PC.Composicao):
            def _transformada(self, ident, onde, sem_prox, metade, *resto, **k):
                return super()._transformada(ident, onde, sem_prox, None, *resto, **k)
        g.testa(f"com a `metade` desligada, a conferência das partes falha [{s6}]",
                not confere_metades(SemMetade))

    # -- `distancia`: o mesmo operador de proximidade, com outra distância
    dist = acha(lambda x, c: c.get("distancia") is not None)
    if dist is None:
        g.falha("mutação não aplicada: nenhuma consulta com `distancia`")
    else:
        s7, dado7, i7, k7 = dist
        b7 = (s7, dado7)
        sd7, cons7 = _onde(dado7, i7, k7)
        c7 = dado7["sondagens"][i7]["consultas"][k7]
        comp7 = compoe(*b7)()
        p7 = comp7.fonte["proximidade"]
        op7 = f" {p7['operador']}/{p7['distancia']} "
        bloco7 = comp7.expressoes[c7["expressao"]]["consultas"][0]["texto"]
        r7 = comp7.sondagens[sd7][k7]
        g.testa(f"`distancia` difere do bloco só na distância do operador [{s7}]",
                bloco7.count(op7) == 1 and r7["texto"] == bloco7.replace(
                    op7, f" {p7['operador']}/{c7['distancia']} ")
                and f"distância {c7['distancia']}" in r7["origem"], r7["origem"])

        class SemDistancia(PC.Composicao):
            def _ancoras(self, partes, sem_proximidade=False, distancia=None):
                return super()._ancoras(partes, sem_proximidade, None)
        reprova("com a composição que ignora `distancia`, a transformação sem efeito",
                compoe(*b7, classe=SemDistancia), (sd7, cons7, "não muda a consulta"), s7)

        def na7(**mud):
            def mutar(x):
                c = x["sondagens"][i7]["consultas"][k7]
                for chave, valor in mud.items():
                    if valor is None:
                        c.pop(chave, None)
                    else:
                        c[chave] = valor
            return muda(b7, mutar)
        reprova("`distancia` igual à da base", le(*na7(distancia=p7["distancia"])),
                (sd7, cons7, "a mesma da base"), s7)
        reprova("`distancia` que não é inteiro positivo", le(*na7(distancia=0)),
                (sd7, cons7, "inteiro positivo"), s7)
        reprova("`sem_proximidade` e `distancia` juntas", le(*na7(sem_proximidade=True)),
                (sd7, cons7, "juntas"), s7)
        semprox = None
        for b in d["bases"]:
            dado_b = fonte_de(ctx, d, b["sigla"])
            if dado_b["composicao"].get("proximidade") == "nenhum":
                ik = next(((i_, k_) for i_, k_, c in _consultas(dado_b) if "expressao" in c),
                          None)
                if ik:
                    semprox = (b["sigla"], dado_b) + ik
                    break
        if semprox is None:
            g.falha("mutação não aplicada: nenhuma base sem proximidade com consulta por "
                    "referência")
        else:
            s8, dado8, i8, k8 = semprox
            sd8, cons8 = _onde(dado8, i8, k8)
            reprova("`distancia` numa base sem proximidade",
                    le(*muda((s8, dado8), lambda x: x["sondagens"][i8]["consultas"][
                        k8].update(distancia=15))), (sd8, cons8, "sem proximidade"), s8)

    # -- `restricao`: grupo fora do protocolo, unido por AND, antes dos filtros
    res = acha(lambda x, c: c.get("restricao"))
    if res is None:
        g.falha("mutação não aplicada: nenhuma consulta com `restricao`")
    else:
        s9, dado9, i9, k9 = res
        b9 = (s9, dado9)
        sd9, cons9 = _onde(dado9, i9, k9)
        c9 = dado9["sondagens"][i9]["consultas"][k9]
        termos9 = c9["restricao"]["termos"]

        def confere_restricao(classe=None):
            comp = compoe(*b9, classe=classe)()
            r = comp.sondagens[sd9][k9]
            ancora = comp.fonte["composicao"][d["facetas"][0]["id"]]
            grupo9 = PC.grupo(termos9, ancora["campo"], ancora["forma"], comp.aspas)
            filtros = [x for x in comp.clausulas if x in r["texto"]]
            pos_f = min((r["texto"].index(x) for x in filtros), default=len(r["texto"]))
            return (f" AND {grupo9}" in r["texto"]
                    and r["texto"].index(grupo9) < pos_f
                    and A.MARCA_FORA_DO_PROTOCOLO in r["origem"]
                    and all(f"`{t}`" in r["origem"] for t in termos9)), r
        ok9, r9 = confere_restricao()
        g.testa(f"`restricao`: grupo no campo das âncoras, antes dos filtros, marcado fora do "
                f"protocolo [{s9}]", ok9, r9["origem"])

        class SemRestricao(PC.Composicao):
            def _texto(self, ancoras, outros, sem_proximidade=False, distancia=None,
                       restricao=None, sementes=None, sem_exclusao=False):
                return super()._texto(ancoras, outros, sem_proximidade, distancia, None,
                                      sementes, sem_exclusao)
        g.testa(f"com a `restricao` desligada, a conferência do grupo falha [{s9}]",
                not confere_restricao(SemRestricao)[0])

        class SemMarca(PC.Composicao):
            def resolve(self, sd_, k_, c):
                r = super().resolve(sd_, k_, c)
                return dict(r, origem=(r["origem"] or "").replace(A.MARCA_FORA_DO_PROTOCOLO,
                                                                  ""))
        g.testa(f"sem a marca \"fora do protocolo\" no roteiro, a conferência falha [{s9}]",
                not confere_restricao(SemMarca)[0])
        reprova("`restricao` com lista vazia",
                le(*muda(b9, lambda x: x["sondagens"][i9]["consultas"][k9].update(
                    restricao={"termos": []}))), (sd9, cons9, "lista vazia"), s9)
        reprova("`restricao` fora da forma",
                le(*muda(b9, lambda x: x["sondagens"][i9]["consultas"][k9].update(
                    restricao={"termo": "x"}))), (sd9, cons9, "exige só `termos`"), s9)

        # Registro: o literal resolvido da consulta transformada traz os termos da restrição.
        n9 = len(dado9["sondagens"][i9]["consultas"])
        txt9 = _registro_capturado(com_fonte(ctx, *b9), s9, sd9, n9, k9) or ""
        g.testa(f"registro grava o literal da consulta com `restricao` [{s9}]",
                txt9 == r9["texto"] and all(t in txt9 for t in termos9), txt9[-80:])

    # -- strings alteradas: as consultas com `distancia` e com `restricao` acompanham a
    # composição, sem edição da fonte, e a transformação continua aplicada.
    for nome_t, achado_t in (("distancia", dist), ("restricao", res)):
        if achado_t is None:
            continue
        st, dadot, it, kt = achado_t
        sdt, _ = _onde(dadot, it, kt)
        ct = dadot["sondagens"][it]["consultas"][kt]
        antes_t = compoe(st, dadot)().sondagens[sdt][kt]["texto"]

        def aplicada(texto, ct=ct, nome_t=nome_t):
            if nome_t == "distancia":
                return f"/{ct['distancia']} " in texto
            return all(t in texto for t in ct["restricao"]["termos"])

        def acompanha_t(classe, st=st, dadot=dadot, sdt=sdt, kt=kt,
                        antes_t=antes_t, aplicada=aplicada):
            r = compoe(st, dadot, classe=classe)().sondagens[sdt][kt]["texto"]
            return marca in r and r != antes_t and aplicada(r)
        g.testa(f"com as strings alteradas, a consulta com `{nome_t}` acompanha a composição "
                f"[{st}]", acompanha_t(Alterada))

        class CongeladaT(Alterada):
            def resolve(self, sd_, k_, c, sdt=sdt, kt=kt, antes_t=antes_t):
                r = super().resolve(sd_, k_, c)
                return dict(r, texto=antes_t) if sd_ == sdt and k_ == kt + 1 else r
        g.testa(f"com a consulta com `{nome_t}` congelada no texto anterior, o caso falharia "
                f"[{st}]", not acompanha_t(CongeladaT))

    # -- registro: o texto resolvido, não a referência
    if True:
        n = len(dado0["sondagens"][i]["consultas"])
        cx = com_fonte(ctx, *base_ref)

        def gravado():
            return _registro_capturado(cx, sigla, sd, n, k)
        texto_reg = gravado()
        g.testa(f"registro grava o texto resolvido de {alvo}, não a referência [{sigla}]",
                texto_reg == bloco, f"{(texto_reg or '')[:80]!r}")

        class Referencia(PC.Composicao):
            def resolve(self, sd_, k_, c):
                r = super().resolve(sd_, k_, c)
                return dict(r, texto=c.get("expressao") or r["texto"])
        texto_ref = _registro_capturado(cx.com_composicao(Referencia), sigla, sd, n, k)
        g.testa(f"com o registro gravando a referência, o caso falharia [{sigla}]",
                texto_ref is not None and texto_ref != bloco, f"{texto_ref!r}")


def restricao_as_sementes(ctx, g):
    """Restrição às sementes (`sementes = true`): o grupo com expressão e transformação, o
    controle só com as sementes, a semente sem DOI fora do grupo, o grupo que acompanha o
    arquivo de sementes alterado, o texto resolvido no registro e cada recusa dos
    requisitos "Restrição às sementes sem lastro reprova" e "Forma da consulta com sementes
    reprova". Cada caso se prova com a composição ou a recusa desligada."""
    from .. import sondagens as SO
    d = ctx.protocolo()

    def compoe(sigla, dado, protocolo=None, classe=None):
        protocolo = d if protocolo is None else protocolo
        cx = com_fonte(ctx, sigla, dado)
        return (classe or PC.Composicao)(cx, protocolo, le_fonte(cx, protocolo, sigla),
                                         lastro=False)

    def leitura(sigla, dado, protocolo=None):
        protocolo = d if protocolo is None else protocolo
        cx = com_fonte(ctx, sigla, dado)
        return lambda: le_fonte(cx, protocolo, sigla)

    # Base com `[composicao] doi` e uma consulta por referência com `distancia`: a mesma
    # que já prova a transformação em `referencias`.
    alvo = None
    for b in d["bases"]:
        sigla = b["sigla"]
        dado = fonte_de(ctx, d, sigla)
        if not dado.get("composicao", {}).get("doi"):
            continue
        for i, s in enumerate(dado.get("sondagens", [])):
            for k, c in enumerate(s["consultas"]):
                if "expressao" in c and c.get("distancia") is not None:
                    alvo = (sigla, dado, i, k)
                    break
            if alvo is not None:
                break
        if alvo is not None:
            break
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma consulta com `expressao` e `distancia` em "
                "base com `[composicao] doi`")
        return
    sigla, dado0, i0, k0 = alvo
    sd0 = dado0["sondagens"][i0]["id"]
    cons0 = f"consulta {k0 + 1}"
    c0 = dado0["sondagens"][i0]["consultas"][k0]
    modelo = dado0["composicao"]["doi"]
    esperadas = [s for s in d["sementes"] if sigla in s["bases"]]
    grupo0, incluidas0, sem_doi0 = PC.grupo_de_dois(modelo, esperadas)
    if not incluidas0:
        g.falha("mutação não aplicada: nenhuma semente esperada na base tem DOI")
        return

    def com_sementes(dado, **mud):
        x = copy.deepcopy(dado)
        c = x["sondagens"][i0]["consultas"][k0]
        c["sementes"] = True
        c.update(mud)
        return x

    dado1 = com_sementes(dado0)
    comp1 = compoe(sigla, dado1)
    r1 = comp1.sondagens[sd0][k0]
    filtros = [x for x in comp1.clausulas if x in r1["texto"]]
    pos_f = min((r1["texto"].index(x) for x in filtros), default=len(r1["texto"]))
    g.testa(f"`sementes` com expressão e transformação: grupo unido por AND antes dos "
            f"filtros, com os IDs na origem [{sigla}]",
            f" AND {grupo0}" in r1["texto"]
            and r1["texto"].index(grupo0) < pos_f
            and f"/{c0['distancia']} " in r1["texto"]
            and "restrição às sementes" in (r1["origem"] or "")
            and all(s["id"] in r1["origem"] for s in incluidas0), r1["origem"])

    class SemGrupo(PC.Composicao):
        def _texto(self, ancoras, outros, sem_proximidade=False, distancia=None,
                   restricao=None, sementes=None, sem_exclusao=False):
            return super()._texto(ancoras, outros, sem_proximidade, distancia, restricao,
                                  None, sem_exclusao)

    r1_sem = compoe(sigla, dado1, classe=SemGrupo).sondagens[sd0][k0]
    g.testa(f"com o grupo das sementes desligado, o caso da expressão falharia [{sigla}]",
            grupo0 not in r1_sem["texto"], r1_sem["texto"][-100:])

    # Controle só com as sementes: grupo sozinho e as cláusulas da base, sem termo do
    # protocolo.
    dado2 = copy.deepcopy(dado0)
    dado2["sondagens"][i0]["consultas"].append(
        {"papel": "controle", "onde": "autoteste", "sementes": True})
    k2 = len(dado2["sondagens"][i0]["consultas"]) - 1
    comp2 = compoe(sigla, dado2)
    r2 = comp2.sondagens[sd0][k2]
    esperado2 = " AND ".join([grupo0] + list(comp2.clausulas))
    g.testa(f"controle só com as sementes: o grupo sozinho com os filtros da base [{sigla}]",
            r2["texto"] == esperado2
            and f"restrição às sementes" in (r2["origem"] or ""),
            f"obtido {r2['texto'][len(grupo0):][:300]!r}; esperado depois do grupo "
            f"{esperado2[len(grupo0):][:300]!r}")
    r2_sem = compoe(sigla, dado2, classe=SemGrupo).sondagens[sd0][k2]
    g.testa(f"com o grupo das sementes desligado, o caso do controle falharia [{sigla}]",
            r2_sem["texto"] != esperado2, r2_sem["texto"][-100:])

    # Com exclusão, injetada aqui seja qual for a do projeto: o controle só com as sementes
    # não tem termo do protocolo, e por isso nem o grupo negado de `[excluidos]`.
    cx_x, d_x = contexto_com_exclusao_e_negacao(ctx)
    dado_x = fonte_de(cx_x, d_x, sigla)
    dado_x["sondagens"][i0]["consultas"].append(
        {"papel": "controle", "onde": "autoteste", "sementes": True})
    cx_xs = com_fonte(cx_x, sigla, dado_x)
    comp_x = PC.Composicao(cx_xs, d_x, le_fonte(cx_xs, d_x, sigla), lastro=False)
    r_x = comp_x.sondagens[sd0][len(dado_x["sondagens"][i0]["consultas"]) - 1]
    g.testa(f"controle só com as sementes, com termo excluído: o grupo sozinho, sem a "
            f"negação da exclusão [{sigla}]",
            r_x["texto"] == " AND ".join([grupo0] + list(comp_x.clausulas))
            and "child rearing" not in r_x["texto"],
            r_x["texto"][len(grupo0):][:200])

    # Semente esperada sem DOI: fica fora do grupo e é listada como tal na origem. A semente
    # escolhida não é citada pela fonte (nem na tabela, nem no marcador): a semente sem DOI é
    # o defeito deste caso, e a citação da prosa tem casos próprios.
    d3 = copy.deepcopy(d)
    citados = {F.normaliza(m.group(1))
               for txt in (dado1.get("prosa") or {}).values()
               for m in F.MARCADOR_SEMENTE.finditer(txt)}
    citados |= {F.normaliza(s.get("doi")) for s in dado1.get("sementes", [])}
    sem = next(s for s in d3["sementes"]
               if sigla in s["bases"] and str(s.get("doi") or "").strip()
               and F.normaliza(s["doi"]) not in citados)
    doi_antigo = str(sem["doi"]).strip()
    sem.pop("doi", None)
    grupo3, _, sem3 = PC.grupo_de_dois(
        modelo, [s for s in d3["sementes"] if sigla in s["bases"]])

    def confere_sem_doi(classe=None):
        r = compoe(sigla, dado1, d3, classe).sondagens[sd0][k0]
        return (f" AND {grupo3}" in r["texto"] and doi_antigo not in r["texto"]
                and "fora do grupo" in (r["origem"] or "")
                and sem["id"] in r["origem"])
    g.testa(f"semente esperada sem DOI fica fora do grupo e é listada na origem [{sigla}]",
            confere_sem_doi() and [s["id"] for s in sem3] == [sem["id"]],
            "grupo ou origem sem a marca")

    class IncluiSemDoi(PC.Composicao):
        def _grupo_das_sementes(self, sd_, k_):
            texto, incl, fora = super()._grupo_das_sementes(sd_, k_)
            if fora:
                extras = [self.fonte["doi"].replace(MARCADOR_DOI, "SEMDOI")
                          for _ in fora]
                texto = texto[:-1] + " OR " + " OR ".join(extras) + ")"
                incl = incl + fora
                fora = []
            return texto, incl, fora
    g.testa(f"com a exclusão da semente sem DOI desligada, o caso falharia [{sigla}]",
            not confere_sem_doi(IncluiSemDoi))

    # O grupo acompanha o arquivo de sementes, sem edição da fonte.
    novo = {"id": ident(I_SE, 99), "doi": "10.9999/autoteste.semente", "bases": [sigla],
            "referencia_curta": "Autoteste 2026: semente acrescentada"}
    d4 = copy.deepcopy(d)
    d4["sementes"].append(novo)
    r4 = compoe(sigla, dado1, d4).sondagens[sd0][k0]
    g.testa(f"semente acrescentada ao arquivo entra no grupo sem editar a fonte [{sigla}]",
            novo["doi"] in r4["texto"] and novo["id"] in (r4["origem"] or ""),
            (r4["origem"] or "")[-100:])

    class CongeladaSeeds(PC.Composicao):
        def _grupo_das_sementes(self, sd_, k_):
            return grupo0, incluidas0, sem_doi0
    r4c = compoe(sigla, dado1, d4, CongeladaSeeds).sondagens[sd0][k0]
    g.testa(f"com o grupo congelado no arquivo anterior, o caso falharia [{sigla}]",
            novo["doi"] not in r4c["texto"], r4c["texto"][-100:])

    # Registro: grava o texto resolvido, com o grupo, não a referência.
    n1 = len(dado1["sondagens"][i0]["consultas"])
    texto_reg = _registro_capturado(com_fonte(ctx, sigla, dado1), sigla, sd0, n1, k0)
    g.testa(f"registro grava o texto resolvido com o grupo das sementes [{sigla}]",
            texto_reg == r1["texto"], f"{(texto_reg or '')[-100:]!r}")

    class SemResolucao(PC.Composicao):
        def resolve(self, sd_, k_, c):
            r = super().resolve(sd_, k_, c)
            return dict(r, texto="grupo das sementes") if (sd_ == sd0
                                                           and k_ == k0 + 1) else r
    texto_des = _registro_capturado(com_fonte(ctx, sigla, dado1).com_composicao(SemResolucao),
                                    sigla, sd0, n1, k0)
    g.testa(f"com o registro gravando o grupo por resolver, o caso falharia [{sigla}]",
            texto_des != r1["texto"], f"{(texto_des or '')[-100:]!r}")

    # -- recusas de forma, na leitura da fonte
    def le_mutado(c_nova):
        x = copy.deepcopy(dado0)
        x["sondagens"][i0]["consultas"][k0] = c_nova
        return leitura(sigla, x)

    def reprova_forma(nome, c_nova, trechos, desliga):
        cod, texto = _codigo(le_mutado(c_nova))
        faltam = [x for x in trechos if x not in texto]
        g.testa(f"reprovou (PROTOCOLO_ILEGIVEL): {nome} [{sigla}]",
                cod == P and not faltam,
                f"{cod.name}, faltou {faltam} — {texto[-140:]}")
        cod_d, _ = _desligada(F, desliga, _nada, le_mutado(c_nova))
        g.testa(f"com `{desliga}` desligada, o caso falharia: {nome} [{sigla}]",
                cod_d == Saida.OK, cod_d.name)

    base = {"papel": "controle", "onde": "autoteste"}
    reprova_forma("`sementes` que não é `true`",
                  dict(base, sementes=False), (sd0, cons0, "sementes", "true"),
                  "sementes_true")
    reprova_forma("`texto` e `sementes` juntos",
                  dict(base, texto="TITLE-ABS-KEY(x)", sementes=True),
                  (sd0, cons0, "`texto` e `sementes`"), "sementes_sem_texto")
    reprova_forma("transformação sem `expressao`",
                  dict(base, sementes=True, distancia=3),
                  (sd0, cons0, "distancia", "só se declaram"),
                  "transformacao_com_expressao")

    # -- recusas que dependem do conteúdo, na composição
    sem_modelo = None
    for b in d["bases"]:
        dado = fonte_de(ctx, d, b["sigla"])
        if dado.get("composicao", {}).get("doi") or not dado.get("sondagens"):
            continue
        sem_modelo = (b["sigla"], dado)
        break
    if sem_modelo is None:
        g.falha("mutação não aplicada: nenhuma base sem `[composicao] doi` com sondagem")
    else:
        sn, dadon = sem_modelo
        xn = copy.deepcopy(dadon)
        xn["sondagens"][0]["consultas"].append(
            {"papel": "controle", "onde": "autoteste", "sementes": True})
        cod, texto = _codigo(lambda: compoe(sn, xn))
        g.testa(f"reprovou (PROTOCOLO_ILEGIVEL): base sem `[composicao] doi` [{sn}]",
                cod == P and all(x in texto for x in
                                 (xn["sondagens"][0]["id"], "sementes", "doi")),
                f"{cod.name} {texto[-140:]}")

        class IgnoraSemModelo(PC.Composicao):
            def _grupo_das_sementes(self, sd_, k_):
                return "(DOI(autoteste))", [], []
        cod_d, _ = _codigo(lambda: compoe(sn, xn, classe=IgnoraSemModelo))
        g.testa(f"com a recusa da base sem modelo desligada, o caso falharia [{sn}]",
                cod_d != P, cod_d.name)

    d5 = copy.deepcopy(d)
    for s in d5["sementes"]:
        if sigla in s["bases"]:
            s.pop("doi", None)
    # A fonte copiada perde a tabela e o marcador: sem DOI em nenhuma semente, a citação da
    # prosa reprovaria antes da composição, e o caso é do grupo vazio.
    dado5 = copy.deepcopy(dado1)
    dado5.pop("sementes", None)
    for nome, txt in list((dado5.get(A.T_PROSA.chave) or {}).items()):
        dado5[A.T_PROSA.chave][nome] = F.MARCADOR_SEMENTE.sub("", txt)
    cod, texto = _codigo(lambda: compoe(sigla, dado5, d5))
    g.testa(f"reprovou (PROTOCOLO_ILEGIVEL): nenhuma semente esperada com DOI [{sigla}]",
            cod == P and sd0 in texto and "nenhuma semente" in texto,
            f"{cod.name} {texto[-140:]}")

    class SemRecusaVazia(PC.Composicao):
        def _grupo_das_sementes(self, sd_, k_):
            esperadas_ = [s for s in self.d.get("sementes", [])
                          if self.fonte["sigla"] in s["bases"]]
            return PC.grupo_de_dois(self.fonte.get("doi"), esperadas_)
    cod_d, _ = _codigo(lambda: compoe(sigla, dado5, d5, SemRecusaVazia))
    g.testa(f"com a recusa do grupo vazio desligada, o caso falharia [{sigla}]",
            cod_d != P, cod_d.name)


def diferenca_do_ensaio(ctx, g):
    """O resumo de `base gerar` em ensaio lista cada termo de campo (`campo:"locução"`)
    inteiro. Partido em pedaços, um pedaço que já existia noutro termo esconde o acréscimo
    (`environment"` de `educational environment` cobria `learning environment`)."""
    velho = ('(abstract:"educational environment" OR abstract:"educational environments" '
             'OR abstract:"teaching activity")')
    novo = ('(abstract:"educational environment" OR abstract:"educational environments" '
            'OR abstract:"learning environment" OR abstract:"learning environments")')
    saida = "\n".join(PR.diferenca(velho, novo))
    g.testa("acréscimo de locução com palavra já presente aparece inteiro",
            '+2 −1' in saida and 'abstract:"learning environment"' in saida
            and 'abstract:"learning environments"' in saida, saida)
    g.testa("retirada de locução aparece inteira",
            'retira abstract:"teaching activity"' in saida, saida)
    itens = [t for parte in re.findall(r'(?:acrescenta|retira) ([^;]+)', saida)
             for t in parte.strip().split(", ")]
    g.testa("nenhum pedaço de locução no resumo",
            itens and all(t.count('"') % 2 == 0 for t in itens), saida)
