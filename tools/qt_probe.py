"""Служебный файл автопроверки (менять не нужно).

Запускает программу ученика «невидимо», а когда она доходит до app.exec_(),
вместо показа окна осматривает его: какие есть виджеты, что будет после нажатия кнопки.
Результат печатает одной строкой JSON после маркера @@PROBE@@.
"""
import json
import runpy
import sys

from PyQt5.QtWidgets import (QApplication, QLabel, QPushButton, QWidget, QLayout,
                             QRadioButton, QLineEdit, QTextEdit, QListWidget)

target = sys.argv[1]
clicks = int(sys.argv[2]) if len(sys.argv) > 2 else 30
report = {'reached_exec': False}


def describe():
    app = QApplication.instance()
    wins = [w for w in app.topLevelWidgets() if w.isWindow() and not w.isHidden()]
    report['windows'] = [{'title': w.windowTitle(), 'w': w.width(), 'h': w.height(),
                          'layout': type(w.layout()).__name__ if w.layout() else None} for w in wins]
    root = wins[0] if wins else None
    if root is None:
        return
    labels = root.findChildren(QLabel)
    buttons = root.findChildren(QPushButton)
    report['labels'] = [l.text() for l in labels]
    report['buttons'] = [b.text() for b in buttons]
    report['radios'] = [r.text() for r in root.findChildren(QRadioButton)]
    report['lineedits'] = len(root.findChildren(QLineEdit))
    report['textedits'] = len(root.findChildren(QTextEdit))
    report['lists'] = len(root.findChildren(QListWidget))
    report['layouts'] = sorted({type(x).__name__ for x in root.findChildren(QLayout)})
    report['in_layout'] = all(l.parentWidget() is not None for l in labels + buttons)
    # нажимаем каждую кнопку много раз и смотрим, как меняются надписи
    after = []
    errors = []
    old_hook = sys.excepthook
    sys.excepthook = lambda t, v, tb: errors.append(f'{t.__name__}: {v}')
    if buttons:
        btn = buttons[0]
        for _ in range(clicks):
            btn.click()
            app.processEvents()
            after.append([l.text() for l in labels])
    sys.excepthook = old_hook
    report['after_clicks'] = after
    report['click_errors'] = errors[:3]


def fake_exec(*a, **k):
    report['reached_exec'] = True
    QApplication.processEvents()
    describe()
    return 0


QApplication.exec_ = fake_exec
QApplication.exec = fake_exec

try:
    runpy.run_path(target, run_name='__main__')
except SystemExit:
    pass
except Exception as e:  # noqa: BLE001
    report['crash'] = f'{type(e).__name__}: {e}'
print('@@PROBE@@' + json.dumps(report, ensure_ascii=False))
