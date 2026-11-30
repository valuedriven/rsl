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

from .. import gramatica as G
from ..config import RAIZ as C_RAIZ, Configuracao
from ..dados import (problemas_citacoes_execucoes,
                     problemas_citacoes_sondagens, problemas_sondagens_registradas)
from ..erros import ErroRSL
from ..flexao import Indecidivel, le_excecoes, orfas, plural_por_regra
from ..fonte import le_fonte
from ..procedimentos import (Composicao, _ensaio_derivacoes, _ensaio_flexoes, gera,
                             gera_base, imprime_sondagem, inicia, problemas_igualdade,
                             sondagens_registradas)
from ..saida import Saida
from .. import dados as DA
from .. import fonte as F
from .. import procedimentos as PR
from .. import sondagens as SO
from ..sondagens import registra
from .fontes import base_com, com_fonte, fonte_de, registro_com_sondagem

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


def _com_config(ctx, **valores):
    cfg = ctx.config
    for chave, valor in valores.items():
        cfg = Configuracao(cfg.com(chave, valor), cfg.arquivo)
    return ctx.com_config(cfg)


# ------------------------------------------------------------------------ fonte
def fonte(ctx, g):
    d = ctx.protocolo()
    alvo = base_com(ctx, d, lambda x: bool(x.get("sondagens"))
                    and any(s["situacao"] == G.SITUACAO_NAO_VERIFICADO and s.get("sondagem")
                            for s in x["sintaxe"]))
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma base com sondagem declarada")
        return
    dado0 = fonte_de(ctx, d, alvo)

    def caso(nome, mutar=None, trechos=(), codigo=P, desliga=None):
        """O defeito reprova com `codigo` e os `trechos`; com a validação `desliga` de
        `fonte.py` (nome, ou (nome, substituta)) desligada, o mesmo caso falharia."""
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
        cod2, texto2 = _desligada(F, funcao, substituta, lambda: le_fonte(cx, d, alvo))
        g.testa(f"com `{funcao}` desligada, o caso falharia: {nome} [{alvo}]",
                not reprova(cod2, texto2), f"{cod2} — {texto2[-160:]}")

    # O corte por camada foi retirado: a fonte que ainda o declara reprova como campo
    # desconhecido, pela regra geral do esquema, e não é lida em silêncio.
    caso("campo `camadas` na [cobertura], retirado do esquema",
         lambda x: x["cobertura"].__setitem__("camadas", "todas"),
         trechos=("campo desconhecido", "'camadas'"), desliga="valida_esquema")

    # Adaptador: capacidade desconhecida, ativa sem evidência, elemento inexistente e classe
    # fora do domínio. A fonte válida continua aceita, e a classe nova é admitida.
    caso("capacidade desconhecida no [adaptador]",
         lambda x: x["adaptador"].__setitem__(
             "sinonimos", {"estado": G.ESTADO_MEDIDO, "elemento": "Operadores booleanos"}),
         trechos=("desconhecido", "sinonimos"))
    cap_medida = next((c for c, v in dado0["adaptador"].items()
                       if v.get("estado") == G.ESTADO_MEDIDO), None)
    if cap_medida:
        def sem_evidencia(x):
            x["adaptador"][cap_medida].pop("elemento", None)
            x["adaptador"][cap_medida].pop("citacao", None)
        caso("capacidade ativa sem evidência", sem_evidencia,
             trechos=(cap_medida, "sem evidência"))
        caso("capacidade ativa com elemento inexistente",
             lambda x: x["adaptador"][cap_medida].__setitem__(
                 "elemento", "Elemento inventado pelo autoteste"),
             trechos=("Elemento inventado pelo autoteste", "não existe"))
    else:
        g.falha("mutação não aplicada: capacidade ativa sem evidência")
    caso("classe de derivação fora do domínio",
         lambda x: x["cobertura"].__setitem__("derivacoes", ["flexao"]),
         trechos=("flexao", "fora do domínio"))
    dado_c = copy.deepcopy(dado0)
    dado_c["cobertura"]["derivacoes"] = list(
        dict.fromkeys(list(dado_c["cobertura"].get("derivacoes") or [])
                      + [G.DERIVACAO_MORFOLOGIA, G.DERIVACAO_PADRAO]))
    cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, dado_c), d, alvo))
    g.testa(f"classes `morfologia` e `padrao` são admitidas [{alvo}]",
            cod == Saida.OK, f"{cod.name} {texto[-120:]}")
    sem_radical = base_com(ctx, d, lambda x: not x.get("radical"))
    if sem_radical:
        for classes in ([G.DERIVACAO_PADRAO], []):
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
    fid_red = "FCT3"
    alvo_red = base_com(ctx, d, lambda x: "pt" in x["cobertura"]["idiomas"].get(fid_red, []))
    if fid_red in d["strings"] and alvo_red:
        d_red = copy.deepcopy(d)
        termo_red = "práticas autotestes"
        d_red["strings"][fid_red]["literais"].append(termo_red)
        tabela_red = next(f for f in d_red["tabelas"] if f["id"] == fid_red)
        tabela_red["linhas"]["pt"]["livre"].append(termo_red)
        dado_red = fonte_de(ctx, d, alvo_red)
        dado_red["cobertura"]["derivacoes"] = list(dict.fromkeys(
            list(dado_red["cobertura"].get("derivacoes") or []) + [G.DERIVACAO_SINGULAR]))
        dado_red.setdefault("reducao", []).append(
            {"faceta": fid_red, "termo": termo_red, "motivo": "redução desta base"})
        _, comp_red, _ = gera_base(com_fonte(ctx, alvo_red, dado_red), d_red, alvo_red)
        g.testa(f"variante de termo reduzido não entra na string da base [{alvo_red}]",
                "prática autoteste" not in comp_red.strings[fid_red]["termos"],
                f"{comp_red.strings[fid_red]['termos'][-3:]}")
    else:
        g.falha("mutação não aplicada: base com FCT3 em pt para testar a redução")

    eric = base_com(ctx, d, lambda x: (x.get("adaptador", {}).get("stemming") or {})
                    .get("estado") == G.ESTADO_NAO_VERIFICADO)
    if eric:
        cx = com_fonte(ctx, eric, fonte_de(ctx, d, eric))
        cod, texto = _codigo(lambda: le_fonte(cx, d, eric))
        adapt = fonte_de(ctx, d, eric)["adaptador"]
        g.testa(f"ERIC mantém vocabulário controlado e stemming não verificados [{eric}]",
                cod == Saida.OK
                and adapt["vocabulario_controlado"]["estado"] == G.ESTADO_NAO_VERIFICADO
                and adapt["stemming"]["estado"] == G.ESTADO_NAO_VERIFICADO,
                f"{cod.name} {texto[-120:]}")
    else:
        g.falha("mutação não aplicada: base com stemming não verificado")

    nao_verif = next(s for s in dado0["sintaxe"]
                     if s["situacao"] == G.SITUACAO_NAO_VERIFICADO and s.get("sondagem"))
    i_nv = dado0["sintaxe"].index(nao_verif)
    sd0 = dado0["sondagens"][0]
    k_inc = next(i for i, x in enumerate(sd0["leituras"])
                 if x["estado"] == G.SITUACAO_NAO_VERIFICADO)
    outra = next(b["id"] for b in d["bases"] if b["sigla"] != alvo)
    categoria = dado0["sintaxe"][0]["categoria"]
    criterio_sem = next((k for k, c in enumerate(dado0["criterios"])
                         if c["destino"] not in G.DESTINOS_COM_CLAUSULA), 0)

    caso("situação fora do domínio",
         lambda x: x["sintaxe"][0].update(situacao="medido"), trechos="fora do domínio",
         desliga="valida_esquema")
    caso("campo desconhecido", lambda x: x["cobertura"].update(plurais="explícito"),
         trechos="campo desconhecido", desliga="valida_esquema")
    caso("modelo de DOI sem o marcador {doi}",
         lambda x: x["composicao"].update(doi="DO="),
         trechos=("composicao", "doi", G.MARCADOR_DOI), desliga="_marcador_do_doi")
    caso("categoria esquecida",
         lambda x: x.update(sintaxe=[s for s in x["sintaxe"] if s["categoria"] != categoria]),
         trechos=categoria, desliga="_categorias_minimas")
    caso("medição sem citação",
         lambda x: (x["sintaxe"][i_nv].update(situacao=G.SITUACAO_MEDICAO),
                    x["sintaxe"][i_nv].pop("sondagem")), trechos="sem `citacao`",
         desliga="_citacao_na_medicao")
    caso("citação de outra base",
         lambda x: x["sintaxe"][0].update(situacao=G.SITUACAO_MEDICAO,
                                          citacao=f"{outra}/autoteste"),
         trechos="de outra base", desliga="_citacao")
    caso("filtro na consulta sem cláusula",
         lambda x: (x["criterios"][criterio_sem].update(destino="consulta"),
                    x["criterios"][criterio_sem].pop("clausula", None)),
         trechos="`clausula`", desliga="_clausula_do_filtro")
    # A cláusula vem de um critério que já a declara: a da base-alvo ou, se ela não tem
    # nenhum, a da primeira base da tabela que tenha. Sem nenhuma, o caso não executa.
    def tem_clausula(x):
        return any(c["destino"] in G.DESTINOS_COM_CLAUSULA for c in x.get("criterios", []))

    com_clausula = alvo if tem_clausula(dado0) else base_com(ctx, d, tem_clausula)
    if com_clausula is None:
        g.nao_executa("cláusula com conector na borda: nenhuma base com critério de "
                      "destino " + " ou ".join(G.DESTINOS_COM_CLAUSULA), quantos=1)
    else:
        dado_c = fonte_de(ctx, d, com_clausula)
        k = next(i for i, c in enumerate(dado_c["criterios"])
                 if c["destino"] in G.DESTINOS_COM_CLAUSULA)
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
    prosa = G.T_PROSA.chave
    obrig = G.PROSA_OBRIGATORIA

    def na_prosa(campo, texto):
        return lambda x: x[prosa].__setitem__(campo, texto)
    caso("campo de `[prosa]` de nome errado", na_prosa("variante", "x\n"),
         trechos=("variante", "admitidos"), desliga="valida_esquema")
    caso(f"falta `[prosa] {obrig}`", lambda x: x[prosa].pop(obrig),
         trechos=f"`{obrig}`", desliga="valida_esquema")
    caso("título que quebra o esqueleto", na_prosa(obrig, "Texto.\n## Passos\n"),
         trechos=(f"[{prosa}].{obrig}", "linha 2"), desliga=("_valida_prosa", lambda prosa, doc: prosa))
    caso("`####` fora de `[prosa] variantes`", na_prosa(obrig, "#### Passo\n"),
         trechos=(f"[{prosa}].{obrig}", "linha 1"), desliga=("_valida_prosa", lambda prosa, doc: prosa))
    caso("linha `- Execução:` em campo de `[prosa]`",
         na_prosa(obrig, f"{G.LINHA_EXECUCAO} única\n"),
         trechos=(f"[{prosa}].{obrig}", G.LINHA_EXECUCAO), desliga=("_valida_prosa", lambda prosa, doc: prosa))
    caso("marca PENDENTE lista todas as ocorrências",
         lambda x: (x["cobertura"].update(teto=G.PENDENTE),
                    x["composicao"].update(aspas=G.PENDENTE),
                    x[prosa].update({obrig: f"Texto.\n{G.PENDENTE}\n"})),
         trechos=("3 marca(s)", f"{prosa}.{obrig}:2"),
         desliga=("pendentes", lambda dado: []))
    caso("não verificado sem sondagem nem motivo",
         lambda x: x["sintaxe"][i_nv].pop("sondagem"),
         trechos="sem `sondagem` nem `sem_sondagem`", desliga="_motivo_do_nao_verificado")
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
        b["id"] = f"{G.I_SD.prefixo}{len(x['sondagens']) + 1}"
        b["depende_de"] = [a["id"]]
        b["elementos"] = []
        a["depende_de"] = [b["id"]]
        x["sondagens"].append(b)
    caso("ciclo em depende_de", ciclo, trechos="ciclo", desliga="_ciclo")

    # Pasta antiga deixada ao lado do arquivo: lida do disco, numa cópia da fonte.
    with tempfile.TemporaryDirectory() as tmp:
        arq = pathlib.Path(tmp) / f"{alvo}.toml"
        arq.write_text((C_RAIZ / ctx.config.fonte(alvo)).read_text(encoding="utf-8"),
                       encoding="utf-8")
        cx = _com_config(ctx, **{"documentos.procedimento_fonte": f"{tmp}/{{sigla}}.toml"})
        cod0, texto0 = _codigo(lambda: le_fonte(cx, d, alvo))
        (pathlib.Path(tmp) / alvo).mkdir()
        cod, texto = _codigo(lambda: le_fonte(cx, d, alvo))
        g.testa(f"pasta antiga ao lado do arquivo reprova, nomeando a pasta [{alvo}]",
                cod0 == Saida.OK and cod == P and f"{tmp}/{alvo}" in texto
                and "a fonte é uma só" in texto, f"{cod0.name} {cod.name} {texto[-160:]}")
        cod, texto = _desligada(F, "_valida_pasta_antiga", _nada, lambda: le_fonte(cx, d, alvo))
        g.testa(f"com `_valida_pasta_antiga` desligada, o caso falharia: pasta antiga ao lado "
                f"do arquivo [{alvo}]", not (cod == P and "a fonte é uma só" in texto),
                f"{cod} — {texto[-160:]}")

    # Início de base nova: recusado fora do protocolo e com arquivo existente.
    cod, texto = _codigo(lambda: inicia(ctx, "base-inexistente-autoteste"))
    g.testa("`procedimentos iniciar` recusa base fora do protocolo", cod == U, texto[-120:])
    # Contraprova sem gravar: com a recusa desligada, a leitura do protocolo segue até a
    # gravação, que a substituta de `grava_atomico` intercepta.
    gravou = []
    original = PR.grava_atomico
    PR.grava_atomico = lambda arq, texto_: gravou.append(arq)
    try:
        cod, texto = _desligada(PR, "_base_no_protocolo", _nada,
                                lambda: inicia(ctx, "base-inexistente-autoteste",
                                               saida=lambda *_: None))
    finally:
        PR.grava_atomico = original
    g.testa("com `_base_no_protocolo` desligada, o caso falharia: `iniciar` de base fora do "
            "protocolo", cod != U, f"{cod} — {texto[-120:]}")
    cod, texto = _codigo(lambda: inicia(ctx, alvo))
    g.testa(f"`procedimentos iniciar` recusa fonte já existente [{alvo}]",
            cod == U and ctx.config.fonte(alvo) in texto, texto[-120:])
    gravou = []
    PR.grava_atomico = lambda arq, texto_: gravou.append(arq)
    try:
        cod, texto = _desligada(PR, "_fonte_inexistente", _nada,
                                lambda: inicia(ctx, alvo, saida=lambda *_: None))
    finally:
        PR.grava_atomico = original
    g.testa(f"com `_fonte_inexistente` desligada, o caso falharia: `iniciar` sobrescreveria a "
            f"fonte existente [{alvo}]", cod != U and bool(gravou), f"{cod} {gravou}")
    with tempfile.TemporaryDirectory() as tmp:
        cx = _com_config(ctx, **{"documentos.procedimento_fonte": f"{tmp}/{{sigla}}.toml"})
        cod, texto = _codigo(lambda: inicia(cx, alvo))
        criado = pathlib.Path(tmp) / f"{alvo}.toml"
        cod2, texto2 = _codigo(lambda: le_fonte(cx, d, alvo))
        prosa_criada = (tomllib.loads(criado.read_text(encoding="utf-8")).get(prosa)
                        if criado.is_file() else None)
        g.testa(f"fonte recém-iniciada é um arquivo, com `[{prosa}] {obrig} = "
                f"\"{G.PENDENTE}\"`, e reprova pela marca [{alvo}]",
                cod == Saida.OK and criado.is_file()
                and not (pathlib.Path(tmp) / alvo).exists()
                and prosa_criada == {obrig: G.PENDENTE} and cod2 == P
                and f"{prosa}.{obrig}:1" in texto2, f"{cod.name} {cod2.name} {texto2[-120:]}")
        cod3, texto3 = _codigo(lambda: inicia(cx, alvo))
        g.testa(f"`procedimentos iniciar` recusa o arquivo recém-criado [{alvo}]",
                cod3 == U and "já existe" in texto3, texto3[-120:])


