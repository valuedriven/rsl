"""Fase de padronização: proposta de forma para os termos que destoam no CT e idioma.

Por CT e idioma, sobre todas as linhas do quadro:

- **caixa**: o quadro prioriza o registro em caixa baixa. Todo termo com palavra de inicial
  maiúscula (fora de sigla, toda em maiúsculas, e de palavra com maiúscula interna) recebe a
  forma em caixa baixa recomendada, qualquer que seja a caixa dos demais termos. A
  heurística não reconhece nome próprio, e a proposta o diz;
- **hífen**: formas que só diferem por hífen ou espaço; propõe-se a mais frequente, e, no
  empate, a primeira na ordem do quadro;
- **número**: o quadro prioriza a forma sem flexão (a forma base, o singular). Todo termo
  flexionado, cuja forma base pelas regras e exceções de flexão do projeto (`flexao.py`)
  difere dele, recebe a forma base recomendada, qualquer que seja o número dos demais termos
  do CT. A forma base é o candidato cujo plural, pela regra ou pela exceção declarada, é o
  termo; com mais de um candidato, ou nenhum, o número é indecidível e o termo não é
  relatado. O plural não se escreve no quadro: é derivado por base, na composição de cada
  base (adaptador e procedimento), e conferido por `documentos validar`.

A exceção irregular invertida — a que declara como base o plural, pela regra, da forma que
declara — não gera proposta de forma base; a ocorrência vai ao Bloco 1 com a sugestão de
inverter ou retirar a exceção no arquivo de flexões.

A fase também lista a forma igual entre idiomas em linhas diferentes (conferência lexical de
`coerencia.grupos_forma_entre_idiomas`). A proposta de termo com `recusa_padronizacao` no
registro não é listada nem aplicada, e entra na contagem do resumo. Tudo é proposta: nada
reprova e nada é gravado.

`plano` calcula as edições que `termos padronizar --gravar` aplica: a retirada da repetição
e da duplicata pela precedência, e a troca pela forma base e pela caixa baixa. Hífen, forma
igual entre idiomas, célula pendente de idioma e atribuição única não se aplicam.
"""

import copy
import itertools
from dataclasses import dataclass, field

from .. import gramatica as G
from ..flexao import PARADAS, Indecidivel, formas
from ..markdown import normaliza_termo


def _todos(f, idioma):
    """Termos do CT no idioma, na ordem das linhas do quadro."""
    return [t for r in G.LINHAS_CT for t in f["linhas"][idioma][r.interno]]


def _em_outro_ct(d, fid, idioma, termo):
    """O termo normalizado já consta do quadro em outra faceta, no idioma."""
    alvo = normaliza_termo(termo)
    return any(f["id"] != fid and any(normaliza_termo(x) == alvo for x in f["termos"].get(idioma, []))
               for f in d["tabelas"])


def _presente(linhas, fid, idioma, termo):
    """O termo normalizado já consta das linhas editadas do CT, no idioma."""
    alvo = normaliza_termo(termo)
    return any(normaliza_termo(x) == alvo for c in G.LINHAS_CT
               for x in linhas[fid][idioma][c.interno])


# ------------------------------------------------------------------------------ caixa
def _palavra_com_caixa(p):
    """Palavra de inicial maiúscula que não é sigla nem tem maiúscula interna."""
    letras = [c for c in p if c.isalpha()]
    if not letras or not letras[0].isupper():
        return False
    if all(c.isupper() for c in letras):
        return False                            # sigla
    return not any(c.isupper() for c in letras[1:])


def caixa_baixa(termo):
    """O termo com as palavras de inicial maiúscula em minúsculas; sigla e palavra com
    maiúscula interna ficam como estão. É a forma em que o quadro registra o termo."""
    return " ".join(p.lower() if _palavra_com_caixa(p) else p for p in termo.split())


def caixa(termos):
    """[(termo, forma em caixa baixa recomendada)] de cada termo com palavra de inicial
    maiúscula, qualquer que seja a caixa dos demais termos."""
    return [(t, b) for t in termos if (b := caixa_baixa(t)) != t]


