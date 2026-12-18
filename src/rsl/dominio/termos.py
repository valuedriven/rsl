"""Arquivo de termos e flexão de número dos termos.

O arquivo de termos guarda, por termo do quadro, a consulta terminológica (escrita pelo
script), a decisão do pesquisador e as contagens que sustentam a flexão; a flexão é a regra regular de pt, en e es, as exceções declaradas e a
recusa do que a regra não decide.

A regra é conservadora de propósito: a terminação que admite mais de um plural (o -ão do
português, o -s final, o -f do inglês), a palavra de classe adjetiva, o gerúndio e o termo
com conjunção são indecidíveis, e a flexão NÃO escolhe uma das formas. O indecidível reprova
a geração até haver contagem declarada no arquivo de termos (`[protocolo] termos`), com a
origem que a sustenta, por termo ou pela palavra principal da locução. A do termo prevalece
sobre a da palavra, e a da palavra, sobre a regra.

Regra por idioma:
  en  flexiona-se a última palavra;
  pt  flexionam-se a primeira palavra e as que a seguem até a primeira preposição, artigo ou
  es  contração; o plural tem a grafia do idioma, com o acento que a flexão tira ou põe.
"""

import hashlib
import json
import unicodedata

from ..arquivos import TOMLDecodeError, le_toml
from ..erros import ProtocoloInvalido
from ..markdown import normaliza_termo
from . import esquema as DE
from .esquema import CampoFonte, OPCIONAL, TabelaFonte

# ====================================================================== arquivo de termos
X = DE.TERMOS
T_RAIZ_TERMOS = TabelaFonte("termos", X, "", exigencia=OPCIONAL,
                            descricao="arquivo ausente: nenhuma consulta, decisão nem contagem; TOML "
                                      "inválido ou chave fora do esquema reprova")
T_TERMOS = TabelaFonte("termos.termos", X, "termos", multipla=True, exigencia=OPCIONAL,
                       minimo=0,
                       descricao="uma tabela por termo do quadro, identificada por faceta, "
                                 "idioma e termo; chave repetida reprova; a tabela sem termo "
                                 "no quadro, ou o termo sem tabela, é dessincronia")
CampoFonte(T_TERMOS, "faceta", "texto", descricao="faceta do quadro (FCTn)")
CampoFonte(T_TERMOS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_TERMOS, "termo", "texto", descricao="o termo, na grafia do quadro")
# Campos da consulta: escritos pelo script (`termos validar --gravar`, `termos buscar
# --gravar`), salvo na consulta manual do termo interrompido, antes dos campos do pesquisador.
CampoFonte(T_TERMOS, "consultado_em", "texto", OPCIONAL,
           descricao="data da consulta; ausente é termo aguardando consulta; exige "
                     "`origem_da_consulta`")
D_ORIGEM_DA_CONSULTA = CampoFonte(
    T_TERMOS, "origem_da_consulta", "texto", OPCIONAL, dominio=("automática", "manual"),
    descricao="`automática`, do script; `manual`, do pesquisador, só no termo interrompido "
              "por fonte externa; vazio vale como ausente; exige `consultado_em`")
CampoFonte(T_TERMOS, "termos_localizados", "lista de textos", OPCIONAL,
           descricao="termos devolvidos, cada um com o instrumento entre parênteses; sem "
                     "nada devolvido, `[\"sem sugestões\"]`")
CampoFonte(T_TERMOS, "termo_recomendado", "texto", OPCIONAL,
           descricao="o rótulo recomendado, na forma base e em caixa baixa; recalculado pelo "
                     "`--gravar`")
D_RECOMENDACAO = CampoFonte(
    T_TERMOS, "classificacao_recomendada", "texto", OPCIONAL,
    dominio=("descritor", "sinônimo", "sugestão", "sem sugestões"),
    descricao="classificação da consulta: `descritor` e `sinônimo` recomendam linha; "
              "`sugestão` (só itens por similaridade) e `sem sugestões` não impõem linha; "
              "sempre gravado no termo consultado; coerente com `termos_localizados`")
