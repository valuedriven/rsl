"""Autoteste da gramática: cada elemento exigido, retirado ou deformado numa cópia do
documento, reprova com PROTOCOLO_ILEGIVEL e a mensagem nomeia o elemento. Os elementos dos
arquivos do protocolo de busca são provados em `arquivos_protocolo`; os do documento Markdown
do protocolo, que deixou de ser fonte, não têm caso.

O gerador de defeito é escolhido pelo tipo do elemento (seção, tabela, rótulo, marcador,
identificador, frase-padrão) ou, para domínio e casos sem gerador genérico, pelo nome. Elemento
exigido sem gerador faz o autoteste falhar, nomeando o elemento: a gramática não ganha
exigência que o autoteste não prove.
"""

import copy

from .. import adaptadores as A
from .. import config as CFG
from .. import contrato as CT
from .. import dominio as DOM
from ..dominio import LOCAL_DOS_TRECHOS, carrega, esquema as DE, exigidos, trechos
from ..dominio.analise import I_FOR
from ..dominio.instrumentos import I_FERR
from ..dominio.esquema import (AVALIACAO, CHAVES_PROTOCOLO, DOC, DOCUMENTOS, INSTANTANEO,
                               PROTOCOLO, valida_esquema)
from ..dominio.expressoes import PARAMETROS_QUALIDADE, T_E_PARAMETROS
from ..dominio.revocacao import I_DEGRAU_R, T_R_DIMENSOES, T_R_ESCADA
from ..dominio.sementes import TT_SEMENTES
from ..avaliacao import esquema as AE
from ..coerencia import conferir
from ..sondagens import problemas_sondagens_registradas
from ..saida import Saida
from ..termos import esquema as TE
from ..adaptadores import selo_de
from .fontes import com_fonte, fonte_de, registro_com_sondagem, selado
from . import resultado
from .textos import FORA_DA_FORMA, itens_toml, linhas_do_trecho, sub_na_linha, toml_de


# --------------------------------------------------------------- geradores por tipo
# Os elementos do documento Markdown do protocolo de busca (seção, tabela, rótulo de linha,
# marcador, frase-padrão) não se provam aqui: a forma Markdown deixou de ser contrato do
# leitor (requisitos REMOVED de `leitura-do-protocolo`), e o protocolo configurado são os dez
# arquivos TOML, cujos elementos `arquivos_protocolo.elementos` prova um a um. Decisão do
# pesquisador (2026-12-09).

def _grupo(contrato, documento):
    """As linhas do grupo do contrato cujo título nomeia o documento."""
    saida, dentro = [], False
    for linha in contrato.splitlines():
        if linha.startswith("=" * 8):
            dentro = linha.startswith(f"{'=' * 8} {documento} ")
        elif dentro:
            saida.append(linha)
    return saida

def _identificador(e, t, d):
    for idx, linha in linhas_do_trecho(t, e.secao):
        if e.padrao.search(linha):
            return sub_na_linha(t, idx, e.padrao.pattern, "99", 1), e
    return None, e


GENERICOS = {DE.Identificador: _identificador}


# ---------------------------------------------------------- geradores por elemento
def _no_primeiro_item(campo, funcao):
    """Arquivo de sementes: o campo do primeiro item editado por `funcao` (None o retira)."""
    def gera(e, t, d):
        itens = itens_toml(t, TT_SEMENTES.chave)
        valor = funcao(itens[0][campo])
        if valor is None:
            del itens[0][campo]
        else:
            itens[0][campo] = valor
        return toml_de(itens, TT_SEMENTES.chave), e
    return gera


def _tabela_toml(e, t, d):
    return t.replace(f"[[{e.chave}]]", f"[[{e.chave}-renomeada]]"), e


def _campo_toml(e, t, d):
    return _no_primeiro_item(e.chave, lambda v: None)(e, t, d)


GENERICOS.update({DE.TabelaToml: _tabela_toml, DE.CampoToml: _campo_toml})

ESPECIFICOS = {}


# ------------------------------------------- arquivos de esquema fechado (TOML)
_VAZIO = {"texto": "x", "lista de textos": ["x"], "inteiro": 1, "numero": 0.5,
          "booleano": True, "booleano ou vazio": True, "tabela de listas": {"x": ["x"]},
          "tabela de textos": {"x": "x"}, "inteiro ou texto": 1,
          "texto ou tabela": "x", "tabela": {}, "lista de tabelas": []}


