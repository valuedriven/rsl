"""Autoteste do arquivo de sementes: cada defeito do arquivo, injetado numa cópia em memória
gerada das sementes lidas, reprova com PROTOCOLO_ILEGIVEL nomeando a semente e o campo; o
arquivo ausente termina com CONFIGURACAO. Os casos de campo ausente e de campo desconhecido
saem do esquema declarado na gramática, não de uma lista daqui.

Dado não obtido ou juízo não feito (DOI ausente, facetas vazias, semente sem âncora) não
reprova: a cópia tem de ser aprovada e `pendencias mostrar` tem de relatá-la."""

import contextlib
import io
import pathlib

from ..dominio.comum import normaliza
from ..dominio.expressoes import FACETA_EXCLUIDOS
from ..dominio.questoes import I_FCT
from ..dominio.sementes import (BIBLIOGRAFICOS, C_ALINHAMENTO, C_BASES, C_DOI, C_ID,
                                C_REFERENCIA_CURTA, C_VERIFICACAO, I_SE, TT_SEMENTES)
from ..config import Configuracao
from ..coerencia import conferir
from ..contexto import Contexto
from ..adaptadores import gera_base
from ..dados import pendencias_sementes
from ..saida import Saida
from . import resultado
from .textos import itens_toml, toml_de
from ..integracoes.zotero.copia import CMD_COPIAR as Z_CMD

P = Saida.PROTOCOLO_ILEGIVEL
CHAVE = TT_SEMENTES.chave


