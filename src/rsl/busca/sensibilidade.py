"""Expressão de controle de sensibilidade: a fração da expressão de controle que a executada não recupera, com a amostra
a classificar à mão.

O arquivo versionado (`[execucao] sensibilidade`) guarda a amostra, em TOML: o que se
calcula (DOI, ano, título, palavras-chave e o link para a visão de leitura) vem primeiro e o
que o pesquisador preenche (`facetas`, `nota` e `elegivel`) fecha a entrada. A chave se
calcula na leitura, do DOI ou do título. O `resumo` é o nome do arquivo da visão de leitura
(`[saidas] leitura_sensibilidade`) em temporários, sem a pasta, não o texto: fica em toda entrada da amostra, inclusive na classificada. A
entrada sem classificação recebe `facetas` pré-preenchida com os termos que o casamento
local reconhece no título, nas palavras-chave e no resumo, uma lista por faceta reconhecida;
as não reconhecidas ficam ausentes e a sugestão não fecha a classificação. A perda completa e
a visão de leitura são saídas regeneráveis em `[saidas]`.

A ordem das entradas é a de leitura — a semelhança com as sementes da cópia do Zotero —, e
não uma proposta de classificação; a seleção da amostra é sistemática sobre a perda ordenada
por título e não depende dessa ordem. Sem a cópia, a ordem é a do título e o relato nomeia
`sementes sincronizar --gravar`.
"""

import csv
import json
import math
import os
import pathlib
import tempfile
import tomllib
from collections import Counter

from .. import gramatica as G
from .. import zotero as Z
from ..config import relativo
from ..erros import DadosInvalidos, Reprovado
from ..markdown import normaliza
from ..saida import Saida, mais_grave
from . import Busca
from .composicao import satisfaz_em
from .copias import relata_status
from .derivacao import carrega_facetas, termos_atingidos, texto_do
from .registro import (carrega_consultas, chave_dedup, coleta, exige_vigentes)

# Ordem dos campos de cada tabela: o que se lê vem primeiro e `elegivel` fecha a entrada.
CAMPOS = ("doi", "ano", "titulo", "palavras_chave", "resumo", "facetas", "nota", "elegivel")
TABELAS = ("amostra", "fora_da_amostra")
VALORES_ELEGIVEL = ("", "yes", "no")
CABECALHO = """# Sensibilidade da base {base} — amostra da {expressao_controle} a classificar à mão.
#
# Edite `elegivel` (vazio, "yes" ou "no"), `facetas` e `nota` (texto livre) de cada
# [[amostra]]. Nas entradas ainda sem classificação, `facetas` traz, por faceta reconhecida, a
# lista dos termos que o casamento local encontrou no título, nas palavras-chave e no resumo:
# é a evidência da sugestão, não a classificação. Confira os termos e troque a lista por
# `true` ou `false` em cada faceta do protocolo, uma por linha (`facetas.FCT1 = true`); as
# facetas não reconhecidas ficam ausentes e só a revisão do pesquisador fecha a classificação.
# `doi`, `ano`, `titulo`, `palavras_chave` e `resumo` são calculados: `doi` e `titulo` não se
# editam, porque a chave (calculada na leitura, do DOI ou do título) muda com eles. `resumo` é
# o nome do arquivo da visão de leitura em temporários (sem a pasta: o caminho se escreve só
# no config.toml) e permanece depois da classificação. A ordem é
# a de leitura (ou a do título, sem a cópia das sementes): a regravação a refaz e preserva só
# a classificação das chaves que continuam na perda.
# `[[fora_da_amostra]]` guarda a classificação de chave que deixou a amostra sem deixar a
# perda; não se edita e não traz `resumo`.
"""
# Palavras vazias dos três idiomas do quadro, normalizadas: não separam um registro do outro.
VAZIAS = frozenset(normaliza(p) for p in """
a aí ainda além ambos anos ao aos após aquela aquelas aquele aqueles aqui as assim até com
como da das de dela delas dele deles demais depois desde dessa desse desta deste deve devem
do dos e ela elas ele eles em entre era eram essa essas esse esses esta está estas estava
este estes eu foi for foram há isso isto já lá lhe lhes mais mas me mesmo meu meus minha
minhas muito muita muitos muitas na não nas nem no nos nós o os ou para pela pelas pelo
pelos por porque qual quando que quem se sem ser seu seus sua suas são só também te tem
têm ter teu teus tu tua tuas um uma umas uns você vocês
about above after again against all also am an and any are as at be because been before
being below between both but by can did do does doing down during each few for from further
had has have having he her here hers herself him himself his how i if in into is it its
itself just me more most my myself no nor not now of off on once only or other our ours
ourselves out over own same she should so some such than that the their theirs them
themselves then there these they this those through to too under until up very was we were
what when where which while who whom why will with you your yours yourself yourselves
al algo algunas algunos ante antes como con contra cual cuando de del desde donde dos el
ella ellas ellos en entre era es esa esas ese esos esta estaba estas este esto estos fue
ha hasta la las le les lo los más me mi mis mucho muy nada ni no nos nosotros o os otra
otro para pero poco por porque que quien se sin sobre su sus te tiene todo tu tus un una
unas uno unos y ya
""".split())


