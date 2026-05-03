import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# Файл для хранения данных
DATA_FILE = "movies.json"

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library")
        self.root.geometry("800x500")

        # Данные
        self.movies = []
        self.load_data()

        # Создание интерфейса
        self.create_input_frame()
        self.create_filter_frame()
        self.create_table()

        # Отображение данных
        self.refresh_table()

    # ------------------ Ввод данных ------------------
    def create_input_frame(self):
        frame = tk.LabelFrame(self.root, text="Добавить фильм", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        # Название
        tk.Label(frame, text="Название:").grid(row=0, column=0, sticky="e")
        self.title_entry = tk.Entry(frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)

        # Жанр
        tk.Label(frame, text="Жанр:").grid(row=0, column=2, sticky="e")
        self.genre_entry = tk.Entry(frame, width=20)
        self.genre_entry.grid(row=0, column=3, padx=5, pady=2)

        # Год
        tk.Label(frame, text="Год:").grid(row=1, column=0, sticky="e")
        self.year_entry = tk.Entry(frame, width=10)
        self.year_entry.grid(row=1, column=1, padx=5, pady=2)

        # Рейтинг
        tk.Label(frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky="e")
        self.rating_entry = tk.Entry(frame, width=10)
        self.rating_entry.grid(row=1, column=3, padx=5, pady=2)

        # Кнопка
        tk.Button(frame, text="Добавить фильм", command=self.add_movie, bg="green", fg="white") \
            .grid(row=1, column=4, padx=10)

    # ------------------ Фильтры ------------------
    def create_filter_frame(self):
        frame = tk.LabelFrame(self.root, text="Фильтрация", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по жанру
        tk.Label(frame, text="Жанр:").grid(row=0, column=0, sticky="e")
        self.filter_genre_entry = tk.Entry(frame, width=20)
        self.filter_genre_entry.grid(row=0, column=1, padx=5)
        tk.Button(frame, text="Применить", command=self.apply_filter).grid(row=0, column=2)

        # Фильтр по году
        tk.Label(frame, text="Год:").grid(row=0, column=3, sticky="e", padx=(20,0))
        self.filter_year_entry = tk.Entry(frame, width=10)
        self.filter_year_entry.grid(row=0, column=4, padx=5)
        tk.Button(frame, text="Сбросить фильтры", command=self.reset_filter).grid(row=0, column=5, padx=10)

    # ------------------ Таблица ------------------
    def create_table(self):
        self.tree = ttk.Treeview(self.root, columns=("Название", "Жанр", "Год", "Рейтинг"), show="headings")
        self.tree.heading("Название", text="Название")
        self.tree.heading("Жанр", text="Жанр")
        self.tree.heading("Год", text="Год")
        self.tree.heading("Рейтинг", text="Рейтинг")
        self.tree.column("Название", width=250)
        self.tree.column("Жанр", width=150)
        self.tree.column("Год", width=80)
        self.tree.column("Рейтинг", width=80)

        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

    # ------------------ Логика ------------------
    def add_movie(self):
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year_str = self.year_entry.get().strip()
        rating_str = self.rating_entry.get().strip()

        # Проверка заполнения
        if not title or not genre or not year_str or not rating_str:
            messagebox.showerror("Ошибка", "Все поля обязательны для заполнения")
            return

        # Проверка года
        try:
            year = int(year_str)
            if year < 1888 or year > 2026:  # Первый фильм — 1888 год
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Год должен быть целым числом (1888–2026)")
            return

        # Проверка рейтинга
        try:
            rating = float(rating_str)
            if rating < 0 or rating > 10:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 0 до 10")
            return

        # Добавление
        movie = {
            "title": title,
            "genre": genre,
            "year": year,
            "rating": rating
        }
        self.movies.append(movie)
        self.save_data()
        self.refresh_table()

        # Очистка полей
        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)

        messagebox.showinfo("Успех", f"Фильм '{title}' добавлен")

    def apply_filter(self):
        genre_filter = self.filter_genre_entry.get().strip().lower()
        year_filter = self.filter_year_entry.get().strip()

        filtered = self.movies[:]

        if genre_filter:
            filtered = [m for m in filtered if genre_filter in m["genre"].lower()]

        if year_filter:
            try:
                year_filter_int = int(year_filter)
                filtered = [m for m in filtered if m["year"] == year_filter_int]
            except ValueError:
                pass  # Если ввели не число — игнорируем фильтр по году

        self.update_table(filtered)

    def reset_filter(self):
        self.filter_genre_entry.delete(0, tk.END)
        self.filter_year_entry.delete(0, tk.END)
        self.refresh_table()

    def refresh_table(self):
        self.update_table(self.movies)

    def update_table(self, movies_list):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for movie in movies_list:
            self.tree.insert("", tk.END, values=(
                movie["title"],
                movie["genre"],
                movie["year"],
                movie["rating"]
            ))

    # ------------------ Работа с JSON ------------------
    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.movies = json.load(f)
            except:
                self.movies = []
        else:
            self.movies = []

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=4)

# ------------------ Запуск ------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()
