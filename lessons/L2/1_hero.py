# 🔴 Задание 1. Наследование — пишешь РУКАМИ, без нейросети.
# Методичка: L2_методичка.html, раздел «Часть 1».
#
# Суперкласс Unit (любой персонаж игры):
#   - __init__(self, name, hp): поля name и hp;
#   - info(self) — ВОЗВРАЩАЕТ строку вроде "Гоблин: 30 hp";
#   - take_damage(self, damage) — уменьшает hp на damage.
#
# Наследник Hero(Unit) (персонаж, которым управляет игрок):
#   - __init__(self, name, hp, weapon): name и hp — через super().__init__(...), weapon — сам;
#   - attack(self) — ВОЗВРАЩАЕТ строку вроде "Neo атакует: катана".
#
# ⭐ Бонус 1: Hero.info(self) — своя версия info, которая показывает ещё и оружие
#            (подсказка: super().info() отдаёт строку родителя).
# ⭐ Бонус 2: в take_damage здоровье не уходит ниже 0.
#
# Проверка: в терминале  python check.py L2

# ↓↓↓ твой код здесь ↓↓↓



# ↓↓↓ проверка «на глаз» — запусти файл (▶) ↓↓↓
if __name__ == '__main__':
    goblin = Unit('Гоблин', 30)
    hero = Hero('Neo', 100, 'катана')
    print(goblin.info())
    print(hero.info())          # info у героя есть, хотя в Hero ты его не писал (пока)
    print(hero.attack())
    goblin.take_damage(12)
    print(goblin.info())        # Гоблин: 18 hp
