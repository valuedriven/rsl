"""O registro dos termos do quadro: o arquivo de termos (`[protocolo] termos`).

Uma tabela `[[termos]]` por termo do quadro, identificada por `faceta`, `idioma` e `termo` (na
grafia do quadro). A chave lógica é `(faceta, idioma, termo normalizado)`: a mesma forma em
dois idiomas são duas tabelas. A tabela guarda:

- **a consulta**, escrita pelo script: `consultado_em` (marcador de congelamento),
  `origem_da_consulta` (`"automática"`; o pesquisador grava `"manual"` no termo interrompido
  por fonte externa e preenche os demais campos da consulta à mão), `termos_localizados` (cada
  termo com o instrumento entre parênteses; sem nada devolvido, `["sem sugestões"]`),
  `termo_recomendado` e `classificacao_recomendada` (`descritor`, `sinônimo`, `sugestão` ou `sem sugestões`,
  sempre gravado no termo consultado);
- **a decisão do pesquisador**: `recusa_padronizacao`, `termo_adotado`, `aceite_ReT`
  (booleano; vazio ou ausente é sem decisão), a contagem (`contagem`, `formas`, `origem`),
  `equivale` e `nota_escopo`; e as tabelas `[[palavras]]`.

Quem chama vê uma tabela por termo, a **visão** por chave, em que o termo vem em
`termo_informado`. O que o script deriva e não grava (o aceite do termo consultado sem
sugestão, quando o pesquisador não decidiu) vem só na visão, nunca no arquivo.

A tabela só com a identificação é termo aguardando consulta. O arquivo é sincronizado com o
quadro por construção (`sincroniza`): o que se grava tem exatamente uma tabela por termo do
quadro, e só o texto das tabelas acrescentadas, retiradas ou com a consulta mudada se
altera, preservando o resto byte a byte. A conferência do que está em disco é `diferenca`.

A leitura reprova com PROTOCOLO_ILEGIVEL (`dominio.termos.le_termos_texto`).

Este módulo não decide nem consulta: lê, sincroniza e escreve.
"""

import json
import pathlib
import re
from typing import NamedTuple

from ..arquivos import TOMLDecodeError, le_toml
from ..markdown import normaliza_termo

CAMPOS_ID = ("faceta", "idioma", "termo_informado")
# `origem_da_consulta` logo depois de `consultado_em`: sem a consulta, a origem é órfã e a
# leitura reprova. `termo_recomendado` antes de `classificacao_recomendada`: o termo recomendado é o
# primeiro item da lista e a recomendação é a linha esperada dele.
CAMPOS_SCRIPT = ("consultado_em", "origem_da_consulta", "termos_localizados",
                 "termo_recomendado", "classificacao_recomendada")
CAMPOS_RET = ("recusa_padronizacao", "termo_adotado", "aceite_ReT")
# Campos do arquivo de termos além da decisão: a contagem, as notas do pesquisador e a escolha
# por base (`reducao`, `subconjuntos`: tabelas de base para motivo ou lista de ids).
CAMPOS_TERMOS = ("contagem", "formas", "origem", "equivale", "nota_escopo", "reducao",
                 "subconjuntos")
CAMPOS = CAMPOS_ID + CAMPOS_SCRIPT + CAMPOS_RET


class Textos(NamedTuple):
    """O texto do arquivo de termos; None é arquivo ausente."""
    termos: object


class Caminhos(NamedTuple):
    """O caminho do arquivo de termos."""
    termos: pathlib.Path


SEM_SUGESTOES = "sem sugestões"

REC_DESCRITOR, REC_SINONIMO = "descritor", "sinônimo"
REC_SUGESTAO, REC_SEM_SUGESTOES = "sugestão", "sem sugestões"
# As que recomendam linha; `sugestão` e `sem sugestões` não impõem linha.
RECOMENDACOES = (REC_DESCRITOR, REC_SINONIMO)

ORIGEM_AUTOMATICA, ORIGEM_MANUAL = "automática", "manual"
ORIGENS = (ORIGEM_AUTOMATICA, ORIGEM_MANUAL)

