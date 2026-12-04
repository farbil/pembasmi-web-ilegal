#!/usr/bin/env python3

import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

HERE = os.path.dirname(os.path.abspath(__file__))
CLI = os.path.join(HERE, "cari_judi.py")
DEFAULT = {"blocklist": "daftar_judi.txt", "search": "kandidat.txt"}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pencari Situs Judi")
        self.geometry("720x560")
        self.minsize(600, 460)
        self.proc = None
        self.q = queue.Queue()
        self._build()

    def _build(self):
        self.columnconfigure(0, weight=1)

        mode = tk.LabelFrame(self, text="Mode")
        mode.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))

        self.mode = tk.StringVar(value="blocklist")
        ttk.Radiobutton(mode, text="Unduh blocklist publik",
                        variable=self.mode, value="blocklist",
                        command=self._mode_changed).grid(
            row=0, column=0, sticky="w", padx=6, pady=4)
        ttk.Radiobutton(mode, text="Cari kandidat baru via Bing",
                        variable=self.mode, value="search",
                        command=self._mode_changed).grid(
            row=0, column=1, sticky="w", padx=6)

        tk.Label(self, text="Kata kunci tambahan, pisahkan dengan koma "
                            "(hanya mode cari)").grid(
            row=1, column=0, sticky="w", padx=10, pady=(8, 2))
        self.kata = tk.Entry(self)
        self.kata.grid(row=2, column=0, sticky="ew", padx=10)

        out = tk.Frame(self)
        out.grid(row=3, column=0, sticky="ew", padx=10, pady=8)
        out.columnconfigure(1, weight=1)
        tk.Label(out, text="Simpan ke").grid(row=0, column=0, sticky="w")
        self.output = tk.StringVar(value=DEFAULT["blocklist"])
        ttk.Entry(out, textvariable=self.output).grid(
            row=0, column=1, sticky="ew", padx=6)
        ttk.Button(out, text="Pilih...", width=8,
                   command=self.pick).grid(row=0, column=2)

        run = tk.Frame(self)
        run.grid(row=4, column=0, sticky="new", padx=10)
        self.btn = ttk.Button(run, text="Mulai", command=self.start)
        self.btn.pack(side="left")
        self.status = tk.Label(run, text="Siap", anchor="w")
        self.status.pack(side="left", padx=10)

        log = tk.LabelFrame(self, text="Keluaran")
        log.grid(row=5, column=0, sticky="nsew", padx=10, pady=8)
        log.columnconfigure(0, weight=1)
        log.rowconfigure(0, weight=1)
        self.rowconfigure(5, weight=1)
        self.out = tk.Text(log, wrap="word", state="disabled", height=12)
        self.out.grid(row=0, column=0, sticky="nsew")
        sb = ttk.Scrollbar(log, command=self.out.yview)
        sb.grid(row=0, column=1, sticky="ns")
        self.out.configure(yscrollcommand=sb.set)

        self.protocol("WM_DELETE_WINDOW", self.close)
        self._mode_changed()

    def _mode_changed(self):
        search = self.mode.get() == "search"
        self.kata.configure(state="normal" if search else "disabled")
        current = self.output.get()
        if current in DEFAULT.values() or not current:
            self.output.set(DEFAULT[self.mode.get()])

    def pick(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt", initialfile=self.output.get(),
            filetypes=[("Text", "*.txt"), ("Semua file", "*.*")])
        if path:
            self.output.set(path)

    def start(self):
        if not self.output.get().strip():
            messagebox.showwarning("Nama file kosong", "Isi nama file keluaran.")
            return
        args = [sys.executable, CLI, "-o", self.output.get().strip()]
        if self.mode.get() == "search":
            args.append("--cari")
            for word in self.kata.get().split(","):
                word = word.strip()
                if word:
                    args += ["--kata", word]

        self.out.configure(state="normal")
        self.out.delete("1.0", "end")
        self.out.configure(state="disabled")
        self.btn.configure(state="disabled")
        self.status.configure(text="Berjalan...")

        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        self.proc = subprocess.Popen(
            args, cwd=HERE, env=env, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding="utf-8",
            errors="replace")
        threading.Thread(target=self._reader, args=(self.proc,),
                         daemon=True).start()
        self.after(120, self._drain)

    def _reader(self, proc):
        for line in proc.stdout:
            self.q.put(line)
        proc.wait()
        self.q.put(None)

    def _drain(self):
        while True:
            try:
                line = self.q.get_nowait()
            except queue.Empty:
                break
            if line is None:
                self._done()
                return
            self.out.configure(state="normal")
            self.out.insert("end", line)
            self.out.see("end")
            self.out.configure(state="disabled")
        self.after(120, self._drain)

    def _done(self):
        code = self.proc.returncode if self.proc else None
        self.proc = None
        self.btn.configure(state="normal")
        self.status.configure(
            text="Selesai" if code == 0 else "Selesai dengan error")

    def close(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
