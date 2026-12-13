import json
import sys
import threading
import tkinter
import tksheet
import screeninfo
from past.builtins import reload
import requests
import data_table
import os
from tkinter import messagebox
import urllib.request
import subprocess
import db_utils
import time
import sqlite3
import psutil

cwd = os.getcwd()

def is_exe_running(exe_name):
    target = exe_name.lower()
    for proc in psutil.process_iter(["name"]):
        name = proc.info.get("name")
        if name and name.lower() == target:
            return True
    return False

def table_refresh(table, db_helper):
    while True:
        time.sleep(60)
        db_helper.load_students_results_async(cwd)
        time.sleep(3)
        table.reload_table()

def download_from_repo(repo_url, save_path):
    global cwd
    headers = {"Accept": "application/vnd.github+json"}

    resp = requests.get(f'{repo_url}/releases/latest', headers=headers, timeout=15)
    resp.raise_for_status()
    release_data = resp.json()

    download_url = None
    for asset in release_data.get("assets", []):
        if asset.get("name") == save_path:
            download_url = asset.get("browser_download_url")
            break

    if not download_url:
        raise FileNotFoundError(f"Файл {save_path} не найден в последнем релизе")

    out_path = f"{cwd}/{save_path}"

    with requests.get(download_url, stream=True, allow_redirects=True, timeout=30) as r:
        r.raise_for_status()
        with open(out_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
    # # Эндпоинт GitHub API для получения последнего релиза
    # api_url = f'{repo_url}/releases/latest'
    #
    # # GitHub API требует обязательный заголовок User-Agent
    # headers = {"User-Agent": "Python-App-Updater"}
    #
    # try:
    #     req = urllib.request.Request(api_url, headers=headers)
    #     with urllib.request.urlopen(req) as response:
    #         release_data = json.loads(response.read().decode("utf-8"))
    #
    #     tag_name = release_data.get("tag_name", "неизвестна")
    #     print(f"Найдена последняя версия: {tag_name}")
    #
    #     # Ищем первый файл с расширением .exe среди прикрепленных файлов (assets)
    #     exe_asset = None
    #     for asset in release_data.get("assets", []):
    #         if asset["name"].endswith(".exe"):
    #             exe_asset = asset
    #             break
    #
    #     if not exe_asset:
    #         print("В последнем релизе не найдено .exe файлов.")
    #         return False
    #
    #     download_url = exe_asset["browser_download_url"]
    #     file_name = save_path
    #
    #     print(f"Скачивание {exe_asset['name']}...")
    #
    #     # Скачиваем сам файл
    #     opener = urllib.request.build_opener()
    #     opener.addheaders = [("User-Agent", "Python-App-Updater")]
    #     urllib.request.install_opener(opener)
    #     urllib.request.urlretrieve(download_url, file_name)
    #
    #     print(f"Успешно сохранено как: {file_name}")
    #     return True
    #
    # except urllib.error.HTTPError as e:
    #     if e.code == 404:
    #         print("Репозиторий не найден или в нем еще нет ни одного релиза.")
    #     else:
    #         print(f"Ошибка HTTP: {e.code} - {e.reason}")
    #     return False
    # except Exception as e:
    #     print(f"Произошла ошибка: {e}")
    #     return False

def logic_test_server_download():
    threading.Thread(target=download_from_repo, args=("https://github.com/vokradus/LogicTestServer", "LogicTestServer.exe"))

def logic_test_server_download_dialog():
    answer = messagebox.askyesno(
        title="Скачивание Logic Test Server",
        message="Хотите ли Вы скачать Logic Test Server (Дополнительное ПО для сбора результатов учеников по локальной сети). В случае отказа Вы сможете скачать Logic Test Server из официального репозитория на GitHub: https://github.com/vokradus/LogicTestServer",
        icon="question"
    )
    if answer:
        #logic_test_server_download()
        download_from_repo("https://api.github.com/repos/vokradus/LogicTestServer", "LogicTestServer.exe")

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

if not os.path.exists(f'{cwd}/server_storage'):
    os.mkdir(f'{cwd}/server_storage')

if not os.path.exists(f'{cwd}/LogicTestServer.exe'):
    logic_test_server_download_dialog()

if os.path.exists(f'{cwd}/LogicTestServer.exe') and not is_exe_running('LogicTestServer.exe'):
    answer = messagebox.askyesno(
        title="Запуск Logic Test Server",
        message="Хотите ли Вы запустить Logic Test Server (Дополнительное ПО для сбора результатов учеников по локальной сети). После запуска приложение Logic Test Server можно будет остановить в системном трее",
        icon="question"
    )
    if answer:
        subprocess.Popen([f'{cwd}/LogicTestServer.exe'])

root = tkinter.Tk()
root.title("Logic Test Teacher")
root.iconphoto(True, tkinter.PhotoImage(file=resource_path('icon.png')))
root.geometry(f'{screeninfo.get_monitors()[0].width}x{screeninfo.get_monitors()[0].height}')
root.config(bg='light blue')

label = tkinter.Label(root, text="Logic Test Teacher", font=("Times new roman", 48, "bold"), bg='light blue')
label.pack(pady=100)

db_helper = db_utils.DbHelper("students_results.db", "students_results", [
    ["test_name", "TEXT"],
    ["finish_time", "TEXT"],
    ["name", "TEXT NOT NULL"],
    ["score", "INTEGER"],
    ["test_time", "DOUBLE"],
    ["max_score", "INTEGER"],
    ["grade", "INTEGER"],
], cwd)

flag = True

while flag:
    try:
        table = data_table.DataTable(root, "white")
        flag = False
    except:
        time.sleep(2)
        print(1)


reload_thread = threading.Thread(target=table_refresh, args=(table, db_helper), daemon=True)
reload_thread.start()

root.mainloop()