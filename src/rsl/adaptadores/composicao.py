"""Composição dos blocos de uma base: a expressão vira consulta.

`Composicao` lê a fonte da base e o protocolo e devolve, além do texto, a estrutura (termos
de cada faceta em cada consulta): é dela que as conferências de cobertura leem, sem
reconhecer campo nem filtro pelo texto.
"""

import itertools
import re
import string

from .. import achados
from ..dominio.controle_terminologico import LINHAS, MARCADOR_DOI
from ..dominio.expressoes import (I_EB, PAPEL_CONTROLE, PAPEL_EXECUTADA, exclusao_de)
from . import esquema as A
from ..erros import ProtocoloInvalido, Reprovado
from ..dominio.termos import (FACETA_EXCLUIDOS, Indecidivel, formas, formas_de_numero,
                              le_excecoes)
from ..geracao import idiomas_do_termo, nucleo, string_generica
from .capacidades import _exige_capacidade, mensagem_sem_lastro, sem_lastro

def vigentes(fonte, d, fid):
    """Termos da STR da faceta nos idiomas que a fonte declara, em todas as linhas do QT, na
    ordem da STR, menos a redução declarada."""
    cob = fonte["dado"]["cobertura"]
    idiomas = cob["idiomas"].get(fid, [])
    f = next(x for x in d["tabelas"] if x["id"] == fid)
    admitidos = {t for i in idiomas for c in LINHAS for t in f["linhas"][i][c]}
    reduzidos = {r["termo"] for r in fonte["dado"].get("reducao", []) if r["faceta"] == fid}
    return [t for t in nucleo(d, fid) if t in admitidos and t not in reduzidos]


def flexiona(fonte, d, fid, termos, excecoes, flexao=True):
    """(termos com as formas de número logo depois de cada um, [(termo, forma, origem,
    idioma)], [Indecidivel]). Só nos idiomas da faceta com plural explícito."""
    idioma_de = idiomas_do_termo(d, fid)
    if fid == FACETA_EXCLUIDOS:
        da_faceta = list(fonte.get("idiomas_base") or [])
        base = list(idioma_de)
    else:
        da_faceta = fonte["dado"]["cobertura"]["idiomas"].get(fid, [])
        base = list(nucleo(d, fid))
    # Forma de número de outro termo da STR da faceta (`thesauri` de `thesaurus`) não se
    # flexiona de novo, ainda que o bloco (um subconjunto) traga só ela.
    ja_flexionados = formas_de_numero(base + list(termos),
                                      lambda x: idioma_de.get(x, []), excecoes)
    saida, flexoes, indecidiveis = [], [], []
    for t in termos:
        if t not in saida:
            saida.append(t)
        if not flexao or t in ja_flexionados:
            continue
        for i in idioma_de.get(t, []):
            if i not in da_faceta or fonte["plural"].get(i) != A.PLURAL_EXPLICITO:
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
    if aspas == A.ASPAS_TODO_TERMO or re.search(r"[\s-]", termo):
        return f'"{termo}"'
    return termo


def interior(termos, campo, forma, aspas):
    """Os termos ligados por OR, com o campo em cada um quando a forma é `prefixa`."""
    pre = campo if forma == A.FORMA_PREFIXA else ""
    return " OR ".join(pre + literal(t, aspas) for t in termos)


def grupo(termos, campo, forma, aspas):
    dentro = interior(termos, campo, forma, aspas)
    return f"{campo}({dentro})" if forma == A.FORMA_ENVOLVE else f"({dentro})"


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
    texto = "(" + " OR ".join(modelo.replace(MARCADOR_DOI, str(s["doi"]).strip())
                              for s in incluidas) + ")"
    return texto, incluidas, sem_doi


# ------------------------------------------------------------------ composição
def _acao_estrategia(cfg, sigla, ident, ponto):
    """Ação corretiva de uma composição inválida da base: corrige a estratégia e regenera."""
    return (f"corrigir a estratégia da base {sigla} em "
            f"`{achados._estrategia(cfg, [sigla])}` no ponto de {ident} ({ponto}) e executar "
            f"`{achados.CMD} buscas gerar --base {sigla} --gravar`")