# ---------------------------------------------------------------------- entrada TOML
def _texto(item, campo, onde):
    valor = item.get(campo, "")
    if not isinstance(valor, str):
        raise DadosInvalidos(f"{onde}: `{campo}` não é texto")
    return valor.strip()


def chave_de_item(item):
    """Chave calculada da entrada (DOI normalizado ou, sem DOI, título normalizado), para
    nomeá-la em mensagem antes de a chave estar montada."""
    doi = item.get("doi") if isinstance(item.get("doi"), str) else ""
    titulo = item.get("titulo") if isinstance(item.get("titulo"), str) else ""
    return chave_dedup({"doi": doi, "titulo": titulo})


def confere_elegivel(item, onde):
    """`elegivel` aceita vazio, `yes` ou `no`; outro valor sai com DADOS, nomeando a chave.
    Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    valor = item.get("elegivel", "")
    if not isinstance(valor, str):
        raise DadosInvalidos(f"{onde}: `elegivel` não é texto")
    if valor.strip() not in VALORES_ELEGIVEL:
        raise DadosInvalidos(
            f"{onde} (chave {chave_de_item(item)!r}): `elegivel` = {valor!r} fora dos "
            f"valores aceitos: vazio, \"yes\" e \"no\"")


def e_classificacao(valor):
    """Faceta classificada pelo pesquisador: booleano. Lista de termos é a sugestão do
    casamento local, ainda não classificada."""
    return isinstance(valor, bool)


def tem_classificacao(item):
    """Entrada com decisão do pesquisador: `elegivel`, `nota` ou alguma faceta booleana. A
    lista de termos é só a sugestão e não conta como classificação."""
    facetas = item.get("facetas") or {}
    return bool((item.get("elegivel") or "").strip() or (item.get("nota") or "").strip()
                or any(e_classificacao(v) for v in facetas.values()))


def confere_facetas(item, facetas, chave, onde, validas):
    """`facetas` é tabela cujas chaves são facetas do protocolo e cujos valores são booleanos
    (classificação) ou listas de termos não vazios (sugestão do casamento local). Faceta
    inexistente, lista vazia, elemento não textual ou valor de outro tipo sai com DADOS.
    `validas` é a lista de facetas do protocolo; sem ela, só o domínio se confere. Nomeada
    para o autoteste a desligar e provar que o caso falharia."""
    if not isinstance(facetas, dict):
        raise DadosInvalidos(f"{onde} (chave {chave!r}): `facetas` não é tabela")
    if validas is not None:
        fora = sorted(set(facetas) - set(validas))
        if fora:
            raise DadosInvalidos(
                f"{onde} (chave {chave!r}): faceta(s) {fora} inexistente(s); as facetas do "
                f"protocolo são {validas}")
    for fid, valor in facetas.items():
        if isinstance(valor, bool):
            continue
        if isinstance(valor, list) and valor and all(
                isinstance(t, str) and t.strip() for t in valor):
            continue
        raise DadosInvalidos(
            f"{onde} (chave {chave!r}): `facetas.{fid}` = {valor!r} inválido; use `true` ou "
            f"`false`, ou a lista dos termos que sustentam a sugestão")


def confere_composicao(b, item, facetas, chave, onde):
    """`elegivel = "yes"` com todas as facetas classificadas exige, das facetas `true`, a
    composição da expressão executada. Nomeada para o autoteste a desligar e provar que o
    caso falharia."""
    if b is None or (item.get("elegivel") or "").strip() != "yes":
        return
    ids = [f["id"] for f in b.d["facetas"]]
    if not all(fid in facetas and e_classificacao(facetas[fid]) for fid in ids):
        return
    verdadeiras = {fid for fid in ids if facetas[fid]}
    if not satisfaz_em(b.grupos, b.executada, verdadeiras):
        raise DadosInvalidos(
            f"{onde} (chave {chave!r}): `elegivel` = \"yes\" com `facetas` = {facetas} não "
            f"satisfaz a composição da executada {b.executada}; corrigir `elegivel` ou as "
            f"facetas")


def le_arquivo_sensibilidade(rel, b=None):
    """`{"amostra": [...], "fora_da_amostra": [...]}` do arquivo; DADOS se ilegível ou fora
    da forma. A chave é calculada do DOI ou do título e é única nas duas tabelas; o campo
    fora da lista reprova nomeando-o, e o campo `chave` reprova porque a chave não se
    grava. Com `b`, as facetas são conferidas contra o protocolo e a elegibilidade contra a
    composição da executada; sem ele, só o domínio do valor (booleano ou lista de termos)."""
    try:
        with pathlib.Path(rel).open("rb") as fh:
            dado = tomllib.load(fh)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        raise DadosInvalidos(f"{relativo(rel)} não é TOML válido ({e}): corrigir a sintaxe; "
                             f"nada foi gravado") from None
    except OSError as e:
        raise DadosInvalidos(f"{relativo(rel)} ilegível ({e})") from None
    if not isinstance(dado, dict):
        raise DadosInvalidos(f"{relativo(rel)}: o arquivo não é um objeto TOML")
    desconhecidas = sorted(set(dado) - set(TABELAS))
    if desconhecidas:
        raise DadosInvalidos(f"{relativo(rel)}: tabela desconhecida {desconhecidas}; as "
                             f"tabelas são {list(TABELAS)}")
    if "amostra" not in dado:
        raise DadosInvalidos(f"{relativo(rel)}: falta a tabela `[[amostra]]`")
    saida = {}
    vistas = {}
    validas = [f["id"] for f in b.d["facetas"]] if b is not None else None
    for tabela in TABELAS:
        itens = dado.get(tabela, [])
        if not isinstance(itens, list):
            raise DadosInvalidos(f"{relativo(rel)}: `[[{tabela}]]` não é lista de tabelas")
        lista = []
        for i, item in enumerate(itens, 1):
            onde = f"{relativo(rel)}: {tabela}[{i}]"
            if not isinstance(item, dict):
                raise DadosInvalidos(f"{onde}: não é tabela")
            if "chave" in item:
                raise DadosInvalidos(
                    f"{onde}: o campo `chave` não se grava; a chave é calculada do DOI ou do "
                    f"título")
            fora = sorted(set(item) - set(CAMPOS))
            if fora:
                raise DadosInvalidos(f"{onde}: campo desconhecido {fora} (admitidos: "
                                     f"{list(CAMPOS)})")
            doi = _texto(item, "doi", onde)
            titulo = _texto(item, "titulo", onde)
            chave = chave_dedup({"doi": doi, "titulo": titulo})
            if chave in vistas:
                raise DadosInvalidos(f"{onde}: chave repetida {chave!r} (também em "
                                     f"{vistas[chave]})")
            vistas[chave] = onde
            confere_elegivel(item, onde)
            facetas = item.get("facetas", {})
            confere_facetas(item, facetas, chave, onde, validas)
            confere_composicao(b, item, facetas, chave, onde)
            ano = item.get("ano", "")
            if isinstance(ano, bool) or not isinstance(ano, (int, str)):
                raise DadosInvalidos(f"{onde}: `ano` não é número nem texto")
            lista.append({"chave": chave,
                          "elegivel": item.get("elegivel", "").strip(),
                          "facetas": dict(facetas),
                          "nota": _texto(item, "nota", onde),
                          "titulo": titulo,
                          "ano": ano,
                          "doi": doi,
                          "palavras_chave": _texto(item, "palavras_chave", onde),
                          "resumo": _texto(item, "resumo", onde)})
        saida[tabela] = lista
    return saida


def classificacao_anterior(rel, b=None):
    """({chave: entrada} da amostra, {chave: entrada} de fora da amostra) do arquivo
    existente; vazio quando o arquivo não existe. É o que preserva a classificação do
    pesquisador na regravação: a amostra é dele, não do script."""
    if not rel.exists():
        return {}, {}
    dado = le_arquivo_sensibilidade(rel, b)
    return ({x["chave"]: x for x in dado["amostra"]},
            {x["chave"]: x for x in dado["fora_da_amostra"]})


def recusa_csv_antigo(rel):
    """Arquivo no formato antigo, sem o TOML, é DADOS: converter antes de regravar, para a
    classificação não se perder em silêncio."""
    antigo = pathlib.Path(rel).with_suffix(".csv")
    if not pathlib.Path(rel).exists() and antigo.exists():
        raise DadosInvalidos(
            f"{relativo(antigo)} é do formato antigo (CSV) e {pathlib.Path(rel).name} ainda "
            f"não existe: converter a classificação para o TOML antes de regravar; nada foi "
            f"gravado")


def relata_descartadas(anterior, chaves_perda, onde):
    """Relata, antes da regravação, as chaves classificadas que saíram da perda, com a
    classificação: o arquivo regravado não as traz, e o valor anterior fica só no histórico
    do git. Devolve as chaves relatadas."""
    fora = sorted(k for k, v in anterior.items()
                  if tem_classificacao(v) and k not in chaves_perda)
    if fora:
        print(f"  {len(fora)} chave(s) classificada(s) em {onde} saíram da perda e não ficam "
              f"no arquivo regravado (o valor anterior fica no histórico do git):")
        for k in fora:
            valor = (f"elegivel = {anterior[k].get('elegivel', '')!r}, "
                     f"facetas = {(anterior[k].get('facetas') or {})!r}, "
                     f"nota = {anterior[k].get('nota', '')!r}")
            print(f"    - {k}: {valor}")
    return fora


def guarda_fora_da_amostra(anterior_amostra, anterior_fora, amostra, perda):
    """Entradas de `[[fora_da_amostra]]`: a classificação de chave que continua na perda e
    deixou a amostra. Nomeada para que o autoteste a desligue e prove que o caso falharia."""
    saida = []
    for k, item in {**anterior_fora, **anterior_amostra}.items():
        if k in amostra or k not in perda:
            continue
        if not tem_classificacao(item):
            continue
        r = perda[k]
        saida.append({"chave": k, "elegivel": item.get("elegivel", ""),
                      "facetas": item.get("facetas", {}),
                      "nota": item.get("nota", ""), "titulo": r.get("titulo", ""),
                      "ano": r.get("ano", ""), "doi": r.get("doi", ""),
                      "palavras_chave": r.get("palavras_chave", "")})
    saida.sort(key=lambda x: (normaliza(x.get("titulo") or ""), x["chave"]))
    return saida


# ------------------------------------------------------------------------ gravação
def _string(valor):
    """String básica TOML: os escapes do JSON são válidos em TOML."""
    return json.dumps(str(valor), ensure_ascii=False)


def _ano_texto(ano):
    if isinstance(ano, int) and not isinstance(ano, bool):
        return str(ano)
    return _string(ano or "")


def _facetas_linhas(facetas):
    """Linhas do campo `facetas`: tabela vazia numa linha; cada faceta em sua própria linha,
    como chave pontuada (`facetas.FCT1 = true`; sugestão, `facetas.FCT1 = ["termo"]`). O TOML
    1.0 não admite tabela inline em várias linhas, e `[amostra.facetas]` capturaria `nota` e
    `elegivel`, que vêm depois; a chave pontuada cria a sub-tabela sem trocar o contexto.
    Valor de outro tipo é gravado como texto para o ensaio provar a recusa na leitura; a
    gravação recebe booleanos (classificação) ou listas de termos (sugestão)."""
    if not facetas:
        return ["facetas = {}"]
    linhas = []
    for fid in sorted(facetas):
        valor = facetas[fid]
        if isinstance(valor, bool):
            linhas.append(f"facetas.{fid} = {'true' if valor else 'false'}")
        elif isinstance(valor, list):
            itens = ", ".join(_string(t) for t in valor)
            linhas.append(f"facetas.{fid} = [{itens}]")
        else:
            linhas.append(f"facetas.{fid} = {_string(valor)}")
    return linhas


def omite_resumo(tabela):
    """True quando o `resumo` não se grava: em `[[fora_da_amostra]]`, porque a chave não
    está na visão de leitura. Na `[[amostra]]`, o link se grava em toda entrada, inclusive
    na classificada."""
    return tabela != "amostra"


def texto_sensibilidade(base, amostra, fora=(), *, link):
    """Texto TOML determinístico: cabeçalho fixo e, por tabela, os campos na ordem de
    `CAMPOS`. O `resumo` da amostra é o `link` recebido, em toda entrada; em
    `[[fora_da_amostra]]` não se escreve. `facetas` sai uma por linha, como chave pontuada. O
    `link` é obrigatório: sem ele, a gravação produziria `resumo = ""`, o estado que a change
    `resumo-da-sensibilidade-como-link` elimina."""
    partes = [CABECALHO.format(base=base, expressao_controle=G.EXPRESSAO_CONTROLE)]
    for tabela, itens in (("amostra", amostra), ("fora_da_amostra", fora)):
        for item in itens:
            linhas = [f"[[{tabela}]]"]
            for campo in CAMPOS:
                if campo == "resumo":
                    if omite_resumo(tabela):
                        continue
                    linhas.append(f"resumo = {_string(link)}")
                elif campo == "ano":
                    linhas.append(f"ano = {_ano_texto(item.get('ano'))}")
                elif campo == "facetas":
                    linhas.extend(_facetas_linhas(item.get("facetas") or {}))
                else:
                    linhas.append(f"{campo} = {_string(item.get(campo, ''))}")
            partes.append("\n".join(linhas))
    return "\n\n".join(partes) + "\n"


def grava_atomico(caminho, texto):
    """Grava num temporário do mesmo diretório e renomeia: falha no meio não toca o arquivo."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=caminho.parent, prefix=".tmp_", suffix=".toml")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(texto)
        try:
            os.chmod(tmp, os.stat(caminho).st_mode & 0o7777)
        except FileNotFoundError:
            pass
        os.replace(tmp, caminho)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