CAMPOS_DA_CONSULTA = ("consultado_em", "origem_da_consulta", "termos_localizados",
                      "termo_recomendado", "classificacao_recomendada")
CampoFonte(T_TERMOS, "recusa_padronizacao", "texto", OPCIONAL,
           descricao="o motivo da recusa da padronização pelo ReT")
CampoFonte(T_TERMOS, "termo_adotado", "texto", OPCIONAL,
           descricao="a forma aceita, quando diferente do termo do quadro; `termos validar "
                     "--gravar` grava o vazio no termo consultado")
CampoFonte(T_TERMOS, "aceite_ReT", "booleano ou vazio", OPCIONAL,
           descricao="aceite do ReT: true ou false; vazio (\"\") ou ausente é sem decisão; "
                     "`termos validar --gravar` grava o vazio no termo consultado que aguarda "
                     "aceite")
D_CONTAGEM = CampoFonte(T_TERMOS, "contagem", "texto", OPCIONAL,
                        dominio=("irregular", "nao_contavel", "vetada"),
                        descricao="`irregular` e `vetada` exigem `formas`; `nao_contavel` não "
                                  "as admite; toda contagem exige `origem`")
EXC_IRREGULAR, EXC_NAO_CONTAVEL, EXC_VETADA = D_CONTAGEM.dominio
CampoFonte(T_TERMOS, "formas", "lista de textos", OPCIONAL,
           descricao="irregular: as formas de plural; vetada: a forma que não se usa")
CampoFonte(T_TERMOS, "origem", "texto", OPCIONAL,
           descricao="fonte ou decisão que sustenta a contagem; exigida com `contagem`")
CampoFonte(T_TERMOS, "equivale", "lista de textos", OPCIONAL,
           descricao="termos do quadro, da mesma faceta e de outro idioma, na forma "
                     "\"<termo> (<idioma>)\"; termo ausente do quadro reprova; a "
                     "equivalência não precisa ser recíproca")
CampoFonte(T_TERMOS, "nota_escopo", "texto", OPCIONAL,
           descricao="nota de escopo do termo")
# Faceta do termo excluído no arquivo de termos (seção `[excluidos]` do controle
# terminológico): a tabela leva só a identificação e os campos de contagem e a nota.
FACETA_EXCLUIDOS = "excluidos"
CAMPOS_EXCLUIDOS = ("faceta", "idioma", "termo", "contagem", "formas", "origem",
                    "nota_escopo")
D_REDUCAO = CampoFonte(T_TERMOS, "reducao", "tabela de textos", OPCIONAL,
           descricao="`{ <sigla> = \"<motivo>\" }`: o termo fica fora das strings da base; a "
                     "sigla é da tabela de bases do protocolo e o motivo não é vazio")
D_SUBCONJUNTOS = CampoFonte(T_TERMOS, "subconjuntos", "tabela de listas", OPCIONAL,
           descricao="`{ <sigla> = [\"<id>\"] }`: os subconjuntos da base que trazem o termo; "
                     "o id é declarado em `[[subconjuntos]]` da base, para a faceta do termo")
T_PALAVRAS = TabelaFonte("termos.palavras", X, "palavras", multipla=True, exigencia=OPCIONAL,
                         minimo=0,
                         descricao="contagem da palavra principal de uma locução (a última em "
                                   "`en`; a primeira em `pt` e `es`), nas mesmas regras de "
                                   "`[[termos]]`; palavra repetida no idioma reprova; não é "
                                   "sincronizada com o quadro")
CampoFonte(T_PALAVRAS, "forma", "texto", descricao="a palavra, na grafia do quadro")
CampoFonte(T_PALAVRAS, "idioma", "texto", descricao="idioma do quadro")
CampoFonte(T_PALAVRAS, "contagem", "texto", dominio=("irregular", "nao_contavel", "vetada"),
           descricao="`irregular` e `vetada` exigem `formas`; `nao_contavel` não as admite")