def casos(ctx, g):
    texto, d = ctx.texto_sementes, ctx.protocolo()
    itens = itens_toml(texto, CHAVE)
    c_id, c_bases = C_ID.chave, C_BASES.chave
    c_doi = C_DOI.chave
    primeiro, ultimo = itens[0][c_id], itens[-1][c_id]
    ids_facetas = [f["id"] for f in d["facetas"]]
    fora_da_tabela = f"{I_FCT.prefixo}{len(ids_facetas) + 1}"
    meio = len(itens) // 2 if len(itens) > 2 else 0

    def com(k, **mudancas):
        """Cópia com o item `k` alterado; valor None retira o campo."""
        novos = [dict(x) for x in itens]
        for campo, valor in mudancas.items():
            if valor is None:
                novos[k].pop(campo, None)
            else:
                novos[k][campo] = valor
        return toml_de(novos, CHAVE)

    def executa(m):
        return conferir(ctx.com_sementes(m))

    casos_ = [("TOML quebrado", texto + f"\n[[{CHAVE}]\n", P, "não é TOML válido")]
    for c in (x for x in TT_SEMENTES.campos if x.exigido):
        casos_.append((f"campo obrigatório '{c.chave}' retirado", com(-1, **{c.chave: None}),
                       P, (f"falta o campo '{c.chave}'", c.rotulo)))
    # Gerado do esquema: um nome que nenhum campo declarado tem, para que o caso continue
    # valendo quando o esquema ganhar campos.
    declarados = {c.chave for c in TT_SEMENTES.campos}
    desconhecido = next(n for n in (f"campo_fora_do_esquema_{k}" for k in range(1000))
                        if n not in declarados)
    casos_ += [
        ("campo desconhecido", com(-1, **{desconhecido: "x"}), P,
         (f"semente {ultimo}", "campo desconhecido", desconhecido)),
        ("campo de tipo errado (bases como texto)", com(-1, **{c_bases: itens[-1][c_bases][0]}),
         P, (f"semente {ultimo}", f"'{c_bases}' não é")),
        ("id repetido", com(-1, **{c_id: primeiro}), P,
         (f"semente {primeiro}", f"'{c_id}' repetido")),
        ("id fora da forma", com(-1, **{c_id: "S" + ultimo}), P,
         (f"semente S{ultimo}", "fora da forma")),
        ("id fora de sequência", com(-1, **{c_id: f"{I_SE.prefixo}{len(itens) + 1}"}), P,
         ("fora da numeração", f"{I_SE.prefixo}{len(itens) + 1}")),
        ("base fora da tabela de bases",
         com(-1, **{c_bases: [itens[-1][c_bases][0] + "x"]}), P,
         (f"semente {ultimo}", "não é sigla")),
        ("base com outra grafia",
         com(0, **{c_bases: [itens[0][c_bases][0].swapcase()]}), P,
         (f"semente {primeiro}", itens[0][c_bases][0].swapcase())),
        ("semente sem base", com(-1, **{c_bases: []}), P,
         (f"semente {ultimo}", "semente sem base")),
        ("base repetida", com(-1, **{c_bases: itens[-1][c_bases][:1] * 2}), P,
         (f"semente {ultimo}", f"{c_bases} com repetição")),
        # Esquema mínimo: cada defeito, gerado das sementes lidas.
        ("referência curta vazia", com(-1, **{C_REFERENCIA_CURTA.chave: ""}), P,
         (f"semente {ultimo}", f"'{C_REFERENCIA_CURTA.chave}' vazio")),
        ("doi fora da forma", com(-1, **{c_doi: "DOI: " + (itens[-1].get(c_doi) or "x")}), P,
         (f"semente {ultimo}", f"'{c_doi}'", "fora da forma")),
        ("doi vazio", com(-1, **{c_doi: ""}), P, (f"semente {ultimo}", f"'{c_doi}' vazio")),
        ("doi repetido (outra caixa)", com(-1, **{c_doi: itens[0][c_doi].upper()}), P,
         (f"semente {ultimo}", f"'{c_doi}' repetido", primeiro)),
        ("faceta do alinhamento fora da tabela",
         com(-1, **{C_ALINHAMENTO.chave: {fora_da_tabela: "ontologia"}}), P,
         (f"semente {ultimo}", fora_da_tabela)),
        ("frase de alinhamento vazia",
         com(-1, **{C_ALINHAMENTO.chave: {ids_facetas[0]: " "}}), P,
         (f"semente {ultimo}", "frase vazia", ids_facetas[0])),
        ("alinhamento como lista", com(-1, **{C_ALINHAMENTO.chave: ids_facetas[:2]}), P,
         (f"semente {ultimo}", f"'{C_ALINHAMENTO.chave}' não é")),
        ("lacuna na numeração (semente do meio retirada)",
         toml_de(itens[:meio] + itens[meio + 1:], CHAVE), P,
         ("fora da numeração", f"{itens[meio + 1][c_id]} onde se esperava {itens[meio][c_id]}")),
        ("campo `semente` do esquema intermediário", com(-1, semente="Autor (2000). Título."), P,
         (f"semente {ultimo}", "campo desconhecido", "semente")),
        ("campo fora do esquema `escopo`", com(-1, escopo=""), P,
         (f"semente {ultimo}", "campo desconhecido", "escopo")),
        # Verificação binária: o texto livre antigo reprova, em vez de valer como estado.
        ("verificação como texto", com(-1, **{C_VERIFICACAO.chave: "CONFIRMADA"}), P,
         (f"semente {ultimo}", f"'{C_VERIFICACAO.chave}' não é booleano")),
    ]
    # Campos fora do esquema (conjunto único de validação; conferência sem dado): reprovam
    # alto, em vez de perder o campo em silêncio. Os dados bibliográficos vêm do Zotero, e o
    # campo no arquivo seria segunda fonte que diverge em silêncio.
    for retirado, valor in ([(c, "x") for c in BIBLIOGRAFICOS if c != "ano"]
                            + [("ano", 2000), ("facetas", ids_facetas[:1]),
                               ("veiculo_conferido", "sim"),
                               ("papel", "validação"), ("tipo", ""), ("alinhamento", ""),
                               ("eric", ""), ("observacoes", "")]):
        casos_.append((f"campo fora do esquema `{retirado}`", com(-1, **{retirado: valor}), P,
                       (f"semente {ultimo}", "campo desconhecido", retirado)))
    for nome, mutante, codigo, trecho in casos_:
        g.espera(nome, mutante, texto, executa, codigo, trecho)

    # Título com ponto: o título é o campo inteiro do item do Zotero, sem corte.
    import copy as _copy                                            # noqa: PLC0415
    from ..integracoes.zotero import item as ZI  # noqa: PLC0415
    alvo = normaliza(d["sementes"][-1]["doi"])
    doc = _copy.deepcopy(ctx.zotero)
    item = next(i for i in doc["itens"] if ZI.campos(i)["doi"] == alvo)
    com_ponto = item["data"]["title"] + ". Segunda frase do título"
    item["data"]["title"] = com_ponto
    cod, msgs = resultado(lambda: ctx.com_zotero(doc).protocolo())
    lidos = ctx.com_zotero(doc).protocolo()["sementes"] if cod == Saida.OK else []
    g.testa("título com ponto seguido de maiúscula é lido inteiro do item do Zotero",
            bool(lidos) and lidos[-1]["titulo"] == com_ponto, f"{cod.name} {msgs[:1]}")

    # Campos em outra ordem: o esquema é por nome.
    invertido = toml_de([dict(reversed(list(x.items()))) for x in itens], CHAVE)
    cod, msgs = resultado(lambda: ctx.com_sementes(invertido).protocolo())
    g.testa("campos em outra ordem aprovam e dão as mesmas sementes",
            cod == Saida.OK and ctx.com_sementes(invertido).protocolo()["sementes"]
            == d["sementes"], f"{msgs[:1]}")

    # Arquivo ausente: CONFIGURACAO, com a chave e o caminho; nenhuma semente presumida.
    inexistente = ctx.config.valor("protocolo.sementes") + ".inexistente"
    cfg = Configuracao(ctx.config.com("protocolo.sementes", inexistente), ctx.config.arquivo)
    cod, msgs = resultado(lambda: Contexto(cfg).protocolo())
    g.testa("arquivo de sementes ausente termina com CONFIGURACAO, com a chave e o caminho",
            cod == Saida.CONFIGURACAO and any("protocolo.sementes" in m and inexistente in m
                                              for m in msgs), f"{cod.name} {msgs[:1]}")

    _aprovam_com_pendencia(ctx, g, itens, com, d)