# ----------------------------------------------------------------- ordem de leitura
def _tokens(texto):
    return [t for t in normaliza(texto).split() if len(t) > 1 and t not in VAZIAS]


def _tfidf(textos):
    """Vetores TF-IDF (tf = frequência no documento, idf = log suavizado) dos textos."""
    contagens = [Counter(_tokens(t)) for t in textos]
    documentos = len(contagens)
    frequencia = Counter(t for c in contagens for t in c)
    idf = {t: math.log((1 + documentos) / (1 + n)) + 1 for t, n in frequencia.items()}
    vetores = []
    for c in contagens:
        total = sum(c.values()) or 1
        vetor = {t: (n / total) * idf[t] for t, n in c.items()}
        norma = math.sqrt(sum(v * v for v in vetor.values()))
        vetores.append({t: v / norma for t, v in vetor.items()} if norma else {})
    return vetores


def sementes_de_texto(caminho):
    """Textos das sementes da cópia: título, resumo e palavras-chave de cada item."""
    doc = Z.le_copia(caminho)
    textos = []
    for item in doc.get("itens") or []:
        c = Z.campos(item)
        texto = " ".join([c["titulo"], c["resumo"], " ".join(c["palavras_chave"])])
        if _tokens(texto):
            textos.append(texto)
    return textos


