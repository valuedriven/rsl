"""Leitura do protocolo de busca em arquivos TOML, um por entidade da revisão.

Cada arquivo (`[protocolo] questoes`, `controle_terminologico`, `expressoes`, `criterios`,
`revocacao`, `fontes`, `procedimentos`, `instrumentos`) segue o esquema fechado declarado em
`gramatica.py`: tabelas, campos, tipo, exigência e domínio. Os leitores entregam à análise a
mesma estrutura que o protocolo em Markdown entregava (`leitura.analisa`), de modo que a forma
do documento muda e o valor lido não. Os campos de prosa são texto humano: o leitor não extrai
parâmetro deles, só confere que os trechos que aplicam um parâmetro de qualidade o citam pelo
nome, sem repetir o valor.
"""

import re
import urllib.parse

from . import gramatica as G
from .dominio import esquema as DE
from . import leitura as L
from .erros import ProtocoloInvalido
from .dominio.esquema import valida_esquema
from .markdown import normaliza
from .arquivos import TOMLDecodeError, le_toml


def _recusa(chave, elemento, detalhe):
    """Reprova a leitura do arquivo `[protocolo] <chave>`, nomeando o elemento da gramática
    violado. É o único ponto em que este leitor reprova: o autoteste o desliga, elemento a
    elemento, para provar que o caso de cada conferência falha sem ela."""
    raise ProtocoloInvalido(elemento, detalhe, G.DOC[chave])


def _campo(tabela, chave):
    return next(c for c in tabela.campos if c.chave == chave)


def _no_arquivo(chave, funcao, *args):
    """Chama um conferidor compartilhado com o leitor Markdown e põe o arquivo certo na
    mensagem de reprovação."""
    try:
        return funcao(*args)
    except ProtocoloInvalido as e:
        raise ProtocoloInvalido(e.elemento, e.detalhe, G.DOC[chave]) from None


def le_arquivo(chave, texto):
    """O dado do arquivo `[protocolo] <chave>`, no esquema da gramática (ProtocoloInvalido se
    o TOML não lê, ou se há tabela ou campo desconhecido, campo exigido ausente ou de tipo
    errado)."""
    raiz = G.RAIZ_DO_PROTOCOLO[chave]
    try:
        dado = le_toml(texto)
    except TOMLDecodeError as e:
        mensagem = f"TOML ilegível: {e}"
        _recusa(chave, raiz, mensagem)
    if chave == "expressoes":
        _parametro_renomeado(dado)
    valida_esquema(dado, G.DOC[chave], raiz)
    return dado


def _parametro_renomeado(dado):
    """Parâmetro de qualidade com o nome antigo reprova nomeando o novo, antes do esquema, que
    o recusaria só como fora do domínio."""
    for item in dado.get("parametros", []) if isinstance(dado, dict) else []:
        chave = item.get("parametro") if isinstance(item, dict) else None
        if chave in G.PARAMETRO_RENOMEADO:
            _recusa("expressoes", G.D_PARAMETRO, f"parâmetro {chave!r} renomeado para "
                    f"`{G.PARAMETRO_RENOMEADO[chave]}`")


# ------------------------------------------------------------------------ questões
def questoes(dado):
    c = "questoes"
    geral, estrutura = dado["questao_geral"].strip(), dado["estrutura"].strip()
    if not geral:
        _recusa(c, _campo(G.T_Q_RAIZ, "questao_geral"), "questão geral de revisão vazia")
    if not estrutura:
        _recusa(c, _campo(G.T_Q_RAIZ, "estrutura"), "estrutura da questão não declarada")
    especificas = []
    for item in dado["especificas"]:
        if not G.I_QER.casa(item["id"]):
            _recusa(c, G.I_QER, f"{item['id']!r} fora da forma {G.I_QER.prefixo}n")
        if not item["texto"].strip():
            _recusa(c, G.T_Q_ESPECIFICAS, f"questão {item['id']}: texto vazio")
        especificas.append({"id": item["id"], "texto": item["texto"].strip()})
    L.numeracao([e["id"] for e in especificas], G.I_QER, "questões específicas", G.DOC[c])
    return {"id": "QGR", "questao_principal": geral, "estrutura": estrutura,
            "questoes_especificas": especificas}


