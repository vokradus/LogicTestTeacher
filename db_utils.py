import sqlite3
import os
from pathlib import Path
import json
import threading

class DbHelper:
    table_name = ""
    file_name = ""
    table_columns = []

    def create_cols_string(self, table_columns):
        cols_string = "id INTEGER PRIMARY KEY AUTOINCREMENT, \n"
        for col in table_columns:
            cols_string += f'{col[0]} {col[1]}, \n'
        cols_string = cols_string[:-3]
        return cols_string

    def __init__(self, file_name, table_name, table_columns, cwd):
        self.file_name = file_name
        self.table_name = table_name
        self.table_columns = table_columns
        conn = sqlite3.connect(file_name)
        cursor = conn.cursor()
        cursor.execute(f'CREATE TABLE IF NOT EXISTS {table_name}  ( {self.create_cols_string(table_columns)} )')
        conn.commit()
        conn.close()
        self.load_students_results(cwd)

    def load_students_results(self, cwd):
        if os.path.exists(f'{cwd}/server_storage'):
            root = Path(f'{cwd}/server_storage')
            result_files = root.iterdir()
            conn = sqlite3.connect(self.file_name)
            cursor = conn.cursor()
            cols_string = ""
            values_string = ""
            for col in self.table_columns:
                cols_string += f'{col[0]}, '
                values_string += "?, "
            values_string = values_string[:-2]
            cols_string = cols_string[:-2]
            for file in result_files:
                result = json.loads(file.read_text())
                cursor.execute(f'INSERT INTO {self.table_name} ({cols_string}) VALUES ({values_string})', [result[col[0]] for col in self.table_columns])
                file.unlink(missing_ok=True)
            conn.commit()
            conn.close()

    def load_students_results_async(self, cwd):
        threading.Thread(target=self.load_students_results, args=(cwd,), daemon=True).start()