def ordem_de_leitura(registros, caminho_zotero):
    """([(registro, semelhança)] em ordem decrescente, motivo) — ou (None, motivo) quando a
    cópia não existe ou não traz semente com texto, e a ordem fica a do título."""
    caminho = pathlib.Path(caminho_zotero)
    if not caminho.exists():
        return None, (f"a cópia de `[temporarios] zotero` ({relativo(caminho)}) não existe; a "
                      f"ordem fica a do título. Para ordenar por semelhança, rodar "
                      f"{Z.CMD_COPIAR}")
    sementes = sementes_de_texto(caminho)
    if not sementes:
        return None, (f"a cópia de `[temporarios] zotero` não traz semente com texto; a ordem fica "
                      f"a do título. Para refazê-la, rodar {Z.CMD_COPIAR}")
    textos = [texto_do(r) for r in registros]
    vetores = _tfidf(sementes + textos)
    sementes_v, registros_v = vetores[:len(sementes)], vetores[len(sementes):]
    notas = []
    for r, v in zip(registros, registros_v):
        nota = max((sum(x * s.get(t, 0.0) for t, x in v.items()) for s in sementes_v),
                   default=0.0)
        notas.append((r, nota))
    notas.sort(key=lambda x: (-x[1], normaliza(x[0].get("titulo") or ""),
                              chave_dedup(x[0])))
    return notas, None


