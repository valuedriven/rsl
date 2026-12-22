"""Domínio do protocolo de busca: as entidades da revisão, cada uma no seu módulo, com a
forma (declarações do esquema), a leitura e as regras; e a interface de carga.

Este pacote é a camada de baixo: não importa `adaptadores`, `busca`, `termos`, `avaliacao`,
`contexto`, `contrato` nem `__main__`.  `carrega(ctx)` devolve o `dict` de entidades que os
consumidores leem, e `sementes_do_arquivo(ctx)` a leitura de sementes sem o casamento com a
cópia do Zotero.
"""

from typing import NamedTuple

from ..arquivos import TOMLDecodeError, le_toml
from . import comum as C
from . import esquema as DE
from .analise import (F_A_AVALIACAO, F_A_BUSCA_RETROSPECTIVA, F_A_COBERTURA,  # noqa: F401
                      F_A_FORMALIZACAO, F_A_GRANULARIDADE, F_A_LIMITACOES,
                      F_A_RASTREABILIDADE, F_A_SINTESE, T_A_AUSENCIAS, T_A_NIVEIS,
                      T_A_PARAMETROS, T_A_RAIZ, T_A_REGISTROS, T_A_VERSAO)
from .controle_terminologico import (MARCADORES_SEM_EQUIVALENTE,  # noqa: F401
                                     SEM_EQUIVALENTE, T_CT_INSTRUMENTOS, T_CT_QUADROS,
                                     T_CT_RAIZ, LINHAS_CT, LINHAS, S_INSTRUMENTOS,
                                     S_CONTROLE)
from .criterios import T_C_CRITERIOS, T_C_RAIZ
from .expressoes import (T_E_EXPRESSOES, T_E_NOTAS,  # noqa: F401
                         T_E_PARAMETROS, T_E_RAIZ, T_E_STRINGS, TRECHO_NOTA_GERAL,
                         TRECHO_USO_GERAL)
from .fontes import (S_ACERVOS, S_FONTES, S_SEMENTES,  # noqa: F401
                     TITULO_ACERVOS, TITULO_ACERVOS_PESSOAIS, TITULO_SEMENTES,
                     T_F_BASES, T_F_RAIZ, TRECHO_REGRA)
from .geral import (F_G_ABORDAGEM, F_G_AGENCIAS, F_G_CODIGO,  # noqa: F401
                    F_G_EQUIPE, F_G_OBJETO_ESTUDO, F_G_PROJETO, F_G_TEMATICA,
                    F_G_TITULO, F_G_VINCULO, TITULO_ETAPA_1, TITULO_ETAPA_2,
                    T_G_BIBLIOTECAS, T_G_ESTUDOS, T_G_OBRAS, T_G_RAIZ, T_G_RECORTES)
from .instrumentos import T_I_FERRAMENTAS, T_I_INSTRUMENTOS, T_I_RAIZ
from .procedimentos import T_P_PROCEDIMENTOS, T_P_RAIZ
from .questoes import T_Q_ESPECIFICAS, T_Q_FACETAS, T_Q_RAIZ
from .revocacao import T_R_DIMENSOES, T_R_ESCADA, T_R_RAIZ, TRECHO_ESCADA

# A raiz de cada arquivo, onde a chave fora do esquema reprova.
RAIZ_DO_PROTOCOLO = {"geral": T_G_RAIZ, "questoes": T_Q_RAIZ,
                     "controle_terminologico": T_CT_RAIZ,
                     "expressoes": T_E_RAIZ, "criterios": T_C_RAIZ, "revocacao": T_R_RAIZ,
                     "fontes": T_F_RAIZ, "procedimentos": T_P_RAIZ,
                     "instrumentos": T_I_RAIZ, "analise": T_A_RAIZ}

# Onde cada trecho que aplica um parâmetro de qualidade mora nos arquivos: (tabela, campo e,
# para as tabelas de lista, o `id` ou `item` do registro). O trecho se confere no campo de
# prosa, que o leitor não lê para extrair valor; só se confere que cita o parâmetro pelo nome.
# Marca o trecho que se localiza pela classe declarada, e não por um identificador fixo: o `id`
# lido da expressão de classe `geral`.
PELA_CLASSE = "classe:geral"
LOCAL_DOS_TRECHOS = {
    TRECHO_USO_GERAL.nome: (T_E_EXPRESSOES, "id", PELA_CLASSE, "uso_resultados"),
    TRECHO_NOTA_GERAL.nome: (T_E_NOTAS, "item", PELA_CLASSE, "regra"),
    TRECHO_ESCADA.nome: (T_R_RAIZ, None, None, "escada_regra"),
    TRECHO_REGRA.nome: (T_F_RAIZ, None, None, "conjunto_semente"),
}

