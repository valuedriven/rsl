"""Autoteste da organização por entidades: o caminho literal fora do `config.toml`, a
dessincronia do quadro e do arquivo de termos, `equivale`, a escolha por base no termo e a
forma radical derivada.

Tudo sobre cópias em memória ou em diretório temporário, com caminhos que não são os do projeto.
Cada conferência tem um caso que falha quando ela é desligada.
"""

import copy
import pathlib
import tempfile

from .. import coerencia as CO
from .. import config as C
from ..saida import Saida
from ..arquivos import grava_varios
from ..termos import consistencia as CN
from ..termos import registro as R
from ..dominio.expressoes import I_STR
from ..dominio.questoes import I_FCT
from . import ident
from .fontes import com_fonte, fonte_de


# ------------------------------------------------------------------- caminho literal
def caminho_literal(ctx, g):
    """O caminho resolvido de uma chave, escrito em arquivo versionado, reprova nomeando
    arquivo, linha e chave; o mesmo com marcador (`<base>`, `{base}`, `*`) reprova pela chave;
    a chave citada, o
    `config.toml` e as changes ficam fora, e caminho fora das pastas, caminho sem chave ou
    endereço não reprovam.
    O caminho do caso não é o do projeto: a chave é apontada para um nome de ensaio."""
    d = ctx.protocolo()
    from ..config import Configuracao                               # noqa: PLC0415
    ensaio = f"{ctx.config.valor('guia.pasta')}/guia_do_ensaio.md"
    cfg = Configuracao(ctx.config.com("guia.fluxo", ensaio), ctx.config.arquivo)
    # As citações se montam das chaves, sem escrever o caminho no fonte: o próprio autoteste é
    # arquivo versionado, e um caminho literal aqui reprovaria a conferência que ele prova.
    perda = f"{cfg.valor('saidas.pasta')}/{cfg.valor('saidas.perda')}".replace("{base}",
                                                                              "<base>")
    formas = [perda.replace("<base>", forma) for forma in ("<base>", "{base}", "*")]
    endereco = "https://exemplo.org/" + cfg.valor("relato.protocolo")
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        cfg = Configuracao(ctx.config.com("guia.fluxo", ensaio), ctx.config.arquivo,
                           raiz=raiz)
        (raiz / "a.md").write_text(f"linha 1\nver {ensaio} para o guia\n", encoding="utf-8")
        (raiz / "b.md").write_text("ver `[guia] fluxo` para o guia\n", encoding="utf-8")
        (raiz / "m.md").write_text(
            "\n".join(f"a perda em `{forma}`" for forma in formas) + "\n", encoding="utf-8")
        (raiz / "n.md").write_text(
            f"código em `src/rsl/busca/`, protocolo em `{endereco}` e arquivo sem chave em "
            f"`{cfg.valor('temporarios.pasta')}/sem_chave.csv`\n", encoding="utf-8")
        (raiz / cfg.nome).write_text(f"guia = {ensaio}\n", encoding="utf-8")
        (raiz / "openspec" / "changes").mkdir(parents=True)
        (raiz / "openspec" / "changes" / "c.md").write_text(f"{ensaio}\n", encoding="utf-8")
        arquivos = ["a.md", "b.md", "m.md", "n.md", cfg.nome,
                    "openspec/changes/c.md"]
        achados = CO.problemas_caminho_literal(cfg, d, arquivos=arquivos)
        desligada = CO.problemas_caminho_literal(cfg, d, ligada=False, arquivos=arquivos)
    textos = [str(p) for p in achados]
    g.testa("caminho literal: o arquivo versionado que escreve o caminho reprova, nomeando "
            "arquivo, linha e a chave a citar",
            any("a.md:2" in t and "`[guia] fluxo`" in t for t in textos), f"{textos}")
    g.testa("caminho literal: o caminho com marcador reprova em cada forma (`<base>`, `{base}`, "
            "`*`), nomeando a chave da saída",
            all(any(f"m.md:{n}:" in t and "`[saidas] perda`" in t for t in textos)
                for n in (1, 2, 3)), f"{textos}")
    g.testa("caminho literal: a chave citada, o `config.toml` e as changes não reprovam",
            all(t.split(":")[0] not in ("b.md", cfg.nome, "openspec/changes/c.md")
                for t in textos), f"{textos}")
    g.testa("caminho literal: caminho fora das pastas de seção, caminho sem chave e endereço "
            "com esquema não reprovam", not any(t.startswith("n.md:") for t in textos),
            f"{textos}")
    g.testa("caminho literal: com a conferência desligada, o caminho literal e o do "
            "marcador passariam (os casos falhariam)", desligada == [],
            f"{desligada}")
    # Chave nova: o conjunto deriva do esquema, então acrescentar a chave à cópia basta para a
    # conferência reprovar o caminho dela, sem que a conferência seja alterada.
    original_esquema = C.ESQUEMA
    nova = "nova_chave_do_ensaio"
    C.ESQUEMA = {**original_esquema,
                 "protocolo": (*original_esquema["protocolo"], nova)}
    try:
        caminho_novo = f"{cfg.valor('protocolo.pasta')}/{nova}.md"
        with tempfile.TemporaryDirectory() as tmp_n:
            raiz_n = pathlib.Path(tmp_n)
            cfg_n = Configuracao(ctx.config.com(f"protocolo.{nova}", caminho_novo),
                                 ctx.config.arquivo, raiz=raiz_n)
            (raiz_n / "k.md").write_text(f"o guia novo em `{caminho_novo}`\n",
                                         encoding="utf-8")
            achados_n = CO.problemas_caminho_literal(cfg_n, d, arquivos=["k.md"])
        textos_n = [str(p) for p in achados_n]
        g.testa("caminho literal: chave nova no esquema reprova pelo caminho dela, sem "
                "alterar a conferência",
                any("k.md:1" in t and f"`[protocolo] {nova}`" in t for t in textos_n),
                f"{textos_n}")
    finally:
        C.ESQUEMA = original_esquema
    arquivos_reais = CO.arquivos_versionados()
    g.testa("caminho literal: a lista de arquivos vem da árvore, sem `.git` nem o que o "
            ".gitignore ignora",
            bool(arquivos_reais) and not any(x.startswith(".git/") for x in arquivos_reais)
            and not any(x.endswith(".pyc") for x in arquivos_reais), f"{len(arquivos_reais)}")