CampoFonte(T_PALAVRAS, "formas", "lista de textos", OPCIONAL,
           descricao="irregular: as formas de plural da palavra; vetada: a forma que não se "
                     "usa")
CampoFonte(T_PALAVRAS, "origem", "texto",
           descricao="fonte ou decisão que sustenta a contagem")


ORIGEM_REGRA, ORIGEM_TERMO, ORIGEM_PALAVRA = "regra", "termo", "palavra"

# Palavras que encerram o trecho flexionado em pt e es (preposição, artigo, contração).
PARADAS = {
    "pt": {"de", "do", "da", "dos", "das", "em", "no", "na", "nos", "nas", "ao", "aos", "à",
           "às", "a", "o", "os", "as", "por", "pelo", "pela", "pelos", "pelas", "para",
           "com", "sem", "sob", "sobre", "entre", "num", "numa"},
    "es": {"de", "del", "la", "las", "el", "los", "en", "a", "al", "por", "para", "con",
           "sin", "sobre", "entre"},
    "en": set(),
}
CONJUNCOES = {"pt": {"e", "ou"}, "es": {"y", "e", "o", "u"}, "en": {"and", "or"}}
# Preposições do inglês: na locução com preposição o núcleo não é a última palavra
# (`situation of use`), e a regra "flexiona-se a última palavra" erraria.
PREPOSICOES_EN = {"of", "for", "in", "to", "on", "at", "by", "with", "from", "into"}
# Terminações de adjetivo em inglês: a última palavra adjetiva não é núcleo flexionável.
ADJETIVO_EN = ("al", "ic", "ive", "ous", "ful", "less", "able", "ible", "ed", "aware")
# Terminações de adjetivo em pt e es. Só valem para o termo de uma palavra (adjetivo
# isolado): na locução, a primeira palavra é o núcleo, e o adjetivo que a segue concorda com
# ela. O adjetivo isolado não tem núcleo explícito, e a regra não decide se o plural se usa.
ADJETIVO_PT_ES = {"pt": ("al", "ar", "ico", "ica", "ivo", "iva", "oso", "osa", "vel"),
                  "es": ("al", "ar", "ico", "ica", "ivo", "iva", "oso", "osa", "ble")}


class Indecidivel(Exception):
    def __init__(self, termo, idioma, motivo):
        self.termo, self.idioma, self.motivo = termo, idioma, motivo
        super().__init__(f"{termo!r} ({idioma}): {motivo}")


def _sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")


def _tem_acento(s):
    return _sem_acento(s) != s


# ---------------------------------------------------------------------- por palavra
def _plural_en(p, termo):
    base = p.split("-")[-1].lower()
    pre = p[:len(p) - len(base)]
    if base.endswith("ing"):
        raise Indecidivel(termo, "en", "terminação -ing (gerúndio, em geral não contável)")
    if base.endswith(ADJETIVO_EN) and not base.endswith(("ion",)):
        raise Indecidivel(termo, "en", "classe adjetiva")
    if base.endswith("s"):
        raise Indecidivel(termo, "en", "terminação -s")
    if base.endswith(("f", "fe")):
        raise Indecidivel(termo, "en", "terminação -f")
    if base.endswith(("um", "ex", "ix")) or (base.endswith("on") and not base.endswith("ion")):
        raise Indecidivel(termo, "en", f"terminação -{base[-2:]} (plural latino ou grego)")
    if base.endswith("o"):
        raise Indecidivel(termo, "en", "terminação -o")
    if base.endswith("y") and len(base) > 1 and base[-2] not in "aeiou":
        return pre + base[:-1] + "ies"
    if base.endswith(("x", "z", "ch", "sh")):
        return pre + base + "es"
    return pre + base + "s"


