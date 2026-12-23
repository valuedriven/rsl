"""Conferência da coerência interna do protocolo, da fonte de cada procedimento de busca e
do procedimento gravado.

A conferência verifica a coerência do documento, não valores esperados. Protocolo fora da
gramática não chega aqui como problema: a leitura levanta ProtocoloInvalido, que sobe até o
ponto de entrada com o código PROTOCOLO_ILEGIVEL. Fonte de procedimento fora da gramática
reprova só a sua base, como problema de código PROTOCOLO_ILEGIVEL; as demais bases seguem
conferidas. O procedimento gravado é saída: confere-se por igualdade com a geração.
"""

import pathlib
import re

from . import config as _config
from .dominio.controle_terminologico import LINHAS_CT
from .dominio.criterios import COLUNA_JUSTIFICATIVA
from .dominio.expressoes import (FACETA_EXCLUIDOS, ID_STR_EXCLUIDOS, I_EB, I_STR,
                                 grupos_em_facetas, prova_da_composicao)
from . import adaptadores as AD
from . import achados as A
from .achados import Problema, Relato, Resultado
from .termos import consistencia as C
from .cobertura import (cobertura_por_faceta, listas_a_mao, cobertura_base, maior_consulta,
                        subsumidos_na_base)
from .erros import ProtocoloInvalido, Uso
from .adaptadores import da_base
from .dominio.termos import le_excecoes, orfas, relatos_de_contagem
from .geracao import candidatos, esperada_str, problemas_atribuicao, problemas_str
from .dominio.sementes import confere_referencia_curta, referencia_curta_sugerida
from .markdown import normaliza_termo
from .saida import Saida, detalhe, imprime_json, registra_resumo


def coerencia_expressoes(d):
    """Relações entre as expressões, sem valor esperado: âncoras em toda expressão e cada
    complementar contida na geral."""
    problemas = []
    p = d["papeis"]
    comp = d["expressoes"]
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
    if problemas:
        return problemas
    faceta_de = {v["id"]: fid for fid, v in d["strings"].items() if fid != FACETA_EXCLUIDOS}
    return prova_da_composicao(grupos_em_facetas(comp, faceta_de), p, faceta_de)


def problemas_bases(ctx, d, igualdade=True):
    """Problemas de cada base, isolados: fonte ilegível reprova só a sua base. Com
    `igualdade`, o procedimento gravado que difere da geração também reprova a base."""
    from .adaptadores import problemas_igualdade                  # noqa: PLC0415
    try:
        excecoes = le_excecoes(ctx)
    except ProtocoloInvalido as e:
        acao = getattr(e, "acao", None) or (
            f"corrigir o arquivo de termos (`{ctx.config.valor('protocolo.termos')}`) no ponto "
            f"indicado e repetir o comando")
        return [Problema(str(e), e.codigo, acao=acao)]
    problemas = []
    for b in d["bases"]:
        sigla = b["sigla"]
        try:
            base = da_base(ctx, d, sigla).derivado
            comp = base["comp"]
            if comp.indecidiveis:
                problemas.append(Problema(
                    f"{sigla}: flexão indecidível, sem exceção declarada — " + "; ".join(
                        f"{e.termo!r} ({e.idioma}): {e.motivo}" for e in comp.indecidiveis),
                    tipo=A.FLEXAO_INDECIDIVEL, sigla=sigla))
            problemas += [Problema(f"{sigla}: {p}",
                                   tipo=getattr(p, "tipo", None) or A.FONTE_DA_BASE,
                                   sigla=sigla, acao=getattr(p, "acao", None))
                          for p in cobertura_base(base, d, excecoes)]
        except ProtocoloInvalido as e:
            problemas.append(Problema(
                f"{sigla}: {e}", e.codigo, tipo=A.FONTE_DA_BASE, sigla=sigla,
                acao=getattr(e, "acao", None)))
        except Exception as e:                                      # noqa: BLE001
            from .erros import Reprovado                            # noqa: PLC0415
            if not isinstance(e, Reprovado):
                raise
            problemas.append(Problema(str(e), tipo=A.FONTE_DA_BASE, sigla=sigla,
                                      acao=getattr(e, "acao", None)))
    if igualdade:
        problemas += [Problema(f"{s}: {x}", tipo=A.PROCEDIMENTO_DIFERENTE, sigla=s)
                      for s, x in problemas_igualdade(ctx, d)]
    return problemas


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
    saida = []
    for chave in _config.documentos():
        if chave in _config.NA_CARGA:
            continue
        motivo = _config.ausente(cfg, chave)
        if motivo:
            saida.append(Problema(
                motivo, acao=f"criar o arquivo ou a pasta apontado pela chave `{chave}` do "
                             f"`{cfg.nome}`, ou corrigir o caminho dessa chave no `{cfg.nome}`"))
    return saida


