"""O derivado de cada base: a estrutura que as conferências e a busca leem.

O derivado vem da fonte do procedimento de busca (`pasta.py`) e da composição dos blocos
(`composicao.py`), e nunca do markdown gerado, que se confere só por igualdade. O campo e
o filtro de cada bloco vêm de `[composicao]` e de `[[criterios]]`: nada aqui reconhece campo
nem filtro pelo texto.
"""

from ..dominio.criterios import I_CE
from ..dominio.expressoes import PAPEL_CONTROLE, PAPEL_EXECUTADA
from ..dominio.fontes import T_F_BASES
from . import esquema as A
from ..erros import ProtocoloInvalido
from ..memo import digest
from .composicao import Composicao
from .pasta import le_fonte


MODOS_EXECUCAO = A.FORMAS_EXECUCAO
MODO_CURADA = "curada"

# Tudo o que a composição de uma base lê do protocolo. O texto editorial do documento
# (prosa, títulos) fica de fora: mudá-lo não muda o derivado e não deve invalidar o cache.
_CHAVES_DERIVACAO = ("bases", "facetas", "strings", "tabelas", "expressoes", PAPEL_EXECUTADA,
                     PAPEL_CONTROLE, "papeis", "idiomas", "criterios", "ancoras", "sementes",
                     "escada", "excluidos")



def base_de(d, sigla):
    """A base de sigla `sigla`, da tabela de bases lida em `d`."""
    achada = next((b for b in d["bases"] if b["sigla"] == sigla), None)
    if achada is None:
        raise ProtocoloInvalido(T_F_BASES, f"base {sigla!r} não consta da tabela "
                                           f"({[b['sigla'] for b in d['bases']]})")
    return achada


def forma_execucao(ctx, d, sigla):
    """A forma de execução declarada na fonte (`[execucao] forma`)."""
    return le_fonte(ctx, d, sigla)["dado"]["execucao"]["forma"]


def _chave_derivacao(ctx, d, sigla, flexao):
    """Digest de tudo o que `base_derivada` lê para a base: facetas, strings, expressões,
    tabelas do QT e demais campos do protocolo, a fonte bruta da base, o que a leitura da
    fonte consulta na configuração (a pasta e a dimensão do recorte) e as exceções de
    flexão. Mudar um termo da faceta, a fonte, esses valores ou a exceção muda a chave; o
    resto da configuração (caminhos de dados) fica de fora e não invalida o cache."""
    pasta = ctx.config.fonte(sigla)
    return digest({
        "sigla": sigla,
        "flexao": bool(flexao),
        "pasta": str(pasta),
        "dimensao_recorte": ctx.config.valor("conferencia.dimensao_recorte"),
        "protocolo": {k: d[k] for k in _CHAVES_DERIVACAO if k in d},
        "fonte": ctx.fonte_bruta(sigla, pasta),
        "termos": ctx.texto_termos,
    })


def base_derivada(ctx, d, sigla, flexao=True, memo=None):
    """O derivado de uma base: facetas, critérios, expressões, execução e declaração.

    Com a composição padrão, o resultado fica no memo do contexto pela chave de conteúdo;
    a chave viaja no próprio derivado (`_memo_chave`) para que a cobertura possa reusar o
    mesmo cálculo. Compositor entregue no contexto (`com_composicao`) não entra no cache: o
    resultado não é o da fonte.
    """
    memo = memo if memo is not None else getattr(ctx, "memo", None)
    classe = getattr(ctx, "composicao", None) or Composicao
    if classe is not Composicao or memo is None:
        return _constroi_base(ctx, d, sigla, flexao, classe)
    chave = _chave_derivacao(ctx, d, sigla, flexao)
    base = memo.pega("base_derivada", chave,
                     lambda: _constroi_base(ctx, d, sigla, flexao, classe))
    base["_memo_chave"] = chave
    base["_memo"] = memo
    return base


def _constroi_base(ctx, d, sigla, flexao, classe):
    b = base_de(d, sigla)
    fonte = le_fonte(ctx, d, sigla)
    comp = classe(ctx, d, fonte, flexao=flexao)
    dado = fonte["dado"]
    facetas = []
    for fid, s in comp.strings.items():
        facetas.append({"id": s["id"], "faceta": fid, "termos": list(s["termos"]),
                        "radical": bool(s.get("radical"))})
    for s in comp.subconjuntos.values():
        facetas.append({"id": s["id"], "faceta": s["faceta"], "termos": list(s["termos"]),
                        "radical": False})
    faceta_de = comp.faceta_de
    expressoes = {}
    for ident, e in comp.expressoes.items():
        fids = sorted({faceta_de[x] for g in d["expressoes"][ident] for x in g})
        expressoes[ident] = {"id": ident, "estatuto": e["estatuto"], "facetas": fids,
                             "consultas": e["consultas"]}
    executada = d[PAPEL_EXECUTADA]
    itens = [{"rotulo": c["rotulo"] or c["id"], "consulta": c["texto"], "id": c["id"]}
             for c in comp.expressoes[executada]["consultas"]]
    cob = dado["cobertura"]
    declaracao = {"idiomas": cob["idiomas"],
                  "derivacoes": cob.get("derivacoes") or [], "plural": fonte["plural"],
                  "teto": fonte["teto"], "exclusoes": dado.get("reducao", []),
                  "adaptador": dado.get("adaptador") or {}}
    criterios = sorted({i for c in dado["criterios"] for i in c["ids"]},
                       key=lambda x: int(x[len(I_CE.prefixo):]))
    return {
        "base": {"id": b["id"], "sigla": sigla, "nome": b["nome"], "procedimento": b["procedimento"],
                 "fonte": fonte["arquivo"], "execucao_declarada": dado["execucao"]["forma"]},
        "facetas": facetas,
        "criterios": criterios,
        "expressoes": expressoes,
        "execucao": {"modo": dado["execucao"]["forma"], "expressao": executada,
                     "itens": itens},
        "declaracao": declaracao,
        "sintaxe": dado["sintaxe"],
        "curadas": dado.get("curadas", []),
        "fonte": fonte,
        "comp": comp,
    }
