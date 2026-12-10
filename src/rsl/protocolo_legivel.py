"""Protocolo de busca legível: o Markdown montado dos oito arquivos TOML de `[protocolo]`.

`protocolo gerar` é a única via de escrita de `[relato] protocolo`. O documento é saída:
nenhum subcomando lê valor dele, e `documentos validar` reprova o que difere da geração a
partir dos arquivos correntes. Ordem e títulos vêm de `gramatica.SECOES_LEGIVEIS`; o nome de
cada tabela é o da gramática (decisão 1 da change `decomposicao-do-protocolo`). O documento
nomeia chaves, nunca caminhos configurados.
"""

import difflib

from .dominio import SECOES_LEGIVEIS, le_arquivo
from .dominio.controle_terminologico import (CAB_QUADRO, I_CT, LINHAS_CT, NIVEL_CT,
                                             T_CT_INSTRUMENTOS, T_CT_QUADROS)
from .dominio.criterios import T_C_CRITERIOS
from .dominio.esquema import CHAVES_PROTOCOLO
from .dominio.expressoes import T_E_EXPRESSOES, T_E_NOTAS, T_E_PARAMETROS, T_E_STRINGS
from .dominio.fontes import (MARCA_ORDEM, SUFIXO_ORDEM, TITULO_ACERVOS,
                             TITULO_ACERVOS_PESSOAIS, TITULO_SEMENTES, T_F_BASES)
from .dominio.instrumentos import T_I_FERRAMENTAS, T_I_INSTRUMENTOS
from .dominio.procedimentos import T_P_PROCEDIMENTOS
from .dominio.questoes import I_FCT, T_Q_ESPECIFICAS, T_Q_FACETAS
from .dominio.revocacao import T_R_DIMENSOES, T_R_ESCADA
from .arquivos import grava
from .saida import Saida

CHAVE = "relato.protocolo"
CMD_GERAR = "python3 -m rsl protocolo gerar --gravar"
SIM, NAO = "Sim", "Não"


def _celula(valor):
    """Uma célula de tabela Markdown: a barra vertical se escapa e a quebra de linha vira
    espaço, para a linha não se partir."""
    return " ".join(str(valor).split()).replace("|", "\\|")


def _tabela(cabecalho, linhas):
    saida = ["| " + " | ".join(cabecalho) + " |", "| " + " | ".join("---" for _ in cabecalho) + " |"]
    saida += ["| " + " | ".join(_celula(c) for c in linha) + " |" for linha in linhas]
    return "\n".join(saida)


def _titulo(nivel, texto):
    return f"{'#' * nivel} {texto}"


def _lista(itens):
    return ", ".join(itens)


def _codigo(texto):
    return f"`{texto}`"


# --------------------------------------------------------------------- por seção
# Cada função recebe o dado do arquivo e devolve os blocos (parágrafos, listas, tabelas) que
# vêm sob o título; sem bloco, a seção opcional vazia não aparece.
def _questao_geral(d):
    return [f"- QGR: {d['questao_geral'].strip()}", d["estrutura"].strip()]


def _especificas(d):
    return ["\n".join(f"- {q['id']}: {q['texto']}" for q in d["especificas"])]


def _facetas(d):
    return [_tabela(("Id faceta", "Faceta", "Âncora obrigatória"),
                    [(f["id"], f["nome"], SIM if f["ancora"] else NAO) for f in d["facetas"]])]


def _quadros(d):
    """Um quadro por faceta, sob `### QTn (FCTn)`, com o cabeçalho e as linhas da gramática."""
    blocos = []
    for q in d["quadros"]:
        numero = q["faceta"].removeprefix(I_FCT.prefixo)
        blocos.append(_titulo(NIVEL_CT, f"{I_CT.prefixo}{numero} ({q['faceta']})"))
        idiomas = list(q[LINHAS_CT[0].interno])
        linhas = [(f"*{r.texto}*", *(_lista(q[r.interno][i]) for i in idiomas))
                  for r in LINHAS_CT]
        blocos.append(_tabela((CAB_QUADRO, *idiomas), linhas))
    return blocos


def _instrumentos_ct(d):
    return [_tabela(("Sigla", "Instrumento", "Modo", "Caminho", "Idiomas", "FCTs"),
                    [(i["sigla"], i["instrumento"], i["modo"], i["caminho"],
                      _lista(i["idiomas"]), _lista(i["facetas"])) for i in d["instrumentos"]])]


