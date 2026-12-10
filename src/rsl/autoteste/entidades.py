"""Autoteste da organização por entidades: o caminho literal fora do `config.toml`, a
dessincronia dos dois arquivos de termos, `equivale`, `[[formas_da_base]]` com o termo de lista
fora do quadro e a sincronia das listas da estratégia.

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
from ..termos import registro as R
from .fontes import com_fonte, fonte_de


# ------------------------------------------------------------------- caminho literal
def caminho_literal(ctx, g):
    """O caminho resolvido de uma chave, escrito em arquivo versionado, reprova nomeando
    arquivo, linha e chave; o mesmo com marcador (`<base>`, `{base}`, `*`) reprova pela chave;
    o caminho de chave de seção retirada reprova pela chave que a substituiu; a chave citada, o
    `config.toml` e as changes ficam fora, e caminho fora das pastas, caminho sem chave ou
    endereço não reprovam.
    O caminho do caso não é o do projeto: a chave é apontada para um nome de ensaio."""
    d = ctx.protocolo()
    from ..config import Configuracao                               # noqa: PLC0415
    ensaio = f"{ctx.config.valor('protocolo.pasta')}/guia_do_ensaio.md"
    cfg = Configuracao(ctx.config.com("protocolo.guia", ensaio), ctx.config.arquivo)
    # As citações se montam das chaves, sem escrever o caminho no fonte: o próprio autoteste é
    # arquivo versionado, e um caminho literal aqui reprovaria a conferência que ele prova.
    perda = f"{cfg.valor('saidas.pasta')}/{cfg.valor('saidas.perda')}".replace("{base}",
                                                                              "<base>")
    formas = [perda.replace("<base>", forma) for forma in ("<base>", "{base}", "*")]
    retirada = "analise.sensibilidade".replace(".", "/")
    amostra = f"{retirada}_<base>.toml"
    endereco = "https://exemplo.org/" + cfg.valor("relato.protocolo")
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        (raiz / "a.md").write_text(f"linha 1\nver {ensaio} para o guia\n", encoding="utf-8")
        (raiz / "b.md").write_text("ver `[protocolo] guia` para o guia\n", encoding="utf-8")
        (raiz / "m.md").write_text(
            "\n".join(f"a perda em `{forma}`" for forma in formas) + "\n", encoding="utf-8")
        (raiz / "r.md").write_text(
            f"a amostra em `{amostra}`\n"
            f"e a antiga em `{retirada}.toml`\n", encoding="utf-8")
        (raiz / "n.md").write_text(
            f"código em `src/rsl/busca/`, protocolo em `{endereco}` e arquivo sem chave em "
            f"`{cfg.valor('temporarios.pasta')}/sem_chave.csv`\n", encoding="utf-8")
        (raiz / cfg.nome).write_text(f"guia = {ensaio}\n", encoding="utf-8")
        (raiz / "openspec" / "changes").mkdir(parents=True)
        (raiz / "openspec" / "changes" / "c.md").write_text(f"{ensaio}\n", encoding="utf-8")
        original = C.RAIZ
        C.RAIZ = raiz
        try:
            arquivos = ["a.md", "b.md", "m.md", "r.md", "n.md", cfg.nome,
                        "openspec/changes/c.md"]
            achados = CO.problemas_caminho_literal(cfg, d, arquivos=arquivos)
            desligada = CO.problemas_caminho_literal(cfg, d, ligada=False, arquivos=arquivos)
        finally:
            C.RAIZ = original
    textos = [str(p) for p in achados]
    g.testa("caminho literal: o arquivo versionado que escreve o caminho reprova, nomeando "
            "arquivo, linha e a chave a citar",
            any("a.md:2" in t and "`[protocolo] guia`" in t for t in textos), f"{textos}")
    g.testa("caminho literal: o caminho com marcador reprova em cada forma (`<base>`, `{base}`, "
            "`*`), nomeando a chave da saída",
            all(any(f"m.md:{n}:" in t and "`[saidas] perda`" in t for t in textos)
                for n in (1, 2, 3)), f"{textos}")
    g.testa("caminho literal: o caminho de chave de seção retirada reprova com e sem marcador, "
            "nomeando a chave que a substituiu",
            all(any(f"r.md:{n}:" in t and "`[execucao] sensibilidade`" in t for t in textos)
                for n in (1, 2)), f"{textos}")
    g.testa("caminho literal: a chave citada, o `config.toml` e as changes não reprovam",
            all(t.split(":")[0] not in ("b.md", cfg.nome, "openspec/changes/c.md")
                for t in textos), f"{textos}")
    g.testa("caminho literal: caminho fora das pastas de seção, caminho sem chave e endereço "
            "com esquema não reprovam", not any(t.startswith("n.md:") for t in textos),
            f"{textos}")
    g.testa("caminho literal: com a conferência desligada, o caminho literal, o do marcador e "
            "o da pasta retirada passariam (os casos falhariam)", desligada == [],
            f"{desligada}")
    # Chave nova: o conjunto deriva do esquema, então acrescentar a chave à cópia basta para a
    # conferência reprovar o caminho dela, sem que a conferência seja alterada.
    original_esquema = C.ESQUEMA
    nova = "nova_chave_do_ensaio"
    C.ESQUEMA = {**original_esquema,
                 "protocolo": (*original_esquema["protocolo"], nova)}
    try:
        caminho_novo = f"{cfg.valor('protocolo.pasta')}/{nova}.md"
        cfg_n = Configuracao(ctx.config.com(f"protocolo.{nova}", caminho_novo),
                             ctx.config.arquivo)
        with tempfile.TemporaryDirectory() as tmp_n:
            raiz_n = pathlib.Path(tmp_n)
            (raiz_n / "k.md").write_text(f"o guia novo em `{caminho_novo}`\n",
                                         encoding="utf-8")
            original_n = C.RAIZ
            C.RAIZ = raiz_n
            try:
                achados_n = CO.problemas_caminho_literal(cfg_n, d, arquivos=["k.md"])
            finally:
                C.RAIZ = original_n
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


# ---------------------------------------------------- dessincronia dos dois arquivos
def dessincronia(ctx, g):
    """A tabela que consta de um só dos dois arquivos (registro de consultas e arquivo de
    termos) é dessincronia que nomeia o arquivo em que falta; a tabela sem termo no quadro
    também; o termo do quadro sem tabela nos dois, também."""
    d = ctx.protocolo()
    lidas = R.le(ctx.texto_validacao, ctx.caminhos_termos)
    chave = R.chave_de(lidas[0])
    nome = lidas[0]["termo_informado"]

    def problemas(tabelas):
        return CO.problemas_sincronia(d, tabelas)
    g.testa("dessincronia: os dois arquivos com uma tabela por termo do quadro não reprovam",
            problemas(lidas) == [], f"{problemas(lidas)[:1]}")
    so_consultas = [({**t, "_em": {"consultas"}} if R.chave_de(t) == chave else t)
                    for t in lidas]
    achado = problemas(so_consultas)
    g.testa("dessincronia: termo só no registro de consultas é ausente do arquivo de termos",
            len(achado) == 1 and repr(nome) in achado[0] and "arquivo de termos" in achado[0]
            and "registro de consultas" not in achado[0], f"{achado}")
    so_termos = [({**t, "_em": {"termos"}} if R.chave_de(t) == chave else t) for t in lidas]
    achado = problemas(so_termos)
    g.testa("dessincronia: termo só no arquivo de termos é ausente do registro de consultas",
            len(achado) == 1 and repr(nome) in achado[0]
            and "registro de consultas" in achado[0], f"{achado}")
    excedente = lidas + [{"faceta": lidas[0]["faceta"], "idioma": lidas[0]["idioma"],
                          "termo_informado": "termo fora do quadro do autoteste",
                          "_em": {"consultas", "termos"}}]
    achado = problemas(excedente)
    g.testa("dessincronia: tabela sem termo no quadro reprova, e o comando de sincronia vem "
            "na mensagem",
            len(achado) == 1 and "sem termo no quadro" in achado[0]
            and "termos validar --gravar" in achado[0], f"{achado}")
    sem_marca = [{k: v for k, v in t.items() if k != "_em"} for t in so_consultas]
    g.testa("dessincronia: sem a marca do arquivo de origem a falta não se veria (o caso "
            "falharia)", problemas(sem_marca) == [], f"{problemas(sem_marca)}")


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
        return CO.problemas_equivale(d, tabelas)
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


# ----------------------------------------------- `[[formas_da_base]]` e listas da base
def formas_da_base(ctx, g):
    """`[[formas_da_base]]` e o termo das listas da estratégia: o termo de lista que não é do
    quadro nem forma declarada da base reprova; a forma declarada o permite; a forma que está
    no quadro, repetida ou de faceta inexistente reprova. Sem a conferência, o termo passaria."""
    from ..adaptadores import pasta as FO                                      # noqa: PLC0415
    from ..leitura import LINHAS                                    # noqa: PLC0415
    d = ctx.protocolo()
    sigla = next((b["sigla"] for b in d["bases"]
                  if fonte_de(ctx, d, b["sigla"]).get("subconjuntos")
                  or fonte_de(ctx, d, b["sigla"]).get("radical")), None)
    if sigla is None:
        g.nao_executa("nenhuma base tem lista à mão (`radical` ou `subconjuntos`)", quantos=6)
        return
    dado = fonte_de(ctx, d, sigla)
    lista = "subconjuntos" if dado.get("subconjuntos") else "radical"
    fid = dado[lista][0]["faceta"]
    idioma = (dado["cobertura"]["idiomas"].get(fid) or [d["idiomas"][0]])[0]
    no_quadro = next(t for c in LINHAS for f in d["tabelas"] if f["id"] == fid
                     for t in f["linhas"][idioma][c])
    novo = "forma-de-ensaio-fora-do-quadro"

    def reprova(mut, trecho):
        cx = com_fonte(ctx, sigla, mut)
        from . import resultado                                     # noqa: PLC0415
        cod, msgs = resultado(lambda: FO.le_fonte(cx, d, sigla))
        return cod == Saida.PROTOCOLO_ILEGIVEL and any(trecho in m for m in msgs), \
            f"{cod.name} {msgs[:1]}"

    def com_termo_na_lista(x):
        x = copy.deepcopy(x)
        x[lista][0]["termos"] = list(x[lista][0]["termos"]) + [novo]
        return x
    mut = com_termo_na_lista(dado)
    ok, det = reprova(mut, "não está no quadro da faceta nem é forma da base")
    g.testa(f"termo de lista fora do quadro e das formas reprova [{sigla}]", ok, det)
    declarada = copy.deepcopy(mut)
    declarada.setdefault("formas_da_base", []).append(
        {"faceta": fid, "forma": novo, "motivo": "forma de ensaio da base"})
    ok, det = reprova(declarada, "não está no quadro da faceta nem é forma da base")
    g.testa("a forma declarada em `[[formas_da_base]]` permite o termo da lista", not ok, det)
    no_q = copy.deepcopy(dado)
    no_q.setdefault("formas_da_base", []).append(
        {"faceta": fid, "forma": no_quadro, "motivo": "ensaio"})
    ok, det = reprova(no_q, "a forma está no quadro da faceta")
    g.testa("forma da base que está no quadro reprova, mandando citar o termo do quadro", ok,
            det)
    dupla = copy.deepcopy(declarada)
    dupla["formas_da_base"].append(dict(dupla["formas_da_base"][0]))
    ok, det = reprova(dupla, "declarada duas vezes")
    g.testa("forma da base repetida reprova", ok, det)
    fora = copy.deepcopy(dado)
    fora.setdefault("formas_da_base", []).append(
        {"faceta": "FCT99", "forma": novo, "motivo": "ensaio"})
    ok, det = reprova(fora, "a faceta não existe")
    g.testa("forma da base de faceta inexistente reprova", ok, det)
    original = FO._valida_formas_e_listas
    FO._valida_formas_e_listas = lambda *a, **k: {}
    try:
        ok, _ = reprova(mut, "não está no quadro da faceta nem é forma da base")
    finally:
        FO._valida_formas_e_listas = original
    g.testa("com a conferência desligada, o termo de lista fora do quadro passaria (o caso "
            "falharia)", not ok)


def sincronia_das_listas(ctx, g):
    """`base gerar` sincroniza as listas da `estrategia.toml` com o quadro e a STR: retira o
    termo de lista que saiu do quadro, e a forma declarada em `[[formas_da_base]]` fica; só o
    trecho afetado muda."""
    from .. import sincronia as SI                                  # noqa: PLC0415
    d = ctx.protocolo()
    sigla = next((b["sigla"] for b in d["bases"]
                  if fonte_de(ctx, d, b["sigla"]).get("subconjuntos")), None)
    if sigla is None:
        g.nao_executa("nenhuma base tem `subconjuntos`", quantos=4)
        return
    pasta = ctx.config.fonte(sigla)
    bruta = ctx.fonte_bruta(sigla, pasta)
    estrategia = bruta["arquivos"]["estrategia"]
    adaptador = bruta["arquivos"]["adaptador"]
    novo, acoes = SI.plano_da_base(ctx, d, sigla)
    g.testa(f"sincronia das listas: a fonte corrente está sincronizada [{sigla}]",
            novo is None and not acoes, f"{[SI.linha(a, sigla) for a in acoes][:2]}")
    import tomllib                                                  # noqa: PLC0415
    dado = tomllib.loads(estrategia)
    sub = dado["subconjuntos"][0]
    estranho = "termo-de-ensaio-que-saiu-do-quadro"
    linha_termos = next(x for x in estrategia.splitlines() if x.startswith("termos"))
    editada = estrategia.replace(linha_termos, linha_termos.rstrip()[:-1]
                                 + f', "{estranho}"]', 1)
    com = SI.com_estrategia(ctx, sigla, editada)
    novo, acoes = SI.plano_da_base(com, d, sigla)
    g.testa("sincronia das listas: o termo que não está no quadro nem na STR é retirado, e só "
            "o trecho da lista muda",
            any(a[0] == "retirar" and a[3] == estranho for a in acoes)
            and novo is not None and estranho not in novo
            and novo.replace(linha_termos, "") == estrategia.replace(linha_termos, ""),
            f"{acoes[:2]}")
    declarada = adaptador.rstrip("\n") + (
        f'\n\n[[formas_da_base]]\nfaceta = "{sub["faceta"]}"\nforma = "{estranho}"\n'
        'motivo = "forma de ensaio da base"\n')
    arquivos = dict(bruta["arquivos"])
    arquivos["estrategia"], arquivos["adaptador"] = editada, declarada
    com2 = ctx.com_fontes({sigla: {"arquivos": arquivos, "estranhos": bruta["estranhos"]}})
    novo2, acoes2 = SI.plano_da_base(com2, d, sigla)
    g.testa("sincronia das listas: a forma declarada em `[[formas_da_base]]` não é retirada",
            not any(a[0] == "retirar" and a[3] == estranho for a in acoes2),
            f"{acoes2[:2]}")
    original = SI._decide
    SI._decide = lambda *a, **k: []
    try:
        _, desligada = SI.plano_da_base(com, d, sigla)
    finally:
        SI._decide = original
    g.testa("com a sincronia desligada, o termo estranho ficaria na lista (o caso falharia)",
            desligada == [], f"{desligada}")


# ------------------------------------------------- gravação dos dois arquivos de termos
def gravacao_dos_termos(ctx, g):
    """A sincronização do arquivo de termos acrescenta a tabela do termo novo e retira a do que
    saiu, preservando o resto byte a byte (comentários e `[[palavras]]`); a gravação dos dois
    arquivos é tudo ou nada: se a segunda troca falha, o primeiro volta ao conteúdo anterior."""
    import os                                                       # noqa: PLC0415
    texto = ('# preâmbulo do pesquisador\n\n# nota do termo a\n[[termos]]\nfaceta = "FCT1"\n'
             'idioma = "pt"\ntermo = "a"\naceite_ReT = true\n\n[[termos]]\nfaceta = "FCT1"\n'
             'idioma = "pt"\ntermo = "saiu"\n\n# palavra\n[[palavras]]\nforma = "w"\n'
             'idioma = "en"\ncontagem = "nao_contavel"\norigem = "x"\n')
    quadro = [{"faceta": "FCT1", "idioma": "pt", "termo_informado": "a"},
              {"faceta": "FCT1", "idioma": "pt", "termo_informado": "novo"}]
    novo, acrescentadas, retiradas = R.sincroniza_texto_termos(texto, quadro)
    preservado = all(x in novo for x in (
        "# preâmbulo do pesquisador\n\n# nota do termo a\n[[termos]]\nfaceta = \"FCT1\"\n"
        "idioma = \"pt\"\ntermo = \"a\"\naceite_ReT = true\n",
        "# palavra\n[[palavras]]\nforma = \"w\"\nidioma = \"en\"\ncontagem = \"nao_contavel\"\n"
        "origem = \"x\"\n"))
    g.testa("arquivo de termos: o termo novo ganha tabela, o que saiu perde a sua, e o resto "
            "(comentários, `aceite_ReT`, `[[palavras]]`) fica byte a byte",
            preservado and acrescentadas == [("FCT1", "pt", "novo")]
            and [t["termo"] for t in retiradas] == ["saiu"] and 'termo = "saiu"' not in novo
            and novo.index('termo = "novo"') < novo.index("[[palavras]]"), novo[:200])
    igual, nenhuma, nada = R.sincroniza_texto_termos(novo, quadro)
    g.testa("arquivo de termos já sincronizado: nada se reescreve",
            igual == novo and nenhuma == [] and nada == [])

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
        g.testa("gravação dos dois arquivos: a falha na segunda troca devolve o primeiro ao "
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


# --------------------------------------------------------------------- `termos migrar`
def migracao(ctx, g):
    """`termos migrar`: a divisão dos campos do registro anterior entre os dois arquivos, a
    contagem das exceções de termo do quadro, a listagem do que não migra, a recusa quando o
    destino existe e a gravação tudo ou nada. O ensaio não grava. Os arquivos anteriores ficam
    em diretório temporário, com termos que não são os do projeto onde cabe."""
    import types                                                    # noqa: PLC0415
    from ..termos import migracao as M                              # noqa: PLC0415
    from .validacao import _ctx_temp, textos_de                     # noqa: PLC0415
    d = ctx.protocolo()
    fid, idioma, termo = next(R.termos_do_quadro(d))
    saiu, fora_flexao = "termo que saiu do quadro (autoteste)", "termo-fora-do-quadro"
    with tempfile.TemporaryDirectory() as tmp:
        raiz = pathlib.Path(tmp)
        anterior = raiz / "validacao_anterior.toml"
        anterior.write_text(
            f'[[termos]]\nfaceta = "{fid}"\nidioma = "{idioma}"\ntermo = "{termo}"\n'
            f'consultado_em = "2026-01-01T00:00:00-03:00"\n'
            f'termos_recomendados = ["{termo} (autoteste)"]\nparecer_ReT = "ok"\n'
            f'termo_adotado = "{termo} adotado"\nrecusa_padronizacao = "motivo do ReT"\n\n'
            f'[[termos]]\nfaceta = "{fid}"\nidioma = "{idioma}"\ntermo = "{saiu}"\n'
            f'consultado_em = "2026-01-01T00:00:00-03:00"\n', encoding="utf-8")
        flexoes = raiz / "flexoes_anterior.toml"
        flexoes.write_text(
            f'[[excecoes]]\ntermo = "{termo}"\nidioma = "{idioma}"\ntipo = "nao_contavel"\n'
            f'origem = "autoteste"\n\n[[excecoes]]\ntermo = "{fora_flexao}"\nidioma = "en"\n'
            f'tipo = "nao_contavel"\norigem = "autoteste"\n', encoding="utf-8")
        ctx_t, caminhos = _ctx_temp(ctx, raiz / "projeto", None)
        for c in caminhos:
            c.unlink(missing_ok=True)

        def roda(gravar, cx=ctx_t):
            a = types.SimpleNamespace(de_validacao=str(anterior), de_flexoes=str(flexoes),
                                      gravar=gravar)
            saida = []
            M.cmd_migrar(cx, a, emite=saida.append)
            return saida
        # Ensaio: nada se grava; o que não migra é listado.
        saida = roda(False)
        texto = "\n".join(str(x) for x in saida)
        g.testa("migração em ensaio: nada é gravado, e o que não migra é listado",
                not any(c.exists() for c in caminhos)
                and "Ensaio: nada gravado" in texto
                and "NÃO MIGRADA: tabela do registro anterior sem termo no quadro" in texto
                and saiu in texto
                and "NÃO MIGRADA: exceção de flexão de termo fora do quadro" in texto
                and fora_flexao in texto, texto[:300])
        # Gravação: os campos se dividem entre os dois arquivos.
        roda(True)
        lidas = R.le(textos_de(caminhos), caminhos)
        alvo = next((t for t in lidas if R.chave_de(t) == R.chave(fid, idioma, termo)), {})
        consultas = (caminhos.consultas.read_text(encoding="utf-8")
                     if caminhos.consultas.exists() else "")
        termos = (caminhos.termos.read_text(encoding="utf-8")
                  if caminhos.termos.exists() else "")
        g.testa("migração: os campos do script vão ao registro de consultas, e a decisão e a "
                "contagem, ao arquivo de termos, sem perder valor",
                alvo.get("aceite_ReT") is True and alvo.get("termo_adotado") == f"{termo} adotado"
                and alvo.get("recusa_padronizacao") == "motivo do ReT"
                and alvo.get("contagem") == "nao_contavel" and alvo.get("origem") == "autoteste"
                and alvo.get("termos_localizados") == [f"{termo} (autoteste)"]
                and "aceite_ReT" not in consultas and "consultado_em" not in termos,
                f"{alvo}")
        g.testa("migração: a tabela sem termo no quadro e a exceção de termo fora do quadro "
                "não são migradas",
                saiu not in consultas + termos and fora_flexao not in consultas + termos)
        g.testa("migração: os arquivos anteriores ficam no lugar",
                anterior.exists() and flexoes.exists())
        # O destino existe: recusa, sem alterar nada.
        antes = [c.read_bytes() for c in caminhos]
        saida = roda(True)
        texto = "\n".join(str(x) for x in saida)
        g.testa("migração com o destino já existente: recusa, e os dois arquivos ficam como "
                "estão",
                "REPROVADO" in texto and "o destino já existe" in texto
                and [c.read_bytes() for c in caminhos] == antes, texto[:200])
        existe = pathlib.Path.exists
        pathlib.Path.exists = lambda self, **k: False if self in tuple(caminhos) \
            else existe(self, **k)
        try:
            sem_recusa = "\n".join(str(x) for x in roda(False))
        finally:
            pathlib.Path.exists = existe
        g.testa("sem a recusa do destino existente, a migração seguiria (o caso falharia)",
                "o destino já existe" not in sem_recusa and "MIGRAÇÃO" in sem_recusa,
                sem_recusa[:200])
