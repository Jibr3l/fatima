import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
import os
import subprocess
import sys

SUBJECTS = {
    "Grade 1": ["Filipino", "English", "Mathematics", "Science", "Araling Panlipunan", "Christian Living", "MAPEH"],
    "Grade 2": ["Filipino", "English", "Mathematics", "Science", "Araling Panlipunan", "Christian Living", "MAPEH"],
    "Grade 3": ["Filipino", "English", "Mathematics", "Science", "Araling Panlipunan", "Christian Living", "MAPEH"],
    "Grade 4": ["Filipino", "English", "Mathematics", "Science", "Araling Panlipunan", "Christian Living", "MAPEH", "EPP/ICT"],
    "Grade 5": ["Filipino", "English", "Mathematics", "Science", "Araling Panlipunan", "Christian Living", "MAPEH", "EPP/ICT"],
    "Grade 6": ["Filipino", "English", "Mathematics", "Science", "Araling Panlipunan", "Christian Living", "MAPEH", "EPP/ICT"],
}

SUBJECT_COLORS = {
    "Filipino":           "#C8102E",
    "English":            "#1A73E8",
    "Mathematics":        "#34A853",
    "Science":            "#009688",
    "Araling Panlipunan": "#FF6D00",
    "Christian Living":   "#7B2D8B",
    "MAPEH":              "#F5A623",
    "EPP/ICT":            "#E91E63",
}

DEFAULT_LESSONS = {
    "Filipino":           ["Alpabeto", "Pagbabasa", "Pagsulat ng Pangungusap"],
    "English":            ["The Alphabet", "Reading Comprehension", "Grammar Basics"],
    "Mathematics":        ["Counting 1-100", "Addition", "Subtraction"],
    "Science":            ["Plants & Animals", "Weather", "The Human Body"],
    "Araling Panlipunan": ["Ang Aking Pamilya", "Ang Aming Barangay", "Pilipinas"],
    "Christian Living":   ["Prayer", "The Bible", "Christian Values"],
    "MAPEH":              ["Music Basics", "Drawing & Colors", "Physical Fitness"],
    "EPP/ICT":            ["Computer Parts", "Using a Mouse & Keyboard", "Basic Internet"],
}

FILE_ICONS = {
    "pdf":   "📄",
    "ppt":   "📊",
    "pptx":  "📊",
    "video": "🎬",
    "none":  "📝",
}

TYPE_COLORS = {
    "pdf":   "#C8102E",
    "ppt":   "#FF6D00",
    "pptx":  "#FF6D00",
    "video": "#1A73E8",
    "none":  "#888888",
}


def open_file(path):
    """Open a file with the default system application."""
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.call(["open", path])
        else:
            subprocess.call(["xdg-open", path])
    except Exception as e:
        messagebox.showerror("Error", f"Cannot open file:\n{e}")


