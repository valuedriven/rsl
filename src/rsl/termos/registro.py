"""O registro da validação terminológica: um TOML, uma tabela `[[termos]]` por termo do quadro.

O registro (`[dados] validacao`) tem uma tabela por termo do quadro terminológico,
identificada por `faceta`, `idioma` e `termo_informado` (na grafia do quadro). A chave lógica
é `(faceta, idioma, termo normalizado)`: a mesma forma em dois idiomas são duas tabelas.

Campos e quem os escreve:

- do script: `consultado_em` (marcador de congelamento), `origem_da_consulta`
  (`"automática"`; o pesquisador grava `"manual"` no termo interrompido por fonte externa e
  preenche os demais campos do script à mão), `termos_localizados` (lista de
  termos, cada um com o instrumento que o devolveu entre parênteses,
  `"Teaching methods (unesco)"`; com recomendação, o primeiro é o recomendado; sem nada
  devolvido, `["sem sugestões"]`), `termo_recomendado` (o rótulo, sem o instrumento, na
  forma base e em caixa baixa, calculado de `termos_localizados`) e `recomendacao`
  (`descritor`, `sinônimo` ou vazio);
- do pesquisador: `recusa_padronizacao` (o motivo, quando o ReT recusa a padronização do
  termo), `termo_adotado` (a forma aceita, quando diferente) e `aceite_ReT` (booleano ou
  vazio; vazio ou ausente é sem decisão), este por último.

A tabela só com a identificação é termo aguardando consulta. O registro é sincronizado com o
quadro por construção (`sincroniza`): o registro em memória é sempre gerado das chaves do
quadro, e o que se grava é esse conjunto, sem termo a mais nem a menos. A conferência do
arquivo em disco é `diferenca`.

A leitura aceita o layout anterior e converte em memória `termo` → `termo_informado`,
`termos_recomendados` → `termos_localizados` e `parecer_ReT = ok/não` → `aceite_ReT =
true/false`, com valor vazio ausente; o primeiro `--gravar` regrava no layout novo. Campo
desconhecido, identificação ausente, chave repetida, valor fora do domínio, nome antigo e
nome novo na mesma tabela, `aceite_ReT` que não seja booleano nem vazio, `recusa_padronizacao`
que não seja texto, `termo_recomendado` no layout anterior e o formato anterior
(`[[decisoes]]`) reprovam a leitura com DADOS, nomeando a tabela. A regravação normaliza_termo o
arquivo e descarta comentários escritos à mão.

Este módulo não decide nem consulta: valida a forma, lê, sincroniza e escreve.
"""

import datetime
import json
import os
import pathlib
import re
import tomllib

from ..erros import DadosInvalidos
from ..markdown import normaliza_termo
from ..memo import le_toml

CAMPOS_ID = ("faceta", "idioma", "termo_informado")
# `origem_da_consulta` logo depois de `consultado_em`: sem a consulta, a origem é órfã e a
# leitura reprova. `termo_recomendado` antes de `recomendacao`: o termo recomendado é o
# primeiro item da lista e a recomendação é a linha esperada dele.
CAMPOS_SCRIPT = ("consultado_em", "origem_da_consulta", "termos_localizados",
                 "termo_recomendado", "recomendacao")
CAMPOS_RET = ("recusa_padronizacao", "termo_adotado", "aceite_ReT")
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

ORIGEM_AUTOMATICA, ORIGEM_MANUAL = "automática", "manual"
ORIGENS = (ORIGEM_AUTOMATICA, ORIGEM_MANUAL)

CABECALHO = (
    "# Registro da validação terminológica: uma tabela [[termos]] por termo do quadro.\n"
    "# O pesquisador edita `recusa_padronizacao` (o motivo da recusa da padronização), "
    "`termo_adotado`\n"
    "# e `aceite_ReT` (true, false ou \"\"; vazio ou ausente é sem decisão). Os demais campos\n"
    "# são do script (`python3 -m rsl termos buscar --gravar`), que grava\n"
    "# `origem_da_consulta = \"automática\"`. No termo interrompido por fonte externa, o\n"
    "# pesquisador preenche os campos do script à mão e grava\n"
    "# `origem_da_consulta = \"manual\"`. Para reconsultar um termo, apagar consultado_em,\n"
    "# origem_da_consulta, termos_localizados, termo_recomendado e recomendacao. Termo\n"
    "# consultado sem sugestão recebe `aceite_ReT = true` do script.\n"
    "# A regravação normaliza_termo o arquivo e descarta comentários escritos à mão.\n")