def _aprovam_com_pendencia(ctx, g, itens, com, d):
    """Dado ou juízo pendente: a cópia é aprovada e `pendencias mostrar` a relata, nomeando a
    semente. Cópia reprovada, ou pendência não relatada, faz o autoteste falhar."""
    c_id = C_ID.chave
    ancoras = d["ancoras"]
    nao_ancoras = [f["id"] for f in d["facetas"] if f["id"] not in ancoras]
    k_val = len(itens) // 2

    def regenerado(mutante):
        """Contexto com a cópia do arquivo de sementes e os procedimentos regenerados em
        memória: a seção 5 é gerada do arquivo de sementes, e a cópia só se aprova depois
        de `base gerar`."""
        cx = ctx.com_sementes(mutante)
        dx = cx.protocolo()
        # Como `base gerar`: o roteiro traz os resultados de sondagem do bloco de
        # cada base.
        return cx.com_procedimentos({b["sigla"]: gera_base(cx, dx, b["sigla"])[2]
                                     for b in dx["bases"]})

    def aprova_e_relata(nome, mutante, ident, trecho, relata=True):
        cod, msgs = resultado(lambda: conferir(regenerado(mutante)))
        if cod != Saida.OK:
            g.falha(f"{nome}: a cópia devia ser aprovada — {cod.name} {msgs[:1]}")
            return
        linhas = pendencias_sementes(ctx.com_sementes(mutante).protocolo())
        achou = any(f"semente {ident} " in l and trecho in l for l in linhas)
        g.testa(f"aprova com pendência{'' if relata else ' (sem relato)'}: {nome}",
                achou == relata,
                f"`pendencias mostrar` {'não relatou' if relata else 'relatou'} {ident} com "
                f"{trecho!r}")

    ident = itens[0][c_id]
    c_verif = C_VERIFICACAO.chave
    aprova_e_relata("verificação false", com(0, **{c_verif: False}), ident, "verificação")
    aprova_e_relata("verificação ausente", com(0, **{c_verif: None}), ident, "verificação")
    aprova_e_relata("verificação true", com(0, **{c_verif: True}), ident, "verificação",
                    relata=False)
    c_al = C_ALINHAMENTO.chave
    aprova_e_relata("alinhamento ausente", com(0, **{c_al: None}), ident,
                    "alinhamento a informar")
    if not nao_ancoras:
        g.nao_executa("sem faceta que não seja âncora")
        return
    ident = itens[k_val][c_id]
    aprova_e_relata("semente sem faceta âncora",
                    com(k_val, **{c_al: {nao_ancoras[0]: "frase do autoteste"}}), ident,
                    "sem faceta âncora")
    # Prova de que a pendência discrimina: com uma âncora, não se relata.
    aprova_e_relata("semente com faceta âncora",
                    com(k_val, **{c_al: {ancoras[0]: "frase do autoteste"}}), ident,
                    "sem faceta âncora", relata=False)
    # Com o alinhamento vazio, só "alinhamento a informar": a falta de âncora não se relata.
    aprova_e_relata("semente sem alinhamento",
                    com(k_val, **{c_al: {}}), ident, "sem faceta âncora", relata=False)
    _referencia_curta(ctx, g, itens, com, aprova_e_relata, regenerado)