# ------------------------------------------------------------------------------ hífen
def hifen(termos):
    """[(formas, proposta)] de cada grupo de formas que só diferem por hífen ou espaço."""
    grupos = {}
    for t in termos:
        grupos.setdefault(normaliza_termo(t.replace("-", " ")), []).append(t)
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


# Finais de singular que o "s" final não pluraliza em inglês (thesaurus, corpus, analysis,
# process): retirar o "s" não dá a forma base, e a regra de flexão, que acrescenta "s" ao
# candidato, aprovaria o falso singular ("thesauru").
_SINGULAR_EM_S = {"en": ("us", "ss", "is")}


def _candidatas(palavra, idioma):
    saida = [palavra]
    for fim, troca in _FINAIS.get(idioma, ()):
        if fim == "s" and palavra.lower().endswith(_SINGULAR_EM_S.get(idioma, ())):
            continue
        if palavra.lower().endswith(fim) and len(palavra) > len(fim):
            saida.append(palavra[:-len(fim)] + troca)
    return saida


def excecao_invertida(termo, idioma, excecoes):
    """O termo da exceção irregular que declara `termo` como forma e é, pela regra, o plural
    de `termo`; None quando não há exceção invertida. A exceção invertida declara como base
    o plural da forma que declara."""
    for (t, i), e in (excecoes or {}).items():
        if i != idioma or e["tipo"] != G.EXC_IRREGULAR or termo not in e.get("formas", ()):
            continue
        try:
            if t in {f for f, _ in formas(termo, idioma, {})}:
                return t
        except Indecidivel:
            continue
    return None


def singular(termo, idioma, excecoes):
    """O singular do termo, se ele é plural decidível de um único candidato; senão None
    (singular, não contável, indecidível ou exceção invertida). O número se decide sobre a
    forma em caixa baixa, que é a das exceções de flexão: `Thesaurus` segue a exceção de
    `thesaurus`, e a forma base devolvida fica em caixa baixa."""
    if caixa_baixa(termo) != termo:
        return singular(caixa_baixa(termo), idioma, excecoes)
    palavras = termo.split()
    if not palavras or (termo, idioma) in (excecoes or {}):
        return None             # a exceção declara o termo como forma de base
    if excecao_invertida(termo, idioma, excecoes):
        return None             # a exceção invertida não sustenta proposta de forma base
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
            if termo in {f for f, _ in formas(s, idioma, excecoes or {})}:
                candidatos.add(s)
        except Indecidivel:
            continue
    for (t, i), e in (excecoes or {}).items():
        if i == idioma and e["tipo"] == G.EXC_IRREGULAR and termo in e["formas"]:
            candidatos.add(t)
    return next(iter(candidatos)) if len(candidatos) == 1 else None


def numero(termos, idioma, excecoes):
    """[(termo, forma base recomendada)] de cada termo flexionado, qualquer que seja o número
    dos demais termos do CT e idioma."""
    return [(t, s) for t in termos if (s := singular(t, idioma, excecoes))]


# ----------------------------------------------------------------------- recusa do ReT
def recusas(tabelas):
    """Chaves das tabelas do registro com `recusa_padronizacao` preenchida."""
    return {R_chave(t) for t in tabelas or [] if (t.get("recusa_padronizacao") or "").strip()}


def R_chave(t):
    from .registro import chave_de                                   # noqa: PLC0415
    return chave_de(t)


def _recusado(chaves, fid, idioma, termo):
    return (fid, idioma, normaliza_termo(termo)) in chaves


