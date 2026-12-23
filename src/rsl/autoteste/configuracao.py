"""Autoteste da configuração: ausente, inválida, incompleta ou com chave fora do esquema
reprova com CONFIGURACAO e mensagem que nomeia a chave ou o arquivo."""

import copy
import pathlib
import tempfile

from .. import config as C
from ..adaptadores import I_EX
from ..saida import Saida
from . import ident, resultado, temporarios_em


def casos(ctx, g):
    cfg = ctx.config
    sigla = ctx.protocolo()["bases"][0]["sigla"]

    def testa(nome, funcao, espera):
        cod, msgs = resultado(funcao)
        textos = (espera,) if isinstance(espera, str) else tuple(espera)
        if cod == Saida.CONFIGURACAO and all(x in " ".join(msgs) for x in textos):
            g.ok(f"reprovou ({cod.name}): {nome} — {msgs[0][:80]}")
        elif cod == Saida.CONFIGURACAO:
            g.falha(f"{nome}: reprovou por outro motivo — {msgs[:1]}")
        else:
            g.falha(f"{nome}: código {cod.name}, esperado CONFIGURACAO — {msgs[:1]}")

    def valida(dado):
        return lambda: C.valida(dado, cfg.nome)

    testa("chave exigida ausente",
          valida(cfg.sem("padroes.limiar_recuperacao_sementes")),
          "padroes.limiar_recuperacao_sementes")
    # Item antigo de cada nível reprova como desconhecido, sem recusa própria: a raiz, a seção e
    # a chave fora do esquema. Com a chave de volta ao esquema, o caso falharia.
    testa("seção da raiz fora do esquema (`documentos`)",
          valida(cfg.com("documentos", {"guia": "x.md"})), ("chave ou seção desconhecida",
                                                           "documentos"))
    testa("seção fora do esquema (`protocolo` como texto na raiz)",
          valida(cfg.com("protocolo", cfg.valor("gestao.plano.escopo"))), "protocolo")
    testa("chave fora do esquema de `[padroes]`",
          valida(cfg.com("padroes.limiar_aderencia", 0.8)),
          ("chave desconhecida", "`[padroes]`", "limiar_aderencia"))
    testa("chave fora do esquema de `[execucao]`",
          valida(cfg.com("execucao.registro", "execucao/registro.toml")),
          ("chave desconhecida", "`[execucao]`", "registro"))
    for chave in C.CHAVES_DO_PROTOCOLO:
        testa(f"chave `[protocolo] {chave}` ausente", valida(cfg.sem(f"protocolo.{chave}")),
              f"protocolo.{chave}")
    testa("seção `[relato]` ausente", valida(cfg.sem("relato")), "[relato]")
    testa("`[relato] protocolo` fora da pasta do relato",
          valida(cfg.com("relato.protocolo", cfg.valor("gestao.plano.escopo"))),
          ("[relato] protocolo", "[relato] pasta"))
    testa("chave antiga `[execucao] consultas` (o registro de consultas saiu)",
          valida(cfg.com("execucao.consultas", "execucao/consultas.toml")),
          ("chave desconhecida", "`[execucao]`", "consultas"))
    testa("arquivo de termos ausente", valida(cfg.sem("protocolo.termos")),
          "protocolo.termos")
    # A validação desce à seção de cada entidade: a seção ausente e a chave fora dela reprovam.
    for entidade in C.ENTIDADES:
        testa(f"seção `[{entidade}]` ausente", valida(cfg.sem(entidade)), f"`[{entidade}]`")
        testa(f"chave fora do esquema em `[{entidade}]`",
              valida(cfg.com(f"{entidade}.inventada", f"{entidade}/x.md")),
              ("chave desconhecida", f"`[{entidade}]`"))
        testa(f"`pasta` de `[{entidade}]` ausente", valida(cfg.sem(f"{entidade}.pasta")),
              f"{entidade}.pasta")
    # O histórico e as pendências registradas não têm chave: reprovam como qualquer chave
    # desconhecida; com elas de volta ao esquema, o caso falharia.
    for chave in ("decisoes", "pendencias"):
        testa(f"chave `[gestao] {chave}` reprova como chave desconhecida",
              valida(cfg.com(f"gestao.{chave}", f"gestao/{chave}.json")),
              ("chave desconhecida", "`[gestao]`", chave))
        g.testa(f"`[gestao] {chave}` fora do esquema",
                chave not in C.ESQUEMA["gestao"],
                f"{C.ESQUEMA['gestao']}")
    testa("padrão da pasta da base ausente",
          valida(cfg.sem("execucao.buscas")), "execucao.buscas")
    testa("saída do relatório de indicadores ausente",
          valida(cfg.sem("saidas.indicadores")), "saidas.indicadores")
    testa("padrão da pasta da base sem o marcador da sigla",
          valida(cfg.com("execucao.buscas", "buscas")),
          ("execucao.buscas", C.MARCADORES["execucao.buscas"]))
    for chave in ("gestao.plano.escopo", "protocolo.geral",
                  "protocolo.analise", "guia.fluxo"):
        testa(f"documento do projeto sem chave ({chave})", valida(cfg.sem(chave)), chave)
    for marca in C.MARCADORES["saidas.fidelidade"]:
        sem_marca = cfg.valor("saidas.fidelidade").replace(marca, "")
        testa(f"saída de fidelidade sem o marcador {marca}",
              valida(cfg.com("saidas.fidelidade", sem_marca)), marca)
    testa(f"[fichas.{sigla}] na configuração",
          valida(cfg.com("fichas", {sigla: {"execucao": "unica"}})), "`fichas`")
    testa("biblioteca das sementes fora da forma groups/<id> ou users/<id>",
          valida(cfg.com("zotero.seeds_library", "fatores")), "zotero.seeds_library")
    testa("chave fora do esquema", valida(cfg.com("padroes.chave_inventada", 1)),
          "chave desconhecida")
    testa("faixa padrão invertida",
          valida(cfg.com("padroes.sensibilidade",
                         list(reversed(cfg.valor("padroes.sensibilidade"))))), "inferior")
    testa("faixa padrão com inferior igual ao superior",
          valida(cfg.com("padroes.sensibilidade",
                         [cfg.valor("padroes.sensibilidade")[0]] * 2)), "inferior")
    baixo, alto = cfg.valor("padroes.sensibilidade")
    testa("faixa padrão acima de 100%",
          valida(cfg.com("padroes.sensibilidade", [baixo, alto + 1])), "0–1")
    testa("capacidade de triagem padrão ausente",
          valida(cfg.sem("padroes.capacidade_filtragem")), "padroes.capacidade_filtragem")
    testa("capacidade de triagem padrão zero",
          valida(cfg.com("padroes.capacidade_filtragem", 0)),
          ("padroes.capacidade_filtragem", "inteiro positivo"))
    testa("capacidade de triagem padrão fracionária",
          valida(cfg.com("padroes.capacidade_filtragem", 0.5)),
          ("padroes.capacidade_filtragem", "inteiro positivo"))
    testa("fração cega padrão ausente",
          valida(cfg.sem("padroes.fracao_cega")), "padroes.fracao_cega")
    testa("fração cega padrão acima de 100%",
          valida(cfg.com("padroes.fracao_cega", 1.2)), "padroes.fracao_cega")
    # O padrão é validado mesmo quando o protocolo declara o parâmetro: um padrão inválido não
    # fica latente, porque o protocolo de hoje declara os quatro.
    testa("limiar de recuperação das sementes padrão fora do intervalo, com o protocolo "
          "declarando",
          valida(cfg.com("padroes.limiar_recuperacao_sementes", -0.1)),
          "padroes.limiar_recuperacao_sementes")
    testa("divergência da fidelidade padrão fora do intervalo, com o protocolo declarando",
          valida(cfg.com("padroes.divergencia_fidelidade", 1.5)),
          "padroes.divergencia_fidelidade")
    with tempfile.TemporaryDirectory() as tmp:
        ruim = pathlib.Path(tmp) / C.NOME
        ruim.write_text("protocolo = \n", encoding="utf-8")
        testa("arquivo que não é TOML", lambda: C.carrega(ruim), "não é TOML válido")
        testa("arquivo ausente", lambda: C.carrega(pathlib.Path(tmp) / "nada.toml"),
              "ausente")
        sem_protocolo = pathlib.Path(tmp) / "sem_protocolo.toml"
        texto = cfg.arquivo.read_text(encoding="utf-8")
        for chave in C.CHAVES_DO_PROTOCOLO:
            valor = cfg.valor(f"protocolo.{chave}")
            mutado = texto.replace(f'{chave} = "{valor}"', f'{chave} = "{valor}.inexistente"', 1)
            sem_protocolo.write_text(mutado, encoding="utf-8")
            if mutado == texto:
                g.falha(f"mutação não aplicada: `[protocolo] {chave}` no config.toml")
            else:
                testa(f"`[protocolo] {chave}` apontando arquivo inexistente, na carga",
                      lambda: C.carrega(sem_protocolo),
                      (f"`[protocolo] {chave}`", f"{valor}.inexistente", "que não existe"))

    # Via de acesso, pasta de temporários e cache das exportações (acesso-ao-zotero). Cada
    # recusa tem o controle: a mesma configuração, sem a mutação, passa.
    def passa(nome, funcao):
        cod, msgs = resultado(funcao)
        g.testa(f"controle: {nome} passa", cod == Saida.OK, f"{cod.name} — {msgs[:1]}")

    testa("pausa do TemaTres ausente", valida(cfg.sem("termos.pausa")), "termos.pausa")
    testa("pausa do TemaTres negativa", valida(cfg.com("termos.pausa", -1)),
          "`[termos] pausa`")
    testa("pausa do TemaTres não numérica", valida(cfg.com("termos.pausa", "1s")),
          "`[termos] pausa`")
    testa("pausa do TemaTres infinita", valida(cfg.com("termos.pausa", float("inf"))),
          "`[termos] pausa`")
    passa("pausa do TemaTres zero", valida(cfg.com("termos.pausa", 0)))
    testa("novas tentativas ausentes", valida(cfg.sem("termos.novas_tentativas")),
          "termos.novas_tentativas")
    for ruim in (3, -1, 1.5, "2", True):
        testa(f"novas tentativas {ruim!r}", valida(cfg.com("termos.novas_tentativas", ruim)),
              "`[termos] novas_tentativas`")
    passa("novas tentativas zero", valida(cfg.com("termos.novas_tentativas", 0)))
    passa("novas tentativas dois", valida(cfg.com("termos.novas_tentativas", 2)))
    testa("espera da nova tentativa ausente",
          valida(cfg.sem("termos.espera_nova_tentativa")), "termos.espera_nova_tentativa")
    for ruim in (0, -1, "5s", float("nan")):
        testa(f"espera da nova tentativa {ruim!r}",
              valida(cfg.com("termos.espera_nova_tentativa", ruim)),
              "`[termos] espera_nova_tentativa`")

    testa("`[zotero] acesso` fora de local/web", valida(cfg.com("zotero.acesso", "nuvem")),
          "`[zotero] acesso`")
    for via in C.ACESSOS:
        passa(f"`[zotero] acesso = {via!r}`", valida(cfg.com("zotero.acesso", via)))
    # Cada cache fora da pasta de temporários reprova nomeando a própria chave; o controle de
    # cada um é a mesma configuração com a chave dentro da pasta.
    fora_de_temporarios = {"execucoes": "execucao/execucoes",
                           "zotero": "execucao/zotero_sementes.json",
                           "metadados": "execucao/evidencia",
                           "restauracao": "execucao/evidencia/zotero"}
    g.testa("autoteste cobre cada chave que tem de ficar em `[temporarios] pasta`",
            set(fora_de_temporarios) == set(C.DENTRO_DE_TEMPORARIOS),
            f"{sorted(set(C.DENTRO_DE_TEMPORARIOS) ^ set(fora_de_temporarios))}")
    for chave, valor in fora_de_temporarios.items():
        testa(f"`[temporarios] {chave}` fora da pasta de temporários",
              valida(cfg.com(f"temporarios.{chave}", valor)), f"`[temporarios] {chave}`")
        passa(f"`[temporarios] {chave}` dentro da pasta de temporários",
              valida(cfg.com(f"temporarios.{chave}",
                             f"{cfg.valor('temporarios.pasta')}/{pathlib.Path(valor).name}")))
    _modo_cache_na_configuracao(ctx, g, cfg, testa, passa, valida)
    _largura_na_configuracao(ctx, g, cfg, testa, passa, valida)
    # A pasta de temporários do contexto-base fica fora da raiz (base hermética); os casos do
    # .gitignore e das pastas dentro dos temporários montam a versão relativa à raiz, que é a
    # que a conferência de dentro da raiz examina, com os mesmos nomes de cache e de saída.
    rel = C.Configuracao(temporarios_em(cfg.com("temporarios.pasta", "tmp"), "tmp"),
                         cfg.arquivo)
    pasta = "tmp"
    with tempfile.TemporaryDirectory() as tmp:
        sem = pathlib.Path(tmp) / ".gitignore"
        sem.write_text("*.ris\n.env\n", encoding="utf-8")
        com = pathlib.Path(tmp) / "gitignore_com"
        com.write_text(f"*.ris\n.env\n{pasta}/\n", encoding="utf-8")
        testa("pasta de temporários fora do .gitignore",
              lambda: C.valida(rel.dado, rel.nome, sem), "não está listada")
        passa("pasta de temporários listada no .gitignore",
              lambda: C.valida(rel.dado, rel.nome, com))
        # Pasta fora da raiz dispensa o .gitignore; o caso acima, com o mesmo .gitignore e a
        # pasta dentro da raiz, é o controle que mostra que a dispensa não é geral.
        fora = rel.com("temporarios.pasta", str(pathlib.Path(tmp) / "tmp"))
        for chave in C.DENTRO_DE_TEMPORARIOS:
            fora["temporarios"][chave] = str(pathlib.Path(tmp) / "tmp" / chave)
        fora["saidas"]["pasta"] = str(pathlib.Path(tmp) / "tmp" / "saidas")
        passa("pasta de temporários fora da raiz do projeto, sem linha no .gitignore",
              lambda: C.valida(fora, cfg.nome, sem))
        # `nome/` no .gitignore só casa com pasta: não protege o arquivo `.env`.
        so_pasta = pathlib.Path(tmp) / "gitignore_barra"
        so_pasta.write_text(".env/\n", encoding="utf-8")
        g.testa("`.env/` no .gitignore não conta como arquivo ignorado",
                not C.linha_ignorada(so_pasta, ".env")
                and C.linha_ignorada(com, ".env"), "a linha com barra final foi aceita")
    # Saídas regeneráveis nos temporários e artefato de entidade versionado. Cada recusa tem o
    # controle e o desligamento.
    temporarios = "tmp"
    saidas_em_execucao = cfg.com("saidas.pasta", cfg.valor("execucao.pasta"))
    testa("`[saidas] pasta` na pasta da execução", valida(saidas_em_execucao),
          "`[saidas] pasta`")
    passa("`[saidas] pasta` dentro da pasta de temporários", valida(rel.dado))
    # A pasta de cada entidade é versionada: dentro dos temporários, no .gitignore ou
    # sobreposta a outra reprova, e a chave fora da pasta da entidade também.
    em_tmp, ignorada, sobreposta, chave_fora = {}, {}, {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        ok = pathlib.Path(tmp) / "gitignore_ok"
        ok.write_text(f"*.ris\n.env\n{temporarios}/\n", encoding="utf-8")
        ignoras = {}
        for entidade in C.ENTIDADES:
            ignoras[entidade] = pathlib.Path(tmp) / f"gitignore_{entidade}"
            ignoras[entidade].write_text(
                f"*.ris\n.env\n{temporarios}/\n{cfg.valor(entidade + '.pasta').strip('/')}/\n",
                encoding="utf-8")
            r = f"`[{entidade}] pasta`"
            em_tmp[entidade] = rel.com(f"{entidade}.pasta", f"{temporarios}/{entidade}")
            testa(f"{r} dentro dos temporários", valida(em_tmp[entidade]),
                  (r, "versionado"))
            testa(f"{r} listada no .gitignore",
                  lambda e=entidade: C.valida(rel.dado, rel.nome, ignoras[e]),
                  (r, ".gitignore"))
            passa(f"{r} fora do .gitignore", lambda: C.valida(rel.dado, rel.nome, ok))
            # A pasta que contém as das outras entidades (a raiz) se sobrepõe a elas; a chave
            # de caminho que fica fora da pasta da entidade reprova por si.
            sobreposta[entidade] = rel.com(f"{entidade}.pasta", ".")
            testa(f"{r} que contém as das outras entidades", valida(sobreposta[entidade]),
                  "se sobrepõem")
            chave_fora[entidade] = rel.com(f"{entidade}.pasta", f"{entidade}_outra")
            testa(f"chave de `[{entidade}]` fora da {r}", valida(chave_fora[entidade]),
                  "fora de")
        # Desligada a conferência das pastas (`_entidades`), nenhuma das recusas passaria: é
        # ela, e não outra regra, que as reprova.
        original = C._entidades
        C._entidades = lambda *a, **k: None
        try:
            desligadas = [resultado(f)[0] for f in (
                valida(saidas_em_execucao), valida(em_tmp["execucao"]),
                lambda: C.valida(rel.dado, rel.nome, ignoras["execucao"]),
                valida(sobreposta["protocolo"]), valida(chave_fora["gestao"]))]
        finally:
            C._entidades = original
        g.testa("com a conferência das pastas desligada, as recusas de pasta (saídas na "
                "execução, entidade nos temporários, no .gitignore, sobreposta e chave fora "
                "dela) passam (os casos falhariam)",
                desligadas == [Saida.OK] * 5, f"{[c.name for c in desligadas]}")
    g.testa("`[execucao] sensibilidade` resolve para o arquivo da base, na pasta da execução",
            C.relativo(cfg.execucao("sensibilidade", base=sigla))
            == cfg.valor("execucao.sensibilidade").format(base=sigla.lower())
            and C.relativo(cfg.execucao("sensibilidade", base=sigla)).startswith(
                cfg.valor("execucao.pasta").strip("/") + "/"),
            C.relativo(cfg.execucao("sensibilidade", base=sigla)))
    g.testa("as saídas da sensibilidade resolvem em `[saidas] pasta`",
            C.relativo(cfg.saida("leitura_sensibilidade", base=sigla))
            == f"{cfg.valor('saidas.pasta')}/"
               f"{cfg.valor('saidas.leitura_sensibilidade').format(base=sigla.lower())}"
            and C.relativo(cfg.saida("perda", base=sigla))
            == f"{cfg.valor('saidas.pasta')}/"
               f"{cfg.valor('saidas.perda').format(base=sigla.lower())}",
            C.relativo(cfg.saida("perda", base=sigla)))
    testa("seção `[dados]` fora do esquema reprova como desconhecida",
          valida(cfg.com("dados", {"evidencia": "evidencia"})),
          ("chave ou seção desconhecida", "dados"))

    # As quatro chaves são obrigatórias: ausente, a carga reprova nomeando a chave, e não há
    # padrão de uma biblioteca para a outra.
    for chave in ("seeds_library", "seeds_collection", "search_library", "search_collection"):
        testa(f"chave `[zotero] {chave}` ausente",
              valida(cfg.sem(f"zotero.{chave}")), f"zotero.{chave}")
    testa("nome no lugar da chave da coleção das buscas",
          valida(cfg.com("zotero.search_collection", "buscas")), "zotero.search_collection")
    testa("coleção das sementes vazia",
          valida(cfg.com("zotero.seeds_collection", " ")), "zotero.seeds_collection")

    # Biblioteca: só a forma da API; o endereço do site deixa de valer.
    url = "https://www.zotero.org/groups/6781444/modelagem-educacional"
    g.testa("endereço da biblioteca de grupo no site não vale como biblioteca",
            C.biblioteca_zotero(url) is None
            and C.biblioteca_zotero("groups/6781444") == "groups/6781444"
            and C.biblioteca_zotero("users/123") == "users/123",
            f"{C.biblioteca_zotero(url)!r}")
    testa("`[zotero] search_library` pelo endereço do site",
          valida(cfg.com("zotero.search_library", url)), "zotero.search_library")
    testa("`[zotero] search_library` fora da forma",
          valida(cfg.com("zotero.search_library", "modelagem-educacional")),
          "zotero.search_library")
    g.testa("coleção das buscas: chave de `search_collection` e biblioteca de `search_library`",
            cfg.buscas() == (cfg.valor("zotero.search_library"),
                             cfg.valor("zotero.search_collection")),
            f"{cfg.buscas()}")
    outra = C.Configuracao(cfg.com("zotero.search_library", "groups/9999999"), cfg.arquivo)
    g.testa("sem padrão: a biblioteca das buscas não é a das sementes",
            outra.buscas() == ("groups/9999999", cfg.valor("zotero.search_collection")),
            f"{outra.buscas()}")
    _documentos_ausentes(ctx, g)
    _protocolo_em_outra_copia(ctx, g)
    _gravacao_no_contexto(ctx, g)
    _independencia_do_estado_local(ctx, g)


def _modo_cache_na_configuracao(ctx, g, cfg, testa, passa, valida):
    """`[temporarios] usar_cache`: opcional, ausente vale falso; valor não booleano reprova
    nomeando a chave; `configuracao mostrar` exibe o valor e a origem. Cenários "Chave
    ausente" e "Valor inválido" de `cache-local`."""
    from .. import relatorio                                        # noqa: PLC0415
    from ..contexto import Contexto                                 # noqa: PLC0415

    sem_cache = C.Configuracao(cfg.sem("temporarios.usar_cache"), cfg.arquivo)
    passa("`[temporarios] usar_cache` ausente", valida(cfg.sem("temporarios.usar_cache")))
    g.testa("chave `[temporarios] usar_cache` ausente vale falso",
            sem_cache.usar_cache() is False,
            f"{sem_cache.dado['temporarios'].get('usar_cache')!r}")
    # `0`, `1` e `1.0` também não passam: o valor tem de ser `true` ou `false` do TOML.
    for ruim in ("sim", 0, 1, 1.0):
        testa(f"`[temporarios] usar_cache` {ruim!r}",
              valida(cfg.com("temporarios.usar_cache", ruim)),
              "`[temporarios] usar_cache`")
    for valor in (True, False):
        passa(f"`[temporarios] usar_cache = {str(valor).lower()}`",
              valida(cfg.com("temporarios.usar_cache", valor)))
    com_cache = C.Configuracao(cfg.com("temporarios.usar_cache", True), cfg.arquivo)
    g.testa("`[temporarios] usar_cache = true` vale verdadeiro",
            com_cache.usar_cache() is True, f"{com_cache.usar_cache()!r}")
    # `configuracao mostrar` exibe o valor e a origem: falso quando ausente e verdadeiro
    # quando ligado. O contexto é novo porque o original já tem o protocolo em memória; o
    # documento lido é o do contexto-base, porque o caso confere só a linha da configuração e
    # não precisa abrir o Zotero para ler as sementes (a leitura em modo cache tem caso
    # próprio).
    protocolo = ctx.protocolo()
    # A base do autoteste roda no modo cache: o caso "falso" usa a configuração sem a chave.
    esperados = ((ctx.com_config(sem_cache), "false"), (Contexto(com_cache), "true"))
    for contexto, valor in esperados:
        texto = relatorio.relatorio(contexto, protocolo)
        linha = next((l for l in texto.splitlines() if "usar_cache" in l), "")
        g.testa(f"`configuracao mostrar` exibe o valor ({valor}) e a origem de "
                f"`[temporarios] usar_cache`",
                valor in linha and f"[{cfg.nome}: [temporarios] usar_cache]" in linha, linha)
    # A base do autoteste (o contexto dos grupos) lê as sementes pelo ponto único em modo
    # cache, do instantâneo sintético da pasta do processo. Com `usar_cache` falsa em
    # `_contexto_hermetico`, este caso reprova: a leitura sairia da coleção viva.
    from ..integracoes.zotero.copia import le_copia                # noqa: PLC0415
    from .sinteticos import ETIQUETA                               # noqa: PLC0415
    instantaneo = ctx.config.caminho("temporarios.zotero")
    g.testa("a base do autoteste está no modo cache (`[temporarios] usar_cache` verdadeira)",
            ctx.config.usar_cache() is True,
            f"{ctx.config.dado['temporarios'].get('usar_cache')!r}")
    lidas = ctx.zotero
    gravado = le_copia(instantaneo)
    g.testa("a base do autoteste lê as sementes do instantâneo sintético do processo",
            instantaneo.exists() and lidas == gravado
            and all(any(t.get("tag") == ETIQUETA for t in (i["data"].get("tags") or []))
                    for i in lidas.get("itens") or []),
            f"{instantaneo} {len(lidas.get('itens') or [])} item(ns)")


def _largura_na_configuracao(ctx, g, cfg, testa, passa, valida):
    """`[apresentacao] largura`: opcional, ausente vale 80; inteiro de 40 a 200; fora do
    domínio reprova nomeando a chave; `configuracao mostrar` exibe o valor e a origem."""
    from .. import relatorio                                        # noqa: PLC0415

    dado_sem = copy.deepcopy(cfg.dado)
    dado_sem.pop("apresentacao", None)
    passa("seção `[apresentacao]` ausente", valida(dado_sem))
    sem = C.Configuracao(dado_sem, cfg.arquivo)
    g.testa("largura ausente vale 80", sem.largura() == 80, f"{sem.largura()!r}")
    passa("largura 100", valida(cfg.com("apresentacao.largura", 100)))
    cem = C.Configuracao(cfg.com("apresentacao.largura", 100), cfg.arquivo)
    g.testa("largura configurada 100", cem.largura() == 100, f"{cem.largura()!r}")
    testa("largura fora do domínio (20)",
          valida(cfg.com("apresentacao.largura", 20)), "[apresentacao] largura")
    protocolo = ctx.protocolo()
    for contexto, valor in ((ctx.com_config(cem), "100"),
                            (ctx.com_config(sem), "80")):
        texto = relatorio.relatorio(contexto, protocolo)
        linha = next((l for l in texto.splitlines() if "largura da saída" in l), "")
        g.testa(f"`configuracao mostrar` exibe a largura ({valor}) e a origem",
                valor in linha and f"[{cfg.nome}: [apresentacao] largura]" in linha, linha)

    # A largura da configuração é aplicada pelo ponto de entrada ao contexto: um comando
    # real sob largura 100 mantém em linha única uma mensagem de 95 caracteres; sem a
    # aplicação da largura do contexto (80), o fluxo a quebraria e o caso falharia.
    import contextlib                                               # noqa: PLC0415
    import io                                                       # noqa: PLC0415
    import os                                                       # noqa: PLC0415
    import pathlib                                                  # noqa: PLC0415
    import tempfile                                                 # noqa: PLC0415

    from ..__main__ import main as _main                            # noqa: PLC0415
    from ..arquivos import documento                                # noqa: PLC0415
    texto = ("relato de conferencia da largura configurada " * 3)[:95]
    if texto.endswith(" "):
        texto = texto[:-1] + "x"
    dado_cem = copy.deepcopy(cfg.dado)
    dado_cem.setdefault("apresentacao", {})["largura"] = 100
    original_gramatica = relatorio.cmd_gramatica

    def gramatica_95(_ctx, _a):
        print(texto)
        from ..saida import registra_resumo                        # noqa: PLC0415
        registra_resumo("conferido: largura do contexto")
        return Saida.OK

    relatorio.cmd_gramatica = gramatica_95
    try:
        with tempfile.TemporaryDirectory() as tmp:
            arquivo_cfg = pathlib.Path(tmp) / "config.toml"
            arquivo_cfg.write_text(documento(dado_cem), encoding="utf-8")
            antes = os.environ.get("RSL_CONFIG")
            os.environ["RSL_CONFIG"] = str(arquivo_cfg)
            try:
                saida, erro = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
                    codigo = _main(["projeto", "mostrar", "--gramatica"])
            finally:
                if antes is None:
                    os.environ.pop("RSL_CONFIG", None)
                else:
                    os.environ["RSL_CONFIG"] = antes
    finally:
        relatorio.cmd_gramatica = original_gramatica
    linhas = saida.getvalue().splitlines()
    g.testa("comando real sob largura 100 do contexto mantém em linha única o relato de 95 "
            "caracteres",
            len(texto) == 95 and codigo == int(Saida.OK) and texto in linhas,
            f"cod={codigo} linhas={linhas[:3]!r} msg={texto!r}")

    # Ajuda e erro de uso leem a largura direto do config.toml, antes de montar o parser.
    dado_40 = copy.deepcopy(cfg.dado)
    dado_40.setdefault("apresentacao", {})["largura"] = 40
    with tempfile.TemporaryDirectory() as tmp:
        arquivo_cfg = pathlib.Path(tmp) / "config.toml"
        arquivo_cfg.write_text(documento(dado_40), encoding="utf-8")
        antes = os.environ.get("RSL_CONFIG")
        os.environ["RSL_CONFIG"] = str(arquivo_cfg)
        try:
            linhas_40 = []
            for argv in (["buscas", "importar", "-h"], ["indicadores", "medir"]):
                saida, erro = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
                    _main(argv)
                linhas_40 += [x for x in (saida.getvalue() + erro.getvalue()).splitlines()
                              if x.strip()]
        finally:
            if antes is None:
                os.environ.pop("RSL_CONFIG", None)
            else:
                os.environ["RSL_CONFIG"] = antes
    g.testa("ajuda e erro de uso respeitam a largura 40 do config.toml",
            bool(linhas_40) and all(len(x) <= 40 for x in linhas_40),
            f"{[x for x in linhas_40 if len(x) > 40][:3]!r}")

    # Configuração inválida com `[apresentacao] largura = 100` no arquivo: a chave só vale
    # com o arquivo válido, então mensagem, resumo, ação, erro de uso e ajuda saem em 80.
    dado_invalido = copy.deepcopy(dado_cem)
    dado_invalido["zotero"]["seeds_library"] = "fatores"
    with tempfile.TemporaryDirectory() as tmp:
        arquivo_cfg = pathlib.Path(tmp) / "config.toml"
        arquivo_cfg.write_text(documento(dado_invalido), encoding="utf-8")
        antes = os.environ.get("RSL_CONFIG")
        os.environ["RSL_CONFIG"] = str(arquivo_cfg)
        try:
            def roda(argv):
                saida, erro = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(saida), contextlib.redirect_stderr(erro):
                    _main(argv)
                return [x for x in (saida.getvalue() + erro.getvalue()).splitlines()
                        if x.strip()]

            config_ruim = roda(["projeto", "mostrar", "--configuracao"])
            uso_ruim = roda(["indicadores", "medir"])
            ajuda = roda(["-h"])
        finally:
            if antes is None:
                os.environ.pop("RSL_CONFIG", None)
            else:
                os.environ["RSL_CONFIG"] = antes
    texto_ruim = "\n".join(config_ruim)

    def cabe_em_80(linhas):
        return bool(linhas) and all(len(x) <= 80 for x in linhas)

    g.testa("configuração inválida com largura 100: mensagem, resumo, ação, erro de uso e "
            "ajuda saem na largura 80",
            "Configuração inválida" in texto_ruim and "RESUMO" in texto_ruim
            and "AÇÕES CORRETIVAS" in texto_ruim
            and cabe_em_80(config_ruim) and cabe_em_80(uso_ruim) and cabe_em_80(ajuda),
            f"config={max(map(len, config_ruim))} uso={max(map(len, uso_ruim))} "
            f"ajuda={max(map(len, ajuda))}")


def _documentos_ausentes(ctx, g):
    """`documentos validar` reprova chave de documento com arquivo ausente, nomeando a
    chave e o caminho; com a regra desligada, o caso falha. O caminho ausente deriva do
    corrente (o mesmo nome, com prefixo do autoteste), e não de literal."""
    from .. import coerencia                                        # noqa: PLC0415
    cfg = ctx.config
    chaves = C.documentos()
    g.testa("a regra de documento ausente cobre plano, informações gerais e os arquivos "
            "dos protocolos",
            {"gestao.plano.escopo", "protocolo.geral",
             *C.ARQUIVOS_DO_PROTOCOLO, "protocolo.analise"} <= set(chaves), f"{chaves}")

    def acusa(funcao, trechos):
        _, msgs = resultado(funcao)
        return any(all(t in m for t in trechos) for m in msgs)

    for completa in chaves:
        rot = C.rotulo(completa)
        atual = pathlib.PurePosixPath(cfg.valor(completa))
        ausente = str(atual.with_name(f"ausente_autoteste_{atual.name}"))
        cfg_a = C.Configuracao(cfg.com(completa, ausente), cfg.arquivo)
        trechos = (f"`{rot}`", ausente)
        # Cada documento cai em exatamente uma das duas conferências: a carga, para o
        # protocolo de busca, e `documentos validar`, para os demais.
        na_carga = acusa(lambda: C.confere_carga(cfg_a), trechos)
        no_validar = acusa(lambda: coerencia.problemas_documentos(cfg_a), trechos)
        esperado = "carga" if completa in C.NA_CARGA else "documentos validar"
        g.testa(f"`{rot}` ausente cai em exatamente uma conferência ({esperado})",
                na_carga != no_validar and na_carga == (completa in C.NA_CARGA),
                f"carga={na_carga} documentos validar={no_validar}")
        if completa in C.NA_CARGA:
            cod, msgs = resultado(lambda: C.confere_carga(cfg_a))
            g.testa(f"`{rot}` com arquivo ausente: CONFIGURACAO na carga",
                    cod == Saida.CONFIGURACAO and acusa(lambda: C.confere_carga(cfg_a), trechos),
                    f"{cod.name} {msgs[:1]}")
            original_carga = C.NA_CARGA
            C.NA_CARGA = ()
            try:
                desligada = acusa(lambda: C.confere_carga(cfg_a), trechos)
            finally:
                C.NA_CARGA = original_carga
            g.testa(f"com a recusa na carga desligada, o caso falha: `{rot}`", not desligada,
                    "ainda acusa")
            continue
        copia = ctx.com_config(cfg_a)
        g.espera(f"`{rot}` com arquivo ausente", copia, ctx,
                 coerencia.conferir, Saida.REPROVADO, trechos)
        original = coerencia.problemas_documentos
        coerencia.problemas_documentos = lambda c, ligada=True: original(c, ligada=False)
        try:
            cod, msgs = resultado(lambda: coerencia.conferir(copia))
        finally:
            coerencia.problemas_documentos = original
        g.testa(f"com a regra de documento ausente desligada, o caso falha: `{rot}`",
                not any(all(t in m for t in trechos) for m in msgs),
                f"ainda acusa: {msgs[:1]}")

    # Chave nova no esquema, em `[protocolo]` e na subseção `[gestao.plano]`, entra na
    # conferência sem que ela seja alterada.
    original_esquema = C.ESQUEMA
    gestao = tuple({"plano": (*e["plano"], "nova_sub")} if isinstance(e, dict) else e
                   for e in original_esquema["gestao"])
    C.ESQUEMA = {**original_esquema,
                 "protocolo": (*original_esquema["protocolo"], "nova_chave"),
                 "gestao": gestao}
    try:
        dado = cfg.com("protocolo.nova_chave",
                       f"{cfg.valor('protocolo.pasta')}/ausente_autoteste_nova_chave.md")
        dado["gestao"]["plano"]["nova_sub"] = \
            f"{cfg.valor('gestao.pasta')}/ausente_autoteste_nova_sub.md"
        cfg_n = C.Configuracao(dado, cfg.arquivo)
        for chave in ("protocolo.nova_chave", "gestao.plano.nova_sub"):
            g.testa(f"chave nova `{C.rotulo(chave)}` ausente reprova em `documentos validar`, "
                    f"sem alterar a conferência",
                    acusa(lambda: coerencia.problemas_documentos(cfg_n),
                          (f"`{C.rotulo(chave)}`", cfg_n.valor(chave))))
    finally:
        C.ESQUEMA = original_esquema


def _protocolo_em_outra_copia(ctx, g):
    """`[protocolo] expressoes` apontando outro arquivo, numa cópia, é o lido pelos
    subcomandos — o texto do contexto vem dele — e `configuracao mostrar` exibe o caminho e
    a chave."""
    from .. import relatorio                                        # noqa: PLC0415
    from ..contexto import Contexto                                 # noqa: PLC0415
    cfg = ctx.config
    chave = "expressoes"
    # A cópia fica num diretório temporário, fora das pastas das entidades, que outros grupos
    # leem ao mesmo tempo; o diretório sai ao fim, ocorra o que ocorrer.
    tmp = tempfile.TemporaryDirectory(prefix="rsl-copia-")
    copia = pathlib.Path(tmp.name) / "expressoes_copia_autoteste.toml"
    marca = "# marca do autoteste: arquivo do protocolo em outra cópia\n"
    try:
        copia.write_text(marca + cfg.arquivos_do_protocolo()[chave].read_text(encoding="utf-8"),
                         encoding="utf-8")
        # Cópia nova do contexto: a original pode já ter o texto do protocolo em memória.
        cfg_c = C.Configuracao(cfg.com(f"protocolo.{chave}", C.relativo(copia)), cfg.arquivo)
        # Cópia nova do contexto (a original pode já ter o texto do protocolo em memória), com
        # as integrações em memória: no modo cache, a leitura do protocolo monta as sementes e
        # confere o instantâneo sintético sem rede.
        ctx_c = Contexto(cfg_c).com_integracoes(**ctx._adapters)
        lido = ctx_c.arquivos_do_protocolo[chave]
        g.testa(f"`[protocolo] {chave}` apontado noutra cópia é o arquivo lido",
                cfg_c.arquivos_do_protocolo()[chave] == copia and lido.startswith(marca),
                f"{ctx_c.caminhos_do_protocolo[chave]!r} {lido[:40]!r}")
        try:
            texto = relatorio.relatorio(ctx_c, ctx_c.protocolo())
        except Exception as e:                                      # noqa: BLE001
            g.falha(f"`configuracao mostrar` com o protocolo noutra cópia: {e}")
            return
        g.testa("`configuracao mostrar` exibe o caminho e a chave do arquivo do protocolo em "
                "outra cópia", f"{chave} {C.relativo(copia)}" in texto,
                f"{[l for l in texto.splitlines() if 'protocolo:' in l][:1]}")
    finally:
        tmp.cleanup()


def _gravacao_no_contexto(ctx, g):
    """`Contexto.grava`/`grava_varios` com o destino em memória (design da change 12, D4):
    conferem a base lida da leitura, recusam com `FonteMudou` o arquivo editado — sem contar
    diferença só de quebra de linha —, preservam o CRLF, gravam vários tudo ou nada e fazem a
    execução reler o que ela mesma gravou; alvo nunca lido é `RuntimeError` (D2). A
    demonstração troca por `False` a comparação em `Contexto.grava` (a recusa nunca dispara)
    e o caso da recusa deixa de reprovar."""
    from ..contexto import Contexto                                  # noqa: PLC0415
    from ..erros import FonteMudou                                   # noqa: PLC0415
    cfg = ctx.config
    sigla = ctx.protocolo()["bases"][0]["sigla"]
    chave = "expressoes"
    alvo = ("protocolo", chave)
    relativo = cfg.relativo(cfg.caminho(f"protocolo.{chave}"))
    # Lê primeiro os alvos que os casos vão gravar: o destino em memória parte deles.
    ctx.arquivos_do_protocolo[chave]
    ctx.texto_validacao
    fonte = ctx.fonte_bruta(sigla, cfg.busca(sigla))
    base = ctx._lidos[alvo]
    papel_fonte = next(p for p, v in fonte["arquivos"].items() if isinstance(v, str))
    alvo_fonte = ("fonte", sigla, papel_fonte)

    m = ctx.com_destino_em_memoria()
    novo = base + "\n# autoteste: gravação simples no contexto\n"
    m.grava(alvo, novo)
    g.testa("gravação simples no destino em memória grava e atualiza a base lida",
            m._destino[alvo] == novo and m._lidos[alvo] == novo,
            f"{str(m._destino.get(alvo))[-40:]!r}")

    m2 = ctx.com_destino_em_memoria()
    editado = "# editado pelo pesquisador durante a execução\n"
    m2._destino[alvo] = editado
    recusou = None
    try:
        m2.grava(alvo, "nada é gravado")
    except FonteMudou as e:
        recusou = str(e)
    g.testa("recusa com edição simulada: FonteMudou nomeia o arquivo relativo e não grava",
            recusou is not None and relativo in recusou and m2._destino[alvo] == editado,
            f"{recusou!r}")

    m3 = ctx.com_destino_em_memoria()
    novo3 = base + "\n# autoteste: CRLF preservado\n"
    m3.grava(alvo, novo3)
    m3._destino[alvo] = m3._destino[alvo].replace("\n", "\r\n")   # só a quebra de linha muda
    m3.grava(alvo, novo3)
    g.testa("diferença só de quebra de linha não recusa, e o CRLF do arquivo é preservado",
            m3._destino[alvo] == novo3.replace("\n", "\r\n"),
            f"{str(m3._destino.get(alvo))[-40:]!r}")

    m4 = ctx.com_destino_em_memoria()
    m4.grava(alvo, novo3)
    m4.grava(alvo, novo3 + "# autoteste: segunda gravação\n")
    g.testa("segunda gravação do mesmo alvo aceita: a execução relê o que ela mesma gravou",
            m4._destino[alvo] == novo3 + "# autoteste: segunda gravação\n"
            and m4._lidos[alvo] == novo3 + "# autoteste: segunda gravação\n",
            f"{str(m4._destino.get(alvo))[-40:]!r}")

    m5 = ctx.com_destino_em_memoria()
    termos_editados = "# termos editados pelo pesquisador\n"
    m5._destino["termos"] = termos_editados
    antes5 = m5._lidos[alvo]        # o dicionário de leituras é compartilhado com as cópias
    recusou_varios = None
    try:
        m5.grava_varios({"termos": "novo termos", alvo: "novo protocolo"})
    except FonteMudou as e:
        recusou_varios = str(e)
    g.testa("grava_varios tudo ou nada: um alvo editado recusa e nenhum dos dois é gravado",
            recusou_varios is not None and m5._destino["termos"] == termos_editados
            and m5._destino[alvo] == antes5 and m5._lidos[alvo] == antes5,
            f"{recusou_varios!r}")
    m6 = ctx.com_destino_em_memoria()
    m6.grava_varios({"termos": "termos novos", alvo: "protocolo novo"})
    g.testa("grava_varios grava os dois alvos quando nenhum mudou",
            m6._destino["termos"] == "termos novos"
            and m6._destino[alvo] == "protocolo novo",
            f"{m6._destino['termos']!r} {m6._destino[alvo]!r}")

    m7 = ctx.com_destino_em_memoria()
    nao_lido = None
    try:
        m7.grava(("fonte", "sigla_autoteste_inexistente", "adaptador"), "x")
    except RuntimeError as e:
        nao_lido = str(e)
    g.testa("gravar alvo nunca lido é RuntimeError (D2, garantia por construção)",
            nao_lido is not None and "sigla_autoteste_inexistente" in nao_lido,
            f"{nao_lido!r}")

    mf = ctx.com_destino_em_memoria()
    novo_f = fonte["arquivos"][papel_fonte] + "\n# autoteste: fonte por sigla e papel\n"
    mf.grava(alvo_fonte, novo_f)
    g.testa("fonte de base gravada por sigla e papel, com destino em memória",
            mf._destino[alvo_fonte] == novo_f and mf._lidos[alvo_fonte] == novo_f,
            f"{str(mf._destino.get(alvo_fonte))[-40:]!r}")

    # Demonstração (por construção): a recusa só existe porque `grava` confere o destino.
    # Com a comparação em `Contexto.grava` trocada por `False` — a recusa nunca dispara — o
    # caso da recusa reprova; a troca é desfeita em seguida.
    md = ctx.com_destino_em_memoria()
    md._destino[alvo] = editado
    original = Contexto._mesmo_texto
    Contexto._mesmo_texto = staticmethod(lambda lido, corrente: True)
    aceitou = False
    try:
        md.grava(alvo, "nada é gravado")
        aceitou = True
    except FonteMudou:
        pass
    finally:
        # O acesso pela classe devolve a função, não o descritor `staticmethod`; sem o
        # envoltório, a classe ficaria com a comparação como método comum e toda `grava`
        # seguinte passaria a receber o contexto como argumento.
        Contexto._mesmo_texto = staticmethod(original)
    g.testa("com a comparação em `Contexto.grava` trocada por `False` (a recusa nunca "
            "dispara), o caso da recusa reprova", aceitou,
            "ainda recusou sem a conferência")


def _independencia_do_estado_local(ctx, g):
    """Caso dinâmico da independência do estado local do projeto (spec, "Autoteste
    independente do estado local"): o contexto-base com a pasta de temporários do projeto
    apontando para pasta inexistente e com o registro das execuções do projeto adulterado em
    memória produz os mesmos cenários sintéticos do contexto íntegro, e nenhum arquivo é
    criado na pasta do projeto. Os quatro cenários do requisito são os casos daqui.

    O "registro do projeto" é copiado para a pasta temporária do caso e, na metade
    adulterada, trocado por uma execução sentinela — no disco da cópia e em memória
    (`com_fontes`) —, de modo que a leitura do registro real, por qualquer das duas vias,
    apareça no resultado do cenário. A pasta `[temporarios]` do projeto também é apontada
    para um caminho inexistente: a leitura do instantâneo ou do cache real falha em vez de
    passar em silêncio."""
    import copy
    from ..arquivos import le_toml
    from ..busca.registro import caminho_do_registro, texto_do_registro
    from ..config import RAIZ
    from ..integracoes import metadados as FM
    from ..integracoes.zotero.copia import le_marcador
    from . import _contexto_hermetico, copia_da_entidade
    from .busca import _cenario_sintetico
    from .sinteticos import metadados, registro as registro_sintetico

    cfg = ctx.config
    configuracao_do_projeto = le_toml(cfg.arquivo.read_text(encoding="utf-8"))
    pasta_do_projeto = pathlib.Path(configuracao_do_projeto["temporarios"]["pasta"])
    if not pasta_do_projeto.is_absolute():
        pasta_do_projeto = RAIZ / pasta_do_projeto

    def arquivos_da_pasta():
        return (sorted(p.relative_to(pasta_do_projeto).as_posix()
                       for p in pasta_do_projeto.rglob("*"))
                if pasta_do_projeto.exists() else [])

    antes = arquivos_da_pasta()
    with tempfile.TemporaryDirectory(prefix="rsl-independencia-") as tmp:
        raiz = pathlib.Path(tmp)
        ausente = raiz / "temporarios_do_projeto"

        def monta_base(adulterar):
            dado = copy.deepcopy(cfg.dado)
            copia_da_entidade(dado, "execucao",
                              raiz / ("execucao_adulterada" if adulterar
                                      else "execucao_do_projeto"))
            temporarios_em(dado, ausente)
            cx = ctx.com_config(C.Configuracao(dado, cfg.arquivo))
            if not adulterar:
                return cx
            executada = cx.protocolo()["expressao_geral"]
            fontes = {}
            for x in cx.protocolo()["bases"]:
                bruta = cx.fonte_bruta(x["sigla"], cx.config.fonte(x["sigla"])) or {}
                sentinela = {"id": ident(I_EX, 9),
                             "identificador": "registro-do-projeto-adulterado",
                             "expressao": executada, "texto": "", "filtros": {},
                             "data_hora": "2026-01-02T10:00:00-03:00", "retorno": 0,
                             "registros_lidos": 0, "colecao_zotero": "",
                             "duplicatas_removidas": 0, "duplicatas": [],
                             "status": "valida", "estado": "ativa"}
                texto = texto_do_registro([sentinela])
                caminho_do_registro(cx.config, x["sigla"]).write_text(texto,
                                                                      encoding="utf-8")
                fontes[x["sigla"]] = {**bruta, "arquivos": {
                    **(bruta.get("arquivos") or {}), "execucoes": texto},
                    "estranhos": bruta.get("estranhos") or []}
            return cx.com_fontes(fontes)

        limpo = monta_base(False)
        adulterado = monta_base(True)
        g.testa('"Pasta de temporários ausente": a pasta de temporários do projeto aponta '
                "para um caminho que não existe antes dos cenários",
                not ausente.exists(), f"{ausente}")

        # Os cenários partem do contexto-base sem a reparação de `_contexto_hermetico`: é
        # assim que a leitura da pasta de temporários do projeto — inexistente — apareceria
        # como falha em vez de ser mascarada pela pasta do processo.
        s_limpo, b_limpo = _cenario_sintetico(limpo, raiz / "cenario_limpo")
        s_adul, b_adul = _cenario_sintetico(adulterado, raiz / "cenario_adulterado")
        cx_meta = _contexto_hermetico(adulterado, raiz / "processo_adulterado")

        def resultado(bx):
            return sorted((c["base"], c["execucao_id"], c["identificador"], c["data_hora"],
                           c["registros_lidos"], c.get("estado"))
                          for c in bx.registro.consultas())

        r_limpo, r_adul = resultado(b_limpo), resultado(b_adul)
        g.testa('"Registro real alterado": o cenário sintético dá o mesmo resultado com o '
                "registro das execuções do projeto adulterado em memória",
                bool(r_limpo) and r_limpo == r_adul, f"{r_limpo} != {r_adul}")

        bases, _ = registro_sintetico(s_adul)
        esperado = sorted((b["base"], e["id"], e["identificador"], e["data_hora"],
                           e["registros_lidos"], e.get("estado"))
                          for b in bases.values() for e in b["execucoes"])
        g.testa('"Execuções sintéticas": o cenário lê o registro sintético, sem nenhuma '
                "execução do projeto", r_adul == esperado, f"{r_adul} != {esperado}")

        faltas = []
        for c in b_adul.registro.consultas():
            arquivo = (s_adul.config.caminho("temporarios.execucoes") / c["base"]
                       / f"{c['identificador']}.ris")
            _, motivo = le_marcador(arquivo)
            if not arquivo.exists() or motivo:
                faltas.append(f"{c['base']}/{c['identificador']}: {motivo or 'ausente'}")
        g.testa('"Execuções sintéticas": cada execução tem a cópia e o marcador que a '
                "leitura do cache aceita", not faltas and len(r_adul) == len(esperado),
                f"{faltas}")

        d = metadados(cx_meta)
        dois = sorted(d["crossref"])
        gravadas = FM.respostas_gravadas(cx_meta, dois)
        dentro = str(cx_meta.config.caminho("temporarios.metadados")).startswith(str(raiz))
        g.testa('"Metadados sintéticos": as respostas da OpenAlex e do Crossref são lidas da '
                "pasta do processo, com o 404 marcado, sem requisição",
                dentro and set(gravadas) == set(dois)
                and all(gravadas[x].get("resumo") for x in dois)
                and FM.estado(cx_meta, FM.OPENALEX, d["sem_registro"])[0] == "sem registro",
                f"{sorted(gravadas)}")

        g.testa('"Pasta de temporários ausente": os cenários usam só as pastas do processo, e '
                "a pasta do projeto não ganha arquivo",
                not ausente.exists() and arquivos_da_pasta() == antes
                and all(str(cx.config.caminho(chave)).startswith(str(raiz))
                        for cx in (s_limpo, s_adul, cx_meta)
                        for chave in ("temporarios.pasta", "temporarios.execucoes",
                                      "temporarios.zotero", "temporarios.metadados",
                                      "saidas.pasta")),
                f"{ausente} {arquivos_da_pasta()[:3]}")