def _caminho(tabela):
    """Cadeia de tabelas da raiz até `tabela` (sem a raiz)."""
    cadeia = []
    while tabela is not None and tabela.chave:
        cadeia.insert(0, tabela)
        tabela = tabela.pai
    return cadeia


def _item(tabela):
    """Item mínimo da tabela, com todo campo exigido preenchido pelo tipo."""
    item = {c.chave: copy.deepcopy(c.dominio[0] if c.dominio and c.tipo_valor == "texto"
                                   else _VAZIO[c.tipo_valor])
            for c in tabela.campos if c.exigido}
    for s in tabela.subtabelas:
        if s.exigido:
            item[s.local] = [_item(s) for _ in range(s.minimo)] if s.multipla else _item(s)
    return item


def _contem(dado, tabela, cria):
    """(contêiner, chave) onde mora a tabela no dado; com `cria`, monta o que faltar."""
    atual = dado
    cadeia = _caminho(tabela)
    for k, t in enumerate(cadeia):
        nome = t.chave if t.pai is None else t.local
        if k == len(cadeia) - 1:
            return atual, nome
        if nome not in atual:
            if not cria:
                return None, None
            atual[nome] = [_item(t)] if t.multipla else _item(t)
        atual = atual[nome][0] if t.multipla else atual[nome]
    return dado, ""


def _primeiro(dado, tabela, cria):
    conteiner, nome = _contem(dado, tabela, cria)
    if conteiner is None:
        return None
    if nome not in conteiner:
        if not cria:
            return None
        conteiner[nome] = [_item(tabela)] if tabela.multipla else _item(tabela)
    v = conteiner[nome]
    return v[0] if tabela.multipla else v


def defeito_toml(e, dado):
    """Cópia do dado com o elemento `e` retirado ou deformado; None se não se aplica."""
    dado = copy.deepcopy(dado)
    if isinstance(e, DE.TabelaFonte):
        if not e.chave:                         # raiz: chave fora do esquema
            dado["chave_fora_do_esquema"] = FORA_DA_FORMA
            return dado
        conteiner, nome = _contem(dado, e, cria=False)
        if conteiner is None or nome not in conteiner:
            return None
        del conteiner[nome]
        return dado
    if isinstance(e, DE.CampoFonte):
        if e.tabela.chave == "":
            dado.pop(e.chave, None)
            return dado
        item = _primeiro(dado, e.tabela, cria=True)
        if item is None:
            return None
        item.pop(e.chave, None)
        return dado
    if e is A.I_SD:
        lista = dado.get("sondagens") or []
        if not lista:
            return None
        # Forma antiga da sondagem: o prefixo SD, sem a letra que o distingue do degrau.
        lista[0]["id"] = "SD" + lista[0]["id"].removeprefix(A.I_SD.prefixo)
        return dado
    if e is A.I_RET:
        for s in dado.get("sondagens") or []:
            for l in s.get("leituras") or []:
                if "relacao" in l:
                    l["relacao"] = l["relacao"].replace(A.I_RET.prefixo,
                                                        I_DEGRAU_R.prefixo)
                    return dado
        return None
    return None


