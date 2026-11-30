"""Validação terminológica assistida: confronta os termos do quadro terminológico com os
instrumentos que o protocolo declara na tabela de instrumentos.

Sigla, modo, idiomas e facetas de cada instrumento vêm do protocolo. Um termo é planejado
para cada instrumento da sua faceta que cubra o seu idioma (`planejamento.py`). Instrumento
`Automático` é consultado pelo cliente TemaTres (`tematres.py`) no endereço resolvido do seu
`Caminho`; instrumento `Manual` não é consultado, e as suas linhas nascem pendentes de
validação manual.

O REGISTRO são dois arquivos (`registro.py`): as decisões do ReT (`[dados] validacao`,
TOML) e o resultado técnico (`[dados] consulta_terminologica`, JSON). Toda resposta bruta é
embutida na linha da chave, no campo `evidencia`; linha consultada sem evidência é linha
inválida.

REABERTURA (`carrega`): linha sem decisão do ReT, de instrumento `Automático`, que esteja
pendente de validação manual, cuja `url_consultada` não pertença ao endereço resolvido
vigente, ou que seja não localizado no instrumento sem `sugestao_similar` (consultada antes da
consulta de similaridade) volta a aguardar consulta; a evidência anterior fica na linha até
a reconsulta, que a substitui. Linha nessa situação com decisão é preservada e listada na saída. A regra
mora na reconstrução dos registros: mudar o `Caminho` reabre as linhas afetadas sem passo
manual.

FRONTEIRA DE USO (protocolo): este módulo RECUPERA e REGISTRA. Não decide.
  - nenhum termo é excluído, reescrito ou incorporado automaticamente;
  - termo não localizado NÃO é erro: é não localizado no instrumento, e a linha fica a
    decidir pelo ReT;
  - TR e TE revelados pela consulta entram como CANDIDATOS, nunca nas strings;
  - o campo `decisao_ReT` fica vazio: a decisão é do pesquisador, com o VT, e o seu domínio
    é fechado (`decisao.py`). Dela resulta a linha recomendada; "Termo livre" e "Termos
    sinônimos ou relacionados" são editoriais, e a divergência é relatada, não imposta.

`termos recomendar` (docstring de `recomendar`) consulta as relações do termo de origem e os
instrumentos do idioma-alvo e imprime candidatos com tipo de relação e grupo sugerido. É
sonda: não grava, não registra decisão e não altera o quadro.

Fonte externa com erro de rede, bloqueio, captcha, limite ou resposta fora do formato
interrompe a validação na hora, sem nova tentativa e sem consultar o termo seguinte: o que
já foi consultado fica gravado, a linha do termo interrompido registra a condição e o
subcomando sai com FONTE_EXTERNA.
"""

import datetime
import time

from .. import gramatica as G
from ..config import relativo
from ..erros import DadosInvalidos, FonteExterna, Reprovado, Uso
from ..leitura import endereco, instrumentos_do_termo
from ..markdown import normaliza
from ..saida import Saida
from . import registro as R
from . import tematres
from .decisao import fora_do_dominio
from .planejamento import (STATUS_AUTORIZADO, STATUS_CANDIDATO, STATUS_EQUIVALENTE,
                           STATUS_MANUAL, STATUS_NAO_LOCALIZADO, estado_inicial)

CAMPOS_DECISAO = R.CAMPOS_DECISAO
CAMPOS_RESPOSTA = R.CAMPOS_RESPOSTA
CAMPOS_TECNICOS = R.CAMPOS_TECNICOS
# Sem esta coluna, toda linha não localizada pareceria nunca consultada pela similaridade e
# seria reaberta a cada execução: a configuração que não a traz é recusada.
COLUNA_SIMILAR = "sugestao_similar"
GRAVA_A_CADA = 20


def agora():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


