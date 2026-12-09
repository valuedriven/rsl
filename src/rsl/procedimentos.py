"""Geração do procedimento de busca de cada base, inteiro, a partir do protocolo, do arquivo de
sementes, da fonte da base (`fonte.py`) e da flexão dos termos (`flexao.py`).

O procedimento (`procedimento.md` da pasta da base, `[execucao] buscas`) é saída:
`base gerar` mostra a diferença e, com `--gravar`, substitui o arquivo de forma
atômica; `documentos validar`
reprova o arquivo que difere do que se geraria. O esqueleto e o texto fixo são forma e vêm
da gramática; o que difere de base para base vem da fonte.

A composição devolve, além do texto, a estrutura (termos de cada faceta em cada consulta):
é dela que as conferências de cobertura leem, sem reconhecer campo nem filtro pelo texto.
"""

import difflib
import itertools
import os
import pathlib
import re
import string

from . import doi as _doi
from . import gramatica as G
from .config import RAIZ, relativo
from .erros import DadosInvalidos, ProtocoloInvalido, Reprovado, Uso
from .markdown import normaliza_termo
from .sincronia import com_estrategia, linha as sincronia_linha, plano_da_base
from .flexao import Indecidivel, formas, formas_de_numero, le_excecoes
from .fonte import le_fonte, ordem_das_sondagens, semente_no_texto
from .geracao import (grava_atomico, idiomas_do_termo, string_generica)
from .leitura import LINHAS, autoria_exibida
from .saida import Saida, mais_grave


# --------------------------------------------------------------------- vocabulário
def _capacidade(fonte, nome):
    """A capacidade declarada no `[adaptador]`, com o estado calculado, ou None."""
    return (fonte.get("dado", {}).get("adaptador") or {}).get(nome)


def _capacidade_ativa(fonte, nome):
    """O adaptador aplica só a capacidade de estado `medido` ou `documentado`."""
    item = _capacidade(fonte, nome)
    return bool(item) and item["estado"] in G.ESTADOS_APLICAVEIS


def sem_lastro(fonte, nome, uso):
    """(capacidade, estado, uso, elemento, sondagem) da capacidade usada pela estratégia e
    não aplicável (não declarada, ou de estado fora de `medido` e `documentado`); None quando
    tem lastro."""
    if _capacidade_ativa(fonte, nome):
        return None
    item = _capacidade(fonte, nome) or {}
    calc = (fonte.get("capacidades") or {}).get(nome) or {}
    return (nome, item.get("estado", "não declarada"), uso, item.get("elemento"),
            calc.get("sondagem"))


def mensagem_sem_lastro(faltas, sigla):
    """O texto da reprovação, uma capacidade por item: a capacidade, o estado, o campo da
    estratégia que a usa e a sondagem que a sustentaria."""
    partes = []
    for nome, estado, uso, elemento, sondagem in faltas:
        apoio = (f"sustentada por {elemento!r}, cuja sondagem {sondagem} não tem resultado "
                 f"de medição — roteiro em `python3 -m rsl sondagem executar {sigla} "
                 f"{sondagem}`; registrar com `python3 -m rsl sondagem executar {sigla} "
                 f"{sondagem} --retorno …`"
                 if sondagem else
                 f"sustentada por {elemento!r}, sem sondagem" if elemento else
                 "não declarada no `[adaptador]`")
        partes.append(f"{uso} exige a capacidade {nome!r} medida ou documentada (estado "
                      f"atual: {estado}; {apoio})")
    return "; ".join(partes)


def _exige_capacidade(fonte, nome, uso, faltas=None):
    """Reprova o uso de uma capacidade sem lastro; com `faltas`, acumula em vez de reprovar
    (a composição de uma base bloqueada segue para o roteiro das sondagens e o registro).
    Nomeada para que o autoteste desligue o bloqueio."""
    falta = sem_lastro(fonte, nome, uso)
    if falta is None:
        return
    if faltas is not None:
        if falta not in faltas:
            faltas.append(falta)
        return
    raise ProtocoloInvalido(G.T_ADAPTADOR_CAPACIDADES.get(nome, G.T_ADAPTADOR),
                            mensagem_sem_lastro([falta], fonte["sigla"]), fonte["doc"])


def vigentes(fonte, d, fid):
    """Termos da STR da faceta nos idiomas que a fonte declara, em todas as linhas do QT, na
    ordem da STR, menos a redução declarada."""
    cob = fonte["dado"]["cobertura"]
    idiomas = cob["idiomas"].get(fid, [])
    f = next(x for x in d["tabelas"] if x["id"] == fid)
    admitidos = {t for i in idiomas for c in LINHAS for t in f["linhas"][i][c]}
    reduzidos = {r["termo"] for r in fonte["dado"].get("reducao", []) if r["faceta"] == fid}
    return [t for t in d["strings"][fid]["literais"] if t in admitidos and t not in reduzidos]


def flexiona(fonte, d, fid, termos, excecoes, flexao=True):
    """(termos com as formas de número logo depois de cada um, [(termo, forma, origem,
    idioma)], [Indecidivel]). Só nos idiomas da faceta com plural explícito."""
    idioma_de = idiomas_do_termo(d, fid)
    da_faceta = fonte["dado"]["cobertura"]["idiomas"].get(fid, [])
    # Forma de número de outro termo da STR da faceta (`thesauri` de `thesaurus`) não se
    # flexiona de novo, ainda que o bloco (um subconjunto) traga só ela.
    ja_flexionados = formas_de_numero(list(d["strings"][fid]["literais"]) + list(termos),
                                      lambda x: idioma_de.get(x, []), excecoes)
    da_base = {normaliza_termo(x["forma"]) for x in fonte["dado"].get("formas_da_base", [])
               if x["faceta"] == fid}
    saida, flexoes, indecidiveis = [], [], []
    for t in termos:
        if t not in saida:
            saida.append(t)
        # A forma da base se escreve como declarada, sem flexão.
        if not flexao or t in ja_flexionados or normaliza_termo(t) in da_base:
            continue
        for i in idioma_de.get(t, []):
            if i not in da_faceta or fonte["plural"].get(i) != G.PLURAL_EXPLICITO:
                continue
            try:
                for forma, origem in formas(t, i, excecoes):
                    flexoes.append((t, forma, origem, i))
                    if forma not in saida:
                        saida.append(forma)
            except Indecidivel as e:
                indecidiveis.append(e)
    return saida, flexoes, indecidiveis


# ---------------------------------------------------------------------- literais
def literal(termo, aspas):
    if aspas == G.ASPAS_TODO_TERMO or re.search(r"[\s-]", termo):
        return f'"{termo}"'
    return termo


def interior(termos, campo, forma, aspas):
    """Os termos ligados por OR, com o campo em cada um quando a forma é `prefixa`."""
    pre = campo if forma == G.FORMA_PREFIXA else ""
    return " OR ".join(pre + literal(t, aspas) for t in termos)


def grupo(termos, campo, forma, aspas):
    dentro = interior(termos, campo, forma, aspas)
    return f"{campo}({dentro})" if forma == G.FORMA_ENVOLVE else f"({dentro})"


def _ids(sementes):
    return ", ".join(s["id"] for s in sementes)


def grupo_de_dois(modelo, sementes):
    """(texto, incluídas, sem DOI) do grupo de DOIs das sementes.

    O texto é a disjunção, por `OR`, do modelo `[composicao] doi` aplicado a cada semente
    com DOI, entre parênteses; `incluidas` e `sem_doi` trazem as sementes de cada grupo, na
    ordem de `sementes`. Um só lugar monta o grupo do diagnóstico da perda e da sondagem,
    para as duas montagens não divergirem.
    """
    incluidas = [s for s in sementes if str(s.get("doi") or "").strip()]
    sem_doi = [s for s in sementes if not str(s.get("doi") or "").strip()]
    texto = "(" + " OR ".join(modelo.replace(G.MARCADOR_DOI, str(s["doi"]).strip())
                              for s in incluidas) + ")"
    return texto, incluidas, sem_doi


