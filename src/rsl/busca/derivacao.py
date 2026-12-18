"""Derivação local: a pertinência de cada registro da exportação da executada às demais
expressões, as contagens da busca e a ordem de filtragem."""

import csv
import io
import re

from .. import achados
from ..dominio import comum as C
from ..arquivos import grava
from ..config import relativo
from ..erros import Reprovado
from ..dominio.termos import FACETA_EXCLUIDOS, formas_de_numero
from ..markdown import normaliza
from ..geracao import idiomas_do_termo
from ..saida import Saida
from . import Busca
from ..dominio.expressoes import satisfaz_em
from .copias import relata_status
from ..adaptadores import CAMPOS, SEPARADOR_VALORES
from .registro import aplica_recorte, relata_corpus


class Padrao:
    """O padrão compilado de um termo, com o pré-filtro das suas palavras literais.

    O padrão exige cada palavra literal do termo (os pedaços normalizados, sem o '*')
    como sequência de caracteres no texto; a ausência de qualquer uma é, portanto, prova de
    que ele não casa, e `search` devolve None sem percorrer o regex. O filtro é condição
    necessária do casamento, derivada das mesmas palavras que compõem o regex: não muda
    resultado, só evita a varredura do texto pelos termos que nele não ocorrem."""

    __slots__ = ("regex", "literais")

    def __init__(self, regex, literais):
        self.regex = regex
        self.literais = literais

    def search(self, texto):
        for lit in self.literais:
            if lit not in texto:
                return None
        return self.regex.search(texto)

    def __getattr__(self, nome):
        return getattr(self.regex, nome)


def padrao(termo):
    """Casamento por palavra inteira, sobre o texto normalizado.

    O '*' do termo vira prefixo livre; fora dele, a palavra casa só como está. As formas de
    número vêm do vocabulário da base (`vocabulario_da_base`), geradas pela mesma flexão
    que compõe a consulta, e não de sufixo aproximado. As palavras se ligam por espaço, e
    hífen e pontuação, que `normaliza` reduz a espaço, equivalem a ele. A proximidade e a
    restrição de campo da base não se reproduzem: são a aproximação que o teste de
    fidelidade mede.

    Devolve um `Padrao`: o regex, mais as palavras literais que ele exige (pré-filtro)."""
    partes, literais = [], []
    for palavra in termo.split():
        # O '*' separa pedaços normalizados à parte: `normaliza` apagaria um marcador.
        palavras = [normaliza(x).split() for x in palavra.split("*")]
        pedacos = [r"\s+".join(map(re.escape, ps)) for ps in palavras]
        if any(pedacos):
            partes.append(r"\w*".join(pedacos))
            literais += [p for ps in palavras for p in ps]
    regex = re.compile(r"(?<!\w)" + r"\s+".join(partes) + r"(?!\w)")
    # As mais longas primeiro: são as mais raras e reprovam o filtro mais cedo.
    return Padrao(regex, tuple(sorted(set(literais), key=len, reverse=True)))