def facetas(dado):
    """Nome e papel de cada faceta. O nome é o texto inteiro, hífen incluído; a âncora é
    booleana; sem nenhuma âncora a expressão de controle não seria identificável."""
    c, T = "questoes", G.T_Q_FACETAS
    saida = []
    for item in dado["facetas"]:
        ident = item["id"]
        if not G.I_FCT.casa(ident):
            _recusa(c, G.I_FCT, f"{ident!r} fora da forma {G.I_FCT.prefixo}n")
        nome = item["nome"].strip()
        if not nome:
            _recusa(c, T, f"faceta {ident}: nome vazio")
        saida.append({"id": ident, "nome": nome, "ancora": item["ancora"]})
    L.numeracao([f["id"] for f in saida], G.I_FCT, "facetas", G.DOC[c])
    if not any(f["ancora"] for f in saida):
        _recusa(c, T, f"nenhuma faceta marcada como âncora: a {G.EXPRESSAO_CONTROLE} não "
                f"seria identificável")
    return saida


# --------------------------------------------------------- controle terminológico
def _celula_do_quadro(termos, onde, nativa):
    """(termos, sem_equivalente) de uma lista do quadro. O marcador "sem equivalente", em
    qualquer das grafias (`G.MARCADORES_SEM_EQUIVALENTE`), só vale como único elemento, fora do
    idioma nativo, e não é termo; marcador ao lado de termo, marcador na lista nativa e
    elemento só de outro traço reprovam."""
    M = G.M_SEM_EQUIVALENTE
    admitidos = " ou ".join(f"`{x}`" for x in G.MARCADORES_SEM_EQUIVALENTE)
    if len(termos) == 1 and termos[0].strip() in G.MARCADORES_SEM_EQUIVALENTE:
        if nativa:
            _recusa("controle_terminologico", M,
                    f"{onde}: o marcador `{G.SEM_EQUIVALENTE}` está na lista do idioma "
                    f"nativo; ele só vale nos demais idiomas")
        return [], True
    for x in termos:
        if G.SEM_EQUIVALENTE in x or x.strip() in G.MARCADORES_SEM_EQUIVALENTE:
            _recusa("controle_terminologico", M,
                    f"{onde}: o marcador `{G.SEM_EQUIVALENTE}` ao lado de termo; ele só "
                    f"vale como único elemento da lista")
        if not x.strip():
            _recusa("controle_terminologico", G.T_CT_QUADROS, f"{onde}: termo vazio")
        if re.fullmatch(G.SO_TRACOS, x.strip()):
            _recusa("controle_terminologico", M,
                    f"{onde}: elemento só com {x!r}, que não é termo; o marcador "
                    f"admitido é {admitidos}, sozinho")
    return [x.strip() for x in termos], False