# ------------------------------------------------ dessincronia do quadro e do arquivo
def dessincronia(ctx, g):
    """A tabela sem termo no quadro, o termo do quadro sem tabela no arquivo de termos e o
    arquivo ausente são dessincronia, e a mensagem traz o comando que sincroniza."""
    d = ctx.protocolo()
    lidas = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    nome = lidas[0]["termo_informado"]

    def problemas(tabelas, ausente=False):
        return CN.problemas_sincronia(d, tabelas, ausente)
    g.testa("dessincronia: o arquivo com uma tabela por termo do quadro não reprova",
            problemas(lidas) == [], f"{problemas(lidas)[:1]}")
    achado = problemas(lidas[1:])
    g.testa("dessincronia: termo do quadro sem tabela no arquivo de termos é nomeado",
            len(achado) == 1 and repr(nome) in achado[0] and "arquivo de termos" in achado[0]
            and "termos validar --gravar" in achado[0], f"{achado}")
    excedente = lidas + [{"faceta": lidas[0]["faceta"], "idioma": lidas[0]["idioma"],
                          "termo_informado": "termo fora do quadro do autoteste"}]
    achado = problemas(excedente)
    g.testa("dessincronia: tabela sem termo no quadro reprova, e o comando de sincronia vem "
            "na mensagem",
            len(achado) == 1 and "sem termo no quadro" in achado[0]
            and "termos validar --gravar" in achado[0], f"{achado}")
    achado = problemas(None, ausente=True)
    g.testa("dessincronia: arquivo de termos ausente é um problema só",
            len(achado) == 1 and "ausente" in achado[0], f"{achado}")
    g.testa("dessincronia: sem a conferência a tabela excedente passaria (o caso falharia)",
            problemas(lidas) == [] and bool(problemas(excedente)))