# O trecho que mora em linhas dentro de um campo de prosa maior, achado pelo padrão do trecho;
# os demais são o campo inteiro.
TRECHOS_POR_LINHA = {TRECHO_REGRA.nome}

class SecaoLegivel(NamedTuple):
    """Uma seção do protocolo legível: `id` é o marcador do modelo; `chave` é o arquivo de
    `[protocolo]` de onde a seção vem (None nos agrupamentos sem corpo); `titulo` vazio numa
    seção sem título, cujo corpo sai logo após o marcador."""
    id: str
    nivel: int
    titulo: str
    chave: str | None
    elemento: object | None = None
    opcional: bool = False


# Ordem, títulos e níveis do protocolo legível, gerado por `protocolo gerar`. O gerador e as
# mensagens usam estas declarações, sem repetir o título; os níveis valem no documento
# consolidado (os títulos de agrupamento são texto do modelo).
SECOES_LEGIVEIS = (
    SecaoLegivel("identificacao", 3, "", "geral", T_G_RAIZ),
    SecaoLegivel("etapa_1", 3, TITULO_ETAPA_1, "geral"),
    SecaoLegivel("obras_referencia", 4, T_G_OBRAS.exibicao, "geral", T_G_OBRAS),
    SecaoLegivel("bibliotecas", 4, T_G_BIBLIOTECAS.exibicao, "geral", T_G_BIBLIOTECAS),
    SecaoLegivel("estudos_iniciais", 4, T_G_ESTUDOS.exibicao, "geral", T_G_ESTUDOS),
    SecaoLegivel("etapa_2", 3, TITULO_ETAPA_2, "geral"),
    SecaoLegivel("tematica", 4, F_G_TEMATICA.exibicao, "geral", F_G_TEMATICA),
    SecaoLegivel("abordagem", 4, F_G_ABORDAGEM.exibicao, "geral", F_G_ABORDAGEM),
    SecaoLegivel("objeto_estudo", 4, F_G_OBJETO_ESTUDO.exibicao, "geral",
                 F_G_OBJETO_ESTUDO),
    SecaoLegivel("recortes", 4, T_G_RECORTES.exibicao, "geral", T_G_RECORTES),
    SecaoLegivel("questao_revisao", 3, "Questão de revisão", "questoes"),
    SecaoLegivel("questao_geral", 4, "Questão geral de revisão", "questoes", T_Q_RAIZ),
    SecaoLegivel("questoes_especificas", 4, T_Q_ESPECIFICAS.exibicao, "questoes",
                 T_Q_ESPECIFICAS),
    SecaoLegivel("facetas", 3, T_Q_FACETAS.exibicao, "questoes", T_Q_FACETAS),
    SecaoLegivel("quadros_terminologicos", 3, T_CT_QUADROS.exibicao,
                 "controle_terminologico", T_CT_QUADROS),
    SecaoLegivel("instrumentos_ct", 3, T_CT_INSTRUMENTOS.exibicao,
                 "controle_terminologico", T_CT_INSTRUMENTOS),
    SecaoLegivel("strings", 3, T_E_STRINGS.exibicao, "expressoes", T_E_STRINGS),
    SecaoLegivel("expressoes", 3, T_E_EXPRESSOES.exibicao, "expressoes", T_E_EXPRESSOES),
    SecaoLegivel("notas_operacionais", 4, T_E_NOTAS.exibicao, "expressoes", T_E_NOTAS,
                 opcional=True),
    SecaoLegivel("parametros_qualidade", 4, T_E_PARAMETROS.exibicao, "expressoes",
                 T_E_PARAMETROS, opcional=True),
    SecaoLegivel("criterios", 4, T_C_CRITERIOS.exibicao, "criterios", T_C_CRITERIOS),
    SecaoLegivel("fontes_informacao", 4, S_FONTES.titulo, None),
    SecaoLegivel("dimensoes", 5, T_R_DIMENSOES.exibicao, "revocacao", T_R_DIMENSOES),
    SecaoLegivel("escada", 6, T_R_ESCADA.exibicao, "revocacao", T_R_ESCADA, opcional=True),
    SecaoLegivel("bases", 5, T_F_BASES.exibicao, "fontes", T_F_BASES),
    SecaoLegivel("acervos", 5, S_ACERVOS.titulo, "fontes", T_F_RAIZ),
    SecaoLegivel("acervos_pessoais", 5, TITULO_ACERVOS_PESSOAIS, "fontes", T_F_RAIZ,
                 opcional=True),
    SecaoLegivel("sementes", 5, S_SEMENTES.titulo, "fontes", T_F_RAIZ),
    SecaoLegivel("procedimentos", 3, T_P_PROCEDIMENTOS.exibicao, "procedimentos",
                 T_P_PROCEDIMENTOS),
    SecaoLegivel("instrumentos", 3, T_I_INSTRUMENTOS.exibicao, "instrumentos",
                 T_I_INSTRUMENTOS),
    SecaoLegivel("ferramentas", 3, T_I_FERRAMENTAS.exibicao, "instrumentos",
                 T_I_FERRAMENTAS),
    SecaoLegivel("extracao", 3, "Extração dos dados", "instrumentos", T_I_RAIZ),
    SecaoLegivel("avaliacao_validacao", 3, F_A_AVALIACAO.exibicao, "analise",
                 F_A_AVALIACAO),
    SecaoLegivel("limitacoes", 3, F_A_LIMITACOES.exibicao, "analise", F_A_LIMITACOES),
    SecaoLegivel("sintese", 3, F_A_SINTESE.exibicao, "analise", F_A_SINTESE),
    SecaoLegivel("busca_retrospectiva", 3, F_A_BUSCA_RETROSPECTIVA.exibicao, "analise",
                 F_A_BUSCA_RETROSPECTIVA),
    SecaoLegivel("rastreabilidade", 3, F_A_RASTREABILIDADE.exibicao, "analise",
                 F_A_RASTREABILIDADE),
    SecaoLegivel("parametros_analise", 3, "Parâmetros de análise", "analise",
                 T_A_PARAMETROS),
    SecaoLegivel("cobertura_conceitual", 4, F_A_COBERTURA.exibicao, "analise",
                 F_A_COBERTURA),
    SecaoLegivel("granularidade", 4, F_A_GRANULARIDADE.exibicao, "analise",
                 F_A_GRANULARIDADE),
    SecaoLegivel("formalizacao", 4, F_A_FORMALIZACAO.exibicao, "analise",
                 F_A_FORMALIZACAO),
    SecaoLegivel("niveis_formalizacao", 3, T_A_NIVEIS.exibicao, "analise", T_A_NIVEIS),
    SecaoLegivel("ausencias", 3, T_A_AUSENCIAS.exibicao, "analise", T_A_AUSENCIAS),
    SecaoLegivel("registros", 3, T_A_REGISTROS.exibicao, "analise", T_A_REGISTROS),
    SecaoLegivel("versoes", 3, T_A_VERSAO.exibicao, "analise", T_A_VERSAO),
)