CABECALHO_TERMOS = (
    "# Arquivo de termos: uma tabela [[termos]] por termo do quadro, com a consulta, escrita\n"
    "# pelo script (`consultado_em`, `origem_da_consulta`, `termos_localizados`,\n"
    "# `termo_recomendado`, `classificacao_recomendada`), a decisão do pesquisador (`recusa_padronizacao`,\n"
    "# `termo_adotado`, `aceite_ReT`, `equivale`, `nota_escopo`) e a contagem (`contagem`,\n"
    "# `formas`, `origem`), e tabelas [[palavras]] com a contagem da palavra principal de uma\n"
    "# locução. `termos validar --gravar` acrescenta a tabela do termo novo, retira a do termo\n"
    "# que saiu do quadro e altera só as linhas da consulta; o resto não se reescreve.\n")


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
    """A origem da consulta: `"automática"`, `"manual"`, ou "" no termo ainda não consultado."""
    return (tabela.get("origem_da_consulta") or "").strip().casefold()


def aceite(tabela):
    """O aceite do ReT: True, False, ou None quando ainda não há decisão."""
    valor = tabela.get("aceite_ReT")
    return valor if isinstance(valor, bool) else None


def decidido(tabela):
    """O ReT deu aceite (True) ou recusou (False); vazio ou ausente é sem decisão."""
    return aceite(tabela) is not None


def aguarda_aceite(tabela):
    """O termo consultado, sem decisão do ReT e com termo devolvido pela consulta: o que traz
    `aceite_ReT = ""` no arquivo de termos, à vista do pesquisador. O termo sem sugestões
    tem o aceite derivado (true) e não o recebe; o não consultado o recebe ao ser
    consultado."""
    return consultado(tabela) and not decidido(tabela) and not sem_sugestoes(tabela)


# --------------------------------------------------------------------------- leitura
def _classificacao_da_lista(item):
    """O valor que `termos_localizados` determina quando a classificação não recomenda linha:
    `sugestão` com itens, `sem sugestões` sem item."""
    return REC_SEM_SUGESTOES if sem_sugestoes(item) else REC_SUGESTAO


def _deriva_classificacao(item):
    """No termo consultado sem `classificacao_recomendada`, deriva-a de `termos_localizados`
    (a coerência do valor gravado é conferida em `dominio.termos`)."""
    if "classificacao_recomendada" not in item:
        item["classificacao_recomendada"] = _classificacao_da_lista(item)


def _nome(caminhos):
    """O arquivo de termos como texto, para as mensagens."""
    if isinstance(caminhos, Caminhos):
        from ..config import relativo                               # noqa: PLC0415
        return relativo(caminhos.termos)
    return str(caminhos)


def _valor_da_consulta(campo, valor):
    """O valor de um campo da consulta na visão: lista sem item vazio, texto sem espaço nas
    pontas, e o vazio como ausente (None)."""
    if campo == "termos_localizados":
        itens = [x.strip() for x in valor if x.strip()]
        return itens or None
    valor = valor.strip()
    return valor or None


def le(textos, caminhos):
    """A visão do arquivo de termos: uma tabela por termo, na ordem do arquivo, com o termo em
    `termo_informado`. `textos` é `Textos` (None: arquivo ausente). `aceite_ReT` do termo
    consultado sem sugestão e sem decisão vem como true, derivado, e não se grava.
    ProtocoloInvalido se o arquivo é ilegível ou fora do esquema."""
    if textos is None:
        return []
    from ..dominio.termos import le_termos_texto                            # noqa: PLC0415
    termos, _ = le_termos_texto(textos.termos, f"arquivo de termos ({_nome(caminhos)})")
    saida = []
    for t in termos:
        item = {"faceta": t["faceta"], "idioma": t["idioma"], "termo_informado": t["termo"]}
        for campo in CAMPOS_SCRIPT:
            if campo in t:
                valor = _valor_da_consulta(campo, t[campo])
                if valor is not None:
                    item[campo] = valor
        for campo in CAMPOS_RET + CAMPOS_TERMOS:
            if campo in t and t[campo] not in ("", None):
                item[campo] = t[campo]
        if consultado(item) and sem_sugestoes(item) and not decidido(item):
            item["aceite_ReT"] = True
        if consultado(item):
            _deriva_classificacao(item)
        saida.append(item)
    return saida


