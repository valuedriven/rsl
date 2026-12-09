"""Os registros dos termos do quadro: o registro de consultas e o arquivo de termos.

Há dois arquivos, cada um com uma tabela `[[termos]]` por termo do quadro, identificada por
`faceta`, `idioma` e o termo (na grafia do quadro). A chave lógica é `(faceta, idioma, termo
normalizado)`: a mesma forma em dois idiomas são duas tabelas.

- **Registro de consultas** (`[execucao] consultas`), do script: `consultado_em` (marcador de
  congelamento), `origem_da_consulta` (`"automática"`; o pesquisador grava `"manual"` no termo
  interrompido por fonte externa e preenche os demais campos do script à mão),
  `termos_localizados` (cada termo com o instrumento entre parênteses; sem nada devolvido,
  `["sem sugestões"]`), `termo_recomendado` e `recomendacao` (`descritor`, `sinônimo` ou
  vazio). Termo `termo_informado`.
- **Arquivo de termos** (`[protocolo] termos`), do pesquisador: `recusa_padronizacao`,
  `termo_adotado`, `aceite_ReT` (booleano; ausente é sem decisão), a contagem (`contagem`,
  `formas`, `origem`), `equivale` e `nota_escopo`, mais as tabelas `[[palavras]]`. Termo `termo`.

Quem chama vê uma só tabela por termo, a **visão combinada** por chave: a do registro de
consultas, com os campos do arquivo de termos. O que o script deriva e não grava (o aceite do
termo consultado sem sugestão, quando o pesquisador não decidiu) vem só na visão, nunca no
arquivo de termos: o script não reescreve o que o pesquisador edita.

A tabela só com a identificação é termo aguardando consulta. Os dois arquivos são
sincronizados com o quadro por construção (`sincroniza`): o que se grava tem exatamente uma
tabela por termo do quadro. O registro de consultas se regrava inteiro; o arquivo de termos
só tem o texto das tabelas acrescentadas ou retiradas alterado, preservando o resto byte a
byte. A conferência do que está em disco é `diferenca`.

Campo de decisão no registro de consultas, campo desconhecido ou retirado, nome do layout
anterior, identificação ausente, chave repetida, valor fora do domínio e o formato anterior
(`[[decisoes]]`) reprovam a leitura do registro de consultas com DADOS, nomeando a tabela; o
layout anterior se converte por `termos migrar`. O arquivo de termos reprova com
PROTOCOLO_ILEGIVEL (`flexao.le_termos_texto`).

Este módulo não decide nem consulta: valida a forma, lê, sincroniza e escreve.
"""

import datetime
import json
import os
import pathlib
import re
import tomllib
from typing import NamedTuple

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
# Campos do arquivo de termos além da decisão: a contagem e as notas do pesquisador.
CAMPOS_TERMOS = ("contagem", "formas", "origem", "equivale", "nota_escopo")
CAMPOS = CAMPOS_ID + CAMPOS_SCRIPT + CAMPOS_RET


class Textos(NamedTuple):
    """Os textos dos dois arquivos; None é arquivo ausente."""
    consultas: object
    termos: object


class Caminhos(NamedTuple):
    """Os caminhos do registro de consultas e do arquivo de termos."""
    consultas: pathlib.Path
    termos: pathlib.Path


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
    "# Registro de consultas terminológicas: uma tabela [[termos]] por termo do quadro, só com\n"
    "# campos do script (`python3 -m rsl termos buscar --gravar`), que grava\n"
    "# `origem_da_consulta = \"automática\"`. No termo interrompido por fonte externa, o\n"
    "# pesquisador preenche os campos do script à mão e grava\n"
    "# `origem_da_consulta = \"manual\"`. Para reconsultar um termo, apagar consultado_em,\n"
    "# origem_da_consulta, termos_localizados, termo_recomendado e recomendacao. A decisão do\n"
    "# pesquisador (aceite do ReT, termo adotado, recusa da padronização, contagem) fica no\n"
    "# arquivo de termos. A regravação normaliza o arquivo e descarta comentários.\n")