# ------------------------------------------------------------------------- equivale
def equivale(ctx, g):
    """`equivale` do arquivo de termos: o termo citado é do quadro, da mesma faceta e de outro
    idioma, na forma `<termo> (<idioma>)`; a citação fora disso reprova nomeando a tabela."""
    d = ctx.protocolo()
    lidas = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    par = next(((f, i, j, a, b) for f in d["tabelas"] for i in d["idiomas"]
                for j in d["idiomas"] if i != j
                for a in f["termos"][i][:1] for b in f["termos"][j][:1]), None)
    if par is None:
        g.nao_executa("nenhuma faceta tem termo em dois idiomas", quantos=5)
        return
    f, i, j, a, b = par
    outra = next(((x, t) for x in d["tabelas"] if x["id"] != f["id"]
                  for t in x["termos"][j][:1]), None)

    def com(citado, idioma=i):
        tabelas = [dict(t) for t in lidas]
        for t in tabelas:
            if R.chave(t["faceta"], t["idioma"], t["termo_informado"]) == R.chave(f["id"], idioma, a):
                t["equivale"] = [citado]
        return CN.problemas_equivale(d, tabelas)
    g.testa("equivale: o termo do quadro, da mesma faceta e de outro idioma, não reprova",
            com(f"{b} ({j})") == [], f"{com(f'{b} ({j})')}")
    achado = com(f"{b} ({i})")
    g.testa("equivale: termo no mesmo idioma da tabela reprova",
            len(achado) == 1 and "mesmo idioma" in achado[0] and repr(a) in achado[0],
            f"{achado}")
    achado = com(f"termo que não existe ({j})")
    g.testa("equivale: termo ausente do quadro reprova, nomeando a tabela e o termo citado",
            len(achado) == 1 and "não é termo do quadro" in achado[0]
            and "termo que não existe" in achado[0] and repr(a) in achado[0], f"{achado}")
    achado = com(b)
    g.testa("equivale: citação fora da forma `<termo> (<idioma>)` reprova",
            len(achado) == 1 and "fora da forma" in achado[0], f"{achado}")
    if outra is None:
        g.nao_executa("só uma faceta tem termo no idioma de comparação")
    else:
        x, t = outra
        achado = com(f"{t} ({j})")
        g.testa("equivale: termo de outra faceta reprova, dizendo em qual está",
                len(achado) == 1 and x["id"] in achado[0], f"{achado}")


