"""Autoteste dos arquivos TOML do protocolo de busca (`arquivos-do-protocolo`).

Dois blocos. O primeiro, por elemento: cada tabela e cada campo exigido da gramática, retirado
ou deformado numa cópia do arquivo, reprova com PROTOCOLO_ILEGIVEL e a mensagem nomeia o
elemento; a tabela ainda recusa o campo que o esquema não traz. O segundo, por conferência: o
defeito que cada uma recusa, injetado no dado lido do arquivo corrente, e o mesmo defeito com
aquela conferência desligada, que tem de passar sem reprovar: sem esse segundo passo o caso
aprovaria mesmo que a conferência não existisse.

As cópias saem do dado lido (`tomllib`) dos arquivos em uso, na estrutura, e nunca de literais
do texto vigente: a faceta é "a última", o critério é "o primeiro". O texto da cópia é escrito
por `toml_texto`.
"""

import copy
import pathlib
import tomllib

from ..config import Configuracao, confere_carga, rotulo as rotulo_de_chave
from ..dominio import comum as DC, esquema as DE, expressoes as EX, tabelas_do_protocolo
from ..dominio.analise import I_FOR, T_A_NIVEIS
from ..dominio.controle_terminologico import (M_SEM_EQUIVALENTE, SEM_EQUIVALENTE,
                                              T_CT_INSTRUMENTOS, T_CT_QUADROS)
from ..dominio.criterios import T_C_CRITERIOS
from ..dominio.esquema import CHAVES_PROTOCOLO, DOC
from ..dominio.expressoes import (D_PARAMETRO, F_STRING, I_STR, PARAMETROS_QUALIDADE,
                                  TRECHO_NOTA_GERAL, TRECHO_USO_GERAL, T_E_STRINGS)
from ..dominio.fontes import F_ORDEM, TRECHO_REGRA, T_F_BASES
from ..dominio.instrumentos import I_FERR, I_INSTR, T_I_FERRAMENTAS, T_I_INSTRUMENTOS
from ..dominio.procedimentos import I_PROC, T_P_PROCEDIMENTOS
from ..dominio.questoes import I_FCT, I_QER, T_Q_FACETAS, T_Q_RAIZ
from ..dominio.revocacao import (D_CLASSE_DEGRAU, D_DIMENSAO, I_DEGRAU_P, I_DEGRAU_R,
                                 TRECHO_ESCADA, T_R_DIMENSOES, T_R_ESCADA)
from .. import dominio as D
from .. import arquivos as A
from ..saida import Saida
from . import ident, resultado
from .gramatica import defeito_toml

CODIGO = Saida.PROTOCOLO_ILEGIVEL


def _le(ctx, chave, dado):
    """A análise do protocolo com o arquivo `chave` trocado pelo `dado` (ProtocoloInvalido se
    reprova)."""
    return D.carrega(ctx.com_arquivo(chave, A.documento(dado)))


def _sem_o_elemento(*elementos):
    """Desligamento: a leitura deixa de reprovar em nome de cada `elemento` dado."""
    original = DE._recusa

    def seletiva(chave, el, detalhe):
        if not any(el is x for x in elementos):
            original(chave, el, detalhe)
    return ("_recusa", seletiva)


def _sem_a_funcao(modulo, nome, substituta=lambda *a, **k: None):
    return (modulo, nome, substituta)


def _roda(ctx, chave, dado, desligadas=()):
    """(código, mensagens) da leitura do `dado`, com as conferências `desligadas` (uma lista de
    `_sem_o_elemento` e `_sem_a_funcao`) trocadas durante a chamada. Exceção que não é do
    pacote conta como não reprovar como devia."""
    trocas = []
    for d in desligadas:
        trocas.append((DE, "_recusa", d[1]) if d[0] == "_recusa" else d)
    originais = [(m, n, getattr(m, n)) for m, n, _ in trocas]
    for m, n, nova in trocas:
        setattr(m, n, nova)
    try:
        return resultado(lambda: _le(ctx, chave, dado))
    except Exception as e:                                  # noqa: BLE001
        return None, [f"{type(e).__name__}: {e}"]
    finally:
        for m, n, original in originais:
            setattr(m, n, original)