def _plural_pt(p, termo):
    w = p.lower()
    if w.endswith("ão"):
        raise Indecidivel(termo, "pt", "terminação -ão")
    if w.endswith("s") or w.endswith("x"):
        raise Indecidivel(termo, "pt", f"terminação -{w[-1]}")
    if w.endswith("il"):
        raise Indecidivel(termo, "pt", "terminação -il")
    if w.endswith("al"):
        return p[:-2] + "ais"
    if w.endswith("el"):
        return p[:-2] + ("eis" if _tem_acento(w[:-2]) else "éis")
    if w.endswith("ol"):
        return p[:-2] + ("ois" if _tem_acento(w[:-2]) else "óis")
    if w.endswith("ul"):
        return p[:-2] + "uis"
    if w.endswith("m"):
        return p[:-1] + "ns"
    if w.endswith(("r", "z")):
        return p + "es"
    if w[-1] in "aeiouáéóâêôã":
        return p + "s"
    raise Indecidivel(termo, "pt", f"terminação -{w[-1]}")


def _plural_es(p, termo):
    w = p.lower()
    if w.endswith(("s", "x", "y")):
        raise Indecidivel(termo, "es", f"terminação -{w[-1]}")
    if w.endswith("z"):
        return p[:-1] + "ces"
    if w[-1] in "aeoáéó":
        return p + "s"
    if w[-1] in "iuíú":
        raise Indecidivel(termo, "es", f"terminação -{w[-1]}")
    if w.endswith("n"):
        # Oxítona acentuada perde o acento (situación → situaciones, patrón → patrones);
        # sem acento, a paroxítona ganha acento (imagen → imágenes): indecidível.
        if w[-2] in "áéíóú":
            return p[:-2] + _sem_acento(p[-2]) + "nes"
        raise Indecidivel(termo, "es", "terminação -n sem acento")
    if w[-1] in "lrdj":
        return p + "es"
    raise Indecidivel(termo, "es", f"terminação -{w[-1]}")


def plural_por_regra(termo, idioma):
    """O plural regular de `termo` em `idioma`, ou Indecidivel."""
    palavras = termo.split()
    if not palavras:
        raise Indecidivel(termo, idioma, "termo vazio")
    if idioma not in PARADAS:
        raise Indecidivel(termo, idioma, "idioma sem regra")
    if any(p.lower() in CONJUNCOES[idioma] for p in palavras):
        raise Indecidivel(termo, idioma, "termo com conjunção")
    if idioma == "en":
        if any(p.lower() in PREPOSICOES_EN for p in palavras[:-1]):
            raise Indecidivel(termo, idioma, "locução com preposição")
        return " ".join(palavras[:-1] + [_plural_en(palavras[-1], termo)])
    if len(palavras) == 1 and palavras[0].lower().endswith(ADJETIVO_PT_ES[idioma]):
        raise Indecidivel(termo, idioma, "classe adjetiva (adjetivo isolado)")
    funcao = _plural_pt if idioma == "pt" else _plural_es
    saida, parado = [], False
    for p in palavras:
        if not parado and p.lower() in PARADAS[idioma]:
            parado = True
        saida.append(p if parado else funcao(p, termo))
    return " ".join(saida)


# ------------------------------------------------------------------- palavra principal
def principal(termo, idioma):
    """A palavra principal da locução: em `en`, a última palavra (o último segmento, se tiver
    hífen); em `pt` e `es`, a primeira. Em caixa baixa, para a comparação."""
    palavras = termo.split()
    if not palavras:
        return ""
    if idioma == "en":
        return palavras[-1].split("-")[-1].lower()
    return palavras[0].lower()


def plural_com_palavra(termo, idioma, plurais):
    """Os plurais da locução com a palavra principal trocada por cada uma das `plurais` dela
    (palavra principal `irregular`); o resto da locução segue a regra. Indecidivel se o resto
    da locução a regra não decide."""
    palavras = termo.split()
    if not palavras:
        raise Indecidivel(termo, idioma, "termo vazio")
    if idioma not in PARADAS:
        raise Indecidivel(termo, idioma, "idioma sem regra")
    if any(p.lower() in CONJUNCOES[idioma] for p in palavras):
        raise Indecidivel(termo, idioma, "termo com conjunção")
    saida = []
    if idioma == "en":
        if any(p.lower() in PREPOSICOES_EN for p in palavras[:-1]):
            raise Indecidivel(termo, idioma, "locução com preposição")
        ultima = palavras[-1]
        pre = ultima[:len(ultima) - len(ultima.split("-")[-1])]
        return [" ".join(palavras[:-1] + [pre + f]) for f in plurais]
    funcao = _plural_pt if idioma == "pt" else _plural_es
    resto, parado = [], False
    for p in palavras[1:]:
        if not parado and p.lower() in PARADAS[idioma]:
            parado = True
        resto.append(p if parado else funcao(p, termo))
    return [" ".join([f] + resto) for f in plurais]