class AddLessonDialog(tk.Toplevel):
    """Modal dialog to add a lesson with optional file attachment."""

    def __init__(self, parent, subject, grade, color):
        super().__init__(parent)
        self.title("Add New Lesson")
        self.geometry("460x400")
        self.resizable(False, False)
        self.configure(bg="white")
        self.grab_set()          # modal
        self.focus_force()

        self.result = None       # will be dict or None
        self.file_path = tk.StringVar(value="")
        self.file_type = tk.StringVar(value="none")

        # ── Header ──
        hdr = tk.Frame(self, bg=color, pady=14)
        hdr.pack(fill="x")
        tk.Label(hdr, text=f"Add Lesson  —  {subject} ({grade})",
                 bg=color, fg="white", font=("Arial", 12, "bold")).pack()

        # ── Form ──
        form = tk.Frame(self, bg="white", padx=24, pady=18)
        form.pack(fill="both", expand=True)

        # Lesson name
        tk.Label(form, text="Lesson Title *", bg="white", fg="#333",
                 font=("Arial", 10, "bold"), anchor="w").pack(fill="x")
        self.name_entry = tk.Entry(form, font=("Arial", 11), relief="solid", bd=1)
        self.name_entry.pack(fill="x", pady=(4, 14), ipady=6)
        self.name_entry.focus()

        # File type selector
        tk.Label(form, text="Attach File (optional)", bg="white", fg="#333",
                 font=("Arial", 10, "bold"), anchor="w").pack(fill="x")

        type_row = tk.Frame(form, bg="white")
        type_row.pack(fill="x", pady=(6, 10))

        self.type_btns = {}
        types = [("📄  PDF", "pdf", "#C8102E"),
                 ("📊  PPT", "ppt", "#FF6D00"),
                 ("🎬  Video", "video", "#1A73E8"),
                 ("📝  None", "none", "#888888")]

        for label, val, clr in types:
            btn = tk.Button(
                type_row, text=label, relief="flat",
                font=("Arial", 9, "bold"), cursor="hand2",
                padx=10, pady=6,
                command=lambda v=val, c=clr: self._select_type(v, c)
            )
            btn.pack(side="left", padx=4)
            self.type_btns[val] = (btn, clr)

        # File path display
        self.file_label = tk.Label(form, text="No file selected",
                                   bg="#F4F6FB", fg="#888",
                                   font=("Arial", 9), anchor="w",
                                   relief="flat", padx=8, pady=6)
        self.file_label.pack(fill="x", pady=(0, 4))

        self.browse_btn = tk.Button(
            form, text="📂  Browse File", bg="#F4F6FB", fg="#333",
            relief="flat", font=("Arial", 9, "bold"), cursor="hand2",
            padx=10, pady=5, state="disabled",
            command=self._browse_file
        )
        self.browse_btn.pack(anchor="w", pady=(0, 14))

        # Bottom buttons
        btn_row = tk.Frame(form, bg="white")
        btn_row.pack(fill="x")

        tk.Button(btn_row, text="Cancel", bg="#eee", fg="#333",
                  relief="flat", font=("Arial", 10, "bold"), cursor="hand2",
                  padx=16, pady=7,
                  command=self.destroy).pack(side="right", padx=(8, 0))

        tk.Button(btn_row, text="✔  Add Lesson", bg=color, fg="white",
                  relief="flat", font=("Arial", 10, "bold"), cursor="hand2",
                  padx=16, pady=7,
                  command=self._submit).pack(side="right")

        # Default to "none"
        self._select_type("none", "#888888")

    def _select_type(self, val, color):
        self.file_type.set(val)
        # Reset all buttons
        for v, (btn, clr) in self.type_btns.items():
            btn.config(bg="#eee", fg="#333")
        # Highlight selected
        self.type_btns[val][0].config(bg=color, fg="white")

        # Enable/disable browse
        if val == "none":
            self.browse_btn.config(state="disabled")
            self.file_path.set("")
            self.file_label.config(text="No file selected", fg="#888")
        else:
            self.browse_btn.config(state="normal")

    def _browse_file(self):
        ftype = self.file_type.get()
        if ftype == "pdf":
            filetypes = [("PDF Files", "*.pdf"), ("All Files", "*.*")]
        elif ftype in ("ppt", "pptx"):
            filetypes = [("PowerPoint Files", "*.ppt *.pptx"), ("All Files", "*.*")]
        elif ftype == "video":
            filetypes = [("Video Files", "*.mp4 *.avi *.mov *.mkv *.wmv"), ("All Files", "*.*")]
        else:
            filetypes = [("All Files", "*.*")]

        path = filedialog.askopenfilename(title="Select File", filetypes=filetypes)
        if path:
            self.file_path.set(path)
            fname = os.path.basename(path)
            # Truncate long names
            display = fname if len(fname) <= 45 else fname[:42] + "..."
            self.file_label.config(text=f"  {display}", fg="#333")

            # Auto-detect type from extension
            ext = fname.rsplit(".", 1)[-1].lower()
            if ext == "pdf":
                self._select_type("pdf", "#C8102E")
            elif ext in ("ppt", "pptx"):
                self._select_type("ppt", "#FF6D00")
            elif ext in ("mp4", "avi", "mov", "mkv", "wmv"):
                self._select_type("video", "#1A73E8")

    def _submit(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Missing Title", "Please enter a lesson title.", parent=self)
            return
        self.result = {
            "name": name,
            "type": self.file_type.get(),
            "path": self.file_path.get(),
        }
        self.destroy()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Our Lady of Fatima E-Learning")
        self.geometry("900x580")
        self.resizable(False, False)
        self.configure(bg="#F4F6FB")

        # lessons[grade][subject] = [{"name": str, "type": str, "path": str}, ...]
        self.lessons = {}
        for grade, subjects in SUBJECTS.items():
            self.lessons[grade] = {}
            for subj in subjects:
                self.lessons[grade][subj] = [
                    {"name": n, "type": "none", "path": ""}
                    for n in DEFAULT_LESSONS.get(subj, [])
                ]

        self.current_grade = None
        self.current_subject = None
        self.current_color = "#C8102E"

        self._build()

    # ── BUILD ─────────────────────────────────
    def _build(self):
        # Header
        header = tk.Frame(self, bg="#C8102E")
        header.pack(fill="x")
        tk.Label(header, text="OUR LADY OF ", bg="#C8102E", fg="white",
                 font=("Arial", 14, "bold")).pack(side="left", padx=(20, 0), pady=12)
        tk.Label(header, text="FATIMA E-LEARNING", bg="#C8102E", fg="#F5A623",
                 font=("Arial", 14, "bold")).pack(side="left")
        tk.Label(header, text="Elementary School", bg="#C8102E", fg="white",
                 font=("Arial", 9)).pack(side="right", padx=20)

        # Body
        body = tk.Frame(self, bg="#F4F6FB")
        body.pack(fill="both", expand=True, padx=20, pady=16)

        # Sidebar
        left = tk.Frame(body, bg="#C8102E", width=150)
        left.pack(side="left", fill="y", padx=(0, 16))
        left.pack_propagate(False)
        tk.Label(left, text="GRADES", bg="#C8102E", fg="white",
                 font=("Arial", 10, "bold")).pack(pady=(14, 6))

        self.grade_btns = {}
        for grade in SUBJECTS:
            btn = tk.Button(
                left, text=grade, bg="#C8102E", fg="white",
                relief="flat", font=("Arial", 11, "bold"), cursor="hand2",
                activebackground="white", activeforeground="#C8102E",
                command=lambda g=grade: self.show_subjects(g)
            )
            btn.pack(fill="x", padx=10, pady=3, ipady=6)
            self.grade_btns[grade] = btn

        # Right container
        self.right = tk.Frame(body, bg="#F4F6FB")
        self.right.pack(side="left", fill="both", expand=True)

        # Page 1 — subjects
        self.page_subjects = tk.Frame(self.right, bg="#F4F6FB")
        self.grade_label = tk.Label(self.page_subjects, text="← Select a Grade Level",
                                    bg="#F4F6FB", fg="#C8102E",
                                    font=("Arial", 13, "bold"), anchor="w")
        self.grade_label.pack(fill="x", pady=(0, 10))
        self.subject_frame = tk.Frame(self.page_subjects, bg="#F4F6FB")
        self.subject_frame.pack(fill="both", expand=True)

        # Page 2 — lessons
        self.page_lessons = tk.Frame(self.right, bg="#F4F6FB")
        self._build_lesson_page()

        self.show_page(self.page_subjects)

    # ── LESSON PAGE ───────────────────────────
    def _build_lesson_page(self):
        p = self.page_lessons

        # Top bar
        topbar = tk.Frame(p, bg="#F4F6FB")
        topbar.pack(fill="x", pady=(0, 8))

        self.back_btn = tk.Button(
            topbar, text="◀  Back", bg="#C8102E", fg="white",
            relief="flat", font=("Arial", 10, "bold"), cursor="hand2",
            padx=10, pady=4,
            command=lambda: self.show_page(self.page_subjects)
        )
        self.back_btn.pack(side="left")

        self.lesson_title = tk.Label(topbar, text="", bg="#F4F6FB", fg="#1a1a2e",
                                     font=("Arial", 13, "bold"), padx=12, anchor="w")
        self.lesson_title.pack(side="left", fill="x", expand=True)

        # Action buttons
        btn_frame = tk.Frame(p, bg="#F4F6FB")
        btn_frame.pack(fill="x", pady=(0, 10))

        tk.Button(
            btn_frame, text="＋  Add Lesson", bg="#34A853", fg="white",
            relief="flat", font=("Arial", 10, "bold"), cursor="hand2",
            padx=12, pady=6, command=self.add_lesson
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            btn_frame, text="🗑  Delete Selected", bg="#C8102E", fg="white",
            relief="flat", font=("Arial", 10, "bold"), cursor="hand2",
            padx=12, pady=6, command=self.delete_lesson
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            btn_frame, text="▶  Open File", bg="#1A73E8", fg="white",
            relief="flat", font=("Arial", 10, "bold"), cursor="hand2",
            padx=12, pady=6, command=self.open_selected_file
        ).pack(side="left")

        # Lesson list header
        list_hdr = tk.Frame(p, bg="#e8ecf4")
        list_hdr.pack(fill="x")
        for text, w in [("#", 4), ("Type", 8), ("Lesson Title", 36), ("File", 30)]:
            tk.Label(list_hdr, text=text, bg="#e8ecf4", fg="#555",
                     font=("Arial", 9, "bold"), width=w, anchor="w",
                     padx=6, pady=4).pack(side="left")

        # Listbox
        list_frame = tk.Frame(p, bg="#F4F6FB")
        list_frame.pack(fill="both", expand=True, pady=(2, 0))

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.lesson_listbox = tk.Listbox(
            list_frame, yscrollcommand=scrollbar.set,
            font=("Courier", 11), selectbackground="#C8102E",
            selectforeground="white", bg="white",
            relief="flat", bd=0, highlightthickness=1,
            highlightcolor="#ddd", activestyle="none",
            cursor="hand2"
        )
        self.lesson_listbox.pack(fill="both", expand=True)
        scrollbar.config(command=self.lesson_listbox.yview)
        self.lesson_listbox.bind("<Double-Button-1>", lambda e: self.open_selected_file())

    # ── NAVIGATION ────────────────────────────
    def show_page(self, page):
        for p in [self.page_subjects, self.page_lessons]:
            p.pack_forget()
        page.pack(fill="both", expand=True)

    def show_subjects(self, grade):
        self.current_grade = grade
        self.show_page(self.page_subjects)
        for g, btn in self.grade_btns.items():
            btn.config(bg="#C8102E", fg="white")
        self.grade_btns[grade].config(bg="white", fg="#C8102E")
        self.grade_label.config(text=f"{grade}  —  Choose a Subject")

        for w in self.subject_frame.winfo_children():
            w.destroy()

        COLS = 3
        for i, subj in enumerate(SUBJECTS[grade]):
            color = SUBJECT_COLORS.get(subj, "#555")
            row, col = divmod(i, COLS)
            tk.Button(
                self.subject_frame, text=subj,
                bg=color, fg="white",
                font=("Arial", 11, "bold"), relief="flat",
                cursor="hand2", width=18, pady=14,
                command=lambda s=subj: self.open_subject(s)
            ).grid(row=row, column=col, padx=8, pady=8)

    def open_subject(self, subject):
        self.current_subject = subject
        self.current_color = SUBJECT_COLORS.get(subject, "#C8102E")
        self.lesson_title.config(
            text=f"  {subject}  —  {self.current_grade}",
            fg=self.current_color
        )
        self.back_btn.config(bg=self.current_color)
        self._refresh_listbox()
        self.show_page(self.page_lessons)

    # ── LESSON ACTIONS ────────────────────────
    def _refresh_listbox(self):
        self.lesson_listbox.delete(0, tk.END)
        lessons = self.lessons[self.current_grade][self.current_subject]
        if not lessons:
            self.lesson_listbox.insert(tk.END, "  No lessons yet. Click '+ Add Lesson'.")
            return
        for i, lesson in enumerate(lessons, 1):
            icon = FILE_ICONS.get(lesson["type"], "📝")
            fname = os.path.basename(lesson["path"]) if lesson["path"] else "—"
            if len(fname) > 28:
                fname = fname[:25] + "..."
            row = f"  {i:<3}  {icon} {lesson['type'].upper():<6}  {lesson['name']:<30}  {fname}"
            self.lesson_listbox.insert(tk.END, row)

    def add_lesson(self):
        dialog = AddLessonDialog(
            self, self.current_subject,
            self.current_grade, self.current_color
        )
        self.wait_window(dialog)
        if dialog.result:
            self.lessons[self.current_grade][self.current_subject].append(dialog.result)
            self._refresh_listbox()

    def delete_lesson(self):
        sel = self.lesson_listbox.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a lesson to delete.")
            return
        idx = sel[0]
        lessons = self.lessons[self.current_grade][self.current_subject]
        if not lessons:
            return
        confirm = messagebox.askyesno(
            "Delete Lesson",
            f"Delete '{lessons[idx]['name']}'?"
        )
        if confirm:
            lessons.pop(idx)
            self._refresh_listbox()

    def open_selected_file(self):
        sel = self.lesson_listbox.curselection()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a lesson first.")
            return
        idx = sel[0]
        lessons = self.lessons[self.current_grade][self.current_subject]
        if not lessons:
            return
        lesson = lessons[idx]
        if not lesson["path"]:
            messagebox.showinfo("No File", f"'{lesson['name']}' has no file attached.")
            return
        if not os.path.exists(lesson["path"]):
            messagebox.showerror("File Not Found", f"File not found:\n{lesson['path']}")
            return
        open_file(lesson["path"])


if __name__ == "__main__":
    App().mainloop()