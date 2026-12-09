"""Migração do protocolo de busca em Markdown para os oito arquivos TOML, com prova de
equivalência. Script da change `decomposicao-do-protocolo`; não pertence a `src/rsl`.

Uso (a partir da raiz do projeto em que os arquivos serão gravados):

    PYTHONPATH=src python3 <este script> --markdown protocolo/busca.md [--gravar]

Sem `--gravar` é ensaio: nada se grava. Com ele, grava os oito arquivos nos caminhos do
`config.toml` do projeto, só se a prova passar.

A prova: o protocolo em Markdown é lido pelo leitor Markdown (`rsl.leitura.analisa`) e os oito
TOMLs gerados, pelo leitor novo (`rsl.protocolo_toml.analisa`); as duas estruturas lidas têm de
ser iguais, campo a campo (menos `locais`, que é posição no Markdown). Além disso, cada tabela
do Markdown tem de ter o mesmo número de linhas no TOML, e o TOML escrito, relido, tem de
devolver o dado que se escreveu: a perda na migração não passa em silêncio.

O que o leitor Markdown nunca leu (finalidade, modo de execução, procedimentos, instrumentos,
ferramentas, extração) não tem estrutura de comparação: a conferência é a contagem de linhas e
a cobertura do texto nos dois sentidos e a leitura do TOML pelo esquema da gramática.
"""

import argparse
import pathlib
import re
import sys
import tomllib

from rsl import config as C
from rsl import gramatica as G
from rsl import leitura as L
from rsl import protocolo_toml as P
from rsl import toml_texto as T
from rsl.contexto import Contexto
from rsl.markdown import (blocos_de_tabela, celulas, desescapa, le_tabela, lista, paragrafos,
                          secao)

# O que o Markdown nunca declarou como elemento da gramática: o título e o nível das seções que
# o leitor não lia.
TITULOS = {"procedimentos": ("Procedimentos", 2), "instrumentos": ("Instrumentos", 2),
           "ferramentas": ("Ferramentas", 2), "extracao": ("Extração dos dados", 2),
           "pessoais": ("Acervos pessoais", 4)}


ROTULO_VIA = re.compile(r"^Via de acesso:\s*")


class Trecho:
    """Uma seção sem declaração na gramática: o texto entre o cabeçalho e o próximo de nível
    igual ou menor."""

    def __init__(self, texto, titulo, nivel):
        self.texto = texto
        marca = re.search(rf"^#{{{nivel}}}[ \t]+{re.escape(titulo)}[ \t]*$", texto, re.M)
        if not marca:
            self.corpo = None
            return
        resto = texto[marca.end():]
        fim = re.search(rf"^#{{1,{nivel}}}[ \t]+\S", resto, re.M)
        self.corpo = (resto[:fim.start()] if fim else resto).strip("\n")


def secao_livre(t, nome):
    titulo, nivel = TITULOS[nome]
    return Trecho(t, titulo, nivel).corpo


def tabela(trecho, colunas=None):
    """As linhas da primeira tabela do trecho, cada uma {coluna: célula bruta}."""
    from rsl.markdown import Trecho as TrechoMd                          # noqa: PLC0415
    blocos = blocos_de_tabela(TrechoMd(trecho, 0))
    if not blocos:
        return []
    return le_tabela(blocos[0], type("E", (), {"colunas": colunas or ()})(),
                     exigidas=colunas or ())[1]


def limpa(c):
    return desescapa(c).strip()


def sem_enfase(c):
    return desescapa(c).strip().strip("`*_ ")


# --------------------------------------------------------------------- conversão
def questoes(t):
    q = L.questoes(t, {})
    linhas = tabela(secao(t, G.S_FACETAS))
    return {
        "questao_geral": q["questao_principal"],
        "estrutura": q["estrutura"],
        "especificas": [{"id": e["id"], "texto": e["texto"]} for e in q["questoes_especificas"]],
        "facetas": [{"id": limpa(r["Id faceta"]), "nome": limpa(r["Faceta"]),
                     "ancora": limpa(r["Âncora obrigatória"]).casefold() == "sim"}
                    for r in linhas],
    }


