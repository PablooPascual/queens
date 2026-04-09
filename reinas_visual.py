import threading
import tkinter as tk
from tkinter import ttk, messagebox


def solve_n_queens(n: int):
    """Return all valid N-Queens solutions as a list of column-index lists."""
    solutions = []
    cols = set()
    diag1 = set()  # row - col
    diag2 = set()  # row + col
    current = [-1] * n

    def backtrack(row: int):
        if row == n:
            solutions.append(current.copy())
            return

        for col in range(n):
            d1 = row - col
            d2 = row + col
            if col in cols or d1 in diag1 or d2 in diag2:
                continue

            cols.add(col)
            diag1.add(d1)
            diag2.add(d2)
            current[row] = col

            backtrack(row + 1)

            cols.remove(col)
            diag1.remove(d1)
            diag2.remove(d2)
            current[row] = -1

    backtrack(0)
    return solutions


class NQueensApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Visualizador N-Reinas")
        self.root.geometry("980x700")
        self.root.minsize(760, 520)

        self.n = 8
        self.solutions = []
        self.current_index = 0
        self.is_playing = False
        self.play_job = None
        self.is_solving = False

        self.colors = {
            "bg": "#0E1A2B",
            "panel": "#15243A",
            "light": "#E8EDF4",
            "dark": "#7D8EA3",
            "queen": "#FF6B6B",
            "accent": "#2EC4B6",
            "text": "#F5F7FA",
            "muted": "#9CB2C9",
        }

        self._build_ui()
        self._draw_background()
        self._draw_empty_board()

    def _build_ui(self):
        self.root.configure(bg=self.colors["bg"])

        self.main = tk.Frame(self.root, bg=self.colors["bg"])
        self.main.pack(fill="both", expand=True, padx=16, pady=16)

        self.left = tk.Frame(self.main, bg=self.colors["panel"], highlightthickness=1, highlightbackground="#1D3455")
        self.left.pack(side="left", fill="y", padx=(0, 14))

        self.right = tk.Frame(self.main, bg=self.colors["bg"])
        self.right.pack(side="left", fill="both", expand=True)

        title = tk.Label(
            self.left,
            text="N-REINAS",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["panel"],
            fg=self.colors["text"],
        )
        title.pack(anchor="w", padx=16, pady=(16, 4))

        subtitle = tk.Label(
            self.left,
            text="Visualizacion dinamica\ncon backtracking",
            justify="left",
            font=("Segoe UI", 10),
            bg=self.colors["panel"],
            fg=self.colors["muted"],
        )
        subtitle.pack(anchor="w", padx=16, pady=(0, 16))

        form = tk.Frame(self.left, bg=self.colors["panel"])
        form.pack(fill="x", padx=16)

        tk.Label(form, text="Tamano (4-12)", font=("Segoe UI", 10, "bold"), bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w")

        self.n_var = tk.StringVar(value="8")
        self.n_entry = ttk.Entry(form, textvariable=self.n_var, width=10)
        self.n_entry.pack(anchor="w", pady=(6, 10))

        self.solve_btn = tk.Button(
            form,
            text="Resolver",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors["accent"],
            fg="#082423",
            activebackground="#44D8CA",
            activeforeground="#082423",
            relief="flat",
            padx=14,
            pady=8,
            command=self.start_solving,
            cursor="hand2",
        )
        self.solve_btn.pack(anchor="w", pady=(0, 10))

        nav = tk.Frame(self.left, bg=self.colors["panel"])
        nav.pack(fill="x", padx=16, pady=(8, 0))

        self.prev_btn = self._make_secondary_button(nav, "Anterior", self.prev_solution)
        self.prev_btn.grid(row=0, column=0, padx=(0, 6), pady=(0, 6), sticky="ew")

        self.next_btn = self._make_secondary_button(nav, "Siguiente", self.next_solution)
        self.next_btn.grid(row=0, column=1, padx=(6, 0), pady=(0, 6), sticky="ew")

        self.play_btn = self._make_secondary_button(nav, "Play", self.toggle_play)
        self.play_btn.grid(row=1, column=0, padx=(0, 6), sticky="ew")

        self.pause_btn = self._make_secondary_button(nav, "Pause", self.pause_play)
        self.pause_btn.grid(row=1, column=1, padx=(6, 0), sticky="ew")

        nav.grid_columnconfigure(0, weight=1)
        nav.grid_columnconfigure(1, weight=1)

        speed_box = tk.Frame(self.left, bg=self.colors["panel"])
        speed_box.pack(fill="x", padx=16, pady=(16, 8))

        tk.Label(speed_box, text="Velocidad", font=("Segoe UI", 10, "bold"), bg=self.colors["panel"], fg=self.colors["text"]).pack(anchor="w")
        self.speed = tk.IntVar(value=700)
        self.speed_scale = ttk.Scale(speed_box, from_=150, to=1400, orient="horizontal", variable=self.speed)
        self.speed_scale.pack(fill="x", pady=(8, 0))

        self.status = tk.Label(
            self.left,
            text="Introduce N y pulsa Resolver",
            justify="left",
            wraplength=260,
            font=("Consolas", 10),
            bg=self.colors["panel"],
            fg=self.colors["muted"],
        )
        self.status.pack(fill="x", padx=16, pady=(16, 18))

        self.canvas = tk.Canvas(self.right, bg=self.colors["bg"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_canvas_resize)

    def _make_secondary_button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 9, "bold"),
            bg="#1C314D",
            fg=self.colors["text"],
            activebackground="#27486F",
            activeforeground=self.colors["text"],
            relief="flat",
            padx=10,
            pady=8,
            command=command,
            cursor="hand2",
        )

    def _draw_background(self):
        self.canvas.delete("bg")
        w = max(self.canvas.winfo_width(), 1)
        h = max(self.canvas.winfo_height(), 1)

        # Soft layered shapes to avoid a flat background.
        self.canvas.create_oval(-150, -80, w * 0.8, h * 0.5, fill="#102741", outline="", tags="bg")
        self.canvas.create_oval(w * 0.2, h * 0.4, w + 120, h + 120, fill="#0C2138", outline="", tags="bg")

    def _draw_empty_board(self):
        self._draw_board(None)

    def _on_canvas_resize(self, _event):
        self._draw_background()
        if self.solutions:
            self._draw_board(self.solutions[self.current_index])
        else:
            self._draw_empty_board()

    def _board_geometry(self):
        w = max(self.canvas.winfo_width(), 100)
        h = max(self.canvas.winfo_height(), 100)
        side = int(min(w, h) * 0.86)
        x0 = (w - side) // 2
        y0 = (h - side) // 2
        cell = side / self.n
        return x0, y0, side, cell

    def _draw_board(self, solution):
        self.canvas.delete("board")

        x0, y0, side, cell = self._board_geometry()

        # Board frame
        self.canvas.create_rectangle(
            x0 - 12,
            y0 - 12,
            x0 + side + 12,
            y0 + side + 12,
            fill="#122A46",
            outline="#2D4A70",
            width=2,
            tags="board",
        )

        for r in range(self.n):
            for c in range(self.n):
                x1 = x0 + c * cell
                y1 = y0 + r * cell
                x2 = x1 + cell
                y2 = y1 + cell
                square_color = self.colors["light"] if (r + c) % 2 == 0 else self.colors["dark"]
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=square_color, outline="", tags="board")

                if solution and solution[r] == c:
                    pad = cell * 0.18
                    self.canvas.create_oval(
                        x1 + pad,
                        y1 + pad,
                        x2 - pad,
                        y2 - pad,
                        fill=self.colors["queen"],
                        outline="#8B1C1C",
                        width=2,
                        tags="board",
                    )
                    self.canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text="Q",
                        font=("Consolas", int(max(10, cell * 0.36)), "bold"),
                        fill="white",
                        tags="board",
                    )

        self.canvas.create_text(
            x0 + side / 2,
            y0 + side + 28,
            text=f"N = {self.n}",
            fill=self.colors["text"],
            font=("Segoe UI", 11, "bold"),
            tags="board",
        )

    def start_solving(self):
        if self.is_solving:
            return

        try:
            n = int(self.n_var.get())
        except ValueError:
            messagebox.showerror("Valor invalido", "Introduce un numero entero.")
            return

        if n < 4 or n > 12:
            messagebox.showwarning("Fuera de rango", "Para una experiencia fluida usa un valor entre 4 y 12.")
            return

        self.pause_play()
        self.n = n
        self.solutions = []
        self.current_index = 0
        self.is_solving = True
        self._set_status("Calculando soluciones...")
        self._draw_empty_board()
        self.solve_btn.config(state="disabled")

        worker = threading.Thread(target=self._solve_worker, daemon=True)
        worker.start()

    def _solve_worker(self):
        sols = solve_n_queens(self.n)
        self.root.after(0, lambda: self._on_solved(sols))

    def _on_solved(self, sols):
        self.is_solving = False
        self.solve_btn.config(state="normal")

        self.solutions = sols
        self.current_index = 0

        if not self.solutions:
            self._set_status("No hay soluciones para este N.")
            self._draw_empty_board()
            return

        self._draw_board(self.solutions[self.current_index])
        self._update_status_line()

    def _set_status(self, text: str):
        self.status.config(text=text)

    def _update_status_line(self):
        total = len(self.solutions)
        self._set_status(f"Soluciones: {total}\nMostrando: {self.current_index + 1}/{total}")

    def prev_solution(self):
        if not self.solutions:
            return
        self.current_index = (self.current_index - 1) % len(self.solutions)
        self._draw_board(self.solutions[self.current_index])
        self._update_status_line()

    def next_solution(self):
        if not self.solutions:
            return
        self.current_index = (self.current_index + 1) % len(self.solutions)
        self._draw_board(self.solutions[self.current_index])
        self._update_status_line()

    def toggle_play(self):
        if not self.solutions or self.is_playing:
            return

        self.is_playing = True
        self._play_step()

    def _play_step(self):
        if not self.is_playing:
            return

        self.next_solution()
        delay = int(self.speed.get())
        self.play_job = self.root.after(delay, self._play_step)

    def pause_play(self):
        self.is_playing = False
        if self.play_job is not None:
            self.root.after_cancel(self.play_job)
            self.play_job = None


def main():
    root = tk.Tk()
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    app = NQueensApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