def problemas_quadro_defasado(ctx, d, ligada=True):
    """O quadro mudou desde a geração das bases: compara o selo atual do quadro com o gravado
    no procedimento de cada base, sem gerar. A base sem procedimento entra como defasada. É
    conferência do componente quadro; o texto do procedimento fica em `buscas validar`.
    `ligada=False` desliga a regra (para o autoteste provar que o caso falha sem ela)."""
    if not ligada:
        return []
    from .adaptadores import selo_gravado                         # noqa: PLC0415
    from .dominio.termos import selo_do_quadro                    # noqa: PLC0415
    selo = selo_do_quadro(ctx, d)
    defasadas = [b["sigla"] for b in d["bases"]
                 if selo_gravado(ctx.procedimento(b["sigla"], b["procedimento"])) != selo]
    if not defasadas:
        return []
    return [Problema(f"o quadro de termos mudou desde a geração das bases "
                     f"{', '.join(defasadas)}; executar, nesta ordem, `python3 -m rsl buscas "
                     f"gerar --gravar` e `python3 -m rsl buscas validar`",
                     tipo=A.QUADRO_DESATUALIZADO)]


def problemas_protocolo_legivel(ctx, ligada=True):
    """O protocolo legível (`[relato] protocolo`) é saída de `protocolo gerar`: o ausente ou o
    que difere da geração a partir dos arquivos de `[protocolo]` e do modelo de `[gestao]
    modelo_protocolo` reprova, nomeando a chave e o comando que o atualiza. O modelo inválido
    levanta `ProtocoloInvalido` (PROTOCOLO_ILEGIVEL). `ligada=False` desliga a regra (para o
    autoteste provar que o caso falha sem ela)."""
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
    """[(regex, chave na forma do arquivo, âncora)] de cada chave de caminho do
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
            saida.append((_padrao_de_caminho(valor, marcas), _config.rotulo(chave),
                          _ancora_de_caminho(valor)))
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
    for padrao, rotulo, ancora in padroes:
        if ancora not in ocorre:
            ocorre[ancora] = ancora in texto
        if ocorre[ancora]:
            presentes.append((padrao, rotulo))
    return presentes


def problemas_caminho_literal(cfg, d=None, ligada=True, arquivos=None):
    """Arquivo versionado que contém o caminho resolvido de uma chave de caminho do
    `config.toml`, ou o mesmo caminho com marcador (`<base>`, `{base}`, `*`), nomeando
    arquivo, linha e a chave a citar em lugar do caminho. O caminho se escreve só no `config.toml`; os demais
    arquivos citam a chave. `arquivos` substitui a lista do git (autoteste). `ligada=False`
    desliga a regra (para o autoteste provar que o caso falha sem ela)."""
    if not ligada:
        return []
    padroes = _padroes_configurados(cfg, d)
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
            achados = [(m.start(), m.end(), m.group(0), rotulo)
                       for padrao, rotulo in presentes
                       for m in re.finditer(padrao, linha)]
            # O mais longo primeiro: o caminho de um arquivo prevalece sobre o da pasta que o
            # contém, e cada ocorrência se relata uma vez.
            escolhidos = []
            for achado in sorted(achados, key=lambda a: -(a[1] - a[0])):
                inicio, fim = achado[0], achado[1]
                if any(inicio < f and fim > i for i, f in escolhidos):
                    continue
                escolhidos.append((inicio, fim))
                _, _, texto_caminho, rotulo = achado
                saida.append(Problema(
                    f"{rel}:{n}: caminho {texto_caminho!r} escrito fora do {cfg.nome}; "
                    f"citar a chave `{rotulo}`",
                    acao=f"em `{rel}:{n}`, citar a chave `{rotulo}` em lugar do caminho "
                         f"{texto_caminho!r}; o caminho se escreve só no `{cfg.nome}`"))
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
                     f"só {nomes}; retirar ou mover o arquivo", sigla=sigla,
                     acao=f"retirar ou mover `{caminho}` da pasta da base {sigla} "
                          f"({ctx.config.fonte(sigla)}/), que é fechada e tem só {nomes}")
            for sigla, caminho in fora_da_pasta(ctx, d) if sigla is not None]


def problemas_pasta_das_bases(ctx, d):
    """A pasta das bases só com pastas de base, como problemas: o estranho reprova o projeto."""
    return [Problema(f"{caminho} na pasta das bases "
                     f"({ctx.config.raiz_das_buscas()}/), que só tem uma pasta por sigla da "
                     f"tabela de bases; não corresponde a base do protocolo",
                     acao=f"retirar ou mover `{caminho}` da pasta das bases "
                          f"({ctx.config.raiz_das_buscas()}/), que tem só uma pasta por sigla "
                          f"da tabela de bases")
            for sigla, caminho in fora_da_pasta(ctx, d) if sigla is None]


def problemas_pastas(ctx, d):
    """A pasta de cada base fechada, e a pasta das bases só com pastas de base, como
    problemas: o da base reprova só a base; o da pasta das bases, o projeto."""
    return problemas_pasta_de_cada_base(ctx, d) + problemas_pasta_das_bases(ctx, d)


def _problemas_expressoes(ctx, d):
    """Termo da STR fora do QT da faceta e forma da STR divergente da geração, atribuição e
    relações entre as expressões."""
    rotulos = (", ".join(repr(r.texto) for r in LINHAS_CT[:-1]) +
               f" e {LINHAS_CT[-1].texto!r}")
    excecoes = le_excecoes(ctx)
    quadro = {f["id"]: {normaliza_termo(x) for x in candidatos(f, d["idiomas"])}
                       | {normaliza_termo(x) for x in esperada_str(d, f["id"], excecoes)[0]}
              for f in d["tabelas"]}
    quadro[FACETA_EXCLUIDOS] = {
        normaliza_termo(x) for x in esperada_str(d, FACETA_EXCLUIDOS, excecoes)[0]}
    problemas = Resultado()
    for n, s in d["strings"].items():
        for termo in s["termos"]:
            if normaliza_termo(termo) not in quadro.get(n, set()):
                if n == FACETA_EXCLUIDOS:
                    problemas.append(Problema(
                        f"{ID_STR_EXCLUIDOS}: termo {termo!r} da STR de exclusão não consta "
                        f"da seção [excluidos]",
                        acao=f"corrigir a {ID_STR_EXCLUIDOS} no arquivo de expressões do "
                             f"protocolo "
                             f"(`{ctx.config.valor('protocolo.expressoes')}`) ou a seção "
                             f"[excluidos] no "
                             f"`{ctx.config.valor('protocolo.controle_terminologico')}`, e "
                             f"regenerar as STRs com `python3 -m rsl expressoes gerar "
                             f"--gravar`"))
                    continue
                problemas.append(Problema(
                    f"faceta {n}: termo {termo!r} da string não consta das "
                    f"linhas {rotulos} do QT da faceta",
                    acao=f"corrigir a STR da faceta {n} no arquivo de expressões do protocolo "
                         f"(`{ctx.config.valor('protocolo.expressoes')}`) ou o quadro da faceta "
                         f"no `{ctx.config.valor('protocolo.controle_terminologico')}`, e "
                         f"regenerar as STRs com `python3 -m rsl expressoes gerar --gravar`"))
    for x in problemas_str(d, excecoes):
        if "indecidível" in x:
            problemas.append(Problema(
                x, acao="declarar a contagem do termo na tabela do termo em "
                        f"`{ctx.config.valor('protocolo.termos')}` e regenerar as STRs com "
                        f"`python3 -m rsl expressoes gerar --gravar`"))
        else:
            problemas.append(Problema(x, tipo=A.STR_DIVERGENTE))
    problemas += [Problema(x, tipo=A.ATRIBUICAO_UNICA) for x in problemas_atribuicao(d)]
    problemas += [Problema(x, tipo=A.EXPRESSOES) for x in coerencia_expressoes(d)]
    return problemas


def _problemas_criterios(d, cfg):
    """Justificativa vazia e dimensão de critério não declarada."""
    problemas = []
    coluna = COLUNA_JUSTIFICATIVA
    arquivo = cfg.valor("protocolo.criterios")
    for c in d["criterios"]:
        if not c["justificativa"].strip(" \t-–—"):
            problemas.append(Problema(
                f"critério {c['id']} sem justificativa (coluna "
                f"'{coluna}' vazia)",
                acao=f"preencher a justificativa do critério {c['id']} em `{arquivo}`"))
    dimensoes = {c["dimensao"] for c in d["criterios"]}
    for esperada in d["parametros"]["dimensoes_criterio"]["valor"]:
        if esperada not in dimensoes:
            problemas.append(Problema(
                f"critério de {esperada!r} não declarado (dimensões do "
                f"protocolo: {sorted(dimensoes)})",
                acao=f"declarar ao menos um critério da dimensão {esperada!r} em `{arquivo}`"))
    return problemas


def _problemas_fontes(d, cfg):
    """Ordem de execução contra a numeração das bases."""
    if d["fontes"]["ordem_execucao"] != [b["nome"] for b in d["fontes"]["bases"]]:
        return [Problema(
            f"ordem de execução {d['fontes']['ordem_execucao']} difere da "
            f"numeração das bases",
            acao="ajustar a ordem de execução das bases em "
                 f"`{cfg.valor('protocolo.fontes')}` para a numeração da tabela de bases")]
    return []


def _problemas_questoes(d, cfg):
    """Questão geral vazia."""
    return [] if d["questoes"]["questao_principal"] else [Problema(
        "questão geral vazia",
        acao=f"preencher a questão geral em `{cfg.valor('protocolo.questoes')}`")]


def _problemas_sementes(d, cfg):
    """Título de semente ilegível e referência curta contra o item do Zotero."""
    arquivo = cfg.valor("protocolo.sementes")
    problemas = []
    for e in d["sementes"]:
        if not e["titulo"] or len(e["titulo"]) < 12:
            problemas.append(Problema(
                f"semente {e['id']}: título não legível ({e['titulo']!r})",
                acao=f"corrigir o título da semente {e['id']} em `{arquivo}`"))
        motivo = confere_referencia_curta(e)
        if motivo:
            problemas.append(Problema(
                f"semente {e['id']}: referencia_curta "
                f"{e['referencia_curta']!r} não confere com o item do Zotero — "
                f"{motivo}; forma sugerida: "
                f"{referencia_curta_sugerida(e['zotero'])!r}",
                acao=f"corrigir `referencia_curta` da semente {e['id']} em `{arquivo}` para "
                     f"a forma sugerida; se for preciso reler o item no Zotero, a execução é "
                     f"do pesquisador (skill `definir-conjunto-semente`)"))
    return problemas


def _problemas_limiar(d, cfg):
    """Limiar de recuperação das sementes fora de (0, 1]."""
    if not 0 < d["limiar"] <= 1:
        return [Problema(
            f"limiar de recuperação das sementes incoerente: {d['limiar']:.0%}",
            acao="corrigir o valor do parâmetro `limiar_recuperacao_sementes` na tabela "
                 f"\"Parâmetros de qualidade da busca\" de "
                 f"`{cfg.valor('protocolo.expressoes')}` para um percentual em (0, 100%]")]
    return []


def conferir(ctx):
    """Problemas encontrados (Resultado). ProtocoloInvalido sobe: é outro código."""
    d = ctx.protocolo()
    resultado = Resultado()
    resultado += _problemas_expressoes(ctx, d)
    resultado += _problemas_criterios(d, ctx.config)
    resultado += _problemas_fontes(d, ctx.config)
    resultado += _problemas_questoes(d, ctx.config)
    resultado += _problemas_sementes(d, ctx.config)
    resultado += _problemas_limiar(d, ctx.config)
    resultado += problemas_documentos(ctx.config)
    resultado += problemas_protocolo_legivel(ctx)
    resultado += problemas_caminho_literal(ctx.config, d)
    resultado += C.problemas_classificacao(ctx, d)
    # A forma de cada base é parte da coerência do documento: procedimento de busca ilegível
    # ou fora do protocolo reprova só a sua base, e a pasta da base é fechada.
    resultado += problemas_bases(ctx, d)
    resultado += problemas_pastas(ctx, d)
    # A rubrica e o grafo também são documento do projeto: fora da gramática sobe como
    # PROTOCOLO_ILEGIVEL; semanticamente inválidos reprovam aqui, nomeando o elemento.
    from .avaliacao.rubrica import problemas as problemas_rubrica   # noqa: PLC0415
    resultado += [Problema(p, tipo=A.RUBRICA) for p in problemas_rubrica(ctx, d)]
    return resultado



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
    saida = C.relatos_classificacao(ctx, d)
    if estrutural:
        saida += C.relatos_estruturais(d)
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


def _sem_resultado_registrado(fonte, sd):
    """A sondagem `sd` não tem resultado vigente no bloco de resultados da base."""
    return not (fonte.get("resultados") or {}).get(sd)


def relatos_bases(ctx, d):
    """Achados de cada base que não reprovam: subsumidos usados nos blocos, a maior consulta
    da base sem teto de caracteres, a cobertura por faceta, as sondagens sem elemento e as
    sondagens sem resultado registrado."""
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
                                f"{I_STR.prefixo}", A.SUBSUMIDO, sigla))
        maior = maior_consulta(base)
        if base["declaracao"].get("teto") is None and maior:
            n, ident, rotulo = maior
            extra = "" if rotulo == ident.removeprefix(I_EB.prefixo) else f", {rotulo[:50]!r}"
            saida.append(Relato(f"{sigla}: teto de caracteres {AD.TETO_NENHUM!r}; a maior "
                                f"consulta executável tem {n} caracteres ({ident}{extra})",
                                A.TETO, sigla))
        for fid, c in cobertura_por_faceta(base, d, excecoes).items():
            classes = "; ".join(f"{classe} {v['cobertos']}/{v['esperados']}"
                                for classe, v in c["classes"].items() if v["esperados"])
            contagens = [f"STR visual {c['cobertos']}/{c['esperados']} termos"]
            if c["por_radical"]:
                contagens.append(f"{c['por_radical']} por radical")
            if c["declarados"]:
                contagens.append(f"{c['declarados']} declarados")
            if c["descobertos"]:
                contagens.append(f"{c['descobertos']} descobertos")
            saida.append(Relato(
                f"{sigla}: cobertura de {fid} — {', '.join(contagens)}; "
                f"classes: {classes} (medida, não recall)", A.COBERTURA, sigla,
                dados={**c, "faceta": fid}))
        for sd, s in sorted(base["fonte"]["sondagens"].items()):
            if not s["elementos"] and s.get("apura", "sintaxe") == "sintaxe":
                saida.append(Relato(f"{sigla}: sondagem {sd} sem elemento",
                                    A.SONDAGEM_SEM_ELEMENTO, sigla))
        for sd in AD.ordem_das_sondagens(base["fonte"]["sondagens"]):
            if _sem_resultado_registrado(base["fonte"], sd):
                saida.append(Relato(f"{sigla}: sondagem {sd} sem resultado registrado",
                                    A.SONDAGEM_SEM_RESULTADO, sigla))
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
        for linha in A.formata_bloco("RELATOS (não reprovam):", linhas_, ctx.config):
            print(linha)
        print()


def imprime_problemas(problemas, cfg):
    A.registra_acoes(problemas, cfg)
    for linha in A.formata_bloco("PROBLEMAS:", problemas, cfg, com_orientacao=False):
        print(linha)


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


def _json_problemas(resultado, relatos_=(), codigo=None, cfg=None):
    """Imprime problemas, relatos e código como um documento JSON."""
    codigo = resultado.codigo if codigo is None else codigo
    A.registra_acoes(resultado, cfg)
    imprime_json({"problemas": [str(p) for p in resultado],
                  "relatos": [str(r) for r in relatos_],
                  "codigo": int(codigo)})


def _imprime_relatos(relatos_, cfg=None):
    if not relatos_:
        return
    for linha in A.formata_bloco("RELATOS (não reprovam):", relatos_, cfg):
        print(linha)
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
        resultado += _problemas_expressoes(ctx, d)
    if atributo in (None, "termos_atributo"):
        resultado += C.problemas_classificacao(ctx, d)
        resultado += problemas_quadro_defasado(ctx, d)
        relatos_ += relatos_protocolo(ctx, d)
    if atributo in (None, "criterios"):
        resultado += _problemas_criterios(d, ctx.config)
    if atributo in (None, "fontes"):
        resultado += _problemas_fontes(d, ctx.config)
    if atributo in (None, "questoes"):
        resultado += _problemas_questoes(d, ctx.config)
    if atributo in (None, "sementes_atributo"):
        resultado += _problemas_sementes(d, ctx.config)
    if atributo is None:
        resultado += problemas_protocolo_legivel(ctx)
    if atributo is None:
        resumo = (f"conferido: protocolo; {len(d['bases'])} base(s), {len(d['tabelas'])} "
                  f"faceta(s), {len(d['sementes'])} semente(s); "
                  f"{len(resultado)} problema(s), {len(relatos_)} relato(s) que não reprovam")
    else:
        resumo = (f"conferido: componente do protocolo ({atributo}); "
                  f"{len(resultado)} problema(s), {len(relatos_)} relato(s) que não reprovam")
    registra_resumo(f"{resumo}; nada foi gravado")
    if getattr(a, "json", False):
        _json_problemas(resultado, relatos_, cfg=ctx.config)
        return resultado.codigo
    _imprime_relatos(relatos_, ctx.config)
    if resultado:
        imprime_problemas(resultado, ctx.config)
        return resultado.codigo
    if atributo is None:
        detalhe("Documento na forma esperada.\n")
        detalhe(relatorio(ctx, d))
    else:
        detalhe("Componente do protocolo na forma esperada.")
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
    registra_resumo(
        f"conferido: operação da busca ({len(d['bases'])} base(s)); "
        f"{len(resultado)} problema(s), {len(relatos_)} relato(s) que não reprovam; "
        f"nada foi gravado")
    if getattr(a, "json", False):
        _json_problemas(resultado, relatos_, cfg=ctx.config)
        return resultado.codigo
    _imprime_relatos(relatos_, ctx.config)
    if resultado:
        imprime_problemas(resultado, ctx.config)
        return resultado.codigo
    detalhe("Operação da busca na forma esperada.")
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
    resultado += _problemas_limiar(d, cfg)
    return resultado
