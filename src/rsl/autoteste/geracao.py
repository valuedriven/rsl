"""Autoteste da geração das STRs: a STR editada à mão reprova, o termo em duas facetas
reprova e impede a gravação, a gravação regenera a STR sem tocar o resto do arquivo, a
gravação interrompida deixa o arquivo intacto, e a regra da subsunção (D2) e a unicidade
entre idiomas valem sobre os pares dos cenários da spec.

As cópias se geram da estrutura lida — "a primeira faceta", "a última faceta", "o primeiro
termo do núcleo", "um subsumido do quadro" —, e a gravação só acontece em arquivo
temporário, nunca no protocolo configurado.
"""

import copy
import os
import tempfile
import tomllib

from .. import arquivos
from .. import geracao
from ..dominio.controle_terminologico import (LINHAS, R_DESCRITORES, R_LIVRE,
                                              R_RELACIONADOS, instrumentos_do_termo)
from .. import adaptadores as A
from ..geracao import (analisa_termo, composicao_generica, esperada, gera, string_generica,
                       subsume, tem_marca_de_base)
from ..saida import Saida
from . import dado_protocolo as DP
from . import registro_coerente, resultado

R, OK = Saida.REPROVADO, Saida.OK
INVENTADO = "termo inventado na string"


def _grava_em_copia(ctx, textos):
    """Executa `strings gerar --gravar` sobre uma cópia temporária do arquivo de
    `[protocolo] expressoes` de `textos` (os textos dos arquivos do protocolo).

    Devolve (código, texto do arquivo depois). O arquivo temporário é removido."""
    fd, caminho = tempfile.mkstemp(prefix="rsl_autoteste_", suffix=".toml")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(textos["expressoes"])
        cod = gera(DP.com_dados(ctx, textos), gravar=True, caminho=caminho,
                   saida=lambda *_: None)
        with open(caminho, encoding="utf-8", newline="") as fh:
            return Saida(cod), fh.read()
    finally:
        if os.path.exists(caminho):
            os.unlink(caminho)


