"""Fase de padronização: proposta de forma para os termos que destoam no CT e idioma.

Por CT e idioma, sobre todas as linhas do quadro:

- **caixa**: termo com palavra de inicial maiúscula (fora de sigla, toda em maiúsculas, e
  de palavra com maiúscula interna) quando os demais termos estão em minúsculas. A
  heurística não reconhece nome próprio, e a proposta o diz;
- **hífen**: formas que só diferem por hífen ou espaço; propõe-se a mais frequente, e, no
  empate, a primeira na ordem do quadro;
- **número**: o quadro prioriza a forma sem flexão (a forma base, o singular). Todo termo
  flexionado, cuja forma base pelas regras e exceções de flexão do projeto (`flexao.py`)
  difere dele, recebe a forma base recomendada, qualquer que seja o número dos demais termos
  do CT. A forma base é o candidato cujo plural, pela regra ou pela exceção declarada, é o
  termo; com mais de um candidato, ou nenhum, o número é indecidível e o termo não é
  relatado. O plural não se escreve no quadro: é derivado por base, na composição de cada
  base (adaptador e procedimento), e conferido por `documentos conferir`.

A fase também lista a forma igual entre idiomas em linhas diferentes (conferência lexical de
`coerencia.formas_entre_idiomas`). Tudo é proposta: nada reprova e nada é gravado.
"""

import itertools

from .. import gramatica as G
from ..flexao import PARADAS, Indecidivel, formas
from ..markdown import normaliza


def _todos(f, idioma):
    """Termos do CT no idioma, na ordem das linhas do quadro."""
    return [t for r in G.LINHAS_CT for t in f["linhas"][idioma][r.interno]]


# ------------------------------------------------------------------------------ caixa
def _palavra_com_caixa(p):
    """Palavra de inicial maiúscula que não é sigla nem tem maiúscula interna."""
    letras = [c for c in p if c.isalpha()]
    if not letras or not letras[0].isupper():
        return False
    if all(c.isupper() for c in letras):
        return False                            # sigla
    return not any(c.isupper() for c in letras[1:])


def caixa(termos):
    """[(termo, proposta)] dos termos com caixa destoante."""
    com = [t for t in termos if any(_palavra_com_caixa(p) for p in t.split())]
    if not com or len(com) * 2 >= len(termos):
        return []
    return [(t, " ".join(p.lower() if _palavra_com_caixa(p) else p for p in t.split()))
            for t in com]


# ------------------------------------------------------------------------------ hífen
def hifen(termos):
    """[(formas, proposta)] de cada grupo de formas que só diferem por hífen ou espaço."""
    grupos = {}
    for t in termos:
        grupos.setdefault(normaliza(t.replace("-", " ")), []).append(t)
    saida = []
    for formas_ in grupos.values():
        distintas = list(dict.fromkeys(formas_))
        if len(distintas) < 2:
            continue
        proposta = max(distintas, key=lambda x: (formas_.count(x), -distintas.index(x)))
        saida.append((distintas, proposta))
    return saida


# ----------------------------------------------------------------------------- número
_FINAIS = {
    "en": (("ies", "y"), ("es", ""), ("s", "")),
    "pt": (("ões", "ão"), ("ães", "ão"), ("ãos", "ão"), ("ais", "al"), ("éis", "el"),
           ("eis", "il"), ("óis", "ol"), ("is", "l"), ("ns", "m"), ("es", ""), ("s", "")),
    "es": (("ces", "z"), ("es", ""), ("s", "")),
}


def _candidatas(palavra, idioma):
    saida = [palavra]
    for fim, troca in _FINAIS.get(idioma, ()):
        if palavra.lower().endswith(fim) and len(palavra) > len(fim):
            saida.append(palavra[:-len(fim)] + troca)
    return saida


def singular(termo, idioma, excecoes):
    """O singular do termo, se ele é plural decidível de um único candidato; senão None
    (singular, não contável ou indecidível)."""
    palavras = termo.split()
    if not palavras or (termo, idioma) in excecoes:
        return None             # a exceção declara o termo como forma de base
    if idioma == "en":
        flexionadas = [len(palavras) - 1]
    else:
        flexionadas = []
        for n, p in enumerate(palavras):
            if p.lower() in PARADAS.get(idioma, set()):
                break
            flexionadas.append(n)
    opcoes = [(_candidatas(p, idioma) if n in flexionadas else [p])
              for n, p in enumerate(palavras)]
    candidatos = set()
    for combinacao in itertools.islice(itertools.product(*opcoes), 64):
        s = " ".join(combinacao)
        if s == termo:
            continue
        try:
            if termo in {f for f, _ in formas(s, idioma, excecoes)}:
                candidatos.add(s)
        except Indecidivel:
            continue
    for (t, i), e in excecoes.items():
        if i == idioma and e["tipo"] == G.EXC_IRREGULAR and termo in e["formas"]:
            candidatos.add(t)
    return next(iter(candidatos)) if len(candidatos) == 1 else None


def numero(termos, idioma, excecoes):
    """[(termo, forma base recomendada)] de cada termo flexionado, qualquer que seja o número
    dos demais termos do CT e idioma."""
    return [(t, s) for t in termos if (s := singular(t, idioma, excecoes))]


# ------------------------------------------------------------------------------- fase
def propostas(d, excecoes):
    """[texto] das propostas de padronização, por CT e idioma, e as formas iguais entre
    idiomas em linhas diferentes. Não reprova nem grava."""
    from ..coerencia import formas_entre_idiomas                    # noqa: PLC0415
    saida = []
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            termos = _todos(f, idioma)
            onde = f"{f['ct']} {idioma}"
            descritores = {normaliza(x) for x in f["linhas"][idioma][G.R_DESCRITORES.interno]}
            for t, s in numero(termos, idioma, excecoes):
                nota = (" (descritor: a forma é a do instrumento, e a forma base, se adotada, "
                        "é consultada como qualquer termo)"
                        if normaliza(t) in descritores else "")
                saida.append(f"{onde}: número — {t!r} flexionado (plural); forma base "
                             f"recomendada {s!r}: o quadro prioriza a forma sem flexão, e o "
                             f"plural é derivado por base{nota}")
            for formas_, p in hifen(termos):
                saida.append(f"{onde}: hífen — {', '.join(repr(x) for x in formas_)} só "
                             f"diferem por hífen ou espaço; forma proposta {p!r}")
            for t, p in caixa(termos):
                saida.append(f"{onde}: caixa — {t!r} com maiúscula entre termos em "
                             f"minúsculas; forma proposta {p!r} (conferir se é nome próprio)")
    saida += [f"forma entre idiomas — {x}" for x in formas_entre_idiomas(d)]
    return saida
