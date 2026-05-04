import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary — Дневник погоды")
        self.root.geometry("800x600")
        
        self.records = []
        self.load_records()
        self.create_widgets()

    def create_widgets(self):
        # Фрейм для формы добавления записи
        form_frame = ttk.LabelFrame(self.root, text="Добавить запись о погоде", padding=10)
        form_frame.pack(fill=tk.X, padx=10, pady=5)

        # Поля ввода
        ttk.Label(form_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.date_entry = ttk.Entry(form_frame, width=20)
        self.date_entry.grid(row=0, column=1, pady=2, padx=(0, 10))

        ttk.Label(form_frame, text="Температура (°C):").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.temp_entry = ttk.Entry(form_frame, width=20)
        self.temp_entry.grid(row=1, column=1, pady=2, padx=(0, 10))

        ttk.Label(form_frame, text="Описание:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.desc_entry = ttk.Entry(form_frame, width=40)
        self.desc_entry.grid(row=2, column=1, pady=2, padx=(0, 10))

        ttk.Label(form_frame, text="Осадки:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.precipitation_var = tk.StringVar(value="Нет")
        ttk.Radiobutton(form_frame, text="Да", variable=self.precipitation_var, value="Да").grid(row=3, column=1, sticky=tk.W)
        ttk.Radiobutton(form_frame, text="Нет", variable=self.precipitation_var, value="Нет").grid(row=3, column=1, sticky=tk.E)

        # Кнопка добавления
        ttk.Button(form_frame, text="Добавить запись", command=self.add_record).grid(
            row=4, column=0, columnspan=2, pady=10
        )

        # Фрейм для фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация записей", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(filter_frame, text="Дата:").grid(row=0, column=0, sticky=tk.W)
        self.date_filter = ttk.Entry(filter_frame, width=20)
        self.date_filter.grid(row=0, column=1, padx=(10, 0))
        self.date_filter.bind("<KeyRelease>", self.apply_filters)

        ttk.Label(filter_frame, text="Темп. >").grid(row=0, column=2, sticky=tk.W, padx=(20, 0))
        self.temp_filter = ttk.Entry(filter_frame, width=10)
        self.temp_filter.grid(row=0, column=3, padx=(5, 0))
        self.temp_filter.bind("<KeyRelease>", self.apply_filters)

        # Таблица записей
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ("date", "temperature", "description", "precipitation")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        self.tree.heading("date", text="Дата")
        self.tree.heading("temperature", text="Температура")
        self.tree.heading("description", text="Описание")
        self.tree.heading("precipitation", text="Осадки")

        self.tree.column("date", width=120)
        self.tree.column("temperature", width=100)
        self.tree.column("description", width=300)
        self.tree.column("precipitation", width=80)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки управления
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(button_frame, text="Обновить", command=self.refresh_display).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="Очистить фильтры", command=self.clear_filters).pack(side=tk.LEFT, padx=(10, 0))


        self.refresh_display()

    def add_record(self):
        date_text = self.date_entry.get().strip()
        temp_text = self.temp_entry.get().strip()
        description = self.desc_entry.get().strip()
        precipitation = self.precipitation_var.get()

        # Проверка корректности ввода
        if not all([date_text, temp_text, description]):
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        try:
            date = datetime.strptime(date_text, "%d.%m.%Y").date()
            date_str = date.strftime("%d.%m.%Y")
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ДД.ММ.ГГГГ")
            return

        try:
            temperature = float(temp_text)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом!")
            return

        record = {
            "date": date_str,
            "temperature": temperature,
            "description": description,
            "precipitation": precipitation
        }

        self.records.append(record)
        self.save_records()
        self.refresh_display()
        self.clear_form()
        messagebox.showinfo("Успех", "Запись о погоде успешно добавлена!")


    def clear_form(self):
        self.date_entry.delete(0, tk.END)
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.precipitation_var.set("Нет")

    def refresh_display(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for record in self.records:
            self.tree.insert("", tk.END, values=(
                record["date"],
                f"{record['temperature']}°C",
                record["description"],
                record["precipitation"]
            ))

    def apply_filters(self, event=None):
        filtered_records = self.records

        date_filter = self.date_filter.get().strip()
        if date_filter:
            filtered_records = [r for r in filtered_records if date_filter in r["date"]]

        temp_filter_text = self.temp_filter.get().strip()
        if temp_filter_text:
            try:
                min_temp = float(temp_filter_text)
                filtered_records = [r for r in filtered_records if r["temperature"] >= min_temp]
            except ValueError:
                pass

                for item in self.tree.get_children():
            self.tree.delete(item)


        for record in filtered_records:
            self.tree.insert("", tk.END, values=(
                record["date"],
                f"{record['temperature']}°C",
                record["description"],
                record["precipitation"]
            ))

    def clear_filters(self):
        """Очищает фильтры и отображает все записи."""
        self.date_filter.delete(0, tk.END)
        self.temp_filter.delete(0, tk.END)
        self.refresh_display()

    def save_records(self):
        """Сохраняет записи в файл weather_records.json."""
        try:
            with open("weather_records.json", "w", encoding="utf-8") as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить записи: {e}")

    def load_records(self):
        """Загружает записи из файла weather_records.json при запуске."""
        if os.path.exists("weather_records.json"):
            try:
                with open("weather_records.json", "r", encoding="utf-8") as f:
                    self.records = json.load(f)
            except json.JSONDecodeError:
                messagebox.showwarning("Предупреждение", "Файл записей повреждён, создан новый список")
                self.records = []
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить записи: {e}")
                self.records = []
        else:
            self.records = []

def main():
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