def _item_da_tabela(dado, tabela):
    """O item da tabela `tabela` no `dado`: desce as partes do caminho pontilhado e toma o
    primeiro item quando a tabela é múltipla; None quando alguma parte do caminho falta."""
    alvo = dado
    for parte in tabela.chave.split("."):
        if not isinstance(alvo, dict) or parte not in alvo:
            return None
        alvo = alvo[parte]
    return alvo[0] if tabela.multipla else alvo


# --------------------------------------------------------------------- por elemento
_IDENTIFICADORES = {I_PROC: ("procedimentos", T_P_PROCEDIMENTOS),
                    I_INSTR: ("instrumentos", T_I_INSTRUMENTOS),
                    I_FERR: ("instrumentos", T_I_FERRAMENTAS),
                    I_FOR: ("analise", T_A_NIVEIS)}


def elementos(ctx, g):
    """Cada elemento exigido dos dez arquivos, retirado ou deformado; cada tabela, com um
    campo fora do esquema."""
    textos = ctx.arquivos_do_protocolo
    dados = {c: tomllib.loads(textos[c]) for c in CHAVES_PROTOCOLO}
    base = _le(ctx, "questoes", dados["questoes"])
    g.testa("os dez arquivos do protocolo, como estão, são lidos sem reprovação", bool(base))
    n = 0
    for c in CHAVES_PROTOCOLO:
        for e in (x for x in DE.ELEMENTOS if x.documento == DOC[c] and x.exigido):
            if isinstance(e, DE.Identificador):
                tabela = _IDENTIFICADORES[e][1]
                mutante = copy.deepcopy(dados[c])
                item = _item_da_tabela(mutante, tabela)
                if item is None:
                    g.falha(f"identificador sem tabela no arquivo: {e.rotulo} ({e.documento})")
                    continue
                item["id"] = f"{e.prefixo}99"
            elif isinstance(e, (DE.TabelaFonte, DE.CampoFonte)):
                mutante = defeito_toml(e, dados[c])
            else:
                g.falha(f"elemento exigido sem gerador de defeito: {e.rotulo} ({e.documento})")
                continue
            n += 1
            g.espera(f"{e.rotulo} de {DOC[c]} retirado ou deformado", mutante, dados[c],
                     lambda m, c=c: _le(ctx, c, m), CODIGO, (e.rotulo,))
        for t in (x for x in tabelas_do_protocolo(c) if x.chave):
            mutante = copy.deepcopy(dados[c])
            item = _item_da_tabela(mutante, t)
            if item is None:
                continue
            item["campo_fora_do_esquema"] = "x"
            g.espera(f"campo fora do esquema em {t.rotulo} de {DOC[c]}", mutante, dados[c],
                     lambda m, c=c: _le(ctx, c, m), CODIGO,
                     (t.rotulo, "campo_fora_do_esquema"))
    g.testa("cada arquivo do protocolo tem elementos exigidos provados", n >= 40, f"{n}")


# ------------------------------------------------------------------- por conferência
def _caso(nome, chave, mutar, trechos, desligada):
    return (nome, chave, mutar, trechos, desligada)


def _quadro_de(d, faceta):
    return next(q for q in d["quadros"] if q["faceta"] == faceta)


def _ultima_faceta(dados):
    return dados["questoes"]["facetas"][-1]["id"]


def _nativo(dados):
    return list(dados["controle_terminologico"]["quadros"][0]["livre"])[0]


def _outro_idioma(dados):
    return list(dados["controle_terminologico"]["quadros"][0]["livre"])[-1]