# ---------------------------------------------- `reducao` e `subconjuntos` no termo
def escolha_por_base(ctx, g):
    """`reducao` e `subconjuntos` da tabela do termo: a base é da tabela de bases, o motivo
    não é vazio, e o id é declarado em `[[subconjuntos]]` da base, para a faceta do termo; sem
    esses defeitos a leitura da base passa. Sem a conferência, os defeitos passariam."""
    import tomllib                                                  # noqa: PLC0415
    from ..adaptadores import pasta as FO                          # noqa: PLC0415
    from . import resultado                                         # noqa: PLC0415
    from .textos import toml_de                                     # noqa: PLC0415
    d = ctx.protocolo()
    dado = tomllib.loads(ctx.texto_termos)
    escolhida = next(((b["sigla"], s) for b in d["bases"]
                      for s in fonte_de(ctx, d, b["sigla"]).get("subconjuntos", [])), None)
    if escolhida is None or not dado.get("termos"):
        g.nao_executa("nenhuma base declara `[[subconjuntos]]`, ou o arquivo de termos está "
                      "vazio", quantos=8)
        return
    sigla, sub = escolhida
    alvo = next((t for t in dado["termos"] if t["faceta"] == sub["faceta"]), None)
    outra = next((t for t in dado["termos"] if t["faceta"] != sub["faceta"]), None)
    if alvo is None:
        g.nao_executa("nenhum termo na faceta do subconjunto", quantos=8)
        return

    def le(mexe, termo=alvo):
        m = copy.deepcopy(dado)
        mexe(m["termos"][dado["termos"].index(termo)])
        cx = ctx.com_termos(toml_de(m["termos"], "termos")
                            + (("\n" + toml_de(m["palavras"], "palavras"))
                               if m.get("palavras") else ""))
        cod, msgs = resultado(lambda: FO.le_fonte(cx, d, sigla))
        return cod, msgs

    def reprova(mexe, *trechos, termo=alvo):
        cod, msgs = le(mexe, termo)
        ok = cod == Saida.PROTOCOLO_ILEGIVEL and all(any(x in m for m in msgs)
                                                     for x in trechos)
        return ok, f"{cod.name} {msgs[:1]}"
    cod, msgs = le(lambda t: t.update({"reducao": {sigla: "motivo de ensaio"},
                                       "subconjuntos": {sigla: [sub["id"]]}}))
    g.testa("controle: `reducao` e `subconjuntos` válidos não reprovam a leitura da base",
            cod != Saida.PROTOCOLO_ILEGIVEL, f"{cod.name} {msgs[:1]}")
    ok, det = reprova(lambda t: t.update({"reducao": {"base-inexistente": "x"}}),
                      "'base-inexistente'", "`reducao`", "arquivo de termos")
    g.testa("`reducao` de sigla fora da tabela de bases reprova, nomeando campo e base", ok, det)
    ok, det = reprova(lambda t: t.update({"subconjuntos": {"base-inexistente": [sub["id"]]}}),
                      "'base-inexistente'", "`subconjuntos`")
    g.testa("`subconjuntos` de sigla fora da tabela de bases reprova", ok, det)
    ok, det = reprova(lambda t: t.update({"reducao": {sigla: "  "}}), repr(sigla), "motivo vazio")
    g.testa("`reducao` com motivo vazio reprova, nomeando a base", ok, det)
    sub_inexistente = f"{ident(I_STR, 99)}z"
    ok, det = reprova(lambda t: t.update({"subconjuntos": {sigla: [sub_inexistente]}}), repr(sigla),
                      f"'{sub_inexistente}'", "`subconjuntos`")
    g.testa("id de subconjunto não declarado na base reprova, nomeando base e id", ok, det)
    if outra is None:
        g.nao_executa("sem termo de outra faceta", quantos=1)
    else:
        ok, det = reprova(lambda t: t.update({"subconjuntos": {sigla: [sub["id"]]}}),
                          sub["id"], "faceta", termo=outra)
        g.testa("id de subconjunto de outra faceta reprova", ok, det)
    original = FO._valida_escolha_por_base
    FO._valida_escolha_por_base = lambda *a, **k: None
    try:
        passa = [not reprova(m)[0] for m in (
            lambda t: t.update({"reducao": {"base-inexistente": "x"}}),
            lambda t: t.update({"reducao": {sigla: "  "}}),
            lambda t: t.update({"subconjuntos": {sigla: [sub_inexistente]}}))]
    finally:
        FO._valida_escolha_por_base = original
    g.testa("com a conferência desligada, sigla desconhecida, motivo vazio e id não declarado "
            "passariam (os casos falhariam)", all(passa), f"{passa}")