def chave(faceta, idioma, termo):
    """Chave lógica de uma tabela: faceta, idioma e termo normalizado."""
    return (str(faceta), idioma, normaliza_termo(termo))


def chave_de(tabela):
    return chave(tabela["faceta"], tabela["idioma"], tabela["termo_informado"])


def nome(tabela):
    """O termo, a faceta e o idioma, para mensagens."""
    return (f"{tabela.get('termo_informado')!r} ({tabela.get('faceta')}, "
            f"{tabela.get('idioma')})")


def consultado(tabela):
    """O termo tem consulta registrada (congelado)."""
    return bool((tabela.get("consultado_em") or "").strip())


def origem(tabela):
    """A origem da consulta: `"automática"` (também quando o campo falta no registro
    anterior), `"manual"`, ou "" no termo ainda não consultado."""
    return (tabela.get("origem_da_consulta") or "").strip().casefold()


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
        dado = le_toml(texto)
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
                valor = t[campo]
                if isinstance(valor, bool):
                    item[campo] = valor
                elif isinstance(valor, str) and valor.strip() == "":
                    pass                    # vazio é sem decisão
                else:
                    raise DadosInvalidos(f"{onde}: `aceite_ReT` {valor!r} fora do domínio; "
                                         f"admitidos: true, false, \"\" ou ausente")
                continue
            if campo == "termos_localizados":
                valor = t[campo]
                if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
                    raise DadosInvalidos(f"{onde}: `termos_localizados` não é lista de textos")
                item[campo] = [x.strip() for x in valor if x.strip()]
                continue
            if campo == "origem_da_consulta":
                # A presença é conferida fora do laço: a ordem dos campos no arquivo não
                # decide se a origem é órfã.
                valor = _dominio(_texto(t[campo], onde, campo), ORIGENS, onde, campo, nome(item))
                item[campo] = valor
                continue
            valor = _texto(t[campo], onde, campo)
            if campo == "recomendacao":
                valor = _dominio(valor, RECOMENDACOES, onde, campo, nome(item))
            if valor:
                item[campo] = valor
        if "origem_da_consulta" in item and not consultado(item):
            raise DadosInvalidos(
                f"{onde}: `origem_da_consulta` sem `consultado_em`; a origem só existe em "
                f"termo consultado — para reconsultar, apague também a origem")
        if consultado(item) and not item.get("origem_da_consulta"):
            # Layout anterior, ou origem vazia: consulta registrada é automática.
            item["origem_da_consulta"] = ORIGEM_AUTOMATICA
        saida.append(item)
    return saida


# --------------------------------------------------------------------------- escrita
def _string(valor):
    """String básica TOML: os escapes do JSON são válidos em TOML."""
    return json.dumps(str(valor), ensure_ascii=False)


def escreve(tabelas):
    """Texto TOML determinístico: as tabelas na ordem recebida, sem campo vazio do script.
    Na tabela de termo consultado, `termo_adotado` e `aceite_ReT` são sempre escritos, vazios
    quando não preenchidos, para que o pesquisador os encontre no arquivo; `aceite_ReT` vazio
    é sem decisão. A do termo aguardando consulta fica com a identificação e, se houver, a
    `recusa_padronizacao` e o aceite já dado (true ou false)."""
    partes = [CABECALHO.rstrip()]
    for t in tabelas:
        linhas = ["[[termos]]"]
        for campo in CAMPOS:
            if campo == "aceite_ReT":
                valor = t.get(campo)
                if isinstance(valor, bool) or consultado(t):
                    linhas.append(f"{campo} = " + ("true" if valor is True else
                                                   "false" if valor is False else '""'))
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


