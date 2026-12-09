"""Inferência da etapa corrente a partir da evidência presente.

A etapa é inferida do artefato mais avançado, nunca de um checklist. A inferência é impressa
com a evidência e não substitui a decisão do pesquisador. Evidência que salta uma etapa
intermediária da cadeia da busca sai como `indeterminada`, com as evidências conflitantes.
"""

from .. import gramatica as G
from .. import config as _config
from ..config import ARQUIVOS_DO_PROTOCOLO, RAIZ, relativo

# Etapas do guia que a inferência conhece. A ordem é a do plano (RS Banyan).
ETAPAS = (
    {"id": "M1", "nome": "Planejamento", "ordem": 1},
    {"id": "M2", "nome": "Questão de revisão", "ordem": 2},
    {"id": "M3/E1", "nome": "Elaboração das estratégias de pesquisa", "ordem": 3},
    {"id": "M3/E2", "nome": "Localização dos estudos", "ordem": 4},
    {"id": "M3/E3", "nome": "Seleção dos estudos", "ordem": 5},
    {"id": "M3/E4", "nome": "Extração de dados", "ordem": 6},
    {"id": "M4/E1", "nome": "Interpretação do conhecimento", "ordem": 7},
    {"id": "M4/E2", "nome": "Registro e validação do conteúdo", "ordem": 8},
    {"id": "M4/E3", "nome": "Preparação textual e divulgação", "ordem": 9},
)
POR_ID = {e["id"]: e for e in ETAPAS}
# Etapas que este repositório não representa por artefato próprio (seleção e extração).
NAO_REPRESENTADAS = frozenset(("M3/E3", "M3/E4", "M4/E1", "M4/E2", "M4/E3"))
# Prerrequisito imediato da cadeia de evidências: um artefato de extração sem o de seleção
# é evidência conflitante, não etapa alcançada.
PREREQUISITO = {
    "M3/E1": None,
    "M3/E2": "M3/E1",
    "M3/E3": "M3/E2",
    "M3/E4": "M3/E3",
    "M4/E1": "M3/E4",
    "M4/E2": "M4/E1",
    "M4/E3": "M4/E2",
}


def ordem(etapa):
    return POR_ID[etapa]["ordem"] if etapa in POR_ID else None


def evidencia(ctx, d=None):
    """As evidências de etapa que o repositório permite ler, sem inventar seleção.

    Cada item é `{etapa, artefato, presente, caminho}`. `d` não é usado hoje; fica na
    assinatura porque a função única serve ao dossiê e ao panorama, e ambos já têm o
    protocolo lido quando ele existe.
    """
    cfg = ctx.config
    itens = []

    def acrescenta(etapa, chave, caminho):
        itens.append({"etapa": etapa, "artefato": chave,
                      "presente": bool(caminho and caminho.exists()),
                      "caminho": relativo(caminho) if caminho else ""})

    for chave in _config.folhas("gestao.plano"):
        acrescenta("M1", chave, cfg.caminho(chave))
    acrescenta("M1", "protocolo.geral", cfg.caminho("protocolo.geral"))
    acrescenta("M3/E1", "gestao.avaliacao", cfg.caminho("gestao.avaliacao"))
    # O protocolo é o artefato que sustenta a elaboração das estratégias; as sementes e os
    # procedimentos pertencem à mesma etapa.
    for chave in ARQUIVOS_DO_PROTOCOLO:
        acrescenta("M3/E1", chave, cfg.caminho(chave))
    for chave in ("protocolo.sementes", "protocolo.guia"):
        acrescenta("M3/E1", chave, cfg.caminho(chave))
    for base in (d or {}).get("bases", []):
        for papel in G.ARQUIVOS_DA_PASTA:
            acrescenta("M3/E1", "execucao.buscas",
                       RAIZ / cfg.arquivo_da_base(base["sigla"], papel))

    registro = cfg.caminho("execucao.registro")
    execucoes = 0
    if registro.exists():
        import tomllib                                               # noqa: PLC0415
        try:
            dado = tomllib.loads(registro.read_text(encoding="utf-8"))
            for base in (dado.get("bases") or {}).values():
                execucoes += len((base or {}).get("execucoes") or [])
        except (OSError, ValueError):
            execucoes = 0
    itens.append({"etapa": "M3/E2", "artefato": "execucao.registro",
                  "presente": execucoes > 0, "caminho": relativo(registro),
                  "execucoes": execucoes})
    for base in (d or {}).get("bases", []):
        p = cfg.execucao("sensibilidade", base=base["sigla"])
        itens.append({"etapa": "M3/E2", "artefato": "execucao.sensibilidade",
                      "presente": p.exists(), "caminho": relativo(p)})
    return itens


def infere(itens):
    """(etapa, evidência, conflito) a partir das evidências presentes.

    Sem evidência de M3 em diante, a etapa é a mais avançada das evidências presentes. Uma
    etapa cujo prerrequisito não tem evidência sai como `indeterminada`, com as evidências
    conflitantes listadas.
    """
    presentes = [x for x in itens if x.get("presente") and ordem(x["etapa"]) is not None]
    if not presentes:
        return ("indeterminada", [], [x for x in itens if x.get("presente")])
    # Só a cadeia da busca (M3) tem prerrequisito de artefato; M1 e M2 são documentos.
    cadeia = [x for x in presentes if x["etapa"].startswith("M3") or
              x["etapa"].startswith("M4")]
    if cadeia:
        conflito = []
        achadas = {x["etapa"] for x in cadeia}
        for x in sorted(cadeia, key=lambda y: ordem(y["etapa"])):
            pre = PREREQUISITO.get(x["etapa"])
            if pre and pre not in achadas:
                conflito.append(x)
        if conflito:
            return ("indeterminada", [x for x in cadeia], conflito)
        maxima = max(cadeia, key=lambda x: ordem(x["etapa"]))["etapa"]
        return (maxima, [x for x in presentes if x["etapa"] == maxima], [])
    maximo = max(presentes, key=lambda x: ordem(x["etapa"]))
    return (maximo["etapa"], [maximo], [])


def nome(etapa):
    return POR_ID.get(etapa, {}).get("nome", etapa)


def nao_representada(etapa):
    return etapa in NAO_REPRESENTADAS
