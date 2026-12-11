"""Conferência da coerência interna do protocolo, da fonte de cada procedimento de busca e
do procedimento gravado.

A conferência verifica a coerência do documento, não valores esperados. Protocolo fora da
gramática não chega aqui como problema: a leitura levanta ProtocoloInvalido, que sobe até o
ponto de entrada com o código PROTOCOLO_ILEGIVEL. Fonte de procedimento fora da gramática
reprova só a sua base, como problema de código PROTOCOLO_ILEGIVEL; as demais bases seguem
conferidas. O procedimento gravado é saída: confere-se por igualdade com a geração.
"""

import functools
import pathlib
import re

from . import config as _config
from .dominio.controle_terminologico import (LINHAS, LINHAS_CT, R_DESCRITORES,
                                             R_RELACIONADOS, SEM_EQUIVALENTE,
                                             lingua_nativa)
from .dominio.criterios import COLUNA_JUSTIFICATIVA
from .dominio.expressoes import PAPEL_EXECUTADA
from . import adaptadores as AD
from . import achados as A
from .achados import Problema, Relato
from .cobertura import (cobertura_por_faceta, listas_a_mao, cobertura_base, maior_consulta,
                        subsumidos_na_base)
from .erros import DadosInvalidos, ProtocoloInvalido, Uso
from .adaptadores import da_base
from .dominio.termos import le_excecoes, orfas, relatos_de_contagem
from .geracao import candidatos, problemas_atribuicao, problemas_str
from .dominio.sementes import confere_referencia_curta, referencia_curta_sugerida
from .markdown import normaliza, normaliza_termo
from .saida import Saida, mais_grave


class Resultado(list):
    """Lista de problemas; vazia = documento coerente. `codigo`: o mais grave."""

    @property
    def codigo(self):
        return mais_grave(*(p.codigo for p in self)) if self else Saida.OK


def coerencia_expressoes(d):
    """Relações entre as expressões, sem valor esperado: âncoras e executada."""
    problemas = []
    p = d["papeis"]
    comp, exec_ = d["expressoes"], p[PAPEL_EXECUTADA]
    existentes = {s["id"] for s in d["strings"].values()}
    if p["ancoras_sem_string"]:
        return [f"âncoras {p['ancoras_sem_string']} não são facetas com string no protocolo"]
    ancora = p["ancoras"]

    for ident, grupos in sorted(comp.items()):
        fora = sorted({x for g in grupos for x in g} - existentes)
        if fora:
            problemas.append(f"{ident}: composição cita string inexistente {fora}")
        for g in ancora:
            if g not in grupos:
                problemas.append(f"{ident}: falta a âncora obrigatória {g[0]}")
    # A expressão de controle ser a conjunção das âncoras é garantido pela identificação (leitura).
    resto = [g for g in comp.get(exec_, []) if g not in ancora]
    especificas = p["especificas"]
    uniao = sorted(set(especificas.values()))
    if len(resto) != 1 or not uniao or sorted(resto[0]) != uniao:
        problemas.append(f"a executada {exec_} não é a união das específicas "
                         f"{sorted(especificas)}: além das âncoras tem {resto}, "
                         f"esperado [{uniao}]")
    return problemas


def problemas_bases(ctx, d, igualdade=True):
    """Problemas de cada base, isolados: fonte ilegível reprova só a sua base. Com
    `igualdade`, o procedimento gravado que difere da geração também reprova a base."""
    from .adaptadores import problemas_igualdade                  # noqa: PLC0415
    try:
        excecoes = le_excecoes(ctx)
    except ProtocoloInvalido as e:
        return [Problema(str(e), e.codigo)]
    problemas = []
    for b in d["bases"]:
        sigla = b["sigla"]
        try:
            base = da_base(ctx, d, sigla).derivado
            comp = base["comp"]
            if comp.indecidiveis:
                problemas.append(Problema(
                    f"{sigla}: flexão indecidível, sem exceção declarada — " + "; ".join(
                        f"{e.termo!r} ({e.idioma}): {e.motivo}" for e in comp.indecidiveis)))
            problemas += [Problema(f"{sigla}: {p}", tipo=getattr(p, "tipo", None), sigla=sigla)
                          for p in cobertura_base(base, d, excecoes)]
        except ProtocoloInvalido as e:
            problemas.append(Problema(f"{sigla}: {e}", e.codigo))
        except Exception as e:                                      # noqa: BLE001
            from .erros import Reprovado                            # noqa: PLC0415
            if not isinstance(e, Reprovado):
                raise
            problemas.append(Problema(str(e)))
    if igualdade:
        problemas += [Problema(f"{s}: {x}", tipo=A.PROCEDIMENTO_DIFERENTE, sigla=s)
                      for s, x in problemas_igualdade(ctx, d)]
    return problemas


_ARQUIVO_DO_REGISTRO = {"consultas": "registro de consultas (`[execucao] consultas`)",
                        "termos": "arquivo de termos (`[protocolo] termos`)"}


def problemas_sincronia(d, tabelas, ausente=False):
    """Os dois arquivos (registro de consultas e arquivo de termos) têm, em disco, exatamente
    uma tabela por termo do quadro: nomeia cada termo do quadro ausente de um deles e cada
    tabela sem termo no quadro. Os arquivos se sincronizam, sem busca, por `termos validar
    --gravar`; a busca efetiva é de `termos buscar --gravar`. Registro ausente é um problema
    só."""
    from .termos.registro import chave, chave_de, diferenca         # noqa: PLC0415
    cmd = ("python3 -m rsl termos validar --gravar (sincroniza, sem busca; a busca efetiva é "
           "python3 -m rsl termos buscar --gravar)")
    if ausente:
        return [f"registro das consultas e arquivo de termos ausentes — rode  {cmd}"]
    ausentes, excedentes = diferenca(d, tabelas)
    em = {chave_de(t): t.get("_em") for t in tabelas or []}
    saida = []
    for fid, idioma, t in ausentes:
        faltam = sorted({"consultas", "termos"} - (em.get(chave(fid, idioma, t)) or set()))
        onde = " e ".join(_ARQUIVO_DO_REGISTRO[x] for x in faltam)
        saida.append(f"registro dessincronizado: termo do quadro {t!r} ({fid}, {idioma}) "
                     f"ausente do {onde} — rode  {cmd}")
    saida += [f"registro dessincronizado: tabela de {t!r} ({fid}, {idioma}) sem termo no "
              f"quadro — rode  {cmd}" for fid, idioma, t in excedentes]
    return saida