def amostra_sistematica(ordenados, passo):
    """Chaves da amostra: um a cada `passo` na perda ordenada por título. Nomeada para que o
    autoteste prove que a seleção não usa a ordem de leitura."""
    return {chave_dedup(r) for i, r in enumerate(ordenados) if i % passo == 0}


# ---------------------------------------------------------------- saídas e relato
def grava_leitura(b, sigla, notas, motivo):
    """`[saidas] leitura_sensibilidade`: título, ano, DOI, palavras-chave, resumo e
    semelhança, na ordem de leitura. Fica em temporários."""
    rel = b.config.saida("leitura_sensibilidade", base=sigla)
    rel.parent.mkdir(parents=True, exist_ok=True)
    linhas = [f"# Leitura da amostra de sensibilidade — {sigla}", "",
              "Ordem de leitura por semelhança com as sementes; a ordem não é proposta de "
              "classificação.", ""]
    if motivo:
        linhas += [f"_{motivo}_", ""]
    for i, (r, nota) in enumerate(notas, 1):
        linhas += [f"## {i}. {r.get('titulo') or '(sem título)'}", "",
                   f"- Ano: {r.get('ano') or '—'}",
                   f"- DOI: {r.get('doi') or '—'}",
                   f"- Palavras-chave: {r.get('palavras_chave') or '—'}",
                   f"- Semelhança com as sementes: {nota:.3f}" if nota is not None
                   else "- Semelhança com as sementes: —",
                   "", r.get("resumo") or "_(sem resumo)_", ""]
    rel.write_text("\n".join(linhas), encoding="utf-8")
    return rel