# --------------------------------------------------------------------------- escrita
def _string(valor):
    """String básica TOML: os escapes do JSON são válidos em TOML."""
    return json.dumps(str(valor), ensure_ascii=False)


_CABECA = re.compile(r"\s*\[\[(termos|palavras)\]\]\s*(#.*)?$")


def _blocos_do_texto(texto):
    """(preâmbulo, [(tipo, texto do bloco)]) do arquivo de termos: cada bloco vai do cabeçalho
    `[[termos]]` ou `[[palavras]]` (com os comentários colados acima) até o seguinte."""
    linhas = (texto or "").splitlines(keepends=True)
    cabecas = [i for i, l in enumerate(linhas) if _CABECA.match(l)]
    inicios = []
    for n, i in enumerate(cabecas):
        piso = cabecas[n - 1] + 1 if n else 0
        while i > piso and linhas[i - 1].lstrip().startswith("#"):
            i -= 1
        inicios.append(i)
    if not inicios:
        return "".join(linhas), []
    blocos = []
    for n, i in enumerate(inicios):
        fim = inicios[n + 1] if n + 1 < len(inicios) else len(linhas)
        tipo = _CABECA.match(linhas[cabecas[n]]).group(1)
        blocos.append((tipo, "".join(linhas[i:fim])))
    return "".join(linhas[:inicios[0]]), blocos


def _chave_do_bloco(texto):
    try:
        t = le_toml(texto)["termos"][0]
        return chave(t["faceta"], t["idioma"], t["termo"]), t
    except (TOMLDecodeError, KeyError, IndexError, TypeError):
        return None, None


def _linha(campo, valor):
    """A linha TOML de um campo, na forma canônica de uma linha."""
    if isinstance(valor, bool):
        return f"{campo} = " + ("true" if valor else "false")
    if isinstance(valor, list):
        return f"{campo} = [" + ", ".join(_string(x) for x in valor) + "]"
    if isinstance(valor, dict):
        return f"{campo} = " + _tabela_em_linha(valor)
    return f"{campo} = {_string(valor)}"


def _tabela_em_linha(valor):
    """A tabela de uma linha TOML (`{ chave = "motivo", outra = ["item"] }`)."""
    itens = [f"{k} = " + ("[" + ", ".join(_string(x) for x in v) + "]" if isinstance(v, list)
                          else _string(v)) for k, v in valor.items()]
    return "{ " + ", ".join(itens) + " }"


def linhas_da_consulta(tabela):
    """As linhas dos campos da consulta da tabela, na ordem do requisito, sem campo vazio."""
    linhas = []
    for campo in CAMPOS_SCRIPT:
        valor = tabela.get(campo)
        if campo == "termos_localizados":
            valor = [x for x in (valor or []) if str(x).strip()]
        elif isinstance(valor, str):
            valor = valor.strip()
        if valor:
            linhas.append(_linha(campo, valor))
    return linhas


def bloco_novo(tabela):
    """O texto da tabela de um termo novo no arquivo de termos: a identificação, os campos da
    consulta e, quando a tabela traz (termo transferido pela padronização), os de decisão e de
    contagem. No termo consultado, `termo_adotado` se escreve mesmo vazio; o aceite do termo
    sem sugestão é derivado na leitura e não se escreve; o do termo que aguarda aceite
    (`aguarda_aceite`) se escreve vazio."""
    linhas = ["[[termos]]", f"faceta = {_string(tabela['faceta'])}",
              f"idioma = {_string(tabela['idioma'])}",
              f"termo = {_string(tabela['termo_informado'])}"]
    linhas += linhas_da_consulta(tabela)
    for campo in CAMPOS_RET + CAMPOS_TERMOS:
        valor = tabela.get(campo)
        if campo == "aceite_ReT" and aguarda_aceite(tabela):
            linhas.append(f"{campo} = \"\"")
            continue
        if campo == "termo_adotado" and consultado(tabela) and not (valor or "").strip():
            linhas.append(f"{campo} = \"\"")
            continue
        if valor in (None, "", [], {}):
            continue
        if campo == "aceite_ReT" and (not isinstance(valor, bool)
                                      or (valor and sem_sugestoes(tabela))):
            continue
        linhas.append(_linha(campo, valor))
    return "\n".join(linhas) + "\n"