def controle_terminologico(t):
    pal = L.facetas(t)
    nomes = {f["id"]: f for f in pal}
    quadros, idiomas = [], None
    for titulo, _, blocos in L._subsecoes_ct(secao(t, G.S_CONTROLE)):
        if titulo is None or not blocos:
            continue
        _, fid = L._faceta_do_titulo(titulo, nomes)
        bloco = blocos[0]
        cab, linhas = le_tabela(bloco, G.T_QUADRO, exigidas=())
        proprios = cab[1:]
        idiomas = idiomas or tuple(proprios)
        q = {"faceta": fid}
        for r in G.LINHAS_CT:
            q[r.interno] = {}
        for linha in linhas:
            bruto = desescapa(celulas(bloco[linha["_linha"] - bloco.primeira])[0])
            r = next(x for x in G.LINHAS_CT if x.casa(bruto))
            for idioma in proprios:
                termos, marcada = L._celula_do_quadro(linha[idioma], f"{fid} {idioma}",
                                                      idioma == idiomas[0])
                q[r.interno][idioma] = [G.SEM_EQUIVALENTE] if marcada else termos
        quadros.append(q)
    instrumentos = []
    for r in tabela(secao(t, G.S_INSTRUMENTOS)):
        instrumentos.append({
            "sigla": limpa(r["Sigla"]), "instrumento": limpa(r["Instrumento"]),
            "modo": limpa(r["Modo"]), "caminho": limpa(r["Caminho"]),
            "idiomas": lista(r["Idiomas"]), "facetas": lista(r["FCTs"])})
    return {"quadros": quadros, "instrumentos": instrumentos}


def expressoes(t):
    strings = [{"id": limpa(r["ID String"]), "faceta": limpa(r["Faceta"]),
                "string": r["String"].strip()} for r in tabela(secao(t, G.S_STRINGS))]
    bloco = secao(t, G.S_EXPRESSOES)
    exps = [{"id": limpa(r["ID"]),
             "composicao": limpa(r["Expressão"]).replace("\\", " ").strip(),
             "finalidade": limpa(r["Finalidade"]),
             "modo_execucao": limpa(r["Modo de execução"]),
             "uso_resultados": limpa(r["Uso dos resultados"])}
            for r in tabela(bloco)]
    dado = {"strings": strings, "expressoes": exps}
    from rsl.markdown import tem_secao                                   # noqa: PLC0415
    notas = tabela(secao(t, G.S_NOTAS)) if tem_secao(t, G.S_NOTAS) else []
    if notas:
        dado["notas"] = [{"item": limpa(r["Item"]), "regra": limpa(r["Regra operacional"])}
                         for r in notas]
    params = tabela(secao(t, G.S_PARAMETROS)) if tem_secao(t, G.S_PARAMETROS) else []
    if params:
        dado["parametros"] = [{"parametro": sem_enfase(r["Parâmetro"]),
                               "valor": limpa(r["Valor"]), "uso": limpa(r["Uso"])}
                              for r in params]
    return dado


def criterios(t):
    saida, dimensao = [], ""
    for r in tabela(secao(t, G.S_CRITERIOS), ("ID critério", "Dimensão", "Ação", "Critério",
                                              "Justificativa")):
        rotulo = sem_enfase(r["Dimensão"])
        dimensao = rotulo or dimensao
        saida.append({"id": limpa(r["ID critério"]), "dimensao": dimensao,
                      "acao": limpa(r["Ação"]), "criterio": limpa(r["Critério"]),
                      "justificativa": limpa(r["Justificativa"])})
    return {"criterios": saida}


def _paragrafo_com(bloco, marca):
    p = next((x for x in paragrafos(bloco) if x.startswith(marca)), "")
    return p[len(marca):].strip() if p else ""


def revocacao(t):
    objetivos = secao(t, G.S_OBJETIVOS)
    geral = next(m for l in objetivos.split("\n")
                 for m in [G.F_ORIENTACAO.padrao.fullmatch(l)] if m)
    dado = {
        "orientacao_geral": geral.group(1).strip(),
        "dimensoes": [{"id": sem_enfase(r["Dimensão"]), "situacao": limpa(r["Situação do projeto"]),
                       "orientacao": sem_enfase(r["Orientação"]),
                       "onde": limpa(r["Onde se materializa"])}
                      for r in tabela(objetivos)],
    }
    bloco_escada = secao(t, G.S_ESCADA)
    dado["escada_ordem"] = _paragrafo_com(bloco_escada, "Ordem:")
    dado["escada_regra"] = _paragrafo_com(bloco_escada, "Regra de decisão:")
    dado["escada"] = [{"degrau": sem_enfase(r["Degrau"]), "classe": sem_enfase(r["Classe"]),
                       "ajuste": limpa(r["Ajuste"]),
                       "categoria": sem_enfase(r["Categoria de sintaxe"]),
                       "efeito": limpa(r["Efeito esperado"])}
                      for r in tabela(bloco_escada)]
    return dado


