"""O contrato legível da gramática, montado a partir dos donos.

Importa os donos numa lista fixa, para que todo elemento esteja registrado antes de o texto
ser montado, e agrupa os elementos por documento: os oito arquivos do protocolo de busca, a
fonte do procedimento de busca por arquivo da pasta da base, o arquivo de sementes, o de
termos, o registro de consultas, o arquivo de avaliação e o guia de procedimentos.
"""

from .dominio.esquema import (CALCULADO, CHAVES_PROTOCOLO, DOC, DOCUMENTOS, ELEMENTOS,
                              FONTE, PROCEDIMENTO, PROSA, PROTOCOLO, SONDAGEM)
from . import adaptadores as E
from .avaliacao import esquema as _A
from .auditoria_corpus import esquema as _C
from .catalogo import GUIA, forma_guia
from .termos import esquema as _T


def _linhas_do_elemento(e):
    linhas = [f"  [{e.exigencia:<9}] {e.rotulo}"]
    if e.forma():
        linhas.append(f"      forma: {e.forma()}")
    if e.descricao:
        if e.descricao.startswith(PROSA):
            linhas.append(f"      {e.descricao}")
        else:
            rotulo = "cálculo" if e.exigencia == CALCULADO else "reprova"
            linhas.append(f"      {rotulo}: {e.descricao}")
    return linhas


def _grupo_do_protocolo(chave):
    """Grupo de `[protocolo] <chave>` no contrato: as tabelas na ordem do arquivo, cada uma
    com o nome de exibição e os campos, com tipo, exigência e domínio."""
    linhas = [f"{'=' * 8} {DOC[chave]} (arquivo TOML do protocolo de busca)"]
    for e in (x for x in ELEMENTOS if x.documento == DOC[chave]):
        linhas += _linhas_do_elemento(e)
    linhas.append("")
    return linhas


def contrato():
    """O contrato legível, a partir das declarações, agrupado por documento; a fonte do
    procedimento de busca, por arquivo da pasta da base."""
    linhas = []
    for doc in DOCUMENTOS:
        if doc == SONDAGEM:
            continue                  # vai no grupo do sondagens.toml
        if doc == PROTOCOLO:
            # A forma Markdown anterior à decomposição não é contrato: a migração para os
            # arquivos TOML terminou e o leitor Markdown foi retirado. As declarações que os
            # leitores TOML ainda usam como forma continuam no registro, fora do contrato.
            for chave in CHAVES_PROTOCOLO:
                linhas += _grupo_do_protocolo(chave)
            continue
        if doc != FONTE:
            linhas.append(f"{'=' * 8} {doc}")
            for e in (x for x in ELEMENTOS if x.documento == doc):
                linhas += _linhas_do_elemento(e)
            linhas.append("")
            continue
        linhas.append(f"{'=' * 8} pasta da base ({FONTE}): `[execucao] buscas`, com "
                      f"`{{sigla}}`; {len(E.ARQUIVOS_DA_PASTA)} arquivos de nome fixo")
        for papel, (nome, natureza) in E.ARQUIVOS_DA_PASTA.items():
            if papel in E.ARQUIVOS_EDITAVEIS:
                tipo = "edita-se"
            elif papel in E.ARQUIVOS_DO_FLUXO:
                tipo = "escrito só pelo fluxo de execução"
            else:
                tipo = "saída de geração"
            linhas.append(f"  {nome} ({tipo}): {natureza}")
        for e in (x for x in ELEMENTOS if x.documento == FONTE
                  and E.arquivo_do_elemento(x) is None):
            linhas += _linhas_do_elemento(e)
        linhas.append("")
        for papel in E.ARQUIVOS_EDITAVEIS:
            linhas.append(f"{'=' * 8} pasta da base › {E.arquivo(papel)}")
            for e in (x for x in ELEMENTOS if E.arquivo_do_elemento(x) == papel):
                linhas += _linhas_do_elemento(e)
            linhas.append("")
    linhas.append(f"{'=' * 8} {GUIA}")
    for tipo, forma, descricao in forma_guia():
        linhas.append(f"  [{'exigido':<8}] {tipo}: {forma}")
        linhas.append(f"      reprova: {descricao}")
    linhas.append("")
    linhas.append("O protocolo de busca legível (`[relato] protocolo`) não tem grupo: é saída "
                  "de `python3 -m rsl protocolo gerar`, montada só dos arquivos de "
                  "`[protocolo]` na ordem de `SECOES_LEGIVEIS`.")
    linhas.append("A forma Markdown do protocolo de busca anterior à decomposição não tem "
                  "grupo: não é fonte configurável, e o leitor dela foi retirado quando a "
                  "migração para os arquivos TOML terminou.")
    linhas.append(f"O {PROCEDIMENTO} de cada base ({E.arquivo('procedimento')}, na pasta da "
                  f"base) não tem grupo: é saída de `python3 -m rsl buscas gerar`, "
                  f"gerado da fonte, do protocolo e do arquivo de sementes; edita-se a fonte. "
                  f"Categorias mínimas de [[sintaxe]]: {', '.join(E.CATEGORIAS)}.")
    linhas.append("Níveis: exigido — ausente ou fora da forma, PROTOCOLO_ILEGIVEL; opcional — "
                  "ausente, vale o padrão ou a conferência relata; presente e fora da forma, "
                  "PROTOCOLO_ILEGIVEL; calculado — a leitura o calcula, e declará-lo "
                  "reprova.")
    return "\n".join(linhas)