# ------------------------------------------------------------------------ geração
def geracao(ctx, g):
    d = ctx.protocolo()
    executada = d["executada"]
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
        cod, texto = _codigo(lambda: gera_base(com(unica), d, part))
        g.testa(f"forma única com partição necessária reprova [{part}]",
                cod == Saida.REPROVADO and 'forma = "unica"' in texto, texto[-140:])
        cod, texto = _codigo(lambda: gera_base(com(
            lambda x: x["cobertura"].update(teto=50)), d, part))
        g.testa(f"âncoras acima do teto reprovam [{part}]",
                cod == Saida.REPROVADO and "âncoras" in texto, texto[-140:])
        _, comp, _ = gera_base(ctx, d, part)
        cons = comp.expressoes[executada]["consultas"]
        teto = dado0["cobertura"]["teto"]
        maior = max(len(c["texto"]) for e in comp.expressoes.values() for c in e["consultas"])
        g.testa(f"partição respeita o teto e conserva os termos [{part}]",
                maior <= teto and len(cons) > 1, f"maior {maior}, teto {teto}")

    # Linha condicionada ao estatuto e derivada sem bloco.
    alvo = d["bases"][0]["sigla"]
    dado = fonte_de(ctx, d, alvo)
    fidel = [e for e in dado["execucao"]["expressoes"]
             if e["id"] not in (executada, d["sonda"])]
    for e in fidel:
        e["estatuto"] = "derivada"
    cx = com_fonte(ctx, alvo, dado)
    _, comp, texto = gera_base(cx, d, alvo)
    g.testa(f"sem expressão de fidelidade, sem a linha de fidelidade [{alvo}]",
            "**Fidelidade:**" not in texto and "**Sensibilidade:**" in texto,
            "linha de fidelidade presente")
    g.testa(f"expressão derivada sem bloco [{alvo}]",
            all(not comp.expressoes[e["id"]]["consultas"] for e in fidel))
    sem_prox = "estrategia_de_proximidade" not in dado[G.T_PROSA.chave]
    g.testa(f"subseção sem fonte não aparece [{alvo}]",
            not sem_prox or "### Estratégia de proximidade" not in texto)

    # Ensaio: variante do engine e forma de número, cada uma com a origem. A classe `padrao`
    # é acrescentada só na cópia; a fonte corrente não muda.
    dado_d = fonte_de(ctx, d, alvo)
    dado_d["cobertura"]["derivacoes"] = list(
        dict.fromkeys(list(dado_d["cobertura"].get("derivacoes") or [])
                      + [G.DERIVACAO_PADRAO]))
    _, comp_d, _ = gera_base(com_fonte(ctx, alvo, dado_d), d, alvo)
    linhas_d = _ensaio_derivacoes(comp_d)
    linhas_f = _ensaio_flexoes(comp_d)
    g.testa(f"ensaio mostra variante do engine com origem [{alvo}]",
            bool(comp_d.derivacoes) and any("padrão" in x for x in linhas_d),
            f"{linhas_d[:1] or 'sem variante'}")
    g.testa(f"ensaio mostra forma de número com origem [{alvo}]",
            any("(regra)" in x or "(exceção)" in x for x in linhas_f),
            f"{linhas_f[:1] or 'sem forma de número'}")

    # ERIC: enquanto o vocabulário controlado não está medido, os blocos de busca são livres.
    eric = base_com(ctx, d, lambda x: (x.get("adaptador", {}).get("vocabulario_controlado")
                                       or {}).get("estado") == G.ESTADO_NAO_VERIFICADO)
    if eric:
        _, _, texto_eric = gera_base(com_fonte(ctx, eric, fonte_de(ctx, d, eric)), d, eric)
        secao3 = texto_eric.split(G.ESQUELETO["s3"], 1)[1].split(G.ESQUELETO["s4"], 1)[0]
        g.testa(f"ERIC mantém os blocos livres, sem `descriptor:` [{eric}]",
                "descriptor:" not in secao3, "descriptor: presente na §3")
    else:
        g.falha("mutação não aplicada: base com vocabulário controlado não verificado")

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

    # Gravação: ensaio, gravação, igualdade, edição à mão, gravação interrompida.
    with tempfile.TemporaryDirectory() as tmp:
        cx = _com_config(ctx, **{"documentos.procedimento":
                                 f"{tmp}/procedimentos_busca_{{sigla}}.md"})
        dx = cx.protocolo()
        arq = pathlib.Path(tmp) / f"procedimentos_busca_{alvo}.md"
        cod, texto = _codigo(lambda: gera(cx, [alvo]))
        g.testa(f"ensaio não grava [{alvo}]", not arq.exists() and "Ensaio" in texto,
                texto[-120:])
        _codigo(lambda: gera(cx, [alvo], gravar=True))
        _, _, esperado = gera_base(cx, dx, alvo, resultados=sondagens_registradas(cx))
        g.testa(f"gravado é o gerado [{alvo}]",
                arq.is_file() and arq.read_text(encoding="utf-8") == esperado)
        g.testa(f"procedimento em dia não reprova na igualdade [{alvo}]",
                not [x for s, x in problemas_igualdade(cx, dx) if s == alvo])
        bloco = re.search(r"```\n(.+?)\n```", esperado, re.S)
        editado = esperado.replace(bloco.group(1), bloco.group(1) + ' OR "autoteste"', 1)
        arq.write_text(editado, encoding="utf-8")
        pi = [x for s, x in problemas_igualdade(cx, dx) if s == alvo]
        g.testa(f"termo acrescentado à mão reprova na igualdade [{alvo}]",
                bool(pi) and f"procedimentos gerar {alvo} --gravar" in pi[0], f"{pi[:1]}")
        prosa = esperado.replace(G.ESQUELETO["s5"], G.ESQUELETO["s5"] + " (editada)", 1)
        arq.write_text(prosa, encoding="utf-8")
        g.testa(f"prosa editada no procedimento reprova [{alvo}]",
                bool([x for s, x in problemas_igualdade(cx, dx) if s == alvo]))
        from .. import geracao as GE
        original = GE.os.replace

        def falha(*a):
            raise OSError("falha simulada pelo autoteste")
        GE.os.replace = falha
        try:
            with contextlib.suppress(OSError):
                _codigo(lambda: gera(cx, [alvo], gravar=True))
        finally:
            GE.os.replace = original
        g.testa(f"gravação interrompida deixa o arquivo intacto [{alvo}]",
                arq.read_text(encoding="utf-8") == prosa)