def problemas_equivale(d, tabelas):
    """`equivale` do arquivo de termos: cada termo citado, na forma `"<termo> (<idioma>)"`,
    é termo do quadro, da mesma faceta e em idioma diferente do da tabela. Termo ausente do
    quadro, de outra faceta ou no mesmo idioma reprova, nomeando a tabela e o termo citado. A
    equivalência é declaração do pesquisador: não precisa ser recíproca."""
    import re                                                      # noqa: PLC0415
    forma = re.compile(r"^(.*\S)\s*\(([^()]+)\)$")
    por_faceta = {f["id"]: {(i, normaliza_termo(t)) for i in d["idiomas"]
                            for t in f["termos"][i]} for f in d["tabelas"]}
    todos = {(i, normaliza_termo(t)): f["id"] for f in d["tabelas"] for i in d["idiomas"]
             for t in f["termos"][i]}
    saida = []
    for t in tabelas or []:
        for citado in t.get("equivale", []):
            onde = f"{t['termo_informado']!r} ({t['faceta']}, {t['idioma']})"
            m = forma.match(citado.strip())
            if not m:
                saida.append(f"`equivale` de {onde}: {citado!r} fora da forma "
                             f"`<termo> (<idioma>)`")
                continue
            termo, idioma = m.group(1).strip(), m.group(2).strip()
            chave = (idioma, normaliza_termo(termo))
            if idioma == t["idioma"]:
                saida.append(f"`equivale` de {onde}: {citado!r} está no mesmo idioma; a "
                             f"equivalência é entre idiomas")
            elif chave not in por_faceta.get(t["faceta"], set()):
                outra = todos.get(chave)
                saida.append(f"`equivale` de {onde}: {citado!r} não é termo do quadro da "
                             f"{t['faceta']}" + (f" (está na {outra})" if outra else ""))
    return saida


def problemas_classificacao(ctx, d):
    """A linha de cada termo do QT confere com a recomendação e o aceite do ReT
    (`termos/decisao.py`), a forma não se duplica no QT e o registro da validação está
    sincronizado com o quadro.

    A repetição na mesma célula e entre as três linhas do mesmo QT e idioma reprova, na
    comparação por `normaliza_termo`; a duplicata entre células e entre idiomas reprova pela
    comparação de `problemas_duplicata`. A classificação é híbrida: só "Descritores
    correspondentes" é estrita, porque é a única linha que afirma autoridade — termo nela sem
    `aceite_ReT = true` + `descritor` reprova, e termo com `true` + `descritor` fora dela
    também. A divergência em "Termo livre" e em "Termos sinônimos ou relacionados" é
    editorial e vai ao relato, sem reprovar. Registro ilegível ou com valor fora do domínio
    não é ausente: DADOS.
    """
    from .termos.decisao import registro
    saida = problemas_repeticao(d) + problemas_duplicata(d)
    try:
        tabelas = registro(ctx)
    except DadosInvalidos as e:
        return saida + [Problema(str(e), Saida.DADOS)]
    saida += [Problema(x) for x in problemas_sincronia(d, tabelas, tabelas is None)]
    saida += [Problema(x) for x in problemas_equivale(d, tabelas)]
    if validacao_completa(d, tabelas):
        saida += [Problema(x, tipo=A.CLASSIFICACAO) for x in divergencias_estritas(d, tabelas)]
    return saida


def problemas_repeticao(d):
    """A parte de `problemas_classificacao` que depende só do quadro: repetição na mesma
    célula e entre as três linhas do mesmo QT e idioma, comparada por `normaliza_termo`."""
    from .termos.decisao import ROTULO
    saida = []
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            onde = {}
            for c in LINHAS:
                vistos = {}
                for termo in f["linhas"][i][c]:
                    k = normaliza_termo(termo)
                    if k in vistos:
                        saida.append(Problema(
                            f"faceta {f['id']} {i}: {termo!r} repetido na linha "
                            f"{ROTULO[c]!r} do {f['ct']} (já consta como {vistos[k]!r}); "
                            f"cada termo aparece uma única vez na célula"))
                    else:
                        vistos[k] = termo
                    onde.setdefault(k, (termo, []))
                    if c not in onde[k][1]:
                        onde[k][1].append(c)
            for termo, cs in onde.values():
                if len(cs) > 1:
                    saida.append(Problema(
                        f"faceta {f['id']} {i}: {termo!r} em mais de uma linha do "
                        f"{f['ct']} ({', '.join(repr(ROTULO[c]) for c in cs)}); cada termo "
                        f"tem uma única linha"))
    return saida


MARCA_DUPLICATA = "duplicata no QT"


def mesma_forma(termo_a, idioma_a, termo_b, idioma_b):
    """A mesma forma em duas ocorrências do QT: dentro do mesmo idioma, a comparação é a de
    `normaliza_termo` (caixa e acento removidos, hífen preservado); entre idiomas, a de `grafia_entre_idiomas`
    (acento preservado: `taxonomia` pt e `taxonomía` es são formas distintas). Nomeada para
    que o autoteste a troque e prove que o caso falharia com a comparação errada."""
    if idioma_a == idioma_b:
        return normaliza_termo(termo_a) == normaliza_termo(termo_b)
    return grafia_entre_idiomas(termo_a) == grafia_entre_idiomas(termo_b)