CABECALHO_TERMOS = (
    "# Arquivo de termos: uma tabela [[termos]] por termo do quadro, com a decisão do\n"
    "# pesquisador (`recusa_padronizacao`, `termo_adotado`, `aceite_ReT`, `equivale`,\n"
    "# `nota_escopo`) e a contagem (`contagem`, `formas`, `origem`), e tabelas [[palavras]] com\n"
    "# a contagem da palavra principal de uma locução. `termos validar --gravar` acrescenta a\n"
    "# tabela do termo novo e retira a do termo que saiu do quadro; o resto não se reescreve.\n"
    "# O resultado das consultas fica no registro de consultas.\n")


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


def _nomes(caminhos):
    """(registro de consultas, arquivo de termos) como texto, para as mensagens."""
    if isinstance(caminhos, Caminhos):
        from ..config import relativo                               # noqa: PLC0415
        return relativo(caminhos.consultas), relativo(caminhos.termos)
    return str(caminhos), "arquivo de termos"


def _le_consultas(texto, caminho):
    """Tabelas do registro de consultas, na ordem do arquivo; [] para texto None. DadosInvalidos
    se ilegível ou fora da forma."""
    if texto is None:
        return []
    try:
        dado = le_toml(texto)
    except tomllib.TOMLDecodeError as e:
        raise DadosInvalidos(f"{caminho}: registro de consultas ilegível ({e})") from None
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
        antigos = [c for c in ANTIGOS if c in t]
        if antigos:
            raise DadosInvalidos(
                f"{onde}: campo do layout anterior {antigos}; o registro de consultas só traz "
                f"campos do script, e o layout anterior se converte por `termos migrar`")
        for campo in CAMPOS_ID:
            if campo not in t or not isinstance(t[campo], str) or not t[campo].strip():
                raise DadosInvalidos(f"{onde}: falta a identificação `{campo}`")
        item = {c: t[c].strip() for c in CAMPOS_ID}
        onde = f"{onde} {nome(item)}"
        decisao = [c for c in CAMPOS_RET if c in t]
        if decisao:
            raise DadosInvalidos(f"{onde}: campo de decisão `{decisao[0]}` no registro de "
                                 f"consultas; fica no arquivo de termos (`[protocolo] "
                                 f"termos`)")
        retirados = [c for c in RETIRADOS if c in t]
        if retirados:
            raise DadosInvalidos(f"{onde}: campo retirado {retirados}; as respostas passaram ao "
                                 f"campo único `termos_localizados`, cada termo com o "
                                 f"instrumento entre parênteses")
        for antigo, novo in RENOMEADOS.items():
            if antigo in t:
                raise DadosInvalidos(f"{onde}: campo renomeado `{antigo}`; o nome passou a "
                                     f"`{novo}`")
        fora = sorted(set(t) - set(CAMPOS_ID + CAMPOS_SCRIPT))
        if fora:
            raise DadosInvalidos(f"{onde}: campo desconhecido {fora} (admitidos: "
                                 f"{list(CAMPOS_ID + CAMPOS_SCRIPT)})")
        k = chave_de(item)
        if k in vistas:
            raise DadosInvalidos(f"{onde}: chave repetida (já em {vistas[k]})")
        vistas[k] = f"termos[{n}]"
        for campo in CAMPOS_SCRIPT:
            if campo not in t:
                continue
            if campo == "termos_localizados":
                valor = t[campo]
                if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
                    raise DadosInvalidos(f"{onde}: `termos_localizados` não é lista de textos")
                item[campo] = [x.strip() for x in valor if x.strip()]
                continue
            if campo == "origem_da_consulta":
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
            item["origem_da_consulta"] = ORIGEM_AUTOMATICA
        saida.append(item)
    return saida