def sincroniza(d, tabelas, ligada=True, excecoes=None, recalcula=True):
    """O registro em memória gerado das chaves do quadro: para cada termo, a tabela lida com
    a mesma chave (com a grafia do quadro), ou uma tabela nova, só com a identificação.
    Tabela sem termo no quadro não é copiada. `excecoes`: as exceções de flexão, para o
    `termo_recomendado` na forma base. `recalcula=False` conserva a tabela lida como está
    (sem recalcular o termo recomendado nem preencher aceite), para a padronização, que não
    adota termo nem grava aceite. `ligada=False` desliga a regra, copiando também as tabelas
    excedentes (para o autoteste provar que o caso falharia sem ela)."""
    por_chave = {chave_de(t): t for t in tabelas or []}
    saida, usadas = [], set()
    for fid, idioma, termo in termos_do_quadro(d):
        k = chave(fid, idioma, termo)
        if k in usadas:
            continue
        usadas.add(k)
        lida = por_chave.get(k, {})
        nova = {c: lida[c] for c in CAMPOS_SCRIPT + CAMPOS_RET if c in lida}
        tabela = {"faceta": fid, "idioma": idioma, "termo_informado": termo, **nova}
        saida.append(atualiza(tabela, excecoes) if recalcula else tabela)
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
    return normaliza_termo(texto).replace("-", " ")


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


def _forma_base(rotulo, tabela, excecoes):
    """O rótulo na forma base (quando as regras e exceções de flexão a decidem) e em caixa
    baixa, preservando sigla e palavra com maiúscula interna. O número do rótulo fica quando
    é indecidível."""
    from .padronizacao import caixa_baixa, singular                 # noqa: PLC0415
    base = singular(rotulo, tabela.get("idioma", ""), excecoes or {}) or rotulo
    return caixa_baixa(base)


def recomendado(tabela, excecoes=None):
    """O `termo_recomendado` calculado de `termos_localizados`: com `recomendacao`, o primeiro
    item, que é o termo recomendado; sem recomendação, o mais próximo de `termo_informado`
    pela semelhança de grafia; sem sugestões, o próprio `termo_informado`. Devolve o rótulo,
    sem o instrumento, na forma base e em caixa baixa (o número do rótulo fica quando é
    indecidível)."""
    itens = tabela.get("termos_localizados") or []
    if not itens or sem_sugestoes(tabela):
        return (tabela.get("termo_informado") or "").strip()
    if tabela.get("recomendacao"):
        escolhido = rotulo(itens[0])
    else:
        escolhido = rotulo(ordena(tabela.get("termo_informado") or "", itens)[0])
    return _forma_base(escolhido, tabela, excecoes)


def atualiza(tabela, excecoes=None):
    """Recalcula `termo_recomendado` e preenche `aceite_ReT = true` quando a lista é
    `["sem sugestões"]` e o aceite está sem decisão (decisão do pesquisador, 2026-12-04).
    Aceite já dado, true ou false, não é sobrescrito."""
    if tabela.get("termos_localizados"):
        tabela["termo_recomendado"] = recomendado(tabela, excecoes)
    if sem_sugestoes(tabela) and not decidido(tabela):
        tabela["aceite_ReT"] = True
    return tabela


def adota(tabela, restrita=True, excecoes=None):
    """Com `aceite_ReT = true` e `termo_adotado` vazio, o termo adotado é o
    `termo_recomendado`, quando a forma dele difere da do `termo_informado` pela normaliza_termoção,
    haja ou não recomendação, escrito na forma base e em caixa baixa. Sem aceite (false ou
    ausente), nada é adotado. Devolve o termo adotado agora, ou None. `restrita=False` desliga
    as restrições de aceite, de forma igual e de plural (para o autoteste provar que o caso
    falharia sem elas).
    """
    if (tabela.get("termo_adotado") or "").strip():
        return None
    if restrita and aceite(tabela) is not True:
        return None
    rec = (tabela.get("termo_recomendado") or "").strip() \
        or recomendado(tabela, excecoes)
    if not rec:
        return None
    termo = tabela.get("termo_informado", "")
    if restrita and normaliza_termo(rec) == normaliza_termo(termo):
        return None
    from .padronizacao import caixa_baixa, singular                 # noqa: PLC0415
    if restrita and normaliza_termo(singular(rec, tabela.get("idioma", ""), excecoes or {}) or "") \
            == normaliza_termo(termo):
        return None         # só o plural do termo: o quadro fica na forma base
    rec = caixa_baixa(rec)          # o quadro registra o termo em caixa baixa
    tabela["termo_adotado"] = rec
    return rec