def grupos_duplicata(ocorrencias, prioridade, nativa=None):
    """[(sobrevivente, [retiradas])] das ocorrências duplicadas de um QT, cada ocorrência
    como (idioma, linha, termo). O agrupamento é **par a par**: a ocorrência que não é a
    mesma forma de nenhuma já sobrevivente sobrevive; a que é a mesma forma de uma sobrevivente
    é retirada, atribuída à primeira delas. Uma ocorrência intermediária não une duas
    formas distintas que só ela liga (cadeia): `taxonomia` pt, `taxonomia` es e `taxonomía`
    es têm duplicata entre as duas primeiras, mas a ponta acentuada difere da não acentuada
    em outro idioma e sobrevive. A ordem de preferência é `prioridade[linha]`, depois o
    idioma nativo (`nativa`), depois a posição na lista (a primeira ocorrência). Usada pela
    detecção (`problemas_duplicata`) e pela remoção (`termos.quadro._retiradas`), para que as
    duas não divirjam."""
    ordem = sorted(range(len(ocorrencias)),
                   key=lambda k: (prioridade[ocorrencias[k][1]],
                                  0 if ocorrencias[k][0] == nativa else 1, k))
    sobreviventes, retiradas = [], {}
    for k in ordem:
        idioma, _, termo = ocorrencias[k]
        conflito = next((s for s in sobreviventes
                         if mesma_forma(termo, idioma, ocorrencias[s][2], ocorrencias[s][0])),
                        None)
        if conflito is None:
            sobreviventes.append(k)
            retiradas[k] = []
        else:
            retiradas[conflito].append(k)
    return [(ocorrencias[s], [ocorrencias[r] for r in rs])
            for s, rs in retiradas.items() if rs]


def problemas_duplicata(d):
    """A mesma forma em mais de uma ocorrência do mesmo QT: reprova, nomeando o QT, a forma e
    as células. A repetição dentro da mesma célula é de `problemas_repeticao`; aqui entram as
    ocorrências em células diferentes, no mesmo idioma (`normaliza_termo`) ou em idiomas
    diferentes (`grafia_entre_idiomas`). O agrupamento é o de `grupos_duplicata` (par a
    par)."""
    from .termos.decisao import ROTULO                              # noqa: PLC0415
    from .termos.quadro import PRIORIDADE_LINHA                     # noqa: PLC0415
    saida = []
    for f in d["tabelas"]:
        ocorrencias = [(i, c, termo) for i in d["idiomas"] for c in LINHAS
                       for termo in f["linhas"][i][c]]
        if len(ocorrencias) < 2:
            continue
        for sobrevive, retiradas in grupos_duplicata(
                ocorrencias, PRIORIDADE_LINHA, lingua_nativa(d["idiomas"])):
            grupo = [sobrevive] + retiradas
            if len({(i, c) for i, c, _ in grupo}) < 2:
                continue                    # repetição na mesma célula: outra reprovação
            detalhe = "; ".join(f"{i} {ROTULO[c]!r} {termo!r}" for i, c, termo in grupo)
            saida.append(Problema(
                f"{MARCA_DUPLICATA}: faceta {f['id']} ({f['ct']}): a forma {sobrevive[2]!r} "
                f"aparece mais de uma vez — {detalhe}; a mesma forma consta uma única vez do "
                f"QT"))
    return saida


def validacao_completa(d, tabelas):
    """A tabela de controle terminológico está toda validada: há registro e todo termo do
    quadro tem decisão do ReT (`aceite_ReT`, true ou false). Só então a linha esperada em
    "Descritores correspondentes" é cobrada com reprovação; antes, a divergência é relatada
    (decisão do pesquisador, 2026-11-30). As ações pendentes não entram na condição: aplicá-las
    é o que a cobrança exige depois."""
    from .termos.decisao import sem_aceite                          # noqa: PLC0415
    return tabelas is not None and not sem_aceite(d, tabelas)


def divergencias_estritas(d, tabelas):
    """[texto] das divergências da linha estrita: termo em "Descritores correspondentes"
    sem `aceite_ReT = true` + `descritor`, e termo com `true` + `descritor` fora dela."""
    from .termos.decisao import ROTULO, esperada, linhas_esperadas
    origem = "pelo registro da validação" if tabelas is not None else \
        "sem registro da validação, sem linha esperada"
    mapa = linhas_esperadas(d, tabelas)
    saida = []
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            for c in LINHAS:
                for termo in f["linhas"][i][c]:
                    e = esperada(mapa, f["id"], i, termo)
                    if c == R_DESCRITORES.interno:
                        if e == R_DESCRITORES.interno:
                            continue
                        motivo = ("não há `aceite_ReT = true` + `descritor` para o termo"
                                  if e is None
                                  else f"a linha esperada é {ROTULO[e]!r}")
                        saida.append(f"faceta {f['id']} {i}: {termo!r} na linha "
                                     f"{ROTULO[c]!r} do {f['ct']}; {motivo} ({origem})")
                    elif e == R_DESCRITORES.interno:
                        saida.append(f"faceta {f['id']} {i}: {termo!r} na linha "
                                     f"{ROTULO[c]!r} do {f['ct']}; a linha esperada é "
                                     f"{ROTULO[e]!r} ({origem})")
    return saida


def problemas_documentos(cfg, ligada=True):
    """Chave de `[documentos]` que aponta arquivo ou pasta ausente, nomeando a chave e o
    caminho. É o que impede a renomeação de um documento de deixar a chave órfã em silêncio,
    inclusive a dos documentos que nenhum subcomando lê. O protocolo de busca fica fora: a
    carga da configuração já o recusa (`config.NA_CARGA`). As chaves com marcador (`{sigla}`)
    são padrão de caminho, e não um arquivo: a falta do arquivo de uma base reprova aquela
    base, na conferência do procedimento e da fonte. `ligada=False` desliga a regra (para o
    autoteste provar que o caso falha sem ela)."""
    if not ligada:
        return []
    return [Problema(motivo) for chave in _config.documentos()
            if chave not in _config.NA_CARGA and (motivo := _config.ausente(cfg, chave))]


def problemas_protocolo_legivel(ctx, ligada=True):
    """O protocolo legível (`[relato] protocolo`) é saída de `protocolo gerar`: o ausente ou o
    que difere da geração a partir dos arquivos de `[protocolo]` reprova, nomeando a chave e o
    comando que o atualiza. `ligada=False` desliga a regra (para o autoteste provar que o caso
    falha sem ela)."""
    from .protocolo_legivel import problema_do_gerado               # noqa: PLC0415
    motivo = problema_do_gerado(ctx, ligada)
    return [Problema(motivo, tipo=A.PROTOCOLO_LEGIVEL_DEFASADO)] if motivo else []


# Fora da conferência de caminho literal: o `.gitignore` e o `config.toml` (onde o caminho se
# escreve) e as changes do OpenSpec, ativas e arquivadas, que planejam a mudança de lugar.
LITERAL_FORA = (".gitignore", "openspec/changes/")