def quadro(dado, pal):
    """O quadro terminológico, um por faceta, com as linhas por idioma. Devolve
    (quadros, idiomas): o primeiro quadro fixa a ordem dos idiomas, e os demais têm de ter o
    mesmo conjunto."""
    c, T = "controle_terminologico", G.T_CT_QUADROS
    nomes = {f["id"]: f for f in pal}
    saida, idiomas, vistos = [], None, set()
    for q in dado["quadros"]:
        fid = q["faceta"]
        if not G.I_FCT.casa(fid) or fid not in nomes:
            _recusa(c, T, f"quadro da faceta {fid!r}, sem linha na "
                    f"{G.T_Q_FACETAS.exibicao} de `[protocolo] questoes`")
        if fid in vistos:
            _recusa(c, T, f"quadro de {fid} repetido")
        vistos.add(fid)
        proprios = {r.interno: dict(q[r.interno]) for r in G.LINHAS_CT}
        base = next(iter(proprios.values()))
        for linha, por_idioma in proprios.items():
            if set(por_idioma) != set(base):
                _recusa(c, T, f"{fid}: a linha `{linha}` traz os idiomas "
                        f"{sorted(por_idioma)}; as demais, {sorted(base)}")
        if not base:
            _recusa(c, T, f"{fid}: nenhum idioma nas linhas do quadro")
        if idiomas is None:
            idiomas = tuple(base)
        elif set(base) != set(idiomas):
            _recusa(c, T, f"{fid}: idiomas {sorted(base)} diferem dos idiomas "
                    f"{sorted(idiomas)} do quadro de {saida[0]['id']} — faltam "
                    f"{sorted(set(idiomas) - set(base))}, sobram "
                    f"{sorted(set(base) - set(idiomas))}")
        ct = f"{G.I_CT.prefixo}{int(G.I_FCT.casa(fid).group(1))}"
        atual = {"id": fid, "ct": ct, "nome": nomes[fid]["nome"],
                 "ancora": nomes[fid]["ancora"],
                 "linhas": {i: {r.interno: [] for r in G.LINHAS_CT} for i in idiomas},
                 "sem_equivalente": {i: [] for i in idiomas}}
        for r in G.LINHAS_CT:
            for idioma in idiomas:
                termos, marcada = _celula_do_quadro(
                    proprios[r.interno][idioma], f"{fid}, {r.interno}, {idioma}",
                    idioma == L.lingua_nativa(idiomas))
                atual["linhas"][idioma][r.interno] = termos
                if marcada:
                    atual["sem_equivalente"][idioma].append(r.interno)
        saida.append(atual)
    faltam = sorted(set(nomes) - vistos)
    if faltam:
        _recusa(c, T, f"faceta(s) {faltam} da tabela de facetas sem quadro")
    for f in saida:
        f["termos"] = {i: L.sem_repeticao(
            [x for r in G.LINHAS_CT for x in f["linhas"][i][r.interno]]) for i in idiomas}
    return saida, idiomas


def instrumentos_do_quadro(dado, ids_facetas, idiomas):
    """Instrumentos de controle terminológico. Devolve (por sigla, por faceta)."""
    c, T = "controle_terminologico", G.T_CT_INSTRUMENTOS
    por_sigla = {}
    for item in dado["instrumentos"]:
        sigla = item["sigla"].strip() or "?"
        valores = {k: item[k] for k in ("sigla", "instrumento", "caminho")}
        vazios = [k for k, v in valores.items() if not v.strip()]
        vazios += [k for k in ("idiomas", "facetas") if not item[k]]
        if vazios:
            _recusa(c, T, f"linha {sigla}: campo vazio {vazios}")
        if sigla in por_sigla:
            _recusa(c, T, f"sigla repetida {sigla!r}")
        caminho = item["caminho"].strip()
        url = urllib.parse.urlparse(caminho)
        if url.scheme not in ("http", "https") or not url.netloc:
            _recusa(c, T, f"linha {sigla}: caminho {caminho!r} não é URL http(s) bem "
                    f"formada")
        marcadores = sorted(set(re.findall(r"\{[^{}]*\}", caminho)) - {G.MARCADOR_IDIOMA})
        if marcadores:
            _recusa(c, T, f"linha {sigla}: caminho com marcador desconhecido "
                    f"{', '.join(marcadores)}; só se admite {G.MARCADOR_IDIOMA}")
        for campo in ("idiomas", "facetas"):
            repetidos = sorted({x for x in item[campo] if item[campo].count(x) > 1})
            if repetidos:
                _recusa(c, T, f"linha {sigla}: {campo} com valor repetido {repetidos}")
        fora = [i for i in item["idiomas"] if i not in idiomas]
        if fora:
            _recusa(c, T, f"linha {sigla}: idioma {fora} fora dos idiomas do quadro "
                    f"terminológico {list(idiomas)}")
        fora = [f for f in item["facetas"] if f not in ids_facetas]
        if fora:
            _recusa(c, T, f"linha {sigla}: facetas {fora} não são facetas do protocolo "
                    f"{list(ids_facetas)}")
        por_sigla[sigla] = {"sigla": sigla, "nome": item["instrumento"].strip(),
                            "modo": G.D_MODO.valores[item["modo"]], "caminho": caminho,
                            "idiomas": list(item["idiomas"]), "facetas": list(item["facetas"])}
    por_faceta = {fid: [i for i in por_sigla.values() if fid in i["facetas"]]
                  for fid in ids_facetas}
    faltam = [f for f, lista_ in por_faceta.items() if not lista_]
    if faltam:
        _recusa(c, T, f"faceta(s) sem instrumento: {faltam}")
    return por_sigla, por_faceta


