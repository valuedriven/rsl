"""O registro da validação terminológica: um TOML, uma tabela `[[termos]]` por termo do quadro.

O registro (`[dados] validacao`) tem uma tabela por termo do quadro terminológico,
identificada por `faceta`, `idioma` e `termo_informado` (na grafia do quadro). A chave lógica
é `(faceta, idioma, termo normalizado)`: a mesma forma em dois idiomas são duas tabelas.

Campos e quem os escreve:

- do script: `consultado_em` (marcador de congelamento), `termos_localizados` (lista de
  termos, cada um com o instrumento que o devolveu entre parênteses,
  `"Teaching methods (unesco)"`; com recomendação, o primeiro é o recomendado; sem nada
  devolvido, `["sem sugestões"]`), `recomendacao` (`descritor`, `sinônimo` ou vazio) e
  `termo_recomendado` (o rótulo, sem o instrumento, calculado de `termos_localizados`);
- do pesquisador: `aceite_ReT` (booleano; ausente é sem decisão) e `termo_adotado` (a forma
  aceita, quando diferente).

A tabela só com a identificação é termo aguardando consulta. O registro é sincronizado com o
quadro por construção (`sincroniza`): o registro em memória é sempre gerado das chaves do
quadro, e o que se grava é esse conjunto, sem termo a mais nem a menos. A conferência do
arquivo em disco é `diferenca`.

A leitura aceita o layout anterior e converte em memória `termo` → `termo_informado`,
`termos_recomendados` → `termos_localizados` e `parecer_ReT = ok/não` → `aceite_ReT =
true/false`, com valor vazio ausente; o primeiro `--gravar` regrava no layout novo. Campo
desconhecido, identificação ausente, chave repetida, valor fora do domínio, nome antigo e
nome novo na mesma tabela, `aceite_ReT` não booleano, `termo_recomendado` no layout anterior e
o formato anterior (`[[decisoes]]`) reprovam a leitura com DADOS, nomeando a tabela. A
regravação normaliza o arquivo e descarta comentários escritos à mão.

Este módulo não decide nem consulta: valida a forma, lê, sincroniza e escreve.
"""

import datetime
import json
import os
import pathlib
import re
import tomllib

from ..erros import DadosInvalidos
from ..markdown import normaliza

CAMPOS_ID = ("faceta", "idioma", "termo_informado")
# `termos_localizados` antes de `recomendacao`: a ordem é a do arquivo, e o termo
# recomendado é o primeiro item da lista.
CAMPOS_SCRIPT = ("consultado_em", "termos_localizados", "recomendacao",
                 "termo_recomendado")
CAMPOS_RET = ("aceite_ReT", "termo_adotado")
CAMPOS = CAMPOS_ID + CAMPOS_SCRIPT + CAMPOS_RET

# Layout anterior: o nome antigo é aceito e convertido; antigo e novo na mesma tabela
# reprovam, em vez de escolher um deles.
ANTIGOS = {"termo": "termo_informado",
           "termos_recomendados": "termos_localizados",
           "parecer_ReT": "aceite_ReT"}
NOVOS = tuple(ANTIGOS.values())
# Campos renomeados em versão anterior do layout: o nome antigo reprova, nomeando o novo.
RENOMEADOS = {"termo_ajustado": "termo_adotado",
              "termos_sugeridos": "termos_localizados"}
# Campos do formato anterior, absorvidos por `termos_localizados`.
RETIRADOS = ("instrumento", "termo_encontrado", "encontrados")
SEM_SUGESTOES = "sem sugestões"

REC_DESCRITOR, REC_SINONIMO = "descritor", "sinônimo"
RECOMENDACOES = (REC_DESCRITOR, REC_SINONIMO)

