"""Edição do quadro terminológico pelo `--gravar` de `termos validar` e de `termos buscar`.

As ações vêm do registro da validação (`[dados] validacao`), na ordem:

1. **substituir** o termo pelo `termo_adotado`, quando a forma difere pela normalização. O
   termo adotado ocupa o lugar do termo na mesma célula, e a tabela do registro é
   **transferida** para ele: mantém consulta, recomendação e parecer, com `termo_adotado`
   esvaziado, e o termo não volta a ser consultado;
2. **mover** o termo para a linha esperada pela recomendação e pelo parecer
   (`decisao.linha_da_tabela`), já sobre o quadro com as substituições. O termo sai da célula
   em que está e vai para o fim da célula da linha esperada, no mesmo idioma.

O termo adotado é escrito em caixa baixa (`padronizacao.caixa_baixa`). A substituição cujo
termo adotado é só a forma flexionada (plural) do termo do quadro é dispensada: o quadro
prioriza a forma sem flexão, e o plural é derivado por base. A dispensa é relatada.

Não se propõe a substituição cujo termo adotado já consta do mesmo CT e idioma: o termo é
outra forma (por exemplo, a entrada não preferida) de um termo que o quadro já tem, e trocá-lo
duplicaria o termo. Ele fica como está, e o movimento para a linha esperada (passo 2) é o que
vale; o sinônimo convive com o descritor dele.

Não se aplica, e fica para o pesquisador decidir à mão:

- a substituição cujo termo adotado já consta do quadro no mesmo idioma, em outro CT: a
  troca violaria a atribuição única;
- o termo em "Descritores correspondentes" com parecer `não`: não há linha esperada, e a
  linha é decisão do ReT.

Este módulo só planeja e escreve o texto; quem grava, relê e regenera as STRs é
`validacao.py`. A garantia de que o texto escrito diz o que o plano diz é a releitura do
protocolo gravado, comparada com o quadro planejado.
"""

import copy
from dataclasses import dataclass, field

from .. import gramatica as G
from ..leitura import LINHAS
from ..markdown import celulas, monta_linha, normaliza
from . import registro as R
from .decisao import ROTULO, linha_da_tabela


@dataclass
class Plano:
    """As linhas do quadro depois das ações ({faceta: {idioma: {linha: [termos]}}}), as
    ações aplicáveis e as não aplicáveis (textos), as dispensadas, e as tabelas do registro
    com as transferências feitas. `por_termo`: (faceta, idioma, termo, texto) de cada ação,
    aplicável, a decidir ou dispensada, para a listagem por termo."""
    linhas: dict
    aplicaveis: list = field(default_factory=list)
    a_decidir: list = field(default_factory=list)
    tabelas: list = field(default_factory=list)
    dispensadas: list = field(default_factory=list)
    por_termo: list = field(default_factory=list)

    @property
    def muda(self):
        return bool(self.aplicaveis)


def _onde(f, idioma):
    return f"no {f['ct']} {idioma}"


def ja_no_mesmo_ct(ja, f):
    """O termo adotado já consta do CT `f` (`ja` = (faceta, linha)). Nomeada para que o
    autoteste a troque e prove que o caso falharia sem a regra."""
    return ja[0] == f["id"]


