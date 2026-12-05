"""StudyNotes 桌面入口。"""

import math
import sys
import tkinter as tk
from tkinter import messagebox, ttk

from note_manager import add_note, delete_note, load_notes


GREEN = "#285c40"
SIDEBAR = "#f4f5f1"
INK = "#253129"
FONT = "Microsoft YaHei UI"


def pill_image(root, size, color, outline=None):
    """Draw a stretchable capsule, optionally with a one-pixel outline."""
    image = tk.PhotoImage(master=root, width=size, height=size)
    radius = size / 2
    for y in range(size):
        inset = round(radius - math.sqrt(radius**2 - (y + 0.5 - radius)**2))
        image.put(outline or color, to=(inset, y, size - inset, y + 1))
        if outline and 0 < y < size - 1:
            inner = round(radius - math.sqrt((radius - 1)**2 - (y + 0.5 - radius)**2))
            image.put(color, to=(inner, y, size - inner, y + 1))
    return image


class StudyNotesApp:
    def __init__(self, root):
        self.root = root
        root.title("StudyNotes")
        scale = root.winfo_fpixels("1i") / 96 if sys.platform == "win32" else 1
        root.geometry(f"{round(980 * scale)}x{round(640 * scale)}")
        root.minsize(round(700 * scale), round(440 * scale))
        root.configure(bg="white")
        root.option_add("*Font", (FONT, 11))
        self.button_images = []
        style = ttk.Style(root)
        size = max(16, round(30 * scale / 2) * 2)
        for name, normal, hover, pressed, focus, ink in (
            ("Primary", GREEN, "#33744e", "#19442d", "#175e65", "white"),
            ("Secondary", "#e8ede8", "#d7e3d9", "#bed2c3", "#c4dddf", INK),
        ):
            images = [pill_image(root, size, color) for color in (normal, hover, pressed, focus)]
            self.button_images.extend(images)
            element = name + ".pill"
            style.element_create(element, "image", images[0], ("pressed", images[2]),
                                 ("active", images[1]), ("focus", images[3]),
                                 border=size // 2 - 1, padding=0, sticky="nsew")
            button_style = name + ".TButton"
            style.layout(button_style, [(element, {"sticky": "nsew", "children": [
                ("Button.padding", {"sticky": "nsew", "children": [
                    ("Button.label", {"sticky": ""})]})]})])
            style.configure(button_style, background="white", foreground=ink, font=(FONT, 11),
                            padding=(round(14 * scale), round(4 * scale)), anchor="center")
        self.notes = []
        self.current = None
        self.drafting = False
        self.query = tk.StringVar()
        self.title = tk.StringVar()

        brand = tk.Label(root, text="StudyNotes", font=(FONT, 16, "bold"),
                         bg="white", fg=GREEN, anchor="w", padx=22, pady=10)
        brand.pack(fill="x")
        ttk.Separator(root).pack(fill="x")
        sidebar = tk.Frame(root, bg=SIDEBAR, width=round(290 * scale))
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        header = tk.Frame(sidebar, bg=SIDEBAR)
        header.pack(fill="x", padx=16, pady=18)
        tk.Label(header, text="我的笔记", font=(FONT, 16, "bold"),
                 bg=SIDEBAR, fg=INK).pack(side="left")
        style.configure("Sidebar.Primary.TButton", background=SIDEBAR)
        self.button(header, "＋ 新建", self.new_note, "Sidebar.Primary.TButton").pack(side="right")
        tk.Label(sidebar, text="搜索笔记", bg=SIDEBAR, fg=INK).pack(anchor="w", padx=16)
        self.search_images = [pill_image(root, size, "white", border)
                              for border in ("#a9b7ac", GREEN)]
        style.element_create("Search.pill", "image", self.search_images[0],
                             ("focus", self.search_images[1]), border=size // 2 - 1,
                             padding=(size // 2, round(4 * scale)), sticky="nsew")
        style.layout("Search.TEntry", [("Search.pill", {"sticky": "nsew", "children": [
            ("Entry.textarea", {"sticky": "nsew"})]})])
        style.configure("Search.TEntry", background=SIDEBAR, fieldbackground="white",
                        foreground=INK)
        ttk.Entry(sidebar, textvariable=self.query, style="Search.TEntry").pack(
            fill="x", padx=16, pady=(4, 12))
        self.tree = ttk.Treeview(sidebar, show="tree", selectmode="browse")
        self.tree.column("#0", width=180)
        style.configure("Notes.Treeview", rowheight=round(36 * scale), font=(FONT, 11),
                        background=SIDEBAR, fieldbackground=SIDEBAR)
        style.map("Notes.Treeview", background=[("selected", "#dcebdd")],
                  foreground=[("selected", GREEN)])
        self.tree.configure(style="Notes.Treeview")
        scroll = ttk.Scrollbar(sidebar, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=(8, 0))
        self.tree.bind("<<TreeviewSelect>>", self.select_note)

        self.page = tk.Frame(root, bg="white", padx=26, pady=22)
        self.page.pack(fill="both", expand=True)
        self.query.trace_add("write", lambda *_: self.filter_notes())
        root.bind("<Control-s>", self.save)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.reload()

    def button(self, parent, label, command, style="Primary.TButton"):
        return ttk.Button(parent, text=label, command=command, style=style,
                          cursor="hand2", width=0)

    def reload(self, selected=None):
        try:
            self.notes = load_notes()
        except (OSError, ValueError) as error:
            messagebox.showerror("读取失败", str(error), parent=self.root)
            self.root.destroy()
            return
        self.current = selected
        self.filter_notes()

    def filter_notes(self):
        keyword = self.query.get().lower()
        self.tree.delete(*self.tree.get_children())
        for note in reversed(self.notes):
            if keyword in note["title"].lower() or keyword in note["content"].lower():
                self.tree.insert("", "end", iid=str(note["id"]), text=note["title"])
        if self.drafting:
            return
        rows = self.tree.get_children()
        row = str(self.current)
        if row not in rows:
            row = rows[0] if rows else None
        if row:
            self.tree.selection_set(row)
            self.tree.see(row)
        self.show_note(int(row) if row else None)

    def clear_page(self):
        for widget in self.page.winfo_children():
            widget.destroy()

    def body_field(self):
        frame = tk.Frame(self.page, bg="white")
        frame.pack(fill="both", expand=True)
        field = tk.Text(frame, wrap="word", bg="white", fg=INK, relief="flat",
                        font=(FONT, 12), spacing3=4, undo=self.drafting)
        scroll = ttk.Scrollbar(frame, command=field.yview)
        field.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        field.pack(fill="both", expand=True)
        return field

    def show_note(self, note_id):
        self.clear_page()
        self.current = note_id
        self.drafting = False
        if note_id is None:
            hint = "没有匹配的笔记" if self.query.get() else "点击「新建」写下第一条笔记"
            tk.Label(self.page, text=hint, bg="white", fg=INK).pack(expand=True)
            return
        note = next(n for n in self.notes if n["id"] == note_id)
        header = tk.Frame(self.page, bg="white")
        header.pack(fill="x", pady=(0, 20))
        self.button(header, "删除", self.remove, "Secondary.TButton").pack(side="right")
        tk.Label(header, text=note["title"], font=(FONT, 19, "bold"), anchor="w",
                 bg="white", fg=INK).pack(fill="x")
        body = self.body_field()
        body.insert("1.0", note["content"])
        body.configure(state="disabled")

    def discard_ok(self):
        if self.drafting and (self.title.get() or self.body.get("1.0", "end-1c")):
            return messagebox.askyesno("放弃草稿", "放弃这条尚未保存的笔记？", parent=self.root)
        return True

    def select_note(self, event):
        rows = self.tree.selection()
        if rows and (self.drafting or int(rows[0]) != self.current):
            if self.discard_ok():
                self.show_note(int(rows[0]))
            else:
                self.tree.selection_remove(*rows)

    def new_note(self):
        if self.drafting:
            return
        self.drafting = True
        self.tree.selection_remove(*self.tree.selection())
        self.clear_page()
        self.title.set("")
        tk.Label(self.page, text="笔记标题", bg="white", fg=INK).pack(anchor="w")
        entry = ttk.Entry(self.page, textvariable=self.title, font=(FONT, 16))
        entry.pack(fill="x", pady=(5, 14))
        entry.focus_set()
        tk.Label(self.page, text="正文", bg="white", fg=INK).pack(anchor="w", pady=(0, 8))
        footer = tk.Frame(self.page, bg="white")
        footer.pack(side="bottom", fill="x", pady=(12, 0))
        self.button(footer, "保存笔记", self.save).pack(side="right")
        self.button(footer, "取消", self.cancel, "Secondary.TButton").pack(side="right", padx=8)
        self.body = self.body_field()

    def cancel(self):
        if self.discard_ok():
            self.drafting = False
            self.filter_notes()

    def save(self, event=None):
        if self.drafting:
            title = self.title.get().strip()
            if not title:
                messagebox.showinfo("笔记标题", "请先填写标题。", parent=self.root)
                return "break"
            try:
                note = add_note(title, self.body.get("1.0", "end-1c"))
            except (OSError, ValueError) as error:
                messagebox.showerror("保存失败", str(error), parent=self.root)
                return "break"
            self.query.set("")
            self.drafting = False
            self.reload(note["id"])
        return "break"

    def remove(self):
        if messagebox.askyesno("删除笔记", "确定删除当前笔记？", parent=self.root):
            try:
                delete_note(self.current)
            except (OSError, ValueError) as error:
                messagebox.showerror("删除失败", str(error), parent=self.root)
                return
            self.reload()

    def close(self):
        if self.discard_ok():
            self.root.destroy()


if __name__ == "__main__":
    if sys.platform == "win32":
        import ctypes

        # Tk must see the system DPI before it creates its first window.
        ctypes.windll.user32.SetProcessDPIAware()
    window = tk.Tk()
    StudyNotesApp(window)
    window.mainloop()
