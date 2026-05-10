import tkinter as tk
from tkinter import ttk, messagebox
import os
from question_loader import pick_random_questions_file, load_questions

class BeautifulQuiz:
    def __init__(self, root):
        self.root = root
        self.root.title("Квиз по финансовой грамотности")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f4f8")
        self.root.resizable(False, False)

        self.questions_folder = "questions"
        self.questions_file = None
        self.questions = []
        self.total = 0
        self.current = 0
        self.score = 0
        self.waiting = False

        self.font_question = ("Segoe UI", 12)
        self.font_options = ("Segoe UI", 11)
        self.bg_color = "#f0f4f8"
        self.card_bg = "#ffffff"
        self.accent_color = "#2c7da0"
        self.success_color = "#2e7d32"
        self.error_color = "#c62828"

        self._create_widgets()

        self.load_new_random_theme()

    def _create_widgets(self):
        self.top_frame = tk.Frame(self.root, bg=self.bg_color, height=60)
        self.top_frame.pack(fill="x", pady=(10, 0))

        self.progress_label = tk.Label(self.top_frame, text="", font=("Segoe UI", 10), bg=self.bg_color)
        self.progress_label.pack(side="left", padx=20)

        self.score_label = tk.Label(self.top_frame, text="Счёт: 0", font=("Segoe UI", 10, "bold"),
                                    bg=self.bg_color, fg=self.accent_color)
        self.score_label.pack(side="right", padx=20)

        self.progress_bar = ttk.Progressbar(self.root, orient="horizontal", length=700, mode="determinate")
        self.progress_bar.pack(pady=5)

        self.card_frame = tk.Frame(self.root, bg=self.card_bg, relief="flat", bd=2)
        self.card_frame.pack(fill="both", expand=True, padx=30, pady=20)

        self.question_text = tk.Label(
            self.card_frame, text="", font=self.font_question,
            wraplength=720, justify="left", bg=self.card_bg, fg="#1e2a3a"
        )
        self.question_text.pack(pady=(30, 20), padx=20)

        self.options_container = tk.Frame(self.card_frame, bg=self.card_bg)
        self.options_container.pack(fill="both", expand=True, padx=20, pady=10)

        self.bottom_frame = tk.Frame(self.root, bg=self.bg_color)
        self.bottom_frame.pack(fill="x", pady=15)

        self.exit_button = tk.Button(
            self.bottom_frame, text="🚪 Выход", command=self.exit_quiz,
            font=("Segoe UI", 10), bg="#e0e0e0", fg="#333", padx=15, pady=5,
            activebackground="#d0d0d0", relief="flat", bd=0
        )
        self.exit_button.pack(side="left", padx=30)

        self.next_button = tk.Button(
            self.bottom_frame, text="✅ Ответить", command=self.answer_question,
            font=("Segoe UI", 11, "bold"), bg=self.accent_color, fg="white", padx=25, pady=6,
            activebackground="#1f6390", relief="flat", bd=0
        )
        self.next_button.pack(side="right", padx=30)

        self.explanation_label = tk.Label(
            self.root, text="", wraplength=750, justify="left",
            font=("Segoe UI", 10), bg=self.bg_color, fg=self.accent_color
        )
        self.explanation_label.pack(pady=(0, 15))

    def load_new_random_theme(self):
        """Загружает случайную тему и начинает квиз"""
        file_path = pick_random_questions_file(self.questions_folder)
        if not file_path:
            messagebox.showerror("Ошибка", "Нет доступных JSON-файлов в папке 'questions'.")
            self.root.destroy()
            return
        try:
            self.questions = load_questions(file_path)
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            self.root.destroy()
            return

        self.total = len(self.questions)
        self.current = 0
        self.score = 0
        self.waiting = False

        theme_name = os.path.basename(file_path).replace(".json", "")
        self.root.title(f"Квиз — тема: {theme_name}")

        self.load_question()

    def load_question(self):
        if self.current >= self.total:
            self.end_quiz()
            return

        for widget in self.options_container.winfo_children():
            widget.destroy()

        q = self.questions[self.current]
        self.question_text.config(text=f"{self.current + 1}. {q['text']}")
        self.progress_label.config(text=f"Вопрос {self.current + 1} из {self.total}")
        self.progress_bar["value"] = (self.current) / self.total * 100
        self.score_label.config(text=f"Счёт: {self.score}")

        self.selected_answer = tk.StringVar(value="")

        letters = ["A", "B", "C", "D"]
        options = q["options"]
        for letter in letters:
            if letter in options:
                rb = tk.Radiobutton(
                    self.options_container,
                    text=f"{letter}. {options[letter]}",
                    variable=self.selected_answer,
                    value=letter,
                    font=self.font_options,
                    bg=self.card_bg,
                    fg="#1e2a3a",
                    selectcolor=self.card_bg,
                    activebackground=self.card_bg,
                    anchor="w",
                    wraplength=650,
                    justify="left"
                )
                rb.pack(fill="x", pady=6, padx=10)

        self.selected_answer.set("")
        for child in self.options_container.winfo_children():
            if isinstance(child, tk.Radiobutton):
                child.deselect()

        self.next_button.config(text="✅ Ответить", state="normal", bg=self.accent_color)
        self.explanation_label.config(text="")
        self.waiting = False
        self.root.update_idletasks()

    def answer_question(self):
        if self.waiting:
            return

        selected = self.selected_answer.get()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите один из вариантов ответа.")
            return

        q = self.questions[self.current]
        correct = q["correct"]
        explanation = q["explanation"]

        if selected == correct:
            self.score += 1
            result_text = "✓ ВЕРНО!"
            result_color = self.success_color
        else:
            result_text = f"✗ НЕВЕРНО. Правильный ответ: {correct}."
            result_color = self.error_color

        self.explanation_label.config(text=f"{result_text}\n\n📖 Пояснение: {explanation}", fg=result_color)
        self.score_label.config(text=f"Счёт: {self.score}")

        self.next_button.config(state="disabled", bg="#a0c4d8")
        for child in self.options_container.winfo_children():
            child.config(state="disabled")

        self.waiting = True
        self.root.after(2000, self.next_question)

    def next_question(self):
        self.current += 1
        self.load_question()

    def end_quiz(self):
        percent = (self.score / self.total) * 100
        msg = (
            f"🎉 Квиз завершён! 🎉\n\n"
            f"Правильных ответов: {self.score} из {self.total}\n"
            f"Результат: {percent:.1f}%\n\n"
        )
        if percent == 100:
            msg += "🌟 Поздравляем! Вы отлично знаете материал! 🌟"
        elif percent >= 70:
            msg += "📚 Хороший результат! Повторите ошибочные темы и будет ещё лучше."
        else:
            msg += "📖 Рекомендуем перечитать соответствующий раздел."

        messagebox.showinfo("Итоговый результат", msg)
        if messagebox.askyesno("Сыграть ещё?", "Хотите пройти квиз заново (с новой случайной темой)?"):
            self.load_new_random_theme()
        else:
            self.root.destroy()

    def exit_quiz(self):
        if messagebox.askokcancel("Выход", "Вы действительно хотите завершить квиз?"):
            self.root.destroy()