CABECALHO = (
    "# Registro da validação terminológica: uma tabela [[termos]] por termo do quadro.\n"
    "# O pesquisador edita só `aceite_ReT` (true ou false; ausente é sem decisão) e\n"
    "# `termo_adotado`. Os demais campos são do script (`python3 -m rsl termos buscar\n"
    "# --gravar`); para reconsultar um termo, apagar consultado_em, termos_localizados,\n"
    "# recomendacao e termo_recomendado. Termo consultado sem sugestão recebe\n"
    "# `aceite_ReT = true` do script.\n"
    "# A regravação normaliza o arquivo e descarta comentários escritos à mão.\n")


def chave(faceta, idioma, termo):
    """Chave lógica de uma tabela: faceta, idioma e termo normalizado."""
    return (str(faceta), idioma, normaliza(termo))


def chave_de(tabela):
    return chave(tabela["faceta"], tabela["idioma"], tabela["termo_informado"])


def nome(tabela):
    """O termo, a faceta e o idioma, para mensagens."""
    return (f"{tabela.get('termo_informado')!r} ({tabela.get('faceta')}, "
            f"{tabela.get('idioma')})")


def consultado(tabela):
    """O termo tem consulta registrada (congelado)."""
    return bool((tabela.get("consultado_em") or "").strip())


def aceite(tabela):
    """O aceite do ReT: True, False, ou None quando ainda não há decisão."""
    valor = tabela.get("aceite_ReT")
    return valor if isinstance(valor, bool) else None


def decidido(tabela):
    """O ReT deu aceite (True) ou recusou (False); ausente é sem decisão."""
    return aceite(tabela) is not None


# --------------------------------------------------------------------------- leitura
def _texto(valor, onde, campo):
    if isinstance(valor, (datetime.datetime, datetime.date)) and campo == "consultado_em":
        return valor.isoformat()
    if not isinstance(valor, str):
        raise DadosInvalidos(f"{onde}: `{campo}` não é texto")
    return valor.strip()


def _dominio(valor, admitidos, onde, campo, quem):
    v = valor.casefold()
    if v and v not in admitidos:
        raise DadosInvalidos(f"{onde}: `{campo}` {valor!r} fora do domínio para {quem}; "
                             f"admitidos: {', '.join(repr(a) for a in admitidos)} ou vazio")
    return v


def _converte_antigo(t, onde):
    """Traduz a tabela do layout anterior para os nomes novos, em memória. Nome antigo já
    convertido não se mistura com o novo; `termo_recomendado` não existe no layout anterior."""
    antigos = [c for c in ANTIGOS if c in t]
    if not antigos:
        return t
    novos = [c for c in NOVOS if c in t]
    if novos:
        pares = [f"`{a}` e `{n}`" for a, n in ANTIGOS.items() if a in t and n in t]
        if not pares:
            pares = [f"`{antigos[0]}` e `{novos[0]}`"]
        raise DadosInvalidos(f"{onde}: nome antigo e nome novo na mesma tabela "
                             f"({', '.join(pares)}); use só o nome novo")
    if "termo_recomendado" in t:
        raise DadosInvalidos(f"{onde}: `termo_recomendado` no layout anterior; o campo é do "
                             f"layout novo, e a tabela antiga se converte por inteiro")
    novo = {}
    for campo, valor in t.items():
        novo[ANTIGOS.get(campo, campo)] = valor
    parecer = t.get("parecer_ReT")
    if parecer is not None:
        if not isinstance(parecer, str):
            raise DadosInvalidos(f"{onde}: `parecer_ReT` não é texto no layout anterior")
        v = parecer.strip().casefold()
        if v == "ok":
            novo["aceite_ReT"] = True
        elif v == "não":
            novo["aceite_ReT"] = False
        elif v == "":
            novo.pop("aceite_ReT", None)
        else:
            raise DadosInvalidos(f"{onde}: `parecer_ReT` {parecer!r} fora do domínio do "
                                 f"layout anterior; admitidos: 'ok', 'não' ou vazio")
    return novo


