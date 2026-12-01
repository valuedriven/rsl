"""O registro da validação terminológica: um TOML, uma tabela `[[termos]]` por termo do quadro.

O registro (`[dados] validacao`) tem uma tabela por termo do quadro terminológico,
identificada por `faceta`, `idioma` e `termo` (na grafia do quadro). A chave lógica é
`(faceta, idioma, termo normalizado)`: a mesma forma em dois idiomas são duas tabelas.

Campos e quem os escreve:

- do script: `consultado_em` (marcador de congelamento), `recomendacao` (`descritor`,
  `sinônimo` ou vazio) e `termos_recomendados` (lista de termos, cada um com o instrumento que o
  devolveu entre parênteses, `"Teaching methods (unesco)"`; com recomendação, o primeiro é o
  recomendado; sem nada devolvido, `["sem sugestões"]`);
- do pesquisador: `parecer_ReT` (`ok`, `não` ou vazio, sem distinção de caixa) e
  `termo_adotado` (a forma aceita, quando diferente).

A tabela só com a identificação é termo aguardando consulta. O registro é sincronizado com o
quadro por construção (`sincroniza`): o registro em memória é sempre gerado das chaves do
quadro, e o que se grava é esse conjunto, sem termo a mais nem a menos. A conferência do
arquivo em disco é `diferenca`.

Campo desconhecido, identificação ausente, chave repetida, valor fora do domínio e o formato
anterior (`[[decisoes]]`) reprovam a leitura com DADOS, nomeando a tabela. A regravação
normaliza o arquivo e descarta comentários escritos à mão.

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

CAMPOS_ID = ("faceta", "idioma", "termo")
CAMPOS_SCRIPT = ("consultado_em", "termos_recomendados", "recomendacao")
# Campos renomeados: o nome antigo reprova, nomeando o novo.
RENOMEADOS = {"termo_ajustado": "termo_adotado",
              "termos_sugeridos": "termos_recomendados"}
# Campos do formato anterior, absorvidos por `termos_recomendados`.
RETIRADOS = ("instrumento", "termo_encontrado", "encontrados")
SEM_SUGESTOES = "sem sugestões"
CAMPOS_RET = ("parecer_ReT", "termo_adotado")
CAMPOS = CAMPOS_ID + CAMPOS_SCRIPT + CAMPOS_RET

REC_DESCRITOR, REC_SINONIMO = "descritor", "sinônimo"
RECOMENDACOES = (REC_DESCRITOR, REC_SINONIMO)
PARECER_OK, PARECER_NAO = "ok", "não"
PARECERES = (PARECER_OK, PARECER_NAO)

CABECALHO = (
    "# Registro da validação terminológica: uma tabela [[termos]] por termo do quadro.\n"
    "# O pesquisador edita só `parecer_ReT` (ok ou não) e `termo_adotado`. Os demais campos\n"
    "# são do script (`python3 -m rsl termos buscar --gravar`); para reconsultar um termo,\n"
    "# apagar consultado_em, recomendacao e termos_recomendados. Termo consultado sem sugestão\n"
    "# recebe `parecer_ReT = \"ok\"` do script.\n"
    "# A regravação normaliza o arquivo e descarta comentários escritos à mão.\n")


def chave(faceta, idioma, termo):
    """Chave lógica de uma tabela: faceta, idioma e termo normalizado."""
    return (str(faceta), idioma, normaliza(termo))


def chave_de(tabela):
    return chave(tabela["faceta"], tabela["idioma"], tabela["termo"])


def nome(tabela):
    """O termo, a faceta e o idioma, para mensagens."""
    return f"{tabela.get('termo')!r} ({tabela.get('faceta')}, {tabela.get('idioma')})"


def consultado(tabela):
    """O termo tem consulta registrada (congelado)."""
    return bool((tabela.get("consultado_em") or "").strip())


def parecer(tabela):
    """O parecer do ReT, em minúsculas; "" sem parecer."""
    return (tabela.get("parecer_ReT") or "").strip().casefold()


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
    for n, t in enumerate(tabelas, 1):
        onde = f"{caminho}: termos[{n}]"
        if not isinstance(t, dict):
            raise DadosInvalidos(f"{onde}: não é tabela")
        for campo in CAMPOS_ID:
            if campo not in t or not isinstance(t[campo], str) or not t[campo].strip():
                raise DadosInvalidos(f"{onde}: falta a identificação `{campo}`")
        item = {c: t[c].strip() for c in CAMPOS_ID}
        onde = f"{onde} {nome(item)}"
        for antigo, novo in RENOMEADOS.items():
            if antigo in t:
                raise DadosInvalidos(f"{onde}: campo renomeado `{antigo}`; o nome passou a "
                                     f"`{novo}`")
        retirados = [c for c in RETIRADOS if c in t]
        if retirados:
            raise DadosInvalidos(f"{onde}: campo retirado {retirados}; as respostas passaram ao "
                                 f"campo único `termos_recomendados`, cada termo com o "
                                 f"instrumento entre parênteses")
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
            if campo == "termos_recomendados":
                valor = t[campo]
                if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
                    raise DadosInvalidos(f"{onde}: `termos_recomendados` não é lista de textos")
                valor = [x.strip() for x in valor if x.strip()]
            else:
                valor = _texto(t[campo], onde, campo)
            if campo == "recomendacao":
                valor = _dominio(valor, RECOMENDACOES, onde, campo, nome(item))
            elif campo == "parecer_ReT":
                valor = _dominio(valor, PARECERES, onde, campo, nome(item))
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
    Na tabela de termo consultado, os campos do pesquisador (`parecer_ReT` e
    `termo_adotado`) são sempre escritos, vazios quando não preenchidos, para que ele os
    encontre no arquivo; a do termo aguardando consulta fica só com a identificação."""
    partes = [CABECALHO.rstrip()]
    for t in tabelas:
        linhas = ["[[termos]]"]
        for campo in CAMPOS:
            if campo in CAMPOS_RET and consultado(t) and not (t.get(campo) or "").strip():
                linhas.append(f"{campo} = \"\"")
                continue
            valor = t.get(campo)
            if campo == "termos_recomendados":
                itens = [x for x in (valor or []) if str(x).strip()]
                if itens:
                    linhas.append("termos_recomendados = [" +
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
        nova = {c: lida[c] for c in CAMPOS_SCRIPT + CAMPOS_RET if lida.get(c)}
        saida.append({"faceta": fid, "idioma": idioma, "termo": termo, **nova})
    if not ligada:
        saida += [t for k, t in por_chave.items() if k not in usadas]
    return saida


def diferenca(d, tabelas):
    """(ausentes, excedentes): termos do quadro sem tabela no registro, e tabelas sem termo
    no quadro, cada um como (faceta, idioma, termo)."""
    quadro = {chave(*x): x for x in termos_do_quadro(d)}
    lidas = {chave_de(t): (t["faceta"], t["idioma"], t["termo"]) for t in tabelas or []}
    ausentes = [x for k, x in quadro.items() if k not in lidas]
    excedentes = [x for k, x in lidas.items() if k not in quadro]
    return ausentes, excedentes


def por_chave(tabelas):
    return {chave_de(t): t for t in tabelas or []}


_ORIGEM = re.compile(r"\(([^()]+)\)\s*$")


def sugerido(rotulo, sigla):
    """Item de `termos_recomendados`: o termo e o instrumento entre parênteses."""
    return f"{rotulo} ({sigla})"


def instrumento(tabela):
    """Sigla do instrumento do termo recomendado (o primeiro de `termos_recomendados`), ou ""
    sem recomendação."""
    if not tabela.get("recomendacao"):
        return ""
    itens = tabela.get("termos_recomendados") or []
    m = _ORIGEM.search(itens[0]) if itens else None
    return m.group(1).strip() if m else ""


def siglas(tabela):
    """Siglas dos instrumentos que devolveram algum item de `termos_recomendados`."""
    saida = set()
    for item in tabela.get("termos_recomendados") or []:
        m = _ORIGEM.search(item)
        if m:
            saida.add(m.group(1).strip())
    return saida


def sem_sugestoes(tabela):
    return (tabela.get("termos_recomendados") or []) == [SEM_SUGESTOES]


def rotulo(item):
    """O termo de um item de `termos_recomendados`, sem o instrumento entre parênteses."""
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


def adota(tabela, restrita=True):
    """Com parecer `ok`, recomendação (`descritor` ou `sinônimo`) e `termo_adotado` vazio, o
    termo adotado é o primeiro da lista, o termo recomendado, quando a forma dele difere da
    do termo pela normalização (decisões do pesquisador, 2026-11-30), escrito em caixa baixa
    (decisão do pesquisador, 2026-12-01). Sem recomendação, a
    lista é só de sugestões por similaridade, e o `ok` não escolhe nenhuma: a escolha, se
    houver, é do ReT em `termo_adotado`. Devolve o termo adotado agora, ou None.
    `restrita=False` desliga as duas restrições (para o autoteste provar que o caso
    falharia sem elas)."""
    itens = tabela.get("termos_recomendados") or []
    if (parecer(tabela) != PARECER_OK or not itens or sem_sugestoes(tabela)
            or (tabela.get("termo_adotado") or "").strip()):
        return None
    primeiro = rotulo(itens[0])
    if restrita and (not tabela.get("recomendacao")
                     or normaliza(primeiro) == normaliza(tabela.get("termo", ""))):
        return None
    from .padronizacao import caixa_baixa, singular                 # noqa: PLC0415
    if restrita and normaliza(singular(primeiro, tabela.get("idioma", ""), {}) or "") \
            == normaliza(tabela.get("termo", "")):
        return None         # só o plural do termo: o quadro fica na forma base
    primeiro = caixa_baixa(primeiro)        # o quadro registra o termo em caixa baixa
    tabela["termo_adotado"] = primeiro
    return primeiro
