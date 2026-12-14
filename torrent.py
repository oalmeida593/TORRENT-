#!/usr/bin/env python3
"""Cliente torrent simples em Python (libtorrent).

Uso:
    python torrent.py "magnet:?xt=urn:btih:..." [pasta_destino]
    python torrent.py arquivo.torrent [pasta_destino]
    python torrent.py --gui          # janela simples (Tkinter)

Baixe apenas conteúdo que você tem direito de baixar
(ex.: ISOs de Linux, arquivos próprios, domínio público).
"""
import os
import sys
import time

try:
    import libtorrent as lt
except ImportError:
    sys.exit(
        "Falta a biblioteca libtorrent.\n"
        "Instale com:  pip install libtorrent\n"
        "No Windows, se o pip falhar, baixe o instalador em "
        "https://www.libtorrent.org/ ou use:  conda install -c conda-forge libtorrent"
    )


def fmt_bytes(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


def add_torrent(session, source, dest):
    params = lt.add_torrent_params()
    params.save_path = dest
    if source.startswith("magnet:"):
        params = lt.parse_magnet_uri(source)
        params.save_path = dest
    else:
        params.ti = lt.torrent_info(source)
    handle = session.add_torrent(params)
    return handle


def download(source, dest="."):
    os.makedirs(dest, exist_ok=True)
    session = lt.session({"listen_interfaces": "0.0.0.0:6881"})
    handle = add_torrent(session, source, dest)
    print("Buscando metadados/peers... (Ctrl+C para parar)")
    try:
        while True:
            s = handle.status()
            name = s.name or "(sem nome ainda)"
            print(
                f"\r{name[:40]:40} {s.progress * 100:5.1f}%  "
                f"↓ {fmt_bytes(s.download_rate)}/s  ↑ {fmt_bytes(s.upload_rate)}/s  "
                f"peers: {s.num_peers}  estado: {s.state}   ",
                end="",
                flush=True,
            )
            if s.is_seeding:
                print(f"\nConcluído: {name}  ->  {os.path.abspath(dest)}")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nParado. O progresso parcial fica na pasta e continua na próxima vez.")
    finally:
        session.remove_torrent(handle)


def gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    root = tk.Tk()
    root.title("Torrent do Dito")
    root.geometry("560x220")

    tk.Label(root, text="Link magnet ou arquivo .torrent:").pack(anchor="w", padx=10, pady=(10, 0))
    entry = tk.Entry(root)
    entry.pack(fill="x", padx=10)

    dest_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads"))
    row = tk.Frame(root)
    row.pack(fill="x", padx=10, pady=8)
    tk.Label(row, text="Salvar em:").pack(side="left")
    tk.Entry(row, textvariable=dest_var).pack(side="left", fill="x", expand=True)
    tk.Button(row, text="Pasta...", command=lambda: dest_var.set(
        filedialog.askdirectory() or dest_var.get())).pack(side="left")
    tk.Button(row, text=".torrent...", command=lambda: entry.delete(0, "end") or entry.insert(
        0, filedialog.askopenfilename(filetypes=[("Torrent", "*.torrent")]))).pack(side="left")

    status = tk.Label(root, text="")
    status.pack(padx=10, anchor="w")
    bar = tk.Canvas(root, height=18, bg="#dddddd")
    bar.pack(fill="x", padx=10, pady=6)

    session = lt.session({"listen_interfaces": "0.0.0.0:6881"})
    state = {"handle": None}

    def start():
        source = entry.get().strip()
        if not source:
            messagebox.showwarning("Torrent", "Cole um link magnet ou escolha um arquivo .torrent")
            return
        os.makedirs(dest_var.get(), exist_ok=True)
        state["handle"] = add_torrent(session, source, dest_var.get())
        status.config(text="Buscando peers...")
        poll()

    def poll():
        h = state["handle"]
        if h is None:
            return
        s = h.status()
        w = bar.winfo_width() or 540
        bar.delete("fill")
        bar.create_rectangle(0, 0, w * s.progress, 18, fill="#2e9e4f", tags="fill")
        status.config(text=f"{s.name}  {s.progress * 100:.1f}%  "
                           f"↓ {fmt_bytes(s.download_rate)}/s  peers: {s.num_peers}")
        if s.is_seeding:
            status.config(text=f"Concluído: {s.name}")
            return
        root.after(1000, poll)

    tk.Button(root, text="Baixar", command=start).pack(pady=6)
    root.mainloop()


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] == "--gui":
        gui()
    else:
        download(args[0], args[1] if len(args) > 1 else ".")