def _ignorados(raiz):
    """Os padrões do `.gitignore` da raiz (sem comentário, linha vazia nem negação)."""
    arq = raiz / ".gitignore"
    if not arq.is_file():
        return []
    linhas = [x.strip() for x in arq.read_text(encoding="utf-8").splitlines()]
    return [x for x in linhas if x and not x.startswith(("#", "!"))]


def _marcas(d=None):
    """{marcador: valores} de `{sigla}`, `{base}` e `{expressao}`: as siglas do protocolo, o
    mesmo em minúsculas para `{base}` e as expressões em minúsculas para `{expressao}`."""
    siglas = [b["sigla"] for b in (d or {}).get("bases", [])]
    return {"sigla": siglas, "base": [x.lower() for x in siglas],
            "expressao": [x.lower() for x in (d or {}).get("expressoes", [])]}


def _formas_do_marcador(marca, marcas):
    """Alternação do marcador na forma do arquivo (`{base}`), na forma de citação (`<base>`) e
    `*`, além do valor expandido para as bases, siglas ou expressões. Sem protocolo lido, só
    as formas do marcador: o valor expandido não existe."""
    valores = list(marcas.get(marca) or [])
    formas = dict.fromkeys([f"<{marca}>", "{" + marca + "}", "*", *valores])
    return "(?:" + "|".join(re.escape(x) for x in formas) + ")"


def _padrao_de_caminho(valor, marcas):
    """Regex de um caminho configurado. O marcador aceita a forma do arquivo, a de citação e
    `*`, de modo que o caminho ainda não resolvido reprove como o resolvido. Caminho sem
    marcador vale literal."""
    saida = []
    for parte in re.split(r"(\{[a-z]+\})", valor):
        marca = re.fullmatch(r"\{([a-z]+)\}", parte)
        if marca and marca.group(1) in marcas:
            saida.append(_formas_do_marcador(marca.group(1), marcas))
        else:
            saida.append(re.escape(parte))
    return r"(?<![\w/.-])" + "".join(saida) + r"(?![\w.-])"


def _ancora_de_caminho(valor):
    """Trecho literal de `valor` antes do primeiro marcador: se não ocorre no texto, o padrão
    não casa. Sem marcador, o caminho inteiro. Serve ao filtro por arquivo."""
    return re.split(r"\{\w+\}", valor, maxsplit=1)[0]


def _padroes_configurados(cfg, d):
    """[(regex, chave na forma do arquivo, False, âncora)] de cada chave de caminho do
    `config.toml`, com o marcador aceito na citação, derivado do esquema, sem lista própria."""
    marcas = _marcas(d)
    saida = []
    for secao in (*_config.ENTIDADES, "temporarios", "saidas"):
        for chave in _config.folhas(secao):
            if chave.endswith(".pasta"):
                continue
            valor = cfg.valor(chave)
            if not isinstance(valor, str):
                continue
            if chave.startswith("saidas."):
                valor = f"{cfg.valor('saidas.pasta')}/{valor}"
            saida.append((_padrao_de_caminho(valor, marcas), _config.rotulo(chave), False,
                          _ancora_de_caminho(valor)))
    return saida


def _padroes_retirados(d):
    """[(regex, chave que substituiu a retirada, True, âncora)] dos caminhos das seções
    retiradas que a configuração já recusa: a chave antiga (`MUDOU`, pontos por barras)
    seguida da base, na forma do marcador ou expandida, e da extensão do arquivo. Sem lista
    própria: só as seções fora do esquema, e só as chaves com substituta nomeada."""
    marcas = _marcas(d)
    formas = _formas_do_marcador("base", marcas)
    saida = []
    for antiga, nova in _config.MUDOU.items():
        if antiga.split(".", 1)[0] in _config.ESQUEMA:
            continue
        prefixo = re.escape(antiga.replace(".", "/"))
        padrao = (r"(?<![\w/.-])" + prefixo + rf"(?:[_-]{formas})?\.[A-Za-z0-9]+"
                  r"(?![\w.-])")
        saida.append((padrao, nova, True, antiga.replace(".", "/")))
    return saida


def arquivos_versionados(raiz=None):
    """Caminhos (relativos à raiz) dos arquivos do repositório: a árvore da raiz, sem `.git` e
    sem o que o `.gitignore` da raiz ignora (padrão por nome ou por pasta, com `*`). Percorre
    o sistema de arquivos, sem subprocesso: o arquivo novo, ainda não adicionado ao git, também
    é conferido."""
    import fnmatch                                                 # noqa: PLC0415
    import os                                                      # noqa: PLC0415
    import re                                                      # noqa: PLC0415
    base = pathlib.Path(raiz) if raiz is not None else _config.RAIZ
    # Cada padrão: (só pasta, casa o caminho inteiro em vez do nome, casamento compilado).
    padroes = []
    for pad in _ignorados(base):
        so_pasta = pad.endswith("/")
        pad = pad.rstrip("/")
        padroes.append((so_pasta, "/" in pad,
                        re.compile(fnmatch.translate(os.path.normcase(pad.lstrip("/")))).match))

    def ignorado(rel, pasta):
        nome = rel.rsplit("/", 1)[-1]
        for so_pasta, inteiro, casa in padroes:
            if so_pasta and not pasta:
                continue
            if casa(os.path.normcase(rel if inteiro else nome)):
                return True
        return False
    saida = []
    raiz_txt = str(base)
    for atual, pastas, nomes in os.walk(raiz_txt):
        relativo = os.path.relpath(atual, raiz_txt).replace(os.sep, "/")
        prefixo = "" if relativo == "." else relativo + "/"
        pastas[:] = sorted(p for p in pastas
                           if p != ".git" and not ignorado(prefixo + p, True))
        saida += [prefixo + n for n in sorted(nomes) if not ignorado(prefixo + n, False)]
    return saida


# {texto de arquivo: {âncora: ocorre no texto}}. A resposta é função só do conteúdo, e o
# autoteste confere o mesmo repositório dezenas de vezes por processo; o texto alterado é outra
# chave. O limite só contém a memória num processo longo.
_OCORRE = {}
_OCORRE_LIMITE = 4096


