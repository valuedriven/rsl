"""Autoteste da configuração: ausente, inválida, incompleta ou com chave fora do esquema
reprova com CONFIGURACAO e mensagem que nomeia a chave ou o arquivo."""

import pathlib
import tempfile

from .. import config as C
from ..saida import Saida
from . import resultado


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
    # Chave antiga do parâmetro: reprova e remete ao nome novo.
    testa("chave antiga `padroes.limiar_aderencia` na configuração",
          valida(cfg.com("padroes.limiar_aderencia", 0.8)),
          ("padroes.limiar_aderencia", "limiar_recuperacao_sementes"))
    # Chaves renomeadas pela change refatoracao-terminologica: reprovam nomeando a nova; com a
    # recusa desligada (a chave fora de `RETIRADAS`), a mensagem deixa de nomeá-la.
    for chave, valor, nova in (("padroes.capacidade_triagem", 2000, "capacidade_filtragem"),
                               ("saidas.ordem_triagem", "ordem_triagem.csv",
                                "ordem_filtragem")):
        dado = cfg.com(chave, valor)
        espera = (chave, nova)
        testa(f"chave antiga `{chave}` na configuração", valida(dado), espera)
        guardada = C.RETIRADAS
        C.RETIRADAS = {k: v for k, v in guardada.items() if k != chave}
        try:
            _cod, msgs = resultado(valida(dado))
        finally:
            C.RETIRADAS = guardada
        g.testa(f"com a recusa desligada, o caso falha: chave antiga `{chave}`",
                not all(x in " ".join(msgs) for x in espera), f"{msgs[:1]}")
    # Decomposição do protocolo de busca: a chave única `[protocolo] busca` reprova nomeando as
    # oito que a substituem; com a recusa desligada, o caso deixa de nomeá-las.
    oito = [f"[protocolo] {c}" for c in C.CHAVES_DO_PROTOCOLO]
    dado = cfg.com("protocolo.busca", cfg.valor("protocolo.analise"))
    testa("chave antiga `[protocolo] busca` nomeia as oito chaves novas", valida(dado),
          ("protocolo.busca", *oito))
    guardada = C.RETIRADAS
    C.RETIRADAS = {k: v for k, v in guardada.items() if k != "protocolo.busca"}
    try:
        _cod, msgs = resultado(valida(dado))
    finally:
        C.RETIRADAS = guardada
    g.testa("com a recusa desligada, o caso falha: chave antiga `[protocolo] busca`",
            not all(x in " ".join(msgs) for x in ("protocolo.busca", *oito)), f"{msgs[:1]}")
    for chave in C.CHAVES_DO_PROTOCOLO:
        testa(f"chave `[protocolo] {chave}` ausente", valida(cfg.sem(f"protocolo.{chave}")),
              f"protocolo.{chave}")
    testa("seção `[relato]` ausente", valida(cfg.sem("relato")), "[relato]")
    testa("`[relato] protocolo` fora da pasta do relato",
          valida(cfg.com("relato.protocolo", cfg.valor("protocolo.geral"))),
          ("[relato] protocolo", "[relato] pasta"))
    # Registro das execuções central: a chave retirada reprova nomeando o `execucoes.toml` da
    # pasta da base e o script de migração; com a recusa desligada, deixa de nomeá-los.
    dado = cfg.com("execucao.registro", "execucao/auditoria_corpus/registro_coleta.toml")
    testa("chave `[execucao] registro` retirada", valida(dado),
          ("execucao.registro", "execucoes.toml", "migra_registro_por_base.py"))
    guardada = C.RETIRADAS
    C.RETIRADAS = {k: v for k, v in guardada.items() if k != "execucao.registro"}
    try:
        _cod, msgs = resultado(valida(dado))
    finally:
        C.RETIRADAS = guardada
    g.testa("com a recusa desligada, o caso falha: chave `[execucao] registro`",
            not all(x in " ".join(msgs)
                    for x in ("execucao.registro", "execucoes.toml")), f"{msgs[:1]}")
    testa("registro de consultas ausente", valida(cfg.sem("execucao.consultas")),
          "execucao.consultas")
    testa("arquivo de termos ausente", valida(cfg.sem("protocolo.termos")),
          "protocolo.termos")
    # O resultado técnico foi absorvido pelo registro único: a chave reprova e nomeia a que o
    # substitui. A chave e a seção do formato mais antigo também nomeiam `[execucao] consultas`.
    testa("chave `[dados] consulta_terminologica` retirada",
          valida(cfg.com("dados.consulta_terminologica", "data/consultas_terminologicas.json")),
          ("dados.consulta_terminologica", "absorvido", "[execucao] consultas"))
    testa("chave `planilha.campos_validacao` retirada",
          valida(cfg.com("planilha", {"campos_validacao": ["status_proposto"]})),
          "[execucao] consultas")
    testa("seção `[planilha]` retirada",
          valida(cfg.com("planilha", {"outra_chave": "x"})),
          "[execucao] consultas")
    # A validação desce à seção de cada entidade: a seção ausente e a chave fora dela reprovam.
    for entidade in C.ENTIDADES:
        testa(f"seção `[{entidade}]` ausente", valida(cfg.sem(entidade)), f"`[{entidade}]`")
        testa(f"chave fora do esquema em `[{entidade}]`",
              valida(cfg.com(f"{entidade}.inventada", f"{entidade}/x.md")),
              ("chave desconhecida", f"`[{entidade}]`"))
        testa(f"`pasta` de `[{entidade}]` ausente", valida(cfg.sem(f"{entidade}.pasta")),
              f"{entidade}.pasta")
    # O histórico e as pendências registradas saíram (change 09): as duas chaves reprovam como
    # qualquer chave desconhecida, sem entrada de retirada; com elas de volta ao esquema, o
    # caso falharia.
    for chave in ("decisoes", "pendencias"):
        testa(f"chave `[gestao] {chave}` reprova como chave desconhecida",
              valida(cfg.com(f"gestao.{chave}", f"gestao/{chave}.json")),
              ("chave desconhecida", "`[gestao]`", chave))
        g.testa(f"`[gestao] {chave}` fora do esquema e sem entrada de retirada",
                chave not in C.ESQUEMA["gestao"] and f"gestao.{chave}" not in C.RETIRADAS,
                f"{C.ESQUEMA['gestao']}")
    testa("padrão da pasta da base ausente",
          valida(cfg.sem("execucao.buscas")), "execucao.buscas")
    testa("saída do relatório de indicadores ausente",
          valida(cfg.sem("saidas.indicadores")), "saidas.indicadores")
    testa("padrão da pasta da base sem o marcador da sigla",
          valida(cfg.com("execucao.buscas", "buscas")),
          ("execucao.buscas", C.MARCADORES["execucao.buscas"]))
    # Chaves retiradas pela pasta por base e pela subseção dos protocolos: reprovam e remetem a
    # `[execucao] buscas`, ao `sondagens.toml` da pasta da base ou à chave nova de
    # `[protocolo]`. Com a recusa desligada (a chave fora de RETIRADAS), ainda
    # reprovaria como chave desconhecida, mas sem remeter ao lugar novo: o caso falharia.
    retiradas_pasta = [
        ("documentos.protocolo_analise", cfg.valor("protocolo.analise"),
         ("`documentos.protocolo_analise`", "`[protocolo] analise`")),
        ("documentos.procedimento", "procedimentos_busca_{sigla}.md",
         ("documentos.procedimento", "[execucao] buscas")),
        ("documentos.procedimento_fonte", "procedimentos/{sigla}.toml",
         ("documentos.procedimento_fonte", "[execucao] buscas")),
        ("dados.sondagens", "sondagens.json",
         ("dados.sondagens", "sondagens.toml")),
        ("dados.flexoes", "flexoes.toml", ("dados.flexoes", "[protocolo] termos")),
        ("dados.validacao", "validacao.toml", ("dados.validacao", "[execucao] consultas")),
        ("dados.pasta", "data", ("dados.pasta", "[execucao] pasta")),
        ("analise.pasta", "analise", ("analise.pasta", "[execucao] sensibilidade")),
    ]
    # `protocolo` na raiz, como texto (a forma anterior), é a seção de hoje escrita errada: a
    # mensagem é própria, e não vem de `RETIRADAS`.
    testa("`protocolo` na raiz como texto remete às chaves de `[protocolo]`",
          valida(cfg.com("protocolo", cfg.valor("protocolo.analise"))),
          ("`protocolo`", *oito))
    for chave, valor, trechos in retiradas_pasta:
        mutante = cfg.com(chave, valor)
        testa(f"chave retirada `{chave}`, que remete ao lugar novo", valida(mutante), trechos)
        guardadas = dict(C.RETIRADAS)       # restaurar o dicionário inteiro preserva a ordem
        C.RETIRADAS.pop(chave)
        try:
            cod, msgs = resultado(valida(mutante))
        finally:
            C.RETIRADAS.clear()
            C.RETIRADAS.update(guardadas)
        g.testa(f"com a recusa de `{chave}` desligada, o caso falharia (não remete ao lugar "
                f"novo)", not all(x in " ".join(msgs) for x in trechos), f"{msgs[:1]}")
    # Chave antiga `[documentos] ficha`: reprova e remete à pasta da base.
    antiga = cfg.com("documentos.ficha", "procedimentos_busca_{sigla}.md")
    testa("chave antiga `[documentos] ficha`", valida(antiga), "`[execucao] buscas`")
    # Chave movida de seção: a antiga reprova e nomeia a nova seção.
    movida = cfg.com("documentos.flexoes", cfg.valor("protocolo.termos"))
    testa("chave antiga `[documentos] flexoes` no lugar de `[protocolo] termos`", valida(movida),
          ("`documentos.flexoes`", "`[protocolo] termos`"))
    for chave in ("gestao.plano.escopo", "protocolo.geral",
                  "protocolo.analise", "protocolo.guia"):
        testa(f"documento do projeto sem chave ({chave})", valida(cfg.sem(chave)), chave)
    for marca in C.MARCADORES["saidas.fidelidade"]:
        sem_marca = cfg.valor("saidas.fidelidade").replace(marca, "")
        testa(f"saída de fidelidade sem o marcador {marca}",
              valida(cfg.com("saidas.fidelidade", sem_marca)), marca)
    testa(f"[fichas.{sigla}] na configuração",
          valida(cfg.com("fichas", {sigla: {"execucao": "unica"}})), "`fichas`")
    # Toda chave retirada, de volta à configuração, é segunda fonte: reprova.
    for chave in (c for c in C.RETIRADAS if c != "fichas"):
        testa(f"chave retirada `{chave}` na configuração",
              valida(cfg.com(chave, ["valor do autoteste"])), f"`{chave}`")
    # Caso nomeado, e não só o laço acima: o laço percorre RETIRADAS e deixaria de ver a chave
    # que voltasse ao esquema saindo de RETIRADAS.
    testa("mínimo de termos por string, retirado, na configuração",
          valida(cfg.com("conferencia.minimo_termos_string", 20)), "minimo_termos_string")
    testa("chave da planilha de aderência, retirada, na configuração",
          valida(cfg.com("saidas.aderencia", "semente_aderencia.csv")),
          "a planilha de aderência foi retirada")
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
    pasta = cfg.valor("temporarios.pasta").strip("/")
    with tempfile.TemporaryDirectory() as tmp:
        sem = pathlib.Path(tmp) / ".gitignore"
        sem.write_text("*.ris\n.env\n", encoding="utf-8")
        com = pathlib.Path(tmp) / "gitignore_com"
        com.write_text(f"*.ris\n.env\n{pasta}/\n", encoding="utf-8")
        testa("pasta de temporários fora do .gitignore",
              lambda: C.valida(cfg.dado, cfg.nome, sem), "não está listada")
        passa("pasta de temporários listada no .gitignore",
              lambda: C.valida(cfg.dado, cfg.nome, com))
        # Pasta fora da raiz dispensa o .gitignore; o caso acima, com o mesmo .gitignore e a
        # pasta dentro da raiz, é o controle que mostra que a dispensa não é geral.
        fora = cfg.com("temporarios.pasta", str(pathlib.Path(tmp) / "tmp"))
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
    temporarios = cfg.valor("temporarios.pasta").strip("/")
    saidas_em_execucao = cfg.com("saidas.pasta", cfg.valor("execucao.pasta"))
    testa("`[saidas] pasta` na pasta da execução", valida(saidas_em_execucao),
          "`[saidas] pasta`")
    passa("`[saidas] pasta` dentro da pasta de temporários",
          valida(cfg.com("saidas.pasta", temporarios)))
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
            em_tmp[entidade] = cfg.com(f"{entidade}.pasta", f"{temporarios}/{entidade}")
            testa(f"{r} dentro dos temporários", valida(em_tmp[entidade]),
                  (r, "versionado"))
            testa(f"{r} listada no .gitignore",
                  lambda e=entidade: C.valida(cfg.dado, cfg.nome, ignoras[e]),
                  (r, ".gitignore"))
            passa(f"{r} fora do .gitignore", lambda: C.valida(cfg.dado, cfg.nome, ok))
            # A pasta que contém as das outras entidades (a raiz) se sobrepõe a elas; a chave
            # de caminho que fica fora da pasta da entidade reprova por si.
            sobreposta[entidade] = cfg.com(f"{entidade}.pasta", ".")
            testa(f"{r} que contém as das outras entidades", valida(sobreposta[entidade]),
                  "se sobrepõem")
            chave_fora[entidade] = cfg.com(f"{entidade}.pasta", f"{entidade}_outra")
            testa(f"chave de `[{entidade}]` fora da {r}", valida(chave_fora[entidade]),
                  "fora de")
        # Desligada a conferência das pastas (`_entidades`), nenhuma das recusas passaria: é
        # ela, e não outra regra, que as reprova.
        original = C._entidades
        C._entidades = lambda *a, **k: None
        try:
            desligadas = [resultado(f)[0] for f in (
                valida(saidas_em_execucao), valida(em_tmp["execucao"]),
                lambda: C.valida(cfg.dado, cfg.nome, ignoras["execucao"]),
                valida(sobreposta["protocolo"]), valida(chave_fora["gestao"]))]
        finally:
            C._entidades = original
        g.testa("com a conferência das pastas desligada, as recusas de pasta (saídas na "
                "execução, entidade nos temporários, no .gitignore, sobreposta e chave fora "
                "dela) passam (os casos falhariam)",
                desligadas == [Saida.OK] * 5, f"{[c.name for c in desligadas]}")
    sens_antiga = cfg.com("saidas.sensibilidade", "sensibilidade_{base}.csv")
    testa("chave retirada `[saidas] sensibilidade`, com a nova nomeada e a extensão `.toml`",
          valida(sens_antiga), ("`[execucao] sensibilidade`", ".toml"))
    retiradas = dict(C.RETIRADAS)
    C.RETIRADAS.pop("saidas.sensibilidade")
    try:
        cod, msgs = resultado(valida(sens_antiga))
    finally:
        C.RETIRADAS.clear()
        C.RETIRADAS.update(retiradas)
    g.testa("sem a recusa da chave retirada, `[saidas] sensibilidade` não nomearia "
            "`[execucao] sensibilidade` (o caso falharia)",
            "`[execucao] sensibilidade`" not in " ".join(msgs), f"{cod.name} {msgs[:1]}")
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
    testa("chave retirada `[dados] evidencia`, dizendo onde fica cada evidência",
          valida(cfg.com("dados.evidencia", "evidencia")),
          ("`dados.evidencia`", "resposta bruta da consulta aos termos não é versionada",
           "resultado registrado", "`[temporarios] pasta`"))
    testa("chave retirada `[dados] reservados`, que remete às chaves próprias",
          valida(cfg.com("dados.reservados", ["x"])),
          ("`dados.reservados`", "`[gestao] decisoes`", "`[gestao] pendencias`"))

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


