# import json
# import random
# import time
# from abc import ABC, abstractmethod
# from typing import List


# #  ------
# #   Утилиты
# #  -------


# def clampy(v, a=0, b = 9999):
#     """Удобная функция для ограничений значений"""
#     return max(a, min(b,v))


# def read_int(promt:str, min_val: int = None, max_val: int = None) -> int:
#     """Читает int  из ввода с защитой"""

#     while True:
#         try:
#             s = input(promt)
#             val = int(s)
#             if (min_val is not None and val< min_val) or (max_val is not None and val > max_val):
#                 print(f"Введите число между {min_val} и {max_val}")    
#                 continue
#             return val
#         except ValueError:
#             print(f"Ошибка. Введите целое число")



# #   -------
# #   Классы предметов
# #   -------
  

# class Item:
#     """Базовые предметы"""
#     def __init__(self, name: str, description: str = "", weight: float = 0.0, value: int = 0):
#         self.name = name
#         self.description = description
#         self.weight = float(weight)
#         self.value = int(value)

#     def use(self, user, target= None):
#         """Что происходит при использование предмета. Переопределяется"""
#         print(f"{self.name} нельзя так использовать")


#         def to_dict(self):
#             return {"type": self~.__name__, "name": self.name, "description", "weight": self.weight, "value": self.value}

#     @classmethod
#     def from_dict(cls, d):
#         t = d.get("type", "item")
#         if t =="Weapon":
#             return Weapon(d["name"], d.get("attack", 0),
#                           description = d.get("description", ""),
#                           value = d.get("value", 0))
#         if t == "Consumtable":
#             return Comsumtable(d["name"], d.get("heal", 0),
#                                description = d.get("description", ""),
#                                value = d.get("value", 0))
#         return Item(d["name"], d.get("description", ""), d.get("weight", 0.0),
#                     d.get("value", 0))
    

# class Weapon (Item):
#     """Оружие увеличивает урон при атаке"""
#     def __init__(self, name,attackt: int, description: str, value: int = 0):

#         super().__init__(name, description, weight = 1.0 , value = value)
#         self.attack = int(attackt)

        
#     def to_dict(self):
#         d = super().to_dict()
#         d["attack"] = self.attack
#         return d
    
#     def __str__(self):
#         return f"Weapon ({self.name}, atk={self.attack})"
    

# class Consumtable(Item):
#     """Сьедобный предмет восстанавливает HP"""
#     def __init__(self, name: str, heal:int, description: str = "", value: int = 0):
#         super().__init__(name, description, weight = 0.2, value = value)
#         self.heal = heal

#     def use(self, user, target = None):
#         healed = user.heal(self.heal)
#         print(f"{user.name} использовал {self.name} и восстановил {healed} HP")

#     def to_dict(self):
#         d = super().to_dict()
#         d["heal"]= self.heal
#         return d
    
#     def __str__(self):
#         return f"Consumtable({self.name}, heal = {self.heal})"
    

# #   ____    
# #
# #
    



        