def fontes(t):
    bases = secao(t, G.S_BASES)
    acesso = next(p for p in paragrafos(bases) if p.startswith(G.MARCA_ORDEM))
    m = G.F_ORDEM.padrao.search(acesso)
    via = acesso[m.end():].strip()
    via = ROTULO_VIA.sub("", via)
    pessoais = secao_livre(t, "pessoais")
    dado = {
        "ordem_execucao": m.group(1).strip(),
        "via_de_acesso": via,
        "acervos_especiais": " ".join(paragrafos(secao(t, G.S_ACERVOS))).strip(),
    }
    if pessoais:
        dado["acervos_pessoais"] = " ".join(paragrafos(pessoais)).strip()
    dado["conjunto_semente"] = secao(t, G.S_SEMENTES).strip()
    dado["bases"] = [{"id": limpa(r["ID Base"]), "sigla": limpa(r["Sigla"]),
                      "nome": limpa(r["Nome da base"]), "justificativa": limpa(r["Justificativa"])}
                     for r in tabela(bases)]
    return dado


# Coluna do Markdown que o TOML não guarda, por decisão do pesquisador (2026-12-09): a alocação de
# pessoas fica no plano (`tarefas.md`, a criar). A prova a exclui da cobertura e a relata.
DESCARTADAS = {("procedimentos", "Responsável")}


def procedimentos(t):
    saida = []
    for r in tabela(secao_livre(t, "procedimentos")):
        item = {"id": limpa(r["ID"]), "etapa": limpa(r["Etapa"]),
                "acao": limpa(r["Ação operacional"])}
        # O Markdown deixava a célula ausente (linha de três células): o que não se decidiu se
        # declara `A definir`, por decisão do pesquisador, em vez de omitir o campo.
        for campo, coluna in (("registro", "Registro"), ("ferramenta", "Ferramenta")):
            item[campo] = lista(limpa(r.get(coluna, ""))) or [G.A_DEFINIR]
        saida.append(item)
    return {"procedimentos": saida}


def descartadas(t):
    """As células das colunas de `DESCARTADAS`, como estão no Markdown (não vazias)."""
    saida = []
    for nome, coluna in DESCARTADAS:
        saida += [limpa(r.get(coluna, "")) for r in tabela(secao_livre(t, nome))
                  if limpa(r.get(coluna, ""))]
    return saida


def instrumentos(t):
    extracao = secao_livre(t, "extracao")
    return {
        "extracao": extracao.strip() if extracao else "",
        "instrumentos": [{"id": limpa(r["ID"]), "instrumento": limpa(r["Instrumento"]),
                          "conteudo_minimo": limpa(r["Conteúdo mínimo"])}
                         for r in tabela(secao_livre(t, "instrumentos"))],
        "ferramentas": [{"id": limpa(r["ID"]), "ferramenta": limpa(r["Ferramenta"]),
                         "uso_previsto": limpa(r["Uso previsto"]),
                         "controle": limpa(r["Controle"])}
                        for r in tabela(secao_livre(t, "ferramentas"))],
    }


CONVERSORES = {"questoes": questoes, "controle_terminologico": controle_terminologico,
               "expressoes": expressoes, "criterios": criterios, "revocacao": revocacao,
               "fontes": fontes, "procedimentos": procedimentos,
               "instrumentos": instrumentos}


