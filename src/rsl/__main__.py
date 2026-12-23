"""Ponto de entrada único: `python3 -m rsl <subcomando>`, a partir da raiz do projeto.

Com `src/` fora do caminho de importação: `PYTHONPATH=src python3 -m rsl <subcomando>`.

Este é o único módulo que encerra o processo. Os demais devolvem um código de saída ou
levantam uma exceção tipada (`erros.py`), que é convertida aqui no código correspondente.
"""

import argparse
import contextlib
import os
import sys

from . import config as CFG
from . import erros
from . import saida as S
from . import tabela_de_comandos as T
from .dominio.esquema import AVALIACAO, CHAVES_PROTOCOLO, DOC, SEMENTES
from .saida import Saida, linha_final, tabela

AJUDA = f"""\
Códigos de saída (todos os subcomandos):
{tabela()}
Quando mais de uma condição ocorre, vale a mais grave: CONFIGURACAO, PROTOCOLO_ILEGIVEL, DADOS, FONTE_EXTERNA, REPROVADO, PARCIAL.
A forma textual termina sempre com o bloco `RESUMO`; em código diferente de OK, depois dele saem o bloco `AÇÕES CORRETIVAS` e a linha que nomeia o código, nessa ordem, e nada mais.
Com `--json`, o fecho textual vai para o stderr, o stdout fica só com o objeto legível por máquina (que traz o campo `resumo` e não traz `acoes`), e as ações corretivas são só da forma textual.
A saída é enxuta por padrão; `--verbose` acrescenta medidas, itens aprovados, tabelas de conferência e caminhos de fonte, sem mudar o código de saída nem o `RESUMO`.
A largura máxima da linha é `[apresentacao] largura` do `config.toml` (padrão 80, inteiro de 40 a 200), inclusive na ajuda; o documento `--json` e os arquivos gravados não são quebrados.
"""


# Seções da ajuda do topo: cada componente na entidade dele (ver `tabela_de_comandos`).


class _Parser(argparse.ArgumentParser):
    """Erro de argumento sai com USO, com a ajuda do comando na ação corretiva e o resumo do
    erro de uso; o fecho é impresso pelo `main`."""

    _json_pedido = False

    def error(self, message):
        destino = sys.stderr if self._json_pedido else sys.stdout
        self.print_usage(destino)
        print(f"{self.prog}: erro: {message}", file=destino)
        S.registra_acao(f"consultar a ajuda do comando com `{self.prog.strip()} -h`")
        S.registra_resumo(f"erro de uso: {message}")
        raise SystemExit(int(Saida.USO))


def _parser():
    """(parser, {componente: parser do componente}) montado da tabela de comandos."""
    return T.monta(_Parser, __doc__, T.texto_secoes() + AJUDA, AJUDA)


def _mensagem(e, ctx):
    if isinstance(e, erros.ConfiguracaoInvalida):
        return f"Configuração inválida — {e}"
    if isinstance(e, erros.ProtocoloInvalido):
        if ctx is None:
            onde = ""
        elif e.documento == SEMENTES:
            onde = f" ({ctx.caminho_sementes})"
        elif e.documento == AVALIACAO:
            onde = f" ({ctx.caminho_avaliacao})"
        else:
            chave = next((c for c in CHAVES_PROTOCOLO if DOC[c] == e.documento), None)
            onde = f" ({ctx.caminhos_do_protocolo[chave]})" if chave else ""
        return f"Protocolo ilegível{onde} — {e}"
    if isinstance(e, erros.DadosInvalidos):
        return f"Dados ausentes ou ilegíveis — {e}"
    if isinstance(e, erros.FonteExterna):
        return f"Fonte externa interrompida — {e}"
    return str(e)