def vocabulario_da_base(b, sigla):
    """{fid: {"nome", "termos", "padroes"}} da base: os termos da string composta para ela
    (`Composicao`: idiomas e redução da fonte, formas de número da regra e da exceção,
    radical truncado), mais as formas de número de cada termo sem '*', mesmo quando a base
    lematiza — a string dela não traz o plural, mas a base o casa. A soma não muda a
    consulta, só o casamento local. Flexão indecidível reprova nomeando a base.

    A composição vem do derivado da base, que o memo do contexto guarda pela chave de
    conteúdo; o vocabulário fica na mesma chave, e a flexão indecidível continua a reprovar
    como em `da_base`."""
    from ..adaptadores import da_base                                # noqa: PLC0415
    base = da_base(b.ctx, b.d, sigla).derivado
    comp = base["comp"]
    if comp.indecidiveis:
        raise Reprovado(
            f"{sigla}: flexão indecidível — " + "; ".join(
                f"{e.termo!r} ({e.idioma}): {e.motivo}" for e in comp.indecidiveis)
            + f"; declarar a contagem em `{b.ctx.config.valor('protocolo.termos')}`",
            acao=achados.ORIENTACAO[achados.FLEXAO_INDECIDIVEL]([sigla], b.ctx.config))

    def calcula():
        facetas = {}
        for fid, s in comp.strings.items():
            idioma_de = idiomas_do_termo(b.d, fid)
            numero = formas_de_numero([t for t in s["termos"] if "*" not in t],
                                      lambda x, m=idioma_de: m.get(x, []), comp.excecoes)
            vistos, limpos = set(), []
            for t in list(s["termos"]) + sorted(numero):
                k = t.lower()
                if k not in vistos:
                    vistos.add(k)
                    limpos.append(t)
            nome = next((f["nome"] for f in b.d["facetas"] if f["id"] == fid), "")
            facetas[fid] = {"nome": nome, "termos": limpos,
                            "padroes": [padrao(t) for t in limpos]}
        if comp.exclusao_termos:
            idioma_de = idiomas_do_termo(b.d, FACETA_EXCLUIDOS)
            numero = formas_de_numero([t for t in comp.exclusao_termos if "*" not in t],
                                      lambda x, m=idioma_de: m.get(x, []), comp.excecoes)
            vistos, limpos = set(), []
            for t in list(comp.exclusao_termos) + sorted(numero):
                k = t.lower()
                if k not in vistos:
                    vistos.add(k)
                    limpos.append(t)
            facetas[FACETA_EXCLUIDOS] = {"nome": "", "termos": limpos,
                                         "padroes": [padrao(t) for t in limpos]}
        return facetas

    memo = getattr(b, "memo", None)
    chave = base.get("_memo_chave")
    if memo is None or chave is None:
        return calcula()
    return memo.pega("vocabulario", chave, calcula)


def carrega_facetas(b, siglas):
    """{sigla: vocabulário da base} das bases pedidas: cada registro se casa com os termos
    da sua própria base."""
    return {sigla: vocabulario_da_base(b, sigla) for sigla in sorted(set(siglas))}


def texto_do(reg):
    return normaliza(" ".join((reg["titulo"], reg["resumo"], reg["palavras_chave"])))


def segmentos_do(reg):
    """Os trechos em que um termo pode casar: o título, o resumo e cada palavra-chave, à
    parte. Unidos num texto só, a normalização apagaria a fronteira entre eles, e um termo
    de várias palavras casaria juntando o fim de um com o começo do outro — `learning;
    context awareness` daria `learning context` —, o que a base não faz entre valores
    distintos do campo."""
    trechos = [reg["titulo"], reg["resumo"]]
    trechos += (reg["palavras_chave"] or "").split(SEPARADOR_VALORES.strip())
    return [t for t in (normaliza(x) for x in trechos) if t]


def termos_atingidos(reg, vocabulario, memo=None):
    """{fid: [termos]} das facetas reconhecidas no registro, trecho a trecho.

    Os termos são os da base do registro, na ordem do vocabulário, e só entram os que casam
    em pelo menos um trecho (título, resumo ou palavra-chave). É a evidência da sugestão de
    faceta: a faceta que não casa não aparece, e a que casa traz os termos que a sustentam.

    Com `memo`, o resultado por vocabulário e por conteúdo do registro (os trechos que o
    casamento lê) fica no memo do cálculo: registro novo ou alterado tem outra chave. O
    vocabulário fica retido pelo memo, de modo que o `id` usado na chave não se reaproveita."""
    vocab = vocabulario[reg["base"]]
    trechos = segmentos_do(reg)

    def calcula():
        return vocab, {fid: [t for t, p in zip(f["termos"], f["padroes"])
                             if any(p.search(tr) for tr in trechos)]
                       for fid, f in vocab.items()}

    if memo is None:
        achados = calcula()[1]
    else:
        achados = memo.pega("termos_atingidos", (id(vocab), tuple(trechos)), calcula)[1]
    return {fid: list(termos) for fid, termos in achados.items() if termos}


def facetas_atingidas(reg, vocabulario, memo=None):
    """Facetas reconhecidas no registro pelos termos da base dele, trecho a trecho."""
    return set(termos_atingidos(reg, vocabulario, memo=memo))


def expressoes_de(b, fac):
    """Expressões do corpus a que o registro pertence — a expressão de controle fica de fora.

    A expressão de controle não compõe o corpus e só se mede contra a exportação própria; listá-la aqui
    diria que todo registro da executada pertence a ela, o que é verdade e não informa nada.
    """
    return [n for n in b.grupos if n != b.controle and satisfaz_em(b.grupos, n, fac)]