def _casos_toml(ctx, g, d, e):
    """Elemento de arquivo TOML de esquema fechado: fonte, exceções ou resultado de
    sondagem."""
    if e.documento == A.F:
        if e is A.I_RET:
            def tem_relacao(sigla):
                return any("relacao" in l
                           for s in fonte_de(ctx, d, sigla).get("sondagens") or []
                           for l in s.get("leituras") or [])
            alvo = next((b["sigla"] for b in d["bases"] if tem_relacao(b["sigla"])), None)
            if alvo is None:
                g.falha(f"mutação não aplicada: {e.rotulo} (nenhuma base declara `relacao`)")
                return
        else:
            alvo = next((b["sigla"] for b in d["bases"]
                         if _primeiro(fonte_de(ctx, d, b["sigla"]),
                                      getattr(e, "tabela", e)
                                      if not isinstance(e, DE.Identificador)
                                      else A.T_SONDAGENS, cria=False) is not None),
                        d["bases"][0]["sigla"])
        dado = fonte_de(ctx, d, alvo)
        mutante = defeito_toml(e, dado)
        trechos = (e.rotulo,)
        if e is A.I_SD:
            trechos = (e.rotulo, alvo, mutante["sondagens"][0]["id"],
                       f"fora da forma {A.I_SD.prefixo}n")
        elif e is A.I_RET:
            sd = next(s["id"] for s in dado.get("sondagens") or []
                      if any("relacao" in l for l in s.get("leituras") or []))
            trechos = (e.rotulo, alvo, sd, f"{A.I_RET.prefixo}<k>")

        def executa(m):
            return conferir(com_fonte(ctx, alvo, m))
        g.espera(f"{e.rotulo} [{alvo}] retirado ou deformado", mutante, dado, executa,
                 Saida.PROTOCOLO_ILEGIVEL, trechos)
        return
    if e.documento == TE.X:
        import tomllib
        dado = tomllib.loads(ctx.texto_termos)
        mutante = defeito_toml(e, dado)

        def executa(m):
            partes = []
            for chave in ("termos", "palavras"):
                if chave in m:
                    partes.append(toml_de(m[chave], chave) if isinstance(m[chave], list)
                                  else f"{chave} = 1\n")
            return conferir(ctx.com_termos("\n".join(partes)))
        g.espera(f"{e.rotulo} retirado ou deformado", mutante, dado, executa,
                 Saida.PROTOCOLO_ILEGIVEL, (e.rotulo,))
        return
    # Resultado de sondagem no bloco do `sondagens.toml`: campo retirado de um resultado
    # válido e selado (o selo se recalcula, para que o único defeito seja o injetado).
    sigla, dado = registro_com_sondagem(ctx, d)
    if dado is None:
        g.falha(f"mutação não aplicada: {e.rotulo} (nenhuma base declara sondagem)")
        return
    T = A.TABELA_RESULTADOS

    def problemas(x):
        return problemas_sondagens_registradas(com_fonte(ctx, sigla, x), d)
    mut = copy.deepcopy(dado)
    if isinstance(e, DE.CampoFonte):
        r = mut[T][-1]
        r.pop(e.chave)
        if e.chave != "selo":
            mut[T][-1] = selado(r)
            mut[T][-1].pop(e.chave, None)
            mut[T][-1]["selo"] = selo_de(mut[T][-1])
        trecho = e.chave
    else:
        mut[T] = [{"nao": "tabela"}, "nem tabela"]
        trecho = "não é tabela"
    antes = problemas(dado)
    depois = problemas(mut)
    g.testa(f"reprovou: {e.rotulo} [{sigla}] retirado ou deformado",
            not antes and any(trecho in x for x in depois),
            f"antes {antes[:1]}, depois {depois[:1]}")
    if isinstance(e, DE.TabelaFonte):
        # Esquema fechado: campo que a declaração não traz reprova.
        declarados = {c.chave for c in e.campos}
        desconhecido = next(n for n in (f"campo_fora_do_esquema_{k}" for k in range(1000))
                            if n not in declarados)
        mut = copy.deepcopy(dado)
        mut[T][-1][desconhecido] = FORA_DA_FORMA
        mut[T][-1] = selado(mut[T][-1])
        depois = problemas(mut)
        g.testa(f"reprovou: campo desconhecido em {e.rotulo} [{sigla}]",
                not antes and any("fora do esquema" in x and desconhecido in x
                                  for x in depois),
                f"antes {antes[:1]}, depois {depois[:1]}")


def _casos_avaliacao(ctx, g, e):
    """Elemento do arquivo de avaliação: o esquema é a única forma, e a mutação é no dado
    TOML, não no protocolo nem no arquivo de sementes."""
    import tomllib                                                   # noqa: PLC0415
    texto = ctx.texto_avaliacao
    if not texto.strip():
        g.falha(f"mutação não aplicada: {e.rotulo} (arquivo de avaliação ausente)")
        return
    dado = tomllib.loads(texto)
    mutante = defeito_toml(e, dado)
    if mutante is None or mutante == dado:
        g.falha(f"mutação não aplicada: {e.rotulo}")
        return

    def executa(m):
        valida_esquema(m, AVALIACAO, AE.T_RAIZ_AVAL)
    g.espera(f"{e.rotulo} do arquivo de avaliação retirado ou deformado", mutante, dado,
             executa, Saida.PROTOCOLO_ILEGIVEL, (e.rotulo,))