def casos(ctx, g):
    t, d = DP.textos(ctx), ctx.protocolo()
    executa = DP.conferir_dados(ctx)
    f1 = d["facetas"][0]["id"]
    fn = d["facetas"][-1]["id"]

    def str1(funcao, fid=f1):
        return DP.troca_string(t, fid, funcao)

    # STR editada à mão: termo fora do quadro acrescentado, termo do quadro retirado e
    # subsumido reintroduzido. Os dois últimos só a igualdade com a STR gerada reprova.
    g.espera("STR com termo acrescentado à mão",
             str1(lambda c: c.replace('("', f'("{INVENTADO}" OR "', 1)), t, executa, R,
             ("difere da STR gerada", INVENTADO))
    primeiro = d["strings"][f1]["literais"][0]
    g.espera("STR com termo do quadro retirado à mão",
             str1(lambda c: c.replace(f'"{primeiro}" OR ', "", 1)), t, executa, R,
             ("difere da STR gerada", "a menos", repr(primeiro)))
    sub = None
    for f in d["tabelas"]:
        pares = esperada(f, d["idiomas"])[1]
        if pares:
            sub = (f["id"], *next(iter(pares.items())))
            break
    if sub is None:
        g.falha("mutação não aplicável: subsumido reintroduzido na STR — o quadro não tem "
                "termo subsumido")
    else:
        fs, termo, por = sub
        g.espera("STR com subsumido reintroduzido à mão",
                 str1(lambda c: c.replace('("', f'("{termo}" OR "', 1), fs), t, executa,
                 R, ("difere da STR gerada", f"{termo!r} (subsumido por {por!r})"))

    # Termo em duplicidade na STR: a leitura deduplica a lista que se compara, e sem o
    # registro da repetição a STR repetida passaria em `documentos validar` e não seria
    # regravada.
    repetida = str1(lambda c: c.replace('("', f'("{primeiro}" OR "', 1))
    g.espera("STR com termo em duplicidade", repetida, t, executa, R,
             ("DUPLICIDADE", repr(primeiro), "2 ocorrências"))
    cod, depois = _grava_em_copia(ctx, repetida)
    g.testa("gravação desfaz a duplicidade e preserva o restante byte a byte",
            repetida != t and cod == OK and depois == t["expressoes"],
            f"código {cod.name}, {'igual' if depois == t['expressoes'] else 'diferente'} do "
            f"corrente")

    # Termo livre da primeira faceta acrescentado à linha "Termo livre" da última: atribuição
    # única violada, e a gravação recusada sem tocar no arquivo.
    livre = R_LIVRE.interno
    idioma = d["idiomas"][0]
    termo_f1 = next(f for f in d["tabelas"] if f["id"] == f1)["linhas"][idioma][livre][0]
    dup = DP.troca_lista(t, fn, livre, idioma, lambda c: c + [termo_f1])
    g.espera("termo em duas facetas do quadro", dup, t, executa, R,
             ("atribuição única", repr(termo_f1), f1, fn))
    cod, depois = _grava_em_copia(ctx, dup)
    g.testa("gravação recusada com termo em duas facetas",
            cod == R and depois == dup["expressoes"],
            f"código {cod.name}, arquivo "
            f"{'intacto' if depois == dup['expressoes'] else 'ALTERADO'}")

    # Termo de "Termos sinônimos ou relacionados": a linha compõe a STR. O termo entra no
    # último idioma, de modo que a linha, última do quadro, fecha a STR; a decisão do ReT
    # correspondente acompanha, senão a classificação reprovaria antes da STR.
    rel = R_RELACIONADOS.interno
    so_rel = "sinônimo fictício do autoteste"
    ultimo_idioma = d["idiomas"][-1]
    planejados = instrumentos_do_termo(d, f1, ultimo_idioma)
    if not planejados:
        g.falha("mutação não aplicável: nenhum instrumento planejado para o termo de "
                "sinônimos do último idioma")
    else:
        com_rel = DP.troca_lista(t, f1, rel, ultimo_idioma, lambda c: c + [so_rel])
        registro = registro_coerente(d, [(f1, ultimo_idioma, so_rel, rel)])
        executa_rel = DP.conferir_dados(ctx.com_validacao(registro))
        g.espera("termo de 'Termos sinônimos ou relacionados' ausente da STR", com_rel, t,
                 executa_rel, R, ("difere da STR gerada", "a menos", repr(so_rel)))
        na_str = DP.troca_string(com_rel, f1, lambda c: f'{c.rstrip()[:-1]} OR "{so_rel}")')
        cod, mensagens = resultado(lambda: executa_rel(na_str))
        # A cópia muda a STR sem regerar os procedimentos: a divergência deles é esperada.
        # O que se prova é que o termo de sinônimos, posto na STR, não reprova por si. A
        # presença do termo se confere no texto da STR, não pela diferença.
        entrou = f'"{so_rel}"' in DP.string({"expressoes": tomllib.loads(
            na_str["expressoes"])}, f1)["string"]
        proprios = [m for m in mensagens
                    if so_rel in m or "difere da STR gerada" in m or "consta das linhas" in m]
        g.testa("termo de 'Termos sinônimos ou relacionados' na STR não reprova por ele",
                entrou and not proprios,
                f"termo {'na' if entrou else 'AUSENTE da'} STR; {cod.name} {proprios[:1]}")

    # Gravação: STR defasada regravada volta a ser, byte a byte, o documento corrente —
    # que o autoteste só roda sobre documento aprovado, com as STRs iguais às geradas.
    defasada = str1(lambda c: c.replace('("', f'("{INVENTADO}" OR "', 1))
    cod, depois = _grava_em_copia(ctx, defasada)
    g.testa("gravação regenera a STR e preserva o restante byte a byte",
            defasada != t and cod == OK and depois == t["expressoes"],
            f"código {cod.name}, {'igual' if depois == t['expressoes'] else 'diferente'} do "
            f"corrente")

    # Os dois caminhos de gravação da STR: `strings gerar --gravar` e `termos validar
    # --gravar` produzem o mesmo texto, e o segundo não altera o quadro.
    import types                                                    # noqa: PLC0415
    from ..termos import validacao as V                             # noqa: PLC0415
    from ..integracoes.memoria import rede_falsa                    # noqa: PLC0415
    from ..integracoes.tematres import Tematres                     # noqa: PLC0415
    from .validacao import _ctx_temp                    # noqa: PLC0415
    cod_s, texto_s = _grava_em_copia(ctx, defasada)
    with tempfile.TemporaryDirectory() as tmp:
        ctx_t, _ = _ctx_temp(ctx, tmp, ctx.texto_validacao, texto_protocolo=defasada)
        proto = DP.caminhos(ctx_t.config)["expressoes"]
        d_antes = DP.com_dados(ctx, defasada).protocolo()
        cod_v = V.cmd_validar(ctx_t.com_integracoes(tematres=Tematres(rede_falsa()[0])), types.SimpleNamespace(gravar=True, listar=False), emite=lambda *_: None)
        texto_v = proto.read_text(encoding="utf-8")
        d_depois = DP.com_dados(ctx_t, DP.em_disco(ctx_t.config)).protocolo()
    g.testa("`strings gerar --gravar` e `termos validar --gravar` produzem o mesmo texto, e o "
            "segundo não altera o quadro",
            cod_s == OK and cod_v == OK and texto_s == texto_v
            and [f["linhas"] for f in d_antes["tabelas"]]
            == [f["linhas"] for f in d_depois["tabelas"]],
            f"{cod_s.name}/{Saida(cod_v).name}; texto "
            f"{'igual' if texto_s == texto_v else 'diferente'}")

    # Gravação interrompida: a renomeação final falha, e o arquivo anterior fica intacto,
    # sem temporário deixado na pasta.
    intacto, restos, erro = _grava_interrompida(ctx, defasada)
    g.testa("gravação interrompida deixa o protocolo anterior intacto",
            erro and intacto and not restos,
            f"exceção {'propagada' if erro else 'AUSENTE'}, arquivo "
            f"{'intacto' if intacto else 'ALTERADO'}, temporários {restos}")

    # Regra da subsunção (D2), sobre os pares dos cenários da spec: o que deve subsumir e o
    # que não deve. Uma regra afrouxada (sem acento, hífen como separador, com flexão)
    # reprova os pares negativos; uma regra que deixa de subsumir reprova os positivos.
    for a, b, esperado, motivo in PARES_SUBSUNCAO:
        g.testa(f"subsunção: {a!r} {'subsume' if esperado else 'não subsume'} {b!r} "
                f"({motivo})", subsume(a, b) == esperado,
                f"subsume devolveu {subsume(a, b)}")
    # Mesma forma em dois idiomas da faceta: entra uma vez na STR esperada.
    idiomas = d["idiomas"]
    if len(idiomas) < 2:
        g.falha("mutação não aplicável: mesma forma em dois idiomas — o quadro tem um idioma")
    else:
        vazio = {c: [] for c in LINHAS}
        faceta = {"linhas": {i: dict(vazio) for i in idiomas}}
        faceta["linhas"][idiomas[0]] = {**vazio, LINHAS[0]: ["educacional"]}
        faceta["linhas"][idiomas[-1]] = {**vazio, LINHAS[0]: ["educacional"]}
        termos = esperada(faceta, idiomas)[0]
        g.testa("mesma forma em dois idiomas entra uma vez na STR esperada",
                termos == ["educacional"], f"STR esperada {termos}")

    # Linhas da STR: as três linhas do QT, na ordem do quadro.
    vazio = {c: [] for c in LINHAS}
    faceta = {"linhas": {i: dict(vazio) for i in idiomas}}
    faceta["linhas"][idiomas[0]] = {R_LIVRE.interno: ["livre do autoteste"],
                                    R_DESCRITORES.interno: ["descritor do autoteste"],
                                    R_RELACIONADOS.interno: ["relacionado do autoteste"]}
    termos = esperada(faceta, idiomas)[0]
    g.testa("STR esperada: as três linhas do QT, na ordem do quadro",
            termos == ["livre do autoteste", "descritor do autoteste",
                       "relacionado do autoteste"],
            f"STR esperada {termos}")