# ------------------------------------------------------------ arquivo de termos (contagens)
class Excecoes(dict):
    """As contagens declaradas no arquivo de termos: `{(termo, idioma): tabela}` das tabelas
    de `[[termos]]` com `contagem`, e `palavras` `{(forma, idioma): tabela}` das de
    `[[palavras]]`. O termo prevalece sobre a palavra principal, e a palavra, sobre a regra."""

    def __init__(self, *a, palavras=None, **k):
        super().__init__(*a, **k)
        self.palavras = dict(palavras or {})


def _chave_palavra(forma, idioma):
    return (normaliza_termo(forma), idioma)


def _confere_contagem(t, onde, doc, tabela, campo="contagem"):
    """Coerência da contagem de uma tabela: `origem`, e `formas` conforme o tipo."""
    tem = campo in t
    if "formas" in t and not tem:
        raise ProtocoloInvalido(tabela, f"{onde}: `formas` sem `contagem`", doc)
    if not tem:
        if "origem" in t:
            raise ProtocoloInvalido(tabela, f"{onde}: `origem` sem `contagem`", doc)
        return
    if not str(t.get("origem", "")).strip():
        raise ProtocoloInvalido(tabela, f"{onde}: `contagem` sem `origem`", doc)
    if t[campo] in (EXC_IRREGULAR, EXC_VETADA) and not t.get("formas"):
        raise ProtocoloInvalido(tabela, f"{onde}: `contagem` {t[campo]!r} sem `formas`", doc)
    if t[campo] == EXC_NAO_CONTAVEL and t.get("formas"):
        raise ProtocoloInvalido(tabela, f"{onde}: `nao_contavel` não tem `formas`", doc)


def _confere_consulta(t, onde, doc):
    """Coerência da consulta de uma tabela: `origem_da_consulta` só no termo consultado, e o
    termo consultado com a origem."""
    consultado = bool(str(t.get("consultado_em", "")).strip())
    if "origem_da_consulta" in t and not consultado:
        raise ProtocoloInvalido(D_ORIGEM_DA_CONSULTA,
                                f"{onde}: `origem_da_consulta` sem `consultado_em`; a origem "
                                f"só existe em termo consultado — para reconsultar, apague "
                                f"também a origem", doc)
    if consultado and "origem_da_consulta" not in t:
        raise ProtocoloInvalido(D_ORIGEM_DA_CONSULTA,
                                f"{onde}: `consultado_em` sem `origem_da_consulta`; a consulta "
                                f"registra a origem (`automática` ou `manual`)", doc)


def _confere_classificacao(t, onde, doc):
    """No termo consultado com `classificacao_recomendada`, o valor concorda com
    `termos_localizados`: `descritor` e `sinônimo` pedem itens de instrumento; `sugestão`,
    itens; `sem sugestões`, a lista `["sem sugestões"]`. Incoerente reprova nomeando o valor."""
    valor = t.get(D_RECOMENDACAO.chave)
    if valor is None or not str(t.get("consultado_em", "")).strip():
        return
    itens = [str(x).strip() for x in t.get("termos_localizados", []) if str(x).strip()]
    sem = itens == ["sem sugestões"]
    coerente = (sem if valor == "sem sugestões" else bool(itens) and not sem)
    if not coerente:
        raise ProtocoloInvalido(D_RECOMENDACAO,
                                f"{onde}: `classificacao_recomendada = {valor}` é incoerente "
                                f"com `termos_localizados = {itens}`", doc)