# ------------------------------------------------------------------ composição
class Composicao:
    """Os blocos da base: strings da §3 e consultas de cada expressão, com a estrutura."""

    def __init__(self, ctx, d, fonte, flexao=True, lastro=True):
        """Com `lastro` (o padrão), a estratégia que usa capacidade sem lastro reprova a base;
        sem ele, as faltas ficam em `sem_lastro`, para o roteiro e o registro das sondagens
        de uma base ainda bloqueada."""
        self.d, self.fonte = d, fonte
        self.sem_lastro = []
        self.usadas = {}           # capacidade → uso na estratégia
        self.excecoes = le_excecoes(ctx)
        self.aspas = fonte["dado"]["composicao"]["aspas"]
        self.adaptador = fonte["dado"].get("adaptador") or {}
        self.classes = set(fonte["dado"]["cobertura"].get("derivacoes") or [])
        self.derivacoes = []
        self.flexoes, self.indecidiveis, self.problemas = [], [], []
        self.faceta_de = {s["id"]: fid for fid, s in d["strings"].items()}
        self.strings = {}          # fid → {"id", "termos", "campo", "forma"}
        self._verifica_capacidades()
        radical = {r["faceta"]: r for r in fonte["dado"].get("radical", [])}
        for fid in d["strings"]:
            comp = fonte["composicao"][fid]
            if fid in radical:
                r = radical[fid]
                self.strings[fid] = {"id": r["id"], "termos": list(r["termos"]),
                                     "campo": r["campo"], "forma": G.FORMA_PREFIXA
                                     if r["campo"] and comp["forma"] == G.FORMA_PREFIXA
                                     else comp["forma"], "radical": True,
                                     "rotulo": r["rotulo"]}
                continue
            termos, flex, indec = self._termos_da_faceta(fid, flexao)
            self.flexoes += [(fid,) + x for x in flex]
            self.indecidiveis += indec
            self.strings[fid] = {"id": d["strings"][fid]["id"], "termos": termos,
                                 "campo": comp["campo"], "forma": comp["forma"]}
        self.subconjuntos = {}
        for s in fonte["dado"].get("subconjuntos", []):
            termos, flex, indec = flexiona(
                fonte, d, s["faceta"], s["termos"], self.excecoes,
                flexao and G.DERIVACAO_MORFOLOGIA in self.classes)
            self.flexoes += [(s["faceta"],) + x for x in flex]
            self.indecidiveis += indec
            forma = fonte["composicao"][s["faceta"]]["forma"]
            self.subconjuntos[s["id"]] = {"id": s["id"], "faceta": s["faceta"],
                                          "termos": termos, "campo": s["campo"],
                                          "forma": forma, "rotulo": s["rotulo"]}
        self.clausulas = [c["clausula"] for c in fonte["dado"]["criterios"]
                          if c["destino"] == G.DESTINO_CONSULTA]
        if self.clausulas:
            self._usa("filtros", G.USO_DA_CAPACIDADE["filtros"])
        self.expressoes = {e["id"]: self._expressao(e["id"])
                           for e in fonte["dado"]["execucao"]["expressoes"]}
        # Consultas de sondagem resolvidas: toda geração e todo registro passam por aqui, e
        # a referência inválida reprova antes de chegar ao roteiro.
        self.sondagens = {sd: [self.resolve(sd, k, c) for k, c in enumerate(s["consultas"], 1)]
                          for sd, s in fonte["sondagens"].items()}
        if lastro and self.sem_lastro:
            nome = self.sem_lastro[0][0]
            raise ProtocoloInvalido(G.T_ADAPTADOR_CAPACIDADES.get(nome, G.T_ADAPTADOR),
                                    mensagem_sem_lastro(self.sem_lastro, fonte["sigla"]),
                                    fonte["doc"])

    def _usa(self, nome, uso):
        """A estratégia usa a capacidade `nome` (`uso`, o campo que a usa): sem lastro, a
        falta se acumula, e a reprovação, com todas, sai no fim da composição."""
        self.usadas.setdefault(nome, uso)
        _exige_capacidade(self.fonte, nome, uso, self.sem_lastro)

    def _termos_da_faceta(self, fid, flexao):
        """Termos da base: original da STR visual e as classes de derivação declaradas.

        A variante do engine só entra se a classe estiver em `[cobertura] derivacoes`; a
        forma original entra sempre, tenha ou não padrão reconhecido. A flexão de número é
        do adaptador (classe `morfologia`) e vem logo depois de cada termo.
        """
        vigentes_ = vigentes(self.fonte, self.d, fid)
        permitidos = set(vigentes_)
        idiomas_faceta = self.fonte["dado"]["cobertura"]["idiomas"].get(fid, [])
        originais_str = set(self.d["strings"][fid]["literais"])
        reduzidos = {r["termo"] for r in self.fonte["dado"].get("reducao", [])
                     if r["faceta"] == fid}
        termos = []
        for e in string_generica(self.d, fid):
            # A redução vale para o termo de origem e para a própria variante: a forma
            # derivada de um termo reduzido, ou ela mesma reduzida, não entra na base.
            if e["origem_termo"] not in permitidos or e["termo"] in reduzidos:
                continue
            if e["classe"] != "original":
                if e["classe"] not in self.classes:
                    continue
                if e["idioma"] is not None and e["idioma"] not in idiomas_faceta:
                    continue
            if e["termo"] not in termos:
                termos.append(e["termo"])
            if e["classe"] != "original" and e["termo"] not in originais_str:
                self.derivacoes.append((fid, e["termo"], e["classe"], e["origem"],
                                        e["estado"]))
        if G.DERIVACAO_MORFOLOGIA not in self.classes:
            return termos, [], []
        return flexiona(self.fonte, self.d, fid, termos, self.excecoes, flexao)

    def _verifica_capacidades(self):
        """Aplica só o que a fonte declara: a capacidade usada tem de estar medida ou
        documentada. O uso de cada campo da estratégia por capacidade é o da gramática."""
        dado = self.fonte["dado"]
        U = G.USO_DA_CAPACIDADE
        campos = [c["campo"] for c in self.fonte["composicao"].values() if c["campo"]]
        campos += [q["campo"] for q in dado.get("consultas_de_campo", []) if q["campo"]]
        campos += [s["campo"] for s in dado.get("subconjuntos", []) if s["campo"]]
        campos += [r["campo"] for r in dado.get("radical", []) if r["campo"]]
        if campos:
            self._usa("campo", U["campo"])
        termos = [t for s in self.d["strings"].values() for t in s["literais"]]
        termos += [t for s in dado.get("subconjuntos", []) for t in s["termos"]]
        termos += [t for r in dado.get("radical", []) for t in r["termos"]]
        if self.aspas == G.ASPAS_TODO_TERMO or any(re.search(r"[\s-]", t) for t in termos):
            self._usa("frase", U["frase"])
        if any("*" in t for t in termos) or any("*" in c["consulta"]
                                                for c in dado.get("curadas", [])):
            self._usa("truncamento", U["truncamento"])
        if any(v == G.PLURAL_EXPLICITO for v in self.fonte["plural"].values()):
            self._usa("numero", U["numero"])
        if any("descriptor" in c["campo"].lower() for c in self.fonte["composicao"].values()):
            self._usa("vocabulario_controlado", U["vocabulario_controlado"])
        if dado["execucao"]["expressoes"]:
            self._usa("execucao", U["execucao"])
        if dado["execucao"]["forma"] == "particionada":
            self._usa("particao", U["particao"])

    # ---- estatuto e rótulos
    def estatuto(self, ident):
        declarado = next(e.get("estatuto") for e in self.fonte["dado"]["execucao"]["expressoes"]
                         if e["id"] == ident)
        if declarado:
            return declarado
        p = self.d["papeis"]
        if ident == p[G.PAPEL_EXECUTADA]:
            return G.PAPEL_EXECUTADA
        if ident == p[G.PAPEL_CONTROLE]:
            return G.PAPEL_CONTROLE
        if ident in p["especificas"]:
            return "fidelidade"
        return "derivada"

    def _rotulo_faceta(self, fid):
        return self.fonte["composicao"][fid].get("rotulo") or fid

    # ---- consultas
    def _ancoras(self, partes, sem_proximidade=False, distancia=None):
        """Texto das âncoras: com proximidade, no mesmo campo, entre parênteses. Com
        `sem_proximidade`, a mesma forma com AND no lugar do operador de proximidade; com
        `distancia`, o mesmo operador com essa distância."""
        prox = self.fonte["proximidade"]
        if prox is None or len(partes) != 2:
            return [grupo(p["termos"], p["campo"], p["forma"], self.aspas) for p in partes]
        a, b = partes
        if a["forma"] != G.FORMA_ENVOLVE or (a["campo"], a["forma"]) != (b["campo"], b["forma"]):
            raise ProtocoloInvalido(G.D_PROXIMIDADE, "proximidade entre âncoras exige as duas "
                                                     "no mesmo campo, na forma `envolve`",
                                    self.fonte["doc"])
        op = "AND" if sem_proximidade else \
            f"{prox['operador']}/{prox['distancia'] if distancia is None else distancia}"
        ia = interior(a["termos"], "", G.FORMA_ENVOLVE, self.aspas)
        ib = interior(b["termos"], "", G.FORMA_ENVOLVE, self.aspas)
        return [f"{a['campo']}(({ia}) {op} ({ib}))"]

    def _texto(self, ancoras, outros, sem_proximidade=False, distancia=None, restricao=None,
               sementes=None):
        """Texto de uma consulta: âncoras, demais grupos e cláusulas de filtro. `restricao`
        (termos fora do protocolo) entra como um grupo a mais, no campo da primeira âncora,
        antes dos filtros; `sementes` é o grupo dos DOIs, que entra depois da restrição e
        antes dos filtros."""
        partes = list(self._ancoras(ancoras, sem_proximidade, distancia))
        for g in outros:
            if len(g) == 1:
                partes.append(grupo(g[0]["termos"], g[0]["campo"], g[0]["forma"], self.aspas))
            else:
                partes.append("(" + " OR ".join(grupo(x["termos"], x["campo"], x["forma"],
                                                      self.aspas) for x in g) + ")")
        if restricao:
            a = ancoras[0]
            partes.append(grupo(restricao, a["campo"], a["forma"], self.aspas))
        if sementes:
            partes.append(sementes)
        # O conector dos filtros sai daqui, não da `clausula`: a fonte recusa cláusula com
        # conector na borda, e o filtro nunca fica justaposto ao bloco.
        return " AND ".join(partes + self.clausulas)

    def _grupo_das_sementes(self, sd, k):
        """(texto, incluídas, sem DOI) do grupo das sementes esperadas na base.

        Reprova, nomeando a sondagem e a consulta, a base sem `[composicao] doi` e o grupo
        vazio (nenhuma semente esperada com DOI)."""
        onde = f"{sd}, consulta {k}"
        modelo = self.fonte.get("doi")
        if not modelo:
            raise ProtocoloInvalido(
                G.C_SOND_SEMENTES,
                f"{onde}: `sementes = true` numa base sem `[composicao] doi`; falta o campo "
                f"`doi` do modelo da restrição", self.fonte["doc"])
        esperadas = [s for s in self.d.get("sementes", [])
                     if self.fonte["sigla"] in s["bases"]]
        texto, incluidas, sem_doi = grupo_de_dois(modelo, esperadas)
        if not incluidas:
            raise ProtocoloInvalido(
                G.C_SOND_SEMENTES,
                f"{onde}: nenhuma semente esperada na base tem DOI; o grupo das sementes "
                f"seria vazio", self.fonte["doc"])
        return texto, incluidas, sem_doi

    def _texto_com_grupo(self, ident, escolhida, grupo):
        """Texto da consulta `escolhida` de `ident` com o grupo das sementes antes dos
        filtros. Compõe de novo a consulta única; nas demais (várias consultas ou curada),
        insere o grupo no texto resolvido, antes das cláusulas."""
        combinacoes = [] if self._curada(ident) else self._combinacoes(ident)
        if len(combinacoes) == 1:
            _, _, ancoras, outros = combinacoes[0]
            return self._texto(ancoras, outros, sementes=grupo)
        texto = escolhida["texto"]
        if not self.clausulas:
            return f"{texto} AND {grupo}"
        sufixo = " AND " + " AND ".join(self.clausulas)
        if texto.endswith(sufixo):
            return f"{texto[:-len(sufixo)]} AND {grupo}{sufixo}"
        pos = min((texto.find(x) for x in self.clausulas if x in texto), default=None)
        if pos is None:
            return f"{texto} AND {grupo}"
        return f"{texto[:pos]}{grupo} AND {texto[pos:]}"

    def _parte(self, fid, campo_q):
        """A string de uma faceta numa consulta: a da consulta de campo, se há."""
        if campo_q is not None and campo_q["faceta"] == fid:
            alvo = self.subconjuntos.get(campo_q["string"]) or self.strings[fid]
            forma = self.fonte["composicao"][fid]["forma"]
            return {"fid": fid, "termos": alvo["termos"], "campo": campo_q["campo"],
                    "forma": forma}
        s = self.strings[fid]
        return {"fid": fid, "termos": s["termos"], "campo": s["campo"], "forma": s["forma"]}

    def _curada(self, ident):
        return self.fonte["dado"]["execucao"]["forma"] == "curada" and \
            ident == self.d[G.PAPEL_EXECUTADA]

    def _expressao(self, ident):
        estatuto = self.estatuto(ident)
        if estatuto not in G.ESTATUTOS_COM_BLOCO:
            return {"id": ident, "estatuto": estatuto, "consultas": []}
        if self._curada(ident):
            consultas = [{"id": f"{n}", "rotulo": f"{c['grupo']} — consulta {n}",
                          "texto": c["consulta"], "termos": None, "facetas": c["facetas"]}
                         for n, c in enumerate(self.fonte["dado"]["curadas"], 1)]
            return {"id": ident, "estatuto": estatuto, "consultas": consultas}
        n = ident[len(G.I_EB.prefixo):]
        consultas = []
        for letra, rotulo, ancoras, outros in self._combinacoes(ident):
            consultas += self._particiona(ident, n, letra, rotulo, ancoras, outros)
        return {"id": ident, "estatuto": estatuto, "consultas": consultas}

    def _combinacoes(self, ident):
        """[(letra, rótulo, âncoras, outros)] de uma expressão não curada: uma por consulta
        de campo e alternativa separada, antes da partição pelo teto."""
        ancoras_ids = [g[0] for g in self.d["papeis"]["ancoras"]]
        grupos = self.d["expressoes"][ident]
        campos = self.fonte["dado"].get("consultas_de_campo") or [None]
        separada = self.fonte["dado"]["composicao"]["disjuncao"] == G.DISJUNCAO_SEPARADA
        alternativas = []          # por grupo não âncora: (alternativas, separado?)
        for g in grupos:
            if g[0] in ancoras_ids and len(g) == 1:
                continue
            if separada and len(g) > 1:
                alternativas.append([([x], True) for x in g])
            else:
                alternativas.append([(g, False)])
        combinacoes = list(itertools.product(campos, *alternativas))
        multiplas = len(combinacoes) > 1 or campos != [None]
        saida = []
        for k, (campo_q, *escolhas) in enumerate(combinacoes):
            letra = string.ascii_lowercase[k] if multiplas else ""
            rotulos = [campo_q["rotulo"]] if campo_q else []
            rotulos += [self._rotulo_faceta(self.faceta_de[g[0]]) for g, sep in escolhas if sep]
            rotulo = " × ".join(rotulos)
            escolha = [g for g, _ in escolhas]
            ancoras = [self._parte(self.faceta_de[a], campo_q) for a in ancoras_ids]
            outros = [[self._parte(self.faceta_de[x], campo_q) for x in g] for g in escolha]
            saida.append((letra, rotulo, ancoras, outros))
        return saida

    def _particiona(self, ident, n, letra, rotulo, ancoras, outros):
        """Uma consulta, ou as partes contíguas do maior grupo não âncora até caber no teto."""
        teto = self.fonte["teto"]

        def consulta(ident_c, rot, outros_):
            termos = {}
            for p in ancoras + [x for g in outros_ for x in g]:
                termos.setdefault(p["fid"], [])
                termos[p["fid"]] += [t for t in p["termos"] if t not in termos[p["fid"]]]
            return {"id": ident_c, "rotulo": rot, "texto": self._texto(ancoras, outros_),
                    "termos": termos}
        inteira = consulta(f"{n}{letra}", rotulo, outros)
        if teto is None or len(inteira["texto"]) <= teto:
            return [inteira]
        self._usa("particao", G.USO_DA_CAPACIDADE["particao"])
        if self.fonte["dado"]["execucao"]["forma"] == "unica":
            raise Reprovado(f"{self.fonte['sigla']}: {ident} — consulta "
                            f"{inteira['id'] or ident} com {len(inteira['texto'])} caracteres, "
                            f"acima do teto ({teto}), e `[execucao] forma = \"unica\"`")
        sem_outros = self._texto(ancoras, [])
        if len(sem_outros) > teto or not outros:
            raise Reprovado(f"{self.fonte['sigla']}: {ident} — as âncoras sozinhas têm "
                            f"{len(sem_outros)} caracteres, acima do teto ({teto})")
        # O grupo a partir: o de maior comprimento entre os não âncora.
        gi, xi = max(((i, j) for i, g in enumerate(outros) for j in range(len(g))),
                     key=lambda ij: len(interior(outros[ij[0]][ij[1]]["termos"], "",
                                                 G.FORMA_ENVOLVE, self.aspas)))
        alvo = outros[gi][xi]
        partes, atual = [], []
        for t in alvo["termos"]:
            tentativa = atual + [t]
            mud = [list(g) for g in outros]
            mud[gi][xi] = dict(alvo, termos=tentativa)
            if len(self._texto(ancoras, mud)) <= teto:
                atual = tentativa
                continue
            if not atual:
                raise Reprovado(f"{self.fonte['sigla']}: {ident} — o termo {t!r} sozinho com "
                                f"as demais facetas passa do teto ({teto})")
            partes.append(atual)
            atual = [t]
        partes.append(atual)
        if [t for p in partes for t in p] != alvo["termos"]:
            raise Reprovado(f"{self.fonte['sigla']}: {ident} — a união das partes difere do "
                            f"grupo original")
        saida = []
        letra = letra or "a"
        for k, p in enumerate(partes, 1):
            mud = [list(g) for g in outros]
            mud[gi][xi] = dict(alvo, termos=p)
            rot = f"{rotulo + ', ' if rotulo else ''}parte {k} de {len(partes)}"
            saida.append(consulta(f"{n}{letra}{k}", rot, mud))
        return saida

    # ---- consulta de sondagem por referência
    def resolve(self, sd, k, c):
        """{texto, origem} da consulta `k` da sondagem `sd`: o literal de `texto`, a
        consulta da expressão referida na composição corrente, ou o grupo das sementes
        sozinho, com a transformação declarada. A forma da referência já foi conferida na
        leitura da fonte; aqui se confere o que depende da composição. ProtocoloInvalido
        nomeia sondagem e consulta."""
        doc, onde = self.fonte["doc"], f"{sd}, consulta {k}"
        grupo = incluidas = sem_doi = None
        if c.get("sementes"):
            grupo, incluidas, sem_doi = self._grupo_das_sementes(sd, k)
        if "expressao" not in c:
            if grupo is None:
                return {"texto": c["texto"], "origem": None}
            texto = self._texto([], [], sementes=grupo)
            origem = ["restrição às sementes: " + _ids(incluidas)]
            if sem_doi:
                origem.append("fora do grupo (sem DOI): " + _ids(sem_doi))
            origem.append(f"{_milhar(len(texto))} caracteres")
            self._confere_teto(onde, texto, origem)
            return {"texto": texto, "origem": ", ".join(origem)}
        ident = c["expressao"]
        e = self.expressoes[ident]
        if not e["consultas"]:
            raise ProtocoloInvalido(G.C_SOND_EXPRESSAO, f"{onde}: {ident} não tem bloco nesta "
                                                        f"base (estatuto {e['estatuto']!r})",
                                    doc)
        consultas = e["consultas"]
        ids = [x["id"] for x in consultas]
        sem_prox, metade = bool(c.get("sem_proximidade")), c.get("metade")
        distancia = c.get("distancia")
        restricao = (c.get("restricao") or {}).get("termos")
        transforma = bool(sem_prox or metade or distancia is not None or restricao)
        sel = c.get("consulta")
        if len(consultas) > 1:
            if transforma:
                raise ProtocoloInvalido(G.T_SOND_CONSULTAS, f"{onde}: transformação só em "
                                                            f"expressão de consulta única; "
                                                            f"{ident} tem {len(consultas)} "
                                                            f"consultas {ids}", doc)
            if sel is None:
                raise ProtocoloInvalido(G.C_SOND_CONSULTA, f"{onde}: {ident} tem "
                                                           f"{len(consultas)} consultas {ids}; "
                                                           f"declarar `consulta` com o id ou "
                                                           f"`{G.CONSULTA_MAIS_LONGA}`", doc)
        if sel == G.CONSULTA_MAIS_LONGA:
            # max devolve a primeira entre as de mesmo comprimento: a ordem da §4.
            escolhida = max(consultas, key=lambda x: len(x["texto"]))
        elif sel is None:
            escolhida = consultas[0]
        else:
            escolhida = next((x for x in consultas if x["id"] == sel), None)
            if escolhida is None:
                raise ProtocoloInvalido(G.C_SOND_CONSULTA, f"{onde}: consulta {sel!r} não "
                                                           f"existe em {ident} {ids}", doc)
        texto = escolhida["texto"]
        if transforma:
            texto = self._transformada(ident, onde, sem_prox, metade, distancia, restricao,
                                       grupo)
        elif grupo is not None:
            texto = self._texto_com_grupo(ident, escolhida, grupo)
        origem = [ident]
        if len(consultas) > 1:
            origem.append(f"consulta {escolhida['id']}"
                          + (" (a mais longa)" if sel == G.CONSULTA_MAIS_LONGA else ""))
        if sem_prox:
            origem.append("sem proximidade")
        if distancia is not None:
            origem.append(f"proximidade com distância {distancia}")
        if metade:
            origem.append(f"metade {metade['parte']} de {len(G.METADE_PARTES)} da faceta "
                          f"{metade['faceta']}{_cor(self.fonte, metade['faceta'])}")
        if restricao:
            origem.append("restrição AND com termos " + G.MARCA_FORA_DO_PROTOCOLO + ": "
                          + ", ".join(f"`{t}`" for t in restricao))
        if grupo is not None:
            origem.append("restrição às sementes: " + _ids(incluidas))
            if sem_doi:
                origem.append("fora do grupo (sem DOI): " + _ids(sem_doi))
        origem.append(f"{_milhar(len(texto))} caracteres")
        self._confere_teto(onde, texto, origem)
        return {"texto": texto, "origem": ", ".join(origem)}

    def _confere_teto(self, onde, texto, origem):
        teto = self.fonte["teto"]
        if teto is not None and len(texto) > teto:
            raise ProtocoloInvalido(G.T_SOND_CONSULTAS, f"{onde}: a consulta resolvida "
                                                        f"({', '.join(origem)}) passa do teto "
                                                        f"({teto}); a base a recusaria",
                                    self.fonte["doc"])

    def _transformada(self, ident, onde, sem_prox, metade, distancia=None, restricao=None,
                      sementes=None):
        """Texto da consulta única de `ident` composto com a transformação: as âncoras por
        AND no lugar da proximidade e/ou só uma metade dos termos de uma faceta. Composição,
        não substituição no texto final: o operador ou um termo podem aparecer em mais de um
        lugar. Não particiona: o teto se confere no texto resolvido."""
        doc = self.fonte["doc"]
        combinacoes = [] if self._curada(ident) else self._combinacoes(ident)
        if len(combinacoes) != 1:
            raise ProtocoloInvalido(G.T_SOND_CONSULTAS, f"{onde}: transformação só em "
                                                        f"expressão composta de consulta "
                                                        f"única; {ident} não é", doc)
        _, _, ancoras, outros = combinacoes[0]
        # A transformação que não muda a consulta faria do controle uma cópia do teste.
        if sem_prox and self._texto(ancoras, outros, True) == self._texto(ancoras, outros):
            raise ProtocoloInvalido(G.C_SOND_SEM_PROXIMIDADE, f"{onde}: `sem_proximidade` "
                                                              f"não muda a consulta: {ident} "
                                                              f"não usa proximidade", doc)
        if metade:
            fid, parte = metade["faceta"], metade["parte"]
            todas = ancoras + [x for g in outros for x in g]
            if not any(p["fid"] == fid for p in todas):
                raise ProtocoloInvalido(G.C_SOND_METADE, f"{onde}: `metade` da faceta {fid}, "
                                                         f"que não está em {ident}", doc)

            def corta(p):
                if p["fid"] != fid:
                    return p
                termos = p["termos"]
                if len(termos) < len(G.METADE_PARTES):
                    raise ProtocoloInvalido(G.C_SOND_METADE, f"{onde}: a faceta {fid} tem "
                                                             f"{len(termos)} termo(s) em "
                                                             f"{ident}; não se parte", doc)
                meio = -(-len(termos) // 2)            # a parte 1 leva o termo excedente
                return dict(p, termos=termos[:meio] if parte == 1 else termos[meio:])
            ancoras = [corta(p) for p in ancoras]
            outros = [[corta(x) for x in g] for g in outros]
        if distancia is not None and \
                self._texto(ancoras, outros, distancia=distancia) == self._texto(ancoras, outros):
            raise ProtocoloInvalido(G.C_SOND_DISTANCIA, f"{onde}: `distancia` não muda a "
                                                        f"consulta: {ident} não usa "
                                                        f"proximidade", doc)
        return self._texto(ancoras, outros, sem_prox, distancia, restricao, sementes)

    def consultas_executaveis(self):
        """[(expressão, id da consulta, rótulo, texto)] do que vai à base."""
        return [(e["id"], c["id"], c["rotulo"], c["texto"])
                for e in self.expressoes.values() for c in e["consultas"]]

    def texto_da_expressao(self, ident, sem_proximidade=False):
        """Texto da consulta única de `ident`; com `sem_proximidade`, as âncoras unidas por
        AND no lugar do operador. Expressão sem consulta única reprova: o diagnóstico da
        perda e a expressão de controle de sensibilidade leem uma consulta por nível."""
        e = self.expressoes[ident]
        if len(e["consultas"]) != 1:
            raise Reprovado(f"{self.fonte['sigla']}: {ident} tem {len(e['consultas'])} "
                            f"consultas; o diagnóstico da perda exige consulta única")
        if not sem_proximidade:
            return e["consultas"][0]["texto"]
        return self._transformada(ident, ident, True, None)


def _milhar(n):
    """Inteiro com ponto de milhar: 1.870."""
    return f"{n:,}".replace(",", ".")


# ------------------------------------------------------------------ texto gerado
def _tabela(colunas, linhas, centro=()):
    cab = "| " + " | ".join(colunas) + " |"
    sep = "| " + " | ".join(":---:" if i in centro else ":---" for i in range(len(colunas))) \
        + " |"
    return [cab, sep] + ["| " + " | ".join(x.replace("|", "\\|") for x in l) + " |"
                         for l in linhas]


def _estudo(s):
    return f"{autoria_exibida(s['autores'])} ({s['ano']})"


def _situacao(item):
    texto = G.SITUACAO_TEXTO[item["situacao"]]
    if item.get("citacao"):
        texto += f" ({item['citacao']})"
    if item.get("nota"):
        texto += f"; {item['nota']}"
    return texto


def _sondagem_celula(item):
    if item.get("sondagem"):
        return item["sondagem"]
    if item.get("sem_sondagem"):
        return f"sem sondagem: {item['sem_sondagem']}"
    return "—"


def _cor(fonte, fid):
    cor = fonte["composicao"][fid].get("cor")
    return f" {cor}" if cor else ""


def _facetas_da_expressao(comp, ident):
    fonte, d = comp.fonte, comp.d
    partes = []
    for g in d["expressoes"][ident]:
        nomes = [f"{comp.faceta_de[x]}{' (' + fonte['composicao'][comp.faceta_de[x]]['cor'] + ')' if fonte['composicao'][comp.faceta_de[x]].get('cor') else ''}"
                 for x in g]
        partes.append(nomes[0] if len(nomes) == 1 else "(" + " OR ".join(nomes) + ")")
    return " AND ".join(partes)


def _prosa(fonte, nome):
    texto = fonte["prosa"].get(nome, "").strip("\n")
    if not texto:
        return []
    return [semente_no_texto(texto, fonte["doi_para_id"]), ""]


def variantes_previstas(d, fonte):
    """A subseção "Variantes previstas": orientação geral, grupos por classe e, em revocação
    e precisão, a ordem da escada do protocolo; dentro do degrau, a da declaração."""
    E, T = G.ESQUELETO, G.TEXTO_FIXO
    variantes = fonte["dado"].get("variantes") or []
    if not variantes:
        return []
    ori = d.get("orientacao")
    escada = {x["degrau"]: (k, x) for k, x in enumerate(d.get("escada") or [])}
    L = [E["s6_variantes"], ""]
    if ori:
        L += [T["s6_orientacao"].format(geral=ori["geral"], subsecao=G.S_OBJETIVOS.titulo), ""]
    for classe in G.CLASSES_VARIANTE:
        da_classe = [v for v in variantes if v["classe"] == classe]
        if not da_classe:
            continue
        if classe in G.CLASSES_COM_DEGRAU:
            da_classe.sort(key=lambda v: escada[v["degrau"]][0])
        L += [E["s6_classe"].format(classe=G.CLASSE_TEXTO[classe]), ""]
        for v in da_classe:
            degrau = escada[v["degrau"]][1] if classe in G.CLASSES_COM_DEGRAU else None
            if degrau:
                L.append(E["s6_variante_degrau"].format(
                    degrau=degrau["degrau"], ajuste=degrau["ajuste"].rstrip("."),
                    titulo=v["titulo"]))
            else:
                L.append(E["s6_variante"].format(titulo=v["titulo"]))
            disparo = G.DISPARO_TEXTO[v["disparo"]]
            if v.get("nota_disparo"):
                disparo += T["s6_nota_disparo"].format(nota=v["nota_disparo"].strip())
            L += ["", T["s6_disparo"].format(texto=disparo),
                  T["s6_regra"].format(texto=G.REGRA_DA_CLASSE[classe])]
            if degrau and classe == "precisao" and G.NEGACAO.search(degrau["ajuste"]):
                L.append(T["s6_negacao"])
            L += ["", v["forma"].strip("\n"), ""]
    return L


def _resultado(fonte, sd):
    """O resultado vigente da sondagem `sd` no bloco de resultados da base, ou None."""
    return (fonte.get("resultados") or {}).get(sd)


def _situacoes(fonte):
    situacao = {s["elemento"]: s["situacao"] for s in fonte["dado"]["sintaxe"]}
    situacao.update({r["texto"]: r["situacao"]
                     for r in fonte["dado"].get("regras_de_montagem", [])})
    return situacao


def roteiro_da_sondagem(fonte, comp, sd, com_resultado=False):
    """Linhas do roteiro completo de uma sondagem, `#### SDn — <objetivo>`. A dependência de
    sondagem com resultado registrado vem marcada "(registrada)". O texto de cada consulta
    vem da composição: o literal, ou a consulta da expressão referida, com a origem e o
    número de caracteres na linha que precede o bloco. `com_resultado` acrescenta o
    resultado registrado vigente (só no roteiro impresso por `sondagem executar`)."""
    s = fonte["sondagens"][sd]
    situacao = _situacoes(fonte)
    L = [f"#### {sd} — {s['objetivo']}", ""]
    if s["elementos"]:
        L.append("**Elementos verificados:** " + "; ".join(
            f"{e} ({G.SITUACAO_TEXTO[situacao[e]].strip('*')})" for e in s["elementos"]) + ".")
    if s.get("depende_de"):
        L.append("**Depende de:** " + ", ".join(
            f"{x} (registrada)" if _resultado(fonte, x) else x
            for x in s["depende_de"]) + ".")
    L += ["", "**Pré-requisitos.**", ""] + [f"- {x}" for x in s["pre_requisitos"]] + [""]
    for k, (c, r) in enumerate(zip(s["consultas"], comp.sondagens[sd]), 1):
        origem = f" Texto de {r['origem']}." if r["origem"] else ""
        muda = f" Muda em relação ao controle: {c['muda']}." if c.get("muda") else ""
        L += [f"**Consulta {k} — {c['papel']}**, em {c['onde']}.{origem}{muda}", "",
              "```", r["texto"], "```", ""]
    L += ["**Passos.**", ""] + [f"{k}. {x}" for k, x in enumerate(s["passos"], 1)] + [""]
    L += ["**Observar.**", ""] + [f"- {x}" for x in s["observar"]] + [""]
    L += _tabela(("#", "Resultado", "Conclusão", "Estado"),
                 [(str(k), l["resultado"], l["conclusao"],
                   G.SITUACAO_TEXTO[l["estado"]].strip("*"))
                  for k, l in enumerate(s["leituras"], 1)], centro=(0,)) + [""]
    feitos = _resultado(fonte, sd) if com_resultado else None
    if feitos:
        L += ["**Resultados registrados.**", ""] + [
            f"- ({fonte['bd']}/{feitos.get('id')}) {feitos.get('data_hora')}: leitura "
            f"{feitos.get('leitura')}"] + [""]
    return L


def _linha_registrada(fonte, sd, feitos):
    """(sondagem, objetivo, leitura, conclusão, estado, citação) de uma sondagem com
    resultado registrado vigente (admitido na leitura: leitura declarada, selo que confere)."""
    s = fonte["sondagens"][sd]
    k = feitos["leitura"]
    leitura = s["leituras"][k - 1]
    return (sd, s["objetivo"], str(k), leitura["conclusao"],
            G.SITUACAO_TEXTO[leitura["estado"]].strip("*"), f"({fonte['bd']}/{feitos['id']})")


def sondagens_que_bloqueiam(fonte, comp):
    """Sondagens sem resultado que sustentam capacidade usada pela estratégia, na ordem do
    id, com as capacidades: {SDn: [capacidade]}."""
    saida = {}
    for cap in comp.usadas:
        calc = (fonte.get("capacidades") or {}).get(cap) or {}
        sd = calc.get("sondagem")
        if sd and calc.get("estado") not in G.ESTADOS_APLICAVEIS and not _resultado(fonte, sd):
            saida.setdefault(sd, []).append(cap)
    return dict(sorted(saida.items(), key=lambda x: int(x[0][len(G.I_SD.prefixo):])))


def roteiro(fonte, comp):
    """Linhas da §7: o roteiro completo só das sondagens sem resultado registrado vigente
    que não bloqueiam a base, na ordem de `depende_de` e do id; e a tabela das registradas,
    uma linha por sondagem. A que sustenta capacidade usada sem lastro não entra: a base
    reprova na geração, e o roteiro dela sai por `sondagem executar` ou pela folha de sessão."""
    sondagens = fonte["sondagens"]
    if not sondagens:
        return [G.TEXTO_FIXO["s7_nenhuma"].format(sondagens=fonte["arquivos"]["sondagens"]),
                ""]
    bloqueiam = sondagens_que_bloqueiam(fonte, comp)
    ordem = ordem_das_sondagens(sondagens)
    feitas = {sd: _resultado(fonte, sd) for sd in ordem}
    a_executar = [sd for sd in ordem if not feitas[sd] and sd not in bloqueiam]
    registradas = [sd for sd in ordem if feitas[sd]]
    L = []
    if a_executar:
        L += [G.ESQUELETO["s7_sondagens"], "",
              G.TEXTO_FIXO["s7_seguranca"].format(sigla=fonte["sigla"]), ""]
        for sd in a_executar:
            L += roteiro_da_sondagem(fonte, comp, sd)
    if registradas:
        L += [G.ESQUELETO["s7_registradas"], "",
              G.TEXTO_FIXO["s7_registradas"].format(sigla=fonte["sigla"],
                                                    sondagens=fonte["arquivos"]["sondagens"]),
              ""]
        L += _tabela(G.ESQUELETO["s7_registradas_colunas"],
                     [_linha_registrada(fonte, sd, feitas[sd]) for sd in registradas]) + [""]
    return L


def _capacidades(fonte):
    """Linhas da tabela de capacidades da §1: o estado calculado e o elemento que o sustenta,
    com a sondagem dele."""
    return [(cap, c["estado"], c["elemento"], c.get("sondagem") or "—")
            for cap, c in (fonte.get("capacidades") or {}).items()]


def texto_procedimento(ctx, d, fonte, comp):
    """O procedimento inteiro, como texto, nas sete seções da gramática."""
    E, T, dado = G.ESQUELETO, G.TEXTO_FIXO, fonte["dado"]
    sigla, executada, controle = fonte["sigla"], d[G.PAPEL_EXECUTADA], d[G.PAPEL_CONTROLE]
    L = [E["titulo"].format(nome=fonte["nome"]), "",
         T["aviso"].format(sigla=sigla, fonte=f"{fonte['pasta']}/"), ""]

    # §1 — estado de verificação da sintaxe e capacidades
    L += [E["s1"], ""]
    L += _tabela(E["s1_colunas"], [(s["elemento"], s["categoria"], _situacao(s),
                                    s.get("fonte") or "—", _sondagem_celula(s))
                                   for s in dado["sintaxe"]]) + [""]
    L += _prosa(fonte, "notas_sintaxe")
    L += [E["s1_capacidades"], ""]
    capacidades = _capacidades(fonte)
    L += (_tabela(E["s1_capacidades_colunas"], capacidades) if capacidades
          else ["Nenhuma capacidade declarada."]) + [""]
    L += [E["separador"], ""]

    # §2 — critérios de elegibilidade e sua implementação
    L += [E["s2"], ""]
    L += _tabela(E["s2_colunas"], [(c["rotulo"], " / ".join(c["ids"]),
                                    G.DESTINO_TEXTO[c["destino"]], c["como"])
                                   for c in dado["criterios"]], centro=(1,)) + [""]
    L += [E["separador"], ""]

    # §3 — strings por faceta e declaração de cobertura
    mapa = " · ".join(f"**{f['id']}**{_cor(fonte, f['id'])}" for f in d["facetas"])
    L += [E["s3"], "", T["s3_intro"].format(mapa=mapa), "", E["s3_declaracao"], "",
          T["s3_declaracao"].format(estrategia=fonte["arquivos"]["estrategia"]), ""]
    cob = dado["cobertura"]
    plural = cob["plural"] if isinstance(cob["plural"], str) else \
        "; ".join(f"{i}: {v}" for i, v in cob["plural"].items())
    derivacoes = cob.get("derivacoes") or []
    L += _tabela(("Parâmetro", "Valor"), [
        ("idiomas", "; ".join(f"{fid}: {', '.join(v)}" for fid, v in cob["idiomas"].items())),
        ("plural", plural),
        ("teto de caracteres", str(cob["teto"])),
        ("derivações", " e ".join(derivacoes) if derivacoes else "nenhuma")]) + [""]
    if dado.get("reducao"):
        L += [T["s3_reducao"], ""]
        L += _tabela(("Faceta", "Termo fora da string", "Motivo"),
                     [(r["faceta"], r["termo"], r["motivo"]) for r in dado["reducao"]]) + [""]
    ancoras = set(d["ancoras"])
    for f in d["facetas"]:
        fid = f["id"]
        s = comp.strings[fid]
        n = s["id"][len(G.I_STR.prefixo):]
        extra = " — **âncora obrigatória**" if fid in ancoras else ""
        radical = f" — forma radical: {s['rotulo']}" if s.get("radical") else ""
        L += [f"### `{s['id']}` — string `#{n}` —{_cor(fonte, fid)} {fid} — {f['nome']}"
              f"{radical}{extra}", "", "```",
              grupo(s["termos"], s["campo"], s["forma"], comp.aspas), "```", ""]
        for sub in (x for x in comp.subconjuntos.values() if x["faceta"] == fid):
            m = sub["id"][len(G.I_STR.prefixo):]
            L += [f"### `{sub['id']}` — string `#{m}` —{_cor(fonte, fid)} {fid} — "
                  f"{sub['rotulo']}", "", "```",
                  grupo(sub["termos"], sub["campo"], sub["forma"], comp.aspas), "```", ""]
    L += [E["separador"], ""]

    # §4 — expressões e consultas operacionais
    L += [E["s4"], "", "```"]
    linhas = []
    for ident, grupos in sorted(d["expressoes"].items(), key=lambda x: int(x[0][2:])):
        partes = [f"#{g[0][3:]}" if len(g) == 1 else
                  "(" + " OR ".join(f"#{x[3:]}" for x in g) + ")" for g in grupos]
        linhas.append((f"{ident} = {' AND '.join(partes)}",
                       G.ESTATUTO_PAPEL.get(G.PAPEL_EXECUTADA if ident == executada else
                                            G.PAPEL_CONTROLE if ident == controle else "", "")))
    largura = max(len(a) for a, _ in linhas) + 5
    L += [(a.ljust(largura) + b).rstrip() for a, b in linhas] + ["```", ""]
    por_estatuto = {}
    for e in comp.expressoes.values():
        por_estatuto.setdefault(e["estatuto"], []).append(e["id"])
    L += _tabela(("Expressão", "Execução"),
                 [(", ".join(f"**{x}**" for x in sorted(por_estatuto[k],
                                                        key=lambda y: int(y[2:]))),
                   G.EXECUCAO_TEXTO[k]) for k in G.ESTATUTOS if k in por_estatuto]) + [""]
    if dado.get("regras_de_montagem"):
        L += [E["s4_montagem"], ""]
        L += _tabela(("Regra", "Situação", "Sondagem"),
                     [(r["texto"], _situacao(r), _sondagem_celula(r))
                      for r in dado["regras_de_montagem"]]) + [""]
    if fonte["prosa"].get("estrategia_de_proximidade"):
        L += [E["s4_proximidade"], ""] + _prosa(fonte, "estrategia_de_proximidade")
    titulos = {e["id"]: e["titulo"] for e in dado["execucao"]["expressoes"]}
    for ident in sorted(comp.expressoes, key=lambda x: int(x[2:])):
        e = comp.expressoes[ident]
        L += [f"### {ident} ({titulos[ident]})", "",
              f"*{G.ESTATUTO_FRASE[e['estatuto']]}* **Facetas:** "
              f"{_facetas_da_expressao(comp, ident)}", ""]
        unica = len(e["consultas"]) == 1 and e["consultas"][0]["id"].isdigit()
        for c in e["consultas"]:
            if not unica:
                L += [f"**Consulta {c['id']} — {c['rotulo']}**", ""]
            L += ["```", c["texto"], "```", ""]
    L += [E["separador"], ""]

    # §5 — conjunto-semente e procedimento de recuperação das sementes
    obs = {_doi.normaliza(s["doi"]): s["observacao"] for s in dado.get("sementes", [])
           if s.get("doi")}
    L += [E["s5"], "", T["s5_intro"], ""]
    L += _tabela(("#", "Estudo", "DOI ou identificador", "Observação"),
                 [(s["id"], _estudo(s), f"`{s['doi']}`" if s.get("doi") else "—",
                   obs.get(_doi.normaliza(s.get("doi")), "—"))
                  for s in d["sementes"] if sigla in s["bases"]],
                 centro=(0,)) + [""]
    L += [T["s5_procedimento"].format(executada=executada), "", T["s5_limiar"], ""]
    L += _prosa(fonte, "notas_sementes")
    L += [E["separador"], ""]

    # §6 — instruções de execução, exportação, registro, variantes e ressalvas
    L += [E["s6"], ""]
    L.append(f"{G.LINHA_EXECUCAO} {G.FORMA_EXECUCAO_TEXTO[dado['execucao']['forma']]}")
    if "fidelidade" in por_estatuto:
        L.append(T["fidelidade"].format(expressoes="/".join(por_estatuto["fidelidade"])))
    if comp.estatuto(controle) == G.PAPEL_CONTROLE:
        L.append(T["sensibilidade"].format(controle=controle, executada=executada))
    L.append(T["retorno_zero"].format(controle=controle, executada=executada))
    L.append("")
    L += _prosa(fonte, "notas_execucao")
    L += [E["s6_como"], ""] + _prosa(fonte, "como_executar")
    L += variantes_previstas(d, fonte)
    if dado.get("ressalvas"):
        L += [E["s6_ressalvas"], ""]
        L += [f"{k}. {r}" for k, r in enumerate(dado["ressalvas"], 1)] + [""]
    L += [E["separador"], ""]

    # §7 — sondagens pendentes e registradas
    L += [E["s7"], ""]
    L += roteiro(fonte, comp)
    return "\n".join(L).rstrip("\n") + "\n"


# --------------------------------------------------------------------- geração
def composicao_da_base(ctx, d, sigla, flexao=True, lastro=True):
    """(fonte, composição) da base; a flexão indecidível reprova nomeando a base, e, com
    `lastro`, a capacidade usada sem lastro. ProtocoloInvalido ou Reprovado sobem.

    Com `lastro` e memo no contexto, a composição é a de `base_derivada`, pela mesma chave de
    conteúdo: o portão compõe cada base uma vez para o derivado e para a igualdade."""
    if lastro and getattr(ctx, "memo", None) is not None:
        from .derivado import base_derivada                         # noqa: PLC0415
        base = base_derivada(ctx, d, sigla, flexao=flexao)
        fonte, comp = base["fonte"], base["comp"]
    else:
        fonte = le_fonte(ctx, d, sigla)
        comp = Composicao(ctx, d, fonte, flexao=flexao, lastro=lastro)
    if comp.indecidiveis:
        raise Reprovado(f"{sigla}: flexão indecidível — " + "; ".join(
            f"{e.termo!r} ({e.idioma}): {e.motivo}" for e in comp.indecidiveis)
            + f"; declarar a contagem em `{ctx.config.valor('protocolo.termos')}`")
    return fonte, comp


def gera_base(ctx, d, sigla, flexao=True):
    """(fonte, composição, texto) da base; ProtocoloInvalido ou Reprovado sobem. Os
    resultados das sondagens vêm do bloco de resultados da própria base."""
    fonte, comp = composicao_da_base(ctx, d, sigla, flexao=flexao)
    return fonte, comp, texto_procedimento(ctx, d, fonte, comp)


def secao_de(linhas, idx):
    """O título de seção (`## …`) que contém a linha `idx`."""
    for i in range(idx, -1, -1):
        if i < len(linhas) and linhas[i].startswith("## "):
            return linhas[i][3:]
    return "início"


def diferenca(atual, novo):
    """Linhas legíveis da diferença, agrupadas por seção, com os termos a acrescentar e a
    retirar em cada bloco."""
    a, b = (atual or "").splitlines(), novo.splitlines()
    saida, ultima = [], None
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        sec = secao_de(b, j1) if j1 < len(b) else secao_de(a, i1)
        if sec != ultima:
            saida.append(f"  [§ {sec}]")
            ultima = sec
        velhas, novas = a[i1:i2], b[j1:j2]
        if len(velhas) == len(novas) == 1 and " OR " in velhas[0] + novas[0]:
            # O termo de campo (`campo:"locução"`) é uma unidade: partido nas aspas, um
            # pedaço já presente noutro termo esconderia o acréscimo ou a retirada.
            termo = r'[^\s()"]*"[^"]*"|[^\s()"]+'
            ta = set(re.findall(termo, velhas[0]))
            tb = set(re.findall(termo, novas[0]))
            mais, menos = sorted(tb - ta), sorted(ta - tb)
            saida.append(f"    bloco na linha {j1 + 1}: +{len(mais)} −{len(menos)} "
                         f"{('acrescenta ' + ', '.join(mais[:12])) if mais else ''}"
                         f"{' ; retira ' + ', '.join(menos[:12]) if menos else ''}")
            continue
        for x in velhas:
            saida.append(f"    - {x[:150]}")
        for x in novas:
            saida.append(f"    + {x[:150]}")
    return saida


def primeira_divergente(atual, novo):
    a, b = (atual or "").splitlines(), novo.splitlines()
    for k, (x, y) in enumerate(itertools.zip_longest(a, b), 1):
        if x != y:
            return k, x, y
    return None


def problemas_igualdade(ctx, d):
    """[(sigla, texto)] do procedimento gravado que difere da geração ou não existe. A base
    cuja fonte não se lê não entra aqui: já reprova pela leitura."""
    saida = []
    for b in d["bases"]:
        sigla = b["sigla"]
        try:
            _, _, novo = gera_base(ctx, d, sigla)
        except (ProtocoloInvalido, Reprovado):
            continue
        atual = ctx.procedimento(sigla, b["procedimento"])
        correcao = f"`python3 -m rsl base gerar {sigla} --gravar`"
        if atual is None:
            saida.append((sigla, f"procedimento de busca {b['procedimento']} não existe; gerar com "
                                 f"{correcao}"))
            continue
        div = primeira_divergente(atual, novo)
        if div:
            k, x, _ = div
            saida.append((sigla, f"procedimento de busca {b['procedimento']} difere da geração a "
                                 f"partir da linha {k} ({(x or '')[:70]!r}); o procedimento "
                                 f"é saída — corrigir na fonte e gerar com {correcao}"))
    return saida


def _ensaio_flexoes(comp):
    linhas = []
    por = {}
    for fid, termo, forma, origem, idioma in comp.flexoes:
        por.setdefault((fid, idioma), []).append(f"{forma} ({origem})")
    for (fid, idioma), fs in sorted(por.items()):
        linhas.append(f"  formas de número em {fid}, {idioma}: {', '.join(fs)}")
    return linhas


def _ensaio_derivacoes(comp):
    """Variantes do engine que entraram na string da base, com a classe e a origem."""
    linhas = []
    por = {}
    for fid, termo, classe, origem, estado in comp.derivacoes:
        por.setdefault(fid, []).append(f"{termo} ({classe}: {origem}; {estado})")
    for fid, vs in sorted(por.items()):
        linhas.append(f"  variantes do engine em {fid}: {', '.join(vs)}")
    return linhas


def releitura(ctx):
    """Contexto que relê do disco o que não é cópia em memória (o autoteste injeta a
    mudança da fonte entre a leitura e a gravação por aqui)."""
    return ctx.com_procedimentos({})


def gera(ctx, siglas=None, gravar=False, saida=print):
    """Ensaio (diferença) ou gravação dos procedimentos. Devolve o código de saída."""
    d = ctx.protocolo()
    todas = [b["sigla"] for b in d["bases"]]
    siglas = siglas or todas
    codigo = Saida.OK
    for sigla in siglas:
        b = next(x for x in d["bases"] if x["sigla"] == sigla)
        saida(f"== {sigla} ({b['procedimento']})")
        base_ctx = ctx
        texto_est, acoes = plano_da_base(ctx, d, sigla)
        if acoes:
            for acao in acoes:
                saida(sincronia_linha(acao, sigla))
            if texto_est is not None:
                base_ctx = com_estrategia(ctx, sigla, texto_est)
                if not gravar:
                    saida("  Ensaio: a sincronia das listas da estratégia não foi gravada.")
                    codigo = mais_grave(codigo, Saida.REPROVADO)
        try:
            fonte, comp, novo = gera_base(base_ctx, d, sigla)
        except (ProtocoloInvalido, Reprovado) as e:
            saida(f"  {e}")
            saida("  Nada foi gravado para esta base.")
            codigo = mais_grave(codigo, e.codigo)
            continue
        for linha in _ensaio_derivacoes(comp):
            saida(linha)
        for linha in _ensaio_flexoes(comp):
            saida(linha)
        caminho = RAIZ / b["procedimento"]
        atual = ctx.procedimento(sigla, b["procedimento"])
        if atual == novo:
            saida("  Sem diferença: o procedimento gravado é o gerado.")
            continue
        for linha in diferenca(atual, novo):
            saida(linha)
        if not gravar:
            saida("  Ensaio: nada foi gravado.")
            codigo = mais_grave(codigo, Saida.REPROVADO)
            continue
        # Relê as fontes imediatamente antes de gravar: fonte que mudou recusa a gravação. A
        # sincronia das listas, quando há, é refeita sobre o disco e é gravada antes do
        # procedimento, só nos trechos afetados.
        texto_de_novo, _ = plano_da_base(releitura(ctx), d, sigla)
        if texto_est is not None and texto_de_novo != texto_est:
            saida("  Gravação recusada: a fonte mudou durante a execução. Nada foi gravado.")
            codigo = Saida.REPROVADO
            continue
        _, _, de_novo = gera_base(
            com_estrategia(releitura(ctx), sigla, texto_de_novo)
            if texto_de_novo is not None else releitura(ctx), d, sigla)
        if de_novo != novo:
            saida("  Gravação recusada: a fonte mudou durante a execução. Nada foi gravado.")
            codigo = Saida.REPROVADO
            continue
        if texto_est is not None:
            alvo = RAIZ / ctx.config.arquivo_da_base(sigla, "estrategia")
            grava_atomico(alvo, texto_est)
            saida(f"  Gravado: {ctx.config.arquivo_da_base(sigla, 'estrategia')} (sincronia "
                  f"das listas).")
        os.makedirs(caminho.parent, exist_ok=True)
        grava_atomico(caminho, novo)
        relido = caminho.read_text(encoding="utf-8")
        if relido != novo:
            raise Reprovado(f"{sigla}: o arquivo relido difere do gerado")
        saida(f"  Gravado: {b['procedimento']}.")
    return codigo


def imprime_sondagem(ctx, sigla, sd, saida=print):
    """O roteiro completo da sondagem `sd` da base, com o resultado vigente; nada se grava.
    Sondagem inexistente no roteiro da base sai com USO. A base bloqueada por capacidade sem
    lastro também imprime: é o roteiro que a desbloqueia."""
    d = ctx.protocolo()
    b = next(x for x in d["bases"] if x["sigla"] == sigla)
    fonte, comp = composicao_da_base(ctx, d, sigla, lastro=False)
    if sd not in fonte["sondagens"]:
        raise Uso(f"sondagem {sd!r} não existe no roteiro de {b['id']} {sigla!r} "
                  f"({sorted(fonte['sondagens'], key=lambda x: int(x[2:]))})")
    for linha in roteiro_da_sondagem(fonte, comp, sd, com_resultado=True):
        saida(linha)
    return Saida.OK


def cmd_gerar(ctx, a):
    d = ctx.protocolo()
    todas = [b["sigla"] for b in d["bases"]]
    if a.sigla and a.sigla not in todas:
        raise Uso(f"base {a.sigla!r} não consta da tabela de bases do protocolo ({todas})")
    return gera(ctx, [a.sigla] if a.sigla else None, gravar=a.gravar)


# ----------------------------------------------------------------------- início
def _toml_texto(v):
    return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def textos_inicio(d, sigla):
    """{papel: texto} dos três arquivos editáveis da pasta de uma base nova, pelos modelos
    da gramática: o derivável do protocolo, do quadro e do arquivo de sementes preenchido, o
    resto com a marca PENDENTE."""
    b = next(x for x in d["bases"] if x["sigla"] == sigla)
    P = _toml_texto(G.PENDENTE)
    sintaxe = "\n".join(
        f"[[sintaxe]]\nelemento = {_toml_texto(c)}\ncategoria = {_toml_texto(c)}\n"
        f"sondagem = {P}\n" for c in G.CATEGORIAS)
    capacidades = "\n".join(f"[adaptador.{c}]\nelemento = {P}\n"
                            for c in G.CAPACIDADES)
    criterios = []
    for c in d["criterios"]:
        criterios.append(f"[[criterios]]\nids = [{_toml_texto(c['id'])}]\n"
                         f"rotulo = {_toml_texto(c['dimensao'] + ' — ' + c['acao'])}\n"
                         f"destino = {P}\ncomo = {P}\n")
    idiomas = "\n".join(f"{f['id']} = [{', '.join(_toml_texto(i) for i in d['idiomas'])}]"
                        for f in d["facetas"])
    composicao = "\n".join(f"[[composicao.facetas]]\nfaceta = {_toml_texto(f['id'])}\n"
                           f"campo = {P}\nforma = {P}\n" for f in d["facetas"])
    expressoes = "\n".join(f"[[execucao.expressoes]]\nid = {_toml_texto(e)}\ntitulo = {P}\n"
                           for e in sorted(d["expressoes"], key=lambda x: int(x[2:])))
    sementes = "\n".join(f"[[sementes]]\ndoi = {_toml_texto(s['doi'])}\nobservacao = \"—\"\n"
                         for s in d["sementes"] if sigla in s["bases"])
    comum = {"nome": b["nome"], "bd": b["id"], "sigla": sigla, "pendente": G.PENDENTE}
    return {papel: G.MODELOS_INICIO[papel].format(
        natureza=G.NATUREZA_INICIO[papel], arquivo=G.arquivo(papel), sintaxe=sintaxe,
        capacidades=capacidades, criterios="\n".join(criterios), idiomas=idiomas,
        composicao=composicao, expressoes=expressoes, sementes=sementes, **comum)
        for papel in G.ARQUIVOS_EDITAVEIS}


def _base_no_protocolo(d, sigla):
    """Base nova é decisão de escopo: `iniciar` só aceita sigla da tabela de bases."""
    todas = [b["sigla"] for b in d["bases"]]
    if sigla not in todas:
        raise Uso(f"base {sigla!r} não consta da tabela de bases do protocolo ({todas}): base "
                  f"nova é decisão de escopo e precisa primeiro ser registrada no protocolo")


def _fonte_inexistente(ctx, sigla, pasta):
    """`iniciar` não sobrescreve a pasta da base que já existe."""
    if pasta.exists():
        raise Uso(f"a pasta da base {ctx.config.busca(sigla)}/ já existe; nada foi gravado")


def cria_pasta_atomica(pasta, textos):
    """Cria `pasta` com os arquivos `{nome: texto}` de uma vez: grava numa pasta temporária
    ao lado e a renomeia, de modo que a pasta não existe pela metade."""
    import shutil                                                   # noqa: PLC0415
    import tempfile                                                 # noqa: PLC0415
    pasta.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f".{pasta.name}-", dir=pasta.parent))
    try:
        for nome, texto in textos.items():
            (tmp / nome).write_text(texto, encoding="utf-8")
        os.rename(tmp, pasta)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def inicia(ctx, sigla, saida=print):
    d = ctx.protocolo()
    _base_no_protocolo(d, sigla)
    pasta = RAIZ / ctx.config.busca(sigla)
    _fonte_inexistente(ctx, sigla, pasta)
    cria_pasta_atomica(pasta, {G.arquivo(papel): texto
                               for papel, texto in textos_inicio(d, sigla).items()})
    saida(f"Criada a pasta da base {ctx.config.busca(sigla)}/, com "
          f"{', '.join(G.arquivo(p) for p in G.ARQUIVOS_EDITAVEIS)}; o "
          f"{G.arquivo('procedimento')} sai de `python3 -m rsl base gerar {sigla} "
          f"--gravar`. Os campos {G.PENDENTE} são a lista de trabalho; a base fica reprovada "
          f"até não restar nenhum (`python3 -m rsl documentos validar`).")
    return Saida.OK


def cmd_iniciar(ctx, a):
    return inicia(ctx, a.sigla)
