"""Автопроверка заданий.

Запуск в терминале VS Code (из папки students):
    python check.py L1
Проверка говорит, ЧТО не так, и даёт ПОДСКАЗКУ. Готового ответа она не даёт.
"""
import json
import os
import runpy
import subprocess
import sys
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = Path(__file__).resolve().parent
PROGRESS = ROOT / 'progress.json'
results = []


def ok(tid, text):
    results.append((tid, True))
    print(f'  ✅ {tid}  {text}')


def fail(tid, text, hint):
    results.append((tid, False))
    print(f'  ❌ {tid}  {text}')
    print(f'       💡 Подсказка: {hint}')


def probe(path, clicks=30):
    """Запускает оконную программу невидимо и возвращает отчёт о её окне."""
    env = dict(os.environ, QT_QPA_PLATFORM='offscreen', PYTHONIOENCODING='utf-8')
    try:
        p = subprocess.run([sys.executable, str(ROOT / 'tools' / 'qt_probe.py'), str(path), str(clicks)],
                           capture_output=True, text=True, encoding='utf-8', errors='replace',
                           timeout=30, env=env, cwd=str(Path(path).parent))
    except subprocess.TimeoutExpired:
        return {'crash': 'программа «зависла» (больше 30 секунд). Нет ли бесконечного цикла while?'}
    for line in p.stdout.splitlines():
        if line.startswith('@@PROBE@@'):
            return json.loads(line[len('@@PROBE@@'):])
    tail = (p.stderr.strip().splitlines() or ['?'])[-1]
    return {'crash': tail}


# ============================================================ L1
def check_L1():
    folder = ROOT / 'lessons' / 'L1'
    print('\n🔴 Задание 1. Класс Player (файл 1_player.py)')
    try:
        ns = runpy.run_path(str(folder / '1_player.py'), run_name='check')
    except Exception as e:  # noqa: BLE001
        fail('1.0', f'файл не запускается: {type(e).__name__}: {e}',
             'запусти файл сам (▶ справа сверху) и прочитай последнюю строку ошибки — там написано, что случилось и в какой строке')
        ns = {}
    Player = ns.get('Player')
    if Player is None or not isinstance(Player, type):
        fail('1.1', 'класс Player не найден',
             'класс объявляется словом class, имя — с большой буквы, ровно Player')
    else:
        ok('1.1', 'класс Player объявлен')
        check_player(Player)
    check_giveaway(folder / '2_giveaway.py')


def check_player(Player):
    try:
        p = Player('Тест')
    except TypeError as e:
        fail('1.2', f'не получается создать игрока Player("Тест"): {e}',
             'у __init__ первый параметр self, второй — ник; уровень и монеты задаются внутри, а не снаружи')
        return
    if getattr(p, 'nick', None) == 'Тест' and getattr(p, 'level', None) == 1 and getattr(p, 'coins', None) == 0:
        ok('1.2', 'конструктор создаёт ник, уровень 1 и 0 монет')
    else:
        fail('1.2', 'у нового игрока не те поля',
             'внутри __init__ нужны три строки вида self.поле = значение; поля называются nick, level, coins')
    if hasattr(p, 'earn'):
        try:
            p.earn(30)
            p.earn(20)
            if getattr(p, 'coins', None) == 50:
                ok('1.3', 'earn добавляет монеты')
            else:
                fail('1.3', f'после earn(30) и earn(20) монет {getattr(p, "coins", None)}',
                     'метод должен ИЗМЕНИТЬ поле объекта: self.coins = self.coins + ...  Просто «coins + ...» ничего не сохраняет')
        except Exception as e:  # noqa: BLE001
            fail('1.3', f'earn падает: {e}', 'у метода два параметра: self и сколько монет добавить')
    else:
        fail('1.3', 'нет метода earn', 'метод — это def внутри класса (с отступом), первый параметр self')
    if hasattr(p, 'info'):
        try:
            text = p.info()
            if isinstance(text, str) and 'Тест' in text:
                ok('1.4', 'info возвращает строку с ником')
            else:
                fail('1.4', 'info ничего не возвращает (или в строке нет ника)',
                     'print только показывает на экране. Чтобы метод ОТДАЛ строку, нужен return')
        except Exception as e:  # noqa: BLE001
            fail('1.4', f'info падает: {e}', 'внутри метода к полям обращаемся через self.')
    else:
        fail('1.4', 'нет метода info', 'добавь def info(self): ... return строка')
    q = Player('Bonus')
    if hasattr(q, 'level_up'):
        try:
            q.coins = 120
            q.level_up()
            if q.level == 2 and q.coins == 20:
                ok('1.5', '⭐ бонус: level_up работает')
            else:
                fail('1.5', f'после level_up при 120 монетах: level={q.level}, coins={q.coins}',
                     'уровень +1 и списать 100 монет — но только если монет хватает (if)')
        except Exception as e:  # noqa: BLE001
            fail('1.5', f'level_up падает: {e}', 'проверь отступы и self.')