def _presentes(texto, padroes):
    """Os padrões cuja âncora literal ocorre em `texto`. A âncora (o trecho antes do primeiro
    marcador) é condição necessária de todo casamento: ausente do texto, o padrão não casa."""
    if len(_OCORRE) > _OCORRE_LIMITE:
        _OCORRE.clear()
    ocorre = _OCORRE.setdefault(texto, {})
    presentes = []
    for padrao, rotulo, retirado, ancora in padroes:
        if ancora not in ocorre:
            ocorre[ancora] = ancora in texto
        if ocorre[ancora]:
            presentes.append((padrao, rotulo, retirado))
    return presentes


def problemas_caminho_literal(cfg, d=None, ligada=True, arquivos=None):
    """Arquivo versionado que contém o caminho resolvido de uma chave de caminho do
    `config.toml`, ou o mesmo caminho com marcador (`<base>`, `{base}`, `*`), nomeando
    arquivo, linha e a chave a citar em lugar do caminho. Caminho de seção retirada reprova
    nomeando a chave que a substituiu. O caminho se escreve só no `config.toml`; os demais
    arquivos citam a chave. `arquivos` substitui a lista do git (autoteste). `ligada=False`
    desliga a regra (para o autoteste provar que o caso falha sem ela)."""
    if not ligada:
        return []
    padroes = _padroes_configurados(cfg, d) + _padroes_retirados(d)
    if not padroes:
        return []
    saida = []
    for rel in (arquivos_versionados(cfg.raiz) if arquivos is None else arquivos):
        if rel == cfg.nome or rel == _config.NOME or any(
                rel == f or rel.startswith(f) for f in LITERAL_FORA):
            continue
        arq = cfg.raiz / rel
        try:
            texto = arq.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        presentes = _presentes(texto, padroes)
        if not presentes:
            continue
        for n, linha in enumerate(texto.splitlines(), 1):
            achados = [(m.start(), m.end(), m.group(0), rotulo, retirado)
                       for padrao, rotulo, retirado in presentes
                       for m in re.finditer(padrao, linha)]
            # O mais longo primeiro: o caminho de um arquivo prevalece sobre o da pasta que o
            # contém, e cada ocorrência se relata uma vez.
            escolhidos = []
            for achado in sorted(achados, key=lambda a: -(a[1] - a[0])):
                inicio, fim = achado[0], achado[1]
                if any(inicio < f and fim > i for i, f in escolhidos):
                    continue
                escolhidos.append((inicio, fim))
                _, _, texto_caminho, rotulo, retirado = achado
                origem = ("de seção retirada; citar a chave" if retirado
                          else f"escrito fora do {cfg.nome}; citar a chave")
                saida.append(Problema(
                    f"{rel}:{n}: caminho {texto_caminho!r} {origem} `{rotulo}`"))
    return saida


def fora_da_pasta(ctx, d):
    """[(sigla ou None, caminho)] do que fica fora das pastas das bases: arquivo ou subpasta
    estranha na pasta de uma base (além dos quatro de nome fixo) e, quando o padrão
    `[execucao] buscas` termina na sigla, entrada da pasta das bases que não é pasta de
    uma sigla da tabela de bases. Nomeada para que o autoteste a desligue."""
    saida = []
    for b in d["bases"]:
        bruta = ctx.fonte_bruta(b["sigla"], ctx.config.fonte(b["sigla"]))
        for caminho in (bruta or {}).get("estranhos", []):
            saida.append((b["sigla"], caminho))
    raiz = ctx.config.raiz_das_buscas()
    pasta = ctx.config.raiz / raiz if raiz is not None else None
    if pasta is not None and pasta.is_dir():
        siglas = {b["sigla"] for b in d["bases"]}
        for x in sorted(pasta.iterdir()):
            if not (x.is_dir() and x.name in siglas):
                saida.append((None, ctx.config.relativo(x) + ("/" if x.is_dir() else "")))
    return saida


def problemas_pasta_de_cada_base(ctx, d):
    """A pasta de cada base fechada, como problemas: o estranho reprova só a base."""
    nomes = ", ".join(AD.NOMES_DA_PASTA)
    return [Problema(f"{sigla}: {caminho} na pasta da base, que é fechada: "
                     f"só {nomes}; retirar ou mover o arquivo", sigla=sigla)
            for sigla, caminho in fora_da_pasta(ctx, d) if sigla is not None]


def problemas_pasta_das_bases(ctx, d):
    """A pasta das bases só com pastas de base, como problemas: o estranho reprova o projeto."""
    return [Problema(f"{caminho} na pasta das bases "
                     f"({ctx.config.raiz_das_buscas()}/), que só tem uma pasta por sigla da "
                     f"tabela de bases; não corresponde a base do protocolo")
            for sigla, caminho in fora_da_pasta(ctx, d) if sigla is None]


def problemas_pastas(ctx, d):
    """A pasta de cada base fechada, e a pasta das bases só com pastas de base, como
    problemas: o da base reprova só a base; o da pasta das bases, o projeto."""
    return problemas_pasta_de_cada_base(ctx, d) + problemas_pasta_das_bases(ctx, d)


def _problemas_expressoes(d):
    """Termo da STR fora do QT da faceta e forma da STR divergente da geração, atribuição e
    relações entre as expressões."""
    rotulos = (", ".join(repr(r.texto) for r in LINHAS_CT[:-1]) +
               f" e {LINHAS_CT[-1].texto!r}")
    quadro = {f["id"]: {normaliza_termo(x) for x in candidatos(f, d["idiomas"])}
              for f in d["tabelas"]}
    problemas = []
    for n, s in d["strings"].items():
        for termo in s["termos"]:
            if normaliza_termo(termo) not in quadro[n]:
                problemas.append(f"faceta {n}: termo {termo!r} da string não consta das "
                                 f"linhas {rotulos} do QT da faceta")
    problemas += problemas_str(d)
    problemas += problemas_atribuicao(d)
    problemas += coerencia_expressoes(d)
    return [Problema(x) for x in problemas]


def _problemas_criterios(d):
    """Justificativa vazia e dimensão de critério não declarada."""
    problemas = []
    coluna = COLUNA_JUSTIFICATIVA
    for c in d["criterios"]:
        if not c["justificativa"].strip(" \t-–—"):
            problemas.append(f"critério {c['id']} sem justificativa (coluna "
                             f"'{coluna}' vazia)")
    dimensoes = {c["dimensao"] for c in d["criterios"]}
    for esperada in d["parametros"]["dimensoes_criterio"]["valor"]:
        if esperada not in dimensoes:
            problemas.append(f"critério de {esperada!r} não declarado (dimensões do "
                             f"protocolo: {sorted(dimensoes)})")
    return [Problema(x) for x in problemas]


