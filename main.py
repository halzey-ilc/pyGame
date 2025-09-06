"""
rpg_game.py — текстовая консольная RPG игра (учебный проект)
Использует: OOP (абстракция, наследование, полиморфизм, инкапсуляция),
работу с файлами (save/load JSON), try/except, *args/**kwargs, lambda,
и другие темы курса.

Автор: учебный материал
"""

import json
import random
import time
from abc import ABC, abstractmethod
from typing import List

# -------------------------
#       УТИЛИТЫ
# -------------------------

def clamp(v, a=0, b=9999):
    """Удобная функция для ограничения значений."""
    return max(a, min(b, v))

def read_int(prompt: str, min_val: int = None, max_val: int = None) -> int:
    """Читает int из ввода с защитой."""
    while True:
        try:
            s = input(prompt)
            val = int(s)
            if (min_val is not None and val < min_val) or (max_val is not None and val > max_val):
                print(f"Введите число между {min_val} и {max_val}.")
                continue
            return val
        except ValueError:
            print("Ошибка: введите целое число.")


# -------------------------
#     КЛАССЫ ПРЕДМЕТОВ
# -------------------------

class Item:
    """Базовый предмет."""
    def __init__(self, name: str, description: str = "", weight: float = 0.0, value: int = 0):
        self.name = name
        self.description = description
        self.weight = float(weight)
        self.value = int(value)

    def use(self, user, target=None):
        """Что происходит при использовании предмета. Переопределяется."""
        print(f"{self.name} нельзя использовать прямо так.")

    def to_dict(self):
        return {"type": self.__class__.__name__, "name": self.name, "description": self.description,
                "weight": self.weight, "value": self.value}

    @classmethod
    def from_dict(cls, d):
        t = d.get("type", "Item")
        if t == "Weapon":
            return Weapon(d["name"], d.get("attack", 0), description=d.get("description",""), value=d.get("value",0))
        if t == "Consumable":
            return Consumable(d["name"], d.get("heal",0), description=d.get("description",""), value=d.get("value",0))
        # default
        return Item(d["name"], d.get("description",""), d.get("weight",0.0), d.get("value",0))


class Weapon(Item):
    """Оружие, увеличивает урон при атаке."""
    def __init__(self, name: str, attack: int, description: str = "", value: int = 0):
        super().__init__(name, description, weight=1.0, value=value)
        self.attack = int(attack)

    def to_dict(self):
        d = super().to_dict()
        d["attack"] = self.attack
        return d

    def __str__(self):
        return f"Weapon({self.name}, atk={self.attack})"


class Consumable(Item):
    """Съедобный предмет, восстанавливает HP."""
    def __init__(self, name: str, heal: int, description: str = "", value: int = 0):
        super().__init__(name, description, weight=0.2, value=value)
        self.heal = int(heal)

    def use(self, user, target=None):
        # target игнорируется — применяется к пользователю
        healed = user.heal(self.heal)
        print(f"{user.name} использовал {self.name} и восстановил {healed} HP.")

    def to_dict(self):
        d = super().to_dict()
        d["heal"] = self.heal
        return d

    def __str__(self):
        return f"Consumable({self.name}, heal={self.heal})"


# -------------------------
#    АБСТРАКТНЫЙ CHARACTER
# -------------------------

class Character(ABC):
    """Абстрактный базовый класс для Player и Enemy."""
    def __init__(self, name: str, max_hp: int = 100, attack: int = 10, defense: int = 5):
        self.name = name
        # Приватные поля (инкапсуляция)
        self.__max_hp = clamp(int(max_hp), 1, 9999)
        self.__hp = int(self.__max_hp)
        self.attack = int(attack)
        self.defense = int(defense)

    @property
    def hp(self):
        return self.__hp

    @hp.setter
    def hp(self, value):
        self.__hp = clamp(int(value), 0, self.__max_hp)

    @property
    def max_hp(self):
        return self.__max_hp

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, dmg: int) -> int:
        """Применяет урон после защиты; возвращает реальный урон."""
        real = max(0, int(dmg) - self.defense)
        self.hp = self.hp - real
        return real

    @abstractmethod
    def attack_target(self, target):
        """Атаковать цель (разная логика для игрока и врага)."""
        pass

    def heal(self, amount: int) -> int:
        """Восстановление HP (возвращает фактическое восстановление)."""
        before = self.hp
        self.hp = self.hp + int(amount)
        return self.hp - before

    def status_line(self):
        """Строка статуса (для UI)."""
        return f"{self.name}: {self.hp}/{self.max_hp} HP  ATK:{self.attack} DEF:{self.defense}"