# ----------------------------------------- forma radical derivada e subconjuntos montados
def forma_radical_derivada(ctx, g):
    """A forma radical da base é derivada da STR (os termos que nenhum outro alcança, menos os
    reduzidos), e os subconjuntos se montam das tabelas dos termos: o termo alcançado fica fora,
    o novo e não alcançado entra, o reduzido sai; `termos` em `[[radical]]` e
    `[[formas_da_base]]` reprovam; o ensaio de `buscas gerar` lista o que entra e o que sai da
    forma radical e dos subconjuntos em relação ao procedimento gravado. Sem a conferência, ou
    sem a lista do ensaio, os casos falhariam."""
    import tomllib                                                  # noqa: PLC0415
    from .. import sincronia as SI                                  # noqa: PLC0415
    from ..adaptadores import gera, gera_base, pasta as FO          # noqa: PLC0415
    from ..cobertura import _mesmo_termo, _radical_alcanca          # noqa: PLC0415
    from ..geracao import idiomas_do_termo                          # noqa: PLC0415
    from . import resultado                                         # noqa: PLC0415
    from .textos import toml_de                                     # noqa: PLC0415
    d = ctx.protocolo()
    sigla = next((b["sigla"] for b in d["bases"]
                  if fonte_de(ctx, d, b["sigla"]).get("radical")
                  and fonte_de(ctx, d, b["sigla"]).get("subconjuntos")), None)
    if sigla is None:
        g.nao_executa("nenhuma base declara `[[radical]]` e `[[subconjuntos]]`", quantos=12)
        return
    dado = fonte_de(ctx, d, sigla)
    rad, sub = dado["radical"][0], dado["subconjuntos"][0]
    fid = rad["faceta"]
    idiomas = dado["cobertura"]["idiomas"][fid]
    idioma = idiomas[0]
    termos_arq = tomllib.loads(ctx.texto_termos)

    def com_termos(mexe, termo):
        m = copy.deepcopy(termos_arq)
        mexe(m["termos"][termos_arq["termos"].index(termo)])
        return ctx.com_termos(toml_de(m["termos"], "termos")
                              + (("\n" + toml_de(m["palavras"], "palavras"))
                                 if m.get("palavras") else ""))

    def literais_de(cx, dd):
        _, comp, _ = gera_base(cx, dd, sigla)
        return comp, list(comp.strings[fid]["termos"])

    comp0, base = literais_de(ctx, d)
    idioma_de = idiomas_do_termo(d, fid)
    str_ = [t for t in d["strings"][fid]["literais"]
            if any(i in idiomas for i in idioma_de.get(t, []))]
    reduzidos = {t["termo"] for t in termos_arq["termos"]
                 if t["faceta"] == fid and sigla in t.get("reducao", {})}
    fora = [t for t in str_ if t not in base and t not in reduzidos]
    alcancado = all(any(_radical_alcanca(t, r) or _mesmo_termo(t, r) for r in base
                        if r != t) for t in fora)
    nenhum_alcanca = not any(_radical_alcanca(a, b) and a != b for a in base for b in base
                             if _conteudo_diferente(a, b))
    g.testa(f"forma radical derivada: todo termo da STR fora dela, e não reduzido, é alcançado "
            f"por um dela, e nenhum dela é alcançado por outro [{sigla}, {fid}]",
            bool(base) and alcancado and nenhum_alcanca and set(base) <= set(str_),
            f"forma radical {base}, fora {fora}")
    g.testa("a forma radical da base lê os termos do arquivo de termos, não da pasta da base",
            comp0.strings[fid]["termos"] == base and "termos" not in dado["radical"][0],
            f"{dado['radical'][0]}")

    # O termo novo da STR: alcançado por um da forma radical fica fora; isolado entra.
    d_x = copy.deepcopy(d)
    alcancado_novo, isolado = f"{base[0]} autoteste", "zzz autoteste isolado"
    tabela = next(f for f in d_x["tabelas"] if f["id"] == fid)
    for novo in (alcancado_novo, isolado):
        d_x["strings"][fid]["literais"].append(novo)
        tabela["linhas"][idioma]["livre"].append(novo)
    _, com_novos = literais_de(ctx, d_x)
    g.testa("termo da STR alcançado por outro da forma radical fica fora dela",
            alcancado_novo not in com_novos and base[0] in com_novos, f"{com_novos[-3:]}")
    g.testa("termo novo da STR que nenhum outro alcança entra na forma radical",
            isolado in com_novos, f"{com_novos[-3:]}")

    # O termo reduzido na base sai da forma radical (a redução é da tabela do termo).
    reduzido = base[-1]
    alvo = next(t for t in termos_arq["termos"] if t["faceta"] == fid
                and t["termo"] == reduzido and t["idioma"] in idiomas)
    cx_red = com_termos(lambda t: t.update({"reducao": {sigla: "redução de ensaio"}}), alvo)
    _, sem_reduzido = literais_de(cx_red, d)
    g.testa("termo reduzido na base, na tabela do termo, sai da forma radical",
            reduzido in base and reduzido not in sem_reduzido, f"{sem_reduzido}")

    # Lista escrita à mão: `termos` em `[[radical]]` e `[[formas_da_base]]` reprovam.
    bruta = ctx.fonte_bruta(sigla, ctx.config.fonte(sigla))

    def le(arquivo, texto, trecho):
        arquivos = dict(bruta["arquivos"])
        arquivos[arquivo] = texto
        cx = ctx.com_fontes({sigla: {"arquivos": arquivos, "estranhos": bruta["estranhos"]}})
        cod, msgs = resultado(lambda: FO.le_fonte(cx, d, sigla))
        return (cod == Saida.PROTOCOLO_ILEGIVEL and any(trecho in m for m in msgs),
                f"{cod.name} {msgs[:1]}")
    estrategia = bruta["arquivos"]["estrategia"]
    com_lista = estrategia.replace("[[radical]]\n", f'[[radical]]\ntermos = ["{base[0]}"]\n', 1)
    ok, det = le("estrategia", com_lista, "termos")
    g.testa("`termos` em `[[radical]]` reprova, nomeando o campo como desconhecido",
            com_lista != estrategia and ok, det)
    forma = bruta["arquivos"]["adaptador"].rstrip("\n") + (
        f'\n\n[[formas_da_base]]\nfaceta = "{fid}"\nforma = "forma-de-ensaio"\n'
        'motivo = "ensaio"\n')
    ok, det = le("adaptador", forma, "formas_da_base")
    g.testa("`[[formas_da_base]]` no adaptador reprova como tabela desconhecida", ok, det)
    original = FO.valida_esquema
    FO.valida_esquema = lambda *a, **k: None
    try:
        passa, _ = le("estrategia", com_lista, "termos")
    finally:
        FO.valida_esquema = original
    g.testa("com a conferência do esquema desligada, `termos` em `[[radical]]` passaria (o "
            "caso falharia)", not passa)

    # O ensaio lista o que entra e o que sai da forma radical e dos subconjuntos.
    def ensaio(cx):
        linhas = []
        codigo = gera(cx, [sigla], saida=linhas.append)
        return codigo, [x for x in linhas if x.startswith("  lista ")]
    codigo, listas = ensaio(ctx)
    g.testa("ensaio sem mudança no arquivo de termos: nenhuma lista muda",
            codigo == Saida.OK and not listas, f"{codigo.name} {listas[:2]}")
    codigo, listas = ensaio(cx_red)
    g.testa("ensaio: o termo que sai da forma radical é listado, com base, faceta e lista, e "
            "o ensaio reprova",
            codigo == Saida.REPROVADO and any(
                sigla in x and fid in x and "forma radical" in x and "sai" in x
                and repr(reduzido) in x for x in listas), f"{codigo.name} {listas[:3]}")
    _, comp_s, _ = gera_base(ctx, d, sigla)
    novo_sub = next((t for t in termos_arq["termos"]
                     if t["faceta"] == sub["faceta"] and t["idioma"] in
                     dado["cobertura"]["idiomas"].get(sub["faceta"], [])
                     and t["termo"] not in comp_s.subconjuntos[sub["id"]]["termos"]
                     and sigla not in t.get("subconjuntos", {})), None)
    if novo_sub is None:
        g.nao_executa("nenhum termo fora do subconjunto na faceta dele", quantos=2)
    else:
        cx_sub = com_termos(lambda t: t.update({"subconjuntos": {sigla: [sub["id"]]}}),
                            novo_sub)
        codigo, listas = ensaio(cx_sub)
        g.testa("ensaio: o termo que entra no subconjunto é listado, e o ensaio reprova",
                codigo == Saida.REPROVADO and any(
                    sigla in x and sub["faceta"] in x and sub["id"] in x and "entra" in x
                    and repr(novo_sub["termo"]) in x for x in listas),
                f"{codigo.name} {listas[:3]}")
        original = SI.diferenca_das_listas
        import rsl.adaptadores.procedimento as PR                   # noqa: PLC0415
        PR.diferenca_das_listas = lambda *a, **k: []
        try:
            _, desligada = ensaio(cx_sub)
        finally:
            PR.diferenca_das_listas = original
        g.testa("sem a lista do ensaio, o termo que entra no subconjunto não seria listado (o "
                "caso falharia)", desligada == [], f"{desligada}")