def _problemas_fontes(d):
    """Ordem de execução contra a numeração das bases."""
    if d["fontes"]["ordem_execucao"] != [b["nome"] for b in d["fontes"]["bases"]]:
        return [Problema(f"ordem de execução {d['fontes']['ordem_execucao']} difere da "
                         f"numeração das bases")]
    return []


def _problemas_questoes(d):
    """Questão geral vazia."""
    return [] if d["questoes"]["questao_principal"] else [Problema("questão geral vazia")]


def _problemas_sementes(d):
    """Título de semente ilegível e referência curta contra o item do Zotero."""
    problemas = []
    for e in d["sementes"]:
        if not e["titulo"] or len(e["titulo"]) < 12:
            problemas.append(f"semente {e['id']}: título não legível ({e['titulo']!r})")
        motivo = confere_referencia_curta(e)
        if motivo:
            problemas.append(f"semente {e['id']}: referencia_curta "
                             f"{e['referencia_curta']!r} não confere com o item do Zotero — "
                             f"{motivo}; forma sugerida: "
                             f"{referencia_curta_sugerida(e['zotero'])!r}")
    return [Problema(x) for x in problemas]


def _problemas_limiar(d):
    """Limiar de recuperação das sementes fora de (0, 1]."""
    if not 0 < d["limiar"] <= 1:
        return [Problema(f"limiar de recuperação das sementes incoerente: {d['limiar']:.0%}")]
    return []


def conferir(ctx):
    """Problemas encontrados (Resultado). ProtocoloInvalido sobe: é outro código."""
    d = ctx.protocolo()
    resultado = Resultado()
    resultado += _problemas_expressoes(d)
    resultado += _problemas_criterios(d)
    resultado += _problemas_fontes(d)
    resultado += _problemas_questoes(d)
    resultado += _problemas_sementes(d)
    resultado += _problemas_limiar(d)
    resultado += problemas_documentos(ctx.config)
    resultado += problemas_protocolo_legivel(ctx)
    resultado += problemas_caminho_literal(ctx.config, d)
    resultado += problemas_classificacao(ctx, d)
    # A forma de cada base é parte da coerência do documento: procedimento de busca ilegível
    # ou fora do protocolo reprova só a sua base, e a pasta da base é fechada.
    resultado += problemas_bases(ctx, d)
    resultado += problemas_pastas(ctx, d)
    # A rubrica e o grafo também são documento do projeto: fora da gramática sobe como
    # PROTOCOLO_ILEGIVEL; semanticamente inválidos reprovam aqui, nomeando o elemento.
    from .avaliacao.rubrica import problemas as problemas_rubrica   # noqa: PLC0415
    resultado += [Problema(p) for p in problemas_rubrica(ctx, d)]
    return resultado



def relatos_classificacao(ctx, d):
    """Divergências editoriais entre a linha do termo e o aceite do ReT: a posição em
    "Termo livre" ou em "Termos sinônimos ou relacionados" é declaração de proveniência e
    não se reprova. Só "Descritores correspondentes" é estrita (`problemas_classificacao`).
    """
    from .termos.decisao import ROTULO, esperada, linhas_esperadas, registro
    try:
        tabelas = registro(ctx)
    except DadosInvalidos:
        return []                       # já reprovado em problemas_classificacao (DADOS)
    from .termos.decisao import aceitos_sem_recomendacao            # noqa: PLC0415
    mapa = linhas_esperadas(d, tabelas)
    aceitos = aceitos_sem_recomendacao(tabelas)
    saida = []
    if not validacao_completa(d, tabelas):
        from .termos.decisao import sem_aceite                      # noqa: PLC0415
        falta = ("sem registro da validação" if tabelas is None
                 else f"{len(sem_aceite(d, tabelas))} termo(s) sem aceite do ReT")
        saida += [f"{x} — validação incompleta ({falta}): passa a reprovar quando todo termo "
                  f"do quadro tiver aceite" for x in divergencias_estritas(d, tabelas)]
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            for c in LINHAS:
                for termo in f["linhas"][i][c]:
                    e = esperada(mapa, f["id"], i, termo)
                    if c == R_DESCRITORES.interno or e == R_DESCRITORES.interno:
                        continue                    # divergência estrita, tratada acima
                    if e == R_RELACIONADOS.interno and c != R_RELACIONADOS.interno:
                        saida.append(
                            f"faceta {f['id']} {i}: {termo!r} em {ROTULO[c]!r} do {f['ct']}; "
                            f"o aceite `true` + `sinônimo` recomenda {ROTULO[e]!r} — posição "
                            f"editorial, não reprova")
                    elif (c == R_RELACIONADOS.interno and e is None
                          and (f["id"], i, normaliza_termo(termo)) not in aceitos):
                        saida.append(
                            f"faceta {f['id']} {i}: {termo!r} em {ROTULO[c]!r} do {f['ct']}; "
                            f"não há `true` + `sinônimo` — a posição é editorial e a linha fica "
                            f"a decidir pelo ReT, sem reprovar")
    return [Relato(x, A.CLASSIFICACAO) for x in saida]


@functools.lru_cache(maxsize=65536)
def grafia_entre_idiomas(termo):
    """A chave da comparação entre idiomas: caixa baixa e pontuação e espaços reduzidos a um
    espaço, **com** os acentos. Entre línguas, o acento distingue a forma (`taxonomia` pt e
    `taxonomía` es são formas diferentes), por decisão do pesquisador (2026-12-01). O hífen
    interno também é preservado: o termo com hífen é um termo único (2026-12-07). Nomeada
    para que o autoteste a troque e prove que o caso falharia."""
    import re                                                       # noqa: PLC0415
    import unicodedata                                              # noqa: PLC0415
    t = unicodedata.normalize("NFC", (termo or "").lower())
    t = re.sub(r"[^\w-]+", " ", t)
    t = re.sub(r"(?<!\w)-+|-+(?!\w)", " ", t)
    return re.sub(r" +", " ", t).strip()