def ensaio(ctx, g):
    """Ensaio seco por campo, sobre sementes sintéticas geradas dos termos lidos das STR: o
    termo só no resumo sai marcado R; o campo que falta é "ausente", não "sem termo"; a
    faceta alinhada sem termo é listada; a cobertura lexical traz âncora, conjunção, título e
    falhas; a ressalva distingue a medida da recuperação das sementes; e `cobertura ensaiar`
    não grava arquivo."""
    from .. import sementes as S                                    # noqa: PLC0415
    d = dict(ctx.protocolo())
    ids = [f["id"] for f in d["facetas"]]
    termos = {fid: v["termos"] for fid, v in d["strings"].items()}
    if len(ids) < 3 or not all(termos.get(f) for f in ids[:3]):
        g.nao_executa("menos de três facetas com string", quantos=4)
        return
    t1, t2 = termos[ids[0]][0], termos[ids[1]][0]
    neutro = "zzautoteste semente"
    sementes = [
        {"id": "SX1", "chave": "Autoteste 1", "titulo": neutro, "resumo": f"um {t1} aqui",
         "palavras_chave": [t2], "alinhamento_facetas": {ids[0]: "a", ids[2]: "b"}},
        {"id": "SX2", "chave": "Autoteste 2", "titulo": f"{t1} e {t2}", "resumo": "",
         "palavras_chave": [], "alinhamento_facetas": {}},
        {"id": "SX3", "chave": "Autoteste 3", "titulo": neutro, "resumo": f"um {t1} aqui",
         "palavras_chave": [], "alinhamento_facetas": {ids[0]: "c"}},
        {"id": "SX4", "chave": "Autoteste 4", "titulo": neutro, "resumo": "",
         "palavras_chave": [], "alinhamento_facetas": {}},
    ]
    d["sementes"] = sementes
    por = {e["id"]: r for e, r in S.ensaio(d)}
    g.testa(f"termo só no resumo ({t1}) marcado R na {ids[0]}",
            por["SX1"][ids[0]].get(t1) == ["R"], f"{por['SX1'][ids[0]]}")
    g.testa(f"termo nas palavras-chave ({t2}) marcado P na {ids[1]}",
            por["SX1"][ids[1]].get(t2) == ["P"], f"{por['SX1'][ids[1]]}")
    linhas = S.relata(d)
    texto = "\n".join(linhas)
    g.testa("campo ausente marcado como ausente, separado de sem termo",
            any("SX2" in l and "resumo ausente" in l and "palavras-chave ausente" in l
                for l in linhas) and not any("SX1" in l and "ausente" in l for l in linhas),
            texto[:200])
    g.testa(f"faceta alinhada sem termo listada ({ids[2]} da SX1)",
            any("alinhada sem termo" in l and ids[2] in l and ids[0] not in l.split(":")[-1]
                for l in linhas), texto[-400:])
    d["sementes"] = [dict(sementes[1], alinhamento_facetas={ids[2]: "c"})]
    so_titulo = S.relata(d)
    g.testa("faceta alinhada sem termo, com campo ausente, não é dada como indício de lacuna",
            any("campos presentes" in l and ids[2] in l for l in so_titulo)
            and not any("indício de lacuna de vocabulário" in l for l in so_titulo), "\n".join(so_titulo)[:300])
    d["sementes"] = sementes
    # Plural no título: a STR traz a forma de plural e o ensaio a encontra com a marca T; sem
    # a forma de plural na STR (o defeito), o título não casa e o caso falharia.
    sing, plu = "trilha de aprendizagem", "trilhas de aprendizagem"
    sem_t = {"id": "SXP", "chave": "Autoteste P", "titulo": f"Estudo sobre {plu}", "resumo": "",
             "palavras_chave": [], "alinhamento_facetas": {ids[1]: "a"}}

    def ensaio_com(lista):
        dp = dict(d, sementes=[sem_t], strings={
            k: (dict(v, termos=lista) if k == ids[1] else v) for k, v in d["strings"].items()})
        return {e["id"]: r for e, r in S.ensaio(dp)}["SXP"][ids[1]]
    g.testa("plural no título: o termo no plural da STR é encontrado com a marca T",
            ensaio_com([sing, plu]).get(plu) == ["T"], f"{ensaio_com([sing, plu])}")
    g.testa("sem a forma de plural na STR, o título não casa (o caso falharia)",
            not ensaio_com([sing]), f"{ensaio_com([sing])}")
    g.testa("relato do plural no título: a faceta não é dada como alinhada sem termo",
            not any("alinhada sem termo" in l and ids[1] in l
                    for l in S.relata(dict(d, sementes=[sem_t], strings={
                        k: (dict(v, termos=[sing, plu]) if k == ids[1] else v)
                        for k, v in d["strings"].items()}))), "")
    g.testa("relato traz as duas contagens e a ressalva sobre as palavras-chave",
            "só pelo título" in texto and "pelos três campos juntos" in texto
            and "OpenAlex" in texto, texto[-300:])

    # Composição da geral e da restrição às complementares (a união), lidas do protocolo; sem
    # complementar o relato não traz a restrição, e o caso falharia.
    complementares = list(d.get("expressoes_complementares") or [])
    if complementares:
        geral = d["expressao_geral"]
        g.testa("o ensaio relata a composição da geral e a da restrição às complementares, lidas do protocolo",
                f"Composição de {geral}:" in texto
                and "Composição de a restrição às complementares (" + ", ".join(complementares) + ")" in texto,
                texto[-900:])
        sem_comp = "\n".join(S.relata(dict(d, expressoes_complementares=[])))
        g.testa("sem complementar, a restrição não é relatada (o caso falharia)",
                "restrição às complementares" not in sem_comp, sem_comp[-400:])
        i = next((k for k, l in enumerate(linhas)
                  if l.startswith("Sementes que a perda da restrição perderia")), None)
        bloco_so = linhas[i:i + 6] if i is not None else []
        g.testa("a lista das que a restrição perderia traz a semente e as facetas não âncora sem termo",
                any("SX2" in l for l in bloco_so)
                and any("facetas não âncora sem termo" in l for l in bloco_so),
                "\n".join(bloco_so)[:400])
    else:
        g.nao_executa("nenhuma complementar declarada", quantos=3)

    # A marca dry run em toda linha da medida; sem ela, o caso falharia.
    i = next((k for k, l in enumerate(linhas) if l.startswith(S.MARCA_DRY_RUN)), None)
    bloco_dry = []
    if i is not None:
        for l in linhas[i:]:
            if not l.strip():
                break
            bloco_dry.append(l)
    g.testa("toda linha da cobertura lexical traz a marca dry run",
            bool(bloco_dry) and all("dry run" in l for l in bloco_dry),
            "\n".join(bloco_dry)[:500])
    sem_marca = [l.replace("(dry run)", "") for l in bloco_dry]
    g.testa("sem a marca dry run, o caso falharia",
            bool(sem_marca) and not all("dry run" in l for l in sem_marca),
            "\n".join(sem_marca)[:500])

    def bloco(rotulo):
        """Linhas da composição âncora e, se houver, a lista das sementes que falham."""
        i = next((k for k, l in enumerate(linhas) if l.strip().startswith(rotulo + " —")),
                 None)
        if i is None:
            return ""
        partes = [linhas[i]]
        if i + 1 < len(linhas) and linhas[i + 1].strip().startswith("falham"):
            partes.append(linhas[i + 1])
        return "\n".join(partes)

    conj = f"{ids[0]} AND {ids[1]}"
    so_uma, todas = bloco(ids[0]), bloco(conj)
    g.testa("cobertura lexical traz a âncora sozinha e a conjunção das âncoras",
            bool(so_uma) and bool(todas), texto[-600:])
    g.testa("cobertura lexical dá numerador, denominador e as duas contas",
            "3 de 4 sementes" in so_uma and "1 de 4" in so_uma
            and "só pelo título" in so_uma, so_uma)
    g.testa("cobertura lexical: semente que falha entra no denominador e é listada",
            "falham (dry run):" in so_uma and "SX4" in so_uma, so_uma)
    g.testa("cobertura lexical: a conjunção exige todas as âncoras",
            "2 de 4 sementes" in todas and f"SX3 (alinhada: {ids[0]})" in todas, todas)
    uma = S.composicoes_ancora(dict(d, ancoras=[ids[0]]))
    g.testa("composição de uma só âncora não repete a conjunção",
            [c[0] for c in uma] == [ids[0]], f"{[c[0] for c in uma]}")
    varias = S.composicoes_ancora(dict(d, ancoras=[ids[0], ids[1]]))
    g.testa("conjunção tem um grupo por âncora",
            varias[-1][0] == conj and varias[-1][1] == [[ids[0]], [ids[1]]], f"{varias[-1]}")
    g.testa("cobertura lexical distingue-se da recuperação das sementes e não se compara ao "
            "limiar",
            "não a recuperação das sementes de `indicadores medir --recuperacao`" in texto
            and "não se compara ao limiar" in texto, texto[-700:])

    def retrato():
        raiz = pathlib.Path(ctx.config.caminho("execucao.pasta"))
        return {(str(p), p.stat().st_mtime_ns, p.stat().st_size)
                for p in raiz.rglob("*") if p.is_file() and ".git" not in p.parts}
    antes = retrato()
    with contextlib.redirect_stdout(io.StringIO()):
        cod, msgs = resultado(lambda: S.cmd_ensaiar(ctx))
    g.testa("`termos ensaiar` não cria nem altera arquivo do projeto",
            cod == Saida.OK and retrato() == antes, f"{cod.name} {msgs[:1]}")

    from ..__main__ import _parser                                  # noqa: PLC0415
    _, grupos_ = _parser()
    sub_ = next(x for x in grupos_["termos"]._actions if x.choices)
    ajuda = " ".join(sub_.choices["ensaiar"].format_help().split())
    g.testa("a ajuda de `termos ensaiar` nomeia a cobertura lexical e a distinção",
            "cobertura lexical" in ajuda and "recuperação das sementes" in ajuda
            and "`indicadores medir --recuperacao`" in ajuda and "não grava arquivo" in ajuda,
            ajuda[:300])

    # Exclusão no ensaio: os termos da STR de exclusão são procurados nos três campos, as
    # composições da geral e da restrição aplicam a exclusão e o relato mostra a conta sem
    # ela; a cobertura pelas facetas âncora não aplica a exclusão.
    exclu = "zzautoteste proibido"
    t3 = termos[ids[2]][0]

    def com_exclusao(novas, excluidos=True):
        strings_ = {fid: dict(v) for fid, v in d["strings"].items()}
        strings_[FACETA_EXCLUIDOS] = {"id": "STRX", "termos": [exclu]}
        idioma = d["idiomas"][0] if d.get("idiomas") else "pt"
        return dict(d, sementes=novas, strings=strings_,
                    excluidos={idioma: [exclu]} if excluidos else {})

    def linha_composicao(linhas):
        return next((l for l in linhas
                     if l.startswith(f"Composição de {d['expressao_geral']}:")), "")

    def blocos_apos(linhas, inicio):
        blocos = []
        i = 0
        while True:
            j = next((k for k in range(i, len(linhas)) if inicio in linhas[k]), None)
            if j is None:
                return blocos
            bloco = []
            for l in linhas[j + 1:]:
                if not l.startswith("  "):
                    break
                bloco.append(l)
            blocos.append(bloco)
            i = j + 1

    def linhas_retiradas(linhas):
        return [x for b in blocos_apos(linhas, "a exclusão retira") for x in b]

    sxe1 = {"id": "SXE1", "chave": "Autoteste X1", "titulo": f"{t1} e {t2}",
            "resumo": f"um {exclu} aqui", "palavras_chave": [], "alinhamento_facetas": {}}
    d_ex1 = com_exclusao([sxe1])
    linhas_ex1 = S.relata(d_ex1)

    def caso_resumo(linhas):
        geral = linha_composicao(linhas)
        retiradas = linhas_retiradas(linhas)
        return ("1 de 1 sementes a satisfazem só pelo título (1 sem a exclusão)" in geral
                and "0 de 1, pelos três campos juntos (1 sem a exclusão)" in geral
                and any("excluídos:" in l and exclu in l and "(R)" in l for l in linhas)
                and any("SXE1" in x and exclu in x and "(R)" in x for x in retiradas))
    g.testa("termo excluído no resumo: sai com a marca R, retira a semente da conta pelos "
            "três campos e não da só pelo título, e a lista da exclusão a nomeia",
            caso_resumo(linhas_ex1), linha_composicao(linhas_ex1))
    linhas_ex1_sem = S.relata(com_exclusao([sxe1], excluidos=False))
    g.testa("termo excluído no resumo: o caso falharia sem a exclusão aplicada",
            not caso_resumo(linhas_ex1_sem), linha_composicao(linhas_ex1_sem))

    sxe2 = {"id": "SXE2", "chave": "Autoteste X2", "titulo": f"{t1} e {t2}",
            "resumo": "", "palavras_chave": [exclu], "alinhamento_facetas": {}}
    d_ex2 = com_exclusao([sxe2])
    linhas_ex2 = S.relata(d_ex2)

    def caso_fora_do_titulo(linhas):
        geral = linha_composicao(linhas)
        return ("1 de 1 sementes a satisfazem só pelo título (1 sem a exclusão)" in geral
                and "0 de 1, pelos três campos juntos (1 sem a exclusão)" in geral
                and any("excluídos:" in l and exclu in l and "(P)" in l for l in linhas)
                and any("SXE2" in x and exclu in x and "(P)" in x
                        for x in linhas_retiradas(linhas)))
    g.testa("termo excluído fora do título (nas palavras-chave) não afeta a conta só pelo "
            "título", caso_fora_do_titulo(linhas_ex2), linha_composicao(linhas_ex2))
    linhas_ex2_sem = S.relata(com_exclusao([sxe2], excluidos=False))
    g.testa("termo excluído fora do título: o caso falharia sem a exclusão aplicada",
            not caso_fora_do_titulo(linhas_ex2_sem), linha_composicao(linhas_ex2_sem))

    if complementares:
        sxe3 = {"id": "SXE3", "chave": "Autoteste X3", "titulo": f"{t1} e {t2} e {t3}",
                "resumo": f"um {exclu} aqui", "palavras_chave": [],
                "alinhamento_facetas": {}}
        sxe4 = {"id": "SXE4", "chave": "Autoteste X4", "titulo": f"{t1} e {t2}",
                "resumo": "", "palavras_chave": [], "alinhamento_facetas": {}}
        sxe5 = {"id": "SXE5", "chave": "Autoteste X5", "titulo": f"{t1} e {t2}",
                "resumo": f"um {exclu} aqui", "palavras_chave": [],
                "alinhamento_facetas": {}}
        d_ex3 = com_exclusao([sxe3, sxe4, sxe5])
        linhas_ex3 = S.relata(d_ex3)

        def caso_restricao(linhas):
            retiradas = linhas_retiradas(linhas)
            perda = [x for b in blocos_apos(linhas, "Sementes que a perda da restrição "
                                                   "perderia") for x in b]
            return (any("SXE3" in x and exclu in x and "(R)" in x for x in retiradas)
                    and any("SXE5" in x and exclu in x and "(R)" in x for x in retiradas)
                    and not any("SXE3" in x or "SXE5" in x for x in perda)
                    and any("SXE4" in x for x in perda))
        g.testa("restrição não confunde exclusão com perda: a semente excluída sai da conta "
                "com exclusão e não entra na perda da restrição",
                caso_restricao(linhas_ex3), "\n".join(linhas_ex3[-1400:]))
        linhas_ex3_sem = S.relata(com_exclusao([sxe3, sxe4, sxe5], excluidos=False))
        g.testa("restrição e perda: o caso falharia sem a exclusão aplicada",
                not caso_restricao(linhas_ex3_sem), "\n".join(linhas_ex3_sem[-1400:]))
    else:
        g.nao_executa("nenhuma complementar declarada", quantos=2)

    sxe6 = {"id": "SXE6", "chave": "Autoteste X6", "titulo": f"{t1} e {t2}",
            "resumo": f"um {exclu} aqui", "palavras_chave": [], "alinhamento_facetas": {}}
    d_sem_exclusao = com_exclusao([sxe6], excluidos=False)
    linhas_sem_exclusao = S.relata(d_sem_exclusao)

    def sem_rastro_de_exclusao(linhas):
        return not any("exclus" in l.lower() for l in linhas)
    g.testa("sem termo em [excluidos], o relato não traz linha sobre a exclusão e mantém as "
            "contagens",
            sem_rastro_de_exclusao(linhas_sem_exclusao)
            and linha_composicao(linhas_sem_exclusao)
            == (f"Composição de {d['expressao_geral']}: 1 de 1 sementes a satisfazem só pelo "
                "título; 1 de 1, pelos três campos juntos."),
            linha_composicao(linhas_sem_exclusao))
    g.testa("sem termo em [excluidos]: o caso falharia se o relato trouxesse a exclusão",
            not sem_rastro_de_exclusao(linhas_ex1), linha_composicao(linhas_ex1))

    d_cov = dict(com_exclusao([sxe1]), ancoras=[ids[0], ids[1]])
    ens_cov = S.ensaio(d_cov)
    linhas_cov = S.cobertura(d_cov, ens_cov)

    def cobertura_ancora_conta(linhas):
        return all(any(l.strip().startswith(f"{f} —") and "1 de 1 sementes" in l
                       and "pelos três campos" in l for l in linhas)
                   for f in (ids[0], ids[1]))
    g.testa("cobertura lexical pelas facetas âncora conta a semente com termo excluído",
            cobertura_ancora_conta(linhas_cov), "\n".join(linhas_cov)[:800])
    pf_cov = next(r for e, r in ens_cov if e["id"] == "SXE1")
    g.testa("cobertura âncora: o caso falharia se a exclusão fosse aplicada à cobertura",
            S.satisfaz(pf_cov, [[ids[0]], [ids[1]]], False)
            and not S.satisfaz(pf_cov, [[ids[0]], [ids[1]]], False, True),
            f"{S.satisfaz(pf_cov, [[ids[0]], [ids[1]]], False)}/"
            f"{S.satisfaz(pf_cov, [[ids[0]], [ids[1]]], False, True)}")