# ------------------------------------------------------------ strings e expressões
def strings(dado, ids_faceta):
    """Termos executados de cada faceta, extraídos da string entre aspas."""
    c, T = "expressoes", G.T_E_STRINGS
    saida = {}
    for item in dado["strings"]:
        mi, mf = G.I_STR.casa(item["id"]), G.I_FCT.casa(item["faceta"])
        if not (mi and mf):
            _recusa(c, T, f"{item['id']!r} e {item['faceta']!r}: fora das formas "
                    f"{G.I_STR.prefixo}n e {G.I_FCT.prefixo}n")
        n, nf = int(mi.group(1)), int(mf.group(1))
        if n != nf:
            _recusa(c, G.I_STR, f"{item['id']} está declarada como {item['faceta']}: "
                    f"identificadores não casam")
        id_faceta, id_string = f"{G.I_FCT.prefixo}{n}", f"{G.I_STR.prefixo}{n}"
        if id_faceta not in ids_faceta:
            _recusa(c, G.I_STR, f"{id_string} sem faceta {id_faceta} na "
                    f"{G.T_Q_FACETAS.exibicao}")
        if id_faceta in saida:
            _recusa(c, T, f"faceta {id_faceta} com mais de uma string")
        celula = item["string"].strip()
        termos = G.F_STRING.padrao.findall(celula)
        if not termos:
            _recusa(c, G.F_STRING, f"string da faceta {n} sem termos entre aspas")
        residuo = G.F_STRING.padrao.sub("", celula)
        residuo = residuo.replace("OR", " ").replace("(", " ").replace(")", " ")
        if residuo.strip(" .;|"):
            _recusa(c, G.F_STRING, f"string da faceta {n} tem conteúdo fora do padrão "
                    f"{G.F_STRING.texto}: {residuo.strip()[:60]!r}")
        saida[id_faceta] = {"id": id_string, "texto": celula, "termos": termos}
    if sorted(saida) != sorted(ids_faceta):
        _recusa(c, T, f"esperava uma string por faceta ({sorted(ids_faceta)}), achei "
                f"{sorted(saida)}")
    return saida


def expressoes(dado, params, ancoras_, strings_):
    """Composição das expressões, a executada e a de controle: (composição, executada,
    controle)."""
    c, composicao = "expressoes", {}
    for item in dado["expressoes"]:
        ident = item["id"]
        if not G.I_EB.casa(ident):
            _recusa(c, G.I_EB, f"{ident!r} fora da forma {G.I_EB.prefixo}n")
        comb = item["composicao"].strip()
        if not G.F_COMPOSICAO.padrao.search(comb):
            _recusa(c, G.F_COMPOSICAO, f"expressão {ident} sem composição legível")
        composicao[ident] = _no_arquivo(c, L.grupos_de_composicao, comb, ident)
    L.numeracao(list(composicao), G.I_EB, "expressões", G.DOC[c])
    comp = L._estrutural(params, "composicao", composicao)
    return (comp, *_no_arquivo(c, L.papeis_das_expressoes, params, comp, ancoras_, strings_))