def grupos_forma_entre_idiomas(d):
    """[(faceta, forma, ocorrências)] de cada forma que aparece em linhas diferentes entre
    idiomas do mesmo QT, comparada pela grafia com os acentos (`grafia_entre_idiomas`). Cada
    ocorrência é (idioma, linha interna, termo). Conferência lexical: não pareia formas
    diferentes do mesmo conceito."""
    saida = []
    for f in d["tabelas"]:
        por_forma = {}
        for i in d["idiomas"]:
            for c in LINHAS:
                for termo in f["linhas"][i][c]:
                    por_forma.setdefault(grafia_entre_idiomas(termo), []).append((i, c, termo))
        for forma, ocorrencias in sorted(por_forma.items()):
            if len({i for i, _, _ in ocorrencias}) < 2:
                continue
            if len({c for _, c, _ in ocorrencias}) < 2:
                continue
            saida.append((f, forma, ocorrencias))
    return saida


def formas_entre_idiomas(d):
    """[texto] de cada forma que aparece em linhas diferentes entre idiomas do mesmo QT,
    comparada pela grafia com os acentos (`grafia_entre_idiomas`). Conferência lexical: não
    pareia formas diferentes do mesmo conceito."""
    from .termos.decisao import ROTULO                            # noqa: PLC0415
    return [f"{f['ct']}: a forma {forma!r} aparece em linhas diferentes entre idiomas — "
            + "; ".join(f"{i} {ROTULO[c]!r} {termo!r}" for i, c, termo in ocorrencias)
            for f, forma, ocorrencias in grupos_forma_entre_idiomas(d)]


LIMITE_LEXICAL = ("A conferência entre idiomas é LEXICAL: compara a forma, com os acentos (a "
                  "grafia com acento diferente é outra forma), e não pareia formas diferentes "
                  "que designem o mesmo conceito.")


def relatos_estruturais(d):
    """Contagem por faceta e idioma e formas normalizadas em linhas diferentes entre
    idiomas do mesmo QT. É conferência lexical, e a saída declara esse limite."""
    from .termos.decisao import ROTULO                            # noqa: PLC0415
    saida = []
    for f in d["tabelas"]:
        for i in d["idiomas"]:
            contagem = ", ".join(f"{ROTULO[c]} {len(f['linhas'][i][c])}" for c in LINHAS)
            # A célula com o marcador "sem equivalente" não tem termo, mas não é vazia: é
            # decisão do ReT, contada à parte.
            marcadas = f["sem_equivalente"][i]
            vazias = [ROTULO[c] for c in LINHAS if not f["linhas"][i][c] and c not in marcadas]
            extra = f"; células vazias: {', '.join(vazias)}" if vazias else ""
            if marcadas:
                extra += (f"; células sem equivalente ({SEM_EQUIVALENTE}): "
                          f"{', '.join(ROTULO[c] for c in LINHAS if c in marcadas)}")
            saida.append(f"{f['ct']} {i}: {contagem}{extra}")
    saida += formas_entre_idiomas(d)
    saida.append(LIMITE_LEXICAL)
    return [Relato(x, A.ESTRUTURA) for x in saida]


def _derivadas(ctx, d):
    """{sigla: derivado} das bases legíveis; a ilegível fica de fora (já reprova)."""
    derivadas = {}
    for b in d["bases"]:
        try:
            derivadas[b["sigla"]] = da_base(ctx, d, b["sigla"]).derivado
        except Exception:                                           # noqa: BLE001
            continue
    return derivadas


def relatos_protocolo(ctx, d, estrutural=True):
    """Achados do protocolo que não reprovam: divergências editoriais da classificação,
    contagem e formas entre idiomas do QT, exceções de flexão órfãs e contagens redundantes.
    `estrutural=False` desliga só a conferência entre idiomas, para o autoteste provar que o
    caso falharia sem ela."""
    saida = relatos_classificacao(ctx, d)
    if estrutural:
        saida += relatos_estruturais(d)
    try:
        excecoes = le_excecoes(ctx)
    except ProtocoloInvalido:
        excecoes = {}
    derivadas = _derivadas(ctx, d)
    a_mao = {t for base in derivadas.values() for _, _, termos in listas_a_mao(base)
             for t in termos}
    for termo, idioma in orfas(excecoes, d, a_mao):
        saida.append(Relato(f"exceção de flexão órfã: {termo!r} ({idioma}) não está em "
                            f"nenhuma STR nem em subconjunto ou forma curada de base alguma",
                            A.FLEXAO_ORFA))
    try:
        for tipo, texto in relatos_de_contagem(ctx, d):
            saida.append(Relato(
                texto, A.CONTAGEM_REDUNDANTE if tipo == "redundante" else A.PALAVRA_CANDIDATA))
    except ProtocoloInvalido:
        pass                              # já reprovado: o arquivo de termos é ilegível
    return saida


def relatos_bases(ctx, d):
    """Achados de cada base que não reprovam: subsumidos usados nos blocos, a maior consulta
    da base sem teto de caracteres, a cobertura por faceta e as sondagens sem elemento."""
    try:
        excecoes = le_excecoes(ctx)
    except ProtocoloInvalido:
        excecoes = {}
    derivadas = _derivadas(ctx, d)
    saida = []
    for b in d["bases"]:
        sigla = b["sigla"]
        base = derivadas.get(sigla)
        if base is None:
            continue
        for fid, sid, termo, por in subsumidos_na_base(base, d):
            saida.append(Relato(f"{sigla}: {sid} ({fid}): {termo!r} subsumido por {por!r} da "
                                f"STR", A.SUBSUMIDO, sigla))
        maior = maior_consulta(base)
        if base["declaracao"].get("teto") is None and maior:
            n, ident, rotulo = maior
            saida.append(Relato(f"{sigla}: teto de caracteres {AD.TETO_NENHUM!r}; a maior "
                                f"consulta executável tem {n} caracteres ({ident}, "
                                f"{rotulo[:50]!r})", A.TETO, sigla))
        for fid, c in cobertura_por_faceta(base, d, excecoes).items():
            classes = "; ".join(f"{classe} {v['cobertos']}/{v['esperados']}"
                                for classe, v in c["classes"].items() if v["esperados"])
            saida.append(Relato(
                f"{sigla}: cobertura de {fid} — STR visual {c['cobertos']}/"
                f"{c['esperados']} termos, {c['por_radical']} por radical, "
                f"{c['declarados']} declarados, {c['descobertos']} descobertos; "
                f"classes: {classes} (medida, não recall)", A.COBERTURA, sigla))
        for sd, s in sorted(base["fonte"]["sondagens"].items()):
            if not s["elementos"]:
                saida.append(Relato(f"{sigla}: sondagem {sd} sem elemento",
                                    A.SONDAGEM_SEM_ELEMENTO, sigla))
    return saida


