"""Quadro terminológico e instrumentos de controle: a forma e a leitura do arquivo
`[protocolo] controle_terminologico`, e o endereço resolvido de cada instrumento."""

import re
import urllib.parse

from ..markdown import normaliza_termo
from . import comum as C
from . import esquema as DE
from .esquema import (DOC, OPCIONAL, CampoFonte, Dominio, Elemento, Identificador,
                      RotuloLinha, Secao, Tabela, TabelaFonte)
from .questoes import I_FCT, T_Q_FACETAS

P = "protocolo"

S_INSTRUMENTOS = Secao("instrumentos", P, "Instrumentos para controle terminológico", 2)
# Marcador do Caminho trocado pelo código do idioma do termo: o endereço resolvido.
MARCADOR_IDIOMA = "{idioma}"
# Marcador do modelo de restrição a um DOI, trocado pelo DOI da semente em `recuperacao
# diagnosticar`. A forma da restrição difere entre as bases: nenhuma entra no código.
MARCADOR_DOI = "{doi}"
D_MODO = Dominio("modo", P, S_INSTRUMENTOS, "Modo",
                 {"Manual": "Manual", "Automático": "Automático"},
                 descricao="Automático: consultado pelo cliente TemaTres no endereço "
                           "resolvido do Caminho, qualquer que seja a sigla; Manual: linha "
                           "pendente de validação manual; fora do domínio reprova")
MODO_MANUAL, MODO_AUTOMATICO = D_MODO.valores

S_CONTROLE = Secao("controle", P, "Controle terminológico", 2)
# Cada tabela do controle terminológico (QT) fica sob um título de nível 4, filho da seção
# "Controle terminológico" (nível 3 no consolidado), que a liga a uma única faceta, com o
# mesmo número: o título traz o id da tabela seguido do id da faceta entre parênteses.
NIVEL_CT = 4
I_CT = Identificador("qt", P, S_CONTROLE, "QT", sequencia=False,
                     descricao="QTn tem o número da faceta FCTn do título; QT repetido "
                               "reprova")
# Primeira célula do cabeçalho de cada QT: a coluna dos rótulos de linha.
CAB_QUADRO = "Termo"
T_QUADRO = Tabela(
    "quadro", P, S_CONTROLE, (CAB_QUADRO, "<idioma>", "…"), modo="por_nome",
    linhas="uma linha por rótulo; termos separados por vírgula; célula vazia admitida",
    descricao="uma tabela por faceta, logo abaixo do seu título QT; a primeira célula do "
              f"cabeçalho é `{CAB_QUADRO}` (sem ênfase nem espaços nas pontas), e outra "
              "primeira célula, inclusive a do cabeçalho antigo `| FCTn | … |`, reprova; as "
              "demais células nomeiam os idiomas, os mesmos em todas as tabelas, em qualquer "
              "ordem; rótulo de linha desconhecido e célula com o separador antigo `\\- ` "
              "reprovam")
# Forma antiga da lista de termos (`\- termo \- termo`): reprova, em vez de virar um termo só.
# As linhas classificam o termo pela natureza dele, e a linha de cada termo resulta da
# recomendação e do aceite do ReT no registro da validação (`termos/decisao.py`).
R_LIVRE = RotuloLinha("livre", P, T_QUADRO, "Termo livre", "livre",
                      descricao="linha ausente ou repetida reprova")
R_DESCRITORES = RotuloLinha("descritores", P, T_QUADRO, "Descritores correspondentes",
                            "descritores", descricao=R_LIVRE.descricao)
R_RELACIONADOS = RotuloLinha("relacionados", P, T_QUADRO,
                             "Termos sinônimos ou relacionados", "relacionados",
                             descricao="linha ausente ou repetida reprova")
# As três linhas do quadro, na ordem da tabela: são as linhas que compõem a STR da faceta.
LINHAS_CT = (R_LIVRE, R_DESCRITORES, R_RELACIONADOS)