def parametros_de_qualidade(ctx, dado, params):
    """Parâmetros de qualidade: a tabela do arquivo prevalece, o padrão é o do `config.toml`.
    Valor ilegível, fora do domínio, faixa invertida e parâmetro desconhecido reprovam."""
    c, declarados, usos = "expressoes", {}, {}
    for item in dado.get("parametros", []):
        chave = item["parametro"]
        if chave in declarados:
            _recusa(c, G.D_PARAMETRO, f"parâmetro `{chave}` repetido")
        declarados[chave] = _no_arquivo(c, L._valor_do_parametro, chave, item["valor"])
        usos[chave] = item["uso"].strip()
    L.aplica_parametros(ctx, params, declarados, usos)
    return {chave: params[chave] for chave in G.PARAMETROS_QUALIDADE}


def trechos_de_prosa(dados):
    """Os trechos que aplicam um parâmetro de qualidade não repetem o valor: percentual neles
    reprova (e, onde o parâmetro é um número de registros, número solto também)."""
    for e in G.trechos():
        tabela, campo_id, ident, campo = G.LOCAL_DOS_TRECHOS[e.nome]
        chave = next(c for c in G.CHAVES_PROTOCOLO
                     if G.DOC[c] == tabela.documento)
        dado = dados[chave]
        fonte = dado if not tabela.chave else dado.get(tabela.chave, [])
        itens = [fonte] if not tabela.chave else [x for x in fonte if x.get(campo_id) == ident]
        for item in itens:
            texto = item.get(campo)
            if not texto:
                continue
            trechos = ([l for l in texto.splitlines() if e.padrao.search(l)]
                       if e.nome in G.TRECHOS_POR_LINHA else [texto])
            for trecho in trechos:
                if L._PERCENTUAL_NO_TEXTO.search(trecho):
                    _recusa(chave, e, f"percentual em {e.texto}: o valor está na linha "
                            f"`{e.parametro}` da tabela "
                            f"'{G.T_E_PARAMETROS.exibicao}' e não se repete no "
                            f"trecho")
                numero = L._NUMERO_NO_TEXTO.search(trecho) if e.parametro_numero else None
                if numero:
                    _recusa(chave, e, f"número {numero.group(0)!r} em {e.texto}: o valor "
                            f"está na linha `{e.parametro_numero}` da tabela "
                            f"'{G.T_E_PARAMETROS.exibicao}' e não se repete no "
                            f"trecho")


# -------------------------------------------------------------------- critérios
def criterios(dado):
    c, saida = "criterios", []
    for item in dado["criterios"]:
        m = G.I_CE.casa(item["id"])
        if not m:
            _recusa(c, G.I_CE, f"{item['id']!r} fora da forma {G.I_CE.prefixo}n")
        if not item["dimensao"].strip():
            _recusa(c, G.T_C_CRITERIOS, f"{item['id']}: dimensão vazia")
        saida.append({"id": item["id"], "dimensao": item["dimensao"].strip(),
                      "acao": item["acao"], "criterio": item["criterio"].strip(),
                      "justificativa": item["justificativa"].strip()})
    L.numeracao([x["id"] for x in saida], G.I_CE, "critérios", G.DOC[c])
    return saida


# ------------------------------------------------- revocação e escada de ajuste
def orientacao(dado):
    """Dimensões, orientação geral e escada de ajuste: {"dimensoes", "geral", "escada"}."""
    c, T = "revocacao", G.T_R_DIMENSOES
    dimensoes = {}
    for item in dado["dimensoes"]:
        dim = item["id"]
        if dim in dimensoes:
            _recusa(c, G.D_DIMENSAO, f"dimensão {dim!r} repetida")
        dimensoes[dim] = {"situacao": item["situacao"].strip(),
                          "orientacao": G.D_ORIENTACAO.valores[item["orientacao"]],
                          "onde": item["onde"].strip()}
    faltam = [d for d in G.D_DIMENSAO.valores if d not in dimensoes]
    if faltam:
        _recusa(c, T, f"falta a dimensão {faltam}")
    return {"dimensoes": dimensoes, "geral": dado["orientacao_geral"],
            "escada": escada(dado)}


