"""Autoteste da geração das STRs: a STR editada à mão reprova, o termo em duas facetas
reprova e impede a gravação, a gravação regenera a STR sem tocar o resto do arquivo, a
gravação interrompida deixa o estado anterior intacto, e a regra da subsunção e a unicidade
entre idiomas valem sobre os pares dos cenários da spec.

As cópias se geram da estrutura lida — "a primeira faceta", "a última faceta", "o primeiro
termo do núcleo", "um subsumido do quadro" —, e a gravação só acontece com o destino em
memória (`com_destino_em_memoria`), nunca no protocolo configurado.
"""

import copy
import tempfile
import tomllib

from .. import geracao
from ..dominio.controle_terminologico import (LINHAS, R_DESCRITORES, R_LIVRE,
                                              R_RELACIONADOS, instrumentos_do_termo)
from .. import adaptadores as A
from .. import arquivos as ARQ
from ..dominio.termos import (EXC_IRREGULAR, EXC_NAO_CONTAVEL, Excecoes, formas,
                              le_excecoes)
from ..geracao import (analisa_termo, composicao_generica, esperada, esperada_str, gera, nucleo,
                       string_generica, subsume, tem_marca_de_base)
from ..saida import Saida, acoes as acoes_do_coletor, em_acoes
from . import acoes_de, dado_protocolo as DP
from . import registro_coerente, resultado

R, OK = Saida.REPROVADO, Saida.OK
INVENTADO = "termo inventado na string"