def le_termos_texto(texto, doc):
    """O arquivo de termos lido e conferido: `(termos, palavras)`, listas de tabelas na
    ordem do arquivo; ([], []) para texto vazio ou ausente. PROTOCOLO_ILEGIVEL para TOML
    inválido, campo fora do esquema, chave repetida ou contagem incoerente com `formas` ou sem
    `origem`, nomeando a tabela e o campo. O esquema está em `projeto mostrar --gramatica`."""
    if not (texto or "").strip():
        return [], []
    try:
        dado = le_toml(texto)
    except TOMLDecodeError as e:
        raise ProtocoloInvalido(T_TERMOS, f"não é TOML válido: {e}", doc) from None
    for i, t in enumerate(dado.get("termos", []) if isinstance(dado.get("termos"), list)
                          else [], 1):
        if isinstance(t, dict) and t.get("faceta") == FACETA_EXCLUIDOS:
            for campo in t:
                if campo not in CAMPOS_EXCLUIDOS:
                    onde = (f"termos[{i}] {t.get('termo')!r} ({t['faceta']}, "
                            f"{t.get('idioma')})")
                    raise ProtocoloInvalido(
                        T_TERMOS,
                        f"{onde}: campo `{campo}` não se admite em tabela de termo excluído; "
                        f"só `contagem`, `formas`, `origem` e `nota_escopo`", doc)
        # Vazio vale como ausente nos campos de domínio da consulta.
        elif isinstance(t, dict):
            for c in (D_ORIGEM_DA_CONSULTA.chave, D_RECOMENDACAO.chave):
                if t.get(c) == "":
                    del t[c]
    DE.valida_esquema(dado, doc, raiz=T_RAIZ_TERMOS)
    vistas, termos = {}, []
    for i, t in enumerate(dado.get("termos", []), 1):
        onde = f"termos[{i}] {t['termo']!r} ({t['faceta']}, {t['idioma']})"
        k = (t["faceta"], t["idioma"], normaliza_termo(t["termo"]))
        if k in vistas:
            raise ProtocoloInvalido(T_TERMOS, f"{onde}: tabela repetida (já em "
                                                f"{vistas[k]})", doc)
        vistas[k] = f"termos[{i}]"
        if t["faceta"] != FACETA_EXCLUIDOS:
            _confere_consulta(t, onde, doc)
            _confere_classificacao(t, onde, doc)
        _confere_contagem(t, onde, doc, T_TERMOS)
        termos.append(t)
    vistas, palavras = {}, []
    for i, t in enumerate(dado.get("palavras", []), 1):
        onde = f"palavras[{i}] {t['forma']!r} ({t['idioma']})"
        k = _chave_palavra(t["forma"], t["idioma"])
        if k in vistas:
            raise ProtocoloInvalido(T_PALAVRAS, f"{onde}: palavra repetida para o "
                                                  f"idioma (já em {vistas[k]})", doc)
        vistas[k] = f"palavras[{i}]"
        if not str(t["origem"]).strip():
            raise ProtocoloInvalido(T_PALAVRAS, f"{onde}: `origem` vazia", doc)
        _confere_contagem(t, onde, doc, T_PALAVRAS)
        palavras.append(t)
    return termos, palavras


def le_excecoes(ctx):
    """As contagens do arquivo de termos (`[protocolo] termos`) como `Excecoes`; vazio sem o
    arquivo. Contagem de dois termos iguais em facetas diferentes, divergentes, reprova com
    PROTOCOLO_ILEGIVEL."""
    doc = f"{DE.TERMOS} ({ctx.config.valor('protocolo.termos')})"
    termos, palavras = le_termos_texto(ctx.texto_termos, doc)
    saida = Excecoes(palavras={_chave_palavra(p["forma"], p["idioma"]): _como_excecao(p)
                               for p in palavras})
    for t in termos:
        if "contagem" not in t:
            continue
        chave = (t["termo"], t["idioma"])
        e = _como_excecao(t)
        if chave in saida and saida[chave] != e:
            raise ProtocoloInvalido(
                T_TERMOS, f"{t['termo']!r} ({t['idioma']}): contagem divergente do mesmo "
                            f"termo em duas facetas", doc)
        saida[chave] = e
    return saida