def grava_perda(b, sigla, perdidos):
    """`[saidas] perda`: todos os registros da perda, na ordem do título."""
    rel = b.config.saida("perda", base=sigla)
    rel.parent.mkdir(parents=True, exist_ok=True)
    with rel.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["chave", "ano", "titulo", "doi"])
        for r in perdidos:
            w.writerow([chave_dedup(r), r.get("ano", ""), r.get("titulo", ""),
                        r.get("doi", "")])
    return rel


def elegivel_de(item):
    """A classificação da entrada como booleano; vazio é None."""
    valor = (item.get("elegivel") or "").strip()
    if not valor:
        return None
    return valor == "yes"


def concordancia(entradas, notas):
    """(AUC, elegíveis por terço, tamanho) da ordem de leitura contra `elegivel`, ou None
    com a amostra incompleta. A AUC usa a semelhança (ou a posição, sem sementes) e trata
    empate como 0,5; é None quando a amostra não tem as duas classes, porque a AUC é
    indefinida nesse caso."""
    valores = [elegivel_de(x) for x in entradas]
    if any(v is None for v in valores):
        return None
    escores = [n if n is not None else -i for i, (_, n) in enumerate(zip(entradas, notas))]
    ganho = pares = 0
    for i, a in enumerate(valores):
        for j, b in enumerate(valores):
            if a and not b:
                pares += 1
                if escores[i] > escores[j]:
                    ganho += 1
                elif escores[i] == escores[j]:
                    ganho += 0.5
    auc = ganho / pares if pares else None
    n = len(entradas)
    tercos = []
    for t in range(3):
        inicio, fim = t * n // 3, (t + 1) * n // 3
        tercos.append(sum(1 for v in valores[inicio:fim] if v))
    return auc, tercos, n