# -------------------------
#         PLAYER
# -------------------------

class Player(Character):
    def __init__(self, name: str, max_hp: int = 100, attack: int = 12, defense: int = 6):
        super().__init__(name, max_hp, attack, defense)
        self.level = 1
        self.xp = 0
        self.inventory: List[Item] = []
        self.gold = 0
        self.equipped: Weapon = None  # может быть объект Weapon

    # управление инвентарём
    def add_item(self, item: Item):
        self.inventory.append(item)
        print(f"{item.name} добавлен в инвентарь.")

    def remove_item(self, item: Item):
        if item in self.inventory:
            self.inventory.remove(item)

    def use_item(self, idx: int):
        try:
            item = self.inventory[idx]
        except IndexError:
            print("Нет такого предмета в инвентаре.")
            return
        if isinstance(item, Consumable):
            item.use(self)
            # расходуем после использования
            self.inventory.pop(idx)
        else:
            print("Этот предмет нельзя 'использовать' здесь.")

    def equip(self, idx: int):
        try:
            item = self.inventory[idx]
        except IndexError:
            print("Нет такого предмета.")
            return
        if isinstance(item, Weapon):
            self.equipped = item
            print(f"{self.name} экипировал {item.name} (ATK +{item.attack}).")
        else:
            print("Это не оружие.")

    def attack_target(self, target):
        """Игрок наносит урон: базовый + оружие + рандом."""
        base = self.attack
        weapon_bonus = self.equipped.attack if self.equipped else 0
        # шанс критического удара
        crit = 1
        if random.random() < 0.1:  # 10% crit
            crit = 2
        raw = int((base + weapon_bonus) * crit + random.randint(0, 3))
        real = target.take_damage(raw)
        if crit > 1:
            print(f"Критический удар! {self.name} нанес {real} урона ({raw} до защиты) по {target.name}.")
        else:
            print(f"{self.name} атакует {target.name} и наносит {real} урона ({raw} до защиты).")
        return real

    def gain_xp(self, amount: int):
        self.xp += int(amount)
        print(f"+{amount} XP")
        # простой механизм апа уровня
        while self.xp >= 100:
            self.xp -= 100
            self.level_up()

    def level_up(self):
        self.level += 1
        self._level_up_benefits()
        print(f"Поздравляем! {self.name} достиг уровня {self.level}!")

    def _level_up_benefits(self):
        # небольшие бонусы при повышении уровня
        self.attack += 2
        self.defense += 1
        self._increase_max_hp(10)
        self.heal(10)

    def _increase_max_hp(self, amount):
        # прямой доступ к приватному полю родителя невозможен,
        # поэтому используем "магический" приём — через __dict__
        # (в реальном коде лучше сделать защищённый метод у Character)
        # Но чтобы оставить инкапсуляцию корректной, мы сделаем так:
        old = self.max_hp
        # hack: изменить _Character__max_hp если имя mangled
        mangled = f"_{Character.__name__}__max_hp"
        if mangled in self.__dict__:
            self.__dict__[mangled] = clamp(self.__dict__[mangled] + int(amount), 1, 9999)
        else:
            # fallback:
            pass
        print(f"Max HP: {old} -> {self.max_hp}")

    # сохранение/загрузка игрока в словарь (для JSON)
    def to_dict(self):
        return {
            "name": self.name, "max_hp": self.max_hp, "hp": self.hp,
            "attack": self.attack, "defense": self.defense,
            "level": self.level, "xp": self.xp, "gold": self.gold,
            "inventory": [it.to_dict() for it in self.inventory],
            "equipped": self.equipped.to_dict() if self.equipped else None
        }

    @classmethod
    def from_dict(cls, d):
        p = cls(d.get("name","Hero"), d.get("max_hp",100), d.get("attack",12), d.get("defense",6))
        # restore hp
        p.hp = d.get("hp", p.max_hp)
        p.level = d.get("level",1)
        p.xp = d.get("xp",0)
        p.gold = d.get("gold",0)
        inv = d.get("inventory", [])
        p.inventory = [Item.from_dict(it) for it in inv]
        if d.get("equipped"):
            p.equipped = Item.from_dict(d["equipped"])
        return p


# -------------------------
#         ENEMY
# -------------------------