def _casos(dados):
    G, Q, CT, E, C, R, F, PR, I, A = (dados[c] for c in CHAVES_PROTOCOLO)
    ult = _ultima_faceta(dados)
    nat, outro = _nativo(dados), _outro_idioma(dados)
    pesos = PARAMETROS_QUALIDADE
    pe = next(iter(pesos))
    geral = next(x["id"] for x in E["expressoes"] if x["classe"] == "geral")

    def q_geral_vazia(d):
        d["questao_geral"] = "  "

    def q_id_fora(d):
        d["especificas"][0]["id"] = "Q1"

    def q_lacuna(d):
        d["especificas"].pop(0)

    def f_sem_ancora(d):
        for f in d["facetas"]:
            f["ancora"] = False

    def f_nome_vazio(d):
        d["facetas"][0]["nome"] = ""

    def ct_sem_quadro(d):
        d["quadros"] = [q for q in d["quadros"] if q["faceta"] != ult]

    def ct_decisao(d):
        d["quadros"][0]["aceite"] = True

    def ct_idioma_divergente(d):
        q = _quadro_de(d, ult)
        for linha in ("livre", "descritores", "relacionados"):
            del q[linha][outro]

    def ct_repetido(d):
        d["quadros"].append(copy.deepcopy(d["quadros"][0]))

    def ct_faceta_inexistente(d):
        d["quadros"][0]["faceta"] = ident(I_FCT, 99)

    def ct_marcador_com_termo(d):
        d["quadros"][0]["livre"][outro] = [SEM_EQUIVALENTE, "termo"]

    def ct_marcador_no_nativo(d):
        d["quadros"][0]["livre"][nat] = [SEM_EQUIVALENTE]

    def ct_so_tracos(d):
        d["quadros"][0]["livre"][outro] = ["--"]

    def ct_linha_com_outro_idioma(d):
        d["quadros"][0]["relacionados"]["idioma-novo"] = ["x"]

    def ct_url(d):
        d["instrumentos"][0]["caminho"] = "tesauro.txt"

    def ct_marcador_do_caminho(d):
        d["instrumentos"][0]["caminho"] += "/{lingua}"

    def ct_idioma_do_instrumento(d):
        d["instrumentos"][0]["idiomas"] = ["klingon"]

    def ct_faceta_sem_instrumento(d):
        for i in d["instrumentos"]:
            i["facetas"] = [f for f in i["facetas"] if f != ult]

    def e_string_fora_do_padrao(d):
        d["strings"][0]["string"] += " AND bruto"

    def e_string_sem_termos(d):
        d["strings"][0]["string"] = "sem aspas"

    def e_string_descasada(d):
        d["strings"][0]["id"] = ident(I_STR, 99)

    def e_string_faltando(d):
        # A última string de faceta, não a STRX: sem a STRX, a faceta continua com a sua.
        from ..dominio.expressoes import ID_STR_EXCLUIDOS            # noqa: PLC0415
        d["strings"].pop(max(k for k, x in enumerate(d["strings"])
                             if x.get("id") != ID_STR_EXCLUIDOS))

    def e_composicao_com_mais(d):
        d["expressoes"][0]["composicao"] = f"{ident(I_STR, 1)} + {ident(I_STR, 2)}"

    def e_valor_ilegivel(d):
        d["parametros"][0]["valor"] = "muito"

    def e_faixa_invertida(d):
        for p in d["parametros"]:
            if p["parametro"] == "sensibilidade":
                p["valor"] = "15% a 5%"

    def e_parametro_repetido(d):
        d["parametros"].append(copy.deepcopy(d["parametros"][0]))

    def e_parametro_desconhecido(d):
        d["parametros"][0]["parametro"] = "peso"

    def e_percentual_na_nota(d):
        for n in d["notas"]:
            if n["item"] == geral:
                n["regra"] += " Limite de 15%."

    def e_percentual_no_uso(d):
        for x in d["expressoes"]:
            if x["id"] == geral:
                x["uso_resultados"] += " Acima de 15%."

    def e_sem_notas(d):
        d.pop("notas", None)

    def c_campo_a_mais(d):
        d["criterios"][0]["peso"] = 1

    def c_acao_fora(d):
        d["criterios"][0]["acao"] = "Talvez"

    def c_dimensao_vazia(d):
        d["criterios"][0]["dimensao"] = ""

    def c_lacuna(d):
        d["criterios"].pop(0)

    def r_dimensao_repetida(d):
        d["dimensoes"][1]["id"] = d["dimensoes"][0]["id"]

    def r_dimensao_faltando(d):
        d["dimensoes"].pop()

    def r_prefixo(d):
        atual = D_CLASSE_DEGRAU.valores[d["escada"][0]["classe"]]
        d["escada"][0]["classe"] = next(k for k, v in D_CLASSE_DEGRAU.valores.items()
                                        if v != atual)

    def r_degrau_repetido(d):
        d["escada"][1]["degrau"] = d["escada"][0]["degrau"]

    def r_regra_sem_parametro(d):
        d["escada_regra"] = "decidir caso a caso"

    def r_escada_sem_regra(d):
        d.pop("escada_regra")

    def r_percentual_na_regra(d):
        d["escada_regra"] += " com 80% de recuperação"

    def f_sigla_repetida(d):
        d["bases"][1]["sigla"] = d["bases"][0]["sigla"]

    def f_campo_vazio(d):
        d["bases"][0]["justificativa"] = " "

    def f_sigla_invalida(d):
        d["bases"][0]["sigla"] = "web of science"

    def f_ordem_desconhecida(d):
        d["ordem_execucao"] = "Base Inexistente e " + d["ordem_execucao"]

    def f_ordem_incompleta(d):
        d["ordem_execucao"] = d["ordem_execucao"].rsplit(",", 1)[0]

    def f_regra_com_percentual(d):
        d["conjunto_semente"] += "\n- Regra de ajuste: abaixo de 80% revisar."

    def p_registro_inexistente(d):
        d["procedimentos"][0]["registro"] = [ident(I_INSTR, 99)]

    def p_definir_com_id(d):
        d["procedimentos"][0]["ferramenta"] = [DE.A_DEFINIR, f"{I_FERR.prefixo}1"]

    def p_lista_vazia(d):
        d["procedimentos"][0]["registro"] = []

    def p_campo_alheio(d):
        d["procedimentos"][0]["campo_alheio"] = "x"

    def p_lacuna(d):
        d["procedimentos"].pop(0)

    def p_id_na_forma_antiga(d):
        procedimento = d["procedimentos"][0]
        procedimento["id"] = (I_DEGRAU_P.prefixo
                              + procedimento["id"].removeprefix(I_PROC.prefixo))

    def i_fora_da_forma(d):
        d["instrumentos"][0]["id"] = "X1"

    def i_fer_fora_da_forma(d):
        d["ferramentas"][0]["id"] = "F1"

    def i_lacuna(d):
        d["ferramentas"].pop(0)

    g, q, ct, e, c, r, f, p, i, a = CHAVES_PROTOCOLO
    nada = _sem_a_funcao
    return [
        _caso("questão geral vazia", q, q_geral_vazia, ("questão geral",),
              _sem_o_elemento(T_Q_RAIZ.campos[0])),
        _caso("questão específica fora da forma QERn", q, q_id_fora, (I_QER.rotulo,),
              [_sem_o_elemento(I_QER), nada(DC, "numeracao")]),
        _caso("questões específicas com lacuna na numeração", q, q_lacuna, ("numeração",),
              nada(DC, "numeracao")),
        _caso("nenhuma faceta âncora", q, f_sem_ancora, ("nenhuma faceta marcada como âncora",),
              _sem_o_elemento(T_Q_FACETAS)),
        _caso("faceta de nome vazio", q, f_nome_vazio, ("nome vazio",),
              _sem_o_elemento(T_Q_FACETAS)),
        _caso("faceta da tabela de facetas sem quadro", ct, ct_sem_quadro, (ult,),
              _sem_o_elemento(T_CT_QUADROS)),
        _caso("decisão do termo no quadro", ct, ct_decisao,
              ("aceite", "[protocolo] termos"), nada(DE, "valida_esquema")),
        _caso("idioma divergente entre as facetas", ct, ct_idioma_divergente, (ult, outro),
              _sem_o_elemento(T_CT_QUADROS)),
        _caso("quadro repetido", ct, ct_repetido, ("repetido",),
              _sem_o_elemento(T_CT_QUADROS)),
        _caso("quadro de faceta fora da tabela de facetas", ct, ct_faceta_inexistente,
              (ident(I_FCT, 99),), _sem_o_elemento(T_CT_QUADROS)),
        _caso("marcador sem equivalente ao lado de termo", ct, ct_marcador_com_termo,
              ("ao lado de termo",), _sem_o_elemento(M_SEM_EQUIVALENTE)),
        _caso("marcador sem equivalente no idioma nativo", ct, ct_marcador_no_nativo,
              ("idioma nativo",), _sem_o_elemento(M_SEM_EQUIVALENTE)),
        _caso("elemento só de traços no quadro", ct, ct_so_tracos, ("não é termo",),
              _sem_o_elemento(M_SEM_EQUIVALENTE)),
        _caso("linha do quadro com idioma que as outras não têm", ct, ct_linha_com_outro_idioma,
              ("idioma-novo",), _sem_o_elemento(T_CT_QUADROS)),
        _caso("caminho do instrumento que não é URL", ct, ct_url, ("URL",),
              _sem_o_elemento(T_CT_INSTRUMENTOS)),
        _caso("marcador desconhecido no caminho do instrumento", ct, ct_marcador_do_caminho,
              ("marcador desconhecido",), _sem_o_elemento(T_CT_INSTRUMENTOS)),
        _caso("idioma do instrumento fora do quadro", ct, ct_idioma_do_instrumento,
              ("klingon",), _sem_o_elemento(T_CT_INSTRUMENTOS)),
        _caso("faceta sem instrumento", ct, ct_faceta_sem_instrumento, (ult,),
              _sem_o_elemento(T_CT_INSTRUMENTOS)),
        _caso("string com conteúdo fora do padrão", e, e_string_fora_do_padrao,
              ("fora do padrão",), _sem_o_elemento(F_STRING)),
        _caso("string sem termos entre aspas", e, e_string_sem_termos, ("sem termos",),
              _sem_o_elemento(F_STRING)),
        _caso("string e faceta com números diferentes", e, e_string_descasada,
              (ident(I_STR, 99),), _sem_o_elemento(I_STR)),
        _caso("faceta sem string", e, e_string_faltando, ("uma string por faceta",),
              _sem_o_elemento(T_E_STRINGS)),
        _caso("composição fora da forma estrita", e, e_composicao_com_mais, ("`+`",),
              nada(EX, "grupos_de_composicao", lambda *a, **k: [[ident(I_STR, 1)]])),
        _caso("valor de parâmetro ilegível", e, e_valor_ilegivel, ("ilegível",),
              nada(EX, "_valor_do_parametro", lambda *a, **k: 0.5)),
        _caso("faixa de sensibilidade invertida", e, e_faixa_invertida, ("invertida",),
              nada(EX, "_valor_do_parametro", lambda *a, **k: [0.05, 0.15])),
        _caso("parâmetro de qualidade repetido", e, e_parametro_repetido, ("repetido",),
              _sem_o_elemento(D_PARAMETRO)),
        _caso("parâmetro de qualidade desconhecido", e, e_parametro_desconhecido,
              ("peso", "domínio"), nada(DE, "valida_esquema")),
        _caso("percentual na nota operacional da expressão geral", e, e_percentual_na_nota,
              ("percentual", TRECHO_NOTA_GERAL.texto), nada(D, "trechos_de_prosa")),
        _caso("percentual no uso dos resultados da expressão geral", e, e_percentual_no_uso,
              ("percentual", TRECHO_USO_GERAL.texto), nada(D, "trechos_de_prosa")),
        _caso("critério com campo fora do esquema", c, c_campo_a_mais, ("peso",),
              nada(DE, "valida_esquema")),
        _caso("ação do critério fora do domínio", c, c_acao_fora, ("Talvez",),
              nada(DE, "valida_esquema")),
        _caso("dimensão do critério vazia", c, c_dimensao_vazia, ("dimensão vazia",),
              _sem_o_elemento(T_C_CRITERIOS)),
        _caso("critérios com lacuna na numeração", c, c_lacuna, ("numeração",),
              nada(DC, "numeracao")),
        _caso("dimensão repetida nos objetivos", r, r_dimensao_repetida, ("repetida",),
              _sem_o_elemento(D_DIMENSAO)),
        _caso("dimensão ausente nos objetivos", r, r_dimensao_faltando, ("falta a dimensão",),
              _sem_o_elemento(T_R_DIMENSOES)),
        _caso("degrau com prefixo incoerente com a classe", r, r_prefixo, ("exige a forma",),
              _sem_o_elemento(I_DEGRAU_R, I_DEGRAU_P)),
        _caso("degrau repetido", r, r_degrau_repetido, ("repetido",),
              _sem_o_elemento(T_R_ESCADA)),
        _caso("regra da escada sem citar os parâmetros pelo nome", r, r_regra_sem_parametro,
              ("pelo nome",), _sem_o_elemento(TRECHO_ESCADA)),
        _caso("escada sem regra de decisão", r, r_escada_sem_regra, ("regra de decisão",),
              _sem_o_elemento(TRECHO_ESCADA)),
        _caso("percentual na regra da escada", r, r_percentual_na_regra,
              ("percentual", TRECHO_ESCADA.texto), nada(D, "trechos_de_prosa")),
        _caso("sigla de base repetida", f, f_sigla_repetida, ("sigla repetida",),
              _sem_o_elemento(T_F_BASES)),
        _caso("campo vazio na tabela de bases", f, f_campo_vazio, ("campo vazio",),
              _sem_o_elemento(T_F_BASES)),
        _caso("sigla que não serve de chave", f, f_sigla_invalida, ("não serve de chave",),
              _sem_o_elemento(T_F_BASES)),
        _caso("ordem de execução com base desconhecida", f, f_ordem_desconhecida,
              ("não identificada",), _sem_o_elemento(F_ORDEM)),
        _caso("ordem de execução incompleta", f, f_ordem_incompleta, ("incompleta",),
              _sem_o_elemento(F_ORDEM)),
        _caso("percentual na regra de ajuste do conjunto-semente", f, f_regra_com_percentual,
              ("percentual", TRECHO_REGRA.texto), nada(D, "trechos_de_prosa")),
        _caso("registro de procedimento com instrumento inexistente", p, p_registro_inexistente,
              (ident(I_INSTR, 99),), _sem_o_elemento(DE._campo(T_P_PROCEDIMENTOS, "registro"))),
        _caso("`A definir` ao lado de um id", p, p_definir_com_id, ("só vale sozinho",),
              _sem_o_elemento(DE._campo(T_P_PROCEDIMENTOS, "ferramenta"))),
        _caso("lista de registro vazia em vez de `A definir`", p, p_lista_vazia, ("lista vazia",),
              _sem_o_elemento(DE._campo(T_P_PROCEDIMENTOS, "registro"))),
        _caso("campo fora do esquema no procedimento", p, p_campo_alheio,
              ("campo desconhecido", "campo_alheio"), nada(DE, "valida_esquema")),
        _caso("procedimentos com lacuna na numeração", p, p_lacuna, ("numeração",),
              nada(DC, "numeracao")),
        _caso("procedimento com id na forma antiga", p, p_id_na_forma_antiga,
              (I_PROC.rotulo, f"fora da forma {I_PROC.prefixo}n"),
              [_sem_o_elemento(I_PROC), nada(DC, "numeracao")]),
        _caso("instrumento fora da forma In", i, i_fora_da_forma, (I_INSTR.rotulo,),
              [_sem_o_elemento(I_INSTR), nada(DC, "numeracao")]),
        _caso("ferramenta F1 fora da forma FERn", i, i_fer_fora_da_forma, (I_FERR.rotulo,),
              [_sem_o_elemento(I_FERR), nada(DC, "numeracao")]),
        _caso("ferramentas com lacuna na numeração", i, i_lacuna, ("numeração",),
              nada(DC, "numeracao")),
    ]