def _fecha(codigo, como_json=False):
    """Imprime o fecho: sempre o bloco `RESUMO`; em código diferente de OK, o bloco
    `AÇÕES CORRETIVAS` e a linha do código, nessa ordem; depois dela, nada.

    O código de saída já é o canal de status. Com `--json`, o stdout é reservado ao objeto
    legível por máquina; todo o fecho textual vai para o stderr.
    """
    codigo = Saida(codigo)
    destino = sys.stderr if como_json else sys.stdout
    for linha in S.bloco_resumo():
        print(linha, file=destino)
    if codigo == Saida.OK:
        return
    for linha in S.bloco_acoes():
        print(linha, file=destino)
    print(linha_final(codigo), file=destino)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    json_pedido = "--json" in argv
    largura_do_ambiente = os.environ.pop(S.VARIAVEL_LARGURA, None)
    largura_inicial = (int(largura_do_ambiente) if largura_do_ambiente is not None
                       else CFG.largura_do_arquivo())
    with S.em_largura(largura_inicial), S.em_fluxo(), S.em_acoes(), S.em_resumo():
        ap, grupos = _parser()
        anterior = _Parser._json_pedido
        _Parser._json_pedido = json_pedido
        try:
            a = ap.parse_args(argv)
        except SystemExit as x:
            codigo = Saida(x.code) if isinstance(x.code, int) else Saida.USO
            if codigo != Saida.OK:
                S.garante_acao()
                _fecha(codigo, json_pedido)
            return int(codigo)
        finally:
            _Parser._json_pedido = anterior
        executa = getattr(a, "executa", None)
        if executa is None:
            grupo = grupos.get(argv[0]) if argv else None
            alvo = grupo or ap
            alvo.print_help(sys.stderr if json_pedido else sys.stdout)
            caminho = f"{erros.CMD} {argv[0]}" if grupo else erros.CMD
            S.registra_acao(f"consultar a ajuda do comando com `{caminho} -h`")
            S.registra_resumo(f"erro de uso: sem subcomando; a ajuda de `{caminho}` lista "
                              f"os comandos")
            S.garante_acao()
            _fecha(Saida.USO, json_pedido)
            return int(Saida.USO)
        from .contexto import Contexto                              # noqa: PLC0415
        ctx = None
        comando = getattr(a, "_comando", None)
        como_json = bool(getattr(a, "json", False))
        # `--detalhado` implica `--verbose` no autoteste e em `projeto avaliar`, os únicos
        # comandos que o declaram.
        verboso = (bool(getattr(a, "verbose", False))
                   or bool(getattr(a, "detalhado", False)))
        # `mostrar` e `validar` têm o stdout inteiro reservado ao objeto JSON: a saída
        # incidental de uma função interna vai para o stderr, e o handler entrega o documento
        # por `saida.imprime_json`.
        json_do_comando = bool(como_json and comando is not None
                               and comando.verbo in ("mostrar", "validar"))
        with S.em_verboso(verboso), contextlib.ExitStack() as pilha:
            pilha.enter_context(S.em_json() if json_do_comando
                                else contextlib.nullcontext())
            try:
                if executa.contexto_de(a):
                    try:
                        ctx = Contexto.carrega(
                            copia=bool(getattr(a, "copia", False)),
                            saida=(lambda linha: print(linha, file=sys.stderr))
                            if como_json else print)
                    except erros.ErroRSL:
                        pilha.enter_context(S.em_largura(S.LARGURA_PADRAO))
                        raise
                    largura = (int(largura_do_ambiente)
                               if largura_do_ambiente is not None
                               else ctx.config.largura())
                    pilha.enter_context(S.em_largura(largura))
                codigo = Saida(executa(ctx, a))
            except erros.ErroRSL as e:
                mensagem = _mensagem(e, ctx)
                codigo = Saida(e.codigo)
                e.relata(comando)
                if not S.resumo_declarado():
                    S.registra_resumo(f"interrompido: {mensagem}")
                if como_json:
                    S.imprime_json({"erro": mensagem, "codigo": int(e.codigo)})
                else:
                    print(mensagem)
            if codigo != Saida.OK:
                S.garante_acao()
            _fecha(codigo, como_json)
        return int(codigo)


if __name__ == "__main__":
    sys.exit(main())