_LINHA_TERMO = re.compile(r"^\s*termo\s*=.*$", re.M)
_CHAVE_LINHA = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=")


def _saldo(linha):
    """Colchetes abertos menos fechados de uma linha TOML, fora de string e de comentário."""
    saldo, dentro, i = 0, False, 0
    while i < len(linha):
        c = linha[i]
        if dentro:
            if c == "\\":
                i += 1
            elif c == '"':
                dentro = False
        elif c == '"':
            dentro = True
        elif c == "#":
            break
        elif c == "[":
            saldo += 1
        elif c == "]":
            saldo -= 1
        i += 1
    return saldo


def _campos_do_bloco(linhas):
    """{campo: (início, fim)} (índices de linha, fim exclusivo) de cada chave de primeiro
    nível do bloco, com as continuações de lista em várias linhas (pelo equilíbrio de
    colchetes)."""
    campos, i = {}, 0
    while i < len(linhas):
        m = _CHAVE_LINHA.match(linhas[i])
        if not m:
            i += 1
            continue
        fim, saldo = i + 1, _saldo(linhas[i].split("=", 1)[1])
        while saldo > 0 and fim < len(linhas):
            saldo += _saldo(linhas[fim])
            fim += 1
        campos.setdefault(m.group(1), (i, fim))
        i = fim
    return campos


def _com_linhas(linhas):
    return [l if l.endswith("\n") else l + "\n" for l in linhas]


def _consulta_igual(t, tabela):
    """A consulta gravada no bloco (`t`, lido) tem os mesmos valores da da tabela."""
    for campo in CAMPOS_SCRIPT:
        atual = _valor_da_consulta(campo, t[campo]) if campo in t else None
        desejado = tabela.get(campo)
        if campo == "termos_localizados":
            desejado = [x.strip() for x in (desejado or []) if str(x).strip()] or None
        elif isinstance(desejado, str):
            desejado = desejado.strip() or None
        if atual != (desejado or None):
            return False
    return True


def _com_consulta(bloco, t, tabela):
    """O bloco `[[termos]]` com os campos da consulta da `tabela` (editor por bloco, design
    D1): se os valores já são os do bloco, as linhas ficam onde estão; senão, as linhas dos
    campos da consulta (com as continuações de lista) saem e voltam na forma canônica de uma
    linha, na ordem do requisito, logo depois da linha `termo`. Depois delas, quando
    ausentes, `termo_adotado = ""` (termo consultado) e `aceite_ReT = ""` (`aguarda_aceite`).
    O resto do bloco fica byte a byte; bloco sem mudança devolve-se igual."""
    linhas = bloco.splitlines(keepends=True)
    campos = _campos_do_bloco(linhas)
    if "termo" not in campos:
        return bloco
    if _consulta_igual(t, tabela):
        fins = [campos[c][1] for c in CAMPOS_SCRIPT if c in campos]
        ponto = max(fins) if fins else campos["termo"][1]
    else:
        for inicio, fim in sorted((campos[c] for c in CAMPOS_SCRIPT if c in campos),
                                  reverse=True):
            del linhas[inicio:fim]
        campos = _campos_do_bloco(linhas)
        ponto = campos["termo"][1]
        linhas[:ponto] = _com_linhas(linhas[:ponto])
        linhas[ponto:ponto] = [l + "\n" for l in linhas_da_consulta(tabela)]
        ponto += len(linhas_da_consulta(tabela))
    extras = []
    if consultado(tabela) and "termo_adotado" not in t:
        extras.append('termo_adotado = ""\n')
    if aguarda_aceite(tabela) and "aceite_ReT" not in t:
        extras.append('aceite_ReT = ""\n')
    if extras:
        linhas[:ponto] = _com_linhas(linhas[:ponto])
        linhas[ponto:ponto] = extras
    return "".join(linhas)