class Enemy(Character):
    """Враги с простыми шаблонами поведения."""
    def __init__(self, name: str, max_hp: int, attack: int, defense: int, xp_reward: int = 20, gold: int = 5):
        super().__init__(name, max_hp, attack, defense)
        self.xp_reward = xp_reward
        self.gold = gold

    def attack_target(self, target):
        # враг атакует с небольшой вариативностью
        raw = int(self.attack + random.randint(0, 4))
        real = target.take_damage(raw)
        print(f"{self.name} атакует {target.name} и наносит {real} урона.")
        return real

    def to_dict(self):
        return {"name": self.name, "hp": self.hp, "max_hp": self.max_hp, "attack": self.attack, "defense": self.defense}


# -------------------------
#      БОЕВАЯ СИСТЕМА
# -------------------------

def battle(player: Player, enemy: Enemy):
    """Пошаговая битва. Возвращает True, если игрок победил."""
    print("\n=== Начало боя ===")
    print(player.status_line())
    print(enemy.status_line())
    turn = 0
    while player.is_alive() and enemy.is_alive():
        turn += 1
        print(f"\n-- Ход {turn} --")
        # игрок ходит
        print("Ваши действия: 1) Атаковать  2) Использовать предмет  3) Сменить оружие  4) Бежать")
        choice = input("Выберите действие (1-4): ").strip()
        if choice == "1":
            player.attack_target(enemy)
        elif choice == "2":
            if not player.inventory:
                print("Инвентарь пуст.")
            else:
                print("Инвентарь:")
                for i, it in enumerate(player.inventory):
                    print(f"{i}) {it.name} - {it.description}")
                idx = read_int("Выберите индекс предмета: ", 0, len(player.inventory)-1)
                player.use_item(idx)
        elif choice == "3":
            if not player.inventory:
                print("Инвентарь пуст.")
            else:
                for i, it in enumerate(player.inventory):
                    print(f"{i}) {it.name} ({it.__class__.__name__})")
                idx = read_int("Выберите индекс оружия для экипировки: ", 0, len(player.inventory)-1)
                player.equip(idx)
        elif choice == "4":
            # шанс спасения по уровню
            if random.random() < 0.5:
                print("Вы успешно убежали!")
                return False
            else:
                print("Не удалось убежать!")
        else:
            print("Неверная команда, пропускаете ход.")

        time.sleep(0.3)
        # враг ходит если жив
        if enemy.is_alive():
            enemy.attack_target(player)
        print("\nСтатус:")
        print(player.status_line())
        print(enemy.status_line())
    # итог боя
    if player.is_alive():
        print(f"\nВы победили {enemy.name}!")
        player.gain_xp(enemy.xp_reward)
        player.gold += enemy.gold
        # возможность дропа
        if random.random() < 0.5:
            # создаём случайный лут
            drop = random.choice([
                Consumable("Малое зелье", heal=20, description="Восстановит немного HP", value=10),
                Weapon("Колючий меч", attack=3, description="Слабое оружие", value=10)
            ])
            player.add_item(drop)
            print(f"Вы получили лут: {drop.name}")
        return True
    else:
        print("\nВы проиграли...")
        return False


# -------------------------
#      МЕНЮ И МИР ИГРЫ
# -------------------------

def create_starting_player():
    """Короткая логика создания игрока."""
    print("Создание персонажа")
    name = input("Введите имя героя: ").strip()
    if not name:
        name = "Герой"
    p = Player(name)
    # стартовые предметы
    p.add_item(Consumable("Малое зелье", heal=20, description="Восстановит 20 HP", value=10))
    p.add_item(Weapon("Деревянный меч", attack=2, description="Простейшее оружие", value=5))
    return p

def save_game(player: Player, filename="save.json"):
    try:
        d = player.to_dict()
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
        print(f"Игра сохранена в {filename}.")
    except Exception as e:
        print("Ошибка сохранения:", e)

def load_game(filename="save.json") -> Player:
    try:
        with open(filename, "r", encoding="utf-8") as f:
            d = json.load(f)
        p = Player.from_dict(d)
        print(f"Игра загружена. Привет, {p.name}!")
        return p
    except FileNotFoundError:
        print("Файл сохранения не найден.")
        raise
    except Exception as e:
        print("Ошибка загрузки:", e)
        raise