def relatos(ctx, d, estrutural=True):
    """Todos os achados que não reprovam: os do protocolo e os de cada base."""
    return relatos_protocolo(ctx, d, estrutural) + relatos_bases(ctx, d)


def imprime_relatos(ctx):
    try:
        linhas_ = relatos(ctx, ctx.protocolo())
    except ProtocoloInvalido:
        return
    if linhas_:
        print("RELATOS (não reprovam):")
        for x in linhas_:
            print("  -", x)
        A.imprime_orientacao(linhas_, ctx.config)
        print()


def imprime_problemas(problemas, cfg):
    print("PROBLEMAS:")
    for p in problemas:
        print("  -", p)
    A.imprime_orientacao(problemas, cfg)


def cmd_conferir(ctx, a=None):
    from .relatorio import relatorio                                # noqa: PLC0415
    resultado = conferir(ctx)
    imprime_relatos(ctx)
    if resultado:
        imprime_problemas(resultado, ctx.config)
        return resultado.codigo
    print("Documento na forma esperada.\n")
    print(relatorio(ctx, ctx.protocolo()))
    return Saida.OK


# ------------------------------------------------------------------ comandos repartidos
ATRIBUTOS_PROTOCOLO = ("termos_atributo", "expressoes_atributo", "criterios", "fontes",
                       "questoes", "sementes_atributo")


def _atributo(a, nomes):
    """A chave do atributo escolhido, ou None."""
    return next((n for n in nomes if a is not None and getattr(a, n, False)), None)


def _json_problemas(resultado, relatos_=(), codigo=None):
    """Imprime problemas, relatos e código como um documento JSON."""
    import json                                                    # noqa: PLC0415
    codigo = resultado.codigo if codigo is None else codigo
    print(json.dumps({"problemas": [str(p) for p in resultado],
                      "relatos": [str(r) for r in relatos_],
                      "codigo": int(codigo)}, ensure_ascii=False, indent=2))


def _imprime_relatos(relatos_):
    if not relatos_:
        return
    print("RELATOS (não reprovam):")
    for x in relatos_:
        print("  -", x)
    print()


def cmd_validar_protocolo(ctx, a=None):
    """`protocolo validar [--termos|--expressoes|--criterios|--fontes|--questoes|
    --sementes]`: sem atributo, todas as conferências do protocolo e o relatório descritivo;
    com o atributo, só as do componente."""
    from .relatorio import relatorio                                # noqa: PLC0415
    d = ctx.protocolo()
    atributo = _atributo(a, ATRIBUTOS_PROTOCOLO)
    resultado, relatos_ = Resultado(), []
    if atributo in (None, "expressoes_atributo"):
        resultado += _problemas_expressoes(d)
    if atributo in (None, "termos_atributo"):
        resultado += problemas_classificacao(ctx, d)
        relatos_ += relatos_protocolo(ctx, d)
    if atributo in (None, "criterios"):
        resultado += _problemas_criterios(d)
    if atributo in (None, "fontes"):
        resultado += _problemas_fontes(d)
    if atributo in (None, "questoes"):
        resultado += _problemas_questoes(d)
    if atributo in (None, "sementes_atributo"):
        resultado += _problemas_sementes(d)
    if atributo is None:
        resultado += problemas_protocolo_legivel(ctx)
    if getattr(a, "json", False):
        _json_problemas(resultado, relatos_)
        return resultado.codigo
    _imprime_relatos(relatos_)
    if resultado:
        imprime_problemas(resultado, ctx.config)
        return resultado.codigo
    if atributo is None:
        print("Documento na forma esperada.\n")
        print(relatorio(ctx, d))
    else:
        print("Componente do protocolo na forma esperada.")
    return Saida.OK


def _so_a_base(d, base):
    """O documento restrito à base `base`; USO quando ela não consta da tabela."""
    if base is None:
        return d
    siglas = [b["sigla"] for b in d["bases"]]
    if base not in siglas:
        raise Uso(f"base {base!r} não consta da tabela de bases do protocolo ({siglas})")
    d2 = dict(d)
    d2["bases"] = [b for b in d["bases"] if b["sigla"] == base]
    return d2


def cmd_validar_buscas(ctx, a=None):
    """`buscas validar [--base B]`: a operação da busca — fonte e procedimento de cada base,
    pasta fechada, registro das execuções, citações sem lastro e resultados registrados das
    sondagens, com os relatos das bases. Com `--base`, só a base."""
    from .dados import problemas_das_buscas                       # noqa: PLC0415
    d = _so_a_base(ctx.protocolo(), getattr(a, "base", None))
    resultado = Resultado()
    resultado += problemas_bases(ctx, d, igualdade=True)
    resultado += problemas_pasta_de_cada_base(ctx, d)
    resultado += problemas_das_buscas(ctx, d)
    relatos_ = relatos_bases(ctx, d)
    if getattr(a, "json", False):
        _json_problemas(resultado, relatos_)
        return resultado.codigo
    _imprime_relatos(relatos_)
    if resultado:
        imprime_problemas(resultado, ctx.config)
        return resultado.codigo
    print("Operação da busca na forma esperada.")
    return Saida.OK


def problemas_de_configuracao(ctx):
    """`projeto validar --configuracao`: a correspondência entre o `config.toml` e os arquivos
    versionados — chave com arquivo ausente, caminho literal, pasta de entidade fechada, pasta
    das bases só com pastas de base — e o limiar da recuperação das sementes."""
    from .dados import problemas_pasta_fechada                     # noqa: PLC0415
    d = ctx.protocolo()
    cfg = ctx.config
    resultado = Resultado()
    resultado += problemas_documentos(cfg)
    resultado += problemas_caminho_literal(cfg, d)
    resultado += problemas_pasta_fechada(cfg, [b["sigla"] for b in d["bases"]])
    resultado += problemas_pasta_das_bases(ctx, d)
    resultado += _problemas_limiar(d)
    return resultado
