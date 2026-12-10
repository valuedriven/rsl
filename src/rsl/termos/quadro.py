"""Edição do quadro terminológico pelo `--gravar` de `termos validar` e de `termos buscar`.

As ações vêm do registro da validação (`[execucao] consultas`), na ordem:

0. **retirar** a ocorrência duplicada da mesma forma no QT: sobrevive a da linha
   "Descritores correspondentes", senão a de "Termos sinônimos ou relacionados", senão a de
   "Termo livre"; dentro da linha, o idioma nativo antes dos demais; persistindo empate, a
   primeira ocorrência. A célula esvaziada segue a completude de idiomas;
1. **substituir** o termo pelo `termo_adotado`, quando a forma difere pela normaliza_termoção. O
   termo adotado ocupa o lugar do termo na mesma célula, e a tabela do registro é
   **transferida** para ele: mantém consulta, recomendação e aceite, com `termo_adotado`
   esvaziado, e o termo não volta a ser consultado;
2. **mover** o termo para a linha esperada pela recomendação e pelo aceite
   (`decisao.linha_da_tabela`), já sobre o quadro com as substituições. O termo sai da célula
   em que está e vai para o fim da célula da linha esperada, no mesmo idioma.

O termo adotado é escrito em caixa baixa (`padronizacao.caixa_baixa`). A substituição cujo
termo adotado é só a forma flexionada (plural) do termo do quadro é dispensada: o quadro
prioriza a forma sem flexão, e o plural é derivado por base. A dispensa é relatada.

Não se propõe a substituição cujo termo adotado já consta do mesmo QT e idioma: o termo é
outra forma (por exemplo, a entrada não preferida) de um termo que o quadro já tem, e trocá-lo
duplicaria o termo. Ele fica como está, e o movimento para a linha esperada (passo 2) é o que
vale; o sinônimo convive com o descritor dele.

Não se aplica, e fica para o pesquisador decidir à mão:

- a substituição cujo termo adotado já consta do quadro no mesmo idioma, em outro QT: a
  troca violaria a atribuição única;
- o termo em "Descritores correspondentes" com `aceite_ReT = false`: não há linha esperada, e
  a linha é decisão do ReT.

Este módulo só planeja e escreve o texto; quem grava, relê e regenera as STRs é
`validacao.py`. A garantia de que o texto escrito diz o que o plano diz é a releitura do
protocolo gravado, comparada com o quadro planejado.
"""

import copy
from dataclasses import dataclass, field

from .. import arquivos as A
from ..dominio.controle_terminologico import (LINHAS, R_DESCRITORES, R_LIVRE,
                                              R_RELACIONADOS, lingua_nativa)
from ..markdown import normaliza_termo
from . import registro as R
from .decisao import ROTULO, linha_da_tabela

PRIORIDADE_LINHA = {R_DESCRITORES.interno: 0,
                    R_RELACIONADOS.interno: 1,
                    R_LIVRE.interno: 2}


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
    incluidas: list = field(default_factory=list)      # candidatos das células pendentes

    @property
    def muda(self):
        return bool(self.aplicaveis or self.incluidas)


def _onde(f, idioma):
    return f"no {f['ct']} {idioma}"


def ja_no_mesmo_ct(ja, f):
    """O termo adotado já consta do QT `f` (`ja` = (faceta, linha)). Nomeada para que o
    autoteste a troque e prove que o caso falharia sem a regra."""
    return ja[0] == f["id"]


def duplicata(d, fid, idioma, termo):
    """A forma `termo`, no `idioma`, já consta de outra célula do QT `fid`: regra de
    `coerencia.mesma_forma` (normaliza_termoção dentro do idioma, acento preservado entre idiomas).
    Nomeada para que o autoteste a troque e prove que o caso falharia sem ela."""
    from ..coerencia import mesma_forma                            # noqa: PLC0415
    f = next((x for x in d["tabelas"] if x["id"] == fid), None)
    if f is None:
        return False
    return any(mesma_forma(termo, idioma, x, i)
               for i in d["idiomas"] for c in LINHAS for x in f["linhas"][i][c])


def _retiradas(f, idiomas):
    """[(sobrevivente, retirada)] das duplicatas do QT `f`, cada ocorrência como
    (idioma, linha, termo). O agrupamento é `coerencia.grupos_duplicata` (par a par): o
    sobrevivente é o da precedência `PRIORIDADE_LINHA`, e, dentro da linha, o idioma nativo
    antes dos demais; no empate, a primeira ocorrência. Uma ocorrência intermediária não une
    duas formas distintas que só ela liga."""
    from ..coerencia import grupos_duplicata                    # noqa: PLC0415
    nativa = lingua_nativa(idiomas)
    ocorrencias = [(i, c, termo) for i in idiomas for c in LINHAS
                   for termo in f["linhas"][i][c]]
    return [(sobrevive, retirada)
            for sobrevive, retiradas in grupos_duplicata(ocorrencias, PRIORIDADE_LINHA, nativa)
            for retirada in retiradas]