def chave_ordem(b, reg, exprs):
    """Ordem de leitura da 1ª filtragem: pertinência às expressões ricas primeiro, depois
    recência (`[busca] ano_recencia`), depois o ano.

    Riqueza é o número de grupos de facetas exigidos pela expressão mais rica atingida.
    É a ordem de leitura, não critério de elegibilidade."""
    riqueza = max((len(b.grupos[e]) for e in exprs), default=0)
    try:
        ano = int(re.search(r"(19|20)\d{2}", reg["ano"] or "").group(0))
    except Exception:                                               # noqa: BLE001
        ano = 0
    recente = 1 if ano >= b.config.valor("busca.ano_recencia") else 0
    return (-riqueza, -recente, -ano)


def derivar(b, saidas=None):
    """Calcula a derivação e grava as saídas pedidas.

    `saidas` é o conjunto de chaves de `[saidas]` a gravar — `registros`, `contagens`,
    `ordem_filtragem` —; sem ele, grava as três, como o comando único anterior. O cálculo é
    o mesmo para as três ações, e cada ação grava só o seu arquivo."""
    saidas = {"registros", "contagens", "ordem_filtragem"} if saidas is None else set(saidas)
    leitura = b.registro.corpus()
    lidas = relata_corpus(leitura)
    facetas = carrega_facetas(b, (c["base"] for c in lidas))
    print("\nLendo as exportações da executada:")
    retirados_local = []
    regs = leitura.identificados(retirados=retirados_local, relatar=False)
    lidos_por_base = {}
    for r in regs + retirados_local:
        base = r.get("base", "?")
        lidos_por_base[base] = lidos_por_base.get(base, 0) + 1
    retirados_por_base = {}
    for r in retirados_local:
        retirados_por_base[r.get("base", "?")] = retirados_por_base.get(
            r.get("base", "?"), 0) + 1
    bases_locais = sorted(set(lidos_por_base) & set(b.bases_recorte_local))
    if bases_locais:
        print("\nRecorte local (por base, aplicado antes do uso):")
        for base in bases_locais:
            lidos = lidos_por_base[base]
            retirados = retirados_por_base.get(base, 0)
            print(f"  {base}: {lidos} lidos, {retirados} retirados pelo recorte local, "
                  f"{lidos - retirados} seguem")
    regs, fora = aplica_recorte(b, regs)
    unicos = [r for r in regs if not r["duplicata_de"]]

    destinos = {k: b.config.saida(k) for k in ("registros", "contagens", "ordem_filtragem")}
    for k in saidas:
        destinos[k].parent.mkdir(parents=True, exist_ok=True)
    por_registro = {}
    for r in regs:
        fac = facetas_atingidas(r, facetas, memo=getattr(b, "memo", None))
        exprs = expressoes_de(b, fac)
        if FACETA_EXCLUIDOS not in fac and b.executada not in exprs:
            # O registro veio da executada na base, mas o casamento local não confirma as
            # âncoras: é divergência esperada (Keywords Plus, lematização), não descarte.
            # Negado pela exclusão, não pertence a expressão nenhuma.
            exprs = sorted(set(exprs) | {b.executada})
        por_registro[r["registro"]] = (fac, exprs, chave_ordem(b, r, exprs))

    unicos.sort(key=lambda r: por_registro[r["registro"]][2])
    ordem = {}
    for i, r in enumerate(unicos, 1):
        ordem[r["registro"]] = i
    linhas = unicos + [r for r in regs if r["duplicata_de"]]

    contagens, brutas = {}, {}
    for r in unicos:
        for n in por_registro[r["registro"]][1]:
            contagens[(r["base"], n)] = contagens.get((r["base"], n), 0) + 1
    for r in regs:
        for n in por_registro[r["registro"]][1]:
            brutas[(r["base"], n)] = brutas.get((r["base"], n), 0) + 1

    cols = list(CAMPOS) + ["base", "arquivo_origem", "consulta", "registro", "duplicata_de",
                           "facetas", "expressoes", "ancoras_confirmadas", "recorte", "ordem"]
    if "registros" in saidas:
        buf = io.StringIO(newline="")
        w = csv.DictWriter(buf, fieldnames=cols, delimiter=";")
        w.writeheader()
        for r in linhas:
            fac, exprs, _ = por_registro[r["registro"]]
            w.writerow({**{k: r[k] for k in CAMPOS},
                        "base": r["base"], "arquivo_origem": r["arquivo_origem"],
                        "consulta": r["consulta"], "registro": r["registro"],
                        "duplicata_de": r["duplicata_de"],
                        "facetas": " ".join(sorted(fac - {FACETA_EXCLUIDOS})),
                        "expressoes": " ".join(sorted(exprs)),
                        "ancoras_confirmadas": "sim" if b.ancoras <= fac else "não",
                        "recorte": r.get("recorte", ""),
                        "ordem": ordem.get(r["registro"], "")})
        grava(destinos["registros"], buf.getvalue(), encoding="utf-8-sig")

    if "contagens" in saidas:
        bases = sorted({r["base"] for r in regs})
        buf = io.StringIO(newline="")
        w = csv.writer(buf, delimiter=";")
        w.writerow(["base", "expressao", "facetas_exigidas", "registros",
                    "registros_com_duplicatas", "procedencia"])
        for base in bases:
            for n in sorted(b.grupos):
                composicao = " AND ".join(
                    grupo[0] if len(grupo) == 1 else "(" + " OR ".join(grupo) + ")"
                    for grupo in b.grupos[n])
                if n == b.controle:
                    w.writerow([base, n, composicao, "", "",
                                f"{C.EXPRESSAO_CONTROLE.upper()} — fora do corpus, executada à parte"])
                elif n == b.executada:
                    w.writerow([base, n, composicao, contagens.get((base, n), 0),
                                brutas.get((base, n), 0), "EXECUTADA"])
                else:
                    w.writerow([base, n, composicao, contagens.get((base, n), 0),
                                brutas.get((base, n), 0), "DERIVADA"])
        grava(destinos["contagens"], buf.getvalue(), encoding="utf-8-sig")

    if "ordem_filtragem" in saidas:
        buf = io.StringIO(newline="")
        w = csv.writer(buf, delimiter=";")
        w.writerow(["ordem", "base", "ano", "expressoes", "titulo", "doi"])
        for r in unicos:
            _, exprs, _ = por_registro[r["registro"]]
            w.writerow([ordem[r["registro"]], r["base"], r["ano"],
                        " ".join(sorted(exprs)), r["titulo"], r["doi"]])
        grava(destinos["ordem_filtragem"], buf.getvalue(), encoding="utf-8-sig")

    print(f"\n{len(linhas)} registros processados, {len(unicos)} únicos.")
    escritos = [relativo(destinos[k]) for k in
                ("registros", "contagens", "ordem_filtragem") if k in saidas]
    print(", ".join(escritos) + (" gravado." if len(escritos) == 1 else " gravados."))
    sem_ancora = sum(1 for r in unicos if not (b.ancoras <= por_registro[r["registro"]][0]))
    if sem_ancora:
        pct = 100 * sem_ancora / len(unicos)
        print(f"\nAVISO: em {sem_ancora} registros ({pct:.1f}%) o casamento local não confirmou "
              "as âncoras. É divergência esperada — a base casou por Keywords Plus ou por "
              "lematização. Nenhum registro foi descartado. Se esse percentual for alto, o teste "
              "de fidelidade tende a reprovar.")
    print("\nAs contagens das expressões não executadas são DERIVADAS. Declará-las como tal "
          "nas contagens da busca e no relatório, "
          "e só aceitá-las após o teste de fidelidade (python3 -m rsl indicadores medir --fidelidade).")
    return Saida.OK


def _cmd(ctx, a, saidas):
    b = Busca(ctx, force=getattr(a, "rebaixar", False) if a else False)
    codigo = derivar(b, saidas)
    relata_status(ctx)
    return codigo


def cmd_derivar(ctx, a=None):
    """Grava só as contagens (`contagens_busca.csv`)."""
    return _cmd(ctx, a, {"contagens"})


def cmd_registros_derivar(ctx, a=None):
    """Grava só os registros (`registros.csv`)."""
    return _cmd(ctx, a, {"registros"})


def cmd_filtragem_derivar(ctx, a=None):
    """Grava só a ordem de filtragem (`ordem_filtragem.csv`)."""
    return _cmd(ctx, a, {"ordem_filtragem"})
