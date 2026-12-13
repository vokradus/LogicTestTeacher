import sqlite3
import tkinter as tk
from tksheet import Sheet
from tkinter import messagebox
import screeninfo


class DataTable:
    def __init__(self, root, bg_color, file_name="students_results.db", table_name="students_results"):
        self.filename = file_name
        self.table_name = table_name
        self.root = root
        self.headers = []
        self.data = []
        self.allrows = []
        self.sort_reverse = False

        self.load_from_file(file_name, table_name)

        self.table = Sheet(
            root,
            data=self.data,
            headers=self.headers,
            width=1050,
            height=int(screeninfo.get_monitors()[0].height / 3 * 2 - 50)
        )
        self.table.enable_bindings((
            "single_select",
            "row_select",
            "column_select",        # Разрешает клик по заголовку для сортировки
            "column_width_resize",
            "arrowkeys",
            "copy",
            "edit_cell"
        ))
        self.table.set_options(table_bg=bg_color)
        self.table.pack(anchor="nw", padx=20, pady=20)
        self.table.extra_bindings([
            ("end_edit_cell", self.on_cell_edited)
        ])
        # Привязываем клик напрямую к заголовкам столбцов (CH)
        self.table.CH.bind("<ButtonRelease-1>", self.on_header_click, add="+")

    def load_from_file(self, filename, table_name):
        conn = sqlite3.connect(filename)
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        headers = [d[0] for d in cursor.description]
        conn.close()
        self.headers = headers
        self.data = rows
        self.allrows = list(rows)

    def filter_table(self, query_text=""):
        # Если передали tk.StringVar вместо обычной строки — достаем текст через .get()
        if isinstance(query_text, tk.StringVar):
            query = query_text.get().strip().lower()
        else:
            query = str(query_text).strip().lower()

        if not query:
            self.data = list(self.allrows)
            self.table.set_sheet_data(self.data)
            return

        self.data = [
            row for row in self.allrows
            if any(query in str(cell).lower() for cell in row)
        ]
        self.table.set_sheet_data(self.data)

    def on_header_click(self, event):
        col_idx = self.table.MT.identify_col(x=event.x)
        if col_idx is None:
            return

        if getattr(self, "last_sorted_col", None) == col_idx:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_reverse = False
            self.last_sorted_col = col_idx

        current_data = self.table.get_sheet_data()

        # Функция для корректной сортировки и чисел (1, 2, 10), и текста
        def sort_key(row):
            val = row[col_idx]
            if val is None or val == "":
                return (1, "")
            try:
                return (0, float(val))
            except (ValueError, TypeError):
                return (0, str(val).lower())

        current_data.sort(key=sort_key, reverse=self.sort_reverse)
        self.table.set_sheet_data(current_data)

    def reload_table(self):
        self.load_from_file(self.filename, self.table_name)
        self.table.set_sheet_data(self.data)
        self.table.headers(self.headers)

    def on_cell_edited(self, event):
        row_idx = event.row if hasattr(event, "row") else event[0]
        col_idx = event.column if hasattr(event, "column") else event[1]
        new_value = event.value if hasattr(event, "value") else event[2]

        if col_idx == 0:
            messagebox.showwarning("Внимание", "Системный ID изменять нельзя!")
            self.table.set_sheet_data(self.data)
            return

        id_column = self.headers[0]  # Например, 'id'
        column_name = self.headers[col_idx]
        row_id = self.table.get_cell_data(row_idx, 0)

        try:
            conn = sqlite3.connect(self.filename)
            cursor = conn.cursor()
            query = f"UPDATE {self.table_name} SET [{column_name}] = ? WHERE [{id_column}] = ?"
            cursor.execute(query, (new_value, row_id))
            conn.commit()
            conn.close()

            for i, row in enumerate(self.allrows):
                if row[0] == row_id:
                    updated = list(row)
                    updated[col_idx] = new_value
                    self.allrows[i] = tuple(updated)
                    break
        except sqlite3.Error as e:
            messagebox.showerror("Ошибка БД", f"Не удалось сохранить изменение:\n{e}")