def le(texto, caminho):
    """Tabelas do registro, na ordem do arquivo; [] para texto None (registro ausente).
    DadosInvalidos se ilegível ou fora da forma."""
    if texto is None:
        return []
    try:
        dado = tomllib.loads(texto)
    except tomllib.TOMLDecodeError as e:
        raise DadosInvalidos(f"{caminho}: registro da validação ilegível ({e})") from None
    if "decisoes" in dado:
        raise DadosInvalidos(f"{caminho}: tabelas `[[decisoes]]` do formato anterior; o "
                             f"registro passou a ser por termo, em `[[termos]]` (uma tabela "
                             f"por termo do quadro)")
    desconhecidas = sorted(set(dado) - {"termos"})
    if desconhecidas:
        raise DadosInvalidos(f"{caminho}: chave desconhecida {desconhecidas}; o único vetor "
                             f"de topo é `termos`")
    tabelas = dado.get("termos", [])
    if not isinstance(tabelas, list):
        raise DadosInvalidos(f"{caminho}: `termos` não é lista de tabelas")
    saida, vistas = [], {}
    for n, bruta in enumerate(tabelas, 1):
        onde = f"{caminho}: termos[{n}]"
        if not isinstance(bruta, dict):
            raise DadosInvalidos(f"{onde}: não é tabela")
        t = _converte_antigo(bruta, onde)
        for campo in CAMPOS_ID:
            if campo not in t or not isinstance(t[campo], str) or not t[campo].strip():
                raise DadosInvalidos(f"{onde}: falta a identificação `{campo}`")
        item = {c: t[c].strip() for c in CAMPOS_ID}
        onde = f"{onde} {nome(item)}"
        retirados = [c for c in RETIRADOS if c in t]
        if retirados:
            raise DadosInvalidos(f"{onde}: campo retirado {retirados}; as respostas passaram ao "
                                 f"campo único `termos_localizados`, cada termo com o "
                                 f"instrumento entre parênteses")
        for antigo, novo in RENOMEADOS.items():
            if antigo in t:
                raise DadosInvalidos(f"{onde}: campo renomeado `{antigo}`; o nome passou a "
                                     f"`{novo}`")
        fora = sorted(set(t) - set(CAMPOS))
        if fora:
            raise DadosInvalidos(f"{onde}: campo desconhecido {fora} (admitidos: "
                                 f"{list(CAMPOS)})")
        k = chave_de(item)
        if k in vistas:
            raise DadosInvalidos(f"{onde}: chave repetida (já em {vistas[k]})")
        vistas[k] = f"termos[{n}]"
        for campo in CAMPOS_SCRIPT + CAMPOS_RET:
            if campo not in t:
                continue
            if campo == "aceite_ReT":
                if not isinstance(t[campo], bool):
                    raise DadosInvalidos(f"{onde}: `aceite_ReT` {t[campo]!r} não é booleano; "
                                         f"admitidos: true, false ou ausente")
                item[campo] = t[campo]
                continue
            if campo == "termos_localizados":
                valor = t[campo]
                if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
                    raise DadosInvalidos(f"{onde}: `termos_localizados` não é lista de textos")
                item[campo] = [x.strip() for x in valor if x.strip()]
                continue
            valor = _texto(t[campo], onde, campo)
            if campo == "recomendacao":
                valor = _dominio(valor, RECOMENDACOES, onde, campo, nome(item))
            if valor:
                item[campo] = valor
        saida.append(item)
    return saida


# --------------------------------------------------------------------------- escrita
def _string(valor):
    """String básica TOML: os escapes do JSON são válidos em TOML."""
    return json.dumps(str(valor), ensure_ascii=False)