def escada(dado):
    c, T = "revocacao", G.T_R_ESCADA
    degraus, por_classe = [], {"revocacao": [], "precisao": []}
    for item in dado.get("escada", []):
        deg, cla = item["degrau"], item["classe"]
        classe = G.D_CLASSE_DEGRAU.valores[cla]
        ident = G.PREFIXO_DA_CLASSE[classe]
        if not ident.casa(deg):
            _recusa(c, ident, f"degrau {deg!r} com a classe {cla!r} exige a forma "
                    f"{ident.prefixo}n")
        if any(d["degrau"] == deg for d in degraus):
            _recusa(c, T, f"degrau {deg!r} repetido")
        degraus.append({"degrau": deg, "classe": classe, "ajuste": item["ajuste"].strip(),
                        "categoria": item["categoria"], "efeito": item["efeito"].strip()})
        por_classe[classe].append(deg)
    for classe, ids in por_classe.items():
        if ids:
            L.numeracao(ids, G.PREFIXO_DA_CLASSE[classe], f"degraus da classe {classe}",
                        G.DOC[c])
    if degraus:
        regra = dado.get("escada_regra", "")
        if not regra.strip():
            _recusa(c, G.TRECHO_ESCADA, f"'{G.TRECHO_ESCADA.texto}' ausente: a escada "
                    f"existe e a regra de decisão não")
        faltam = [p for p in G.PARAMETROS_DA_REGRA if p not in regra]
        if faltam:
            _recusa(c, G.TRECHO_ESCADA, f"'{G.TRECHO_ESCADA.texto}': não remete a "
                    f"{faltam} pelo nome; o valor está na tabela "
                    f"'{G.T_E_PARAMETROS.exibicao}'")
    return degraus


# ------------------------------------------------------------------------ fontes
def fontes(ctx, dado):
    c, T = "fontes", G.T_F_BASES
    bases = []
    for item in dado["bases"]:
        ident = item["id"]
        valores = {k: item[k].strip() for k in ("id", "sigla", "nome", "justificativa")}
        vazios = [k for k, v in valores.items() if not v]
        if vazios:
            _recusa(c, T, f"linha {ident or '?'}: campo vazio {vazios}")
        m = G.I_BD.casa(ident)
        if not m:
            _recusa(c, G.I_BD, f"{ident!r} fora da forma {G.I_BD.prefixo}n")
        sigla = valores["sigla"]
        if not re.fullmatch(r"[\w-]+", sigla):
            _recusa(c, T, f"linha {ident}: sigla {sigla!r} não serve de chave (letras, "
                    f"dígitos, `_` ou `-`)")
        if any(b["sigla"] == sigla for b in bases):
            _recusa(c, T, f"sigla repetida {sigla!r}")
        bases.append({"id": ident, "sigla": sigla, "nome": valores["nome"],
                      "procedimento": ctx.config.procedimento(sigla),
                      "fonte": ctx.config.fonte(sigla)})
    L.numeracao([b["id"] for b in bases], G.I_BD, "bases", G.DOC[c])
    # A ordem é prosa, com os nomes das bases; a lista é lida dela como sempre foi, pela frase
    # que a gramática declara.
    m = G.F_ORDEM.padrao.search(f"{G.MARCA_ORDEM}: {dado['ordem_execucao'].strip()}"
                                f"{G.SUFIXO_ORDEM}")
    if not m:
        _recusa(c, G.F_ORDEM, "ordem de execução sem lista legível")
    ordem = []
    for nome in [x.strip() for x in re.split(r",| e ", m.group(1)) if x.strip()]:
        cand = [b for b in bases if normaliza(b["nome"]).startswith(normaliza(nome))]
        if len(cand) != 1:
            _recusa(c, G.F_ORDEM, f"base {nome!r} da ordem de execução não identificada")
        ordem.append(cand[0]["nome"])
    if sorted(ordem) != sorted(b["nome"] for b in bases):
        _recusa(c, G.F_ORDEM, f"ordem de execução incompleta: {ordem}")
    return {"bases": bases, "ordem_execucao": ordem,
            "via_de_acesso": dado["via_de_acesso"].strip(),
            "acervos_especiais": dado["acervos_especiais"].strip()}


