"""picky - pick a random name or option from a list."""
import json
import os
import random
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

NAME = "picky"


def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def parse_items(text):
    """One option per line, blanks dropped, surrounding space trimmed."""
    return [ln.strip() for ln in text.splitlines() if ln.strip()]


class PickyApp:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(config_dir(), "lists.json")
        self.data = self.load()
        self.remaining = []
        root.title("picky")
        root.minsize(560, 400)
        self.no_repeat = tk.BooleanVar(value=self.data.get("no_repeat", True))
        self.result = tk.StringVar(value="?")
        self.status = tk.StringVar(value="Add some options, then press Pick.")
        self.current = tk.StringVar(value=self.data.get("current", ""))
        self.build()
        self.bind_keys()
        self.refresh_lists()
        self.load_current()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            if isinstance(d, dict) and isinstance(d.get("lists", {}), dict):
                return d
        except (OSError, ValueError):
            pass
        return {"lists": {}, "no_repeat": True, "current": "", "scratch": ""}

    def save(self):
        self.data["no_repeat"] = self.no_repeat.get()
        self.data["current"] = self.current.get()
        self.data["scratch"] = self.text.get("1.0", "end-1c")
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2)
        except OSError:
            pass

    def build(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill="both", expand=True)
        left = ttk.Frame(main)
        left.pack(side="left", fill="y", padx=(0, 10))
        ttk.Label(left, text="Saved lists").pack(anchor="w")
        self.listbox = tk.Listbox(left, width=20, exportselection=False)
        self.listbox.pack(fill="y", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)
        ttk.Button(left, text="Save list as...", command=self.save_list).pack(fill="x", pady=(6, 0))
        ttk.Button(left, text="Delete list", command=self.delete_list).pack(fill="x", pady=2)
        right = ttk.Frame(main)
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="Options (one per line)").pack(anchor="w")
        self.text = tk.Text(right, height=10, undo=True)
        self.text.pack(fill="both", expand=True)
        self.text.insert("1.0", self.data.get("scratch", ""))
        self.text.bind("<<Modified>>", self.on_edit)
        ttk.Label(right, textvariable=self.result, font=("TkDefaultFont", 22, "bold"),
                  anchor="center", wraplength=380).pack(fill="x", pady=10)
        row = ttk.Frame(right)
        row.pack(fill="x")
        ttk.Button(row, text="Pick", command=self.pick).pack(side="left")
        ttk.Button(row, text="Reset pool", command=self.reset_pool).pack(side="left", padx=6)
        ttk.Button(row, text="Shuffle lines", command=self.shuffle).pack(side="left")
        ttk.Checkbutton(row, text="No repeats", variable=self.no_repeat,
                        command=self.reset_pool).pack(side="right")
        ttk.Label(right, textvariable=self.status, foreground="#555").pack(anchor="w", pady=(6, 0))

    def bind_keys(self):
        r = self.root
        r.bind("<Control-Return>", lambda e: self.pick())
        r.bind("<Control-r>", lambda e: self.reset_pool())
        r.bind("<Control-s>", lambda e: self.save_list())
        r.bind("<Control-d>", lambda e: self.delete_list())
        r.bind("<Control-m>", lambda e: self.shuffle())
        r.bind("<Control-q>", lambda e: self.close())

    def items(self):
        return parse_items(self.text.get("1.0", "end-1c"))

    def on_edit(self, _e=None):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self.reset_pool(quiet=True)

    def reset_pool(self, quiet=False):
        self.remaining = self.items()
        if not quiet:
            self.status.set("Pool reset: %d options." % len(self.remaining))

    def pick(self):
        items = self.items()
        if not items:
            self.status.set("The list is empty. Type at least one option.")
            return
        if self.no_repeat.get():
            self.remaining = [x for x in self.remaining if x in items]
            if not self.remaining:
                if getattr(self, "_started", False):
                    self.status.set("Everyone has been picked. Pool refilled.")
                self.remaining = list(items)
            choice = random.choice(self.remaining)
            self.remaining.remove(choice)
            left = len(self.remaining)
            self._started = True
            self.status.set("%d left in this round." % left)
        else:
            choice = random.choice(items)
            self.status.set("Picked from %d options." % len(items))
        self.result.set(choice)

    def shuffle(self):
        items = self.items()
        random.shuffle(items)
        self.text.delete("1.0", "end")
        self.text.insert("1.0", "\n".join(items))

    def refresh_lists(self):
        self.listbox.delete(0, "end")
        for name in sorted(self.data["lists"], key=str.lower):
            self.listbox.insert("end", name)

    def on_select(self, _e=None):
        sel = self.listbox.curselection()
        if not sel:
            return
        name = self.listbox.get(sel[0])
        self.current.set(name)
        self.load_current()

    def load_current(self):
        name = self.current.get()
        if name in self.data["lists"]:
            self.text.delete("1.0", "end")
            self.text.insert("1.0", "\n".join(self.data["lists"][name]))
            self.status.set("Loaded '%s'." % name)
        self.reset_pool(quiet=True)

    def save_list(self):
        items = self.items()
        if not items:
            messagebox.showinfo("picky", "Nothing to save: the list is empty.")
            return
        name = simpledialog.askstring("Save list", "List name:", initialvalue=self.current.get(),
                                      parent=self.root)
        if not name or not name.strip():
            return
        name = name.strip()[:40]
        self.data["lists"][name] = items
        self.current.set(name)
        self.refresh_lists()
        self.status.set("Saved '%s' (%d options)." % (name, len(items)))
        self.save()

    def delete_list(self):
        sel = self.listbox.curselection()
        if not sel:
            self.status.set("Select a saved list first.")
            return
        name = self.listbox.get(sel[0])
        if messagebox.askyesno("Delete", "Delete list '%s'?" % name):
            self.data["lists"].pop(name, None)
            self.refresh_lists()
            self.status.set("Deleted '%s'." % name)
            self.save()

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    PickyApp(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