def sincroniza_texto_termos(texto, tabelas):
    """(novo texto, acrescentadas, retiradas) do arquivo de termos sincronizado com o quadro
    (`tabelas`, já sincronizadas): acrescenta a tabela do termo novo, só com a identificação,
    depois da última `[[termos]]`; retira a do termo que saiu do quadro; na tabela mantida do
    termo, a consulta da tabela do quadro (`_com_consulta`, editor por bloco); preserva byte
    a byte o resto, os comentários e `[[palavras]]`. `acrescentadas`: (faceta, idioma, termo);
    `retiradas`: a tabela lida do termo retirado."""
    quadro = {chave_de(t): t for t in tabelas}
    preambulo, blocos = _blocos_do_texto(texto)
    if not blocos and not (texto or "").strip():
        preambulo = CABECALHO_TERMOS
    mantidos, retiradas, presentes, preenchidas = [], [], set(), 0
    for tipo, bloco in blocos:
        if tipo == "termos":
            k, t = _chave_do_bloco(bloco)
            if k is not None and k not in quadro:
                retiradas.append(t)
                continue
            if k is not None:
                presentes.add(k)
                novo = _com_consulta(bloco, t, quadro[k])
                if novo != bloco:
                    bloco = novo
                    preenchidas += 1
        mantidos.append((tipo, bloco))
    novas = [t for k, t in quadro.items() if k not in presentes]
    acrescentadas = [(t["faceta"], t["idioma"], t["termo_informado"]) for t in novas]
    novos = [("termos", bloco_novo(t)) for t in novas]
    ultimo = max((i for i, (tp, _) in enumerate(mantidos) if tp == "termos"), default=None)
    if ultimo is None:
        pos = next((i for i, (tp, _) in enumerate(mantidos) if tp == "palavras"),
                   len(mantidos))
    else:
        pos = ultimo + 1
    mantidos[pos:pos] = novos
    saida = preambulo
    for i, (_, bloco) in enumerate(mantidos):
        if saida and not saida.endswith("\n"):
            saida += "\n"
        if saida and not saida.endswith("\n\n") and (
                i > 0 or preambulo.strip()) and not bloco.lstrip().startswith("#"):
            saida += "\n"
        elif saida and not saida.endswith("\n\n"):
            saida += "\n"
        saida += bloco
    if saida and not saida.endswith("\n"):
        saida += "\n"
    if not acrescentadas and not retiradas and not preenchidas:
        return texto if texto is not None else saida, [], []
    return saida, acrescentadas, retiradas


def escreve(tabelas, atuais=None):
    """O texto do arquivo de termos para as `tabelas` sincronizadas (`Textos`): parte do texto
    atual (`atuais`, `Textos` ou None) e só muda onde o quadro ou a consulta mudou."""
    atual = None if atuais is None else atuais.termos
    return Textos(sincroniza_texto_termos(atual, tabelas)[0])


def grava(ctx, tabelas):
    """Grava o arquivo de termos pelo `Contexto` (design D4): parte do texto que a execução
    leu (`ctx.texto_validacao`), e `ctx.grava_varios` o confere contra o lido antes de gravar
    e grava só se mudou — o arquivo que mudou depois da leitura recusa a gravação
    (`FonteMudou`). Devolve `(acrescentadas, retiradas)`."""
    antigo, texto, acrescentadas, retiradas = _texto_novo(ctx, tabelas)
    if texto != antigo:
        ctx.grava_varios({"termos": texto})
    return acrescentadas, retiradas