def _conteudo_diferente(a, b):
    """Os dois termos não são o mesmo (nem a mesma forma de número)."""
    from ..cobertura import _mesmo_termo                            # noqa: PLC0415
    return a != b and not _mesmo_termo(a, b)


# ------------------------------------------------- gravação dos dois arquivos de termos
def gravacao_dos_termos(ctx, g):
    """A sincronização do arquivo de termos acrescenta a tabela do termo novo e retira a do que
    saiu, preservando o resto byte a byte (comentários e `[[palavras]]`), e grava a consulta por bloco;
    a gravação de vários arquivos (`arquivos.grava_varios`) é tudo ou nada: se a segunda troca
    falha, o primeiro volta ao conteúdo anterior."""
    import os                                                       # noqa: PLC0415
    fid = ident(I_FCT, 1)
    texto = (f'# preâmbulo do pesquisador\n\n# nota do termo a\n[[termos]]\nfaceta = "{fid}"\n'
             'idioma = "pt"\ntermo = "a"\naceite_ReT = true\n\n[[termos]]\n'
             f'faceta = "{fid}"\n'
             'idioma = "pt"\ntermo = "saiu"\n\n# palavra\n[[palavras]]\nforma = "w"\n'
             'idioma = "en"\ncontagem = "nao_contavel"\norigem = "x"\n')
    quadro = [{"faceta": fid, "idioma": "pt", "termo_informado": "a"},
              {"faceta": fid, "idioma": "pt", "termo_informado": "novo"}]
    novo, acrescentadas, retiradas = R.sincroniza_texto_termos(texto, quadro)
    preservado = all(x in novo for x in (
        f'# preâmbulo do pesquisador\n\n# nota do termo a\n[[termos]]\nfaceta = "{fid}"\n'
        'idioma = "pt"\ntermo = "a"\naceite_ReT = true\n',
        '# palavra\n[[palavras]]\nforma = "w"\nidioma = "en"\ncontagem = "nao_contavel"\n'
        'origem = "x"\n'))
    g.testa("arquivo de termos: o termo novo ganha tabela, o que saiu perde a sua, e o resto "
            "(comentários, `aceite_ReT`, `[[palavras]]`) fica byte a byte",
            preservado and acrescentadas == [(fid, "pt", "novo")]
            and [t["termo"] for t in retiradas] == ["saiu"] and 'termo = "saiu"' not in novo
            and novo.index('termo = "novo"') < novo.index("[[palavras]]"), novo[:200])
    igual, nenhuma, nada = R.sincroniza_texto_termos(novo, quadro)
    g.testa("arquivo de termos já sincronizado: nada se reescreve",
            igual == novo and nenhuma == [] and nada == [])

    # A consulta gravada por bloco (design D1): só as linhas dos campos da consulta mudam, na
    # forma canônica logo depois da linha `termo`; a lista em várias linhas sai inteira;
    # comentário, contagem e decisão do pesquisador ficam; todo termo consultado recebe
    # `termo_adotado = ""` e o que aguarda aceite recebe também `aceite_ReT = ""`.
    consulta_a = {"consultado_em": "2026-12-01", "origem_da_consulta": "automática",
                  "termos_localizados": ["Novo (unesco)", "Outro (eric)"],
                  "termo_recomendado": "novo", "classificacao_recomendada": "descritor"}
    quadro_c = [
        dict(quadro[0], **consulta_a, aceite_ReT=True),
        {"faceta": fid, "idioma": "pt", "termo_informado": "nada",
         "consultado_em": "2026-12-01", "origem_da_consulta": "automática",
         "termos_localizados": ["sem sugestões"], "aceite_ReT": True},
        {"faceta": fid, "idioma": "pt", "termo_informado": "b",
         "consultado_em": "2026-12-01", "origem_da_consulta": "automática",
         "termos_localizados": ["X (unesco)"], "termo_recomendado": "x",
         "classificacao_recomendada": "descritor"},
        dict(quadro[1], **consulta_a),
        {"faceta": fid, "idioma": "pt", "termo_informado": "c"},
        {"faceta": fid, "idioma": "pt", "termo_informado": "d",
         "consultado_em": "2026-11-01", "origem_da_consulta": "manual",
         "termos_localizados": ["Y (eric)"], "termo_adotado": "y", "aceite_ReT": True},
    ]
    bloco_base = f'[[termos]]\nfaceta = "{fid}"\nidioma = "pt"\n'
    bloco_d = (bloco_base + 'termo = "d"\nconsultado_em = "2026-11-01"\n'
               'origem_da_consulta = "manual"\ntermos_localizados = [ "Y (eric)" ]  # à mão\n'
               '# decisão\ntermo_adotado = "y"\naceite_ReT = true\n')
    base = ('# nota de a\n' + bloco_base + 'termo = "a"\nconsultado_em = "2020-01-01"\n'
            'origem_da_consulta = "automática"\ntermos_localizados = [\n  "Antigo (unesco)",\n'
            '  "Velho (eric)",\n]\n# decisão de a\naceite_ReT = true\ncontagem = '
            '"nao_contavel"\norigem = "x"\n\n'
            + bloco_base + 'termo = "nada"\n\n'
            + bloco_base + 'termo = "b"\ncontagem = "nao_contavel"\norigem = "x"\n\n'
            + bloco_base + 'termo = "c"\n\n' + bloco_d)
    esperado_a = ('# nota de a\n' + bloco_base + 'termo = "a"\nconsultado_em = "2026-12-01"\n'
                  'origem_da_consulta = "automática"\ntermos_localizados = ["Novo (unesco)", '
                  '"Outro (eric)"]\ntermo_recomendado = "novo"\nclassificacao_recomendada = "descritor"\n'
                  'termo_adotado = ""\n# decisão de a\naceite_ReT = true\ncontagem = '
                  '"nao_contavel"\norigem = "x"\n')

    def _gravado(fn=None):
        original = R._com_consulta
        if fn is not None:
            R._com_consulta = fn
        try:
            return R.sincroniza_texto_termos(base, quadro_c)[0]
        finally:
            R._com_consulta = original

    def _vazio(txt):
        return (esperado_a in txt
                and 'termo = "nada"\nconsultado_em = "2026-12-01"\norigem_da_consulta = '
                    '"automática"\ntermos_localizados = ["sem sugestões"]\ntermo_adotado = ""\n'
                    '\n' in txt
                and 'termo = "b"\nconsultado_em = "2026-12-01"\norigem_da_consulta = '
                    '"automática"\ntermos_localizados = ["X (unesco)"]\ntermo_recomendado = '
                    '"x"\nclassificacao_recomendada = "descritor"\ntermo_adotado = ""\naceite_ReT = ""\n'
                    'contagem = "nao_contavel"\norigem = "x"\n' in txt
                and 'termo = "novo"\nconsultado_em' in txt and txt.count('aceite_ReT = ""') == 2
                and 'termo = "c"\n\n' in txt and bloco_d in txt
                and "Antigo" not in txt and "Velho" not in txt)
    com = _gravado()
    g.testa("arquivo de termos: a consulta se grava por bloco, sem tocar comentário, contagem e "
            "decisão; a lista em várias linhas é substituída inteira; `termo_adotado = \"\"` "
            "em todo termo consultado (inclusive o sem sugestões) e `aceite_ReT = \"\"` só no "
            "que aguarda aceite; o bloco sem mudança fica byte a byte; a segunda passada não "
            "reescreve", _vazio(com)
            and R.sincroniza_texto_termos(com, quadro_c)[0] == com, com)
    g.testa("sem o editor de campos da consulta, a consulta não se grava (o caso falharia)",
            not _vazio(_gravado(lambda bloco, t, tabela: bloco)), "")

    with tempfile.TemporaryDirectory() as tmp:
        a, b = pathlib.Path(tmp) / "a.toml", pathlib.Path(tmp) / "b.toml"
        a.write_text("a antigo\n", encoding="utf-8")
        b.write_text("b antigo\n", encoding="utf-8")
        original = os.replace
        chamadas = []

        def falha_na_segunda(origem, destino):
            chamadas.append(destino)
            if len(chamadas) == 2:
                raise OSError("falha simulada")
            return original(origem, destino)
        os.replace = falha_na_segunda
        try:
            try:
                grava_varios([(a, "a novo\n"), (b, "b novo\n")])
                levantou = False
            except OSError:
                levantou = True
        finally:
            os.replace = original
        sobras = sorted(x.name for x in pathlib.Path(tmp).iterdir())
        g.testa("gravação de vários arquivos: a falha na segunda troca devolve o primeiro ao "
                "conteúdo anterior e não deixa temporário",
                levantou and a.read_text(encoding="utf-8") == "a antigo\n"
                and b.read_text(encoding="utf-8") == "b antigo\n"
                and sobras == ["a.toml", "b.toml"], f"{sobras}")
        # Gravação ingênua, uma depois da outra: o primeiro arquivo ficaria no estado novo.
        a.write_text("a antigo\n", encoding="utf-8")
        try:
            a.write_text("a novo\n", encoding="utf-8")
            raise OSError("falha simulada")
        except OSError:
            pass
        g.testa("sem o tudo ou nada, a falha na segunda gravação deixaria o primeiro arquivo "
                "alterado (o caso falharia)", a.read_text(encoding="utf-8") == "a novo\n")