# Título de remissão de cada chave de `[protocolo]` cujo conteúdo está no protocolo
# consolidado: no documento gerado, a citação `` `[protocolo] <chave>` `` vira esse título
# sem crase, mantendo o que a segue. O gerador confere que cada título é título de seção do
# documento (design da change 32, decisão 7).
TITULOS_DE_REMISSAO = {
    "geral": "Informações gerais",
    "questoes": "Questão de revisão",
    "controle_terminologico": "Controle terminológico",
    "expressoes": "Expressões de busca",
    "criterios": "Critérios de elegibilidade",
    "revocacao": "Objetivos da pesquisa e nível de revocação",
    "fontes": "Fontes de informação",
    "procedimentos": "Procedimentos",
    "instrumentos": "Instrumentos",
    "analise": "Análise",
}


def tabelas_do_protocolo(chave):
    """As tabelas do arquivo `[protocolo] <chave>`, na ordem da declaração."""
    return [e for e in DE.ELEMENTOS if isinstance(e, DE.TabelaFonte)
            and e.documento == DE.DOC[chave]]


def exigidos(documento=None):
    return DE.exigidos(documento)


def trechos():
    """Trechos do protocolo que remetem à tabela de parâmetros de qualidade."""
    return [e for e in DE.ELEMENTOS if isinstance(e, DE.TrechoRegra)]


# ------------------------------------------------------------------------ leitura
def le_arquivo(chave, texto):
    """O dado do arquivo `[protocolo] <chave>`, no esquema da gramática (ProtocoloInvalido se
    o TOML não lê, ou se há tabela ou campo desconhecido, campo exigido ausente ou de tipo
    errado)."""
    raiz = RAIZ_DO_PROTOCOLO[chave]
    try:
        dado = le_toml(texto)
    except TOMLDecodeError as e:
        DE._recusa(chave, raiz, f"TOML ilegível: {e}")
    DE.valida_esquema(dado, DE.DOC[chave], raiz)
    return dado