def _como_excecao(t):
    """A tabela com `contagem` na forma que os consumidores usam: `tipo`, `formas`, `origem`."""
    e = {"tipo": t["contagem"], "origem": t["origem"]}
    if t.get("formas"):
        e["formas"] = list(t["formas"])
    return e


def orfas(excecoes, d, a_mao=()):
    """Contagens de termo que não está em nenhuma STR nem em lista escrita à mão na fonte de
    uma base (`a_mao`: termos de subconjuntos e da forma curada), para relato."""
    from ..geracao import nucleo                                          # noqa: PLC0415
    usados = {t for f in d["tabelas"] for t in nucleo(d, f["id"])} | set(a_mao)
    return [k for k in excecoes if k[0] not in usados]


def _da_palavra(termo, idioma, excecoes):
    """(palavra, tabela) da palavra principal da locução em `[[palavras]]`; (None, None) sem
    ela, ou quando o próprio termo é a palavra."""
    palavras = getattr(excecoes, "palavras", None)
    if not palavras:
        return None, None
    w = principal(termo, idioma)
    e = palavras.get(_chave_palavra(w, idioma))
    return (w, e) if e else (None, None)


def formas(termo, idioma, excecoes):
    """[(forma de plural, origem)] de `termo` em `idioma`; [] se não contável. A contagem do
    termo prevalece sobre a da palavra principal, e a da palavra, sobre a regra. A origem é
    `regra`, `termo` ou `palavra <palavra>`. A vetada tira da regra a forma que não se usa."""
    e = excecoes.get((termo, idioma))
    if e is not None:
        if e["tipo"] == EXC_IRREGULAR:
            return [(f, ORIGEM_TERMO) for f in e["formas"]]
        if e["tipo"] == EXC_NAO_CONTAVEL:
            return []
        try:
            regra = plural_por_regra(termo, idioma)
        except Indecidivel:
            return []
        return [] if regra in e["formas"] else [(regra, ORIGEM_REGRA)]
    w, p = _da_palavra(termo, idioma, excecoes)
    if p is not None:
        origem = f"{ORIGEM_PALAVRA} {w}"
        if p["tipo"] == EXC_NAO_CONTAVEL:
            return []
        if p["tipo"] == EXC_IRREGULAR:
            return [(f, origem) for f in plural_com_palavra(termo, idioma, p["formas"])]
        regra = plural_por_regra(termo, idioma)
        proibidas = {f.lower() for f in p["formas"]}
        if any(x.lower() in proibidas for x in regra.split()):
            return []
        return [(regra, ORIGEM_REGRA)]
    return [(plural_por_regra(termo, idioma), ORIGEM_REGRA)]


def formas_de_numero(termos, idiomas_de, excecoes):
    """Formas de plural (regra ou contagem) dos termos da lista: um termo que já é forma de
    número de outro (`thesauri` de `thesaurus`) não se flexiona de novo."""
    saida = set()
    for t in termos:
        for i in idiomas_de(t):
            try:
                saida |= {f for f, _ in formas(t, i, excecoes)}
            except Indecidivel:
                pass
    return saida


def vetadas(termo, idioma, excecoes):
    e = excecoes.get((termo, idioma))
    if e is not None:
        return list(e["formas"]) if e["tipo"] == EXC_VETADA else []
    w, p = _da_palavra(termo, idioma, excecoes)
    if p is not None and p["tipo"] == EXC_VETADA:
        try:
            regra = plural_por_regra(termo, idioma)
        except Indecidivel:
            return []
        if any(x.lower() in {f.lower() for f in p["formas"]} for x in regra.split()):
            return [regra]
    return []


