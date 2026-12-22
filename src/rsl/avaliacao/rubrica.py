"""Rubrica e grafo do projeto: leitura, validação, índice e fecho de impacto.

A rubrica não contém comando, caminho nem limiar: cada critério aponta para um id do
registro de verificações. A validação semântica é separada da gramática — a gramática
reprova com PROTOCOLO_ILEGIVEL; componente, verificação, peso, faixa, ciclo e aresta não
imposta reprovam com REPROVADO.
"""

import itertools
import re
from dataclasses import dataclass, field

from ..dominio.esquema import AVALIACAO, valida_esquema
from ..dominio.controle_terminologico import I_CT
from ..dominio.criterios import I_CE
from ..dominio.expressoes import I_EB, I_STR
from ..dominio.fontes import I_BD
from ..dominio.questoes import I_FCT, I_QER
from .. import adaptadores as A
from .. import tabela_de_comandos as T
from . import esquema as AE
from ..arquivos import TOMLDecodeError, le_toml
from ..erros import DadosInvalidos, ProtocoloInvalido
from . import etapa as E
from . import registro as R


@dataclass
class Aresta:
    de: str
    para: str
    tipo: str
    verificacao: str
    acao: str
    comando: str | None = None


@dataclass
class Criterio:
    id: str
    nome: str
    componente: str
    tipo: str
    verificacao: str
    peso: float
    etapa: str | None = None


@dataclass
class Secao:
    id: str
    nome: str
    peso: float
    criterios: list = field(default_factory=list)


@dataclass
class Rubrica:
    versao: str
    faixas: dict
    componentes: dict          # id -> dict do TOML
    arestas: list
    secoes: list
    caminho: str = ""
    componentes_lista: list = field(default_factory=list)   # a lista bruta, para repetição

    def secao(self, ident):
        return next((s for s in self.secoes if s.id == ident), None)

    def componente(self, ident):
        return self.componentes.get(ident)


def _num(valor, padrao=0):
    return float(valor) if isinstance(valor, (int, float)) and not isinstance(valor, bool) \
        else padrao


def le_dado(dado, caminho=""):
    """O dado já parseado, validado pela gramática e convertido na rubrica."""
    valida_esquema(dado, AVALIACAO, AE.T_RAIZ_AVAL)
    arestas = [Aresta(a["de"], a["para"], a["tipo"], a["verificacao"], a["acao"],
                      a.get("comando"))
               for a in dado.get("arestas", [])]
    for a in arestas:
        comando_fora(a)
    secoes = []
    for s in dado.get("secoes", []):
        crit = [Criterio(c["id"], c["nome"], c["componente"], c["tipo"], c["verificacao"],
                         _num(c["peso"]), c.get("etapa"))
                for c in s.get("criterios", [])]
        secoes.append(Secao(s["id"], s["nome"], _num(s["peso"]), crit))
    componentes_lista = list(dado.get("componentes", []))
    return Rubrica(dado["versao"], dict(dado["faixas"]),
                   {c["id"]: c for c in componentes_lista},
                   arestas, secoes, caminho, componentes_lista)