def conferencias(ctx, g):
    """Cada conferência de leitura dos dez arquivos: o defeito reprova nomeando o elemento, e
    com a conferência desligada o mesmo defeito deixa de reprovar como devia."""
    dados = {c: tomllib.loads(t) for c, t in ctx.arquivos_do_protocolo.items()}
    for nome, chave, mutar, trechos, desligada in _casos(dados):
        desligada = desligada if isinstance(desligada, list) else [desligada]
        mutante = copy.deepcopy(dados[chave])
        mutar(mutante)
        g.espera(f"{nome} ({DOC[chave]})", mutante, dados[chave],
                 lambda m, c=chave: _le(ctx, c, m), CODIGO, trechos)
        cod, msgs = _roda(ctx, chave, mutante, desligada)
        sem = cod == CODIGO and all(x in " ".join(msgs) for x in trechos)
        g.testa(f"com a conferência desligada, o caso falha: {nome}", not sem,
                f"{msgs[:1]}")
    # Prosa opcional ausente não reprova; o que o arquivo traz por inteiro, sem notas.
    sem_notas = copy.deepcopy(dados["expressoes"])
    sem_notas.pop("notas", None)
    cod, msgs = resultado(lambda: _le(ctx, "expressoes", sem_notas))
    g.testa("sem notas operacionais a leitura aprova", cod == Saida.OK, f"{msgs[:1]}")
    # TOML ilegível reprova nomeando o arquivo.
    cod, msgs = resultado(lambda: D.carrega(ctx.com_arquivo("criterios", "criterios = [")))
    g.testa("TOML ilegível reprova com PROTOCOLO_ILEGIVEL, nomeando a chave",
            cod == CODIGO and any("[protocolo] criterios" in m for m in msgs), f"{msgs[:1]}")
    # `[protocolo] analise` apontando um arquivo que não é TOML (Markdown) reprova como
    # PROTOCOLO_ILEGIVEL, nomeando a chave.
    cod, msgs = resultado(
        lambda: D.carrega(ctx.com_arquivo("analise", "# Análise\n\nMarkdown")))
    g.testa("arquivo de [protocolo] analise em Markdown reprova com PROTOCOLO_ILEGIVEL, "
            "nomeando a chave",
            cod == CODIGO and any("[protocolo] analise" in m for m in msgs), f"{msgs[:1]}")
    # `[protocolo] analise` ausente: CONFIGURACAO na carga, com a chave e o caminho.
    chave = "protocolo.analise"
    atual = pathlib.PurePosixPath(ctx.config.valor(chave))
    ausente = str(atual.with_name(f"ausente_autoteste_{atual.name}"))
    cfg = Configuracao(ctx.config.com(chave, ausente), ctx.config.arquivo)
    trechos = (f"`{rotulo_de_chave(chave)}`", ausente)
    cod, msgs = resultado(lambda: confere_carga(cfg))
    g.testa("arquivo de [protocolo] analise ausente: CONFIGURACAO na carga, com a chave e o "
            "caminho",
            cod == Saida.CONFIGURACAO
            and any(all(t in m for t in trechos) for m in msgs), f"{cod.name} {msgs[:1]}")


def casos(ctx, g):
    elementos(ctx, g)
    conferencias(ctx, g)