# ------------------------------------------------------------------------------- fase
def _achados(d, excecoes, chaves):
    """[(achado, recusado)] das propostas, contando as suprimidas pela recusa."""
    from ..coerencia import grupos_forma_entre_idiomas                 # noqa: PLC0415
    saida = []

    def acha(f, idioma, termo, texto):
        recusado = bool(termo) and _recusado(chaves, f["id"], idioma, termo)
        saida.append(({"fid": f["id"], "ct": f["ct"], "idioma": idioma, "termo": termo,
                       "texto": texto}, recusado))

    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            termos = _todos(f, idioma)
            descritores = {normaliza_termo(x) for x in f["linhas"][idioma][G.R_DESCRITORES.interno]}
            for t in termos:
                inv = excecao_invertida(t, idioma, excecoes)
                if inv and inv not in termos:
                    acha(f, idioma, t,
                         f"exceção de flexão invertida — a exceção declara como base {inv!r}, "
                         f"que é, pela regra, o plural de {t!r}; a proposta de forma base é "
                         f"suprimida: inverter ou retirar a exceção no arquivo de flexões")
            for t, s in numero(termos, idioma, excecoes):
                nota = (" (descritor: a forma é a do instrumento, e a forma base, se adotada, "
                        "é consultada como qualquer termo)"
                        if normaliza_termo(t) in descritores else "")
                acha(f, idioma, t, f"número — flexionado (plural); forma base recomendada "
                                   f"{s!r}: o quadro prioriza a forma sem flexão, e o plural "
                                   f"é derivado por base{nota}; corrigir com `termos padronizar "
                                   f"--gravar`, ou recusar a padronização no registro")
            for formas_, p in hifen(termos):
                for t in formas_:
                    if t != p:
                        acha(f, idioma, t, f"hífen — {', '.join(repr(x) for x in formas_)} só "
                                           f"diferem por hífen ou espaço; forma proposta {p!r}: "
                                           f"editar o quadro (decisão do ReT) ou recusar a "
                                           f"padronização no registro")
            for t, p in caixa(termos):
                acha(f, idioma, t, f"caixa — forma em caixa baixa recomendada {p!r}: o quadro "
                                   f"prioriza o registro em caixa baixa (conferir se é nome "
                                   f"próprio); corrigir com `termos padronizar --gravar`, ou "
                                   f"recusar a padronização no registro")
    cts = {f["ct"]: f for f in d["tabelas"]}
    for f, forma, ocorrencias in grupos_forma_entre_idiomas(d):
        recusado = any(_recusado(chaves, f["id"], i, termo) for i, _, termo in ocorrencias)
        detalhe = "; ".join(ocorrencias_texto(i, c, termo) for i, c, termo in ocorrencias)
        saida.append(({"fid": f["id"], "ct": f["ct"], "idioma": None, "termo": None,
                       "texto": f"forma entre idiomas — {f['ct']}: a forma {forma!r} aparece "
                                f"em linhas diferentes entre idiomas — {detalhe}; editar o "
                                f"quadro (decisão do ReT) ou recusar a padronização no "
                                f"registro"}, recusado))
    return saida


def ocorrencias_texto(idioma, linha, termo):
    from .decisao import ROTULO                                     # noqa: PLC0415
    return f"{idioma} {ROTULO[linha]!r} {termo!r}"


def achados(d, excecoes, tabelas=None):
    """[{fid, ct, idioma, termo, texto}] das propostas de padronização sem recusa, por CT,
    termo e idioma, e das formas iguais entre idiomas em linhas diferentes (com `idioma` e
    `termo` None, no nível do CT). A proposta de termo com `recusa_padronizacao` (`tabelas`)
    sai da listagem. Não reprova nem grava."""
    return [x for x, recusado in _achados(d, excecoes, recusas(tabelas)) if not recusado]


def achados_e_recusadas(d, excecoes, tabelas=None):
    """(propostas sem recusa, quantas propostas a recusa suprimiu)."""
    itens = _achados(d, excecoes, recusas(tabelas))
    return [x for x, recusado in itens if not recusado], sum(1 for _, r in itens if r)


def propostas(d, excecoes, tabelas=None):
    """[texto] das propostas de padronização (`achados`), cada uma com o CT, o idioma e o
    termo. Não reprova nem grava."""
    return [x["texto"] if x["termo"] is None
            else f"{x['ct']} {x['idioma']}: {x['termo']!r}: {x['texto']}"
            for x in achados(d, excecoes, tabelas)]