def le(textos, caminhos):
    """A visão combinada dos dois arquivos: uma tabela por termo, na ordem do registro de
    consultas e, depois, as tabelas só do arquivo de termos. `textos` é `Textos` (None:
    nenhum arquivo existe). Cada tabela traz `_em`, o conjunto dos arquivos em que a chave
    consta (`consultas`, `termos`), que `diferenca` usa; `aceite_ReT` do termo consultado sem
    sugestão e sem decisão vem como true, derivado, e não se grava. DadosInvalidos no registro
    de consultas; ProtocoloInvalido no arquivo de termos."""
    if textos is None:
        return []
    from ..flexao import le_termos_texto                            # noqa: PLC0415
    nome_c, nome_t = _nomes(caminhos)
    consultas = _le_consultas(textos.consultas, nome_c)
    termos, _ = le_termos_texto(textos.termos, f"arquivo de termos ({nome_t})")
    saida = {}
    for item in consultas:
        item["_em"] = {"consultas"}
        saida[chave_de(item)] = item
    for t in termos:
        k = chave(t["faceta"], t["idioma"], t["termo"])
        item = saida.get(k)
        if item is None:
            item = {"faceta": t["faceta"], "idioma": t["idioma"],
                    "termo_informado": t["termo"], "_em": set()}
            saida[k] = item
        item["_em"].add("termos")
        for campo in CAMPOS_RET + CAMPOS_TERMOS:
            if campo in t and t[campo] not in ("", None):
                item[campo] = t[campo]
    for item in saida.values():
        if consultado(item) and sem_sugestoes(item) and not decidido(item):
            item["aceite_ReT"] = True
    return list(saida.values())


# --------------------------------------------------------------------------- escrita
def _string(valor):
    """String básica TOML: os escapes do JSON são válidos em TOML."""
    return json.dumps(str(valor), ensure_ascii=False)


def escreve_consultas(tabelas):
    """Texto TOML determinístico do registro de consultas: as tabelas na ordem recebida, só com
    a identificação e os campos do script, sem campo vazio."""
    partes = [CABECALHO.rstrip()]
    for t in tabelas:
        linhas = ["[[termos]]"]
        for campo in CAMPOS_ID + CAMPOS_SCRIPT:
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
        t = tomllib.loads(texto)["termos"][0]
        return chave(t["faceta"], t["idioma"], t["termo"]), t
    except (tomllib.TOMLDecodeError, KeyError, IndexError, TypeError):
        return None, None


def bloco_novo(tabela):
    """O texto da tabela de um termo novo no arquivo de termos: a identificação e, quando a
    tabela traz (termo transferido pela padronização), os campos de decisão e de contagem. O
    aceite do termo sem sugestão é derivado na leitura e não se escreve."""
    linhas = ["[[termos]]", f"faceta = {_string(tabela['faceta'])}",
              f"idioma = {_string(tabela['idioma'])}",
              f"termo = {_string(tabela['termo_informado'])}"]
    for campo in CAMPOS_RET + CAMPOS_TERMOS:
        valor = tabela.get(campo)
        if valor in (None, "", []):
            continue
        if campo == "aceite_ReT":
            if not isinstance(valor, bool) or (valor and sem_sugestoes(tabela)):
                continue
            linhas.append(f"{campo} = " + ("true" if valor else "false"))
        elif isinstance(valor, list):
            linhas.append(f"{campo} = [" + ", ".join(_string(x) for x in valor) + "]")
        else:
            linhas.append(f"{campo} = {_string(valor)}")
    return "\n".join(linhas) + "\n"