def _prova_derivacao(analisa):
    """A prova de que `N+ADJ` deriva a variante marcada, sem substituir a original."""
    info = analisa("prática educacional", "pt")
    return (info["termo"] == "prática educacional"
            and any(v["classe"] == A.DERIVACAO_PADRAO and v["termo"] == "prática de ensino"
                    for v in info["variantes"]))


def _prova_separacao(texto, siglas=()):
    """A prova de que a saída do engine não carrega sintaxe nem sigla de base."""
    return tem_marca_de_base(texto, siglas) is None


def engine(ctx, g):
    """Engine: padrão reconhecido, indecidível preservado e ausência de valor de base."""
    d = ctx.protocolo()
    for termo, idioma, padrao, variante in (
            ("prática educacional", "pt", "N+ADJ", "prática de ensino"),
            ("educational practice", "en", "ADJ+N", "practice of education")):
        info = analisa_termo(termo, idioma)
        g.testa(f"engine deriva {termo!r} ({padrao}) sem apagar a original",
                info["padrao"] == padrao and info["estado"] == "derivado"
                and info["termo"] == termo
                and any(v["classe"] == A.DERIVACAO_PADRAO and v["termo"] == variante
                        for v in info["variantes"]), f"{info}")
    info = analisa_termo("ensino-aprendizagem", "pt")
    g.testa("engine mantém o composto e o registra como indeterminado",
            info["termo"] == "ensino-aprendizagem" and info["estado"] == "indeterminado"
            and not info["variantes"], f"{info}")
    g.testa("com a derivação de padrão desligada, a prova de N+ADJ falha",
            not _prova_derivacao(lambda t, i: analisa_termo(t, i, padrao=False)),
            "a prova continuou verdadeira sem a derivação")
    comp = composicao_generica(d)
    siglas = tuple(b["sigla"] for b in d["bases"])
    g.testa("composição genérica não contém sintaxe nem sigla de base",
            all(_prova_separacao(t, siglas) for t in comp.values()),
            f"{comp.get(d['executada'], '')[:120]}")
    g.testa("com uma sintaxe de base injetada, a prova de separação falha",
            not _prova_separacao("TS=(ontology) AND TITLE-ABS-KEY(education)", siglas),
            "a prova aceitou marca de sintaxe")
    sigla = next(b["sigla"] for b in d["bases"])
    g.testa("com uma sigla de base injetada, a prova de separação falha",
            not _prova_separacao(f"(ontology) AND {sigla}", siglas),
            "a prova aceitou sigla de base")
    a = string_generica(d, next(iter(d["strings"])))
    b = string_generica(d, next(iter(d["strings"])))
    g.testa("string genérica é determinística", a == b,
            f"{len(a)} entradas na primeira, {len(b)} na segunda")
    antes = copy.deepcopy(d)
    fid0 = next(iter(d["strings"]))
    entradas = string_generica(d, fid0)
    originais = set(d["strings"][fid0]["literais"])
    g.testa("engine não altera o QT nem a STR visual e preserva a forma original",
            d == antes and all(any(x["termo"] == t and x["classe"] == "original"
                                   for x in entradas) for t in originais),
            f"{len(entradas)} entradas")