def _casos_corpus(ctx, g, e):
    """Elemento exigido do instantâneo das chaves: o documento mínimo tem as três etapas,
    cada uma com uma origem e as chaves, e a mutação é no dado TOML. O arquivo ausente é
    aceito; aqui se prova o esquema da declaração, não a presença do arquivo."""
    from ..auditoria_corpus import esquema as EC                        # noqa: PLC0415
    dado = {"data_hora": "2026-01-01T00:00:00+00:00"}
    for etapa in EC.ETAPAS:
        dado[etapa] = {"colecao": "AB12CD34", "chaves": ["AUTO0001"]}
    mutante = defeito_toml(e, dado)
    if mutante is None or mutante == dado:
        g.falha(f"mutação não aplicada: {e.rotulo}")
        return

    def executa(m):
        valida_esquema(m, INSTANTANEO, EC.T_RAIZ_INST)
    g.espera(f"{e.rotulo} do instantâneo retirado ou deformado", mutante, dado, executa,
             Saida.PROTOCOLO_ILEGIVEL, (e.rotulo,))


def _por_ramo(ctx, g, ramo):
    """Os casos dos elementos exigidos cujo ramo (TOML, avaliação, corpus,
    genérico) é `ramo`; a soma dos ramos é o laço único anterior."""
    d = ctx.protocolo()
    fatia = None
    if ramo.startswith("toml-estrategia-"):          # a estratégia, em fatias de elementos
        ramo, fatia = "toml-estrategia", int(ramo.rsplit("-", 1)[1])
    n_estrategia = -1
    for e in exigidos():
        if e.documento == PROTOCOLO or e.documento in DOC.values():
            continue                    # Markdown sem caso; os dez arquivos, em `arquivos_protocolo`
        if e.documento == A.F:
            r = "toml-estrategia"
        elif e.documento == TE.X:
            r = "toml-termos"
        elif e.documento == A.R:
            r = "toml-sondagens"
        elif e.documento == AVALIACAO:
            r = "avaliacao"
        elif e.documento == INSTANTANEO:
            r = "corpus"
        else:
            r = "generico"
        if r == "toml-estrategia":
            n_estrategia += 1
            if fatia is not None and n_estrategia % FATIAS_DA_ESTRATEGIA != fatia:
                continue
        if r != ramo:
            continue
        if r.startswith("toml"):
            _casos_toml(ctx, g, d, e)
            continue
        if r == "avaliacao":
            _casos_avaliacao(ctx, g, e)
            continue
        if r == "corpus":
            _casos_corpus(ctx, g, e)
            continue
        gerador = ESPECIFICOS.get(e) or GENERICOS.get(type(e))
        if gerador is None or (isinstance(e, DE.Dominio) and e not in ESPECIFICOS):
            g.falha(f"elemento exigido sem gerador de defeito: {e.rotulo} ({e.documento})")
            continue
        original = ctx.texto_sementes

        def executa(m):
            return conferir(ctx.com_sementes(m))
        mutante, nomeado = gerador(e, original, d)
        g.espera(f"{e.rotulo} retirado ou deformado", mutante, original, executa,
                 Saida.PROTOCOLO_ILEGIVEL, (nomeado.rotulo,))


FATIAS_DA_ESTRATEGIA = 4


def _fatia_da_estrategia(k):
    def casos(ctx, g):
        _por_ramo(ctx, g, f"toml-estrategia-{k}")
    return casos


casos_toml_estrategia = tuple(_fatia_da_estrategia(k) for k in range(FATIAS_DA_ESTRATEGIA))


def casos_toml_termos(ctx, g):
    _por_ramo(ctx, g, "toml-termos")
    _casos_termos_dominio_e_consulta(ctx, g)