# ------------------------------------------------- procedimentos e instrumentos
def _lista_de_ids(item, campo, tabela_ids, rotulo, chave):
    """Lista de ids de `registro` ou `ferramenta`: cada um existe; `A definir` vale sozinho."""
    ids = item[campo]
    if ids == [DE.A_DEFINIR]:
        return
    if not ids:
        _recusa(chave, _campo(G.T_P_PROCEDIMENTOS, campo),
                f"{item['id']}: lista vazia; o que não se decidiu se declara "
                f"`{DE.A_DEFINIR}`")
    fora = [x for x in ids if x not in tabela_ids]
    if fora:
        _recusa(chave, _campo(G.T_P_PROCEDIMENTOS, campo),
                f"{item['id']}: {fora} não constam dos {rotulo} de `[protocolo] "
                f"instrumentos`" + (f" (`{DE.A_DEFINIR}` só vale sozinho)"
                if DE.A_DEFINIR in ids else ""))


def instrumentos_e_ferramentas(dado):
    """Instrumentos (In) e ferramentas (Fn) do arquivo `[protocolo] instrumentos`: formas e
    sequências. Devolve (instrumentos, ferramentas), cada um {id: item}."""
    c = "instrumentos"
    saida = []
    for tabela, ident in ((G.T_I_INSTRUMENTOS, G.I_INSTR), (G.T_I_FERRAMENTAS, G.I_FERR)):
        itens = dado[tabela.chave]
        ids = [i["id"] for i in itens]
        for i in itens:
            if not ident.casa(i["id"]):
                _recusa(c, ident, f"{i['id']!r} fora da forma {ident.prefixo}n")
        L.numeracao(ids, ident, tabela.exibicao.lower(), G.DOC[c])
        saida.append({i["id"]: i for i in itens})
    return tuple(saida)


def procedimentos(dado, instrumentos_, ferramentas_):
    """Procedimentos Pn, cada um com os instrumentos e as ferramentas que existem."""
    c, itens = "procedimentos", dado["procedimentos"]
    for i in itens:
        if not G.I_PROC.casa(i["id"]):
            _recusa(c, G.I_PROC, f"{i['id']!r} fora da forma {G.I_PROC.prefixo}n")
        _lista_de_ids(i, "registro", instrumentos_, "instrumentos", c)
        _lista_de_ids(i, "ferramenta", ferramentas_, "ferramentas", c)
    L.numeracao([i["id"] for i in itens], G.I_PROC, "procedimentos", G.DOC[c])
    return itens


# ------------------------------------------------------------------------ análise
def textos_do_protocolo(cfg):
    """{chave: texto} dos oito arquivos configurados (ConfiguracaoInvalida se ausente)."""
    return {c: p.read_text(encoding="utf-8") for c, p in cfg.arquivos_do_protocolo().items()}


def sementes_do_arquivo(ctx):
    """As sementes do arquivo de sementes, validadas contra as facetas de `[protocolo]
    questoes` e as siglas de `[protocolo] fontes`, sem o casamento com a cópia da coleção:
    a leitura de `sementes sincronizar` (`leitura.sementes_do_arquivo`)."""
    textos = ctx.arquivos_do_protocolo
    ids_facetas = [f["id"] for f in facetas(le_arquivo("questoes", textos["questoes"]))]
    siglas = [b["sigla"] for b in fontes(ctx, le_arquivo("fontes", textos["fontes"]))["bases"]]
    return L.sementes(ctx.texto_sementes, siglas, ids_facetas, {})