def planeja(d, tabelas, excecoes=None, incluir=()):
    """O plano das ações sobre o quadro de `d`, a partir das tabelas do registro.
    `excecoes`: as exceções de flexão (`dominio.termos.le_excecoes`), para reconhecer o termo
    adotado que é só o plural do termo do quadro; None usa só as regras. `incluir`:
    (faceta, idioma, linha, termo) dos candidatos que o `--gravar` de `termos validar`
    inclui nas células pendentes (a inclusão é a única alteração que não vem do registro)."""
    from .padronizacao import caixa_baixa, singular                 # noqa: PLC0415
    linhas = {f["id"]: copy.deepcopy(f["linhas"]) for f in d["tabelas"]}
    incluidas = []
    for fid, idioma, c, termo in incluir:
        celula = linhas[fid][idioma][c]
        if termo not in celula:
            celula.append(termo)
            incluidas.append((fid, idioma, c, termo))
    por = R.por_chave(tabelas)
    ct_de = {f["id"]: f for f in d["tabelas"]}
    plano = Plano(linhas, incluidas=incluidas)

    # 0. duplicatas: retira as ocorrências que não sobrevivem à precedência.
    for f in d["tabelas"]:
        for sobrevive, (idioma, c, termo) in _retiradas(f, d["idiomas"]):
            if termo in linhas[f["id"]][idioma][c]:
                linhas[f["id"]][idioma][c].remove(termo)
            si, sc, st = sobrevive
            texto = (f"retirar {termo!r} ({idioma} {ROTULO[c]!r}): duplicata de {st!r} "
                     f"({si} {ROTULO[sc]!r}) no {f['ct']}; a forma fica uma única vez")
            plano.aplicaveis.append(texto)
            plano.por_termo.append((f["id"], termo, idioma, texto))

    def presentes(idioma):
        return {normaliza_termo(x): (fid, c) for fid, ls in linhas.items()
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
                    if not aj or normaliza_termo(aj) == normaliza_termo(termo):
                        continue
                    acao = f"substituir {termo!r} por {aj!r} {_onde(f, idioma)}"
                    if normaliza_termo(singular(aj, idioma, excecoes or {}) or "") == normaliza_termo(termo):
                        texto = (f"{acao}: dispensada — {aj!r} é o plural de {termo!r}; o "
                                 f"quadro fica na forma sem flexão, e o plural é derivado por "
                                 f"base")
                        plano.dispensadas.append(texto)
                        plano.por_termo.append((f["id"], idioma, termo, texto))
                        continue
                    ja = presentes(idioma).get(normaliza_termo(aj))
                    if ja is not None and ja_no_mesmo_ct(ja, f):
                        continue        # já no mesmo QT: trocar duplicaria o termo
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
                    transferidas[R.chave_de(t)] = {**t, "termo_informado": aj,
                                                   "termo_adotado": ""}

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
                    elif (c == R_DESCRITORES.interno and e is None
                          and R.aceite(t) is False):
                        texto = (f"{termo!r} em {ROTULO[c]!r} {_onde(f, idioma)} com "
                                 f"`aceite_ReT = false`: escolher a linha (decisão do ReT)")
                        plano.a_decidir.append(texto)
                        plano.por_termo.append((f["id"], idioma, termo, texto))
    return plano


def toml_com(texto, d, linhas):
    """O texto de `[protocolo] controle_terminologico` com as listas do quadro que mudaram
    reescritas. Só o valor de cada lista alterada muda; o resto fica igual byte a byte. O
    resultado é relido e tem de ser o dado lido com só essas listas trocadas: senão ValueError,
    e nada se grava. O marcador de lista sem equivalente é do que não mudou: a lista que
    passou a ter termo deixa de ser marcada."""
    dado = A.le_toml(texto)
    esperado = copy.deepcopy(dado)
    onde = {q["faceta"]: i for i, q in enumerate(dado["quadros"])}
    for f in d["tabelas"]:
        i = onde[f["id"]]
        for c in LINHAS:
            for idioma in d["idiomas"]:
                nova = linhas[f["id"]][idioma][c]
                if nova == f["linhas"][idioma][c]:
                    continue
                esperado["quadros"][i][c][idioma] = list(nova)
                texto = A.troca(texto, ("quadros", i, c, idioma), A.valor(list(nova)))
    if not A.confere(texto, esperado):
        raise ValueError("o quadro regravado não se relê como o planejado")
    return texto