def _strings(d):
    return [_tabela(("ID String", "Faceta", "String"),
                    [(s["id"], s["faceta"], s["string"]) for s in d["strings"]])]


def _expressoes(d):
    return [_tabela(("ID", "Expressão", "Finalidade", "Modo de execução", "Uso dos resultados"),
                    [(e["id"], e["composicao"], e["finalidade"], e["modo_execucao"],
                      e["uso_resultados"]) for e in d["expressoes"]])]


def _notas(d):
    notas = d.get("notas", [])
    return [_tabela(("Item", "Regra operacional"), [(n["item"], n["regra"]) for n in notas])] \
        if notas else []


def _parametros(d):
    itens = d.get("parametros", [])
    return [_tabela(("Parâmetro", "Valor", "Uso"),
                    [(_codigo(p["parametro"]), p["valor"], p["uso"]) for p in itens])] \
        if itens else []


def _criterios(d):
    return [_tabela(("ID critério", "Dimensão", "Ação", "Critério", "Justificativa"),
                    [(c["id"], c["dimensao"], c["acao"], c["criterio"], c["justificativa"])
                     for c in d["criterios"]])]


def _dimensoes(d):
    return [_tabela(("Dimensão", "Situação do projeto", "Orientação", "Onde se materializa"),
                    [(x["id"], x["situacao"], x["orientacao"], x["onde"])
                     for x in d["dimensoes"]]),
            f"Orientação geral: {d['orientacao_geral']}."]


def _escada(d):
    degraus = d.get("escada", [])
    if not degraus:
        return []
    blocos = [_tabela(("Degrau", "Classe", "Ajuste", "Categoria de sintaxe", "Efeito esperado"),
                      [(x["degrau"], x["classe"], x["ajuste"], _codigo(x["categoria"]),
                        x["efeito"]) for x in degraus])]
    if d.get("escada_ordem", "").strip():
        blocos.append(f"Ordem: {d['escada_ordem'].strip()}")
    if d.get("escada_regra", "").strip():
        blocos.append(f"Regra de decisão: {d['escada_regra'].strip()}")
    return blocos


def _bases(d):
    return [_tabela(("ID Base", "Sigla", "Nome da base", "Justificativa"),
                    [(b["id"], b["sigla"], b["nome"], b["justificativa"]) for b in d["bases"]]),
            f"{MARCA_ORDEM}: {d['ordem_execucao'].strip()}{SUFIXO_ORDEM}",
            f"Via de acesso: {d['via_de_acesso'].strip()}"]


def _campo(nome):
    """Seção de um campo de prosa do nível do arquivo; vazio, a seção não aparece."""
    def blocos(d):
        texto = d.get(nome, "").strip()
        return [texto] if texto else []
    return blocos


def _procedimentos(d):
    return [_tabela(("ID", "Etapa", "Ação operacional", "Registro", "Ferramenta"),
                    [(p["id"], p["etapa"], p["acao"], _lista(p["registro"]),
                      _lista(p["ferramenta"])) for p in d["procedimentos"]])]


def _instrumentos(d):
    return [_tabela(("ID", "Instrumento", "Conteúdo mínimo"),
                    [(i["id"], i["instrumento"], i["conteudo_minimo"])
                     for i in d["instrumentos"]])]


def _ferramentas(d):
    return [_tabela(("ID", "Ferramenta", "Uso previsto", "Controle"),
                    [(f["id"], f["ferramenta"], f["uso_previsto"], f["controle"])
                     for f in d["ferramentas"]])]


# Título da seção (de `SECOES_LEGIVEIS`) → o que ela traz. Seção sem entrada é só título.
CORPO = {
    "Questão geral de revisão": _questao_geral,
    T_Q_ESPECIFICAS.exibicao: _especificas,
    T_Q_FACETAS.exibicao: _facetas,
    T_CT_QUADROS.exibicao: _quadros,
    T_CT_INSTRUMENTOS.exibicao: _instrumentos_ct,
    T_E_STRINGS.exibicao: _strings,
    T_E_EXPRESSOES.exibicao: _expressoes,
    T_E_NOTAS.exibicao: _notas,
    T_E_PARAMETROS.exibicao: _parametros,
    T_C_CRITERIOS.exibicao: _criterios,
    T_R_DIMENSOES.exibicao: _dimensoes,
    T_R_ESCADA.exibicao: _escada,
    T_F_BASES.exibicao: _bases,
    TITULO_ACERVOS: _campo("acervos_especiais"),
    TITULO_ACERVOS_PESSOAIS: _campo("acervos_pessoais"),
    TITULO_SEMENTES: _campo("conjunto_semente"),
    T_P_PROCEDIMENTOS.exibicao: _procedimentos,
    T_I_INSTRUMENTOS.exibicao: _instrumentos,
    T_I_FERRAMENTAS.exibicao: _ferramentas,
    "Extração dos dados": _campo("extracao"),
}
# Seção opcional: some quando não traz bloco. As demais, mesmo vazias, aparecem.
OPCIONAIS = {T_E_NOTAS.exibicao, T_E_PARAMETROS.exibicao, T_R_ESCADA.exibicao,
             TITULO_ACERVOS_PESSOAIS}