def _referencia_curta(ctx, g, itens, com, aprova_e_relata, regenerado):
    """`referencia_curta`: a sugerida do item aprova `documentos validar`; sobrenome, ano ou
    título que não conferem com o item reprovam, sem reprovar a leitura. A ausente reprova a
    leitura, no caso de campo obrigatório retirado."""
    from ..dominio.sementes import referencia_curta_sugerida                 # noqa: PLC0415
    d = ctx.protocolo()
    z = d["sementes"][0]["zotero"]
    ident = itens[0][C_ID.chave]
    c_rc = C_REFERENCIA_CURTA.chave
    sugerida = referencia_curta_sugerida(z)
    autoria, titulo = sugerida.split(":", 1)
    sobrenome, ano = autoria.rsplit(" ", 1)
    casos_ = [
        ("referência curta sugerida", sugerida, True),
        ("referência curta sem reticências e com outra caixa", sugerida.rstrip("…").upper(),
         True),
        ("sobrenome trocado", f"{sobrenome}x {ano}:{titulo}", False),
        ("ano trocado", f"{sobrenome} {int(ano) + 1}:{titulo}", False),
        ("sem o ano", f"{sobrenome}:{titulo}", False),
        ("título que não é o começo do item", f"{sobrenome} {ano}: zzautoteste {titulo}",
         False),
        ("sem dois-pontos", sugerida.replace(":", ""), False),
    ]
    for nome, valor, aprova in casos_:
        cod, msgs = resultado(lambda v=valor: conferir(regenerado(com(0, **{c_rc: v}))))
        leitura, _ = resultado(lambda v=valor: ctx.com_sementes(com(0, **{c_rc: v})).protocolo())
        if aprova:
            g.testa(f"{nome}: `documentos validar` aprova", cod == Saida.OK,
                    f"{cod.name} {msgs[:1]}")
        else:
            g.testa(f"reprovou: {nome} — conferência reprova com a forma sugerida e a leitura "
                    f"aprova", cod != Saida.OK and leitura == Saida.OK
                    and any(f"semente {ident}" in m and sugerida in m for m in msgs),
                    f"{cod.name}/{leitura.name} {msgs[:1]}")