# ------------------------------------------------------------------------- prova
def diferencas(a, b, caminho="", limite=40):
    """Lista (caminho, valor no Markdown, valor no TOML) das diferenças entre duas estruturas
    lidas; tupla e lista se igualam. `locais` fica de fora: é posição no Markdown."""
    saida = []

    def vai(x, y, c):
        if len(saida) >= limite:
            return
        if isinstance(x, tuple):
            x = list(x)
        if isinstance(y, tuple):
            y = list(y)
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y), key=str):
                if k == "locais" and not c:
                    continue
                if k not in x:
                    saida.append((f"{c}.{k}", "(ausente)", y[k]))
                elif k not in y:
                    saida.append((f"{c}.{k}", x[k], "(ausente)"))
                else:
                    vai(x[k], y[k], f"{c}.{k}")
        elif isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                saida.append((f"{c}[]", f"{len(x)} itens", f"{len(y)} itens"))
            for i, (u, v) in enumerate(zip(x, y)):
                vai(u, v, f"{c}[{i}]")
        elif x != y:
            saida.append((c, x, y))
    vai(a, b, caminho)
    return saida


def linhas_do_markdown(t):
    """Linhas de corpo de cada tabela do Markdown, para a contagem por tabela."""
    def n(trecho, colunas=None):
        return len(tabela(trecho, colunas))
    from rsl.markdown import tem_secao                                   # noqa: PLC0415
    return {
        ("questoes", "especificas"): sum(1 for _, l in L.linhas(secao(t, G.S_QER))
                                         if G.F_QER.padrao.match(l)),
        ("questoes", "facetas"): n(secao(t, G.S_FACETAS)),
        ("controle_terminologico", "instrumentos"): n(secao(t, G.S_INSTRUMENTOS)),
        ("expressoes", "strings"): n(secao(t, G.S_STRINGS)),
        ("expressoes", "expressoes"): n(secao(t, G.S_EXPRESSOES)),
        ("expressoes", "notas"): n(secao(t, G.S_NOTAS)) if tem_secao(t, G.S_NOTAS) else 0,
        ("expressoes", "parametros"): (n(secao(t, G.S_PARAMETROS))
                                       if tem_secao(t, G.S_PARAMETROS) else 0),
        ("criterios", "criterios"): n(secao(t, G.S_CRITERIOS)),
        ("revocacao", "dimensoes"): n(secao(t, G.S_OBJETIVOS)),
        ("revocacao", "escada"): n(secao(t, G.S_ESCADA)),
        ("fontes", "bases"): n(secao(t, G.S_BASES)),
        ("procedimentos", "procedimentos"): n(secao_livre(t, "procedimentos")),
        ("instrumentos", "instrumentos"): n(secao_livre(t, "instrumentos")),
        ("instrumentos", "ferramentas"): n(secao_livre(t, "ferramentas")),
    }


def _compacto(texto):
    """O texto sem escape, ênfase nem diferença de espaço: a base da comparação de prosa."""
    return re.sub(r"\s+", " ", desescapa(texto).replace("*", "").replace("`", "")).strip()


def _cadeias(valor):
    if isinstance(valor, str):
        yield valor
    elif isinstance(valor, dict):
        for v in valor.values():
            yield from _cadeias(v)
    elif isinstance(valor, list):
        for v in valor:
            yield from _cadeias(v)


def cobertura_de_texto(markdown, dados, ignoradas=()):
    """A prosa que nenhum leitor extrai (finalidade, uso, justificativa, procedimentos,
    instrumentos, ferramentas) não tem estrutura lida para comparar. Duas conferências do
    texto, uma em cada sentido: toda cadeia escrita no TOML existe no Markdown; toda célula de
    tabela do Markdown com 12 caracteres ou mais existe numa cadeia do TOML. Cobre o texto que
    se altera ou se perde, não a célula que trocou de coluna."""
    problemas = []
    fonte = _compacto(markdown)
    marcadores = {G.SEM_EQUIVALENTE, G.A_DEFINIR}
    todas = [_compacto(x) for d in dados.values() for x in _cadeias(d) if x not in marcadores]
    for chave, d in dados.items():
        for x in _cadeias(d):
            if x not in marcadores and _compacto(x) and _compacto(x) not in fonte:
                problemas.append(f"{chave}: texto do TOML que o Markdown não traz: "
                                 f"{_compacto(x)[:70]!r}")
    junto = "\n".join(todas)
    elementos = set(todas)
    ignoradas = {_compacto(x) for x in ignoradas}
    linhas = markdown.splitlines()
    for k, linha in enumerate(linhas):
        if not linha.lstrip().startswith("|"):
            continue
        proxima = celulas(linhas[k + 1]) if k + 1 < len(linhas) else []
        if proxima and all(re.fullmatch(r":?-+:?", c) for c in proxima):
            continue                                    # cabeçalho: nome de coluna, não dado
        for celula in celulas(linha):
            c = _compacto(celula)
            if celula.strip().startswith("*") and celula.strip().endswith("*"):
                continue                                # rótulo de linha do quadro: nome de campo
            # Célula de lista (quadro, idiomas, facetas): cada elemento é um item do TOML.
            if c in ignoradas:
                continue
            if len(c) >= 12 and not re.fullmatch(r":?-+:?", c) and c not in junto \
                    and not all(x in elementos for x in re.split(r"\s*,\s*", c)):
                problemas.append(f"célula do Markdown ausente do TOML: {c[:70]!r}")
    return problemas