def sincroniza_texto_termos(texto, tabelas):
    """(novo texto, acrescentadas, retiradas) do arquivo de termos sincronizado com o quadro
    (`tabelas`, já sincronizadas): acrescenta a tabela do termo novo, só com a identificação,
    depois da última `[[termos]]`; retira a do termo que saiu do quadro; preserva byte a byte as
    demais, os comentários e `[[palavras]]`. `acrescentadas`: (faceta, idioma, termo);
    `retiradas`: a tabela lida do termo retirado."""
    quadro = {chave_de(t): t for t in tabelas}
    preambulo, blocos = _blocos_do_texto(texto)
    if not blocos and not (texto or "").strip():
        preambulo = CABECALHO_TERMOS
    mantidos, retiradas, presentes = [], [], set()
    for tipo, bloco in blocos:
        if tipo == "termos":
            k, t = _chave_do_bloco(bloco)
            if k is not None and k not in quadro:
                retiradas.append(t)
                continue
            if k is not None:
                presentes.add(k)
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
    if not acrescentadas and not retiradas:
        return texto if texto is not None else saida, [], []
    return saida, acrescentadas, retiradas


def escreve(tabelas, atuais=None):
    """Os textos dos dois arquivos para as `tabelas` sincronizadas (`Textos`). O arquivo de
    termos parte do texto atual (`atuais`, `Textos` ou None) e só muda onde o quadro mudou."""
    atual = None if atuais is None else atuais.termos
    return Textos(escreve_consultas(tabelas), sincroniza_texto_termos(atual, tabelas)[0])


def _troca(caminho, texto):
    """Escreve `texto` ao lado e devolve o temporário, sem trocar ainda."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_name(caminho.name + ".tmp")
    temporario.write_text(texto, encoding="utf-8")
    return temporario


def grava_varios(pares):
    """Grava `[(caminho, texto)]` tudo ou nada: um temporário ao lado de cada um, a troca de um
    por um e, se uma troca falha, a restauração do conteúdo anterior das já feitas."""
    temporarios, feitos = [], []
    try:
        for c, t in pares:
            temporarios.append((c, _troca(c, t)))
        for c, tmp in temporarios:
            original = c.read_bytes() if c.exists() else None
            os.replace(tmp, c)
            feitos.append((c, original))
    except BaseException:
        for c, original in reversed(feitos):
            if original is None:
                c.unlink(missing_ok=True)
            else:
                c.write_bytes(original)
        for _, tmp in temporarios:
            tmp.unlink(missing_ok=True)
        raise


def grava(caminhos, tabelas):
    """Grava os dois arquivos, tudo ou nada: dois temporários, a cópia do conteúdo do primeiro
    e, se a segunda troca falha, a restauração. Parte do texto do arquivo de termos que está
    em disco. Devolve `(acrescentadas, retiradas)` do
    arquivo de termos."""
    atual = (caminhos.termos.read_text(encoding="utf-8") if caminhos.termos.exists()
             else None)
    texto_termos, acrescentadas, retiradas = sincroniza_texto_termos(atual, tabelas)
    textos = [(caminhos.consultas, escreve_consultas(tabelas)), (caminhos.termos, texto_termos)]
    textos = [(c, t) for c, t in textos
              if not c.exists() or c.read_text(encoding="utf-8") != t]
    grava_varios(textos)
    return acrescentadas, retiradas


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
        nova = {c: lida[c] for c in lida if c not in CAMPOS_ID}
        tabela = {"faceta": fid, "idioma": idioma, "termo_informado": termo, **nova}
        saida.append(atualiza(tabela, excecoes) if recalcula else tabela)
    if not ligada:
        saida += [t for k, t in por_chave.items() if k not in usadas]
    return saida


def diferenca(d, tabelas):
    """(ausentes, excedentes): termos do quadro sem tabela em algum dos dois arquivos, e tabelas
    sem termo no quadro, cada um como (faceta, idioma, termo). A tabela da visão combinada
    sem a marca `_em` consta de ambos (tabela sincronizada em memória)."""
    quadro = {chave(*x): x for x in termos_do_quadro(d)}
    lidas = {chave_de(t): (t["faceta"], t["idioma"], t["termo_informado"])
             for t in tabelas or []}
    em = {chave_de(t): t.get("_em") for t in tabelas or []}
    ausentes = [x for k, x in quadro.items()
                if k not in lidas or (em[k] is not None and em[k] != {"consultas", "termos"})]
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
