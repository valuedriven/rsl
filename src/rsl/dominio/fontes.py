"""Fontes de informação: a forma e a leitura do arquivo `[protocolo] fontes` — bases de
dados, acervos e conjunto-semente, com a ordem de execução."""

import re

from ..markdown import normaliza
from . import comum as C
from . import esquema as DE
from .esquema import (DOC, PROSA, CampoFonte, Identificador, FrasePadrao, Secao, TabelaFonte,
                      TrechoRegra)

P = "protocolo"

S_FONTES = Secao("fontes", P, "Fontes de informação", 3)
# Títulos que o procedimento gerado e o protocolo legível citam como texto, e não como forma.
TITULO_ACERVOS = "Acervos especiais"
TITULO_SEMENTES = "Conjunto-semente"
S_BASES = Secao("bases", P, "Bases de dados", 4, pai=S_FONTES)
I_BD = Identificador("bd", P, S_BASES, "BD")
F_ORDEM = FrasePadrao(
    "ordem_execucao", P, S_BASES, "Ordem de execução: <base>, <base> e <base>, nesta "
    "sequência.", r"Ordem de execução:\s*(.+?),?\s*nesta sequência\.?\s*",
    descricao="cada nome identifica uma só base pelo início do nome; ausente ou incompleta "
              "reprova")
MARCA_ORDEM = "Ordem de execução"
# O que fecha a frase da ordem, que o arquivo `fontes` guarda sem o rótulo nem o fecho.
SUFIXO_ORDEM = ", nesta sequência."
S_ACERVOS = Secao("acervos", P, TITULO_ACERVOS, 4, pai=S_FONTES)
S_SEMENTES = Secao("sementes", P, TITULO_SEMENTES, 4, pai=S_FONTES)
# A regra de ajuste remete à tabela de parâmetros; o valor não se repete nela.
TRECHO_REGRA = TrechoRegra(
    "regra_ajuste", P, S_SEMENTES, "Regra de ajuste do conjunto-semente",
    r"^-\s*(?:\*\*)?Regra de ajuste", parametro="limiar_recuperacao_sementes",
    descricao="a regra remete à tabela de parâmetros; percentual nela reprova")
TITULO_ACERVOS_PESSOAIS = "Acervos pessoais"

# ---- [protocolo] fontes
T_F_RAIZ = TabelaFonte("fontes.raiz", DOC["fontes"], "",
                       descricao="campos do nível do arquivo")
CampoFonte(T_F_RAIZ, "ordem_execucao", "texto",
           descricao=f"{PROSA}; a ordem em que as bases se executam")
CampoFonte(T_F_RAIZ, "via_de_acesso", "texto", descricao=PROSA)
CampoFonte(T_F_RAIZ, "acervos_especiais", "texto", descricao=PROSA)
CampoFonte(T_F_RAIZ, "acervos_pessoais", "texto", DE.OPCIONAL, descricao=PROSA)
CampoFonte(T_F_RAIZ, "conjunto_semente", "texto",
           descricao=f"{PROSA}; as regras da taxa de recuperação; o trecho que aplica o "
                     f"limiar cita o parâmetro `limiar_recuperacao_sementes` pelo nome")
T_F_BASES = TabelaFonte("fontes.bases", DOC["fontes"], "bases", multipla=True,
                        exibicao="Bases de dados",
                        descricao="identificador fora de BDn ou da sequência, sigla vazia ou "
                                  "repetida reprovam")
CampoFonte(T_F_BASES, "id", "texto", descricao=I_BD.forma())
CampoFonte(T_F_BASES, "sigla", "texto")
CampoFonte(T_F_BASES, "nome", "texto")
CampoFonte(T_F_BASES, "justificativa", "texto", descricao=PROSA)


# ------------------------------------------------------------------------ leitura
def fontes(ctx, dado):
    """Bases de dados, acervos e conjunto-semente, com a ordem de execução lida da prosa.
    Cada nome da ordem identifica uma só base pelo início do nome."""
    c, T = "fontes", T_F_BASES
    bases = []
    for item in dado["bases"]:
        ident = item["id"]
        valores = {k: item[k].strip() for k in ("id", "sigla", "nome", "justificativa")}
        vazios = [k for k, v in valores.items() if not v]
        if vazios:
            DE._recusa(c, T, f"linha {ident or '?'}: campo vazio {vazios}")
        m = I_BD.casa(ident)
        if not m:
            DE._recusa(c, I_BD, f"{ident!r} fora da forma {I_BD.prefixo}n")
        sigla = valores["sigla"]
        if not re.fullmatch(r"[\w-]+", sigla):
            DE._recusa(c, T, f"linha {ident}: sigla {sigla!r} não serve de chave (letras, "
                    f"dígitos, `_` ou `-`)")
        if any(b["sigla"] == sigla for b in bases):
            DE._recusa(c, T, f"sigla repetida {sigla!r}")
        bases.append({"id": ident, "sigla": sigla, "nome": valores["nome"],
                      "procedimento": ctx.config.procedimento(sigla),
                      "fonte": ctx.config.fonte(sigla)})
    C.numeracao([b["id"] for b in bases], I_BD, "bases", DOC[c])
    # A ordem é prosa, com os nomes das bases; a lista é lida dela como sempre foi, pela frase
    # que a gramática declara.
    m = F_ORDEM.padrao.search(f"{MARCA_ORDEM}: {dado['ordem_execucao'].strip()}"
                              f"{SUFIXO_ORDEM}")
    if not m:
        DE._recusa(c, F_ORDEM, "ordem de execução sem lista legível")
    ordem = []
    for nome in [x.strip() for x in re.split(r",| e ", m.group(1)) if x.strip()]:
        cand = [b for b in bases if normaliza(b["nome"]).startswith(normaliza(nome))]
        if len(cand) != 1:
            DE._recusa(c, F_ORDEM, f"base {nome!r} da ordem de execução não identificada")
        ordem.append(cand[0]["nome"])
    if sorted(ordem) != sorted(b["nome"] for b in bases):
        DE._recusa(c, F_ORDEM, f"ordem de execução incompleta: {ordem}")
    return {"bases": bases, "ordem_execucao": ordem,
            "via_de_acesso": dado["via_de_acesso"].strip(),
            "acervos_especiais": dado["acervos_especiais"].strip()}