def _texto_novo(ctx, tabelas):
    atuais = ctx.texto_validacao
    antigo = None if atuais is None else atuais.termos
    return (antigo, *sincroniza_texto_termos(antigo, tabelas))


def ctx_com_termos_gravados(ctx, tabelas):
    """O contexto com o texto do arquivo de termos que `grava` grava para `tabelas`: as
    contagens e exceções que a adoção transferiu ao termo novo já valem para quem lê
    `le_excecoes(ctx)` depois (a regravação da STR na mesma execução)."""
    _antigo, texto, _a, _r = _texto_novo(ctx, tabelas)
    return ctx.com_termos(texto or "")


# -------------------------------------------------------------------- sincronização
def termos_do_quadro(d):
    """(faceta, idioma, termo) de cada termo do quadro, na ordem do protocolo, e depois os
    termos excluídos, na ordem dos idiomas e das listas."""
    from ..dominio.termos import FACETA_EXCLUIDOS                   # noqa: PLC0415
    for f in d["tabelas"]:
        for idioma in d["idiomas"]:
            for termo in f["termos"][idioma]:
                yield f["id"], idioma, termo
    for idioma in d["idiomas"]:
        for termo in (d.get("excluidos") or {}).get(idioma, []):
            yield FACETA_EXCLUIDOS, idioma, termo


def sincroniza(d, tabelas, ligada=True, excecoes=None, recalcula=True):
    """O registro em memória gerado das chaves do quadro: para cada termo, a tabela lida com
    a mesma chave (com a grafia do quadro), ou uma tabela nova, só com a identificação.
    Tabela sem termo no quadro não é copiada. `excecoes`: as exceções de flexão, para o
    `termo_recomendado` na forma base. `recalcula=False` conserva a tabela lida como está
    (sem recalcular o termo recomendado nem preencher aceite), para a padronização, que não
    adota termo nem grava aceite. `ligada=False` desliga a regra, copiando também as tabelas
    excedentes (para o autoteste provar que o caso falharia sem ela)."""
    from ..dominio.termos import FACETA_EXCLUIDOS, CAMPOS_EXCLUIDOS    # noqa: PLC0415
    por_chave = {chave_de(t): t for t in tabelas or []}
    saida, usadas = [], set()
    for fid, idioma, termo in termos_do_quadro(d):
        k = chave(fid, idioma, termo)
        if k in usadas:
            continue
        usadas.add(k)
        lida = por_chave.get(k, {})
        if fid == FACETA_EXCLUIDOS:
            nova = {c: lida[c] for c in lida
                    if c in CAMPOS_EXCLUIDOS and c not in ("faceta", "idioma", "termo")}
            saida.append({"faceta": fid, "idioma": idioma, "termo_informado": termo, **nova})
            continue
        nova = {c: lida[c] for c in lida if c not in CAMPOS_ID}
        tabela = {"faceta": fid, "idioma": idioma, "termo_informado": termo, **nova}
        saida.append(atualiza(tabela, excecoes) if recalcula else tabela)
    if not ligada:
        saida += [t for k, t in por_chave.items() if k not in usadas]
    return saida


def diferenca(d, tabelas):
    """(ausentes, excedentes): termos do quadro sem tabela no arquivo de termos, e tabelas sem
    termo no quadro, cada um como (faceta, idioma, termo)."""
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
    if tabela.get("classificacao_recomendada") not in RECOMENDACOES:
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
    """O `termo_recomendado` calculado de `termos_localizados`: com recomendação de linha, o primeiro
    item, que é o termo recomendado; sem recomendação, o mais próximo de `termo_informado`
    pela semelhança de grafia; sem sugestões, o próprio `termo_informado`. Devolve o rótulo,
    sem o instrumento, na forma base e em caixa baixa (o número do rótulo fica quando é
    indecidível)."""
    itens = tabela.get("termos_localizados") or []
    if not itens or sem_sugestoes(tabela):
        return (tabela.get("termo_informado") or "").strip()
    if tabela.get("classificacao_recomendada") in RECOMENDACOES:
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