class MarcadorCelula(Elemento):
    """Conteúdo inteiro de uma célula que não é termo: lido à parte das listas de termos."""

    tipo = "marcador de célula"

    def __init__(self, nome, documento, tabela, texto, significado, onde,
                 exigencia=OPCIONAL, descricao="", alternativas=()):
        self.tabela = tabela
        self.texto = texto
        self.alternativas = tuple(alternativas)
        self.textos = (texto,) + self.alternativas
        self.significado = significado
        self.onde = onde
        super().__init__(nome, documento, exigencia, descricao, secao=tabela.secao)

    @property
    def rotulo(self):
        return f"marcador '{self.significado}' ({self._lista()}) da {self.tabela.rotulo}"

    def _lista(self):
        return " ou ".join(f"`{x}`" for x in self.textos)

    def forma(self):
        return f"{self._lista()} sozinho na célula   ({self.onde}; não é termo)"


# Decisão do ReT de que a célula de um idioma não tem versão do termo nativo. A língua nativa é
# o primeiro idioma do primeiro quadro. O marcador fica fora das listas de termos: não entra na
# STR, no registro da validação nem na padronização.
SEM_EQUIVALENTE = "—"
# Grafia alternativa do marcador, aceita por decisão do pesquisador (2026-12-01): o hífen,
# mais fácil de digitar. Só vale sozinho na célula; o hífen dentro de termo
# ("ensino-aprendizagem") é termo.
SEM_EQUIVALENTE_ALTERNATIVOS = ("-",)
MARCADORES_SEM_EQUIVALENTE = (SEM_EQUIVALENTE,) + SEM_EQUIVALENTE_ALTERNATIVOS
# Célula só com traços (hífen, traços tipográficos, sinal de menos): o que não é o marcador
# reprova, para que um traço digitado à mão não vire termo nem libere a célula sem querer.
SO_TRACOS = r"[-‐‑‒–—―−]+"
M_SEM_EQUIVALENTE = MarcadorCelula(
    "sem_equivalente", P, T_QUADRO, SEM_EQUIVALENTE, "sem equivalente",
    "admitido em célula de idioma que não é o nativo, em qualquer das três linhas",
    descricao="marcador ao lado de termo, marcador na coluna da língua nativa e célula só "
              "com outro traço", alternativas=SEM_EQUIVALENTE_ALTERNATIVOS)

# ---- [protocolo] controle_terminologico
T_CT_RAIZ = TabelaFonte("controle_terminologico.raiz", DOC["controle_terminologico"], "",
                        descricao="campos do nível do arquivo")
F_CT_EXCLUIDOS = CampoFonte(
    T_CT_RAIZ, "excluidos", "tabela de listas", exigencia=OPCIONAL,
    descricao="seção `[excluidos]`: `{ idioma = [termos] }`, com uma lista opcional por "
              "idioma do quadro; termo em caixa baixa, sem repetição no idioma e que não "
              "consta de faceta no mesmo idioma; idioma fora do quadro e chave desconhecida "
              "reprovam")
T_CT_QUADROS = TabelaFonte(
    "controle_terminologico.quadros", DOC["controle_terminologico"], "quadros",
    multipla=True, exibicao="Controle terminológico",
    descricao="um por faceta da tabela de facetas; quadro ausente, repetido ou de faceta "
              "inexistente, linha ausente, idioma divergente entre facetas e campo de "
              "decisão sobre termo (pertence a `[protocolo] termos`) reprovam")
CampoFonte(T_CT_QUADROS, "faceta", "texto", descricao="FCTn da tabela de facetas")
for _linha in LINHAS_CT:
    CampoFonte(T_CT_QUADROS, _linha.interno, "tabela de listas",
               descricao=f"{_linha.rotulo}: {{ idioma = [termos] }}; o mesmo conjunto de "
                         f"idiomas em todas as facetas; `{SEM_EQUIVALENTE}` é o único "
                         f"elemento da lista sem equivalente")