def _documentos_ausentes(ctx, g):
    """`documentos validar` reprova chave de documento com arquivo ausente, nomeando a
    chave e o caminho; com a regra desligada, o caso falha. O caminho ausente deriva do
    corrente (o mesmo nome, com prefixo do autoteste), e não de literal."""
    from .. import coerencia                                        # noqa: PLC0415
    cfg = ctx.config
    chaves = C.documentos()
    g.testa("a regra de documento ausente cobre plano, informações gerais, guia e os "
            "arquivos dos protocolos",
            {"gestao.plano.escopo", "protocolo.geral", "protocolo.guia",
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
    # A cópia fica na pasta do protocolo (a pasta é fechada) e sai ao fim, ocorra o que ocorrer.
    copia = C.RAIZ / cfg.valor("protocolo.pasta") / "expressoes_copia_autoteste.toml"
    marca = "# marca do autoteste: arquivo do protocolo em outra cópia\n"
    try:
        copia.write_text(marca + cfg.arquivos_do_protocolo()[chave].read_text(encoding="utf-8"),
                         encoding="utf-8")
        # Cópia nova do contexto: a original pode já ter o texto do protocolo em memória.
        cfg_c = C.Configuracao(cfg.com(f"protocolo.{chave}", C.relativo(copia)), cfg.arquivo)
        ctx_c = Contexto(cfg_c)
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
        copia.unlink(missing_ok=True)