def prova(cfg, markdown):
    """(textos, dados, problemas): os oito textos TOML, o dado escrito em cada um e a lista de
    problemas da prova. Vazia, a prova passou."""
    problemas = []
    dados = {c: CONVERSORES[c](markdown) for c in G.CHAVES_PROTOCOLO}
    textos = {c: T.documento(dados[c]) for c in G.CHAVES_PROTOCOLO}
    for c in G.CHAVES_PROTOCOLO:
        if tomllib.loads(textos[c]) != dados[c]:
            problemas.append(f"{c}: o TOML escrito, relido, não devolve o dado escrito")
    # contagem de linhas por tabela
    for (c, tabela_), esperado in linhas_do_markdown(markdown).items():
        lido = len(dados[c].get(tabela_, []))
        if lido != esperado:
            problemas.append(f"{c}.{tabela_}: {esperado} linhas no Markdown, {lido} no TOML")
    problemas += cobertura_de_texto(markdown, dados, descartadas(markdown))
    # leituras
    base = Contexto(cfg, texto=markdown)
    novo = Contexto(cfg, arquivos=textos)
    try:
        d_md = L.analisa(base)
    except Exception as e:                                              # noqa: BLE001
        return textos, dados, problemas + [f"leitor Markdown reprovou: {e}"]
    try:
        d_toml = P.analisa(novo)
    except Exception as e:                                              # noqa: BLE001
        return textos, dados, problemas + [f"leitor TOML reprovou: {e}"]
    # A única normalização da prova: o rótulo "Via de acesso:" que abria a frase no Markdown
    # passa a ser o nome do campo `via_de_acesso`; o texto que vem depois tem de ser o mesmo.
    d_md["fontes"]["via_de_acesso"] = ROTULO_VIA.sub("", d_md["fontes"]["via_de_acesso"])
    for caminho, x, y in diferencas(d_md, d_toml):
        problemas.append(f"leitura difere em {caminho}: Markdown {str(x)[:90]!r}, "
                         f"TOML {str(y)[:90]!r}")
    return textos, dados, problemas


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--markdown", required=True, help="protocolo de busca em Markdown")
    ap.add_argument("--gravar", action="store_true",
                    help="grava os oito arquivos se a prova passar (padrão: ensaio)")
    a = ap.parse_args()
    markdown = pathlib.Path(a.markdown).read_text(encoding="utf-8")
    with open(C.RAIZ / C.NOME, "rb") as fh:
        cfg = C.Configuracao(tomllib.load(fh))
    textos, dados, problemas = prova(cfg, markdown)
    print(f"Protocolo em Markdown: {a.markdown} ({len(markdown.splitlines())} linhas)")
    for c, t in textos.items():
        print(f"  {C.RAIZ / cfg.valor('protocolo.' + c)}: {len(t.splitlines())} linhas")
    if problemas:
        print(f"\nPROVA REPROVADA: {len(problemas)} diferença(s). Nada foi gravado.")
        for p in problemas:
            print(f"  - {p}")
        return 1
    fora = descartadas(markdown)
    if fora:
        print(f"Descartado por decisão: {len(fora)} célula(s) das colunas "
              f"{sorted(c for _, c in DESCARTADAS)} ({sorted(set(fora))}).")
    print("\nProva de equivalência: as duas leituras são iguais, campo a campo "
          "(menos `locais`); as contagens por tabela conferem.")
    if not a.gravar:
        print("Ensaio: nada foi gravado.")
        return 0
    for c, t in textos.items():
        alvo = cfg.caminho(f"protocolo.{c}")
        alvo.write_text(t, encoding="utf-8")
        print(f"  gravado {C.relativo(alvo)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
