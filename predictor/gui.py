from __future__ import annotations

import os
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from tkinter import BooleanVar, Tk, ttk, messagebox

from .api import PredictionAPI
from .resources import last_synced_info, results_dir


def _open_folder(path: Path) -> None:
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            import subprocess

            subprocess.run(["open", str(path)], check=False)
        else:
            import subprocess

            subprocess.run(["xdg-open", str(path)], check=False)
    except Exception:
        pass


def create_app() -> Tk:
    root = Tk()
    root.title("预测工具 - 最小界面")
    root.geometry("680x480")

    frm = ttk.Frame(root, padding=10)
    frm.pack(fill="both", expand=True)

    # Inputs
    labels = [
        ("窗口长度 N", "n"),
        ("衰减 λ", "lambda"),
        ("平滑 α", "alpha"),
        ("Top K", "topk"),
        ("随机种子", "seed"),
    ]
    defaults = {
        "n": "10",
        "lambda": "0.05",
        "alpha": "0.1",
        "topk": "6",
        "seed": "42",
    }

    entries = {}

    grid = ttk.Frame(frm)
    grid.pack(anchor="w")

    for i, (lab, key) in enumerate(labels):
        ttk.Label(grid, text=lab, width=12).grid(row=0, column=i * 2, sticky="w", padx=4, pady=4)
        e = ttk.Entry(grid, width=10)
        e.insert(0, defaults[key])
        e.grid(row=0, column=i * 2 + 1, sticky="w", padx=4, pady=4)
        entries[key] = e

    special_var = BooleanVar(value=False)
    ttk.Checkbutton(grid, text="包含特别号", variable=special_var).grid(row=1, column=0, sticky="w", padx=4, pady=4)

    # Buttons
    buttons = ttk.Frame(frm)
    buttons.pack(fill="x", pady=6)

    tree = ttk.Treeview(frm, columns=("cand", "prob"), show="headings", height=12)
    tree.heading("cand", text="候选号码")
    tree.heading("prob", text="边际概率")
    tree.column("cand", width=120, anchor="center")
    tree.column("prob", width=120, anchor="e")
    tree.pack(fill="both", expand=True)

    status = ttk.Label(frm, text="准备就绪", anchor="w")
    status.pack(fill="x")

    api = PredictionAPI()

    def do_predict() -> None:
        try:
            n = int(entries["n"].get())
            lam = float(entries["lambda"].get())
            alp = float(entries["alpha"].get())
            topk = int(entries["topk"].get())
            seed = int(entries["seed"].get())
            inc = bool(special_var.get())
        except Exception:
            messagebox.showerror("输入错误", "请检查输入参数是否正确")
            return

        status.config(text="正在预测...")
        root.update_idletasks()
        data = api.predict(n, lam, alp, topk, seed, inc)
        for row in tree.get_children():
            tree.delete(row)
        for i, item in enumerate(data.get("ranked", []), start=1):
            tree.insert("", "end", values=(item["candidate"], f"{item['prob']:.6f}"))
        info = last_synced_info()
        offline = "离线" if info.get("offline") else "在线"
        t = info.get("last_synced") or "未同步"
        status.config(text=f"完成 ({offline})，最近同步: {t}")

    def do_export() -> None:
        items = [(tree.set(i, "cand"), tree.set(i, "prob")) for i in tree.get_children()]
        if not items:
            messagebox.showwarning("无数据", "请先进行预测")
            return
        from .api import PredictionAPI

        api2 = PredictionAPI()
        ranked = [
            {"candidate": int(c), "prob": float(p)}
            for c, p in items
        ]
        data = {"ranked": ranked}
        out = api2.export(data, fmt="csv")
        messagebox.showinfo("已导出", f"保存到: {out}")

    def do_open_folder() -> None:
        _open_folder(results_dir())

    ttk.Button(buttons, text="预测", command=do_predict).pack(side="left", padx=4)
    ttk.Button(buttons, text="导出", command=do_export).pack(side="left", padx=4)
    ttk.Button(buttons, text="打开结果目录", command=do_open_folder).pack(side="left", padx=4)

    # Update data button shown on right
    from .model import Config
    from .resources import update_data

    def do_update_data() -> None:
        ttk.Button(buttons, state="disabled")
        status.config(text="更新数据中...")
        root.update_idletasks()
        cfg = Config.load()
        ok, msg = update_data(cfg.update_url)
        status.config(text=msg)

    ttk.Button(buttons, text="更新数据", command=do_update_data).pack(side="right", padx=4)

    # Initial status
    info = last_synced_info()
    offline = "离线" if info.get("offline") else "在线"
    t = info.get("last_synced") or "未同步"
    status.config(text=f"准备就绪 ({offline})，最近同步: {t}")

    return root


def main() -> None:
    root = create_app()
    # In tests, avoid mainloop if environment variable set
    if os.getenv("PREDICTOR_TEST_MODE"):
        root.destroy()
        return
    root.mainloop()
