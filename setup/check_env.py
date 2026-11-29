"""Проверка окружения: .venv\Scripts\python setup\check_env.py (запускается в конце install.bat)."""
import importlib
import shutil
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
ok_all = True


def line(ok, text):
    global ok_all
    ok_all &= ok
    print(('  ✅ ' if ok else '  ❌ ') + text)


print(f'Python {sys.version.split()[0]}  ({sys.executable})')
line(sys.version_info >= (3, 9), 'версия Python 3.9 или новее')
if '.venv' not in sys.executable:
    print('  ⚠️  запущено не из .venv проекта (это не страшно, но лучше через install.bat)')

for mod, why in [('PyQt5.QtWidgets', 'окна и кнопки (все уроки)'),
                 ('PIL', 'картинки (М4 «Редактор изображений»)'),
                 ('PyInstaller', 'сборка .exe (релиз)')]:
    try:
        m = importlib.import_module(mod)
        line(True, f'{mod.split(".")[0]} — {why}')
    except Exception as e:  # noqa: BLE001
        if mod == 'PyInstaller':
            print(f'  ⚠️  PyInstaller не установлен — понадобится только для релиза')
        else:
            line(False, f'{mod} не установлен ({e.__class__.__name__}) — {why}')

try:
    from PyQt5.QtCore import QTimer, QT_VERSION_STR
    from PyQt5.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget
    app = QApplication.instance() or QApplication(sys.argv)
    w = QWidget()
    w.setWindowTitle('Проверка PyQt5')
    lay = QVBoxLayout(w)
    lay.addWidget(QLabel('Окно работает! Сейчас закроется само.'))
    w.resize(320, 80)
    w.show()
    QTimer.singleShot(2000, app.quit)
    app.exec_()
    line(True, f'тестовое окно открылось и закрылось (Qt {QT_VERSION_STR})')
except Exception as e:  # noqa: BLE001
    line(False, f'тестовое окно не открылось: {e}')

line((ROOT / 'check.py').exists(), 'автопроверка check.py на месте')

git = shutil.which('git')
if git:
    v = subprocess.run([git, '--version'], capture_output=True, text=True).stdout.strip()
    print(f'  ✅ {v}')
else:
    print('  ⚠️  git не найден (можно работать и без него — «по старинке», папкой)')

print()
print('🎉 Всё готово к работе!' if ok_all else '⚠️  Есть проблемы — см. строки с ❌ и setup/README.md')