# A decisão do pesquisador sobre o termo não fica no quadro: fica em `[protocolo] termos`.
for _campo_retirado in ("aceite", "aceite_ReT", "recusa_padronizacao", "termo_adotado",
                        "equivale", "nota_escopo", "contagem", "formas", "origem"):
    T_CT_QUADROS.de_outro_lugar[_campo_retirado] = (
        "a decisão sobre o termo fica em `[protocolo] termos`, e não no quadro")
T_CT_INSTRUMENTOS = TabelaFonte(
    "controle_terminologico.instrumentos", DOC["controle_terminologico"], "instrumentos",
    multipla=True, exibicao="Instrumentos para controle terminológico",
    descricao="campo vazio, sigla repetida, caminho que não é URL http(s), marcador entre "
              f"chaves diferente de {MARCADOR_IDIOMA}, idioma fora do quadro, faceta "
              "inexistente e faceta sem instrumento reprovam")
CampoFonte(T_CT_INSTRUMENTOS, "sigla", "texto")
CampoFonte(T_CT_INSTRUMENTOS, "instrumento", "texto")
CampoFonte(T_CT_INSTRUMENTOS, "modo", "texto", dominio=D_MODO.valores)
CampoFonte(T_CT_INSTRUMENTOS, "caminho", "texto",
           descricao=f"endereço do serviço; admite o marcador {MARCADOR_IDIOMA}")
CampoFonte(T_CT_INSTRUMENTOS, "idiomas", "lista de textos")
CampoFonte(T_CT_INSTRUMENTOS, "facetas", "lista de textos")

LINHAS = tuple(r.interno for r in LINHAS_CT)


# ------------------------------------------------------------------------ leitura
def lingua_nativa(idiomas):
    """A língua nativa: o primeiro idioma do primeiro quadro, que fixa a ordem do projeto.
    Vale pelo nome, e não pela posição da coluna em cada QT."""
    return idiomas[0]


def endereco(instrumento, idioma):
    """Endereço resolvido do instrumento no idioma: o `Caminho` com `{idioma}` trocado."""
    return instrumento["caminho"].replace(MARCADOR_IDIOMA, idioma)


def instrumentos_do_termo(d, fid, idioma):
    """Instrumentos em que se valida um termo da faceta `fid` no `idioma`, cada um com o
    endereço resolvido para esse idioma (`endereco`). O termo excluído não se consulta em
    instrumento nenhum: aqui, ponto único do planejamento, e não em cada chamador."""
    from .termos import FACETA_EXCLUIDOS                           # noqa: PLC0415
    if fid == FACETA_EXCLUIDOS:
        return []
    return [{**i, "endereco": endereco(i, idioma)}
            for i in d["instrumentos_por_faceta"][fid] if idioma in i["idiomas"]]


def _celula_do_quadro(termos, onde, nativa):
    """(termos, sem_equivalente) de uma lista do quadro. O marcador "sem equivalente", em
    qualquer das grafias (`MARCADORES_SEM_EQUIVALENTE`), só vale como único elemento, fora do
    idioma nativo, e não é termo; marcador ao lado de termo, marcador na lista nativa e
    elemento só de outro traço reprovam."""
    M = M_SEM_EQUIVALENTE
    admitidos = " ou ".join(f"`{x}`" for x in MARCADORES_SEM_EQUIVALENTE)
    if len(termos) == 1 and termos[0].strip() in MARCADORES_SEM_EQUIVALENTE:
        if nativa:
            DE._recusa("controle_terminologico", M,
                    f"{onde}: o marcador `{SEM_EQUIVALENTE}` está na lista do idioma "
                    f"nativo; ele só vale nos demais idiomas")
        return [], True
    for x in termos:
        if SEM_EQUIVALENTE in x or x.strip() in MARCADORES_SEM_EQUIVALENTE:
            DE._recusa("controle_terminologico", M,
                    f"{onde}: o marcador `{SEM_EQUIVALENTE}` ao lado de termo; ele só "
                    f"vale como único elemento da lista")
        if not x.strip():
            DE._recusa("controle_terminologico", T_CT_QUADROS, f"{onde}: termo vazio")
        if re.fullmatch(SO_TRACOS, x.strip()):
            DE._recusa("controle_terminologico", M,
                    f"{onde}: elemento só com {x!r}, que não é termo; o marcador "
                    f"admitido é {admitidos}, sozinho")
    return [x.strip() for x in termos], False