def _grava_em_copia(ctx, textos):
    """Executa `strings gerar --gravar` sobre os textos de `textos` (os textos dos arquivos
    do protocolo) com o destino em memória (design D4): a conferência e a gravação do
    `Contexto` agem sobre o dict iniciado com os textos lidos, e o arquivo do projeto nunca
    é tocado.

    Devolve (código, texto do arquivo depois)."""
    mem = DP.com_dados(ctx, textos).com_destino_em_memoria()
    cod = gera(mem, gravar=True, saida=lambda *_: None)
    return Saida(cod), mem._destino[("protocolo", "expressoes")]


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
    with em_acoes():
        cod, depois = _grava_em_copia(ctx, dup)
        acoes_recusa = acoes_do_coletor()
    g.testa("gravação recusada com termo em duas facetas",
            cod == R and depois == dup["expressoes"],
            f"código {cod.name}, arquivo "
            f"{'intacto' if depois == dup['expressoes'] else 'ALTERADO'}")
    g.testa("gravação recusada com termo em duas facetas declara a ação única de retirar "
            "a forma repetida e padronizar",
            len(acoes_recusa) == 1 and "retirar a forma repetida" in acoes_recusa[0]
            and "termos padronizar --gravar" in acoes_recusa[0], f"{acoes_recusa!r}")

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
        registro = registro_coerente(d, [(f1, ultimo_idioma, so_rel, rel)],
                                     atuais=ctx.texto_validacao, caminhos=ctx.caminhos_termos)
        executa_rel = DP.conferir_dados(ctx.com_validacao(registro))
        g.espera("termo de 'Termos sinônimos ou relacionados' ausente da STR", com_rel, t,
                 executa_rel, R, ("difere da STR gerada", "a menos", repr(so_rel)))
        # A STR traz o plural logo depois do termo: o termo entra com as suas formas.
        com_formas = " OR ".join(f'"{x}"' for x in [so_rel] + [
            f for f, _ in formas(so_rel, ultimo_idioma, le_excecoes(ctx))])
        na_str = DP.troca_string(com_rel, f1, lambda c: f'{c.rstrip()[:-1]} OR {com_formas})')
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

    # Ensaio com diferença: a ação nomeia o comando com `--gravar`, e o ensaio com termo
    # em duas facetas traz a ação de retirar a forma repetida.
    mem = DP.com_dados(ctx, defasada).com_destino_em_memoria()
    cod_e, _txt_e, acoes_e = acoes_de(lambda: gera(mem, gravar=False, saida=lambda *_: None))
    g.testa("ensaio com STR defasada declara `expressoes gerar --gravar` e não grava",
            cod_e == R and mem._destino[("protocolo", "expressoes")] == t["expressoes"]
            and len(acoes_e) == 1
            and acoes_e[0] == "executar `python3 -m rsl expressoes gerar --gravar`",
            f"{cod_e.name} {acoes_e!r}")
    mem = DP.com_dados(ctx, dup).com_destino_em_memoria()
    cod_e, _txt_e, acoes_d = acoes_de(lambda: gera(mem, gravar=False, saida=lambda *_: None))
    g.testa("ensaio com termo em duas facetas declara retirar a forma repetida e padronizar",
            cod_e == R and any("retirar a forma repetida" in a
                               and "termos padronizar --gravar" in a for a in acoes_d),
            f"{cod_e.name} {acoes_d!r}")

    # Gravação recusada por STR não isolável e por fonte que mudou durante a execução.
    from ..erros import FonteMudou, ProtocoloInvalido             # noqa: PLC0415
    original = geracao.regrava_toml
    geracao.regrava_toml = lambda *a, **k: (_ for _ in ()).throw(
        ProtocoloInvalido(None, "falha sintética"))
    try:
        mem = DP.com_dados(ctx, defasada).com_destino_em_memoria()
        cod_p, _txt_p, acoes_p = acoes_de(
            lambda: gera(mem, gravar=True, saida=lambda *_: None))
    finally:
        geracao.regrava_toml = original
    g.testa("gravação recusada por STR não isolável declara corrigir a causa e repetir "
            "`expressoes gerar --gravar`",
            cod_p == R and any("corrigir a causa indicada na geração das STRs" in a
                               and "expressoes gerar --gravar" in a for a in acoes_p),
            f"{cod_p.name} {acoes_p!r}")
    from ..contexto import Contexto                              # noqa: PLC0415
    original_grava = Contexto.grava

    def grava_recusada(self, *a, **k):
        raise FonteMudou("protocolo/expressoes.toml")
    Contexto.grava = grava_recusada
    try:
        mem = DP.com_dados(ctx, defasada).com_destino_em_memoria()
        cod_m, _txt_m, acoes_m = acoes_de(
            lambda: gera(mem, gravar=True, saida=lambda *_: None))
    finally:
        Contexto.grava = original_grava
    g.testa("gravação recusada por fonte que mudou declara corrigir a causa e repetir "
            "`expressoes gerar --gravar`",
            cod_m == R and any("corrigir a causa da mudança em" in a
                               and "[protocolo] expressoes" in a
                               and "expressoes gerar --gravar" in a for a in acoes_m),
            f"{cod_m.name} {acoes_m!r}")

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

    # Gravação interrompida: a escrita do alvo falha no meio, e o destino fica exatamente
    # como estava.
    intacto, erro = _grava_interrompida(ctx, defasada)
    g.testa("gravação interrompida deixa o destino anterior intacto",
            erro and intacto,
            f"exceção {'propagada' if erro else 'AUSENTE'}, destino "
            f"{'intacto' if intacto else 'ALTERADO'}")

    # Regra da subsunção, sobre os pares dos cenários da spec: o que deve subsumir e o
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
    plural_da_str(ctx, g)