def _casos_termos_dominio_e_consulta(ctx, g):
    """Os casos do arquivo de termos que o laço dos exigidos não gera: valor fora do domínio
    de cada campo de `[[termos]]` que declara domínio (gerados da declaração), o campo de nome
    antigo `termo_informado` e a coerência entre `origem_da_consulta` e `consultado_em`. Todos
    reprovam com PROTOCOLO_ILEGIVEL, nomeando o campo. O controle de cada caso é a tabela sem
    o defeito, que a leitura aceita."""
    import tomllib                                                   # noqa: PLC0415
    dado = tomllib.loads(ctx.texto_termos)
    if not dado.get("termos"):
        g.falha("arquivo de termos da base do autoteste sem [[termos]]")
        return

    def executa(m):
        partes = [toml_de(m[c], c) for c in ("termos", "palavras") if c in m]
        return conferir(ctx.com_termos("\n".join(partes)))

    def com(mexe):
        m = copy.deepcopy(dado)
        mexe(m["termos"][0])
        return m
    cod, msgs = resultado(lambda: executa(dado))
    g.testa("controle: o arquivo de termos da base, sem defeito, não reprova a leitura",
            cod != Saida.PROTOCOLO_ILEGIVEL, f"{cod.name} {msgs[:1]}")
    for c in TE.T_TERMOS.campos:
        if not c.dominio or c.tipo_valor != "texto":
            continue
        mutante = com(lambda t, c=c: t.update({c.chave: FORA_DA_FORMA}))
        if c.chave == "origem_da_consulta":
            mutante["termos"][0].setdefault("consultado_em", "2026-01-01")
        g.espera(f"{c.rotulo} fora do domínio", mutante, dado, executa,
                 Saida.PROTOCOLO_ILEGIVEL, (c.chave, FORA_DA_FORMA))
    g.espera("campo de nome antigo `termo_informado` no arquivo de termos",
             com(lambda t: t.update({"termo_informado": t["termo"]})), dado, executa,
             Saida.PROTOCOLO_ILEGIVEL, ("termo_informado", "desconhecido"))
    def so(campo):
        def mexe(t):
            for x in ("consultado_em", "origem_da_consulta"):
                t.pop(x, None)
            t[campo] = "2026-01-01" if campo == "consultado_em" else "automática"
        return mexe
    g.espera("`consultado_em` sem `origem_da_consulta`", com(so("consultado_em")), dado,
             executa, Saida.PROTOCOLO_ILEGIVEL, ("origem_da_consulta",))
    g.espera("`origem_da_consulta` sem `consultado_em`", com(so("origem_da_consulta")), dado,
             executa, Saida.PROTOCOLO_ILEGIVEL, ("consultado_em",))


def casos_toml_sondagens(ctx, g):
    _por_ramo(ctx, g, "toml-sondagens")


def casos_avaliacao(ctx, g):
    _por_ramo(ctx, g, "avaliacao")


def casos_corpus(ctx, g):
    _por_ramo(ctx, g, "corpus")


def casos_genericos(ctx, g):
    _por_ramo(ctx, g, "generico")