def _excluidos_do_quadro(dado, quadros, idiomas):
    """`{idioma: [termos]}` da seção opcional `[excluidos]`, na ordem dos idiomas do quadro.
    Idioma fora do quadro, chave desconhecida, termo vazio, só de traço ou marcador, termo
    com maiúscula, termo repetido no idioma e termo que também consta de faceta no mesmo
    idioma reprovam com PROTOCOLO_ILEGIVEL, nomeando a seção, o idioma e o termo."""
    c, T = "controle_terminologico", F_CT_EXCLUIDOS
    secao = "[excluidos]"
    saida = {i: [] for i in idiomas}
    for idioma, termos in (dado.get("excluidos") or {}).items():
        if idioma not in idiomas:
            DE._recusa(c, T, f"{secao}: idioma {idioma!r} fora do quadro "
                             f"{list(idiomas)}")
        vistos = {}
        for x in termos:
            termo = x.strip()
            onde = f"{secao} {idioma}: {termo!r}"
            if not termo:
                DE._recusa(c, T, f"{secao} {idioma}: termo vazio")
            if termo in MARCADORES_SEM_EQUIVALENTE or re.fullmatch(SO_TRACOS, termo):
                DE._recusa(c, T, f"{onde}: não é termo")
            if termo != termo.lower():
                DE._recusa(c, T, f"{onde}: em caixa alta; o termo excluído se declara em "
                                 f"caixa baixa")
            k = normaliza_termo(termo)
            if k in vistos:
                DE._recusa(c, T, f"{onde}: termo repetido no idioma (já como "
                                 f"{vistos[k]!r})")
            fac = next((f["id"] for f in quadros
                        if any(normaliza_termo(y) == k for y in f["termos"][idioma])),
                       None)
            if fac is not None:
                DE._recusa(c, T, f"{onde}: também consta do quadro da faceta {fac}; o "
                                 f"termo excluído não pode ser termo do quadro")
            vistos[k] = termo
            saida[idioma].append(termo)
    return saida


def quadro(dado, pal):
    """O quadro terminológico, um por faceta, com as linhas por idioma, e os termos
    excluídos por idioma. Devolve (quadros, idiomas, excluidos): o primeiro quadro fixa a
    ordem dos idiomas, e os demais têm de ter o mesmo conjunto."""
    c, T = "controle_terminologico", T_CT_QUADROS
    nomes = {f["id"]: f for f in pal}
    saida, idiomas, vistos = [], None, set()
    for q in dado["quadros"]:
        fid = q["faceta"]
        if not I_FCT.casa(fid) or fid not in nomes:
            DE._recusa(c, T, f"quadro da faceta {fid!r}, sem linha na "
                    f"{T_Q_FACETAS.exibicao} de `[protocolo] questoes`")
        if fid in vistos:
            DE._recusa(c, T, f"quadro de {fid} repetido")
        vistos.add(fid)
        proprios = {r.interno: dict(q[r.interno]) for r in LINHAS_CT}
        base = next(iter(proprios.values()))
        for linha, por_idioma in proprios.items():
            if set(por_idioma) != set(base):
                DE._recusa(c, T, f"{fid}: a linha `{linha}` traz os idiomas "
                        f"{sorted(por_idioma)}; as demais, {sorted(base)}")
        if not base:
            DE._recusa(c, T, f"{fid}: nenhum idioma nas linhas do quadro")
        if idiomas is None:
            idiomas = tuple(base)
        elif set(base) != set(idiomas):
            DE._recusa(c, T, f"{fid}: idiomas {sorted(base)} diferem dos idiomas "
                    f"{sorted(idiomas)} do quadro de {saida[0]['id']} — faltam "
                    f"{sorted(set(idiomas) - set(base))}, sobram "
                    f"{sorted(set(base) - set(idiomas))}")
        ct = f"{I_CT.prefixo}{int(I_FCT.casa(fid).group(1))}"
        atual = {"id": fid, "ct": ct, "nome": nomes[fid]["nome"],
                 "ancora": nomes[fid]["ancora"],
                 "linhas": {i: {r.interno: [] for r in LINHAS_CT} for i in idiomas},
                 "sem_equivalente": {i: [] for i in idiomas}}
        for r in LINHAS_CT:
            for idioma in idiomas:
                termos, marcada = _celula_do_quadro(
                    proprios[r.interno][idioma], f"{fid}, {r.interno}, {idioma}",
                    idioma == lingua_nativa(idiomas))
                atual["linhas"][idioma][r.interno] = termos
                if marcada:
                    atual["sem_equivalente"][idioma].append(r.interno)
        saida.append(atual)
    faltam = sorted(set(nomes) - vistos)
    if faltam:
        DE._recusa(c, T, f"faceta(s) {faltam} da tabela de facetas sem quadro")
    for f in saida:
        f["termos"] = {i: C.sem_repeticao(
            [x for r in LINHAS_CT for x in f["linhas"][i][r.interno]]) for i in idiomas}
    excluidos = _excluidos_do_quadro(dado, saida, idiomas)
    return saida, idiomas, excluidos