def strx(ctx, g):
    """STR de exclusão: termo acrescentado a `[excluidos]` mostra a STRX a acrescentar e
    `--gravar` a grava; a STRX segue as regras da STR visual (plural, ordem dos idiomas, sem
    subsunção, deduplicação exata); STRX divergente reprova a conferência do protocolo."""
    t, d = DP.textos(ctx), ctx.protocolo()
    excluido = "child rearing"
    if "en" not in d["idiomas"]:
        g.falha("mutação não aplicável: STRX — o quadro não tem o idioma en")
        return
    D = {c: tomllib.loads(x) for c, x in t.items()}

    def com_excluido(m):
        m["controle_terminologico"]["excluidos"] = {"en": [excluido]}

    D_ex = DP.muta(D, com_excluido)
    t_ex = {**t, "controle_terminologico": ARQ.documento(D_ex["controle_terminologico"])}
    declarada = (ctx.texto_termos.rstrip("\n") +
                 '\n\n[[termos]]\nfaceta = "excluidos"\nidioma = "en"\n'
                 f'termo = "{excluido}"\ncontagem = "nao_contavel"\n'
                 'origem = "autoteste"\n')
    cx_ex = DP.com_dados(ctx, t_ex).com_termos(declarada)
    mem = cx_ex.com_destino_em_memoria()
    linhas = []
    cod = gera(mem, gravar=False, saida=linhas.append)
    texto = "\n".join(linhas)
    g.testa("termo excluído acrescentado: `expressoes gerar` mostra a STRX a acrescentar "
            "com o termo",
            cod == R and "STRX" in texto and excluido in texto and "acrescentar" in texto,
            f"{cod.name} {texto[:200]!r}")

    mem = cx_ex.com_destino_em_memoria()
    linhas = []
    cod = gera(mem, gravar=True, saida=linhas.append)
    depois = mem._destino[("protocolo", "expressoes")]
    D_gravado = {**D_ex, "expressoes": tomllib.loads(depois)}
    d_gravado = DP.com_dados(cx_ex, D_gravado).protocolo()
    g.testa("`expressoes gerar --gravar` grava a STRX com o termo e o plural da regra",
            cod == OK and "excluidos" in d_gravado["strings"]
            and d_gravado["strings"]["excluidos"]["id"] == "STRX"
            and excluido in d_gravado["strings"]["excluidos"]["termos"],
            f"{cod.name} {d_gravado.get('strings', {}).get('excluidos')}")

    # A STRX gravada segue as regras da STR visual: plural, ordem dos idiomas e da seção,
    # deduplicação exata entre idiomas e ausência de subsunção.
    d_sint = {"idiomas": ["pt", "en"], "excluidos": {
        "pt": ["trilha de aprendizagem"], "en": ["ontology"]}, "tabelas": [], "strings": {}}
    termos, ind = esperada_str(d_sint, "excluidos", Excecoes())
    g.testa("STRX esperada: ordem dos idiomas e da seção, com o plural logo após o termo",
            termos == ["trilha de aprendizagem", "trilhas de aprendizagem",
                       "ontology", "ontologies"] and not ind,
            f"{termos} {ind}")
    d_sub = {"idiomas": ["en"], "excluidos": {
        "en": ["ontology", "domain ontology"]}, "tabelas": [], "strings": {}}
    termos_sub, ind = esperada_str(d_sub, "excluidos", Excecoes())
    g.testa("STRX esperada não aplica subsunção",
            termos_sub == ["ontology", "ontologies", "domain ontology",
                           "domain ontologies"] and not ind,
            f"{termos_sub} {ind}")
    d_dup = {"idiomas": ["pt", "en"], "excluidos": {
        "pt": ["software"], "en": ["software"]}, "tabelas": [], "strings": {}}
    termos_dup, ind = esperada_str(d_dup, "excluidos", Excecoes())
    g.testa("STRX esperada deduplica a mesma grafia entre idiomas",
            termos_dup == ["software", "softwares"] and not ind,
            f"{termos_dup} {ind}")

    # STRX gravada editada à mão reprova a conferência do protocolo, nomeando a STRX.
    cx_both = cx_ex.com_arquivo("expressoes", depois)
    t_both = cx_both.arquivos_do_protocolo
    executa = DP.conferir_dados(cx_both)
    mutada = DP.troca_string(t_both, "excluidos",
                             lambda c: c.replace(f'"{excluido}"', '"termo inventado"', 1))
    g.espera("STRX gravada com termo inventado reprova a conferência", mutada, t_both,
             executa, R, ("STRX", "difere da STR gerada"))