def escreve(tabelas):
    """Texto TOML determinístico: as tabelas na ordem recebida, sem campo vazio do script.
    Na tabela de termo consultado, `termo_adotado` é sempre escrito, vazio quando não
    preenchido, para que o pesquisador o encontre no arquivo; `aceite_ReT` só é escrito
    quando há decisão (true ou false). A do termo aguardando consulta fica só com a
    identificação."""
    partes = [CABECALHO.rstrip()]
    for t in tabelas:
        linhas = ["[[termos]]"]
        for campo in CAMPOS:
            if campo == "aceite_ReT":
                if isinstance(t.get(campo), bool):
                    linhas.append(f"{campo} = {'true' if t[campo] else 'false'}")
                continue
            if campo == "termo_adotado":
                if consultado(t):
                    linhas.append(f"{campo} = {_string(t.get(campo) or '')}")
                continue
            valor = t.get(campo)
            if campo == "termos_localizados":
                itens = [x for x in (valor or []) if str(x).strip()]
                if itens:
                    linhas.append("termos_localizados = [" +
                                  ", ".join(_string(x) for x in itens) + "]")
                continue
            valor = (valor or "").strip() if isinstance(valor, str) else valor
            if valor:
                linhas.append(f"{campo} = {_string(valor)}")
        partes.append("\n".join(linhas))
    return "\n\n".join(partes) + "\n"