def instrumentos_do_quadro(dado, ids_facetas, idiomas):
    """Instrumentos de controle terminológico. Devolve (por sigla, por faceta)."""
    c, T = "controle_terminologico", T_CT_INSTRUMENTOS
    por_sigla = {}
    for item in dado["instrumentos"]:
        sigla = item["sigla"].strip() or "?"
        valores = {k: item[k] for k in ("sigla", "instrumento", "caminho")}
        vazios = [k for k, v in valores.items() if not v.strip()]
        vazios += [k for k in ("idiomas", "facetas") if not item[k]]
        if vazios:
            DE._recusa(c, T, f"linha {sigla}: campo vazio {vazios}")
        if sigla in por_sigla:
            DE._recusa(c, T, f"sigla repetida {sigla!r}")
        caminho = item["caminho"].strip()
        url = urllib.parse.urlparse(caminho)
        if url.scheme not in ("http", "https") or not url.netloc:
            DE._recusa(c, T, f"linha {sigla}: caminho {caminho!r} não é URL http(s) bem "
                    f"formada")
        marcadores = sorted(set(re.findall(r"\{[^{}]*\}", caminho)) - {MARCADOR_IDIOMA})
        if marcadores:
            DE._recusa(c, T, f"linha {sigla}: caminho com marcador desconhecido "
                    f"{', '.join(marcadores)}; só se admite {MARCADOR_IDIOMA}")
        for campo in ("idiomas", "facetas"):
            repetidos = sorted({x for x in item[campo] if item[campo].count(x) > 1})
            if repetidos:
                DE._recusa(c, T, f"linha {sigla}: {campo} com valor repetido {repetidos}")
        fora = [i for i in item["idiomas"] if i not in idiomas]
        if fora:
            DE._recusa(c, T, f"linha {sigla}: idioma {fora} fora dos idiomas do quadro "
                    f"terminológico {list(idiomas)}")
        fora = [f for f in item["facetas"] if f not in ids_facetas]
        if fora:
            DE._recusa(c, T, f"linha {sigla}: facetas {fora} não são facetas do protocolo "
                    f"{list(ids_facetas)}")
        por_sigla[sigla] = {"sigla": sigla, "nome": item["instrumento"].strip(),
                            "modo": D_MODO.valores[item["modo"]], "caminho": caminho,
                            "idiomas": list(item["idiomas"]), "facetas": list(item["facetas"])}
    por_faceta = {fid: [i for i in por_sigla.values() if fid in i["facetas"]]
                  for fid in ids_facetas}
    faltam = [f for f, lista_ in por_faceta.items() if not lista_]
    if faltam:
        DE._recusa(c, T, f"faceta(s) sem instrumento: {faltam}")
    return por_sigla, por_faceta