def _str_de(idiomas, linhas, excecoes=()):
    """(STR esperada, indecidíveis) de uma faceta sintética, com as contagens `excecoes`
    {(termo, idioma): tabela}. `linhas` é {idioma: [termos livres]}."""
    vazio = {c: [] for c in LINHAS}
    faceta = {"id": "FX", "linhas": {i: dict(vazio) for i in idiomas}}
    for i, termos in linhas.items():
        faceta["linhas"][i][LINHAS[0]] = list(termos)
    d = {"idiomas": list(idiomas), "tabelas": [faceta]}
    return esperada_str(d, "FX", Excecoes(excecoes))


def plural_da_str(ctx, g):
    """STR esperada com o plural por regra (`geracao-das-strings`): o plural logo depois de
    cada termo, sem repetição, sem flexão do plural de outro, sem plural do subsumido, e o
    plural indecidível reprova a geração e a validação, com contraprova da guarda."""
    t, d = DP.textos(ctx), ctx.protocolo()
    nome = "STR esperada"
    por_regra = {("educação", "pt"): {"tipo": EXC_NAO_CONTAVEL, "origem": "autoteste"},
                 ("thesaurus", "en"): {"tipo": EXC_IRREGULAR, "formas": ["thesauri"],
                                       "origem": "autoteste"}}
    termos, ind = _str_de(["pt"], {"pt": ["trilha de aprendizagem"]})
    g.testa(f"{nome}: locução no singular traz o plural logo depois do termo",
            termos == ["trilha de aprendizagem", "trilhas de aprendizagem"] and not ind,
            f"{termos} {ind}")
    termos, ind = _str_de(["en"], {"en": ["thesaurus", "thesauri"]}, por_regra)
    g.testa(f"{nome}: plural já no quadro entra uma vez e não se flexiona de novo",
            termos == ["thesaurus", "thesauri"] and not ind, f"{termos} {ind}")
    termos, ind = _str_de(["pt"], {"pt": ["educação"]}, por_regra)
    g.testa(f"{nome}: termo não contável não ganha forma",
            termos == ["educação"] and not ind, f"{termos} {ind}")
    termos, ind = _str_de(["en"], {"en": ["ontology", "domain ontology"]})
    g.testa(f"{nome}: o subsumido não entra pelo plural",
            termos == ["ontology", "ontologies"] and not ind, f"{termos} {ind}")

    # STR do protocolo sem o plural: reprova, e a gravação a regenera.
    f1 = d["facetas"][0]["id"]
    executa = DP.conferir_dados(ctx)
    excecoes = le_excecoes(ctx)
    plurais = [x for x in esperada_str(d, f1, excecoes)[0] if x not in nucleo(d, f1)]
    if not plurais:
        g.falha("mutação não aplicável: STR sem plural no protocolo — a primeira faceta não "
                "tem forma de plural")
    else:
        forma = plurais[0]
        sem = DP.troca_string(t, f1, lambda c: c.replace(f' OR "{forma}"', "", 1))
        g.espera("STR do protocolo sem o plural", sem, t, executa, R,
                 ("difere da STR gerada", "a menos", repr(forma)))
        cod, depois = _grava_em_copia(ctx, sem)
        g.testa("gravação acrescenta o plural à STR e preserva o restante byte a byte",
                sem != t and cod == OK and depois == t["expressoes"],
                f"código {cod.name}, {'igual' if depois == t['expressoes'] else 'diferente'} "
                f"do documento corrente")

    # Plural indecidível: reprova a geração e a validação, nomeando faceta, termo, idioma e
    # motivo; sem exceção declarada, e a gravação não grava.
    if "en" not in d["idiomas"]:
        g.falha("mutação não aplicável: plural indecidível — o quadro não tem o idioma en")
        return
    locucao = "body of knowledge"
    com_locucao = DP.troca_lista(t, f1, R_LIVRE.interno, "en", lambda c: c + [locucao])
    nomeia = (f1, repr(locucao), "en", "locução com preposição")

    def reprova(textos, termos=None):
        cx = DP.com_dados(ctx, textos)
        if termos is not None:
            cx = cx.com_termos(termos)
        mem = cx.com_destino_em_memoria()
        linhas = []
        with em_acoes():
            cod = gera(mem, gravar=True, saida=linhas.append)
            acoes_ultimas[:] = acoes_do_coletor()
        texto = "\n".join(linhas)
        detalhe[:] = [cod.name, texto[-200:]]
        return (cod == R and all(x in texto for x in nomeia)
                and mem._destino[("protocolo", "expressoes")] == textos["expressoes"])

    detalhe, acoes_ultimas = [], []

    g.testa("plural indecidível sem exceção: `expressoes gerar --gravar` reprova, nomeia "
            "faceta, termo, idioma e motivo, e não grava",
            reprova(com_locucao), f"{nomeia} {detalhe}")
    g.testa("plural indecidível sem exceção declara declarar a contagem e `expressoes gerar "
            "--gravar`",
            len(acoes_ultimas) == 1 and "declarar a contagem" in acoes_ultimas[0]
            and "expressoes gerar --gravar" in acoes_ultimas[0], f"{acoes_ultimas!r}")
    g.espera("plural indecidível sem exceção: `protocolo validar --expressoes` reprova",
             com_locucao, t, executa, R, nomeia)
    declarada = (ctx.texto_termos.rstrip("\n") + f'\n\n[[termos]]\nfaceta = "{f1}"\n'
                 f'idioma = "en"\ntermo = "{locucao}"\ncontagem = "irregular"\n'
                 f'formas = ["bodies of knowledge"]\norigem = "autoteste"\n')
    cx_d = DP.com_dados(ctx, com_locucao).com_termos(declarada)
    termos, ind = esperada_str(cx_d.protocolo(), f1, le_excecoes(cx_d))
    g.testa("exceção declarada: a geração não reprova pelo termo e a STR traz as formas "
            "declaradas",
            not reprova(com_locucao, declarada) and not ind
            and "bodies of knowledge" in termos
            and termos.index("bodies of knowledge") == termos.index(locucao) + 1,
            f"{ind} {termos[:4]}")
    original = geracao.esperada_str
    geracao.esperada_str = lambda *a: (original(*a)[0], [])
    try:
        desligada = reprova(com_locucao)
    finally:
        geracao.esperada_str = original
    g.testa("com a guarda do plural indecidível desligada, o caso falharia (a geração não "
            "reprova)", not desligada, "a reprovação continuou sem a guarda")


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
            f"{comp.get(d['expressao_geral'], '')[:120]}")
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
    originais = set(nucleo(d, fid0))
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
    """`strings gerar --gravar` sobre o destino em memória, com a escrita do alvo forçada a
    falhar no meio: a `Contexto.grava` em memória grava o alvo num dict, e a falha antes da
    atribuição deixa o destino exatamente como estava (a atomicidade de arquivo em disco é do
    adapter, provada em `entidades`).

    Devolve (destino intacto, exceção propagada)."""
    from ..contexto import Contexto                                  # noqa: PLC0415
    mem = DP.com_dados(ctx, textos).com_destino_em_memoria()
    alvo = ("protocolo", "expressoes")
    antes = mem._destino[alvo]

    def falha(self, *_):
        raise OSError("gravação interrompida (autoteste)")

    original = Contexto._grava_um
    Contexto._grava_um = falha
    erro = False
    try:
        try:
            gera(mem, gravar=True, saida=lambda *_: None)
        except OSError:
            erro = True
    finally:
        Contexto._grava_um = original
    return mem._destino[alvo] == antes, erro
