# TORRENT-

Cliente torrent simples em Python, feito com a biblioteca libtorrent.
Baixa por link magnet ou arquivo `.torrent`, mostra progresso, velocidade e peers.

## Como usar no Windows

1. Instale o Python (marque "Add Python to PATH" no instalador).
2. Abra o Prompt de Comando nesta pasta e instale a biblioteca:

```
pip install -r requirements.txt
```

3. Abra a janela do programa:

```
python torrent.py --gui
```

Cole o link magnet (ou escolha um arquivo `.torrent`), escolha a pasta e clique em **Baixar**.

## Linha de comando

```
python torrent.py "magnet:?xt=urn:btih:..." C:\Downloads
python torrent.py arquivo.torrent C:\Downloads
```

Se parar no meio (Ctrl+C), o progresso parcial fica na pasta e o download continua de onde parou na próxima vez.

> Baixe apenas conteúdo que você tem direito de baixar (ISOs de Linux, arquivos próprios, domínio público etc.).