def id_da_geral(dados):
    """O `id` da expressão declarada geral no dado lido; None sem uma única geral (a leitura
    das expressões reprova esse caso)."""
    gerais = [x.get("id") for x in dados["expressoes"].get("expressoes", [])
              if x.get("classe") == C.CLASSE_GERAL]
    return gerais[0] if len(gerais) == 1 else None


def trechos_de_prosa(dados):
    """Os trechos que aplicam um parâmetro de qualidade não repetem o valor: percentual neles
    reprova (e, onde o parâmetro é um número de registros, número solto também)."""
    from . import expressoes as EX                                   # noqa: PLC0415
    for e in trechos():
        tabela, campo_id, ident, campo = LOCAL_DOS_TRECHOS[e.nome]
        chave = next(c for c in DE.CHAVES_PROTOCOLO if DE.DOC[c] == tabela.documento)
        dado = dados[chave]
        fonte = dado if not tabela.chave else dado.get(tabela.chave, [])
        if ident == PELA_CLASSE:
            ident = id_da_geral(dados)
        itens = [fonte] if not tabela.chave else [x for x in fonte if x.get(campo_id) == ident]
        for item in itens:
            texto = item.get(campo)
            if not texto:
                continue
            trechos_ = ([linha for linha in texto.splitlines() if e.padrao.search(linha)]
                        if e.nome in TRECHOS_POR_LINHA else [texto])
            for trecho in trechos_:
                if EX._PERCENTUAL_NO_TEXTO.search(trecho):
                    DE._recusa(chave, e, f"percentual em {e.texto}: o valor está na linha "
                               f"`{e.parametro}` da tabela "
                               f"'{EX.T_E_PARAMETROS.exibicao}' e não se repete no trecho")
                numero = (EX._NUMERO_NO_TEXTO.search(trecho)
                          if e.parametro_numero else None)
                if numero:
                    DE._recusa(chave, e, f"número {numero.group(0)!r} em {e.texto}: o valor "
                               f"está na linha `{e.parametro_numero}` da tabela "
                               f"'{EX.T_E_PARAMETROS.exibicao}' e não se repete no trecho")


def sementes_do_arquivo(ctx):
    """As sementes do arquivo de sementes, validadas contra as facetas de `[protocolo]
    questoes` e as siglas de `[protocolo] fontes`, sem o casamento com a cópia da coleção:
    a leitura de `sementes sincronizar`."""
    from . import fontes as FO                                      # noqa: PLC0415
    from . import sementes as SE                                    # noqa: PLC0415
    from .questoes import facetas                                   # noqa: PLC0415
    textos = ctx.arquivos_do_protocolo
    ids_facetas = [f["id"] for f in facetas(le_arquivo("questoes", textos["questoes"]))]
    siglas = [b["sigla"] for b in
              FO.fontes(ctx, le_arquivo("fontes", textos["fontes"]))["bases"]]
    return SE.sementes(ctx.texto_sementes, siglas, ids_facetas, {})