class Composicao:
    """Os blocos da base: strings da §3 e consultas de cada expressão, com a estrutura."""

    def __init__(self, ctx, d, fonte, flexao=True, lastro=True):
        """Com `lastro` (o padrão), a estratégia que usa capacidade sem lastro reprova a base;
        sem ele, as faltas ficam em `sem_lastro`, para o roteiro e o registro das sondagens
        de uma base ainda bloqueada."""
        self.d, self.fonte = d, fonte
        self.cfg = ctx.config
        self.sem_lastro = []
        self.usadas = {}           # capacidade → uso na estratégia
        self.excecoes = le_excecoes(ctx)
        self.aspas = fonte["dado"]["composicao"]["aspas"]
        self.adaptador = fonte["dado"].get("adaptador") or {}
        self.classes = set(fonte["dado"]["cobertura"].get("derivacoes") or [])
        self.lastro = lastro
        self.negacao = fonte.get("negacao")
        self.exclusao = exclusao_de(d)
        self.derivacoes = []
        self.flexoes, self.indecidiveis, self.problemas = [], [], []
        self.faceta_de = {s["id"]: fid for fid, s in d["strings"].items()
                          if fid != FACETA_EXCLUIDOS}
        self.strings = {}          # fid → {"id", "termos", "campo", "forma"}
        self.exclusao_termos = []
        if self.exclusao:
            termos, flex, indec = self._termos_da_faceta(FACETA_EXCLUIDOS, flexao)
            self.exclusao_termos = termos
            self.flexoes += [(FACETA_EXCLUIDOS,) + x for x in flex]
            self.indecidiveis += indec
        self._verifica_capacidades()
        radical = {r["faceta"]: r for r in fonte["dado"].get("radical", [])}
        for fid in d["strings"]:
            if fid == FACETA_EXCLUIDOS:
                continue
            comp = fonte["composicao"][fid]
            if fid in radical:
                r = radical[fid]
                self.strings[fid] = {"id": r["id"], "termos": list(r["termos"]),
                                     "campo": r["campo"], "forma": A.FORMA_PREFIXA
                                     if r["campo"] and comp["forma"] == A.FORMA_PREFIXA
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
                flexao and A.DERIVACAO_MORFOLOGIA in self.classes)
            self.flexoes += [(s["faceta"],) + x for x in flex]
            self.indecidiveis += indec
            forma = fonte["composicao"][s["faceta"]]["forma"]
            self.subconjuntos[s["id"]] = {"id": s["id"], "faceta": s["faceta"],
                                          "termos": termos, "campo": s["campo"],
                                          "forma": forma, "rotulo": s["rotulo"]}
        self.clausulas = [c["clausula"] for c in fonte["dado"]["criterios"]
                          if c["destino"] == A.DESTINO_CONSULTA]
        if self.clausulas:
            self._usa("filtros", A.USO_DA_CAPACIDADE["filtros"])
        self.expressoes = {e["id"]: self._expressao(e["id"])
                           for e in fonte["dado"]["execucao"]["expressoes"]}
        # Consultas de sondagem resolvidas: toda geração e todo registro passam por aqui, e
        # a referência inválida reprova antes de chegar ao roteiro.
        self.sondagens = {sd: [self.resolve(sd, k, c) for k, c in enumerate(s["consultas"], 1)]
                          for sd, s in fonte["sondagens"].items()}
        if lastro and self.sem_lastro:
            nome = self.sem_lastro[0][0]
            raise ProtocoloInvalido(A.T_ADAPTADOR_CAPACIDADES.get(nome, A.T_ADAPTADOR),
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
        if fid == FACETA_EXCLUIDOS:
            termos = list(idiomas_do_termo(self.d, fid))
            if A.DERIVACAO_MORFOLOGIA not in self.classes:
                return termos, [], []
            return flexiona(self.fonte, self.d, fid, termos, self.excecoes, flexao)
        vigentes_ = vigentes(self.fonte, self.d, fid)
        permitidos = set(vigentes_)
        idiomas_faceta = self.fonte["dado"]["cobertura"]["idiomas"].get(fid, [])
        originais_str = set(nucleo(self.d, fid))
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
        if A.DERIVACAO_MORFOLOGIA not in self.classes:
            return termos, [], []
        return flexiona(self.fonte, self.d, fid, termos, self.excecoes, flexao)

    def _verifica_capacidades(self):
        """Aplica só o que a fonte declara: a capacidade usada tem de estar medida ou
        documentada. O uso de cada campo da estratégia por capacidade é o da gramática."""
        dado = self.fonte["dado"]
        U = A.USO_DA_CAPACIDADE
        campos = [c["campo"] for c in self.fonte["composicao"].values() if c["campo"]]
        campos += [q["campo"] for q in dado.get("consultas_de_campo", []) if q["campo"]]
        campos += [s["campo"] for s in dado.get("subconjuntos", []) if s["campo"]]
        campos += [r["campo"] for r in dado.get("radical", []) if r["campo"]]
        if self.negacao and self.negacao.get("campo"):
            campos.append(self.negacao["campo"])
        if campos:
            self._usa("campo", U["campo"])
        termos = [t for fid_ in self.d["strings"] if fid_ != FACETA_EXCLUIDOS
                  for t in nucleo(self.d, fid_)]
        termos += [t for s in dado.get("subconjuntos", []) for t in s["termos"]]
        termos += [t for r in dado.get("radical", []) for t in r["termos"]]
        termos += list(self.exclusao_termos)
        if self.aspas == A.ASPAS_TODO_TERMO or any(re.search(r"[\s-]", t) for t in termos):
            self._usa("frase", U["frase"])
        if any("*" in t for t in termos) or any("*" in c["consulta"]
                                                for c in dado.get("curadas", [])):
            self._usa("truncamento", U["truncamento"])
        if any(v == A.PLURAL_EXPLICITO for v in self.fonte["plural"].values()):
            self._usa("numero", U["numero"])
        if any("descriptor" in c["campo"].lower() for c in self.fonte["composicao"].values()):
            self._usa("vocabulario_controlado", U["vocabulario_controlado"])
        if dado["execucao"]["expressoes"]:
            self._usa("execucao", U["execucao"])
        if dado["execucao"]["forma"] == "particionada":
            self._usa("particao", U["particao"])
        if self.exclusao:
            self._usa("negacao", U["negacao"])
            if self.lastro:
                falta = sem_lastro(self.fonte, "negacao", U["negacao"])
                if falta is not None:
                    detalhe = (f"{self.fonte['sigla']}: "
                               f"{mensagem_sem_lastro([falta], self.fonte['sigla'])}")
                elif self.negacao is None:
                    detalhe = (f"{self.fonte['sigla']}: falta `[composicao] negacao`; a "
                               f"negação da base {self.fonte['sigla']} deve ser declarada e "
                               f"verificada na fonte oficial ou por sondagem")
                else:
                    detalhe = None
                if detalhe:
                    raise Reprovado(detalhe, acao=self._acao_negacao())

    def _acao_negacao(self):
        sigla = self.fonte["sigla"]
        return (f"corrigir a estratégia da base {sigla} em "
                f"`{achados._estrategia(self.cfg, [sigla])}`: a negação deve ser declarada "
                f"em `[composicao] negacao` e no `[[sintaxe]]` de categoria `negacao` e "
                f"verificada na fonte oficial ou por sondagem; executar "
                f"`{achados.CMD} buscas gerar --base {sigla} --gravar`")

    # ---- estatuto e rótulos
    def estatuto(self, ident):
        declarado = next(e.get("estatuto") for e in self.fonte["dado"]["execucao"]["expressoes"]
                         if e["id"] == ident)
        if declarado:
            return declarado
        p = self.d["papeis"]
        if ident == p[PAPEL_EXECUTADA]:
            return PAPEL_EXECUTADA
        if ident == p[PAPEL_CONTROLE]:
            return PAPEL_CONTROLE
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
        if a["forma"] != A.FORMA_ENVOLVE or (a["campo"], a["forma"]) != (b["campo"], b["forma"]):
            raise ProtocoloInvalido(A.D_PROXIMIDADE, "proximidade entre âncoras exige as duas "
                                                     "no mesmo campo, na forma `envolve`",
                                    self.fonte["doc"])
        op = "AND" if sem_proximidade else \
            f"{prox['operador']}/{prox['distancia'] if distancia is None else distancia}"
        ia = interior(a["termos"], "", A.FORMA_ENVOLVE, self.aspas)
        ib = interior(b["termos"], "", A.FORMA_ENVOLVE, self.aspas)
        return [f"{a['campo']}(({ia}) {op} ({ib}))"]

    def _texto(self, ancoras, outros, sem_proximidade=False, distancia=None, restricao=None,
               sementes=None, sem_exclusao=False):
        """Texto de uma consulta: âncoras, demais grupos e cláusulas de filtro. `restricao`
        (termos fora do protocolo) entra como um grupo a mais, no campo da primeira âncora,
        antes dos filtros; `sementes` é o grupo dos DOIs, que entra depois da restrição e
        antes dos filtros; `sem_exclusao` omite o grupo negado de `[excluidos]`."""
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
        corpo = " AND ".join(partes)
        con, bloco = (None, None) if sem_exclusao else self._negacao_bloco()
        if bloco:
            if corpo:
                corpo = f"{corpo}{con}{bloco}"
            elif con.strip() == "AND NOT":
                corpo = f"NOT {bloco}"
            elif con.strip() == "AND":
                corpo = bloco
            else:
                corpo = f"{con.strip()} {bloco}"
        # O conector dos filtros sai daqui, não da `clausula`: a fonte recusa cláusula com
        # conector na borda, e o filtro nunca fica justaposto ao bloco.
        return " AND ".join(([corpo] if corpo else []) + self.clausulas)

    def _negacao_bloco(self):
        """(conector, bloco) da negação aplicada ao grupo de exclusão; (None, None) sem
        exclusão ou sem `[composicao] negacao`."""
        if not (self.exclusao_termos and self.negacao):
            return None, None
        neg = self.negacao
        op, campo, forma = neg["operador"], neg["campo"], neg["forma"]
        if op == "-":
            itens = []
            for t in self.exclusao_termos:
                lit = literal(t, self.aspas)
                if campo:
                    lit = (campo + lit) if forma == A.FORMA_PREFIXA else \
                        f"{campo}({lit})"
                itens.append("-" + lit)
            return " AND ", " AND ".join(itens)
        return f" {op} ", grupo(self.exclusao_termos, campo, forma, self.aspas)

    def _grupo_das_sementes(self, sd, k):
        """(texto, incluídas, sem DOI) do grupo das sementes esperadas na base.

        Reprova, nomeando a sondagem e a consulta, a base sem `[composicao] doi` e o grupo
        vazio (nenhuma semente esperada com DOI)."""
        onde = f"{sd}, consulta {k}"
        modelo = self.fonte.get("doi")
        if not modelo:
            raise ProtocoloInvalido(
                A.C_SOND_SEMENTES,
                f"{onde}: `sementes = true` numa base sem `[composicao] doi`; falta o campo "
                f"`doi` do modelo da restrição", self.fonte["doc"])
        esperadas = [s for s in self.d.get("sementes", [])
                     if self.fonte["sigla"] in s["bases"]]
        texto, incluidas, sem_doi = grupo_de_dois(modelo, esperadas)
        if not incluidas:
            raise ProtocoloInvalido(
                A.C_SOND_SEMENTES,
                f"{onde}: nenhuma semente esperada na base tem DOI; o grupo das sementes "
                f"seria vazio", self.fonte["doc"])
        return texto, incluidas, sem_doi

    def _texto_com_grupo(self, ident, escolhida, grupo):
        """Texto da consulta `escolhida` de `ident` com o grupo das sementes antes dos
        filtros e da negação. Compõe de novo a consulta única; nas demais (várias consultas
        ou curada), insere o grupo no texto resolvido, antes da negação e das cláusulas."""
        combinacoes = [] if self._curada(ident) else self._combinacoes(ident)
        if len(combinacoes) == 1:
            _, _, ancoras, outros = combinacoes[0]
            return self._texto(ancoras, outros, sementes=grupo)
        texto = escolhida["texto"]
        if self.clausulas:
            sufixo = " AND " + " AND ".join(self.clausulas)
            if texto.endswith(sufixo):
                corpo, cauda_cl = texto[:-len(sufixo)], sufixo
            else:
                pos = min((texto.find(x) for x in self.clausulas if x in texto),
                          default=None)
                if pos is None:
                    corpo, cauda_cl = texto, ""
                else:
                    corpo, cauda_cl = texto[:pos], texto[pos:]
                    if corpo.endswith(" AND "):
                        corpo, cauda_cl = corpo[:-len(" AND ")], " AND " + cauda_cl
                    else:
                        cauda_cl = " AND " + cauda_cl
        else:
            corpo, cauda_cl = texto, ""
        con, bloco = self._negacao_bloco()
        cauda_neg = f"{con}{bloco}" if bloco else ""
        if cauda_neg and corpo.endswith(cauda_neg):
            corpo, cauda_neg = corpo[:-len(cauda_neg)], cauda_neg
        elif cauda_neg:
            cauda_neg = ""
        juntado = f"{corpo} AND {grupo}" if corpo else grupo
        return f"{juntado}{cauda_neg}{cauda_cl}"

    def _com_negacao(self, texto):
        """Texto literal da forma curada com a negação antes das cláusulas de filtro."""
        con, bloco = self._negacao_bloco()
        if not bloco:
            return texto
        cauda = f"{con}{bloco}"
        if self.clausulas:
            sufixo = " AND " + " AND ".join(self.clausulas)
            if texto.endswith(sufixo):
                return f"{texto[:-len(sufixo)]}{cauda}{sufixo}"
            pos = min((texto.find(x) for x in self.clausulas if x in texto), default=None)
            if pos is not None:
                base = texto[:pos]
                if base.endswith(" AND "):
                    base = base[:-len(" AND ")]
                return f"{base}{cauda} AND {texto[pos:]}"
        return f"{texto}{cauda}"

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
            ident == self.d[PAPEL_EXECUTADA]

    def _expressao(self, ident):
        estatuto = self.estatuto(ident)
        if estatuto not in A.ESTATUTOS_COM_BLOCO:
            return {"id": ident, "estatuto": estatuto, "consultas": []}
        if self._curada(ident):
            consultas = [{"id": f"{n}", "rotulo": f"{c['grupo']} — consulta {n}",
                          "texto": self._com_negacao(c["consulta"]), "termos": None,
                          "facetas": c["facetas"]}
                         for n, c in enumerate(self.fonte["dado"]["curadas"], 1)]
            return {"id": ident, "estatuto": estatuto, "consultas": consultas}
        n = ident[len(I_EB.prefixo):]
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
        separada = self.fonte["dado"]["composicao"]["disjuncao"] == A.DISJUNCAO_SEPARADA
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
        self._usa("particao", A.USO_DA_CAPACIDADE["particao"])
        if self.fonte["dado"]["execucao"]["forma"] == "unica":
            raise Reprovado(
                f"{self.fonte['sigla']}: {ident} — consulta "
                f"{inteira['id'] or ident} com {len(inteira['texto'])} caracteres, "
                f"acima do teto ({teto}), e `[execucao] forma = \"unica\"`",
                acao=_acao_estrategia(
                    self.cfg, self.fonte['sigla'], ident,
                    'consulta acima do teto com `[execucao] forma = "unica"`: reduzir a '
                    'consulta ou declarar `forma = "particionada"`'))
        sem_outros = self._texto(ancoras, [])
        if len(sem_outros) > teto or not outros:
            raise Reprovado(
                f"{self.fonte['sigla']}: {ident} — as âncoras sozinhas têm "
                f"{len(sem_outros)} caracteres, acima do teto ({teto})",
                acao=_acao_estrategia(
                    self.cfg, self.fonte['sigla'], ident,
                    'as âncoras sozinhas passam do teto: encurtar as âncoras ou os termos'))
        # O grupo a partir: o de maior comprimento entre os não âncora.
        gi, xi = max(((i, j) for i, g in enumerate(outros) for j in range(len(g))),
                     key=lambda ij: len(interior(outros[ij[0]][ij[1]]["termos"], "",
                                                 A.FORMA_ENVOLVE, self.aspas)))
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
                raise Reprovado(
                    f"{self.fonte['sigla']}: {ident} — o termo {t!r} sozinho com "
                    f"as demais facetas passa do teto ({teto})",
                    acao=_acao_estrategia(
                        self.cfg, self.fonte['sigla'], ident,
                        'o termo sozinho com as demais facetas passa do teto: reduzir ou '
                        'reorganizar os termos'))
            partes.append(atual)
            atual = [t]
        partes.append(atual)
        if [t for p in partes for t in p] != alvo["termos"]:
            raise Reprovado(
                f"{self.fonte['sigla']}: {ident} — a união das partes difere do "
                f"grupo original",
                acao=_acao_estrategia(
                    self.cfg, self.fonte['sigla'], ident,
                    'a partição não preservou os termos do grupo: revisar a composição'))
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
            # O controle só com as sementes não tem termo do protocolo, e por isso nem o grupo
            # negado de `[excluidos]`: é o teto do que a base devolve pelo DOI.
            texto = self._texto([], [], sementes=grupo, sem_exclusao=True)
            origem = ["restrição às sementes: " + _ids(incluidas)]
            if sem_doi:
                origem.append("fora do grupo (sem DOI): " + _ids(sem_doi))
            origem.append(f"{_milhar(len(texto))} caracteres")
            self._confere_teto(onde, texto, origem)
            return {"texto": texto, "origem": ", ".join(origem)}
        ident = c["expressao"]
        e = self.expressoes[ident]
        if not e["consultas"]:
            raise ProtocoloInvalido(A.C_SOND_EXPRESSAO, f"{onde}: {ident} não tem bloco nesta "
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
                raise ProtocoloInvalido(A.T_SOND_CONSULTAS, f"{onde}: transformação só em "
                                                            f"expressão de consulta única; "
                                                            f"{ident} tem {len(consultas)} "
                                                            f"consultas {ids}", doc)
            if sel is None:
                raise ProtocoloInvalido(A.C_SOND_CONSULTA, f"{onde}: {ident} tem "
                                                           f"{len(consultas)} consultas {ids}; "
                                                           f"declarar `consulta` com o id ou "
                                                           f"`{A.CONSULTA_MAIS_LONGA}`", doc)
        if sel == A.CONSULTA_MAIS_LONGA:
            # max devolve a primeira entre as de mesmo comprimento: a ordem da §4.
            escolhida = max(consultas, key=lambda x: len(x["texto"]))
        elif sel is None:
            escolhida = consultas[0]
        else:
            escolhida = next((x for x in consultas if x["id"] == sel), None)
            if escolhida is None:
                raise ProtocoloInvalido(A.C_SOND_CONSULTA, f"{onde}: consulta {sel!r} não "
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
                          + (" (a mais longa)" if sel == A.CONSULTA_MAIS_LONGA else ""))
        if sem_prox:
            origem.append("sem proximidade")
        if distancia is not None:
            origem.append(f"proximidade com distância {distancia}")
        if metade:
            origem.append(f"metade {metade['parte']} de {len(A.METADE_PARTES)} da faceta "
                          f"{metade['faceta']}{_cor(self.fonte, metade['faceta'])}")
        if restricao:
            origem.append("restrição AND com termos " + A.MARCA_FORA_DO_PROTOCOLO + ": "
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
            raise ProtocoloInvalido(A.T_SOND_CONSULTAS, f"{onde}: a consulta resolvida "
                                                        f"({', '.join(origem)}) passa do teto "
                                                        f"({teto}); a base a recusaria",
                                    self.fonte["doc"])

    def _transformada(self, ident, onde, sem_prox, metade, distancia=None, restricao=None,
                      sementes=None, sem_exclusao=False):
        """Texto da consulta única de `ident` composto com a transformação: as âncoras por
        AND no lugar da proximidade e/ou só uma metade dos termos de uma faceta. Composição,
        não substituição no texto final: o operador ou um termo podem aparecer em mais de um
        lugar. Não particiona: o teto se confere no texto resolvido."""
        doc = self.fonte["doc"]
        combinacoes = [] if self._curada(ident) else self._combinacoes(ident)
        if len(combinacoes) != 1:
            raise ProtocoloInvalido(A.T_SOND_CONSULTAS, f"{onde}: transformação só em "
                                                        f"expressão composta de consulta "
                                                        f"única; {ident} não é", doc)
        _, _, ancoras, outros = combinacoes[0]
        # A transformação que não muda a consulta faria do controle uma cópia do teste.
        if sem_prox and self._texto(ancoras, outros, True, sem_exclusao=sem_exclusao) == \
                self._texto(ancoras, outros, sem_exclusao=sem_exclusao):
            raise ProtocoloInvalido(A.C_SOND_SEM_PROXIMIDADE, f"{onde}: `sem_proximidade` "
                                                              f"não muda a consulta: {ident} "
                                                              f"não usa proximidade", doc)
        if metade:
            fid, parte = metade["faceta"], metade["parte"]
            todas = ancoras + [x for g in outros for x in g]
            if not any(p["fid"] == fid for p in todas):
                raise ProtocoloInvalido(A.C_SOND_METADE, f"{onde}: `metade` da faceta {fid}, "
                                                         f"que não está em {ident}", doc)

            def corta(p):
                if p["fid"] != fid:
                    return p
                termos = p["termos"]
                if len(termos) < len(A.METADE_PARTES):
                    raise ProtocoloInvalido(A.C_SOND_METADE, f"{onde}: a faceta {fid} tem "
                                                             f"{len(termos)} termo(s) em "
                                                             f"{ident}; não se parte", doc)
                meio = -(-len(termos) // 2)            # a parte 1 leva o termo excedente
                return dict(p, termos=termos[:meio] if parte == 1 else termos[meio:])
            ancoras = [corta(p) for p in ancoras]
            outros = [[corta(x) for x in g] for g in outros]
        if distancia is not None and \
                self._texto(ancoras, outros, distancia=distancia,
                            sem_exclusao=sem_exclusao) == \
                self._texto(ancoras, outros, sem_exclusao=sem_exclusao):
            raise ProtocoloInvalido(A.C_SOND_DISTANCIA, f"{onde}: `distancia` não muda a "
                                                        f"consulta: {ident} não usa "
                                                        f"proximidade", doc)
        return self._texto(ancoras, outros, sem_prox, distancia, restricao, sementes,
                           sem_exclusao)

    def consultas_executaveis(self):
        """[(expressão, id da consulta, rótulo, texto)] do que vai à base."""
        return [(e["id"], c["id"], c["rotulo"], c["texto"])
                for e in self.expressoes.values() for c in e["consultas"]]

    def texto_da_expressao(self, ident, sem_proximidade=False, sem_exclusao=False):
        """Texto da consulta única de `ident`; com `sem_proximidade`, as âncoras unidas por
        AND no lugar do operador; com `sem_exclusao`, sem o grupo negado de `[excluidos]`.
        Expressão sem consulta única reprova: o diagnóstico da perda e a expressão de
        controle de sensibilidade leem uma consulta por nível."""
        e = self.expressoes[ident]
        if len(e["consultas"]) != 1:
            raise Reprovado(
                f"{self.fonte['sigla']}: {ident} tem {len(e['consultas'])} "
                f"consultas; o diagnóstico da perda exige consulta única",
                acao=_acao_estrategia(
                    self.cfg, self.fonte['sigla'], ident,
                    'a expressão tem mais de uma consulta e o diagnóstico da perda exige '
                    'consulta única: ajustar a composição para consulta única'))
        if not sem_proximidade and not sem_exclusao:
            return e["consultas"][0]["texto"]
        return self._transformada(ident, ident, sem_proximidade, None,
                                  sem_exclusao=sem_exclusao)


def _milhar(n):
    """Inteiro com ponto de milhar: 1.870."""
    return f"{n:,}".replace(",", ".")


def _cor(fonte, fid):
    cor = fonte["composicao"][fid].get("cor")
    return f" {cor}" if cor else ""