def relata_concordancia(entradas, notas):
    """Relata a concordância só com a amostra inteira classificada; incompleta diz quanto
    falta e não traz número."""
    if not entradas:
        return
    c = concordancia(entradas, notas)
    if c is None:
        faltam = sum(1 for x in entradas if elegivel_de(x) is None)
        print(f"  concordância não relatada: faltam {faltam} de {len(entradas)} entradas "
              f"classificadas.")
        return
    auc, tercos, n = c
    tam = [len(entradas[t * n // 3:(t + 1) * n // 3]) for t in range(3)]
    valor_auc = (f"{auc:.2f}" if auc is not None
                 else "não definida (a amostra não tem as duas classes)")
    print(f"\n  CONCORDÂNCIA — amostra de {n} registros")
    print(f"    AUC da ordem de leitura contra `elegivel`: {valor_auc}")
    print(f"    elegíveis por terço da ordem: {tercos[0]}/{tam[0]}, {tercos[1]}/{tam[1]}, "
          f"{tercos[2]}/{tam[2]}")
    print("    Mede o sinal de leitura NESTA amostra, não a elegibilidade; as sementes podem "
          "ter influenciado o juízo. Nenhuma decisão depende deste número.")


def conta_lacuna(b, entradas):
    """(lacuna, classificadas, total, {faceta: true}, ids) sobre as entradas da amostra.

    Denominador: entradas com todas as facetas do protocolo classificadas, isto é, com valor
    booleano em cada uma. A lista de termos da sugestão não conta como classificação; a
    entrada com sugestão ainda pendente fica fora do denominador. Lacuna: todas as âncoras
    `true` e todas as não âncoras `false`. Nomeada para o autoteste desligar a marca da
    âncora e provar que o caso falharia."""
    ids = [f["id"] for f in b.d["facetas"]]
    completas = [x for x in entradas
                 if all(e_classificacao((x.get("facetas") or {}).get(fid)) for fid in ids)]
    lacuna = sum(1 for x in completas
                 if all(x["facetas"][fid] for fid in ids if fid in b.ancoras)
                 and all(not x["facetas"][fid] for fid in ids if fid not in b.ancoras))
    por_faceta = {fid: sum(1 for x in completas if x["facetas"][fid]) for fid in ids}
    return lacuna, len(completas), len(entradas), por_faceta, ids


def relata_lacuna(b, entradas):
    """Imprime a lacuna, a contagem de `true` por faceta e as entradas por classificar,
    sem limiar nem leitura de regra."""
    lacuna, classificadas, total, por_faceta, ids = conta_lacuna(b, entradas)
    print(f"\n  LACUNA DE REPRESENTAÇÃO — {classificadas} de {total} entradas com todas as "
          f"facetas classificadas")
    fracao = f"{lacuna / classificadas:.1%}" if classificadas else "—"
    print(f"    lacuna (todas as âncoras, nenhuma faceta não âncora): "
          f"{lacuna}/{classificadas} = {fracao}")
    for fid in ids:
        papel = "âncora" if fid in b.ancoras else "não âncora"
        print(f"    {fid} ({papel}): {por_faceta[fid]} de {classificadas} com true")
    por_revisar = sum(1 for x in entradas
                      if any(not e_classificacao(v)
                             for v in (x.get("facetas") or {}).values()))
    print(f"    entradas por classificar: {total - classificadas} "
          f"({por_revisar} com sugestão de termos por revisar)")
    print(f"    Descritivo: sem limiar e sem leitura de regra; mede só a amostra da {G.EXPRESSAO_CONTROLE}.")


def registros_da_expressao(b, base, ident, validas):
    """Registros distintos (por chave de deduplicação) de uma expressão, numa base, com o
    recorte local da base aplicado à leitura."""
    consultas = [c for c in validas if c.get("base") == base and c.get("expressao") == ident]
    if not consultas:
        return None
    chaves, registros = set(), []
    for r in coleta(b, consultas):
        k = chave_dedup(r)
        if k not in chaves:
            chaves.add(k)
            registros.append(r)
    return registros


def sensibilidade(b, base=None):
    """A perda é a diferença de conjuntos, chaveada por DOI ou título. O arquivo gravado é a
    amostra a classificar à mão: a decisão do protocolo olha a fração ELEGÍVEL entre os
    perdidos, não o tamanho da perda. Sem essa classificação, o número impresso é limite
    superior do custo em recall, não estimativa dele.

    Base sem a executada ou sem a expressão de controle registrada é pulada e faz o subcomando sair com
    DADOS, depois de processar as demais.
    """
    _, validas = carrega_consultas(b)
    existentes = sorted({c.get("base") for c in validas})
    if base:
        _, canonica = b.exige_bd(base)
        if canonica not in existentes:
            raise DadosInvalidos(f"base {base!r} sem consulta registrada; registradas: "
                                 f"{', '.join(existentes) or 'nenhuma'}")
        alvos = [canonica]
    else:
        alvos = existentes

    amostra_alvo = b.config.valor("busca.amostra_sensibilidade")
    codigo = Saida.OK
    for sigla in alvos:
        executada = registros_da_expressao(b, sigla, b.executada, validas)
        controle = registros_da_expressao(b, sigla, b.controle, validas)
        if executada is None or controle is None:
            falta = b.executada if executada is None else b.controle
            print(f"{sigla}: sem {falta} registrada — a {G.EXPRESSAO_CONTROLE} exige {b.executada} e "
                  f"{b.controle} registradas na mesma base. Pulada.")
            codigo = Saida.DADOS
            continue
        try:
            exige_vigentes(b, sigla, (b.executada, b.controle), validas)
        except Reprovado as e:
            print(e)
            codigo = mais_grave(codigo, Saida.REPROVADO)
            continue
        chaves_exec = {chave_dedup(r) for r in executada}
        perdidos = [r for r in controle if chave_dedup(r) not in chaves_exec]
        total_controle = len({chave_dedup(r) for r in controle})
        fracao_perda = len(perdidos) / total_controle if total_controle else 0.0

        print(f"\n{G.EXPRESSAO_CONTROLE.upper()} DE SENSIBILIDADE — {sigla}")
        print(f"  {b.controle} recupera .......... {total_controle}")
        print(f"  {b.executada} recupera ...... {len(chaves_exec)}")
        print(f"  só em {b.controle} (perda) .... {len(perdidos)}  "
              f"({fracao_perda:.1%} de {b.controle})")
        print("  Este é o TAMANHO da perda, não a fração que decide: o protocolo decide pela "
              "fração ELEGÍVEL da amostra, classificada à mão.")

        # O juízo do pesquisador só se grava em `[execucao] sensibilidade`, versionada: é o único caminho
        # que o código conhece para a sensibilidade.
        rel = b.config.execucao("sensibilidade", base=sigla)
        recusa_csv_antigo(rel)
        anterior_amostra, anterior_fora = classificacao_anterior(rel, b)
        relata_descartadas({**anterior_fora, **anterior_amostra},
                           {chave_dedup(r) for r in perdidos}, relativo(rel))

        passo = max(1, len(perdidos) // amostra_alvo)
        ordenados = sorted(perdidos, key=lambda x: (normaliza(x.get("titulo") or ""),
                                                    chave_dedup(x)))
        amostra = amostra_sistematica(ordenados, passo)
        da_amostra = [r for r in ordenados if chave_dedup(r) in amostra]
        perda_por_chave = {chave_dedup(r): r for r in perdidos}
        notas, motivo = ordem_de_leitura(da_amostra, b.config.caminho("temporarios.zotero"))
        if notas is None:
            notas = [(r, None) for r in da_amostra]
            print(f"  ordem de leitura: {motivo}")
        else:
            print("  amostra em ordem de leitura (semelhança com as sementes); a ordem não é "
                  "proposta de classificação.")

        entradas = []
        vocab = carrega_facetas(b, [sigla])
        ids = [f["id"] for f in b.d["facetas"]]
        for r, _ in notas:
            k = chave_dedup(r)
            previa = anterior_amostra.get(k) or anterior_fora.get(k) or {}
            facetas = previa.get("facetas") or {}
            if not (facetas or previa.get("elegivel") or previa.get("nota")):
                # Sugestão, não classificação: cada faceta reconhecida recebe a lista dos
                # termos que a sustentam; as não reconhecidas ficam ausentes e a entrada
                # continua incompleta até a revisão humana.
                atingidas = termos_atingidos({**r, "base": sigla}, vocab,
                                             memo=getattr(b, "memo", None))
                facetas = {fid: atingidas[fid] for fid in ids if fid in atingidas}
            entradas.append({"doi": r.get("doi", ""),
                             "titulo": r.get("titulo", ""),
                             "ano": r.get("ano", ""),
                             "palavras_chave": r.get("palavras_chave", ""),
                             "facetas": facetas,
                             "nota": previa.get("nota", ""),
                             "elegivel": previa.get("elegivel", "")})
        fora = guarda_fora_da_amostra(anterior_amostra, anterior_fora, amostra,
                                      perda_por_chave)
        if fora:
            print(f"  {len(fora)} classificação(ões) de chave(s) que deixaram a amostra sem "
                  f"deixar a perda ficam em `[[fora_da_amostra]]`: "
                  f"{', '.join(x['chave'] for x in fora)}")
        leitura = grava_leitura(b, sigla, notas, motivo)
        grava_atomico(rel, texto_sensibilidade(sigla, entradas, fora,
                                               link=leitura.name))
        onde = relativo(rel)

        perda_rel = grava_perda(b, sigla, ordenados)
        print(f"  perda completa em {relativo(perda_rel)}; visão de leitura em "
              f"{relativo(leitura)}.")

        baixo, alto = b.limite_sensibilidade
        if not entradas:
            print(f"  amostra em {onde}: nenhuma perda a classificar.")
        else:
            respondidos = [x for x in entradas if x["elegivel"].strip()]
            if len(respondidos) < len(entradas):
                print(f"  amostra em {onde}: {len(respondidos)} de {len(entradas)} "
                      f"classificados — a decisão exige a amostra inteira.")
            else:
                sim = sum(1 for x in entradas if elegivel_de(x))
                frac_eleg = sim / len(entradas)
                print(f"  fração ELEGÍVEL na amostra: {sim}/{len(entradas)} = {frac_eleg:.1%}")
                # Regra de decisão da EB4 em `[padroes] sensibilidade` (`config.toml`).
                if frac_eleg < baixo:
                    print(f"  {frac_eleg:.1%} < {baixo:.0%}: favorece a manutenção de "
                          f"{b.executada}.")
                elif frac_eleg > alto:
                    print(f"  {frac_eleg:.1%} > {alto:.0%}: exige a reconsideração de "
                          f"{b.executada} e, se necessário, emenda.")
                else:
                    print(f"  {frac_eleg:.1%} na faixa {baixo:.0%}–{alto:.0%}: INCONCLUSIVO — "
                          f"requer análise qualitativa dos elegíveis, das razões de não "
                          f"recuperação e da viabilidade de ampliar {b.executada}.")
        relata_lacuna(b, entradas)
        relata_concordancia(entradas, [n for _, n in notas])
        print("  Mudança na expressão executada se registra como emenda ao protocolo.")
    return codigo


def cmd_sensibilidade(ctx, a):
    b = Busca(ctx, conferir=True, force=getattr(a, "force", False))
    codigo = sensibilidade(b, a.base)
    relata_status(ctx)
    return codigo