# ------------------------------------------------------- aplicação ao quadro
@dataclass
class Plano:
    """As linhas do quadro depois das edições, as trocas e retiradas aplicáveis, e as que
    ficam a decidir à mão (textos). `por_termo`: (faceta, idioma, termo, texto) de cada ação
    para a listagem."""
    linhas: dict
    aplicaveis: list = field(default_factory=list)
    a_decidir: list = field(default_factory=list)
    por_termo: list = field(default_factory=list)

    @property
    def muda(self):
        return bool(self.aplicaveis)


def _retiradas(d, f):
    from .quadro import _retiradas as retiradas                       # noqa: PLC0415
    return retiradas(f, d["idiomas"])


def plano(d, tabelas=None, excecoes=None):
    """O plano das edições de `termos padronizar`: retira a repetição e a duplicata pela
    precedência publicada e troca o termo pela forma base e pela caixa baixa. Fica a decidir à
    mão a troca de termo com `recusa_padronizacao`, a cuja forma já consta do mesmo CT e
    idioma e a que constaria de outra faceta. Hífen e forma entre idiomas não se aplicam."""
    from .decisao import ROTULO                                     # noqa: PLC0415
    from .quadro import duplicata as ja_no_ct                       # noqa: PLC0415
    excecoes = excecoes or {}
    chaves = recusas(tabelas)
    linhas = {f["id"]: copy.deepcopy(f["linhas"]) for f in d["tabelas"]}
    p = Plano(linhas)

    # 0. repetição e duplicata: retira as ocorrências que não sobrevivem à precedência.
    for f in d["tabelas"]:
        for sobrevive, (idioma, c, termo) in _retiradas(d, f):
            si, sc, st = sobrevive
            texto = (f"retirar {termo!r} ({idioma} {ROTULO[c]!r}): repetição ou duplicata de "
                     f"{st!r} ({si} {ROTULO[sc]!r}) no {f['ct']}; a forma fica uma única vez")
            if termo in linhas[f["id"]][idioma][c]:
                linhas[f["id"]][idioma][c].remove(termo)
            p.aplicaveis.append(texto)
            p.por_termo.append((f["id"], idioma, termo, texto))

    # 1. forma base e caixa baixa, sobre o quadro sem as duplicatas.
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            for c in G.LINHAS_CT:
                celula = linhas[f["id"]][idioma][c.interno]
                for pos, termo in enumerate(list(celula)):
                    if _recusado(chaves, f["id"], idioma, termo):
                        continue
                    base = singular(termo, idioma, excecoes)
                    alvo = caixa_baixa(base or termo)
                    if normaliza_termo(alvo) == normaliza_termo(termo) and alvo == termo:
                        continue
                    if normaliza_termo(alvo) == normaliza_termo(termo):
                        # Só a caixa muda: a forma normalizada é a mesma.
                        celula[pos] = alvo
                        texto = f"trocar {termo!r} por {alvo!r} no {f['ct']} {idioma}"
                        p.aplicaveis.append(texto)
                        p.por_termo.append((f["id"], idioma, termo, texto))
                        continue
                    if _presente(linhas, f["id"], idioma, alvo) or ja_no_ct(
                            d, f["id"], idioma, alvo):
                        texto = (f"trocar {termo!r} por {alvo!r} no {f['ct']} {idioma}: "
                                 f"{alvo!r} já consta do mesmo CT e idioma; decidir à mão")
                        p.a_decidir.append(texto)
                        p.por_termo.append((f["id"], idioma, termo, texto))
                        continue
                    if _em_outro_ct(d, f["id"], idioma, alvo):
                        texto = (f"trocar {termo!r} por {alvo!r} no {f['ct']} {idioma}: "
                                 f"{alvo!r} já consta do quadro de outra faceta; decidir à mão")
                        p.a_decidir.append(texto)
                        p.por_termo.append((f["id"], idioma, termo, texto))
                        continue
                    celula[pos] = alvo
                    texto = f"trocar {termo!r} por {alvo!r} no {f['ct']} {idioma}"
                    p.aplicaveis.append(texto)
                    p.por_termo.append((f["id"], idioma, termo, texto))
    return p
