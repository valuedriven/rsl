"""Leitura e escrita de arquivo: o único lugar do código que grava arquivo ou lê TOML.

`le_toml` é a leitura em cache por texto; `grava` é a escrita atômica, com `encoding` e
`newline` explícitos; `grava_varios` é a gravação tudo ou nada de vários arquivos; e
`grava_pasta` cria uma pasta com os seus arquivos de uma vez. A serialização
(`toml_texto`) e a edição no lugar (`toml_edicao`) ficam internas e se leem daqui. Fora
deste pacote e do autoteste, nenhum módulo grava arquivo nem importa `tomllib`.
"""

import contextlib
import functools
import os
import pathlib
import pickle
import shutil
import tempfile
import tomllib

from .toml_edicao import EdicaoImpossivel, cabecalhos, confere, localiza, troca
from .toml_texto import Literal, documento, literal, tabela, texto, valor

TOMLDecodeError = tomllib.TOMLDecodeError


def caminho_do_manifesto(raiz, arquivo):
    """O caminho do manifesto: absoluto como veio; relativo resolvido contra a raiz do
    projeto, nas duas leituras de manifesto (`buscas importar --lote` e `buscas sondar
    --lote`)."""
    caminho = pathlib.Path(arquivo)
    return caminho if caminho.is_absolute() else pathlib.Path(raiz) / caminho


def _modo_novo():
    """O modo que `open(..., "w")` daria ao arquivo novo (0666 menos a umask)."""
    mascara = os.umask(0)
    os.umask(mascara)
    return 0o666 & ~mascara


def _prepara(caminho, conteudo, encoding, newline):
    """Grava `conteudo` num temporário do mesmo diretório e devolve o caminho dele, já com o
    modo do destino quando ele existe (o de um arquivo novo, quando não)."""
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=caminho.parent, prefix=".tmp_",
                               suffix=caminho.suffix or ".md")
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline=newline) as fh:
            fh.write(conteudo)
        try:
            modo = os.stat(caminho).st_mode & 0o7777
        except FileNotFoundError:
            modo = _modo_novo()
        os.chmod(tmp, modo)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return pathlib.Path(tmp)


def grava(caminho, conteudo, *, encoding="utf-8", newline=""):
    """Grava `conteudo` de forma atômica: temporário no mesmo diretório e `os.replace`;
    falha no meio não toca o arquivo anterior."""
    tmp = _prepara(caminho, conteudo, encoding, newline)
    try:
        os.replace(tmp, caminho)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def grava_varios(pares):
    """Grava `[(caminho, texto)]` tudo ou nada: um temporário ao lado de cada um, a troca de
    um por um e, se uma troca falha, a restauração do conteúdo anterior das já feitas."""
    temporarios, feitos = [], []
    try:
        for caminho, conteudo in pares:
            temporarios.append((pathlib.Path(caminho),
                                _prepara(caminho, conteudo, "utf-8", "")))
        for caminho, tmp in temporarios:
            existe = caminho.exists()
            original = caminho.read_bytes() if existe else None
            modo = caminho.stat().st_mode & 0o7777 if existe else None
            os.replace(tmp, caminho)
            feitos.append((caminho, original, modo))
    except BaseException:
        for caminho, original, modo in reversed(feitos):
            if original is None:
                caminho.unlink(missing_ok=True)
            else:
                caminho.write_bytes(original)
                os.chmod(caminho, modo)
        for _, tmp in temporarios:
            tmp.unlink(missing_ok=True)
        raise


def grava_pasta(pasta, textos):
    """Cria `pasta` com os arquivos `{nome: texto}` de uma vez: grava numa pasta temporária
    ao lado e a renomeia, de modo que a pasta não existe pela metade."""
    pasta = pathlib.Path(pasta)
    pasta.parent.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f".{pasta.name}-", dir=pasta.parent))
    try:
        for nome, conteudo in textos.items():
            (tmp / nome).write_text(conteudo, encoding="utf-8")
        os.rename(tmp, pasta)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


@contextlib.contextmanager
def temporaria(prefixo="rsl_"):
    """Pasta temporária que some ao fim do `with`, para trabalho intermediário."""
    with tempfile.TemporaryDirectory(prefix=prefixo) as tmp:
        yield pathlib.Path(tmp)


@functools.lru_cache(maxsize=256)
def _toml_serializado(texto):
    return pickle.dumps(tomllib.loads(texto), protocol=pickle.HIGHEST_PROTOCOL)


def le_toml(texto):
    """`tomllib.loads(texto)`, com a leitura de cada texto feita uma vez por processo. O
    dado guardado é o serializado, e cada chamada recebe uma cópia nova: quem altera o dict
    devolvido não altera o que a próxima chamada lê. Texto ilegível levanta
    `tomllib.TOMLDecodeError`, como `tomllib.loads`, e nada fica guardado."""
    return pickle.loads(_toml_serializado(str(texto)))