def analisa(ctx):
    """O protocolo lido dos oito arquivos, com a estrutura de `leitura.analisa`.
    ProtocoloInvalido na primeira violação do esquema ou da gramática."""
    textos = ctx.arquivos_do_protocolo
    dados = {c: le_arquivo(c, textos[c]) for c in G.CHAVES_PROTOCOLO}
    params = {}
    pal = facetas(dados["questoes"])
    tb, idiomas = quadro(dados["controle_terminologico"], pal)
    L._estrutural(params, "idiomas", list(idiomas))
    ids_facetas = [f["id"] for f in pal]
    insts, insts_faceta = instrumentos_do_quadro(dados["controle_terminologico"], ids_facetas,
                                                 idiomas)
    L._estrutural(params, "instrumentos", [
        f"{s} ({i['modo']}; {'/'.join(i['idiomas'])}; {','.join(i['facetas'])})"
        for s, i in insts.items()])
    st = strings(dados["expressoes"], set(ids_facetas))
    for n in st:
        # A string repete termo entre idiomas; a lista executada é deduplicada, e a grafia
        # lida, com a repetição registrada, é a que se compara com a STR gerada do quadro.
        st[n]["literais"] = list(dict.fromkeys(st[n]["termos"]))
        st[n]["repetidos"] = {x: st[n]["termos"].count(x) for x in st[n]["literais"]
                              if st[n]["termos"].count(x) > 1}
        st[n]["termos"] = L.sem_repeticao(st[n]["termos"])
    anc = L.ancoras(pal, params)
    comp, exec_, controle = expressoes(dados["expressoes"], params, anc, st)
    par = parametros_de_qualidade(ctx, dados["expressoes"], params)
    trechos_de_prosa(dados)
    ori = orientacao(dados["revocacao"])
    crit = criterios(dados["criterios"])
    fts = fontes(ctx, dados["fontes"])
    siglas = [b["sigla"] for b in fts["bases"]]
    L._estrutural(params, "bases", [f"{b['id']} {b['sigla']} → {b['procedimento']}"
                                    for b in fts["bases"]])
    instrumentos_, ferramentas_ = instrumentos_e_ferramentas(dados["instrumentos"])
    procedimentos(dados["procedimentos"], instrumentos_, ferramentas_)
    locais = {}
    est = L.sementes(ctx.texto_sementes, siglas, ids_facetas, locais)
    copia = ctx.zotero
    fora_do_arquivo = L.junta_zotero(est, copia)
    params["sementes"] = {"valor": [f"{e['id']}: {', '.join(e['bases'])}" for e in est],
                          "origem": f"arquivo de sementes ({ctx.caminho_sementes})"}
    d = {
        "questoes": questoes(dados["questoes"]),
        "facetas": pal,
        "ancoras": anc,
        "idiomas": idiomas,
        "tabelas": tb,
        "instrumentos": insts,
        "instrumentos_por_faceta": insts_faceta,
        "strings": st,
        "expressoes": comp,
        G.PAPEL_EXECUTADA: exec_,
        G.PAPEL_CONTROLE: controle,
        "sensibilidade": par["sensibilidade"]["valor"],
        "criterios": crit,
        "recorte": L.recorte(ctx, crit, params, locais),
        "fontes": fts,
        "bases": fts["bases"],
        "limiar": par["limiar_recuperacao_sementes"]["valor"],
        "sementes": est,
        "zotero": {"versao": copia["versao"], "lida_em": copia["lida_em"],
                   "arquivo": ctx.config.valor("temporarios.zotero"), "fora": fora_do_arquivo,
                   "biblioteca": copia["biblioteca"], "colecao": copia["colecao"],
                   "via": copia.get("via") or "web", "instantaneo": ctx.copia},
        "distribuicao": L.distribuicao(est, siglas),
    }
    d["divergencia"] = par["divergencia_fidelidade"]["valor"]
    d["capacidade_filtragem"] = par["capacidade_filtragem"]
    d["orientacao"] = ori
    # Sem a escada de ajuste no arquivo, não há escada (None), e não uma escada vazia: a
    # variante que cita degrau reprova por degrau sem escada.
    d["escada"] = ori["escada"] or None
    L._parametro(ctx, params, "dimensoes_criterio", None, "conferencia.dimensoes_criterio")
    d["parametros"] = params
    d["papeis"] = L.papeis(d)
    d["locais"] = locais
    return d