def town_events(player: Player):
    """Простейшие события в локации 'город'."""
    print("\nВы в городе. Что хотели бы сделать?")
    print("1) Торговать (купить/продать)  2) Пообщаться  3) Выйти на охоту (сражения)")
    choice = input("Выберите: ").strip()
    if choice == "1":
        # простой магазин
        shop_items = [Consumable("Малое зелье", heal=20, value=10),
                      Weapon("Короткий клинок", attack=4, value=25)]
        print("В магазине есть:")
        for i, it in enumerate(shop_items):
            print(f"{i}) {it.name} - {it.description} (Цена: {it.value} золота)")
        sel = read_int("Выберите индекс для покупки (или -1): ", -1, len(shop_items)-1)
        if sel == -1:
            return
        item = shop_items[sel]
        if player.gold >= item.value:
            player.gold -= item.value
            player.add_item(item)
            print("Покупка успешна.")
        else:
            print("Недостаточно золота.")
    elif choice == "2":
        print("Вы разговариваете с местными. Ничего особенного.")
    elif choice == "3":
        # начать случайный бой
        enemy = random.choice([
            Enemy("Скелет", 30, 6, 1, xp_reward=30, gold=5),
            Enemy("Волк", 40, 8, 2, xp_reward=40, gold=8),
            Enemy("Бандит", 50, 10, 3, xp_reward=50, gold=12)
        ])
        battle(player, enemy)
    else:
        print("Неверная опция.")

def show_status(player: Player):
    print("\n=== Статус героя ===")
    print(player.status_line())
    print(f"Уровень: {player.level}  XP: {player.xp}/100  Золото: {player.gold}")
    if player.equipped:
        print("Экипировано:", player.equipped.name)
    print("Инвентарь:")
    # сортируем инвентарь по value (lambda)
    inv_sorted = sorted(player.inventory, key=lambda i: i.value, reverse=True)
    for i, it in enumerate(inv_sorted):
        print(f" - {it.name} ({it.__class__.__name__})  Цена:{it.value}")

# -------------------------
#      ГЛАВНЫЙ ЦИКЛ
# -------------------------

def main_loop():
    print("=== Текстовая RPG — учебный проект ===")
    print("1) Новая игра  2) Загрузить  3) Выход")
    choice = input("Выберите: ").strip()
    if choice == "1":
        player = create_starting_player()
    elif choice == "2":
        try:
            player = load_game()
        except Exception:
            print("Создаём нового героя.")
            player = create_starting_player()
    else:
        print("Пока!")
        return

    # основной игровой цикл
    while True:
        print("\n=== Главное меню ===")
        print("1) Исследовать (случайное событие)")
        print("2) Город")
        print("3) Статус/Инвентарь")
        print("4) Сохранить игру")
        print("5) Выйти и сохранить")
        cmd = input("Выберите действие (1-5): ").strip()
        if cmd == "1":
            # случайное событие: битва или сундук
            r = random.random()
            if r < 0.6:
                enemy = random.choice([
                    Enemy("Скелет", 30, 6, 1, xp_reward=30, gold=5),
                    Enemy("Волк", 40, 8, 2, xp_reward=40, gold=8),
                    Enemy("Бандит", 50, 10, 3, xp_reward=50, gold=12)
                ])
                battle(player, enemy)
            else:
                # сундук
                print("Вы нашли сундук!")
                if random.random() < 0.7:
                    item = Consumable("Малое зелье", heal=20, description="Восстановит HP", value=10)
                else:
                    item = Weapon("Железный меч", attack=5, description="Редкое оружие", value=30)
                player.add_item(item)
        elif cmd == "2":
            town_events(player)
        elif cmd == "3":
            show_status(player)
            # интерактив с инвентарём
            print("Действия с инвентарём: 1) Использовать  2) Экипировать  3) Продать")
            c = input("Выберите (или Enter чтобы вернуться): ").strip()
            if c == "1":
                if not player.inventory:
                    print("Инвентарь пуст.")
                else:
                    for i, it in enumerate(player.inventory):
                        print(f"{i}) {it.name} ({it.__class__.__name__})")
                    idx = read_int("Индекс предмета: ", 0, len(player.inventory)-1)
                    player.use_item(idx)
            elif c == "2":
                if not player.inventory:
                    print("Инвентарь пуст.")
                else:
                    for i, it in enumerate(player.inventory):
                        print(f"{i}) {it.name} ({it.__class__.__name__})")
                    idx = read_int("Индекс предмета для экипировки: ", 0, len(player.inventory)-1)
                    player.equip(idx)
            elif c == "3":
                if not player.inventory:
                    print("Инвентарь пуст.")
                else:
                    for i, it in enumerate(player.inventory):
                        print(f"{i}) {it.name} (Цена: {it.value})")
                    idx = read_int("Индекс предмета для продажи: ", 0, len(player.inventory)-1)
                    sold = player.inventory.pop(idx)
                    player.gold += sold.value
                    print(f"Вы продали {sold.name} за {sold.value} золота.")
        elif cmd == "4":
            save_game(player)
        elif cmd == "5":
            save_game(player)
            print("До встречи!")
            break
        else:
            print("Неверная команда.")

if __name__ == "__main__":
    main_loop()