def carrega(ctx, com_zotero=True):
    """O protocolo lido dos dez arquivos TOML, no `dict` de entidades que os consumidores
    usam; ProtocoloInvalido na primeira violação do esquema ou da gramática.

    Com `com_zotero=False`, o arquivo de sementes ainda é validado, mas a coleção do Zotero
    não é lida: `d["sementes"]` fica sem o casamento por DOI e `d["zotero"]` é None. É a
    leitura das contagens do corpus, que não acessam o Zotero (spec `fluxograma-prisma`)."""
    from . import criterios as CR                                   # noqa: PLC0415
    from . import expressoes as EX                                  # noqa: PLC0415
    from . import fontes as FO                                      # noqa: PLC0415
    from . import geral as GE                                       # noqa: PLC0415
    from . import instrumentos as IN                                # noqa: PLC0415
    from . import analise as AN                                     # noqa: PLC0415
    from . import procedimentos as PR                               # noqa: PLC0415
    from . import revocacao as RV                                   # noqa: PLC0415
    from . import sementes as SE                                    # noqa: PLC0415
    from .. import cache                                            # noqa: PLC0415
    from .controle_terminologico import instrumentos_do_quadro, quadro  # noqa: PLC0415
    from .questoes import ancoras, facetas, questoes                 # noqa: PLC0415

    textos = ctx.arquivos_do_protocolo
    dados = {c: le_arquivo(c, textos[c]) for c in DE.CHAVES_PROTOCOLO}
    params = {}
    pal = facetas(dados["questoes"])
    tb, idiomas, excluidos = quadro(dados["controle_terminologico"], pal)
    C._estrutural(params, "idiomas", list(idiomas))
    ids_facetas = [f["id"] for f in pal]
    insts, insts_faceta = instrumentos_do_quadro(dados["controle_terminologico"], ids_facetas,
                                                 idiomas)
    C._estrutural(params, "instrumentos", [
        f"{s} ({i['modo']}; {'/'.join(i['idiomas'])}; {','.join(i['facetas'])})"
        for s, i in insts.items()])
    st = EX.strings(dados["expressoes"], set(ids_facetas))
    for n in st:
        # A string repete termo entre idiomas; a lista executada é deduplicada, e a grafia
        # lida, com a repetição registrada, é a que se compara com a STR gerada do quadro.
        st[n]["literais"] = list(dict.fromkeys(st[n]["termos"]))
        st[n]["repetidos"] = {x: st[n]["termos"].count(x) for x in st[n]["literais"]
                              if st[n]["termos"].count(x) > 1}
        st[n]["termos"] = C.sem_repeticao(st[n]["termos"])
    anc = ancoras(pal, params)
    comp, geral, complementares = EX.expressoes(dados["expressoes"], params)
    par = EX.parametros_de_qualidade(ctx, dados["expressoes"], params)
    trechos_de_prosa(dados)
    ori = RV.orientacao(dados["revocacao"])
    crit = CR.criterios(dados["criterios"])
    fts = FO.fontes(ctx, dados["fontes"])
    siglas = [b["sigla"] for b in fts["bases"]]
    C._estrutural(params, "bases", [f"{b['id']} {b['sigla']} → {b['procedimento']}"
                                    for b in fts["bases"]])
    instrumentos_, ferramentas_ = IN.instrumentos_e_ferramentas(dados["instrumentos"])
    PR.procedimentos(dados["procedimentos"], instrumentos_, ferramentas_)
    GE.informacoes_gerais(dados["geral"])
    AN.analise(dados["analise"])
    locais = {}
    est = SE.sementes(ctx.texto_sementes, siglas, ids_facetas, locais)
    # `com_zotero=False` é a leitura de `corpus contar`: o arquivo de sementes é validado,
    # mas a coleção viva não é lida e não há casamento por DOI. `d["zotero"]` fica None,
    # porque nenhum consumidor dessa leitura o usa.
    if com_zotero:
        copia = ctx.zotero
        fora_do_arquivo = SE.junta_zotero(est, copia)
        zotero = {"versao": copia["versao"], "lida_em": copia["lida_em"],
                  "arquivo": cache.valor_das_sementes(ctx.config), "fora": fora_do_arquivo,
                  "biblioteca": copia["biblioteca"], "colecao": copia["colecao"],
                  "via": copia.get("via") or "web",
                  "instantaneo": ctx.copia or cache.modo(ctx.config),
                  "modo_cache": cache.modo(ctx.config),
                  "cache_estado": getattr(ctx, "_cache_estado", "")}
    else:
        zotero = None
    params["sementes"] = {"valor": [f"{e['id']}: {', '.join(e['bases'])}" for e in est],
                          "origem": f"arquivo de sementes ({ctx.caminho_sementes})"}
    d = {
        "questoes": questoes(dados["questoes"]),
        "facetas": pal,
        "ancoras": anc,
        "idiomas": idiomas,
        "excluidos": excluidos,
        "tabelas": tb,
        "instrumentos": insts,
        "instrumentos_por_faceta": insts_faceta,
        "strings": st,
        "expressoes": comp,
        EX.PAPEL_GERAL: geral,
        EX.PAPEL_COMPLEMENTARES: complementares,
        "sensibilidade": par["sensibilidade"]["valor"],
        "criterios": crit,
        "recorte": CR.recorte(ctx, crit, params, locais),
        "fontes": fts,
        "bases": fts["bases"],
        "limiar": par["limiar_recuperacao_sementes"]["valor"],
        "sementes": est,
        "zotero": zotero,
        "distribuicao": SE.distribuicao(est, siglas),
        "geral": dados["geral"],
        "analise": dados["analise"],
    }
    d["divergencia"] = par["divergencia_fidelidade"]["valor"]
    d["capacidade_filtragem"] = par["capacidade_filtragem"]
    d["orientacao"] = ori
    # Sem a escada de ajuste no arquivo, não há escada (None), e não uma escada vazia: a
    # variante que cita degrau reprova por degrau sem escada.
    d["escada"] = ori["escada"] or None
    C._parametro(ctx, params, "dimensoes_criterio", None, "conferencia.dimensoes_criterio")
    d["parametros"] = params
    d["papeis"] = EX.papeis(d)
    d["locais"] = locais
    return d