def comando_fora(a):
    """O `comando` da aresta pertence ao conjunto fechado da gramática, na forma do caminho da
    tabela seguido das opções que aquele comando declara (`projeto gerar --catalogo`), e só
    aparece em aresta `construcao` com ação `regenerar`; senão PROTOCOLO_ILEGIVEL, nomeando a
    aresta e o comando. Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    if a.comando is None:
        return
    base, opcoes = T.partes_de_comando(a.comando)
    if base not in AE.COMANDOS_DE_REGENERACAO:
        raise ProtocoloInvalido(AE.C_COMANDO_ARESTA, f"aresta {a.de} → {a.para}: comando "
                                                    f"{a.comando!r} fora do conjunto "
                                                    f"{list(AE.COMANDOS_DE_REGENERACAO)}",
                                AVALIACAO)
    declaradas = T.opcoes_de(base) or frozenset()
    fora = [o for o in opcoes if o not in declaradas]
    if fora:
        raise ProtocoloInvalido(AE.C_COMANDO_ARESTA, f"aresta {a.de} → {a.para}: comando "
                                                    f"{a.comando!r} com opção fora das "
                                                    f"declaradas para {base!r}: "
                                                    f"{', '.join(fora)}", AVALIACAO)
    if (a.tipo, a.acao) != ("construcao", "regenerar"):
        raise ProtocoloInvalido(AE.C_COMANDO_ARESTA, f"aresta {a.de} → {a.para}: comando "
                                                    f"{a.comando!r} em aresta {a.tipo} com "
                                                    f"ação {a.acao}; só `construcao` com "
                                                    f"`regenerar` declara comando",
                                AVALIACAO)


def carrega_texto(texto, caminho=""):
    if not (texto or "").strip():
        raise DadosInvalidos("arquivo de avaliação ausente (`[gestao] avaliacao`): "
                             "criar a rubrica antes de avaliar")
    try:
        dado = le_toml(texto)
    except TOMLDecodeError as e:
        raise ProtocoloInvalido(AE.T_RAIZ_AVAL, f"não é TOML válido: {e}", AVALIACAO) from None
    return le_dado(dado, caminho)


def carrega(ctx):
    caminho = ctx.config.caminho("gestao.avaliacao")
    return carrega_texto(ctx.texto_avaliacao, ctx.config.relativo(caminho))


# ----------------------------------------------------------------------- regras
def regra_faixas(rubrica, ligada=True):
    if not ligada:
        return []
    problemas = []
    valores = list(rubrica.faixas.items())
    if not valores:
        return ["a rubrica não declara `[faixas]`"]
    for nome, v in valores:
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            problemas.append(f"faixa {nome!r}: mínimo não numérico ({v!r})")
        elif not 0 <= v <= 1:
            problemas.append(f"faixa {nome!r}: mínimo {v!r} fora do intervalo 0–1")
    for (a, x), (b, y) in zip(valores, valores[1:]):
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not x > y:
            problemas.append(f"faixas fora de ordem: {a!r} ({x}) não é maior que {b!r} ({y})")
    return problemas


def _protocolo_tem(d, ident):
    """O componente numerado existe no protocolo; genérico é do vocabulário fixo."""
    genericos = {I_FCT.prefixo, I_CT.prefixo, I_STR.prefixo, I_EB.prefixo, "QGR",
                 I_QER.prefixo, I_CE.prefixo, I_BD.prefixo}
    if ident in genericos:
        return True
    if len(ident) < 3 or not ident[-1].isdigit():
        return False
    # Família é o prefixo alfabético; o número pode ter mais de um dígito.
    familia = "".join(c for c in ident if c.isalpha())
    if familia == I_FCT.prefixo:
        return ident in {f["id"] for f in d["facetas"]}
    if familia == I_CT.prefixo:
        return ident in {f["ct"] for f in d["tabelas"]}
    if familia == I_STR.prefixo:
        return ident in {s["id"] for s in d["strings"].values()}
    if familia == I_EB.prefixo:
        return ident in d["expressoes"]
    return False


def _expande_caminho(caminho, d):
    """Caminhos de um componente de artefato, com os marcadores do projeto expandidos."""
    if not d:
        return [caminho]
    bases = [b["sigla"] for b in d.get("bases", [])] or [""]
    marcas = {"sigla": bases, "base": [b.lower() for b in bases],
              "expressao": list(d.get("expressoes", {})) or [""]}
    chaves = re.findall(r"\{(\w+)\}", caminho)
    if not chaves:
        return [caminho]
    return [caminho.format(**dict(zip(chaves, valores)))
            for valores in itertools.product(*(marcas.get(k, [""]) for k in chaves))]


def _chaves_de_caminho():
    """As chaves de caminho do `config.toml` (`execucao.buscas`, `gestao.plano.escopo`...),
    derivadas do esquema, sem lista própria."""
    from .. import config as _config                               # noqa: PLC0415
    return {c for s in (*_config.ENTIDADES, "gestao.plano", "temporarios", "saidas")
            for c in _config.folhas(s)}


def regra_componentes(ctx, d, rubrica, ligada=True):
    if not ligada:
        return []
    problemas = []
    vistos = set()
    componentes = rubrica.componentes_lista or list(rubrica.componentes.values())
    for c in componentes:
        ident = c["id"]
        if ident in vistos:
            problemas.append(f"componente {ident!r} repetido")
        vistos.add(ident)
        fonte = c.get("fonte")
        if fonte == "protocolo" and not _protocolo_tem(d, ident):
            problemas.append(f"componente {ident!r}: não existe no protocolo")
        if fonte == "codigo":
            modulo = c.get("modulo")
            if not modulo:
                problemas.append(f"componente de código {ident!r} sem `modulo`")
            elif not (ctx.config.raiz / "src" / modulo).exists():
                problemas.append(f"componente de código {ident!r}: módulo {modulo!r} não "
                                 f"existe em src/")
        if fonte == "artefato":
            chave = c.get("chave")
            if not chave:
                problemas.append(f"componente de artefato {ident!r} sem `chave`")
            elif chave not in _chaves_de_caminho():
                problemas.append(f"componente de artefato {ident!r}: `chave` {chave!r} não é "
                                 f"chave de caminho do config.toml")
            else:
                valor = ctx.config.valor(chave)
                alvos = _expande_caminho(valor, d)
                if c.get("estado") == "procedimento":
                    alvos = [f"{x}/{A.arquivo('procedimento')}" for x in alvos]
                if not all((ctx.config.raiz / x).exists() for x in alvos):
                    problemas.append(f"componente de artefato {ident!r}: o caminho da chave "
                                     f"{chave!r} não existe")
    return problemas


def regra_criterios(ctx, d, rubrica, ligada=True):
    if not ligada:
        return []
    problemas = []
    secao_vistas, crit_vistos = set(), set()
    for s in rubrica.secoes:
        if s.id in secao_vistas:
            problemas.append(f"seção {s.id!r} repetida")
        secao_vistas.add(s.id)
        if s.peso <= 0:
            problemas.append(f"seção {s.id!r}: peso {s.peso!r} não é positivo")
        if not s.criterios:
            problemas.append(f"seção {s.id!r}: nenhum critério")
        for c in s.criterios:
            if c.id in crit_vistos:
                problemas.append(f"critério {c.id!r} repetido")
            crit_vistos.add(c.id)
            if c.peso <= 0:
                problemas.append(f"critério {c.id!r}: peso {c.peso!r} não é positivo")
            if c.componente not in rubrica.componentes:
                problemas.append(f"critério {c.id!r}: componente {c.componente!r} não "
                                 f"existe no grafo")
            v = R.resolve(c.verificacao)
            if v is None:
                problemas.append(f"critério {c.id!r}: verificação {c.verificacao!r} não "
                                 f"existe no registro")
            elif v.tipo != c.tipo:
                problemas.append(f"critério {c.id!r}: verificação {c.verificacao!r} é "
                                 f"{v.tipo!r}, e o critério declara {c.tipo!r}")
            if c.etapa and c.etapa not in E.POR_ID:
                problemas.append(f"critério {c.id!r}: etapa {c.etapa!r} desconhecida")
    return problemas


def regra_arestas(ctx, rubrica, d=None, ligada=True):
    if not ligada:
        return []
    d = d if d is not None else ctx.protocolo()
    problemas = []
    vistos = set()
    for a in rubrica.arestas:
        chave = (a.de, a.para)
        if chave in vistos:
            problemas.append(f"aresta {a.de} → {a.para} repetida")
        vistos.add(chave)
        for lado, ident in (("de", a.de), ("para", a.para)):
            if ident not in rubrica.componentes:
                problemas.append(f"aresta {a.de} → {a.para}: componente {ident!r} ({lado}) "
                                 f"não existe no grafo")
        if a.tipo == "construcao":
            v = R.resolve(a.verificacao, "check")
            if v is None:
                problemas.append(f"aresta {a.de} → {a.para}: verificação "
                                 f"{a.verificacao!r} não é uma conferência registrada")
            elif not v.impoe(a.de, a.para, d):
                problemas.append(f"aresta {a.de} → {a.para}: a verificação "
                                 f"{a.verificacao!r} não impõe esta aresta")
        elif a.tipo == "conferencia":
            if R.resolve(a.verificacao, "medida") is None:
                problemas.append(f"aresta {a.de} → {a.para}: verificação "
                                 f"{a.verificacao!r} não é uma métrica registrada")
        elif a.tipo == "manual":
            if not (a.verificacao or "").strip():
                problemas.append(f"aresta {a.de} → {a.para}: aresta manual sem a skill que "
                                 f"a revisa")
            else:
                v = R.resolve(a.verificacao)
                if v is not None and v.tipo != "manual":
                    problemas.append(f"aresta {a.de} → {a.para}: verificação "
                                     f"{a.verificacao!r} é {v.tipo!r}, e a aresta manual "
                                     f"exige uma verificação manual ou uma skill")
                elif v is None and not (ctx.config.raiz / ".agents" / "skills"
                                        / a.verificacao).is_dir():
                    problemas.append(f"aresta {a.de} → {a.para}: skill {a.verificacao!r} "
                                     f"não existe")
    return problemas


def _ciclo(rubrica):
    """Primeiro ciclo como lista de ids; None se o grafo é acíclico."""
    grafo = {c: [] for c in rubrica.componentes}
    for a in rubrica.arestas:
        if a.de in grafo and a.para in grafo:
            grafo[a.de].append(a.para)
    estado, pilha = {}, []

    def visita(n):
        estado[n] = 1
        pilha.append(n)
        for m in grafo.get(n, []):
            if estado.get(m) == 1:
                return pilha[pilha.index(m):] + [m]
            if m not in estado:
                achado = visita(m)
                if achado:
                    return achado
        pilha.pop()
        estado[n] = 2
        return None

    for n in grafo:
        if n not in estado:
            achado = visita(n)
            if achado:
                return achado
    return None


def acao_do_grafo(rubrica):
    """A ação corretiva do grafo com ciclo, nomeando o arquivo da rubrica."""
    caminho = rubrica.caminho or "gestao.avaliacao"
    return (f"corrigir a rubrica ou o grafo de `{caminho}` no elemento indicado e conferir "
            f"com `python3 -m rsl projeto validar --dependencias`")


def regra_ciclo(rubrica, ligada=True):
    if not ligada:
        return []
    c = _ciclo(rubrica)
    if not c:
        return []
    from .. import achados as AC                                  # noqa: PLC0415
    return [AC.Problema(f"grafo com ciclo: {' → '.join(c)}", tipo=AC.RUBRICA,
                        acao=acao_do_grafo(rubrica))]


def validar(ctx, rubrica, d=None, ligada=True):
    """Problemas semânticos (REPROVADO). A gramática já foi conferida na leitura."""
    d = d if d is not None else ctx.protocolo()
    problemas = []
    problemas += regra_faixas(rubrica, ligada)
    problemas += regra_componentes(ctx, d, rubrica, ligada)
    problemas += regra_arestas(ctx, rubrica, d, ligada)
    problemas += regra_criterios(ctx, d, rubrica, ligada)
    problemas += regra_ciclo(rubrica, ligada)
    return problemas


def problemas(ctx, d=None):
    """Para `projeto validar --dependencias`: arquivo ausente não reprova aqui (a chave já é
    conferida); fora da gramática sobe como PROTOCOLO_ILEGIVEL; semântica vira problema."""
    try:
        rubrica = carrega(ctx)
    except DadosInvalidos:
        return []
    return validar(ctx, rubrica, d)


# ------------------------------------------------------------------------- grafo
def grafo(rubrica):
    g = {c: [] for c in rubrica.componentes}
    for a in rubrica.arestas:
        if a.de in g:
            g[a.de].append(a)
    return g


def ordem_topologica(rubrica):
    """Componentes em ordem topológica; `Reprovado` se houver ciclo."""
    from ..erros import Reprovado                                  # noqa: PLC0415
    c = _ciclo(rubrica)
    if c:
        raise Reprovado(f"grafo com ciclo: {' → '.join(c)}", acao=acao_do_grafo(rubrica))
    grau = {x: 0 for x in rubrica.componentes}
    for a in rubrica.arestas:
        if a.de in grau and a.para in grau:
            grau[a.para] = grau.get(a.para, 0) + 1
    fila = sorted([x for x, v in grau.items() if v == 0])
    saida = []
    g = grafo(rubrica)
    while fila:
        n = fila.pop(0)
        saida.append(n)
        for a in g.get(n, []):
            grau[a.para] -= 1
            if grau[a.para] == 0:
                fila.append(a.para)
                fila.sort()
    if len(saida) != len(grau):
        raise Reprovado("grafo com ciclo: a ordem topológica não cobriu todos os componentes",
                        acao=acao_do_grafo(rubrica))
    return saida


def fecho(rubrica, componente):
    """[(componente, aresta que o alcançou)] do fecho transitivo, em ordem topológica."""
    if componente not in rubrica.componentes:
        return None
    ordem = ordem_topologica(rubrica)
    g = grafo(rubrica)
    alcancados = {componente: None}
    fila = [componente]
    while fila:
        n = fila.pop(0)
        for a in g.get(n, []):
            if a.para not in alcancados:
                alcancados[a.para] = a
                fila.append(a.para)
            else:
                # Guarda a primeira aresta que alcançou; o conjunto já está no fecho.
                pass
    return [(n, alcancados[n]) for n in ordem if n in alcancados]


def fecho_arestas(rubrica, componente):
    """(componentes alcançados, todas as arestas entre eles) em ordem topológica.

    Diferente de `fecho`, que guarda uma aresta por dependente para listar o conjunto,
    esta função devolve todas as arestas cujos dois lados estão no fecho. É o que o
    `projeto mostrar --dependencias` imprime: se um dependente é alcançado por mais de um caminho, a ação
    de cada aresta continua visível.
    """
    if componente not in rubrica.componentes:
        return None
    ordem = ordem_topologica(rubrica)
    g = grafo(rubrica)
    alcancados = {componente}
    fila = [componente]
    while fila:
        n = fila.pop(0)
        for a in g.get(n, []):
            if a.para not in alcancados:
                alcancados.add(a.para)
                fila.append(a.para)
    posicao = {x: i for i, x in enumerate(ordem)}
    arestas = [a for a in rubrica.arestas
               if a.de in alcancados and a.para in alcancados]
    arestas.sort(key=lambda a: (posicao[a.de], posicao[a.para]))
    return [n for n in ordem if n in alcancados], arestas


# ------------------------------------------------------------------------- índice
ATENDIDO, REPROVADO, SEM_DADO, NAO_APLICAVEL, MANUAL, MEDIDO = (
    "atendido", "reprovado", "sem dado", "não aplicável", "manual", "medido")
DETERMINADOS = frozenset((ATENDIDO, REPROVADO))


def indice_secao(secao, estados):
    """(índice, cobertura, peso determinado, peso total); índice None se nada determinado."""
    total = sum(c.peso for c in secao.criterios)
    denom = sum(c.peso for c in secao.criterios if estados.get(c.id) in DETERMINADOS)
    num = sum(c.peso for c in secao.criterios if estados.get(c.id) == ATENDIDO)
    cobertura = denom / total if total else 0.0
    return (num / denom if denom else None), cobertura, denom, total


def indice_global(rubrica, estados):
    """(índice global, cobertura global, seções avaliadas)."""
    avaliadas = []
    for s in rubrica.secoes:
        ind, _, denom, _ = indice_secao(s, estados)
        if ind is not None:
            avaliadas.append((s, ind, denom))
    peso = sum(s.peso for s, _, _ in avaliadas)
    indice = sum(s.peso * ind for s, ind, _ in avaliadas) / peso if peso else None
    total = sum(c.peso for s in rubrica.secoes for c in s.criterios)
    determinado = sum(c.peso for s in rubrica.secoes for c in s.criterios
                      if estados.get(c.id) in DETERMINADOS)
    return indice, (determinado / total if total else 0.0), [s for s, _, _ in avaliadas]


def diagnostico(rubrica, indice):
    if indice is None:
        return "não avaliado"
    for nome, minimo in rubrica.faixas.items():
        if indice >= float(minimo):
            return nome
    return f"abaixo de {list(rubrica.faixas)[-1]}"