def grava(caminho, tabelas):
    """Gravação atômica: arquivo temporário ao lado e troca."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_name(caminho.name + ".tmp")
    temporario.write_text(escreve(tabelas), encoding="utf-8")
    os.replace(temporario, caminho)


# -------------------------------------------------------------------- sincronização
def termos_do_quadro(d):
    """(faceta, idioma, termo) de cada termo do quadro, na ordem do protocolo."""
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            for termo in f["termos"][idioma]:
                yield f["id"], idioma, termo


def sincroniza(d, tabelas, ligada=True):
    """O registro em memória gerado das chaves do quadro: para cada termo, a tabela lida com
    a mesma chave (com a grafia do quadro), ou uma tabela nova, só com a identificação.
    Tabela sem termo no quadro não é copiada. `ligada=False` desliga a regra, copiando também
    as tabelas excedentes (para o autoteste provar que o caso falharia sem ela)."""
    por_chave = {chave_de(t): t for t in tabelas or []}
    saida, usadas = [], set()
    for fid, idioma, termo in termos_do_quadro(d):
        k = chave(fid, idioma, termo)
        if k in usadas:
            continue
        usadas.add(k)
        lida = por_chave.get(k, {})
        nova = {c: lida[c] for c in CAMPOS_SCRIPT + CAMPOS_RET if c in lida}
        saida.append(atualiza({"faceta": fid, "idioma": idioma, "termo_informado": termo,
                               **nova}))
    if not ligada:
        saida += [t for k, t in por_chave.items() if k not in usadas]
    return saida


def diferenca(d, tabelas):
    """(ausentes, excedentes): termos do quadro sem tabela no registro, e tabelas sem termo
    no quadro, cada um como (faceta, idioma, termo)."""
    quadro = {chave(*x): x for x in termos_do_quadro(d)}
    lidas = {chave_de(t): (t["faceta"], t["idioma"], t["termo_informado"])
             for t in tabelas or []}
    ausentes = [x for k, x in quadro.items() if k not in lidas]
    excedentes = [x for k, x in lidas.items() if k not in quadro]
    return ausentes, excedentes


def por_chave(tabelas):
    return {chave_de(t): t for t in tabelas or []}


_ORIGEM = re.compile(r"\(([^()]+)\)\s*$")


def sugerido(rotulo, sigla):
    """Item de `termos_localizados`: o termo e o instrumento entre parênteses."""
    return f"{rotulo} ({sigla})"


def instrumento(tabela):
    """Sigla do instrumento do termo recomendado (o primeiro de `termos_localizados`), ou ""
    sem recomendação."""
    if not tabela.get("recomendacao"):
        return ""
    itens = tabela.get("termos_localizados") or []
    m = _ORIGEM.search(itens[0]) if itens else None
    return m.group(1).strip() if m else ""


def siglas(tabela):
    """Siglas dos instrumentos que devolveram algum item de `termos_localizados`."""
    saida = set()
    for item in tabela.get("termos_localizados") or []:
        m = _ORIGEM.search(item)
        if m:
            saida.add(m.group(1).strip())
    return saida


def sem_sugestoes(tabela):
    return (tabela.get("termos_localizados") or []) == [SEM_SUGESTOES]


def rotulo(item):
    """O termo de um item de `termos_localizados`, sem o instrumento entre parênteses."""
    return _ORIGEM.sub("", item).strip()


def _forma(texto):
    return normaliza(texto).replace("-", " ")


def semelhanca(termo, item):
    """Semelhança de grafia entre o termo buscado e o termo de um item, de 0 a 1
    (`difflib.SequenceMatcher` sobre as formas sem caixa e sem acento). É medida lexical, não
    semântica."""
    import difflib                                                  # noqa: PLC0415
    return difflib.SequenceMatcher(None, _forma(termo), _forma(rotulo(item))).ratio()


def ordena(termo, itens, fixo=0):
    """Os itens em ordem decrescente de semelhança com o termo buscado, mantendo os `fixo`
    primeiros no lugar (o termo recomendado) e, no empate, a ordem recebida."""
    resto = sorted(enumerate(itens[fixo:]), key=lambda x: (-semelhanca(termo, x[1]), x[0]))
    return list(itens[:fixo]) + [x for _, x in resto]


def recomendado(tabela):
    """O `termo_recomendado` calculado de `termos_localizados`: com `recomendacao`, o primeiro
    item, que é o termo recomendado; sem recomendação, o mais próximo de `termo_informado`
    pela semelhança de grafia; sem sugestões, o próprio `termo_informado`. Devolve o rótulo,
    sem o instrumento."""
    itens = tabela.get("termos_localizados") or []
    if not itens or sem_sugestoes(tabela):
        return (tabela.get("termo_informado") or "").strip()
    if tabela.get("recomendacao"):
        return rotulo(itens[0])
    return rotulo(ordena(tabela.get("termo_informado") or "", itens)[0])


def atualiza(tabela):
    """Recalcula `termo_recomendado` e preenche `aceite_ReT = true` quando a lista é
    `["sem sugestões"]` e o aceite está ausente (decisão do pesquisador, 2026-12-04). Aceite
    já dado, true ou false, não é sobrescrito."""
    if tabela.get("termos_localizados"):
        tabela["termo_recomendado"] = recomendado(tabela)
    if sem_sugestoes(tabela) and "aceite_ReT" not in tabela:
        tabela["aceite_ReT"] = True
    return tabela


def adota(tabela, restrita=True):
    """Com `aceite_ReT = true` e `termo_adotado` vazio, o termo adotado é o
    `termo_recomendado`, quando a forma dele difere da do `termo_informado` pela normalização,
    haja ou não recomendação, escrito em caixa baixa. Sem aceite (false ou ausente), nada é
    adotado. Devolve o termo adotado agora, ou None. `restrita=False` desliga as restrições de
    aceite, de forma igual e de plural (para o autoteste provar que o caso falharia sem elas).
    """
    if (tabela.get("termo_adotado") or "").strip():
        return None
    if restrita and aceite(tabela) is not True:
        return None
    rec = (tabela.get("termo_recomendado") or "").strip() or recomendado(tabela)
    if not rec:
        return None
    termo = tabela.get("termo_informado", "")
    if restrita and normaliza(rec) == normaliza(termo):
        return None
    from .padronizacao import caixa_baixa, singular                 # noqa: PLC0415
    if restrita and normaliza(singular(rec, tabela.get("idioma", ""), {}) or "") \
            == normaliza(termo):
        return None         # só o plural do termo: o quadro fica na forma base
    rec = caixa_baixa(rec)          # o quadro registra o termo em caixa baixa
    tabela["termo_adotado"] = rec
    return rec