def check_giveaway(path):
    print('\n🟡 Задание 2. Окно розыгрыша (файл 2_giveaway.py)')
    r = probe(path)
    if 'crash' in r:
        c = r['crash']
        if 'PyQt5' in c:
            hint = 'PyQt5 не установлен: запусти install.bat, а проверку — так: .venv\\Scripts\\python check.py L1'
        elif 'NoneType' in c:
            hint = 'похоже, в connect(...) стоят скобки после имени функции. Нужно имя БЕЗ скобок'
        else:
            hint = 'запусти файл сам и прочитай ошибку снизу вверх; ищи строку с именем своего файла'
        fail('2.0', f'программа падает: {c}', hint)
        return
    if not r.get('reached_exec'):
        fail('2.1', 'программа не дошла до app.exec_()',
             'последние строки программы: показать окно (show) и запустить приложение (app.exec_())')
        return
    wins = r.get('windows') or []
    if not wins:
        fail('2.1', 'окно не показано', 'у окна нужно вызвать метод .show() перед app.exec_()')
        return
    ok('2.1', 'окно открывается')
    if wins[0]['title'] and wins[0]['title'] not in ('python', 'qt_probe.py'):
        ok('2.2', f'заголовок окна: «{wins[0]["title"]}»')
    else:
        fail('2.2', 'у окна нет своего заголовка', 'у окна есть метод, который задаёт заголовок (window title)')
    if len(r.get('labels', [])) >= 2 and r.get('buttons'):
        ok('2.3', f'надписей: {len(r["labels"])}, кнопок: {len(r["buttons"])}')
    else:
        fail('2.3', 'нужны минимум 2 надписи (QLabel) и кнопка (QPushButton)',
             'одна надпись — приглашение, вторая — где появится номер')
    if 'QVBoxLayout' in r.get('layouts', []) or 'QHBoxLayout' in r.get('layouts', []):
        ok('2.4', 'виджеты стоят в лэйауте')
    else:
        fail('2.4', 'лэйаута нет — виджеты свалятся в угол',
             'создай вертикальную «линию», добавь в неё виджеты (addWidget) и отдай окну (setLayout)')
    if r.get('click_errors'):
        fail('2.5', f'при нажатии на кнопку ошибка: {r["click_errors"][0]}',
             'ошибка внутри функции, которая вызывается по нажатию. Запусти, нажми, прочитай терминал')
        return
    after = r.get('after_clicks') or []
    texts = {tuple(x) for x in after}
    nums = set()
    for row in after:
        for t in row:
            if t.strip().lstrip('-').isdigit():
                nums.add(int(t))
    if not after or (len(texts) <= 1 and not nums):
        fail('2.5', 'после нажатия кнопки на экране ничего не меняется',
             'кнопку нужно «подключить» к функции: кнопка.clicked.connect(имя_функции) — БЕЗ скобок после имени')
    elif len(nums) < 3:
        fail('2.5', 'надпись меняется, но число не случайное (или не число)',
             'в функции получи случайное число (модуль random) и положи его в надпись через setText(str(...))')
    else:
        ok('2.5', f'кнопка выдаёт случайные номера (за 30 нажатий: {len(nums)} разных, от {min(nums)} до {max(nums)})')


CHECKS = {'L1': check_L1}


def save_progress(lesson):
    data = {}
    if PROGRESS.exists():
        try:
            data = json.loads(PROGRESS.read_text(encoding='utf-8'))
        except Exception:
            data = {}
    done = sorted(t for t, good in results if good)
    data[lesson] = {'выполнено': done, 'всего_проверок': len(results),
                    'обновлено': datetime.now().strftime('%Y-%m-%d %H:%M')}
    PROGRESS.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    lesson = (sys.argv[1] if len(sys.argv) > 1 else 'L1').upper()
    if lesson not in CHECKS:
        print('Напиши номер урока, например:  python check.py L1')
        sys.exit(1)
    print(f'=== Проверка урока {lesson} ===')
    CHECKS[lesson]()
    good = sum(1 for _, g in results if g)
    print(f'\nИтог: {good} из {len(results)} ✅')
    print('[' + '█' * good + '░' * (len(results) - good) + ']')
    if results and good == len(results):
        print('🎉 Всё сходится! Теперь главное: сможешь объяснить любую строку?')
    save_progress(lesson)