# ------------------------------------------------------------------------ sondagens
def sondagens(ctx, g):
    d = ctx.protocolo()
    alvo = base_com(ctx, d, lambda x: bool(x.get("sondagens")))
    if alvo is None:
        g.falha("mutação não aplicada: nenhuma base com sondagem")
        return
    dado = fonte_de(ctx, d, alvo)
    sd = dado["sondagens"][0]
    n = len(sd["consultas"])
    # Campo retirado `evidencia` no roteiro: reprova pela regra de campo desconhecido, com a
    # mensagem do campo retirado, nomeando a sondagem.
    com_ev = copy.deepcopy(dado)
    com_ev["sondagens"][0]["evidencia"] = ["captura da tela de cada consulta"]
    cod, texto = _codigo(lambda: le_fonte(com_fonte(ctx, alvo, com_ev), d, alvo))
    g.testa(f"campo retirado `evidencia` no roteiro reprova com PROTOCOLO_ILEGIVEL, nomeando "
            f"{sd['id']} e o campo [{alvo}]",
            cod == P and "campo retirado `evidencia`" in texto and f"({sd['id']})" in texto,
            f"{cod.name} {texto[-160:]}")
    import hashlib                                                   # noqa: PLC0415
    from . import temporarios_em                                     # noqa: PLC0415
    with tempfile.TemporaryDirectory() as tmp:
        reg = pathlib.Path(tmp) / pathlib.Path(ctx.config.valor("dados.sondagens")).name
        temporarios = pathlib.Path(tmp) / "tmp"
        cx = ctx.com_config(Configuracao(
            temporarios_em(copy.deepcopy(ctx.config.dado), temporarios), ctx.config.arquivo))
        quando = "2026-01-01T10:00"

        def tenta(nome, codigo, trecho=None, **k):
            arg = dict(retornos=[1] * n, leitura=1, data_hora=quando, evidencias=[],
                       mensagens=[], exportacao=None)
            arg.update(k)
            cod, texto = _codigo(lambda: registra(
                cx, alvo, sd["id"], arg["retornos"], arg["leitura"], arg["data_hora"],
                arg["evidencias"], caminho=reg, mensagens=arg["mensagens"],
                exportacao=arg["exportacao"]))
            g.testa(f"registro recusado ({codigo.name}): {nome}", cod == codigo
                    and not reg.exists() and (trecho is None or trecho in texto),
                    f"{cod.name} {texto[-160:]}")
            reg.unlink(missing_ok=True)
            return cod

        tenta("com a opção retirada `--evidencia`", U, "o resultado registrado",
              evidencias=["data/evidencia/sondagens/x.md"])
        # Recusa desligada: o registro com `--evidencia` passaria (o caso falharia).
        original = SO.recusa_evidencia
        SO.recusa_evidencia = lambda *a: None
        try:
            cod, texto = _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando,
                                                  ["x.md"], caminho=reg))
        finally:
            SO.recusa_evidencia = original
        g.testa("com a recusa de `--evidencia` desligada, o registro com ela passa (o caso "
                "falharia)", cod == Saida.OK and reg.exists(), f"{cod.name} {texto[-120:]}")
        reg.unlink(missing_ok=True)
        tenta("sem data e hora", U, data_hora=None)
        tenta("retornos em número diferente das consultas", U, retornos=[1] * (n + 1))
        tenta("leitura inexistente", U, leitura=len(sd["leituras"]) + 1)
        tenta("mensagem de consulta inexistente", U, f"consulta {n + 1}",
              mensagens=[(str(n + 1), "No results matched your query.")])
        em_data = f"{ctx.config.valor('dados.pasta')}/SD8.ris"
        tenta("exportação fora de `[dados] temporarios`", U, "[dados] temporarios",
              exportacao=em_data)
        original = SO.exportacao_nos_temporarios
        SO.exportacao_nos_temporarios = lambda cfg, a: (
            (C_RAIZ / a).resolve(), (C_RAIZ / a).resolve().parent)
        try:
            cod, _ = _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando,
                                              caminho=reg, exportacao=em_data))
        finally:
            SO.exportacao_nos_temporarios = original
        reg.unlink(missing_ok=True)
        g.testa("com a recusa da exportação fora dos temporários desligada, o caso da "
                "exportação em data/ falharia", cod != U, cod.name)
        tenta("exportação que não existe", DADOS,
              exportacao=str(temporarios / "sondagens" / "nao-existe.ris"))
        cod, texto = _codigo(lambda: registra(cx, alvo, f"{G.I_SD.prefixo}999", [1], 1,
                                              quando, caminho=reg))
        g.testa("registro recusado: sondagem inexistente na fonte",
                cod == P and not reg.exists(), f"{cod.name} {texto[-120:]}")
        bd = next(b["id"] for b in d["bases"] if b["sigla"] == alvo)
        raiz1 = f"{sd['id'].lower()}-2026-01-01"
        raiz2 = f"{sd['id'].lower()}-2026-01-02"

        def le():
            return json.loads(reg.read_text(encoding="utf-8")) if reg.exists() else {"bases": {}}

        def arquivos():
            return sorted(p_.relative_to(tmp).as_posix()
                          for p_ in pathlib.Path(tmp).rglob("*") if p_.is_file())

        antes_arq = arquivos()
        cod, _ = _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando, caminho=reg,
                                          mensagens=[(str(n), "No results matched your "
                                                                "query.")]))
        r = le()
        g.testa("registro sem arquivo de evidência: gravado, e nenhum arquivo se cria além do "
                "arquivo de sondagens", cod == Saida.OK
                and arquivos() == sorted(antes_arq + [reg.name]), f"{cod.name} {arquivos()}")
        g.testa("registro criado traz só a base registrada",
                list(r["bases"]) == [bd], f"{list(r['bases'])}")
        cons = r["bases"][bd]["sondagens"][0]["consultas"]
        g.testa("mensagem da interface: a consulta K traz a mensagem, ao lado do texto e do "
                "retorno, e as demais não", cons[n - 1].get("mensagem")
                == "No results matched your query."
                and all("mensagem" not in c for c in cons[:n - 1])
                and {"texto", "retorno"} <= set(cons[n - 1]), f"{cons}")
        g.testa("o resultado registrado não traz o campo retirado `evidencia`",
                "evidencia" not in r["bases"][bd]["sondagens"][0],
                f"{sorted(r['bases'][bd]['sondagens'][0])}")
        # Forma aceita pela conferência: o único problema é o resultado ainda não levado à
        # fonte (D1), que é o estado intermediário esperado logo depois do registro.
        pr = problemas_sondagens_registradas(cx, d, r)
        g.testa("registro criado por `sondagens registrar` é aceito pela conferência, salvo "
                "o resultado ainda não levado à fonte",
                all(f"{bd}/{raiz1}" in x and "ainda não levado à fonte" in x for x in pr),
                f"{pr[:1]}")
        _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando, caminho=reg))
        ids = [x["id"] for x in le()["bases"][bd]["sondagens"]]
        g.testa("registro substitui a mesma sondagem no mesmo dia, com o mesmo id",
                ids == [raiz1], f"{ids}")
        _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, "2026-01-02T10:00",
                                 caminho=reg))
        ids = [x["id"] for x in le()["bases"][bd]["sondagens"]]
        g.testa("sondagem refeita em outro dia substitui a anterior, com id novo",
                ids == [raiz2], f"{ids}")
        # Id migrado com sufixo: refeita na mesma data, a entrada mantém o id que a fonte
        # cita; em outra data, ganha o id novo.
        migrado = sorted(G.IDS_MIGRADOS_COM_SUFIXO)[0]
        arq_ = le()
        arq_["bases"][bd]["sondagens"][0].update(id=migrado, data_hora=quando)
        reg.write_text(json.dumps(arq_), encoding="utf-8")
        _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando, caminho=reg))
        ids = [x["id"] for x in le()["bases"][bd]["sondagens"]]
        g.testa("refeita na mesma data mantém o id da entrada vigente, inclusive o migrado "
                "com sufixo", ids == [migrado], f"{ids}")
        original = SO.id_do_registro
        SO.id_do_registro = lambda lista, sd_, q: f"{sd_.lower()}-{q.date().isoformat()}"
        try:
            _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando, caminho=reg))
        finally:
            SO.id_do_registro = original
        ids = [x["id"] for x in le()["bases"][bd]["sondagens"]]
        g.testa("sem a manutenção do id, o migrado com sufixo seria trocado (o caso falharia)",
                ids == [raiz1], f"{ids}")

        # Exportação: hash e contagens calculados do arquivo; a conferência compara o SHA-256
        # só com o arquivo presente.
        exp = temporarios / "sondagens" / alvo / "SD_autoteste.ris"
        exp.parent.mkdir(parents=True, exist_ok=True)
        exp.write_text("TY  - JOUR\nTI  - Primeiro\nAB  - resumo\nKW  - termo\n"
                       "DO  - 10.0000/autoteste.1\nER  - \n\nTY  - JOUR\nTI  - Segundo\n"
                       "ER  - \n", encoding="utf-8")
        cod, texto = _codigo(lambda: registra(cx, alvo, sd["id"], [1] * n, 1, quando,
                                              caminho=reg, exportacao=str(exp)))
        r = le()
        e_ = r["bases"][bd]["sondagens"][0].get("exportacao")
        esperado = {"arquivo": f"sondagens/{alvo}/SD_autoteste.ris",
                    "sha256": hashlib.sha256(exp.read_bytes()).hexdigest(), "registros": 2,
                    "com_titulo": 2, "com_resumo": 1, "com_palavras_chave": 1, "com_doi": 1}
        g.testa("exportação: nome relativo aos temporários, SHA-256 e contagens calculados do "
                "arquivo", cod == Saida.OK and e_ == esperado, f"{cod.name} {e_}")
        sha = "SHA-256"
        g.testa("exportação presente e inalterada: a conferência não reprova pelo hash",
                not [x for x in problemas_sondagens_registradas(cx, d, r) if sha in x])
        exp.write_text(exp.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        alterada = [x for x in problemas_sondagens_registradas(cx, d, r) if sha in x]
        g.testa("exportação alterada: a conferência reprova, nomeando o resultado e o arquivo",
                len(alterada) == 1 and raiz1 in alterada[0] and exp.name in alterada[0],
                f"{alterada}")
        original = DA.exportacao_divergente
        DA.exportacao_divergente = lambda *a: None
        try:
            desligada_ = [x for x in problemas_sondagens_registradas(cx, d, r) if sha in x]
        finally:
            DA.exportacao_divergente = original
        g.testa("com a conferência do hash desligada, a exportação alterada passa (o caso "
                "falharia)", not desligada_, f"{desligada_[:1]}")
        exp.unlink()
        g.testa("exportação ausente (num clone): a conferência não reprova por isso",
                not [x for x in problemas_sondagens_registradas(cx, d, r) if sha in x])

    # Conferência do resultado registrado (`dados conferir`), sobre um arquivo válido.
    sigla, reg0 = registro_com_sondagem(ctx, d)
    if reg0 is None:
        g.falha("mutação não aplicada: nenhum resultado de sondagem montável")
        return
    bd0 = next(b["id"] for b in d["bases"] if b["sigla"] == sigla)
    antes = problemas_sondagens_registradas(ctx, d, reg0)
    g.testa(f"resultado registrado válido aprova [{sigla}]", not antes, f"{antes[:1]}")

    def confere(nome, mutar, trecho):
        mut = copy.deepcopy(reg0)
        mutar(mut["bases"][bd0]["sondagens"])
        probs = problemas_sondagens_registradas(ctx, d, mut)
        g.testa(f"reprovou: {nome} [{sigla}]",
                any(trecho in x for x in probs), f"problemas {probs[:1]}")

    def desligada(nome, modulo, funcao, substituta, mutar, trecho):
        """Com a validação `modulo.funcao` trocada por `substituta` (desligada), o mesmo
        defeito passa: o caso falharia."""
        mut = copy.deepcopy(reg0)
        mutar(mut["bases"][bd0]["sondagens"])
        original = getattr(modulo, funcao)
        setattr(modulo, funcao, substituta)
        try:
            probs = problemas_sondagens_registradas(ctx, d, mut)
        finally:
            setattr(modulo, funcao, original)
        g.testa(f"com a {nome} desligada, o defeito passa (o caso falharia) [{sigla}]",
                not any(trecho in x for x in probs), f"problemas {probs[:1]}")

    def inexistente(lista):
        lista[0]["sondagem"] = f"{G.I_SD.prefixo}999"
    confere("resultado de sondagem inexistente na fonte", inexistente, "não existe na fonte")
    confere("id de resultado repetido na base",
            lambda lista: lista.append(copy.deepcopy(lista[0])), "repetida")
    confere("mesma sondagem repetida na base",
            lambda lista: lista.append(dict(copy.deepcopy(lista[0]), id="outro-id")),
            "uma entrada por base e sondagem")
    def retirado(lista):
        lista[0]["estado"] = G.SITUACAO_MEDICAO
    confere("campo retirado `estado`, que vem da fonte", retirado, "fora do esquema")
    confere("campo retirado `evidencia`, nomeando o resultado e o campo",
            lambda lista: lista[0].update(evidencia=["data/evidencia/sondagens/x.md"]),
            "campo retirado `evidencia`")
    desligada("recusa de campo fora do esquema", DA, "campos_fora_do_esquema",
              lambda *a: [], retirado, "fora do esquema")
    confere("leitura que não é inteiro",
            lambda lista: lista[0].update(leitura="um"), "leitura 'um'")
    confere("leitura que não é nenhuma das declaradas",
            lambda lista: lista[0].update(leitura=99), "leitura 99")

    dado_r = fonte_de(ctx, d, sigla)
    id_r = reg0["bases"][bd0]["sondagens"][0]["sondagem"]
    sd_r = next(x for x in dado_r["sondagens"] if x["id"] == id_r)
    k_med = next((i for i, x in enumerate(sd_r["leituras"], 1)
                  if x["estado"] == G.SITUACAO_MEDICAO), None)
    if k_med is None:
        g.falha(f"mutação não aplicada: {sd_r['id']} sem leitura de medição")
    else:
        def medicao(lista):
            lista[0]["leitura"] = k_med
        confere("resultado ainda não levado à fonte", medicao, "ainda não levado à fonte")
        desligada("reprovação do resultado não levado à fonte", DA, "nao_incorporado",
                  lambda *a: False, medicao, "ainda não levado à fonte")

    confere("id fora da forma de resultado de sondagem",
            lambda lista: lista[0].update(id="EX9"), "fora da forma")
    desligada("forma do id", G, "e_id_de_sondagem", lambda *a: True,
              lambda lista: lista[0].update(id="EX9"), "fora da forma")
    sufixado = f"{reg0['bases'][bd0]['sondagens'][0]['id'].split('-')[0]}-2026-01-01-7"
    confere("id com sufixo fora dos migrados",
            lambda lista: lista[0].update(id=sufixado), "fora da forma")
    nao_aceitos = [i for i in sorted(G.IDS_MIGRADOS_COM_SUFIXO) if not G.e_id_de_sondagem(i)]
    g.testa("os ids migrados com sufixo têm a forma de resultado de sondagem",
            not nao_aceitos, f"{nao_aceitos}")

    # Citação de sondagem: resolve só no arquivo de sondagens, roteada pela forma do id; a
    # de execução, só no registro das execuções. Dados sintéticos: sem o registro real.
    rid = reg0["bases"][bd0]["sondagens"][0]["id"]
    outra = next((b["id"] for b in d["bases"] if b["id"] != bd0), f"{G.I_BD.prefixo}99")
    sem_sondagens = {"bases": {}}

    def na_nota(linha, funcao, *arquivos):
        """Problemas de `funcao` só na nota injetada (as demais citações da fonte real não
        têm lastro nos dados sintéticos e não entram)."""
        dado = fonte_de(ctx, d, sigla)
        dado["sintaxe"][0]["nota"] = linha
        cx = com_fonte(ctx, sigla, dado)
        return [x for x in funcao(cx, d, *arquivos) if "(sintaxe[1].nota)" in x]

    cs = problemas_citacoes_sondagens
    g.testa(f"citação de sondagem registrada aprova, sem o registro das execuções [{sigla}]",
            not na_nota(f"medido ({bd0}/{rid})", cs, reg0),
            f"{na_nota(f'medido ({bd0}/{rid})', cs, reg0)[:1]}")
    g.testa(f"reprovou: citação de sondagem inexistente no arquivo de sondagens [{sigla}]",
            bool(na_nota(f"medido ({bd0}/sd99-2026-01-01)", cs, reg0)))
    g.testa(f"reprovou: citação de sondagem de outra base [{sigla}]",
            any("outra base" in x for x in na_nota(f"medido ({outra}/{rid})", cs, reg0)))
    caminho_s = str(ctx.config.valor("dados.sondagens"))
    g.testa(f"reprovou: menção ao arquivo de sondagens sem citação [{sigla}]",
            bool(na_nota(f"medido, ver `{caminho_s}`", cs, reg0)))
    so_exec = {"bases": {bd0: {"base": "x", "execucoes": [{"id": rid}]}}}
    g.testa(f"reprovou: citação de sondagem existente só no registro das execuções [{sigla}]",
            bool(na_nota(f"medido ({bd0}/{rid})", cs, sem_sondagens))
            and not na_nota(f"medido ({bd0}/{rid})", problemas_citacoes_execucoes, so_exec))
    g.testa(f"citação de sondagem não é procurada no registro das execuções [{sigla}]",
            not na_nota(f"medido ({bd0}/{rid})", problemas_citacoes_execucoes, {"bases": {}}))
    g.testa(f"citação de execução não é procurada no arquivo de sondagens [{sigla}]",
            not na_nota(f"medido ({bd0}/EX-autoteste)", cs, sem_sondagens))
    so_sond = {"bases": {bd0: {"sondagens": [{"id": "EX-autoteste"}]}}}
    g.testa(f"reprovou: citação de execução existente só no arquivo de sondagens [{sigla}]",
            bool(na_nota(f"medido ({bd0}/EX-autoteste)", problemas_citacoes_execucoes,
                         {"bases": {}}))
            and not na_nota(f"medido ({bd0}/EX-autoteste)", cs, so_sond))

    with tempfile.TemporaryDirectory() as tmp:
        # Arquivo de sondagens ilegível: a geração recusa com DADOS, em vez de gerar o roteiro
        # sem os resultados; ausente, gera sem eles.
        ilegivel = pathlib.Path(tmp) / pathlib.Path(ctx.config.valor("dados.sondagens")).name
        ilegivel.write_text("{ ilegível", encoding="utf-8")
        cod, texto = _codigo(lambda: gera(_com_config(ctx, **{"dados.sondagens":
                                                              str(ilegivel)}), [alvo]))
        g.testa(f"arquivo de sondagens ilegível recusa a geração com DADOS [{alvo}]",
                cod == DADOS, f"{cod.name} {texto[-120:]}")
        ilegivel.unlink()
        cod, texto = _codigo(lambda: gera(_com_config(ctx, **{"dados.sondagens":
                                                              str(ilegivel)}), [alvo]))
        g.testa(f"arquivo de sondagens ausente não impede a geração [{alvo}]",
                cod in (Saida.OK, Saida.REPROVADO) and "ilegível" not in texto,
                f"{cod.name} {texto[-120:]}")

    # Ordem do roteiro por dependência.
    _, _, texto = gera_base(ctx, d, alvo)
    ordem = re.findall(rf"^#### ({G.I_SD.prefixo}\d+)", texto, re.M)
    pos = {s: k for k, s in enumerate(ordem)}
    viola = [(s["id"], x) for s in dado["sondagens"] for x in s.get("depende_de", [])
             if pos.get(x, -1) > pos.get(s["id"], -1)]
    g.testa(f"roteiro em ordem de dependência [{alvo}]", ordem and not viola, f"{viola}")

    # Sondagem registrada: sai do roteiro e entra na tabela das registradas, e a dependência
    # dela vem marcada. Resultado sintético, de uma sondagem da qual outra dependa, se houver.
    bd_a = next(b["id"] for b in d["bases"] if b["sigla"] == alvo)
    deps = [(s_["id"], x) for s_ in dado["sondagens"] for x in s_.get("depende_de", [])]
    sd_r = deps[0][1] if deps else dado["sondagens"][0]["id"]
    rid_r = f"{sd_r.lower()}-2026-01-01"
    res_r = {"bases": {bd_a: {"base": "x", "sondagens": [
        {"id": rid_r, "sondagem": sd_r, "data_hora": "2026-01-01T10:00",
         "consultas": [], "leitura": 1, "observacao": ""}]}}}
    _, _, com_r = gera_base(ctx, d, alvo, resultados=res_r)
    _, _, sem_r = gera_base(ctx, d, alvo, resultados={"bases": {}})
    tabela = com_r.split(G.ESQUELETO["s1_registradas"], 1)[-1].split("\n## ", 1)[0] \
        if G.ESQUELETO["s1_registradas"] in com_r else ""
    conclusao = next(x for x in dado["sondagens"] if x["id"] == sd_r)["leituras"][0]["conclusao"]
    g.testa(f"sondagem registrada sai do roteiro e entra na tabela, com a citação [{alvo}]",
            f"#### {sd_r} —" not in com_r and f"| {sd_r} |" in tabela
            and f"({bd_a}/{rid_r})" in tabela and conclusao in tabela
            and f"#### {sd_r} —" in sem_r, f"{sd_r}: {tabela[:160]!r}")
    g.testa(f"sem sondagem registrada, sem a subseção das registradas [{alvo}]",
            G.ESQUELETO["s1_registradas"] not in sem_r
            and G.ESQUELETO["s1_sondagens"] in sem_r)
    if deps:
        g.testa(f"dependência de sondagem registrada marcada \"(registrada)\" [{alvo}]",
                f"{sd_r} (registrada)" in com_r and f"{sd_r} (registrada)" not in sem_r)
    else:
        g.nao_executa("dependência registrada: nenhuma sondagem com `depende_de`", quantos=1)

    # Sondagem sem elemento verificado (medição de retorno): o roteiro não traz a linha dos
    # elementos vazia; com elemento, traz.
    fonte_v, comp_v = PR.composicao_da_base(ctx, d, alvo)
    sd_v = next((k for k, v in fonte_v["sondagens"].items() if v["elementos"]), None)
    if sd_v is None:
        g.nao_executa("linha dos elementos: nenhuma sondagem com elemento verificado",
                      quantos=1)
    else:
        com_el = "\n".join(PR.roteiro_da_sondagem(fonte_v, comp_v, sd_v))
        fonte_v = copy.deepcopy(fonte_v)
        fonte_v["sondagens"][sd_v]["elementos"] = []
        sem_el = "\n".join(PR.roteiro_da_sondagem(fonte_v, comp_v, sd_v))
        g.testa(f"sondagem sem elemento verificado não traz a linha dos elementos [{alvo}]",
                "**Elementos verificados:**" in com_el
                and "**Elementos verificados:**" not in sem_el, sem_el[:160])

    # Roteiro de sondagem registrada sob pedido: impresso, com o resultado, sem gravar.
    with tempfile.TemporaryDirectory() as tmp:
        arq_s = pathlib.Path(tmp) / "sondagens.json"
        arq_s.write_text(json.dumps(res_r), encoding="utf-8")
        cx = _com_config(ctx, **{"dados.sondagens": str(arq_s),
                                 "documentos.procedimento":
                                 f"{tmp}/procedimentos_busca_{{sigla}}.md"})
        cod, texto = _codigo(lambda: imprime_sondagem(cx, alvo, sd_r))
        g.testa(f"`--sondagem` imprime o roteiro completo com o resultado, sem gravar "
                f"[{alvo}]",
                cod == Saida.OK and f"#### {sd_r} —" in texto and f"({bd_a}/{rid_r})" in texto
                and not any(pathlib.Path(tmp).glob("procedimentos_busca_*")),
                f"{cod.name} {texto[:120]!r}")
        cod, texto = _codigo(lambda: imprime_sondagem(cx, alvo, f"{G.I_SD.prefixo}999"))
        g.testa(f"`--sondagem` de sondagem inexistente sai com USO, nomeando-a e a base "
                f"[{alvo}]", cod == U and f"{G.I_SD.prefixo}999" in texto and alvo in texto,
                f"{cod.name} {texto[-120:]}")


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

    # Termo indecidível sem exceção reprova a geração.
    alvo = d["bases"][0]["sigla"]
    cod, texto = _codigo(lambda: gera_base(ctx.com_flexoes(""), d, alvo))
    g.testa(f"flexão indecidível sem exceção reprova a geração [{alvo}]",
            cod == Saida.REPROVADO and "indecidível" in texto, f"{cod.name} {texto[-120:]}")

    def excecao(nome, texto, trecho):
        cod, msg = _codigo(lambda: le_excecoes(ctx.com_flexoes(texto)))
        g.testa(f"exceção inválida reprova: {nome}", cod == P and trecho in msg,
                f"{cod.name} {msg[-120:]}")
    um = '[[excecoes]]\ntermo = "education"\nidioma = "en"\n'
    excecao("sem origem", um + 'tipo = "nao_contavel"\n', "origem")
    excecao("tipo fora do domínio", um + 'tipo = "raro"\norigem = "x"\n', "fora do domínio")
    excecao("repetida", (um + 'tipo = "nao_contavel"\norigem = "x"\n') * 2, "repetida")
    excecao("irregular sem formas", um + 'tipo = "irregular"\norigem = "x"\n', "formas")
    e = le_excecoes(ctx.com_flexoes('[[excecoes]]\ntermo = "termo-orfao-autoteste"\n'
                                    'idioma = "en"\ntipo = "nao_contavel"\norigem = "x"\n'))
    g.testa("exceção órfã é relatada", orfas(e, d) == [("termo-orfao-autoteste", "en")])
    g.testa("exceção de termo escrito à mão na fonte (subconjunto, curada) não é órfã",
            orfas(e, d, {"termo-orfao-autoteste"}) == [])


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
    from .. import fonte as FO
    from .. import procedimentos as PR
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
        return "expressao" in c and not any(x in c for x in ("consulta",) + G.TRANSFORMACOES)

    def le(sigla, dado):
        cx = com_fonte(ctx, sigla, dado)
        return lambda: le_fonte(cx, d, sigla)

    def compoe(sigla, dado, classe=None):
        cx = com_fonte(ctx, sigla, dado)
        return lambda: (classe or PR.Composicao)(cx, d, le_fonte(cx, d, sigla))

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
    fora = f"{G.I_EB.prefixo}{len(d['expressoes']) + 1}"
    reprova("expressão inexistente", le(*na_ref(expressao=fora)), (sd, cons, fora), sigla)
    reprova("`metade` com parte fora de {1, 2}",
            le(*na_ref(metade={"faceta": d["facetas"][0]["id"], "parte": 3})),
            (sd, cons, "parte 3"), sigla)
    reprova("`metade` de faceta inexistente",
            le(*na_ref(metade={"faceta": "FCT99", "parte": 1})), (sd, cons, "FCT99"), sigla)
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
            c.update(expressao=d["executada"], sem_proximidade=True)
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
                le(*prosa(f"o bloco de {d['executada']} no {G.LOCUCAO_REFERENCIA}")),
                (sd3, cons3, repr(d["executada"]), "expressao"), s3)
        reprova("consulta em prosa com a locução", le(*prosa(f"copiar do "
                                                             f"{G.LOCUCAO_REFERENCIA}")),
                (sd3, cons3, G.LOCUCAO_REFERENCIA), s3)
        if cor:
            reprova("consulta em prosa com a cor de uma faceta",
                    le(*prosa(f"a faceta {cor} inteira")), (sd3, cons3, cor), s3)
        reprova("`consulta` declarada com `texto`",
                le(*muda(b3, lambda x: x["sondagens"][i3]["consultas"][k3].update(
                    consulta=G.CONSULTA_MAIS_LONGA))), (sd3, cons3, "só se declaram"), s3)
        cod, texto = _codigo(le(*b3))
        g.testa(f"consulta literal comum não reprova [{s3}]", cod == Saida.OK, texto[-120:])
        # Conferência de marcas desligada: a consulta em prosa passaria (o caso falharia).
        original = FO.marcas_de_referencia
        FO.marcas_de_referencia = lambda *a: []
        try:
            cod, _ = _codigo(le(*prosa(f"o bloco de {d['executada']} no "
                                       f"{G.LOCUCAO_REFERENCIA}")))
        finally:
            FO.marcas_de_referencia = original
        g.testa(f"com a conferência de marcas desligada, a consulta em prosa passa (o caso "
                f"falharia) [{s3}]", cod == Saida.OK, cod.name)

    # -- camada da composição (resolução)
    _, comp0, texto0 = gera_base(com_fonte(ctx, *base_ref), d, sigla)
    alvo = dado0["sondagens"][i]["consultas"][k]["expressao"]
    bloco = comp0.expressoes[alvo]["consultas"][0]["texto"]
    resolvido = comp0.sondagens[sd][k]["texto"]
    g.testa(f"consulta por referência igual ao bloco de {alvo} na §4 [{sigla}]",
            resolvido == bloco and f"```\n{bloco}\n```" in texto0.split(
                G.ESQUELETO["s4"])[1] and f"```\n{resolvido}\n```" in texto0.split(
                G.ESQUELETO["s2"])[0], f"{len(resolvido)} × {len(bloco)}")

    # Strings alteradas: o bloco da sondagem acompanha a composição, sem edição da fonte.
    marca = "zzstringalterada"

    class Alterada(PR.Composicao):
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

    longa = acha(lambda x, c: c.get("consulta") == G.CONSULTA_MAIS_LONGA)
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

        class SemEfeito(PR.Composicao):
            def _ancoras(self, partes, sem_proximidade=False, distancia=None):
                return super()._ancoras(partes, False, distancia)
        reprova("com a composição que ignora `sem_proximidade`, a transformação sem efeito",
                compoe(*b5, classe=SemEfeito), (sd5, cons5, "não muda a consulta"), s5)

        # Teto: a resolução reprova o texto acima do teto (composição que o alonga).
        def teto_justo(x):
            x["cobertura"]["teto"] = max(len(c["texto"]) for e in comp5.expressoes.values()
                                         for c in e["consultas"])

        class Alonga(PR.Composicao):
            # Só a consulta `sem_proximidade` se alonga: o caso mede a dela.
            def _transformada(self, ident, onde, sem_prox, *a):
                t = super()._transformada(ident, onde, sem_prox, *a)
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
            termos = [PR.literal(t, comp6.aspas) for t in comp6.strings[fid]["termos"]]
            inteira = comp6.expressoes[e6]["consultas"][0]["texto"]
            da = [[t for t in _tokens(comp6.sondagens[sd6][partes[n]]["texto"]) if t in termos]
                  for n in sorted(partes)]
            return (sorted(partes) == list(G.METADE_PARTES) and all(da)
                    and da[0] + da[1] == termos
                    and [t for t in _tokens(inteira) if t in termos] == termos)
        g.testa(f"`metade`: a união das partes é a string da faceta {fid}, em ordem [{s6}]",
                confere_metades())

        class SemMetade(PR.Composicao):
            def _transformada(self, ident, onde, sem_prox, metade, *resto):
                return super()._transformada(ident, onde, sem_prox, None, *resto)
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

        class SemDistancia(PR.Composicao):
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
            grupo9 = PR.grupo(termos9, ancora["campo"], ancora["forma"], comp.aspas)
            filtros = [x for x in comp.clausulas if x in r["texto"]]
            pos_f = min((r["texto"].index(x) for x in filtros), default=len(r["texto"]))
            return (f" AND {grupo9}" in r["texto"]
                    and r["texto"].index(grupo9) < pos_f
                    and G.MARCA_FORA_DO_PROTOCOLO in r["origem"]
                    and all(f"`{t}`" in r["origem"] for t in termos9)), r
        ok9, r9 = confere_restricao()
        g.testa(f"`restricao`: grupo no campo das âncoras, antes dos filtros, marcado fora do "
                f"protocolo [{s9}]", ok9, r9["origem"])

        class SemRestricao(PR.Composicao):
            def _texto(self, ancoras, outros, sem_proximidade=False, distancia=None,
                       restricao=None):
                return super()._texto(ancoras, outros, sem_proximidade, distancia, None)
        g.testa(f"com a `restricao` desligada, a conferência do grupo falha [{s9}]",
                not confere_restricao(SemRestricao)[0])

        class SemMarca(PR.Composicao):
            def resolve(self, sd_, k_, c):
                r = super().resolve(sd_, k_, c)
                return dict(r, origem=(r["origem"] or "").replace(G.MARCA_FORA_DO_PROTOCOLO,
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
        with tempfile.TemporaryDirectory() as tmp9:
            reg9 = pathlib.Path(tmp9) / "registro.json"
            n9 = len(dado9["sondagens"][i9]["consultas"])
            _codigo(lambda: registra(com_fonte(ctx, *b9), s9, sd9, [1] * n9,
                                     1, "2026-01-01T10:00", caminho=reg9))
            bd9 = next(b["id"] for b in d["bases"] if b["sigla"] == s9)
            txt9 = json.loads(reg9.read_text(encoding="utf-8"))["bases"][bd9]["sondagens"][0][
                "consultas"][k9]["texto"] if reg9.exists() else ""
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
    with tempfile.TemporaryDirectory() as tmp:
        reg = pathlib.Path(tmp) / "registro.json"
        n = len(dado0["sondagens"][i]["consultas"])
        cx = com_fonte(ctx, *base_ref)

        def gravado():
            reg.unlink(missing_ok=True)
            _codigo(lambda: registra(cx, sigla, sd, [1] * n, 1, "2026-01-01T10:00",
                                     caminho=reg))
            if not reg.exists():
                return None
            r = json.loads(reg.read_text(encoding="utf-8"))
            bd = next(b["id"] for b in d["bases"] if b["sigla"] == sigla)
            return r["bases"][bd]["sondagens"][0]["consultas"][k]["texto"]
        texto_reg = gravado()
        g.testa(f"registro grava o texto resolvido de {alvo}, não a referência [{sigla}]",
                texto_reg == bloco, f"{(texto_reg or '')[:80]!r}")

        class Referencia(PR.Composicao):
            def resolve(self, sd_, k_, c):
                r = super().resolve(sd_, k_, c)
                return dict(r, texto=c.get("expressao") or r["texto"])
        original = SO.Composicao
        SO.Composicao = Referencia
        try:
            texto_ref = gravado()
        finally:
            SO.Composicao = original
        g.testa(f"com o registro gravando a referência, o caso falharia [{sigla}]",
                texto_ref is not None and texto_ref != bloco, f"{texto_ref!r}")