def juncao(ctx, g):
    """Junção pelo DOI com a cópia da coleção do Zotero, sobre cópias em memória geradas da
    cópia lida: item retirado da cópia reprova com DADOS, nomeando a semente, o DOI e
    `sementes sincronizar --gravar`; DOI com outra caixa e prefixo de URL casa; item a mais é relatado;
    cópia ausente sai com DADOS."""
    import copy as _copy                                            # noqa: PLC0415
    from ..integracoes.zotero import item as ZI  # noqa: PLC0415
    doc, d = ctx.zotero, ctx.protocolo()
    alvo = d["sementes"][-1]
    chave = normaliza(alvo["doi"])

    def sem_alvo():
        x = _copy.deepcopy(doc)
        x["itens"] = [i for i in x["itens"] if ZI.campos(i)["doi"] != chave]
        return x
    cod, msgs = resultado(lambda: ctx.com_zotero(sem_alvo()).protocolo())
    g.testa(f"reprovou (DADOS): item de {alvo['id']} retirado da cópia",
            cod == Saida.DADOS and any(alvo["id"] in m and alvo["doi"] in m
                                       and Z_CMD in m for m in msgs),
            f"{cod.name} {msgs[:1]}")

    duplicado = _copy.deepcopy(doc)
    extra = next(i for i in duplicado["itens"] if ZI.campos(i)["doi"] == chave)
    duplicado["itens"].append(_copy.deepcopy(extra))
    cod, msgs = resultado(lambda: ctx.com_zotero(duplicado).protocolo())
    g.testa(f"reprovou (DADOS): dois itens com o DOI de {alvo['id']}",
            cod == Saida.DADOS and any(alvo["id"] in m for m in msgs), f"{cod.name}")

    caixa = _copy.deepcopy(doc)
    for i in caixa["itens"]:
        if ZI.campos(i)["doi"] == chave:
            i["data"]["DOI"] = "https://doi.org/" + i["data"]["DOI"].upper()
    cod, msgs = resultado(lambda: ctx.com_zotero(caixa).protocolo())
    g.testa("DOI do item com outra caixa e prefixo de URL casa com a semente",
            cod == Saida.OK, f"{cod.name} {msgs[:1]}")

    a_mais = _copy.deepcopy(doc)
    novo = _copy.deepcopy(a_mais["itens"][0])
    novo["key"] = novo["data"]["key"] = "AUTOTESTE"
    novo["data"]["DOI"] = "10.9999/autoteste.fora"
    a_mais["itens"].append(novo)
    linhas = pendencias_sementes(ctx.com_zotero(a_mais).protocolo())
    g.testa("item da cópia fora do arquivo de sementes é relatado em `pendencias mostrar`",
            any("10.9999/autoteste.fora" in l and "fora do arquivo" in l for l in linhas))

    sem_resumo = _copy.deepcopy(doc)
    for i in sem_resumo["itens"]:
        if ZI.campos(i)["doi"] == chave:
            i["data"]["tags"] = []
    linhas = pendencias_sementes(ctx.com_zotero(sem_resumo).protocolo())
    g.testa(f"palavras-chave ausentes no item de {alvo['id']} viram pendência",
            any(f"semente {alvo['id']} " in l and "palavras-chave ausentes" in l
                for l in linhas))

    for nome, campo, vazio in (("título", "title", ""), ("autor", "creators", []),
                               ("ano", None, None)):
        x = _copy.deepcopy(doc)
        for i in x["itens"]:
            if ZI.campos(i)["doi"] == chave:
                if campo:
                    i["data"][campo] = vazio
                else:
                    i["meta"]["parsedDate"] = ""
        cod, msgs = resultado(lambda x=x: ctx.com_zotero(x).protocolo())
        g.testa(f"reprovou (DADOS): item de {alvo['id']} sem {nome}",
                cod == Saida.DADOS and any(alvo["id"] in m and f"sem {nome}" in m
                                           and Z_CMD in m for m in msgs),
                f"{cod.name} {msgs[:1]}")

    dado = _copy.deepcopy(ctx.config.dado)
    dado["temporarios"]["zotero"] = ctx.config.valor("temporarios.zotero") + ".inexistente"
    cod, msgs = resultado(lambda: Contexto(Configuracao(dado, ctx.config.arquivo)).protocolo())
    g.testa("cópia da coleção ausente sai com DADOS e indica `sementes sincronizar --gravar`",
            cod == Saida.DADOS and any(Z_CMD in m for m in msgs),
            f"{cod.name} {msgs[:1]}")


def et_al(ctx, g):
    """Regra do et al.: até três autores, todos; quatro ou mais, o primeiro e "et al."."""
    from ..dominio.sementes import autoria_exibida                           # noqa: PLC0415
    g.testa("três autores aparecem todos",
            autoria_exibida(["A, x", "B, y", "C, z"]) == "A, B & C")
    g.testa("quatro autores abreviam ao primeiro e et al.",
            autoria_exibida(["A, x", "B, y", "C, z", "D, w"]) == "A et al.")
    g.testa("lista já abreviada no arquivo aparece com et al.",
            autoria_exibida(["Tondeur, J. et al."]) == "Tondeur et al.")