def casos_contrato(ctx, g):
    elementos = exigidos()
    g.testa("o protocolo configurado são os dez arquivos TOML (equivalente: "
            "`arquivos-do-protocolo`)",
            all(ctx.arquivos_do_protocolo.get(c) for c in CHAVES_PROTOCOLO),
            "falta um dos dez arquivos")
    # O contrato exibe o que o leitor exige, nos grupos dos arquivos TOML: a tabela de
    # parâmetros, opcional, com as cinco chaves e a forma do valor de cada uma; a orientação e a
    # escada, com os domínios; e o campo de cada trecho que remete aos parâmetros pelo nome. A
    # forma Markdown anterior à decomposição não é contrato.
    contrato = CT.contrato()
    g.testa("gramatica mostrar traz a tabela de parâmetros, opcional, com as cinco chaves "
            "e a forma do valor",
            all(x in contrato for x in
                (f"[{DE.OPCIONAL:<9}] {T_E_PARAMETROS.rotulo}",
                 *PARAMETROS_QUALIDADE, *PARAMETROS_QUALIDADE.values())),
            "falta a tabela, uma chave ou a forma do valor")
    g.testa("gramatica mostrar traz a orientação e a escada de ajuste, opcional, com os "
            "domínios",
            all(x in contrato for x in
                (T_R_DIMENSOES.rotulo, f"[{DE.OPCIONAL:<9}] {T_R_ESCADA.rotulo}",
                 *(c.rotulo for c in T_R_ESCADA.campos)))
            and all(v in contrato for v in ("Revocação", "Precisão", "Equilíbrio")),
            "falta a orientação, a escada, um campo ou um domínio")
    sem_nome = [nome for nome, (tab, *_x) in LOCAL_DOS_TRECHOS.items()
                if "pelo nome" not in "\n".join(_grupo(contrato, tab.documento))]
    g.testa("gramatica mostrar diz, no arquivo de cada trecho que aplica um parâmetro, que ele "
            "cita o parâmetro pelo nome",
            len(LOCAL_DOS_TRECHOS) == len(trechos()) and not sem_nome, repr(sem_nome))
    from ..dominio.controle_terminologico import F_CT_EXCLUIDOS       # noqa: PLC0415
    g.testa("gramatica mostrar traz a seção `[excluidos]`, opcional, com a forma e a "
            "descrição",
            f"[{DE.OPCIONAL:<9}] {F_CT_EXCLUIDOS.rotulo}" in contrato
            and f"forma: {F_CT_EXCLUIDOS.forma()}" in contrato
            and "[excluidos]" in contrato and F_CT_EXCLUIDOS.descricao in contrato
            and F_CT_EXCLUIDOS.exigencia == DE.OPCIONAL,
            "falta a seção, a forma, a marca de opcional ou a descrição")
    g.testa("gramatica mostrar não traz a forma Markdown do protocolo de busca",
            f"{'=' * 8} {PROTOCOLO}\n" not in contrato, "sobra o grupo da forma Markdown")
    # Um grupo por chave do protocolo de busca, com cada tabela (pelo nome de exibição) e cada
    # campo exigido; o protocolo legível não tem grupo. Retirado um elemento da declaração, o
    # contrato deixa de trazê-lo e o caso falha.
    grupos = [f"{'=' * 8} {DOC[c]} " for c in CHAVES_PROTOCOLO]
    g.testa("gramatica mostrar traz um grupo por chave do protocolo de busca",
            all(x in contrato for x in grupos) and "[protocolo] busca" not in contrato,
            "falta o grupo de uma chave, ou sobra o da chave antiga")
    faltam = [e.rotulo for c in CHAVES_PROTOCOLO for e in DE.ELEMENTOS
              if e.documento == DOC[c] and e.exigido and e.rotulo not in contrato]
    g.testa("gramatica mostrar traz cada elemento exigido dos dez arquivos do protocolo",
            not faltam, f"faltam {faltam[:3]}")
    g.testa("gramatica mostrar traz o nome de exibição de cada tabela e a prosa como prosa",
            all(f"«{e.exibicao}»" in contrato for e in DE.ELEMENTOS
                if isinstance(e, DE.TabelaFonte) and e.exibicao)
            and "prosa: texto humano" in contrato, "falta o nome de exibição ou a marca")
    # Informações gerais e análise no contrato: cada grupo traz as suas tabelas, com o nome
    # de exibição, e os campos de prosa marcados como tais.
    for chave in ("geral", "analise"):
        grupo = "\n".join(_grupo(contrato, DOC[chave]))
        tabelas = [e.rotulo for e in DE.ELEMENTOS
                   if isinstance(e, DE.TabelaFonte) and e.documento == DOC[chave] and e.chave]
        faltam = [x for x in tabelas if x not in grupo]
        g.testa(f"gramatica mostrar traz o grupo de {DOC[chave]} com as tabelas e a prosa "
                f"marcada",
                not faltam and "prosa: texto humano" in grupo,
                f"faltam {faltam[:3]}" + ("" if "prosa: texto humano" in grupo
                                          else "; sem a marca de prosa"))
    niveis = "\n".join(_grupo(contrato, DOC["analise"]))
    g.testa("gramatica mostrar traz a forma dos níveis de formalização no grupo de analise",
            I_FOR.rotulo in niveis and I_FOR.forma() in niveis,
            "falta o identificador FORn ou a sua forma")
    # Campo desconhecido em `[protocolo] geral` reprova nomeando a tabela e o campo; com a
    # conferência do esquema desligada para `geral`, o caso falha.
    import tomllib                                                   # noqa: PLC0415
    from .. import arquivos as ARQ                                    # noqa: PLC0415
    geral = tomllib.loads(ctx.arquivos_do_protocolo["geral"])
    mutante = copy.deepcopy(geral)
    mutante["campo_nao_declarado"] = "x"

    def executa(m):
        return carrega(ctx.com_arquivo("geral", ARQ.documento(m)))
    g.espera("campo desconhecido em `[protocolo] geral`", mutante, geral, executa,
             Saida.PROTOCOLO_ILEGIVEL,
             ("[protocolo] geral", "raiz do arquivo", "campo_nao_declarado"))
    original = DE.valida_esquema
    DE.valida_esquema = lambda *a, **k: None
    try:
        cod, msgs = resultado(lambda: executa(mutante))
    finally:
        DE.valida_esquema = original
    g.testa("com a conferência do esquema desligada, o caso do campo desconhecido em geral "
            "falha",
            not (cod == Saida.PROTOCOLO_ILEGIVEL
                 and any("campo_nao_declarado" in m for m in msgs)),
            f"{msgs[:1]}")
    g.testa("gramatica mostrar diz que o protocolo legível é gerado por `protocolo gerar`",
            "protocolo gerar" in contrato, "falta a remissão")
    # Grupo do modelo do protocolo, derivado de SECOES_LEGIVEIS: cada marcador admitido, a
    # origem `[protocolo]` e se é opcional; e uma seção nova declarada aparece sem edição de
    # outro arquivo.
    grupo_modelo = _grupo(contrato, "[gestao] modelo_protocolo")
    texto_modelo = "\n".join(grupo_modelo)
    faltam_marcadores = [s.id for s in DOM.SECOES_LEGIVEIS
                         if f"${{{s.id}}}" not in texto_modelo]
    faltam_origens = [s.chave for s in DOM.SECOES_LEGIVEIS
                      if s.chave and f"arquivo `{DOC[s.chave]}`" not in texto_modelo]
    linha_modelo = {s.id: next((x for x in grupo_modelo if f"${{{s.id}}}" in x), "")
                    for s in DOM.SECOES_LEGIVEIS}
    errados_opc = [s.id for s in DOM.SECOES_LEGIVEIS
                   if f"opcional: {'sim' if s.opcional else 'não'}"
                   not in linha_modelo[s.id]]
    g.testa("gramatica mostrar traz o grupo do modelo do protocolo com um marcador por seção "
            "declarada, a origem e a marca de opcional",
            bool(grupo_modelo) and not faltam_marcadores and not faltam_origens
            and not errados_opc,
            f"marcadores {faltam_marcadores[:3]}; origens {faltam_origens[:3]}; "
            f"opcionais {errados_opc[:3]}")
    g.testa("gramatica mostrar traz no grupo do modelo as seções de geral e analise",
            any(s.chave == "geral" and f"${{{s.id}}}" in texto_modelo
                for s in DOM.SECOES_LEGIVEIS)
            and any(s.chave == "analise" and f"${{{s.id}}}" in texto_modelo
                    for s in DOM.SECOES_LEGIVEIS),
            "falta marcador de geral ou de analise")
    original_secoes = DOM.SECOES_LEGIVEIS
    nova = DOM.SecaoLegivel("secao_do_ensaio", 3, "Seção do ensaio", "geral")
    try:
        DOM.SECOES_LEGIVEIS = (*original_secoes, nova)
        modelo_novo = "\n".join(_grupo(CT.contrato(), "[gestao] modelo_protocolo"))
    finally:
        DOM.SECOES_LEGIVEIS = original_secoes
    g.testa("seção nova declarada: o marcador dela aparece no grupo do modelo, sem edição de "
            "outro arquivo",
            "${secao_do_ensaio}" in modelo_novo, "marcador ausente")
    # Grupo do modelo do plano, derivado das chaves de `[gestao.plano]`: cada marcador
    # admitido; uma chave nova no esquema aparece sem edição de outro arquivo.
    grupo_plano = "\n".join(_grupo(contrato, "[gestao] modelo_plano"))
    chaves_plano = [x.rsplit(".", 1)[1] for x in CFG.folhas("gestao.plano")]
    faltam_plano = [x for x in chaves_plano if f"${{{x}}}" not in grupo_plano]
    g.testa("gramatica mostrar traz o grupo do modelo do plano com um marcador por chave de "
            "`[gestao.plano]`",
            bool(grupo_plano) and not faltam_plano,
            f"marcadores {faltam_plano[:3]}")
    g.testa("gramatica mostrar diz que o plano legível é gerado por `projeto gerar --plano`",
            "projeto gerar --plano" in contrato, "falta a remissão")
    original_esquema = CFG.ESQUEMA
    gestao = tuple({"plano": (*e["plano"], "secao_do_ensaio")} if isinstance(e, dict) else e
                   for e in original_esquema["gestao"])
    try:
        CFG.ESQUEMA = {**original_esquema, "gestao": gestao}
        modelo_plano_novo = "\n".join(_grupo(CT.contrato(), "[gestao] modelo_plano"))
    finally:
        CFG.ESQUEMA = original_esquema
    g.testa("chave nova em `[gestao.plano]`: o marcador dela aparece no grupo do modelo do "
            "plano, sem edição de outro arquivo",
            "${secao_do_ensaio}" in modelo_plano_novo, "marcador ausente")
    g.testa("gramatica mostrar traz as formas de identificador FERn e FORn",
            all(x.forma() in contrato for x in (I_FERR, I_FOR)),
            "falta a forma FERn ou FORn")
    # Prefixo único por família: o contrato aprova no estado corrente e reprova com um
    # prefixo repetido plantado, nomeando o prefixo e as famílias.
    compartilhados = DE.prefixos_compartilhados()
    g.testa("gramatica mostrar: nenhum prefixo de identificador serve a duas famílias",
            not compartilhados, f"{compartilhados}")
    original_elementos = list(DE.ELEMENTOS)
    try:
        repetido = DE.Identificador("sintetico_repetido", A.F, None, A.I_SD.prefixo)
        cod_rep, msgs_rep = resultado(CT.contrato)
        cod_direto, msgs_direto = resultado(DE.confere_prefixos)
    finally:
        DE.ELEMENTOS[:] = original_elementos
    g.testa("prefixo repetido plantado reprova o contrato, nomeando o prefixo e as famílias",
            cod_rep == Saida.PROTOCOLO_ILEGIVEL
            and cod_direto == Saida.PROTOCOLO_ILEGIVEL
            and any(A.I_SD.prefixo in m and "sintetico_repetido" in m
                    and A.I_SD.rotulo in m for m in (*msgs_rep, *msgs_direto)),
            f"{cod_rep.name} {msgs_rep[:1]} {msgs_direto[:1]}")
    g.testa("prefixo repetido não permanece entre famílias depois do caso",
            not DE.prefixos_compartilhados(), f"{DE.prefixos_compartilhados()}")
    # A pasta da base: os nomes fixos, um a um, e a natureza de cada arquivo. O cabeçalho
    # deriva a contagem de `ARQUIVOS_DA_PASTA`; um arquivo novo sem natureza declarada, ou um
    # cabeçalho com contagem fixa, reprovam.
    naturezas = {
        "edita-se": [A.arquivo(p) for p in A.ARQUIVOS_EDITAVEIS],
        "saída de geração": [A.arquivo(p) for p in A.ARQUIVOS_DA_PASTA
                             if p not in A.ARQUIVOS_EDITAVEIS
                             and p not in A.ARQUIVOS_DO_FLUXO],
        "escrito só pelo fluxo de execução": [A.arquivo(p) for p in A.ARQUIVOS_DO_FLUXO],
    }
    faltam_pasta = [n for n in A.NOMES_DA_PASTA if n not in contrato]
    sem_natureza = [n for tipo, nomes in naturezas.items() for n in nomes
                    if f"{n} ({tipo})" not in contrato]
    cabecalho = f"{len(A.NOMES_DA_PASTA)} arquivos de nome fixo"
    g.testa("gramatica mostrar nomeia os cinco arquivos da pasta da base e a natureza de "
            "cada um",
            not faltam_pasta and not sem_natureza and cabecalho in contrato,
            f"faltam {faltam_pasta}; sem natureza {sem_natureza}; cabeçalho "
            f"{cabecalho!r} {'presente' if cabecalho in contrato else 'ausente'}")
    por_doc = {doc: len([e for e in elementos if e.documento == doc]) for doc in DOCUMENTOS}
    print("  (" + ", ".join(f"{n} de {doc}" for doc, n in por_doc.items())
          + " exigidos na gramática)")