def planeja(d, tabelas, excecoes=None):
    """O plano das ações sobre o quadro de `d`, a partir das tabelas do registro.
    `excecoes`: as exceções de flexão (`flexao.le_excecoes`), para reconhecer o termo
    adotado que é só o plural do termo do quadro; None usa só as regras."""
    from .padronizacao import caixa_baixa, singular                 # noqa: PLC0415
    linhas = {f["id"]: copy.deepcopy(f["linhas"]) for f in d["tabelas"]}
    por = R.por_chave(tabelas)
    ct_de = {f["id"]: f for f in d["tabelas"]}
    plano = Plano(linhas)

    def presentes(idioma):
        return {normaliza(x): (fid, c) for fid, ls in linhas.items()
                for c in LINHAS for x in ls[idioma][c]}

    # 1. substituições, com a transferência da tabela.
    transferidas = {}
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            for c in LINHAS:
                celula = linhas[f["id"]][idioma][c]
                for pos, termo in enumerate(list(celula)):
                    t = por.get(R.chave(f["id"], idioma, termo))
                    aj = caixa_baixa(((t or {}).get("termo_adotado") or "").strip())
                    if not aj or normaliza(aj) == normaliza(termo):
                        continue
                    acao = f"substituir {termo!r} por {aj!r} {_onde(f, idioma)}"
                    if normaliza(singular(aj, idioma, excecoes or {}) or "") == normaliza(termo):
                        texto = (f"{acao}: dispensada — {aj!r} é o plural de {termo!r}; o "
                                 f"quadro fica na forma sem flexão, e o plural é derivado por "
                                 f"base")
                        plano.dispensadas.append(texto)
                        plano.por_termo.append((f["id"], idioma, termo, texto))
                        continue
                    ja = presentes(idioma).get(normaliza(aj))
                    if ja is not None and ja_no_mesmo_ct(ja, f):
                        continue        # já no mesmo CT: trocar duplicaria o termo
                    if ja is not None:
                        outro = ct_de[ja[0]]
                        texto = (f"{acao}: {aj!r} já consta do {outro['ct']} {idioma} "
                                 f"({ROTULO[ja[1]]!r}); decidir à mão")
                        plano.a_decidir.append(texto)
                        plano.por_termo.append((f["id"], idioma, termo, texto))
                        continue
                    celula[pos] = aj
                    plano.aplicaveis.append(acao)
                    plano.por_termo.append((f["id"], idioma, termo, acao))
                    transferidas[R.chave_de(t)] = {**t, "termo": aj, "termo_adotado": ""}

    plano.tabelas = [transferidas.get(R.chave_de(t), t) for t in tabelas]
    por = R.por_chave(plano.tabelas)

    # 2. movimentos para a linha esperada, sobre o quadro já com as substituições.
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            ls = linhas[f["id"]][idioma]
            for c in LINHAS:
                for termo in list(ls[c]):
                    t = por.get(R.chave(f["id"], idioma, termo), {})
                    e = linha_da_tabela(t)
                    if e is not None and e != c:
                        ls[c].remove(termo)
                        ls[e].append(termo)
                        texto = (f"mover {termo!r} de {ROTULO[c]!r} para {ROTULO[e]!r} "
                                 f"{_onde(f, idioma)}")
                        plano.aplicaveis.append(texto)
                        plano.por_termo.append((f["id"], idioma, termo, texto))
                    elif (c == G.R_DESCRITORES.interno and e is None
                          and R.parecer(t) == R.PARECER_NAO):
                        texto = (f"{termo!r} em {ROTULO[c]!r} {_onde(f, idioma)} com parecer "
                                 f"`não`: escolher a linha (decisão do ReT)")
                        plano.a_decidir.append(texto)
                        plano.por_termo.append((f["id"], idioma, termo, texto))
    return plano


def _celula(termos):
    """Texto da célula: os termos separados por vírgula. Termo com `|` ou vírgula não se
    escreve sem mudar a leitura: recusa."""
    for x in termos:
        if "|" in x or "," in x:
            raise ValueError(f"termo {x!r} contém `|` ou vírgula e não se grava na célula")
    return ", ".join(termos)


def texto_com(texto, d, linhas):
    """O texto do protocolo com as células do quadro que mudaram reescritas. Só as linhas de
    tabela com célula alterada mudam; o restante fica igual."""
    texto_linhas = texto.split("\n")
    for f in d["tabelas"]:
        local = d["locais"]["quadro"][f["id"]]
        cab = celulas(texto_linhas[local["cabecalho"]])
        for c in LINHAS:
            idx = local[c]
            cels = celulas(texto_linhas[idx])
            mudou = False
            for idioma in d["idiomas"]:
                if linhas[f["id"]][idioma][c] == f["linhas"][idioma][c]:
                    continue
                cels[cab.index(idioma)] = _celula(linhas[f["id"]][idioma][c])
                mudou = True
            if mudou:
                texto_linhas[idx] = monta_linha(cels)
    return "\n".join(texto_linhas)
