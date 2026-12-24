"""03_local_doc_rag: ローカル文書・PDF 質問 AI（独立GUI）。

Aletheion Suite Core Server (http://127.0.0.1:8080) と連携し、
文書を翻訳・保存して、横断検索および根拠引用付き Q&A を実行する。
"""

from __future__ import annotations

import json
import tkinter as tk
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

SERVER_URL = "http://127.0.0.1:8080"


class LocalDocRAGApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Aletheion ローカル文書 Q&A（RAG）")
        self.geometry("920x700")
        self._build_ui()

    def _build_ui(self) -> None:
        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # タブ1: 文書登録
        reg = ttk.Frame(nb, padding=10)
        nb.add(reg, text="1. 文書を登録")

        ttk.Label(reg, text="タイトル").pack(anchor=tk.W)
        self.doc_title = tk.StringVar()
        ttk.Entry(reg, textvariable=self.doc_title).pack(fill=tk.X, pady=3)

        ttk.Label(reg, text="タグ（カンマ区切り・任意）").pack(anchor=tk.W)
        self.doc_tags = tk.StringVar()
        ttk.Entry(reg, textvariable=self.doc_tags).pack(fill=tk.X, pady=3)

        self.translate_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(reg, text="登録時に日本語へ翻訳して保存する", variable=self.translate_var).pack(anchor=tk.W, pady=4)

        ttk.Label(reg, text="本文").pack(anchor=tk.W)
        self.doc_body = scrolledtext.ScrolledText(reg, height=16)
        self.doc_body.pack(fill=tk.BOTH, expand=True, pady=4)

        btn_row = ttk.Frame(reg)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="テキストファイル読込...", command=self.load_file).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_row, text="知識ベースへ登録", command=self.register_doc).pack(side=tk.LEFT, padx=4)

        # タブ2: 検索＆質問
        qa = ttk.Frame(nb, padding=10)
        nb.add(qa, text="2. 検索・引用付き質問")

        q_row = ttk.Frame(qa)
        q_row.pack(fill=tk.X, pady=4)
        self.query_var = tk.StringVar()
        ttk.Entry(q_row, textvariable=self.query_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        ttk.Button(q_row, text="キーワード検索", command=self.do_search).pack(side=tk.LEFT, padx=2)
        ttk.Button(q_row, text="AIに質問（引用付き）", command=self.do_ask).pack(side=tk.LEFT, padx=2)

        self.qa_output = scrolledtext.ScrolledText(qa, height=22)
        self.qa_output.pack(fill=tk.BOTH, expand=True, pady=6)

        self.status_var = tk.StringVar(value="待機中")
        ttk.Label(self, textvariable=self.status_var, padding=(12, 0, 12, 8)).pack(anchor=tk.W)

    def load_file(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("テキスト/Markdown", "*.txt *.md"), ("すべて", "*.*")])
        if not path:
            return
        p = Path(path)
        self.doc_title.set(p.stem)
        self.doc_body.delete("1.0", tk.END)
        self.doc_body.insert("1.0", p.read_text(encoding="utf-8", errors="replace"))

    def register_doc(self) -> None:
        title = self.doc_title.get().strip()
        content = self.doc_body.get("1.0", tk.END).strip()
        if not title or not content:
            messagebox.showwarning("入力不足", "タイトルと本文を入力してください。")
            return
        self.status_var.set("登録中...")
        self.update_idletasks()
        payload = json.dumps(
            {
                "title": title,
                "content": content,
                "tags": self.doc_tags.get().strip(),
                "translate_to": "ja" if self.translate_var.get() else None,
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{SERVER_URL}/api/apps/kb/documents",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            self.status_var.set(f"登録完了 (id: {data.get('id')})")
            messagebox.showinfo("登録完了", f"文書を登録しました。\nID: {data.get('id')}")
        except urllib.error.URLError as exc:
            self.status_var.set("接続エラー")
            messagebox.showerror("接続エラー", f"コアサーバー ({SERVER_URL}) に接続できません。\n{exc}")

    def do_search(self) -> None:
        q = urllib.parse.quote(self.query_var.get().strip())
        try:
            with urllib.request.urlopen(f"{SERVER_URL}/api/apps/kb/search?q={q}&limit=10", timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            lines = [f"- [{h['id']}] {h['title']} ({h['tags']})\n  {h['snippet']}" for h in data.get("results", [])]
            self.qa_output.delete("1.0", tk.END)
            self.qa_output.insert("1.0", "\n\n".join(lines) or "一致する文書がありません。")
            self.status_var.set(f"検索完了 ({len(lines)} 件)")
        except urllib.error.URLError as exc:
            messagebox.showerror("接続エラー", f"コアサーバー ({SERVER_URL}) に接続できません。\n{exc}")

    def do_ask(self) -> None:
        q = self.query_var.get().strip()
        if not q:
            return
        self.status_var.set("回答生成中...")
        self.update_idletasks()
        payload = json.dumps({"question": q, "top_k": 3}).encode("utf-8")
        req = urllib.request.Request(
            f"{SERVER_URL}/api/apps/kb/ask",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            cites = "\n".join(f"[{i+1}] {c['title']} (id={c['id']})" for i, c in enumerate(data.get("citations", [])))
            self.qa_output.delete("1.0", tk.END)
            self.qa_output.insert("1.0", f"{data.get('answer', '')}\n\n--- 引用元 ---\n{cites}")
            self.status_var.set("回答完了")
        except urllib.error.URLError as exc:
            self.status_var.set("接続エラー")
            messagebox.showerror("接続エラー", f"コアサーバー ({SERVER_URL}) に接続できません。\n{exc}")


if __name__ == "__main__":
    LocalDocRAGApp().mainloop()