class Registro:
    """Os dois registros da validação, pelos caminhos da configuração."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.caminho = ctx.config.caminho("dados.validacao")
        self.caminho_resultado = ctx.config.caminho("dados.consulta_terminologica")
        self.reabertas = 0
        self.preservadas = []      # (termo, instrumento, idioma, motivo, evidência)
        self._relatado = False

    @staticmethod
    def chave(faceta, idioma, termo, instrumento):
        return R.chave(faceta, idioma, termo, instrumento)

    def decisoes(self):
        """Tabelas do arquivo de decisões (ou cópia em memória); [] se ausente."""
        return R.le_decisoes(self.ctx.texto_decisoes, relativo(self.caminho))

    def resultado(self):
        """Objetos do resultado técnico (ou cópia em memória); [] se ausente."""
        return R.le_resultado(self.ctx.texto_resultado, relativo(self.caminho_resultado))

    def existente(self):
        """({chave: decisão}, {chave: linha técnica}) dos registros correntes."""
        return ({self.chave(r["faceta"], r["idioma"], r["termo"], r["instrumento"]): r
                 for r in self.decisoes()},
                {self.chave(r["faceta"], r["idioma"], r["termo"], r["instrumento"]): r
                 for r in self.resultado()})

    @staticmethod
    def evidencia(payload):
        """O campo `evidencia` da linha: a resposta bruta e quando foi recuperada."""
        return {"recuperado_em": agora(), "payload": payload}


def pertence(url, endereco_):
    """A `url_consultada` é do endereço resolvido: ele mesmo ou ele com consulta."""
    return url == endereco_ or url.startswith(endereco_ + "?")


def motivo_reabertura(v, instrumento):
    """Por que a linha de um instrumento `Automático` não vale como consulta vigente, ou
    None. `instrumento` traz o endereço resolvido para o idioma da linha."""
    if instrumento["modo"] != G.MODO_AUTOMATICO:
        return None
    if v.get("status_proposto") == STATUS_MANUAL:
        return STATUS_MANUAL
    url = v.get("url_consultada", "")
    if url and not pertence(url, instrumento["endereco"]):
        return f"consultada fora do endereço vigente {instrumento['endereco']}"
    if v.get("status_proposto") == STATUS_NAO_LOCALIZADO and not v.get(COLUNA_SIMILAR):
        return f"{STATUS_NAO_LOCALIZADO} sem consulta de similaridade"
    return None


def carrega(ctx, d, registro):
    """Os registros reconstruídos do protocolo, das decisões e do resultado técnico.

    Termo novo nasce aguardando consulta, ou pendente de validação manual se o instrumento
    é `Manual`; linha já registrada é preservada campo a campo, inclusive decisão do ReT e
    evidência, salvo a reabertura (docstring do módulo). Devolve as linhas na ordem do
    protocolo: faceta, idioma, termo, instrumento; cada uma com o endereço resolvido.
    """
    registro.reabertas, registro.preservadas = 0, []
    decisoes, resultado = registro.existente()
    info = {f["id"]: f for f in d["facetas"]}
    linhas = []
    for f in d["tabelas"]:
        meta = info.get(f["id"], {})
        for idioma in d["idiomas"]:
            insts = instrumentos_do_termo(d, f["id"], idioma)
            for termo in f["termos"][idioma]:
                for i in insts:
                    k = registro.chave(f["id"], idioma, termo, i["sigla"])
                    v = {c: "" for c in CAMPOS_TECNICOS + CAMPOS_DECISAO}
                    dec = decisoes.get(k)
                    tec = resultado.get(k)
                    if dec:
                        v.update({c: dec.get(c, "") for c in CAMPOS_DECISAO})
                    if tec:
                        v.update({c: tec.get(c, "") for c in CAMPOS_TECNICOS})
                    # Migração da proposta anterior: a entrada não preferida era proposta
                    # como descritor; hoje é equivalente USE/UP, sem reconsulta.
                    if (v.get("status_proposto") == STATUS_AUTORIZADO
                            and v.get("forma_no_instrumento") ==
                            tematres.FORMA_NAO_PREFERIDO):
                        v["status_proposto"] = STATUS_EQUIVALENTE
                    v["instrumento"] = i["sigla"]
                    if tec is None:
                        v.update(estado_inicial(i))
                    elif (motivo := motivo_reabertura(v, i)):
                        if v.get("decisao_ReT"):
                            registro.preservadas.append(
                                (termo, i["sigla"], idioma, motivo, v.get("url_consultada")))
                        else:
                            # A evidência fica na linha até a reconsulta, que a substitui.
                            evidencia = v.get(R.CAMPO_EVIDENCIA)
                            for c in CAMPOS_TECNICOS:
                                v[c] = ""
                            v[R.CAMPO_EVIDENCIA] = evidencia or ""
                            v.update(estado_inicial(i))
                            registro.reabertas += 1
                    linhas.append({"faceta": f["id"], "faceta_nome": meta.get("nome", ""),
                                   "ancora": "sim" if meta.get("ancora") else "não",
                                   "idioma": idioma, "termo": termo,
                                   "endereco": i["endereco"], "_v": v})
    return linhas


def _objetos(linhas, d):
    """Linhas técnicas dos registros reconstruídos, na ordem do protocolo."""
    tecnicas = []
    for ln in linhas:
        v = ln["_v"]
        i = d["instrumentos"][v["instrumento"]]
        if R.tem_linha_tecnica(v, i):
            objeto = {c: v.get(c, "") for c in CAMPOS_TECNICOS}
            objeto.update({c: ln[c] for c in ("faceta", "idioma", "termo")})
            objeto["instrumento"] = v["instrumento"]
            tecnicas.append(objeto)
    return tecnicas


def _decisoes_para_gravar(registro, linhas):
    """Decisões na ordem do protocolo; tabela de chave fora do protocolo não é gravada.

    Devolve também as tabelas removidas, só para o relato da execução: não se guarda
    histórico de termos."""
    lidas = registro.decisoes()
    por_chave = {registro.chave(r["faceta"], r["idioma"], r["termo"], r["instrumento"]): r
                 for r in lidas}
    chaves_protocolo = {registro.chave(ln["faceta"], ln["idioma"], ln["termo"],
                                       ln["_v"]["instrumento"]) for ln in linhas}
    saida = []
    for ln in linhas:
        k = registro.chave(ln["faceta"], ln["idioma"], ln["termo"],
                           ln["_v"]["instrumento"])
        r = por_chave.get(k)
        if r and any((r.get(c) or "").strip() for c in CAMPOS_DECISAO):
            saida.append(r)
    removidas = [r for r in lidas if registro.chave(
        r["faceta"], r["idioma"], r["termo"], r["instrumento"]) not in chaves_protocolo]
    return saida, removidas


def _resumo(registro, linhas, d):
    manuais = sum(1 for ln in linhas
                  if d["instrumentos"][ln["_v"]["instrumento"]]["modo"] == G.MODO_MANUAL)
    a_validar = sum(1 for ln in linhas if not ln["_v"].get("status_proposto"))
    candidatas = sum(1 for ln in linhas
                     if ln["_v"].get("status_proposto") == STATUS_CANDIDATO)
    print(f"{relativo(registro.caminho_resultado)}: {len(linhas)} linhas — {a_validar} a "
          f"validar por cliente automatizado, {manuais} {STATUS_MANUAL}, {candidatas} "
          f"{STATUS_CANDIDATO}.")
    if registro._relatado:
        return
    registro._relatado = True
    if registro.reabertas:
        print(f"  {registro.reabertas} linha(s) sem decisão voltaram a aguardar consulta "
              f"(pendentes de validação manual, consultadas fora do endereço vigente ou "
              f"não localizadas sem consulta de similaridade); a evidência anterior fica "
              f"na linha até a reconsulta, que a substitui.")
    if registro.preservadas:
        print(f"  {len(registro.preservadas)} linha(s) com decisão do ReT tomada sobre "
              f"consulta que hoje seria refeita (motivo em cada linha), preservada(s) sem "
              f"reconsulta — decidir se mantêm a decisão:")
        for termo, sigla, idioma, motivo, evid in registro.preservadas:
            print(f"    - {termo!r} ({idioma}) em {sigla}: {motivo}; consultada em: "
                  f"{evid or 'sem registro'}")


def grava_registros(registro, linhas, d):
    """Confere a evidência e grava os dois arquivos; a linha de chave retirada sai com a
    evidência embutida nela."""
    decisoes, removidas = _decisoes_para_gravar(registro, linhas)
    tecnicas = _objetos(linhas, d)
    protocolo_chaves = {registro.chave(ln["faceta"], ln["idioma"], ln["termo"],
                                       ln["_v"]["instrumento"]) for ln in linhas}
    removidas_tecnicas = [r for r in registro.resultado()
                          if registro.chave(r["faceta"], r["idioma"], r["termo"],
                                            r["instrumento"]) not in protocolo_chaves]
    chaves_tecnicas = {registro.chave(o["faceta"], o["idioma"], o["termo"],
                                      o["instrumento"]) for o in tecnicas}
    sem_consulta = [r for r in decisoes
                    if registro.chave(r["faceta"], r["idioma"], r["termo"],
                                      r["instrumento"]) not in chaves_tecnicas]
    R.confere_evidencia(tecnicas, relativo(registro.caminho_resultado))
    R.grava_decisoes(registro.caminho, decisoes)
    R.grava_resultado(registro.caminho_resultado, tecnicas)
    _resumo(registro, linhas, d)
    if sem_consulta:
        print(f"  {len(sem_consulta)} decisão(ões) sem linha no resultado técnico "
              f"(consulta não registrada), preservada(s):")
        for r in sem_consulta:
            print(f"    - {r['termo']!r} ({r['faceta']}, {r['idioma']}, "
                  f"{r['instrumento']})")
    if removidas:
        print(f"  {len(removidas)} decisão(ões) de termo fora do protocolo removida(s).")
    if removidas_tecnicas:
        print(f"  {len(removidas_tecnicas)} linha(s) técnica(s) de termo fora do protocolo "
              f"removida(s).")


def grava_resultado(registro, linhas, d):
    """Grava só o resultado técnico, com a evidência; nunca toca no arquivo de decisões."""
    tecnicas = _objetos(linhas, d)
    R.confere_evidencia(tecnicas, relativo(registro.caminho_resultado))
    R.grava_resultado(registro.caminho_resultado, tecnicas)
    if not registro._relatado:
        _resumo(registro, linhas, d)


def automaticos(d):
    """Siglas dos instrumentos `Automático` do protocolo, na ordem da tabela."""
    return [s for s, i in d["instrumentos"].items() if i["modo"] == G.MODO_AUTOMATICO]


def validar(ctx, quais, faceta=None):
    """Consulta, um termo por vez, os termos ainda sem estatuto nos instrumentos `quais`."""
    d = ctx.protocolo()
    registro = Registro(ctx)
    linhas = carrega(ctx, d, registro)
    pendentes = [ln for ln in linhas
                 if not ln["_v"].get("status_proposto")
                 and (not faceta or ln["faceta"] == f"{G.I_FCT.prefixo}{faceta}")
                 and ln["_v"].get("instrumento") in quais]
    feitos = 0
    versoes = {}
    for k, ln in enumerate(pendentes):
        v = ln["_v"]
        inst, termo, end = v["instrumento"], ln["termo"], ln["endereco"]
        try:
            if end not in versoes:
                versoes[end] = tematres.versao(end)
                time.sleep(tematres.PAUSA)
            versao_, reg_versao = versoes[end]
            reg, status, dados_inst, obs, url, versao = tematres.valida(termo, end, versao_)
            reg["fetchVocabularyData"] = reg_versao
        except FonteExterna as e:
            v["observacao_tecnica"] = f"CONSULTA INTERROMPIDA em {agora()}: {e}"
            grava_resultado(registro, linhas, d)
            restantes = len(pendentes) - k
            raise FonteExterna(
                f"instrumento {inst}, termo {termo!r}: {e}. Validação interrompida sem nova "
                f"tentativa; {feitos} termo(s) consultado(s) e gravado(s) nesta execução, "
                f"{restantes} sem consulta (inclusive este). Rode  python3 -m rsl termos "
                f"sondar  antes de retomar.") from None
        v["url_consultada"] = url
        v["versao_instrumento"] = versao
        v["consultado_em"] = agora()
        v["status_proposto"] = status
        v["observacao_tecnica"] = obs
        for c in CAMPOS_RESPOSTA:
            v[c] = dados_inst.get(c, "")
        v[R.CAMPO_EVIDENCIA] = registro.evidencia(reg)
        feitos += 1
        print(f"[{feitos:>3}] {inst:<7} {termo[:48]:<50} {status}")
        if feitos % GRAVA_A_CADA == 0:
            grava_resultado(registro, linhas, d)
        time.sleep(tematres.PAUSA)

    grava_resultado(registro, linhas, d)
    print(f"\n{feitos} termos consultados. Evidência bruta embutida em "
          f"{relativo(registro.caminho_resultado)}.")
    print("A validação não altera o arquivo de decisões: a classificação final e a "
          "incorporação de TR/TE são do pesquisador, com o VT.")
    return Saida.OK


# --------------------------------------------------------- recomendação entre idiomas
# A recomendação é sonda, não gravação: consulta o instrumento de origem para conhecer as
# relações do termo, procura na língua-alvo as formas dessas relações e devolve candidatos.
# O tipo da relação importa: USE/UP é outro rótulo do mesmo conceito e TR é conceito vizinho,
# ambos recomendam "Termos sinônimos ou relacionados"; TG/TE são conceitos hierarquicamente
# vizinhos e não recomendam linha; o rótulo preferido recomenda "Descritores correspondentes".
# Sem relação nem casamento, não há grupo sugerido: "Termo livre" é decisão do ReT.
TIPOS_RELACAO = (("equivalentes_USE_UP", "USE/UP"),
                 ("termos_genericos_TG", "TG"),
                 ("termos_especificos_TE", "TE"),
                 ("termos_relacionados_TR", "TR"))
TAREFAS_RELACAO = {"USE/UP": "fetchAlt", "TG": "fetchUp", "TE": "fetchDown",
                   "TR": "fetchRelated"}
GRUPO_DESCRITORES = G.R_DESCRITORES.texto
GRUPO_RELACIONADOS = G.R_RELACIONADOS.texto


def _consulta_padrao():
    """`consulta(endereco, task, arg)` com a pausa entre toda requisição, qualquer que seja
    o endereço: a recomendação alterna instrumentos e não pode emendar dois pedidos. O
    autoteste injeta respostas em memória."""
    feitas = []

    def consulta(endereco, task, arg):
        if feitas:
            time.sleep(tematres.PAUSA)
        feitas.append(task)
        return tematres.chamada(endereco, task, arg)
    return consulta


def _consulta_segura(consulta, sigla, termo, endereco, task, arg):
    """A requisição nomeia o instrumento e o termo quando a fonte externa interrompe; não
    há nova tentativa nem outro endereço (AGENTS.md §9)."""
    try:
        return consulta(endereco, task, arg)
    except FonteExterna as e:
        raise FonteExterna(
            f"instrumento {sigla}, termo {termo!r}: {e}. Recomendação interrompida sem nova "
            f"tentativa.") from None


def _facetas_do_termo(d, termo, origem):
    """Facetas em que o termo normalizado consta do quadro no idioma de origem."""
    alvo = normaliza(termo)
    return [f["id"] for f in d["tabelas"]
            if any(normaliza(x) == alvo for x in f["termos"].get(origem, []))]


def _instrumentos_automaticos(d, fid, idioma):
    return [i for i in instrumentos_do_termo(d, fid, idioma)
            if i["modo"] == G.MODO_AUTOMATICO]


def _relacoes_da_origem(d, fid, origem, termo, consulta):
    """(pontes, conceito) do termo de origem.

    `pontes` é [(tipo, rótulo, sigla)]: o rótulo preferido do conceito e as suas relações
    USE/UP, TG, TE e TR, colhidas dos instrumentos `Automático` da faceta na língua de
    origem. Sem casamento exato, a única ponte é o próprio termo, com tipo `termo`.
    """
    pontes, conceito = [], None
    for i in _instrumentos_automaticos(d, fid, origem):
        _, achado = _consulta_segura(consulta, i["sigla"], termo, i["endereco"],
                                     "search", termo)
        rotulo, cid, forma_ = tematres.item_exato(achado, termo)
        if cid is None:
            continue
        conceito = conceito or rotulo
        pontes.append(("rótulo preferido", rotulo or termo, i["sigla"]))
        for tarefa in TAREFAS_RELACAO.values():
            _, p = _consulta_segura(consulta, i["sigla"], rotulo or termo, i["endereco"],
                                    tarefa, cid)
            valores = tematres.achata(
                p, {"term", "string", "value", "nombre", "label"})
            for valor in dict.fromkeys(v for v in valores
                                       if tematres.norm(v) != tematres.norm(rotulo or termo)):
                tipo = next(t for c, t in TIPOS_RELACAO
                            if TAREFAS_RELACAO[t] == tarefa)
                pontes.append((tipo, valor, i["sigla"]))
    if not pontes:
        pontes = [("termo", termo, None)]
    vistos, unicas = set(), []
    for p in pontes:
        k = (p[0], normaliza(p[1]))
        if k not in vistos:
            vistos.add(k)
            unicas.append(p)
    return unicas, conceito


def _grupo(tipo, forma_):
    """Grupo sugerido para o candidato, pela relação que o produziu. Rótulo preferido na
    língua-alvo, inclusive quando a ponte é o próprio termo sem conceito de origem:
    descritores. USE/UP, TR ou entrada não preferida na língua-alvo: sinônimos ou
    relacionados. TG/TE: nenhum grupo, porque são vizinhos hierárquicos, não equivalentes;
    sem candidato, não há grupo e a linha é do ReT."""
    if forma_ == tematres.FORMA_NAO_PREFERIDO:
        return "USE/UP", GRUPO_RELACIONADOS
    if tipo in ("rótulo preferido", "termo"):
        return "rótulo preferido", GRUPO_DESCRITORES
    if tipo in ("USE/UP", "TR"):
        return tipo, GRUPO_RELACIONADOS
    return tipo, None


def _candidatos(d, fid, alvo, pontes, consulta):
    """Candidatos da língua-alvo: para cada ponte e cada instrumento `Automático` que cobre
    o idioma-alvo, o casamento exato do rótulo. Deduplicado por instrumento e conceito; o
    grupo mais forte (descritores > sinônimos > nenhum) prevalece."""
    por_chave = {}
    for i in _instrumentos_automaticos(d, fid, alvo):
        for tipo, rotulo_ponte, sigla_ponte in pontes:
            _, achado = _consulta_segura(consulta, i["sigla"], rotulo_ponte, i["endereco"],
                                         "search", rotulo_ponte)
            rotulo, cid, forma_ = tematres.item_exato(achado, rotulo_ponte)
            if rotulo is None:
                continue
            tipo_final, grupo = _grupo(tipo, forma_)
            cand = {"instrumento": i["sigla"], "rotulo": rotulo, "id": cid,
                    "forma": forma_, "tipo": tipo_final, "grupo": grupo,
                    "fonte": sigla_ponte, "ponte": rotulo_ponte}
            k = (i["sigla"], cid or normaliza(rotulo))
            atual = por_chave.get(k)
            if atual is None or _peso(cand) > _peso(atual):
                por_chave[k] = cand
    return list(por_chave.values())


def _peso(cand):
    """Força do grupo sugerido, para a deduplicação de candidato encontrado por mais de uma
    ponte: descritores > sinônimos > nenhum."""
    return {GRUPO_DESCRITORES: 2, GRUPO_RELACIONADOS: 1}.get(cand["grupo"], 0)


def recomendar(ctx, d, termo, origem, alvo, faceta=None, consulta=None):
    """Imprime os candidatos de `alvo` para `termo` de `origem`, sem gravar e sem decidir.

    O termo é procurado no quadro da língua de origem para dar a faceta; `faceta` (FCTn)
    permite um termo ainda não incluído ou que conste de mais de uma faceta. A consulta é
    uma por vez, com pausa, e uma falha de fonte termina com FONTE_EXTERNA.
    """
    if origem not in d["idiomas"]:
        raise Uso(f"idioma de origem {origem!r} fora dos idiomas do quadro "
                  f"{list(d['idiomas'])}")
    if alvo not in d["idiomas"]:
        raise Uso(f"idioma-alvo {alvo!r} fora dos idiomas do quadro {list(d['idiomas'])}")
    facetas = _facetas_do_termo(d, termo, origem)
    if faceta:
        if faceta not in d["instrumentos_por_faceta"]:
            raise Uso(f"faceta {faceta!r} não existe no protocolo; use "
                      f"{sorted(d['instrumentos_por_faceta'])}")
        fid = faceta
    elif len(facetas) == 1:
        fid = facetas[0]
    elif not facetas:
        raise Uso(f"termo {termo!r} não consta do quadro em {origem!r}; informe --faceta FCTn "
                  f"para recomendar um termo ainda não incluído")
    else:
        raise Uso(f"termo {termo!r} consta de mais de uma faceta em {origem!r} "
                  f"({facetas}); informe --faceta FCTn")
    origens = _instrumentos_automaticos(d, fid, origem)
    destinos = _instrumentos_automaticos(d, fid, alvo)
    if not origens:
        raise Uso(f"A faceta {fid} não tem instrumento {G.MODO_AUTOMATICO} em {origem!r}")
    if not destinos:
        raise Uso(f"A faceta {fid} não tem instrumento {G.MODO_AUTOMATICO} em {alvo!r}")
    consulta = consulta or _consulta_padrao()
    f = next(x for x in d["tabelas"] if x["id"] == fid)
    pontes, conceito = _relacoes_da_origem(d, fid, origem, termo, consulta)
    candidatos = _candidatos(d, fid, alvo, pontes, consulta)

    print("RECOMENDAÇÃO — nada é gravado, nenhuma decisão é preenchida.\n")
    print(f"Termo: {termo!r} ({origem}) → {alvo}; faceta {fid} ({f['ct']}).")
    print(f"Instrumentos de origem: {', '.join(i['sigla'] for i in origens)}.")
    print(f"Instrumentos de destino: {', '.join(i['sigla'] for i in destinos)}.")
    if conceito:
        print(f"Conceito de origem: {conceito!r}.")
    else:
        print("Conceito de origem: não localizado por casamento exato no instrumento; "
              "a busca na língua-alvo parte do próprio termo.")
    print()
    if not candidatos:
        print("Nenhum candidato por casamento exato.")
    else:
        print("Candidatos:")
        for c in candidatos:
            ident = f" [{c['id']}]" if c["id"] else " [sem identificador]"
            grupo = c["grupo"] or "nenhum (a linha é decisão do ReT)"
            print(f"  - [{c['instrumento']}] {c['rotulo']}{ident} — tipo: {c['tipo']}; "
                  f"forma: {c['forma'] or 'não informada'}; grupo sugerido: {grupo}; "
                  f"ponte: {c['ponte']!r}" +
                  (f" em {c['fonte']}" if c["fonte"] else ""))
    print()
    print("A ausência de candidato não é ausência de equivalente: a consulta é pela forma, "
          "e a correspondência semântica entre idiomas não é verificada pela máquina.")
    print("A linha do termo é decisão do ReT; a ferramenta não recomenda 'Termo livre' e "
          "não altera o protocolo. A inclusão no quadro é ato do pesquisador.")
    return Saida.OK


# ----------------------------------------------------------------------- comandos
def cmd_sonda(ctx, a=None):
    """Cada endereço resolvido de cada instrumento `Automático`, um por idioma, em ordem e
    com pausa; o primeiro FonteExterna interrompe a sonda inteira."""
    d = ctx.protocolo()
    print("SONDAGEM — nada é gravado. Confira cada resposta antes de validar.\n")
    primeiro = True
    for sigla in automaticos(d):
        i = d["instrumentos"][sigla]
        for idioma in i["idiomas"]:
            if not primeiro:
                time.sleep(tematres.PAUSA)
            primeiro = False
            end = endereco(i, idioma)
            print(f"== {sigla} ({idioma}) — {end} ==")
            tematres.sonda(d, i, idioma, end, print)
            print()
    return Saida.OK


def cmd_exportar(ctx, a=None):
    """Reconstrói os dois registros a partir do protocolo, sem rede."""
    registro = Registro(ctx)
    d = ctx.protocolo()
    grava_registros(registro, carrega(ctx, d, registro), d)
    return Saida.OK


def cmd_importar(ctx, a=None):
    """Reconcilia os registros com o protocolo, preservando decisões e retirando a técnica
    órfã."""
    registro = Registro(ctx)
    if not registro.caminho.exists():
        raise DadosInvalidos(f"{relativo(registro.caminho)} não existe. Rode  "
                             f"python3 -m rsl termos exportar  antes.")
    lidas = registro.decisoes()
    # Decisão fora do domínio reprova antes de qualquer gravação: preservá-la seria levar
    # adiante uma classificação que a conferência do CT não sabe ler.
    invalidas = fora_do_dominio(lidas)
    if invalidas:
        raise Reprovado("arquivo de decisões com decisão do ReT fora do domínio; nada "
                        "foi gravado:\n  - " + "\n  - ".join(invalidas))
    d = ctx.protocolo()
    linhas_ = carrega(ctx, d, registro)
    gravadas, _ = _decisoes_para_gravar(registro, linhas_)
    grava_registros(registro, linhas_, d)
    com_decisao = sum(1 for r in gravadas if (r.get("decisao_ReT") or "").strip())
    print(f"{len(gravadas)} tabela(s) de chave do protocolo, {com_decisao} decisão(ões) "
          f"preservada(s).")
    return Saida.OK


def cmd_validar(ctx, a):
    d = ctx.protocolo()
    admitidos = automaticos(d)
    if a.sigla == "todos":
        quais = admitidos
    elif a.sigla in admitidos:
        quais = [a.sigla]
    else:
        raise Uso(f"termos validar {a.sigla!r}: não é sigla de instrumento "
                  f"{G.MODO_AUTOMATICO} do protocolo. Use {', '.join(admitidos)} ou todos.")
    return validar(ctx, quais, a.faceta)


def cmd_recomendar(ctx, a):
    d = ctx.protocolo()
    return recomendar(ctx, d, a.termo, a.origem, a.alvo, getattr(a, "faceta", None))
