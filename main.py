import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class BookTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker")
        self.root.geometry("800x600")

        # Список книг (в памяти)
        self.books = []
        self.data_file = "books.json"

        # --- Фрейм ввода данных ---
        input_frame = tk.LabelFrame(root, text="Добавить новую книгу", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Поля ввода
        tk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w")
        self.entry_title = tk.Entry(input_frame, width=30)
        self.entry_title.grid(row=0, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Автор:").grid(row=0, column=2, sticky="w")
        self.entry_author = tk.Entry(input_frame, width=20)
        self.entry_author.grid(row=0, column=3, padx=5, pady=2)

        tk.Label(input_frame, text="Жанр:").grid(row=1, column=0, sticky="w")
        self.entry_genre = tk.Entry(input_frame, width=20)
        self.entry_genre.grid(row=1, column=1, padx=5, pady=2)

        tk.Label(input_frame, text="Страниц:").grid(row=1, column=2, sticky="w")
        self.entry_pages = tk.Entry(input_frame, width=10)
        self.entry_pages.grid(row=1, column=3, padx=5, pady=2)

        # Кнопка добавления
        btn_add = tk.Button(input_frame, text="Добавить книгу", command=self.add_book, bg="#4CAF50", fg="white")
        btn_add.grid(row=2, column=0, columnspan=4, pady=10, sticky="ew")

        # --- Фрейм фильтрации ---
        filter_frame = tk.LabelFrame(root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(filter_frame, text="По жанру:").grid(row=0, column=0)
        self.filter_genre = tk.Entry(filter_frame, width=15)
        self.filter_genre.grid(row=0, column=1, padx=5)

        tk.Label(filter_frame, text="Мин. страниц:").grid(row=0, column=2)
        self.filter_pages = tk.Entry(filter_frame, width=10)
        self.filter_pages.grid(row=0, column=3, padx=5)

        btn_filter = tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter)
        btn_filter.grid(row=0, column=4, padx=10)

        btn_reset = tk.Button(filter_frame, text="Сброс", command=self.load_data_to_table)
        btn_reset.grid(row=0, column=5, padx=5)

        # --- Таблица (Treeview) ---
        table_frame = tk.Frame(root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("ID", "Title", "Author", "Genre", "Pages")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("ID", text="ID")
        self.tree.heading("Title", text="Название")
        self.tree.heading("Author", text="Автор")
        self.tree.heading("Genre", text="Жанр")
        self.tree.heading("Pages", text="Страниц")

        self.tree.column("ID", width=50)
        self.tree.column("Title", width=200)
        self.tree.column("Author", width=150)
        self.tree.column("Genre", width=100)
        self.tree.column("Pages", width=80)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill="y")

        # --- Кнопки управления данными ---
        control_frame = tk.Frame(root)
        control_frame.pack(fill="x", padx=10, pady=5)

        btn_save = tk.Button(control_frame, text="Сохранить в JSON", command=self.save_to_json, bg="#2196F3", fg="white")
        btn_save.pack(side=tk.LEFT, padx=5)

        btn_load = tk.Button(control_frame, text="Загрузить из JSON", command=self.load_from_json, bg="#FF9800", fg="white")
        btn_load.pack(side=tk.LEFT, padx=5)

        # Загрузка данных при старте, если файл существует
        if os.path.exists(self.data_file):
            self.load_from_json()

    def validate_input(self):
        """Проверка корректности ввода"""
        title = self.entry_title.get().strip()
        author = self.entry_author.get().strip()
        genre = self.entry_genre.get().strip()
        pages_str = self.entry_pages.get().strip()

        if not title or not author or not genre or not pages_str:
            messagebox.showerror("Ошибка ввода", "Все поля должны быть заполнены!")
            return None

        try:
            pages = int(pages_str)
            if pages <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Количество страниц должно быть положительным числом!")
            return None

        return {
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        }

    def add_book(self):
        data = self.validate_input()
        if data is None:
            return

        book_id = len(self.books) + 1
        # Если есть удаленные книги, можно улучшить логику ID, но для простоты берем длину + 1
        # Или используем просто индекс в списке
        
        new_book = {
            "id": book_id,
            "title": data["title"],
            "author": data["author"],
            "genre": data["genre"],
            "pages": data["pages"]
        }
        
        self.books.append(new_book)
        self.load_data_to_table()
        self.clear_inputs()

    def clear_inputs(self):
        self.entry_title.delete(0, tk.END)
        self.entry_author.delete(0, tk.END)
        self.entry_genre.delete(0, tk.END)
        self.entry_pages.delete(0, tk.END)

    def load_data_to_table(self, books_list=None):
        """Отображает список книг в таблице"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)

        display_list = books_list if books_list is not None else self.books

        for book in display_list:
            self.tree.insert("", tk.END, values=(
                book["id"],
                book["title"],
                book["author"],
                book["genre"],
                book["pages"]
            ))

    def apply_filter(self):
        genre_filter = self.filter_genre.get().strip().lower()
        pages_filter_str = self.filter_pages.get().strip()

        filtered_books = []

        for book in self.books:
            match_genre = True
            match_pages = True

            if genre_filter:
                if genre_filter not in book["genre"].lower():
                    match_genre = False

            if pages_filter_str:
                try:
                    min_pages = int(pages_filter_str)
                    if book["pages"] < min_pages:
                        match_pages = False
                except ValueError:
                    messagebox.showwarning("Предупреждение", "Некорректное значение фильтра страниц")
                    return

            if match_genre and match_pages:
                filtered_books.append(book)

        self.load_data_to_table(filtered_books)

    def save_to_json(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.books, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Успех", "Данные сохранены в books.json")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")

    def load_from_json(self):
        if not os.path.exists(self.data_file):
            messagebox.showwarning("Внимание", "Файл books.json не найден.")
            return
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.books = json.load(f)
            self.load_data_to_table()
            messagebox.showinfo("Успех", "Данные загружены")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = BookTrackerApp(root)
    root.mainloop()