PARES_SUBSUNCAO = (
    ("ontology", "domain ontology", True, "locução contida"),
    ("ontology", "ontology-based modeling", False, "hífen não é separador"),
    ("ontologia", "ontología de dominio", False, "acento distingue"),
    ("thesaurus", "thesauri", False, "flexão não subsume"),
    ("learning", "e-learning", False, "hífen não é separador"),
)


def _grava_interrompida(ctx, textos):
    """`strings gerar --gravar` numa cópia do arquivo de `[protocolo] expressoes`, com a
    renomeação final forçada a falhar.

    Devolve (arquivo intacto, temporários restantes na pasta, exceção propagada)."""
    pasta = tempfile.mkdtemp(prefix="rsl_autoteste_")
    nome = "expressoes.toml"
    caminho = os.path.join(pasta, nome)
    texto = textos["expressoes"]
    with open(caminho, "w", encoding="utf-8", newline="") as fh:
        fh.write(texto)
    original, erro = arquivos.os.replace, False

    def falha(*_):
        raise OSError("renomeação interrompida (autoteste)")

    arquivos.os.replace = falha
    try:
        gera(DP.com_dados(ctx, textos), gravar=True, caminho=caminho, saida=lambda *_: None)
    except OSError:
        erro = True
    finally:
        arquivos.os.replace = original
    with open(caminho, encoding="utf-8", newline="") as fh:
        intacto = fh.read() == texto
    restos = sorted(n for n in os.listdir(pasta) if n != nome)
    for n in os.listdir(pasta):
        os.unlink(os.path.join(pasta, n))
    os.rmdir(pasta)
    return intacto, restos, erro
