import sqlite3
import tkinter as tk
from tksheet import Sheet
from tkinter import messagebox
import screeninfo

class DataTable:
    headers = []
    data = []
    table = None
    root = None
    filename = ""
    table_name = ""

    def load_from_file(self, filename, table_name):
        conn = sqlite3.connect(filename)
        cursor = conn.cursor()
        cursor.execute(f'SELECT * FROM {table_name}')
        rows = cursor.fetchall()
        headers = [d[0] for d in cursor.description]
        conn.close()
        self.headers = headers
        self.data = rows

    def __init__(self, root, bg_color, file_name="students_results.db", table_name="students_results"):
        self.filename = file_name
        self.table_name = table_name
        self.root = root
        self.load_from_file(file_name, table_name)
        self.table = Sheet(root, data=self.data, headers=self.headers, width=1050, height=screeninfo.get_monitors()[0].height / 3 * 2)
        self.table.enable_bindings(("single_select",
                                    "row_select",
                                    "column_width_resize",
                                    "arrowkeys",
                                    "copy",
                                    "edit_cell"))
        self.table.set_options(table_bg=bg_color)
        self.table.pack(anchor="nw", padx=20, pady=20)

    def reload_table(self):
        self.load_from_file(self.file_name, self.table_name)
        self.table.set_sheet_data(self.data)
        self.table.headers(self.headers)

    def on_cell_edited(self, event):
        row_idx = event.row if hasattr(event, "row") else event[0]
        col_idx = event.column if hasattr(event, "column") else event[1]
        new_value = event.value if hasattr(event, "value") else event[2]

        # Запрещаем редактировать первый столбец (rowid)
        if col_idx == 0:
            messagebox.showwarning("Внимание", "Системный ID изменять нельзя!")
            self.reload_table()
            return

        # Получаем название измененного столбца и rowid текущей строки
        column_name = self.headers[col_idx]
        row_id = self.table.get_cell_data(row_idx, 0)

        try:
            conn = sqlite3.connect(self.filename)
            cursor = conn.cursor()
            # Используем плейсхолдер (?) для защиты от SQL-инъекций
            query = f"UPDATE {self.table_name} SET [{column_name}] = ? WHERE rowid = ?"
            cursor.execute(query, (new_value, row_id))
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("Ошибка БД", f"Не удалось сохранить изменение:\n{e}")