def dados_do_protocolo(textos):
    """O dado de cada arquivo, pelo esquema da gramática (ProtocoloInvalido se algum não lê)."""
    return {c: le_arquivo(c, textos[c]) for c in CHAVES_PROTOCOLO}


def monta(textos):
    """O protocolo legível, a partir dos textos dos oito arquivos (`{chave: texto}`)."""
    dados = dados_do_protocolo(textos)
    blocos = []
    for nivel, titulo, chave, _ in SECOES_LEGIVEIS:
        corpo = CORPO.get(titulo)
        partes = corpo(dados[chave]) if corpo else []
        if titulo in OPCIONAIS and not partes:
            continue
        blocos.append(_titulo(nivel, titulo))
        blocos += partes
    return "\n\n".join(blocos) + "\n"


# ------------------------------------------------------------ conferência e geração
def problema_do_gerado(ctx, ligada=True):
    """Texto do problema se `[relato] protocolo` não é o que a geração produz (ou não existe);
    None se confere. `ligada=False` desliga a conferência, para o autoteste provar que o caso
    da edição à mão falha sem ela."""
    if not ligada:
        return None
    novo = monta(ctx.arquivos_do_protocolo)
    atual = ctx.texto_relato
    if atual is None:
        return ("`[relato] protocolo` não existe; o protocolo legível é saída — gerar com "
                f"`{CMD_GERAR}`")
    if atual == novo:
        return None
    a, b = atual.splitlines(), novo.splitlines()
    k = next((i for i, (x, y) in enumerate(zip(a + [None] * len(b), b + [None] * len(a)), 1)
              if x != y), 1)
    return (f"`[relato] protocolo` difere da geração a partir da linha {k}; o protocolo "
            f"legível é saída — corrigir o arquivo de `[protocolo]` e gerar com `{CMD_GERAR}`")


def _diferenca(atual, novo, limite=40):
    linhas = list(difflib.unified_diff((atual or "").splitlines(), novo.splitlines(),
                                       "gravado", "gerado", lineterm="", n=0))
    saida = [f"  {x[:160]}" for x in linhas[:limite]]
    if len(linhas) > limite:
        saida.append(f"  … mais {len(linhas) - limite} linha(s) de diferença")
    return saida


def gera(ctx, gravar=False, saida=print):
    """Ensaio (diferença) ou gravação do protocolo legível. Devolve o código de saída."""
    novo = monta(ctx.arquivos_do_protocolo)
    atual = ctx.texto_relato
    rotulo = "[relato] protocolo"
    if atual == novo:
        saida(f"Sem diferença: `{rotulo}` é o gerado; nada mudaria e nada foi gravado.")
        return Saida.OK
    saida(f"`{rotulo}` {'não existe' if atual is None else 'difere do gerado'}:")
    for linha in _diferenca(atual, novo):
        saida(linha)
    if not gravar:
        saida("Ensaio: nada foi gravado.")
        return Saida.REPROVADO
    # Relê os arquivos do disco imediatamente antes de gravar: o que mudou depois da leitura
    # recusa a gravação, e a edição do pesquisador não se perde.
    if monta(releitura(ctx).arquivos_do_protocolo) != novo:
        saida("Gravação recusada: um arquivo de `[protocolo]` mudou durante a execução. "
              "Nada foi gravado.")
        return Saida.REPROVADO
    caminho = ctx.config.caminho(CHAVE)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    grava(caminho, novo)
    saida(f"Gravado: {ctx.config.valor(CHAVE)}")
    return Saida.OK


def releitura(ctx):
    """Contexto que relê do disco os oito arquivos (o autoteste injeta a mudança entre a
    leitura e a gravação por aqui)."""
    from .contexto import Contexto                                  # noqa: PLC0415
    return Contexto(ctx.config)


def cmd_gerar(ctx, a):
    return gera(ctx, gravar=a.gravar)