def nao_contavel(termo, idioma, excecoes):
    e = excecoes.get((termo, idioma))
    if e is not None:
        return e["tipo"] == EXC_NAO_CONTAVEL
    w, p = _da_palavra(termo, idioma, excecoes)
    return p is not None and p["tipo"] == EXC_NAO_CONTAVEL


def relatos_de_contagem(ctx, d):
    """[(tipo, texto)] do que o arquivo de termos declara de mais ou de menos, sem reprovar:
    `redundante` (contagem de `[[termos]]` igual à que o termo herdaria da palavra) e
    `candidata` (palavra principal sem `[[palavras]]` cujas locuções do quadro, duas ou mais,
    declaram todas a mesma contagem por termo)."""
    doc = f"{DE.TERMOS} ({ctx.config.valor('protocolo.termos')})"
    termos, palavras = le_termos_texto(ctx.texto_termos, doc)
    exc = le_excecoes(ctx)
    saida = []
    quadro = [(f["id"], i, t) for f in d["tabelas"] for i in d["idiomas"]
              for t in f["termos"][i]]
    for t in termos:
        chave = (t["termo"], t["idioma"])
        if "contagem" not in t or chave not in exc:
            continue
        w, p = _da_palavra(t["termo"], t["idioma"], exc)
        if p is None or len(t["termo"].split()) < 2:
            continue
        if t["contagem"] != p["tipo"] or t["contagem"] == EXC_VETADA:
            continue
        if t["contagem"] == EXC_NAO_CONTAVEL:
            igual = True
        else:
            try:
                igual = sorted(t["formas"]) == sorted(plural_com_palavra(
                    t["termo"], t["idioma"], p["formas"]))
            except Indecidivel:
                igual = False
        if igual:
            saida.append(("redundante",
                          f"{t['termo']!r} ({t['idioma']}): a contagem {t['contagem']!r} do "
                          f"termo repete a da palavra {w!r} em `[[palavras]]`; retirar a do "
                          f"termo"))
    declaradas = {_chave_palavra(p["forma"], p["idioma"]) for p in palavras}
    por_palavra = {}
    for _, idioma, termo in quadro:
        if len(termo.split()) < 2:
            continue
        w = principal(termo, idioma)
        if (normaliza_termo(w), idioma) in declaradas:
            continue
        por_palavra.setdefault((w, idioma), set()).add(termo)
    for (w, idioma), locucoes in sorted(por_palavra.items()):
        if len(locucoes) < 2:
            continue
        contagens = [exc.get((t, idioma)) for t in sorted(locucoes)]
        if any(c is None for c in contagens):
            continue
        if len({(c["tipo"], tuple(c.get("formas", ()))) for c in contagens}) != 1:
            continue
        saida.append(("candidata",
                      f"palavra {w!r} ({idioma}): as locuções {', '.join(sorted(locucoes))} "
                      f"declaram a mesma contagem por termo; declarar a palavra em "
                      f"`[[palavras]]` e retirar as contagens por termo"))
    return saida


# ====================================================================== selo do quadro
def selo_do_quadro(ctx, d=None):
    """O selo (16 hexadecimais) do quadro de que a geração lê: os termos de cada faceta, linha
    e idioma e as contagens de `[[termos]]` e `[[palavras]]`, em forma canônica ordenada.
    Calculado dos dados lidos: comentário, espaço e ordem das tabelas não o mudam. É o que o
    procedimento grava no aviso e o que `buscas validar` e `protocolo validar` comparam."""
    d = ctx.protocolo() if d is None else d
    exc = le_excecoes(ctx)

    def conta(e):
        return [e["tipo"], sorted(e.get("formas") or [])]
    quadro = {f["id"]: {i: {r: list(ts) for r, ts in linhas.items()}
                        for i, linhas in f["linhas"].items()} for f in d["tabelas"]}
    termos = sorted([t, i, conta(e)] for (t, i), e in exc.items())
    palavras = sorted([f, i, conta(e)] for (f, i), e in exc.palavras.items())
    forma = json.dumps([quadro, termos, palavras], sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(forma.encode("utf-8")).hexdigest()[:16]
