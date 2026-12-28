import pygame
import pygame_gui
import json
import os
from machines_data import MACHINE_CATALOG, get_by_id

pygame.init()
try:
    pygame.mixer.init()
except Exception:
    pass

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Часовая компания")
clock = pygame.time.Clock()

FONT_SM = pygame.font.SysFont("Arial", 13, bold=True)
FONT_MD = pygame.font.SysFont("Arial", 15, bold=True)
FONT_LG = pygame.font.SysFont("Arial", 20, bold=True)
FONT_XL = pygame.font.SysFont("Arial", 26, bold=True)

SETTINGS_FILE = "settings.json"
SAVES_FILE = "saves.json"
BG_PATH = "background.jpeg"

BASE_DAY_SECONDS = 5.0
TIME_SCALES = [1, 5, 25]

settings = {"language": "ru", "volume": 100, "brightness": 100}

DIFFICULTIES = ["Лёгкая", "Обычная", "Сложная", "Эксперт"]
MODES = ["Хардкор", "Обычный", "Песочница"]
START_MONEY = {"Лёгкая": 50000, "Обычная": 30000, "Сложная": 15000, "Эксперт": 8000}
START_CREDIT = {"Лёгкая": 0, "Обычная": 0, "Сложная": 20000, "Эксперт": 40000}

# --- Механизмы ---
MECH_TYPES = ["Механический", "Электронный"]
MECH_SIZES = ["20 мм", "26 мм", "32 мм", "40 мм"]
MECH_GRADES = [
    {"name": "Базовая (3 стрелки)", "base_cost": 80000, "prestige": 1, "prod_cost": 1500, "base_days": 180},
    {"name": "С датой", "base_cost": 150000, "prestige": 2, "prod_cost": 2800, "base_days": 365},
    {"name": "Хронограф", "base_cost": 260000, "prestige": 4, "prod_cost": 5500, "base_days": 730},
    {"name": "Турбийон / Люкс", "base_cost": 600000, "prestige": 8, "prod_cost": 14000, "base_days": 1460},
]
MECH_TYPE_MULT = {"Механический": 1.0, "Электронный": 0.75}
MECH_SIZE_MULT = {"20 мм": 0.9, "26 мм": 1.0, "32 мм": 1.15, "40 мм": 1.35}
MECH_TYPE_TIME_MULT = {"Механический": 1.0, "Электронный": 0.6}
MECH_SIZE_TIME_MULT = {"20 мм": 1.2, "26 мм": 1.0, "32 мм": 1.05, "40 мм": 1.15}

LICENSE_MARKET = [
    {"id": "lic_raketa", "name": "Ракета 2609", "firm": "Петродворцовый завод", "type": "Механический", "size": "26 мм", "grade": "Базовая (3 стрелки)", "price": 110000, "prestige": 1, "prod_cost": 1400},
    {"id": "lic_vostok", "name": "Восток 2414", "firm": "Чистопольский завод", "type": "Механический", "size": "26 мм", "grade": "С датой", "price": 190000, "prestige": 2, "prod_cost": 2500},
    {"id": "lic_miyota", "name": "Миёта 2035", "firm": "Киото Корп", "type": "Электронный", "size": "20 мм", "grade": "С датой", "price": 240000, "prestige": 3, "prod_cost": 1200},
    {"id": "lic_eta", "name": "ЕТА 2824", "firm": "Швейцарский Альянс", "type": "Механический", "size": "26 мм", "grade": "Хронограф", "price": 720000, "prestige": 5, "prod_cost": 6500},
    {"id": "lic_poljot", "name": "Полёт 2612", "firm": "Первый Московский завод", "type": "Механический", "size": "32 мм", "grade": "Хронограф", "price": 380000, "prestige": 3, "prod_cost": 4200},
    {"id": "lic_luch", "name": "Луч 1801", "firm": "Минский часовой завод", "type": "Электронный", "size": "20 мм", "grade": "Базовая (3 стрелки)", "price": 95000, "prestige": 1, "prod_cost": 800},
    {"id": "lic_slava", "name": "Слава 2427", "firm": "Второй Московский завод", "type": "Механический", "size": "26 мм", "grade": "С датой", "price": 160000, "prestige": 2, "prod_cost": 2100},
    {"id": "lic_zaria", "name": "Заря 2009", "firm": "Пензенский часовой завод", "type": "Механический", "size": "20 мм", "grade": "Базовая (3 стрелки)", "price": 120000, "prestige": 1, "prod_cost": 1350},
    {"id": "lic_seiko", "name": "Сейко NH35", "firm": "Токийская Корпорация", "type": "Механический", "size": "32 мм", "grade": "С датой", "price": 310000, "prestige": 3, "prod_cost": 3100},
    {"id": "lic_ronda", "name": "Ронда 515", "firm": "Ронда АГ (Швейцария)", "type": "Электронный", "size": "26 мм", "grade": "Хронограф", "price": 420000, "prestige": 4, "prod_cost": 2200},
    {"id": "lic_orient", "name": "Ориент F6722", "firm": "Токийская Корпорация", "type": "Механический", "size": "26 мм", "grade": "С датой", "price": 210000, "prestige": 2, "prod_cost": 2300},
    {"id": "lic_casio", "name": "Касио 1330", "firm": "Электронный гигант", "type": "Электронный", "size": "26 мм", "grade": "Базовая (3 стрелки)", "price": 85000, "prestige": 1, "prod_cost": 650},
    {"id": "lic_chronoswiss", "name": "Хроносвисс 777", "firm": "Люцерн", "type": "Механический", "size": "40 мм", "grade": "Хронограф", "price": 890000, "prestige": 6, "prod_cost": 8500},
    {"id": "lic_glashutte", "name": "Гласхютте 49", "firm": "Саксонская мануфактура", "type": "Механический", "size": "40 мм", "grade": "Турбийон / Люкс", "price": 1450000, "prestige": 9, "prod_cost": 16000},
]

# --- Корпуса ---
CASE_SHAPES = ["Круглый", "Подушка", "Бочка", "Прямоугольный", "Октогон"]
CASE_MATERIALS = ["Латунь с покрытием", "Сталь 316L", "Титановый сплав", "Керамика / Карбон", "Золото 585", "Платина"]
CASE_WATERS = ["3 ATM (30 м)", "5 ATM (50 м)", "10 ATM (100 м)", "20 ATM (200 м)"]
CASE_GRADES = [
    {"name": "Базовый (штамповка)", "base_cost": 35000, "prestige": 1, "prod_cost": 700, "base_days": 60},
    {"name": "Спортивный (ЧПУ)", "base_cost": 95000, "prestige": 3, "prod_cost": 2200, "base_days": 150},
    {"name": "Люкс (ручная полировка)", "base_cost": 280000, "prestige": 7, "prod_cost": 8500, "base_days": 420},
]
CASE_SHAPE_COST_MULT = {"Круглый": 1.0, "Подушка": 1.15, "Бочка": 1.25, "Прямоугольный": 1.3, "Октогон": 1.45}
CASE_SHAPE_TIME_MULT = {"Круглый": 1.0, "Подушка": 1.1, "Бочка": 1.2, "Прямоугольный": 1.25, "Октогон": 1.4}
CASE_MAT_COST_MULT = {"Латунь с покрытием": 0.7, "Сталь 316L": 1.0, "Титановый сплав": 1.5, "Керамика / Карбон": 2.0, "Золото 585": 3.2, "Платина": 5.0}
CASE_MAT_TIME_MULT = {"Латунь с покрытием": 0.8, "Сталь 316L": 1.0, "Титановый сплав": 1.3, "Керамика / Карбон": 1.6, "Золото 585": 1.8, "Платина": 2.2}
CASE_MAT_PROD_MULT = {"Латунь с покрытием": 0.45, "Сталь 316L": 1.0, "Титановый сплав": 1.8, "Керамика / Карбон": 2.2, "Золото 585": 6.5, "Платина": 10.0}
CASE_MAT_PRESTIGE_BONUS = {"Латунь с покрытием": 0, "Сталь 316L": 0, "Титановый сплав": 1, "Керамика / Карбон": 1, "Золото 585": 2, "Платина": 3}
CASE_WATER_COST_MULT = {"3 ATM (30 м)": 1.0, "5 ATM (50 м)": 1.1, "10 ATM (100 м)": 1.3, "20 ATM (200 м)": 1.6}
CASE_WATER_TIME_MULT = {"3 ATM (30 м)": 1.0, "5 ATM (50 м)": 1.05, "10 ATM (100 м)": 1.25, "20 ATM (200 м)": 1.5}

CASE_LICENSE_MARKET = [
    {"id": "lic_case_ronda", "name": "Ронда Круглый 36", "firm": "Ронда АГ (Швейцария)", "shape": "Круглый", "material": "Сталь 316L", "water": "5 ATM (50 м)", "grade": "Базовый (штамповка)", "price": 70000, "prestige": 1, "prod_cost": 900},
    {"id": "lic_case_oyster", "name": "Ойстер-стиль 40", "firm": "Женевская мануфактура", "shape": "Круглый", "material": "Сталь 316L", "water": "10 ATM (100 м)", "grade": "Спортивный (ЧПУ)", "price": 180000, "prestige": 3, "prod_cost": 2400},
    {"id": "lic_case_tank", "name": "Танк-прямоугольник", "firm": "Парижский дом", "shape": "Прямоугольный", "material": "Золото 585", "water": "3 ATM (30 м)", "grade": "Люкс (ручная полировка)", "price": 620000, "prestige": 8, "prod_cost": 32000},
    {"id": "lic_case_nautilus", "name": "Спорт-Октогон", "firm": "Женевский ювелир", "shape": "Октогон", "material": "Сталь 316L", "water": "10 ATM (100 м)", "grade": "Спортивный (ЧПУ)", "price": 290000, "prestige": 4, "prod_cost": 3100},
    {"id": "lic_case_vodolaz", "name": "Корпус Водолаз-200", "firm": "Первый Московский завод", "shape": "Круглый", "material": "Сталь 316L", "water": "20 ATM (200 м)", "grade": "Спортивный (ЧПУ)", "price": 240000, "prestige": 3, "prod_cost": 2900},
    {"id": "lic_case_monocoque", "name": "Монокок-Титан", "firm": "Саксонская мануфактура", "shape": "Бочка", "material": "Титановый сплав", "water": "10 ATM (100 м)", "grade": "Спортивный (ЧПУ)", "price": 340000, "prestige": 4, "prod_cost": 4200},
    {"id": "lic_case_ceramic", "name": "Керамик-Дайвер", "firm": "Токийская Корпорация", "shape": "Круглый", "material": "Керамика / Карбон", "water": "20 ATM (200 м)", "grade": "Спортивный (ЧПУ)", "price": 390000, "prestige": 5, "prod_cost": 4800},
    {"id": "lic_case_gold585", "name": "Классик-585", "firm": "Московский ювелирный", "shape": "Круглый", "material": "Золото 585", "water": "3 ATM (30 м)", "grade": "Люкс (ручная полировка)", "price": 550000, "prestige": 7, "prod_cost": 28000},
    {"id": "lic_case_aviator", "name": "Авиатор-Бочка", "firm": "Швейцарский Альянс", "shape": "Бочка", "material": "Сталь 316L", "water": "5 ATM (50 м)", "grade": "Базовый (штамповка)", "price": 110000, "prestige": 2, "prod_cost": 1300},
    {"id": "lic_case_octolux", "name": "Октогон-Люкс", "firm": "Женевский ювелир", "shape": "Октогон", "material": "Сталь 316L", "water": "5 ATM (50 м)", "grade": "Люкс (ручная полировка)", "price": 480000, "prestige": 7, "prod_cost": 9500},
    {"id": "lic_case_carbon", "name": "Карбон-Рейсинг", "firm": "Миланская студия", "shape": "Подушка", "material": "Керамика / Карбон", "water": "10 ATM (100 м)", "grade": "Спортивный (ЧПУ)", "price": 360000, "prestige": 5, "prod_cost": 4600},
    {"id": "lic_case_platinum", "name": "Платина-Ультратон", "firm": "Женевская мануфактура", "shape": "Круглый", "material": "Платина", "water": "3 ATM (30 м)", "grade": "Люкс (ручная полировка)", "price": 1200000, "prestige": 10, "prod_cost": 85000},
]

# --- Циферблаты ---
DIAL_SIZES = ["20 мм", "26 мм", "32 мм", "40 мм"]
DIAL_SIZE_COST = {"20 мм": 1.1, "26 мм": 1.0, "32 мм": 1.05, "40 мм": 1.15}
DIAL_SIZE_TIME = {"20 мм": 1.15, "26 мм": 1.0, "32 мм": 1.05, "40 мм": 1.1}

DIAL_STYLES = ["Классический", "Спортивный", "Скелетон", "Цифровой/Гибрид", "Люкс"]
DIAL_STYLE_COST = {"Классический": 1.0, "Спортивный": 1.1, "Скелетон": 1.35, "Цифровой/Гибрид": 0.9, "Люкс": 1.5}
DIAL_STYLE_TIME = {"Классический": 1.0, "Спортивный": 1.1, "Скелетон": 1.4, "Цифровой/Гибрид": 0.85, "Люкс": 1.5}
DIAL_STYLE_PRESTIGE = {"Классический": 0, "Спортивный": 1, "Скелетон": 2, "Цифровой/Гибрид": 0, "Люкс": 3}

DIAL_MATERIALS = ["Матовая эмаль", "Солнечный луч", "Перламутр", "Карбон", "Люминофор"]
DIAL_MAT_COST = {"Матовая эмаль": 1.0, "Солнечный луч": 1.15, "Перламутр": 1.35, "Карбон": 1.3, "Люминофор": 1.1}
DIAL_MAT_TIME = {"Матовая эмаль": 1.0, "Солнечный луч": 1.1, "Перламутр": 1.3, "Карбон": 1.2, "Люминофор": 1.05}
DIAL_MAT_PROD = {"Матовая эмаль": 0.9, "Солнечный луч": 1.0, "Перламутр": 1.4, "Карбон": 1.3, "Люминофор": 1.1}
DIAL_MAT_PRESTIGE = {"Матовая эмаль": 0, "Солнечный луч": 1, "Перламутр": 2, "Карбон": 1, "Люминофор": 0}

DIAL_GRADES = [
    {"name": "Базовый (3 стрелки)", "base_cost": 45000, "prestige": 1, "prod_cost": 900, "base_days": 45},
    {"name": "С датой", "base_cost": 80000, "prestige": 2, "prod_cost": 1600, "base_days": 90},
    {"name": "Хронограф", "base_cost": 150000, "prestige": 4, "prod_cost": 3200, "base_days": 180},
    {"name": "Люкс (ручная роспись)", "base_cost": 320000, "prestige": 7, "prod_cost": 7000, "base_days": 365},
]

DIAL_LICENSE_MARKET = [
    {"id": "lic_dial_1", "name": "Классика-эмаль 26", "firm": "Петродворцовый завод", "size": "26 мм", "style": "Классический", "material": "Матовая эмаль", "grade": "Базовый (3 стрелки)", "price": 50000, "prestige": 1, "prod_cost": 800},
    {"id": "lic_dial_2", "name": "Спорт-люм 32", "firm": "Токийская Корпорация", "size": "32 мм", "style": "Спортивный", "material": "Люминофор", "grade": "С датой", "price": 130000, "prestige": 3, "prod_cost": 1900},
    {"id": "lic_dial_3", "name": "Перламутр-люкс 26", "firm": "Женевский ювелир", "size": "26 мм", "style": "Люкс", "material": "Перламутр", "grade": "Люкс (ручная роспись)", "price": 380000, "prestige": 6, "prod_cost": 5500},
    {"id": "lic_dial_4", "name": "Скелетон-сталь 40", "firm": "Люцерн", "size": "40 мм", "style": "Скелетон", "material": "Солнечный луч", "grade": "Хронограф", "price": 240000, "prestige": 5, "prod_cost": 4100},
    {"id": "lic_dial_5", "name": "Карбон-рейсинг 40", "firm": "Миланская студия", "size": "40 мм", "style": "Спортивный", "material": "Карбон", "grade": "Хронограф", "price": 210000, "prestige": 4, "prod_cost": 3600},
    {"id": "lic_dial_6", "name": "Гибрид-цифра 20", "firm": "Электронный гигант", "size": "20 мм", "style": "Цифровой/Гибрид", "material": "Матовая эмаль", "grade": "Базовый (3 стрелки)", "price": 65000, "prestige": 1, "prod_cost": 700},
    {"id": "lic_dial_7", "name": "Солнце-классик 32", "firm": "Швейцарский Альянс", "size": "32 мм", "style": "Классический", "material": "Солнечный луч", "grade": "С датой", "price": 145000, "prestige": 3, "prod_cost": 2100},
    {"id": "lic_dial_8", "name": "Платина-гильош 40", "firm": "Саксонская мануфактура", "size": "40 мм", "style": "Люкс", "material": "Солнечный луч", "grade": "Люкс (ручная роспись)", "price": 490000, "prestige": 8, "prod_cost": 9000},
]

# --- Рынки ---
BUYER_MARKETS = [
    {
        "code": "US", "name": "США", "flag": ("#1d4ed8", "#dc2626", "#f8fafc"),
        "market_size": 18500000, "prestige_req": 2, "trend": "+8.4%", "currency": "USD", "tax": "5%",
        "desc": "Масс-маркет и премиум-сети. Высокие объёмы, важен маркетинг.",
        "buyers": [
            {"id": "us_1", "name": "Apex Time Distributors", "city": "Нью-Йорк", "tier": "Дистрибьютор", "demand": 92, "rating": 88, "loyalty": 45, "prestige_req": 2, "order_value": 420000},
            {"id": "us_2", "name": "Liberty Watch Co.", "city": "Чикаго", "tier": "Премиум", "demand": 84, "rating": 91, "loyalty": 35, "prestige_req": 3, "order_value": 580000},
            {"id": "us_3", "name": "Pacific Chrono Retail", "city": "Лос-Анджелес", "tier": "Бутик", "demand": 71, "rating": 82, "loyalty": 28, "prestige_req": 2, "order_value": 340000},
            {"id": "us_4", "name": "Summit Luxury Group", "city": "Майами", "tier": "Люкс", "demand": 55, "rating": 95, "loyalty": 15, "prestige_req": 5, "order_value": 890000},
            {"id": "us_5", "name": "Metro Mall Outlets", "city": "Даллас", "tier": "Масс-маркет", "demand": 96, "rating": 74, "loyalty": 22, "prestige_req": 1, "order_value": 210000},
        ],
        "leaders": [
            ("1", "Hamilton & Co.", 91, 12400000), ("2", "American Chrono Corp", 84, 9800000),
            ("3", "Liberty Horology", 79, 7600000), ("4", "Ваша компания", 0, 0), ("5", "Pacific Time Inc.", 65, 4200000),
        ],
    },
    {
        "code": "CH", "name": "Швейцария", "flag": ("#dc2626", "#ffffff", "#dc2626"),
        "market_size": 12400000, "prestige_req": 5, "trend": "+3.1%", "currency": "CHF", "tax": "8%",
        "desc": "Столица люкса. Требует высокого престижа и безупречного качества.",
        "buyers": [
            {"id": "ch_1", "name": "Aurum Genève", "city": "Женева", "tier": "Люкс", "demand": 58, "rating": 96, "loyalty": 20, "prestige_req": 6, "order_value": 1250000},
            {"id": "ch_2", "name": "Alpenblick Uhren", "city": "Цюрих", "tier": "Премиум", "demand": 74, "rating": 90, "loyalty": 30, "prestige_req": 4, "order_value": 780000},
            {"id": "ch_3", "name": "Lac Léman Boutique", "city": "Лозанна", "tier": "Бутик", "demand": 66, "rating": 87, "loyalty": 25, "prestige_req": 5, "order_value": 920000},
            {"id": "ch_4", "name": "Helvetia Watch House", "city": "Базель", "tier": "Дистрибьютор", "demand": 80, "rating": 84, "loyalty": 35, "prestige_req": 3, "order_value": 640000},
            {"id": "ch_5", "name": "Montre d'Or SA", "city": "Берн", "tier": "Люкс", "demand": 49, "rating": 93, "loyalty": 18, "prestige_req": 7, "order_value": 1480000},
        ],
        "leaders": [
            ("1", "Alpen Chronométrie", 94, 15800000), ("2", "Lac Léman Manufacture", 89, 11900000),
            ("3", "Helvetia Prestige", 82, 8700000), ("4", "Ваша компания", 0, 0), ("5", "Bern Classic SA", 71, 5100000),
        ],
    },
    {
        "code": "RU", "name": "Россия", "flag": ("#ffffff", "#1d4ed8", "#dc2626"),
        "market_size": 6800000, "prestige_req": 1, "trend": "+5.2%", "currency": "RUB", "tax": "0%",
        "desc": "Домашний рынок. Низкий порог входа, стабильный средний сегмент.",
        "buyers": [
            {"id": "ru_1", "name": "Московский Часовой Дом", "city": "Москва", "tier": "Премиум", "demand": 86, "rating": 85, "loyalty": 50, "prestige_req": 1, "order_value": 390000},
            {"id": "ru_2", "name": "Нева Тайм", "city": "Санкт-Петербург", "tier": "Дистрибьютор", "demand": 90, "rating": 81, "loyalty": 42, "prestige_req": 1, "order_value": 310000},
            {"id": "ru_3", "name": "Урал-Хроно", "city": "Екатеринбург", "tier": "Бутик", "demand": 68, "rating": 79, "loyalty": 35, "prestige_req": 2, "order_value": 270000},
            {"id": "ru_4", "name": "Сибирь Таймс", "city": "Новосибирск", "tier": "Масс-маркет", "demand": 94, "rating": 72, "loyalty": 30, "prestige_req": 1, "order_value": 190000},
            {"id": "ru_5", "name": "Империал-Бутик", "city": "Москва", "tier": "Люкс", "demand": 52, "rating": 91, "loyalty": 20, "prestige_req": 4, "order_value": 690000},
        ],
        "leaders": [
            ("1", "Первый Московский Завод", 88, 7200000), ("2", "Петродворцовый Завод", 83, 5900000),
            ("3", "Чистопольский Завод", 76, 4400000), ("4", "Ваша компания", 0, 0), ("5", "Минский Завод", 69, 3100000),
        ],
    },
    {
        "code": "JP", "name": "Япония", "flag": ("#ffffff", "#dc2626", "#ffffff"),
        "market_size": 11200000, "prestige_req": 4, "trend": "+6.7%", "currency": "JPY", "tax": "6%",
        "desc": "Любовь к точности, электронике и скелетонам. Высокие технологии.",
        "buyers": [
            {"id": "jp_1", "name": "Tokyo Chrono Works", "city": "Токио", "tier": "Премиум", "demand": 88, "rating": 92, "loyalty": 35, "prestige_req": 3, "order_value": 620000},
            {"id": "jp_2", "name": "Osaka Precision Retail", "city": "Осака", "tier": "Дистрибьютор", "demand": 91, "rating": 86, "loyalty": 40, "prestige_req": 2, "order_value": 480000},
            {"id": "jp_3", "name": "Kyoto Luxury Boutique", "city": "Киото", "tier": "Люкс", "demand": 60, "rating": 94, "loyalty": 20, "prestige_req": 5, "order_value": 1050000},
            {"id": "jp_4", "name": "Sapporo Time Lab", "city": "Саппоро", "tier": "Бутик", "demand": 70, "rating": 83, "loyalty": 28, "prestige_req": 3, "order_value": 390000},
            {"id": "jp_5", "name": "Nippon Quartz Group", "city": "Нагоя", "tier": "Масс-маркет", "demand": 97, "rating": 78, "loyalty": 32, "prestige_req": 1, "order_value": 260000},
        ],
        "leaders": [
            ("1", "Tokyo Seiko Holdings", 93, 14200000), ("2", "Kyoto Precision", 87, 10800000),
            ("3", "Osaka Micro Corp", 81, 7900000), ("4", "Ваша компания", 0, 0), ("5", "Sapporo Tech", 68, 3600000),
        ],
    },
    {
        "code": "DE", "name": "Германия", "flag": ("#111827", "#dc2626", "#facc15"),
        "market_size": 9600000, "prestige_req": 3, "trend": "+4.5%", "currency": "EUR", "tax": "7%",
        "desc": "Инженерная классика, хронографы и надёжная механика.",
        "buyers": [
            {"id": "de_1", "name": "Berlin Präzision GmbH", "city": "Берлин", "tier": "Премиум", "demand": 82, "rating": 90, "loyalty": 32, "prestige_req": 3, "order_value": 590000},
            {"id": "de_2", "name": "München Uhrenhaus", "city": "Мюнхен", "tier": "Дистрибьютор", "demand": 85, "rating": 85, "loyalty": 38, "prestige_req": 2, "order_value": 470000},
            {"id": "de_3", "name": "Frankfurt Chrono AG", "city": "Франкфурт", "tier": "Бутик", "demand": 72, "rating": 88, "loyalty": 26, "prestige_req": 4, "order_value": 680000},
            {"id": "de_4", "name": "Hamburg Classic", "city": "Гамбург", "tier": "Люкс", "demand": 54, "rating": 92, "loyalty": 18, "prestige_req": 6, "order_value": 1120000},
            {"id": "de_5", "name": "Köln Handels GmbH", "city": "Кёльн", "tier": "Масс-маркет", "demand": 93, "rating": 75, "loyalty": 25, "prestige_req": 1, "order_value": 230000},
        ],
        "leaders": [
            ("1", "Sächsische Manufaktur", 92, 13100000), ("2", "München Werke", 86, 9400000),
            ("3", "Berlin Mechanik", 80, 7100000), ("4", "Ваша компания", 0, 0), ("5", "Hamburg Precision", 66, 3900000),
        ],
    },
    {
        "code": "UK", "name": "Великобритания", "flag": ("#1d4ed8", "#ffffff", "#dc2626"),
        "market_size": 7400000, "prestige_req": 3, "trend": "+2.9%", "currency": "GBP", "tax": "7%",
        "desc": "Наследие, классика, ручная сборка и бутики Лондона.",
        "buyers": [
            {"id": "uk_1", "name": "London Watch Society", "city": "Лондон", "tier": "Люкс", "demand": 61, "rating": 94, "loyalty": 20, "prestige_req": 5, "order_value": 1180000},
            {"id": "uk_2", "name": "Thames Horology Ltd", "city": "Лондон", "tier": "Премиум", "demand": 78, "rating": 88, "loyalty": 30, "prestige_req": 3, "order_value": 610000},
            {"id": "uk_3", "name": "Manchester Time Co.", "city": "Манчестер", "tier": "Дистрибьютор", "demand": 84, "rating": 82, "loyalty": 35, "prestige_req": 2, "order_value": 440000},
            {"id": "uk_4", "name": "Edinburgh Heritage", "city": "Эдинбург", "tier": "Бутик", "demand": 69, "rating": 86, "loyalty": 28, "prestige_req": 4, "order_value": 520000},
            {"id": "uk_5", "name": "Birmingham Outlets", "city": "Бирмингем", "tier": "Масс-маркет", "demand": 92, "rating": 73, "loyalty": 25, "prestige_req": 1, "order_value": 220000},
        ],
        "leaders": [
            ("1", "Royal Chrono Group", 90, 10200000), ("2", "Thames Mechanics", 84, 7700000),
            ("3", "Edinburgh Guild", 78, 5600000), ("4", "Ваша компания", 0, 0), ("5", "Manchester Time", 67, 4100000),
        ],
    },
]
COUNTRY_NAMES = [m["name"] for m in BUYER_MARKETS]

MONTH_NAMES_GEN = ["января", "февраля", "марта", "апреля", "мая", "июня",
                   "июля", "августа", "сентября", "октября", "ноября", "декабря"]

NAV_TABS = ["Производство", "Сборка часов", "Рейтинг компаний", "Рейтинг покупателей",
            "Разработка механизмов", "Разработка циферблатов", "Разработка корпусов"]

TOP_H = 60
NAV_W = 220
RIGHT_W = 180
CONTENT_X = NAV_W + 10
CONTENT_Y = TOP_H + 10
CONTENT_W = WIDTH - CONTENT_X - RIGHT_W - 20
CONTENT_H = HEIGHT - CONTENT_Y - 10
RIGHT_X = CONTENT_X + CONTENT_W + 10

THEME_DICT = {
    "#stat_card": {"colors": {"dark_bg": "#1a2538", "normal_bg": "#1a2538", "normal_border": "#2c3d55"}, "misc": {"shadow_width": 0}},
    "#nav_btn": {"colors": {"normal_bg": "#243449", "hovered_bg": "#31465f", "pressed_bg": "#182432", "normal_border": "#33455e", "hovered_border": "#4a6788", "normal_text": "#c8d6e5", "hovered_text": "#ffffff"}},
    "#nav_btn_active": {"colors": {"normal_bg": "#c8963e", "hovered_bg": "#daa94f", "pressed_bg": "#9a7330", "normal_border": "#e0b555", "normal_text": "#161e2b", "hovered_text": "#161e2b"}},
    "#content_panel": {"colors": {"dark_bg": "#0d1420", "normal_bg": "#0d1420", "normal_border": "#2a3548"}, "misc": {"shadow_width": 0}},
    "#section_card": {"colors": {"dark_bg": "#172233", "normal_bg": "#172233", "normal_border": "#2e3f56"}, "misc": {"shadow_width": 0}},
    "#header": {"colors": {"normal_text": "#e8c070"}},
    "#subheader": {"colors": {"normal_text": "#8ba3c0"}},
    "#label_main": {"colors": {"normal_text": "#dbe7f3"}},
    "#label_dim": {"colors": {"normal_text": "#8ba3c0"}},
    "#btn_primary": {"colors": {"normal_bg": "#c8963e", "hovered_bg": "#daa94f", "pressed_bg": "#9a7330", "normal_text": "#161e2b", "hovered_text": "#161e2b"}},
    "#btn_normal": {"colors": {"normal_bg": "#243449", "hovered_bg": "#31465f", "pressed_bg": "#182432", "normal_text": "#dbe7f3", "hovered_text": "#ffffff"}},
    "#btn_danger": {"colors": {"normal_bg": "#7a2e2e", "hovered_bg": "#9a3e3e", "pressed_bg": "#5a2020", "normal_text": "#f0dada", "hovered_text": "#ffffff"}},
    "#country_pill": {"colors": {"normal_bg": "#1e293b", "hovered_bg": "#334155", "pressed_bg": "#0f172a", "normal_border": "#334155", "normal_text": "#cbd5e1"}},
    "#country_pill_active": {"colors": {"normal_bg": "#2563eb", "hovered_bg": "#3b82f6", "pressed_bg": "#1d4ed8", "normal_border": "#60a5fa", "normal_text": "#ffffff"}},
    "#us_btn": {"colors": {"normal_bg": "#2563eb", "hovered_bg": "#3b82f6", "pressed_bg": "#1e40af", "normal_text": "#ffffff"}},
    "#btn_assemble": {"colors": {"normal_bg": "#16a34a", "hovered_bg": "#22c55e", "pressed_bg": "#15803d", "normal_text": "#ffffff", "hovered_text": "#ffffff"}},
}

# --- Редактор циферблатов ---
CANVAS_X = 40
CANVAS_Y = 100
CANVAS_SIZE = 256
CANVAS_BG = (240, 240, 235)

PAL_X0 = 40
PAL_Y0 = 372
PAL_CELL = 26
PAL_STEP = 30
PAL_COLS = 8

PALETTE_COLORS = [
    (20, 20, 20), (60, 60, 60), (110, 110, 110), (170, 170, 170),
    (230, 230, 225), (255, 255, 255), (170, 30, 30), (210, 110, 30),
    (220, 195, 40), (60, 130, 60), (30, 100, 150), (50, 60, 140),
    (115, 50, 140), (200, 100, 150), (140, 90, 50), (10, 10, 40),
]


def fmt_money(n):
    return f"{int(n):,}".replace(",", " ") + " ₽"


def format_duration(days):
    days = int(days)
    if days >= 365:
        y = days // 365
        rem = days % 365
        m = rem // 30
        return f"{y} г. {m} мес." if m > 0 else f"{y} г."
    elif days >= 30:
        m = days // 30
        d = days % 30
        return f"{m} мес. {d} дн." if d > 0 else f"{m} мес."
    return f"{days} дн."


def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            settings.update(json.load(f))
    apply_volume()


def apply_volume():
    try:
        pygame.mixer.music.set_volume(settings.get("volume", 100) / 100.0)
    except Exception:
        pass


def save_settings():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)
    apply_volume()


def load_saves():
    if os.path.exists(SAVES_FILE):
        with open(SAVES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"slot1": None, "slot2": None, "slot3": None}


def save_to_slot(slot, data):
    saves = load_saves()
    saves[slot] = data
    with open(SAVES_FILE, "w", encoding="utf-8") as f:
        json.dump(saves, f, ensure_ascii=False, indent=2)


def delete_slot(slot):
    saves = load_saves()
    saves[slot] = None
    with open(SAVES_FILE, "w", encoding="utf-8") as f:
        json.dump(saves, f, ensure_ascii=False, indent=2)


def days_in_month(month, year):
    if month in (1, 3, 5, 7, 8, 10, 12):
        return 31
    if month in (4, 6, 9, 11):
        return 30
    if month == 2:
        leap = (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
        return 29 if leap else 28
    return 30


def advance_day(date):
    d, m, y = date["day"], date["month"], date["year"]
    d += 1
    if d > days_in_month(m, y):
        d = 1
        m += 1
        if m > 12:
            m = 1
            y += 1
    date["day"], date["month"], date["year"] = d, m, y


def format_date(date):
    m_idx = max(0, min(11, date["month"] - 1))
    return f"{date['day']} {MONTH_NAMES_GEN[m_idx]} {date['year']} г."


def new_session(difficulty, mode):
    money = START_MONEY[difficulty]
    credit = 0
    credit_left = 0
    if mode == "Хардкор":
        credit = START_CREDIT[difficulty]
        credit_left = credit
        money = max(1000, money // 2)
    elif mode == "Песочница":
        money = 999999999
    return {
        "difficulty": difficulty, "mode": mode,
        "money": money, "credit": credit, "credit_left": credit_left,
        "day": 1, "date": {"day": 1, "month": 1, "year": 2000},
        "machines": [], "mechanisms": [], "mech_dev_projects": [],
        "cases": [], "case_dev_projects": [],
        "dials": [], "dial_dev_projects": [],
        "watches": [], "watch_build_projects": [],
        "country_rep": {c: 0 for c in COUNTRY_NAMES},
        "buyer_progress": {},
        "deal_log": "",
    }


def calc_mech_dev_cost(mtype, msize, mgrade_name):
    grade = next((g for g in MECH_GRADES if g["name"] == mgrade_name), MECH_GRADES[0])
    return int(grade["base_cost"] * MECH_TYPE_MULT.get(mtype, 1.0) * MECH_SIZE_MULT.get(msize, 1.0))


def calc_mech_dev_days(mtype, msize, mgrade_name):
    grade = next((g for g in MECH_GRADES if g["name"] == mgrade_name), MECH_GRADES[0])
    return max(30, int(grade.get("base_days", 180) * MECH_TYPE_TIME_MULT.get(mtype, 1.0) * MECH_SIZE_TIME_MULT.get(msize, 1.0)))


def calc_case_dev_cost(shape, mat, water, grade_name):
    grade = next((g for g in CASE_GRADES if g["name"] == grade_name), CASE_GRADES[0])
    return int(grade["base_cost"] * CASE_SHAPE_COST_MULT.get(shape, 1.0) * CASE_MAT_COST_MULT.get(mat, 1.0) * CASE_WATER_COST_MULT.get(water, 1.0))


def calc_case_dev_days(shape, mat, water, grade_name):
    grade = next((g for g in CASE_GRADES if g["name"] == grade_name), CASE_GRADES[0])
    return max(30, int(grade["base_days"] * CASE_SHAPE_TIME_MULT.get(shape, 1.0) * CASE_MAT_TIME_MULT.get(mat, 1.0) * CASE_WATER_TIME_MULT.get(water, 1.0)))


def calc_dial_dev_cost(size, style, material, grade_name):
    grade = next((g for g in DIAL_GRADES if g["name"] == grade_name), DIAL_GRADES[0])
    return int(grade["base_cost"] * DIAL_SIZE_COST.get(size, 1.0) * DIAL_STYLE_COST.get(style, 1.0) * DIAL_MAT_COST.get(material, 1.0))


def calc_dial_dev_days(size, style, material, grade_name):
    grade = next((g for g in DIAL_GRADES if g["name"] == grade_name), DIAL_GRADES[0])
    return max(20, int(grade["base_days"] * DIAL_SIZE_TIME.get(size, 1.0) * DIAL_STYLE_TIME.get(style, 1.0) * DIAL_MAT_TIME.get(material, 1.0)))


def get_company_prestige(sess):
    if not sess:
        return 0
    p = 0
    for m in sess.get("mechanisms", []):
        p += m.get("prestige", 1)
    for d in sess.get("dials", []):
        p += d.get("prestige", 1)
    for c in sess.get("cases", []):
        p += c.get("prestige", 1)
    for mach in sess.get("machines", []):
        p += max(0, mach.get("level", 1) - 1)
    for w in sess.get("watches", []):
        p += max(0, int(w.get("prestige", 1)) // 2)
    return p


def get_effective_prestige(sess):
    if not sess:
        return 0
    if sess.get("mode") == "Песочница":
        return 999
    return get_company_prestige(sess)


def get_market_by_name(name):
    for m in BUYER_MARKETS:
        if m["name"] == name:
            return m
    return BUYER_MARKETS[0]


def get_machine_speed_mult(sess):
    if not sess:
        return 1.0
    total_level = 0
    for mach in sess.get("machines", []):
        if not mach.get("broken", False):
            total_level += max(1, mach.get("level", 1))
    return 1.0 + total_level * 0.15


def total_watches_on_stock(sess):
    return sum(int(w.get("qty", 0)) for w in sess.get("watches", []))


def consume_watches(sess, need_count):
    stock = sess.get("watches", [])
    available = total_watches_on_stock(sess)
    if available < need_count:
        return False
    remaining = need_count
    for w in stock:
        take = min(remaining, int(w.get("qty", 0)))
        w["qty"] = int(w.get("qty", 0)) - take
        remaining -= take
        if remaining <= 0:
            break
    sess["watches"] = [w for w in stock if int(w.get("qty", 0)) > 0]
    return True


def execute_buyer_deal(country_name, buyer):
    global session
    if not session:
        return False, "Нет активной игры"
    eff_p = get_effective_prestige(session)
    if eff_p < buyer["prestige_req"]:
        return False, f"Нужен престиж компании ≥ {buyer['prestige_req']} (сейчас {get_company_prestige(session)})"
    if session["mode"] != "Песочница":
        need_watches = max(1, int(buyer["order_value"] // 150000))
        if total_watches_on_stock(session) < need_watches:
            return False, f"Нужно {need_watches} готовых часов на складе (есть {total_watches_on_stock(session)})"
        consume_watches(session, need_watches)
    prog = session.setdefault("buyer_progress", {}).setdefault(
        buyer["id"], {"loyalty": buyer["loyalty"], "deals": 0}
    )
    bonus = 1.0 + eff_p * 0.04 + prog["loyalty"] / 250.0
    income = int(buyer["order_value"] * bonus)
    session["money"] += income
    prog["loyalty"] = min(100, prog["loyalty"] + 14)
    prog["deals"] += 1
    rep = session.setdefault("country_rep", {})
    rep[country_name] = min(100, rep.get(country_name, 0) + 6)
    session["deal_log"] = f"Сделка с «{buyer['name']}» ({country_name}): +{fmt_money(income)}"
    return True, session["deal_log"]


def calc_watch_stats(mech, case, dial):
    base_cost = mech.get("prod_cost", 0) + case.get("prod_cost", 0) + dial.get("prod_cost", 0)
    prestige = mech.get("prestige", 1) + case.get("prestige", 1) + dial.get("prestige", 1)
    if mech.get("size") == dial.get("size"):
        prestige += 1
    days = 3 + int((mech.get("prestige", 1) + case.get("prestige", 1) + dial.get("prestige", 1)) * 0.5)
    return base_cost, prestige, max(2, days)


def build_watch_model_name(mech, case, dial):
    return f"{mech['name']} / {case['name']} / {dial['name']}"


def add_watch_to_stock(sess, mech, case, dial, qty=1):
    base_cost, prestige, _ = calc_watch_stats(mech, case, dial)
    name = build_watch_model_name(mech, case, dial)
    for w in sess.get("watches", []):
        if (w.get("mech_id") == mech.get("id") and w.get("case_id") == case.get("id")
                and w.get("dial_id") == dial.get("id")):
            w["qty"] = int(w.get("qty", 0)) + qty
            return w
    entry = {
        "id": f"watch_{len(sess.get('watches', [])) + 1}",
        "name": name,
        "mech_id": mech.get("id"), "case_id": case.get("id"), "dial_id": dial.get("id"),
        "mech_name": mech["name"], "case_name": case["name"], "dial_name": dial["name"],
        "prod_cost": base_cost, "prestige": prestige, "qty": qty,
    }
    sess.setdefault("watches", []).append(entry)
    return entry


load_settings()

try:
    bg_image = pygame.image.load(BG_PATH).convert_alpha()
    bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))
except Exception:
    bg_image = None

ui_manager = pygame_gui.UIManager((WIDTH, HEIGHT))
try:
    ui_manager.get_theme().load_theme_from_dict(THEME_DICT)
except Exception:
    pass

STATE_MENU = "menu"
STATE_SETTINGS = "settings"
STATE_NEW_GAME = "new_game"
STATE_SAVES = "saves"
STATE_GAME = "game"
STATE_SHOP = "shop"
STATE_LICENSE_SHOP = "license_shop"
STATE_CASE_LICENSE_SHOP = "case_license_shop"
STATE_DIAL_LICENSE_SHOP = "dial_license_shop"
STATE_DIAL_EDITOR = "dial_editor"

state = STATE_MENU
session = None
selected_difficulty = DIFFICULTIES[1]
selected_mode = MODES[1]
active_tab = "Производство"

time_paused = False
time_scale_idx = 0
day_progress = 0.0

dev_mech_type = MECH_TYPES[0]
dev_mech_size = MECH_SIZES[1]
dev_mech_grade = MECH_GRADES[0]["name"]
dev_mech_name = ""
license_page = 0
LICENSES_PER_PAGE = 6

dev_case_shape = CASE_SHAPES[0]
dev_case_material = CASE_MATERIALS[1]
dev_case_water = CASE_WATERS[0]
dev_case_grade = CASE_GRADES[0]["name"]
dev_case_name = ""
case_license_page = 0
CASE_LICENSES_PER_PAGE = 6

dev_dial_size = DIAL_SIZES[1]
dev_dial_style = DIAL_STYLES[0]
dev_dial_material = DIAL_MATERIALS[0]
dev_dial_grade = DIAL_GRADES[0]["name"]
dev_dial_name = ""
dial_license_page = 0
DIAL_LICENSES_PER_PAGE = 6

selected_country = "Россия"

dial_canvas = None
dial_brush_color = (20, 20, 20)
dial_brush_size = 4
dial_tool = "brush"
dial_drawing = False
dial_last_pos = None

top_bar_date_lbl = None
top_bar_money_lbl = None
top_bar_mode_lbl = None
dev_active_label = None
dev_owned_label = None
case_active_label = None
case_owned_label = None
dial_active_label = None
dial_owned_label = None
deal_status_label = None

dial_draw_queue = []
dial_image_cache = {}
machine_images = {}

buyer_ui_meta = {}

assemble_mech_idx = 0
assemble_case_idx = 0
assemble_dial_idx = 0


def load_machine_images():
    for m in MACHINE_CATALOG:
        path = m["image"]
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, (96, 96))
                machine_images[m["id"]] = img
            except Exception:
                pass


load_machine_images()


def get_dial_thumb(path, size=48):
    key = (path, size)
    if key in dial_image_cache:
        return dial_image_cache[key]
    if not path or not os.path.exists(path):
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
        img = pygame.transform.smoothscale(img, (size, size))
        dial_image_cache[key] = img
        return img
    except Exception:
        return None


def clear_ui():
    global dial_draw_queue
    for el in list(ui_manager.get_sprite_group().sprites()):
        el.kill()
    dial_draw_queue = []


def lbl(rect, text, oid="#label_main", container=None):
    return pygame_gui.elements.UILabel(relative_rect=rect, text=text, manager=ui_manager, object_id=oid, container=container)


def btn(rect, text, oid="#btn_normal", container=None):
    return pygame_gui.elements.UIButton(relative_rect=rect, text=text, manager=ui_manager, object_id=oid, container=container)


def pnl(rect, oid="#section_card"):
    return pygame_gui.elements.UIPanel(relative_rect=rect, manager=ui_manager, object_id=oid)


def dropdown(opts, sel, rect):
    return pygame_gui.elements.UIDropDownMenu(options_list=opts, starting_option=sel, relative_rect=rect, manager=ui_manager)


def draw_round_rect(surf, color, rect, radius=8, width=0):
    pygame.draw.rect(surf, color, rect, width, border_radius=radius)


def draw_progress_bar(surf, x, y, w, h, value, fg_color, bg_color=(15, 23, 42)):
    draw_round_rect(surf, bg_color, pygame.Rect(x, y, w, h), radius=h // 2)
    val = max(0, min(100, int(value)))
    if val > 0:
        fw = max(4, int(w * val / 100.0))
        draw_round_rect(surf, fg_color, pygame.Rect(x, y, fw, h), radius=h // 2)


def build_menu():
    clear_ui()
    pnl(pygame.Rect(WIDTH // 2 - 320, 80, 640, 100), "#content_panel")
    lbl(pygame.Rect(WIDTH // 2 - 300, 100, 600, 60), "ЧАСОВАЯ КОМПАНИЯ", "#header")
    pnl(pygame.Rect(WIDTH // 2 - 200, 210, 400, 380), "#content_panel")
    items = [("Новая игра", "#btn_primary"), ("Сохранения", "#btn_normal"),
             ("Настройки", "#btn_normal"), ("Выход", "#btn_danger")]
    for i, (t, oid) in enumerate(items):
        btn(pygame.Rect(WIDTH // 2 - 160, 240 + i * 80, 320, 60), t, oid)


def build_settings():
    clear_ui()
    pnl(pygame.Rect(40, 40, WIDTH - 80, HEIGHT - 80), "#content_panel")
    lbl(pygame.Rect(60, 60, 400, 40), "НАСТРОЙКИ", "#header")
    lbl(pygame.Rect(80, 140, 260, 30), "Язык: Русский", "#label_main")
    lbl(pygame.Rect(80, 200, 260, 30), "Громкость", "#label_main")
    pygame_gui.elements.UIHorizontalSlider(relative_rect=pygame.Rect(340, 200, 500, 34), start_value=settings["volume"], value_range=(0, 100), manager=ui_manager)
    lbl(pygame.Rect(80, 260, 260, 30), "Яркость", "#label_main")
    pygame_gui.elements.UIHorizontalSlider(relative_rect=pygame.Rect(340, 260, 500, 34), start_value=settings["brightness"], value_range=(0, 100), manager=ui_manager)
    btn(pygame.Rect(WIDTH - 260, HEIGHT - 100, 200, 50), "Назад", "#btn_normal")


def build_new_game():
    clear_ui()
    pnl(pygame.Rect(40, 40, WIDTH - 80, HEIGHT - 80), "#content_panel")
    lbl(pygame.Rect(60, 60, 500, 40), "СОЗДАНИЕ НОВОЙ ИГРЫ", "#header")
    lbl(pygame.Rect(80, 140, 260, 30), "Сложность", "#label_main")
    dropdown(DIFFICULTIES, selected_difficulty, pygame.Rect(360, 136, 320, 38))
    lbl(pygame.Rect(80, 200, 260, 30), "Режим", "#label_main")
    dropdown(MODES, selected_mode, pygame.Rect(360, 196, 320, 38))
    btn(pygame.Rect(WIDTH // 2 - 160, HEIGHT - 180, 320, 56), "Создать новую игру", "#btn_primary")
    btn(pygame.Rect(WIDTH - 260, HEIGHT - 100, 200, 50), "Назад", "#btn_normal")


def build_saves():
    clear_ui()
    pnl(pygame.Rect(40, 40, WIDTH - 80, HEIGHT - 80), "#content_panel")
    lbl(pygame.Rect(60, 60, 500, 40), "СОХРАНЕНИЯ", "#header")
    saves = load_saves()
    for i, slot in enumerate(["slot1", "slot2", "slot3"]):
        data = saves.get(slot)
        y = 140 + i * 110
        pnl(pygame.Rect(60, y, WIDTH - 120, 90), "#section_card")
        if data:
            d = data.get("date", {"day": 1, "month": 1, "year": 2000})
            text = f"Ячейка {i + 1}:  {format_date(d)}   |   {data['difficulty']} / {data['mode']}   |   {fmt_money(data['money'])}"
            lbl(pygame.Rect(90, y + 18, 900, 30), text, "#label_main")
            watches = total_watches_on_stock(data)
            lbl(pygame.Rect(90, y + 48, 900, 22), f"Часов на складе: {watches}", "#label_dim")
            load_btn = btn(pygame.Rect(WIDTH - 320, y + 22, 220, 44), "Загрузить", "#btn_primary")
            load_btn.slot_name = slot
            del_btn = btn(pygame.Rect(WIDTH - 320 - 150, y + 22, 140, 44), "Удалить", "#btn_danger")
            del_btn.slot_name = slot
        else:
            lbl(pygame.Rect(90, y + 30, 900, 30), f"Ячейка {i + 1}:  пусто", "#label_dim")
    btn(pygame.Rect(WIDTH - 260, HEIGHT - 100, 200, 50), "Назад", "#btn_normal")


def update_top_bar():
    if not session:
        return
    status = "ПАУЗА" if time_paused else f"×{TIME_SCALES[time_scale_idx]}"
    credit_text = f"   |   Кредит: {fmt_money(session['credit_left'])}" if session["credit"] > 0 else ""
    stock_text = f"   |   Склад: {total_watches_on_stock(session)} шт."
    if top_bar_date_lbl:
        top_bar_date_lbl.set_text(f"Дата: {format_date(session['date'])}   |   Скорость: {status}")
    if top_bar_money_lbl:
        top_bar_money_lbl.set_text(f"Деньги: {fmt_money(session['money'])}{credit_text}{stock_text}")
    if top_bar_mode_lbl:
        top_bar_mode_lbl.set_text(f"Сложность: {session['difficulty']}   |   Режим: {session['mode']}")


def update_dev_labels():
    if not session:
        return
    if dev_active_label:
        projects = session.get("mech_dev_projects", [])
        if not projects:
            dev_active_label.set_text("Нет активных разработок.")
        else:
            lines = []
            for p in projects[:3]:
                lines.append(f"• {p['name']}  ({p['type']}, {p['size']}, {p['grade']})  — осталось {p['days_left']} из {p['days_total']} дн.")
            if len(projects) > 3:
                lines.append(f"... и ещё {len(projects) - 3} разработок(и)")
            dev_active_label.set_text("\n".join(lines))
    if dev_owned_label:
        mechs = session.get("mechanisms", [])
        if not mechs:
            dev_owned_label.set_text("Пока нет механизмов. Разработайте свой или купите лицензию.")
        else:
            lines = []
            for m in mechs[:3]:
                lines.append(f"• {m['name']}  ({m['type']}, {m['size']}, {m['grade']})  | себест. {fmt_money(m['prod_cost'])}  | {m['source']}")
            if len(mechs) > 3:
                lines.append(f"... и ещё {len(mechs) - 3} механизм(ов)")
            dev_owned_label.set_text("\n".join(lines))


def update_case_labels():
    if not session:
        return
    if case_active_label:
        projects = session.get("case_dev_projects", [])
        if not projects:
            case_active_label.set_text("Нет активных разработок корпусов.")
        else:
            lines = []
            for p in projects[:3]:
                lines.append(f"• {p['name']}  ({p['shape']}, {p['material']}, {p['water']})  — осталось {p['days_left']} из {p['days_total']} дн.")
            if len(projects) > 3:
                lines.append(f"... и ещё {len(projects) - 3} разработок(и)")
            case_active_label.set_text("\n".join(lines))
    if case_owned_label:
        cases = session.get("cases", [])
        if not cases:
            case_owned_label.set_text("Пока нет корпусов. Разработайте свой или купите лицензию.")
        else:
            lines = []
            for c in cases[:3]:
                lines.append(f"• {c['name']}  ({c['shape']}, {c['material']}, {c['water']})  | себест. {fmt_money(c['prod_cost'])}  | {c['source']}")
            if len(cases) > 3:
                lines.append(f"... и ещё {len(cases) - 3} корпус(ов)")
            case_owned_label.set_text("\n".join(lines))


def update_dial_labels():
    if not session:
        return
    if dial_active_label:
        projects = session.get("dial_dev_projects", [])
        if not projects:
            dial_active_label.set_text("Нет активных разработок циферблатов.")
        else:
            lines = []
            for p in projects[:3]:
                lines.append(f"• {p['name']}  ({p['size']}, {p['style']}, {p['material']}, {p['grade']})  — осталось {p['days_left']} из {p['days_total']} дн.")
            if len(projects) > 3:
                lines.append(f"... и ещё {len(projects) - 3} разработок(и)")
            dial_active_label.set_text("\n".join(lines))
    if dial_owned_label:
        dials = session.get("dials", [])
        if not dials:
            dial_owned_label.set_text("Пока нет циферблатов. Нарисуйте или купите лицензию.")
        else:
            lines = []
            for d in dials[:3]:
                lines.append(f"• {d['name']}  ({d['size']}, {d['style']}, {d['material']}, {d['grade']})  | себест. {fmt_money(d['prod_cost'])}  | {d['source']}")
            if len(dials) > 3:
                lines.append(f"... и ещё {len(dials) - 3} циферблат(ов)")
            dial_owned_label.set_text("\n".join(lines))


def build_game():
    global top_bar_date_lbl, top_bar_money_lbl, top_bar_mode_lbl
    global dev_active_label, dev_owned_label, case_active_label, case_owned_label
    global dial_active_label, dial_owned_label, deal_status_label
    clear_ui()
    top_bar_date_lbl = None
    top_bar_money_lbl = None
    top_bar_mode_lbl = None
    dev_active_label = None
    dev_owned_label = None
    case_active_label = None
    case_owned_label = None
    dial_active_label = None
    dial_owned_label = None
    deal_status_label = None

    top_cards = [(10, 435), (453, 435), (896, 374)]
    for cx, cw in top_cards:
        pnl(pygame.Rect(cx, 8, cw, 44), "#stat_card")
    top_bar_date_lbl = lbl(pygame.Rect(20, 15, 420, 30), "", "#label_main")
    top_bar_money_lbl = lbl(pygame.Rect(463, 15, 420, 30), "", "#label_main")
    top_bar_mode_lbl = lbl(pygame.Rect(906, 15, 360, 30), "", "#label_main")
    update_top_bar()

    for i, t in enumerate(NAV_TABS):
        oid = "#nav_btn_active" if t == active_tab else "#nav_btn"
        btn(pygame.Rect(10, CONTENT_Y + i * 56, NAV_W - 20, 48), t, oid)

    pnl(pygame.Rect(CONTENT_X, CONTENT_Y, CONTENT_W, CONTENT_H), "#content_panel")
    show_tab_content()

    lbl(pygame.Rect(RIGHT_X, CONTENT_Y, RIGHT_W, 24), "Время", "#subheader")
    pause_label = "Продолжить" if time_paused else "Пауза"
    btn(pygame.Rect(RIGHT_X, CONTENT_Y + 30, RIGHT_W, 40), pause_label, "#btn_primary")
    for i, scale in enumerate(TIME_SCALES):
        btn(pygame.Rect(RIGHT_X, CONTENT_Y + 78 + i * 46, RIGHT_W, 40), f"Скорость ×{scale}", "#btn_normal")
    save_y = CONTENT_Y + 78 + 3 * 46 + 10
    for i, slot in enumerate(["slot1", "slot2", "slot3"]):
        b = btn(pygame.Rect(RIGHT_X, save_y + i * 44, RIGHT_W, 38), f"В слот {i + 1}", "#btn_normal")
        b.save_slot = slot
    btn(pygame.Rect(RIGHT_X, HEIGHT - 54, RIGHT_W, 40), "В главное меню", "#btn_normal")


def show_tab_content():
    global dev_active_label, dev_owned_label, case_active_label, case_owned_label
    global dial_active_label, dial_owned_label, deal_status_label, buyer_ui_meta
    cx = CONTENT_X + 15
    cy = CONTENT_Y + 15

    if active_tab == "Производство":
        lbl(pygame.Rect(cx, cy, 400, 28), "Станки компании", "#header")
        btn(pygame.Rect(CONTENT_X + CONTENT_W - 310, cy - 2, 290, 38), "Открыть магазин станков", "#btn_primary")
        if not session["machines"]:
            pnl(pygame.Rect(cx, cy + 50, CONTENT_W - 40, 80), "#section_card")
            lbl(pygame.Rect(cx + 20, cy + 75, 600, 30), "Станков нет. Откройте магазин и купите первый станок.", "#label_dim")
        else:
            for i, mach in enumerate(session["machines"][:7]):
                card_y = cy + 50 + i * 78
                pnl(pygame.Rect(cx, card_y, CONTENT_W - 40, 70), "#section_card")
                info = get_by_id(mach["id"])
                name = info["name"] if info else mach["id"]
                load_pct = int(mach.get("load", 0))
                wear_pct = int(mach.get("wear", 0))
                lvl = mach.get("level", 1)
                broken = mach.get("broken", False)
                status_str = "СЛОМАН" if broken else "Исправен"
                lbl(pygame.Rect(cx + 15, card_y + 8, 400, 22), f"№{i + 1}  {name}", "#label_main")
                lbl(pygame.Rect(cx + 15, card_y + 32, 400, 22), f"Ур.{lvl}  ·  Загрузка: {load_pct}%  ·  Износ: {wear_pct}%  ·  {status_str}", "#label_dim")
                bx = cx + 415
                by = card_y + 17
                btn(pygame.Rect(bx, by, 130, 36), f"Ремонт #{i}", "#btn_normal")
                btn(pygame.Rect(bx + 135, by, 130, 36), f"Обновить #{i}", "#btn_normal")
                btn(pygame.Rect(bx + 270, by, 130, 36), f"Продать #{i}", "#btn_danger")
            if len(session["machines"]) > 7:
                more_y = cy + 50 + 7 * 78
                lbl(pygame.Rect(cx, more_y, 400, 24), f"... и ещё {len(session['machines']) - 7} станк(ов)", "#label_dim")
        speed = get_machine_speed_mult(session)
        lbl(pygame.Rect(cx, CONTENT_Y + CONTENT_H - 40, 600, 24),
            f"Бонус скорости от станков: ×{speed:.2f}", "#subheader")

    elif active_tab == "Сборка часов":
        lbl(pygame.Rect(cx, cy, 500, 28), "СБОРКА ЧАСОВ", "#header")
        lbl(pygame.Rect(cx, cy + 30, 700, 22),
            f"На складе готовых часов: {total_watches_on_stock(session)} шт.", "#subheader")
        mechs = session.get("mechanisms", [])
        cases = session.get("cases", [])
        dials = session.get("dials", [])
        if not mechs or not cases or not dials:
            pnl(pygame.Rect(cx, cy + 60, CONTENT_W - 40, 100), "#section_card")
            lbl(pygame.Rect(cx + 20, cy + 85, CONTENT_W - 80, 60),
                "Для сборки нужны механизм, корпус и циферблат. Разработайте или купите лицензии.", "#label_dim")
        else:
            lbl(pygame.Rect(cx, cy + 58, 200, 24), "Механизм:", "#label_main")
            lbl(pygame.Rect(cx, cy + 96, 200, 24), "Корпус:", "#label_main")
            lbl(pygame.Rect(cx, cy + 134, 200, 24), "Циферблат:", "#label_main")
            mech_names = [f"{m['name']} [{m.get('size','')}]" for m in mechs]
            case_names = [f"{c['name']} [{c.get('shape','')}]" for c in cases]
            dial_names = [f"{d['name']} [{d.get('size','')}]" for d in dials]
            mi = min(assemble_mech_idx, len(mech_names) - 1)
            ci = min(assemble_case_idx, len(case_names) - 1)
            di = min(assemble_dial_idx, len(dial_names) - 1)
            dropdown(mech_names, mech_names[mi], pygame.Rect(cx + 200, cy + 54, 420, 34))
            dropdown(case_names, case_names[ci], pygame.Rect(cx + 200, cy + 92, 420, 34))
            dropdown(dial_names, dial_names[di], pygame.Rect(cx + 200, cy + 130, 420, 34))
            lbl(pygame.Rect(cx, cy + 176, CONTENT_W - 60, 24),
                "Выберите компоненты в выпадающих списках. Сборка спишет себестоимость и создаст часы на складе.", "#label_dim")
            btn(pygame.Rect(cx + CONTENT_W - 340, cy + 206, 310, 44), "Собрать 1 шт.", "#btn_assemble")
            btn(pygame.Rect(cx + CONTENT_W - 660, cy + 206, 300, 44), "Собрать партию (5 шт.)", "#btn_assemble")
        store_y = cy + 270
        lbl(pygame.Rect(cx, store_y, 400, 24), "Склад готовых часов:", "#subheader")
        watches = session.get("watches", [])
        if not watches:
            lbl(pygame.Rect(cx, store_y + 30, 600, 22), "Склад пуст.", "#label_dim")
        else:
            for i, w in enumerate(watches[:6]):
                wy = store_y + 30 + i * 50
                pnl(pygame.Rect(cx, wy, CONTENT_W - 40, 44), "#section_card")
                lbl(pygame.Rect(cx + 12, wy + 4, CONTENT_W - 80, 18), f"{w['name']}", "#label_main")
                lbl(pygame.Rect(cx + 12, wy + 22, CONTENT_W - 80, 18),
                    f"Себест.: {fmt_money(w['prod_cost'])}  |  Престиж: {w['prestige']}  |  Кол-во: {w['qty']}",
                    "#label_dim")
            if len(watches) > 6:
                lbl(pygame.Rect(cx, store_y + 30 + 6 * 50, 400, 22),
                    f"... и ещё {len(watches) - 6} модел(ей)", "#label_dim")

    elif active_tab == "Рейтинг компаний":
        market = get_market_by_name(selected_country)
        lbl(pygame.Rect(cx, cy, 500, 28), "РЕЙТИНГ КОМПАНИЙ ПО СТРАНАМ", "#header")
        for i, cname in enumerate(COUNTRY_NAMES):
            oid = "#country_pill_active" if cname == selected_country else "#country_pill"
            btn(pygame.Rect(cx + i * 134, cy + 36, 128, 36), cname, oid)
        lbl(pygame.Rect(cx, cy + 84, 700, 24),
            f"Рынок: {market['name']} ({market['currency']})  |  Объём: {fmt_money(market['market_size'])}  |  Тренд: {market['trend']}  |  Налог: {market['tax']}",
            "#subheader")
        rows = list(market["leaders"])
        eff_p = get_effective_prestige(session)
        for idx, (rank, cname, score, cap) in enumerate(rows):
            ry = cy + 120 + idx * 78
            pnl(pygame.Rect(cx, ry, CONTENT_W - 40, 70), "#section_card")
            if cname == "Ваша компания":
                lbl(pygame.Rect(cx + 15, ry + 10, 60, 30), f"#{idx + 1}", "#header")
                lbl(pygame.Rect(cx + 70, ry + 10, 400, 30), "Ваша компания", "#header")
                lbl(pygame.Rect(cx + 70, ry + 38, 600, 22), f"Престиж: {eff_p}  |  Оценка: {min(99, 40 + eff_p * 3)}/100", "#label_dim")
            else:
                lbl(pygame.Rect(cx + 15, ry + 10, 60, 30), f"#{rank}", "#label_main")
                lbl(pygame.Rect(cx + 70, ry + 10, 400, 30), cname, "#label_main")
                lbl(pygame.Rect(cx + 70, ry + 38, 600, 22), f"Рейтинг: {score}/100  |  Оборот: {fmt_money(cap)}", "#label_dim")
        buyer_ui_meta = {"mode": "companies", "cx": cx, "cy": cy, "market": market}

    elif active_tab == "Рейтинг покупателей":
        market = get_market_by_name(selected_country)
        eff_p = get_effective_prestige(session)
        real_p = get_company_prestige(session)
        rep = session.get("country_rep", {}).get(selected_country, 0)
        deals_total = sum(v.get("deals", 0) for v in session.get("buyer_progress", {}).values())
        stock = total_watches_on_stock(session)

        lbl(pygame.Rect(cx, cy, 400, 24), "РЕЙТИНГ ПОКУПАТЕЛЕЙ", "#header")
        lbl(pygame.Rect(cx + 400, cy + 4, CONTENT_W - 420, 20),
            f"Склад: {stock} шт.   ·   Сделок: {deals_total}   ·   Престиж: {real_p}",
            "#subheader")

        lbl(pygame.Rect(cx, cy + 24, CONTENT_W - 40, 18),
            f"{market['name']} ({market['code']}) · {market['desc']}",
            "#label_dim")

        for i, cname in enumerate(COUNTRY_NAMES):
            oid = "#country_pill_active" if cname == selected_country else "#country_pill"
            btn(pygame.Rect(cx + i * 134, cy + 46, 128, 32), cname, oid)

        kpi_y = cy + 82
        kpi_w = 192
        kpi_h = 56
        for i in range(4):
            kx = cx + i * (kpi_w + 10)
            pnl(pygame.Rect(kx, kpi_y, kpi_w, kpi_h), "#stat_card")

        rows_start_y = cy + 142
        for i, b in enumerate(market["buyers"]):
            ry = rows_start_y + i * 84
            pnl(pygame.Rect(cx, ry, CONTENT_W - 40, 82), "#section_card")

            can_p = eff_p >= b["prestige_req"]
            need_w = max(1, int(b["order_value"] // 150000))
            can_w = session["mode"] == "Песочница" or stock >= need_w
            can_deal = can_p and can_w

            btn_text = "Продать" if can_deal else "Недоступно"
            btn_oid = "#us_btn" if can_deal else "#btn_normal"
            btn_deal = btn(pygame.Rect(cx + 665, ry + 22, 135, 38), btn_text, btn_oid)
            if can_deal:
                btn_deal.buyer_id = b["id"]

        deal_status_label = lbl(pygame.Rect(cx, cy + 562, CONTENT_W - 40, 22),
                                session.get("deal_log", "Выберите покупателя и заключите сделку."),
                                "#label_dim")

        buyer_ui_meta = {
            "mode": "buyers",
            "cx": cx, "cy": cy,
            "market": market,
            "kpi_y": kpi_y, "kpi_w": kpi_w, "kpi_h": kpi_h,
            "rows_start_y": rows_start_y,
            "eff_p": eff_p, "real_p": real_p, "stock": stock,
        }

    elif active_tab == "Разработка механизмов":
        lbl(pygame.Rect(cx, cy, 400, 28), "Разработка механизмов", "#header")
        lbl(pygame.Rect(cx, cy + 34, 400, 22), "Активные разработки:", "#subheader")
        dev_active_label = lbl(pygame.Rect(cx + 10, cy + 58, CONTENT_W - 60, 56), "", "#label_main")
        lbl(pygame.Rect(cx, cy + 122, 400, 22), "Механизмы в наличии:", "#subheader")
        dev_owned_label = lbl(pygame.Rect(cx + 10, cy + 146, CONTENT_W - 60, 56), "", "#label_main")
        update_dev_labels()

        form_y = cy + 212
        lbl(pygame.Rect(cx, form_y, 400, 24), "Собственная разработка", "#subheader")
        lbl(pygame.Rect(cx, form_y + 30, 200, 30), "Название:", "#label_main")
        pygame_gui.elements.UITextEntryLine(relative_rect=pygame.Rect(cx + 210, form_y + 26, 400, 34), manager=ui_manager, initial_text=dev_mech_name)
        lbl(pygame.Rect(cx, form_y + 68, 200, 30), "Вид механизма:", "#label_main")
        dropdown(MECH_TYPES, dev_mech_type, pygame.Rect(cx + 210, form_y + 64, 220, 34))
        lbl(pygame.Rect(cx, form_y + 106, 200, 30), "Размер:", "#label_main")
        dropdown(MECH_SIZES, dev_mech_size, pygame.Rect(cx + 210, form_y + 102, 220, 34))
        lbl(pygame.Rect(cx, form_y + 144, 200, 30), "Класс / сложность:", "#label_main")
        dropdown([g["name"] for g in MECH_GRADES], dev_mech_grade, pygame.Rect(cx + 210, form_y + 140, 300, 34))
        dev_cost = calc_mech_dev_cost(dev_mech_type, dev_mech_size, dev_mech_grade)
        dev_days = calc_mech_dev_days(dev_mech_type, dev_mech_size, dev_mech_grade)
        lbl(pygame.Rect(cx, form_y + 186, 600, 28), f"Стоимость: {fmt_money(dev_cost)}   |   Срок: {dev_days} дн. (~{format_duration(dev_days)})", "#label_main")
        btn(pygame.Rect(cx + CONTENT_W - 340, form_y + 186, 310, 40), "Разработать механизм", "#btn_primary")
        lic_y = form_y + 236
        lbl(pygame.Rect(cx, lic_y, 500, 24), "Лицензии других производителей", "#subheader")
        btn(pygame.Rect(cx, lic_y + 30, 420, 42), "Открыть рынок лицензий механизмов", "#btn_normal")

    elif active_tab == "Разработка циферблатов":
        lbl(pygame.Rect(cx, cy, 400, 28), "Разработка циферблатов", "#header")
        lbl(pygame.Rect(cx, cy + 30, 400, 22), "Активные разработки:", "#subheader")
        dial_active_label = lbl(pygame.Rect(cx + 60, cy + 54, CONTENT_W - 110, 56), "", "#label_main")
        lbl(pygame.Rect(cx, cy + 116, 400, 22), "Циферблаты в наличии:", "#subheader")
        dial_owned_label = lbl(pygame.Rect(cx + 60, cy + 140, CONTENT_W - 110, 56), "", "#label_main")
        update_dial_labels()

        projects = session.get("dial_dev_projects", [])
        for i, p in enumerate(projects[:2]):
            thumb = get_dial_thumb(p.get("image_path", ""), 48)
            if thumb:
                dial_draw_queue.append((p.get("image_path", ""), cx, cy + 54 + i * 28, 24))
        dials_list = session.get("dials", [])
        for i, d in enumerate(dials_list[:2]):
            thumb = get_dial_thumb(d.get("image_path", ""), 48)
            if thumb:
                dial_draw_queue.append((d.get("image_path", ""), cx, cy + 140 + i * 28, 24))

        form_y = cy + 205
        lbl(pygame.Rect(cx, form_y, 400, 24), "Собственная разработка циферблата", "#subheader")
        lbl(pygame.Rect(cx, form_y + 30, 180, 30), "Название:", "#label_main")
        pygame_gui.elements.UITextEntryLine(relative_rect=pygame.Rect(cx + 190, form_y + 26, 360, 34), manager=ui_manager, initial_text=dev_dial_name)
        lbl(pygame.Rect(cx, form_y + 68, 180, 30), "Размер:", "#label_main")
        dropdown(DIAL_SIZES, dev_dial_size, pygame.Rect(cx + 190, form_y + 64, 180, 34))
        lbl(pygame.Rect(cx, form_y + 106, 180, 30), "Стиль:", "#label_main")
        dropdown(DIAL_STYLES, dev_dial_style, pygame.Rect(cx + 190, form_y + 102, 240, 34))
        lbl(pygame.Rect(cx, form_y + 144, 180, 30), "Материал:", "#label_main")
        dropdown(DIAL_MATERIALS, dev_dial_material, pygame.Rect(cx + 190, form_y + 140, 240, 34))
        lbl(pygame.Rect(cx, form_y + 182, 180, 30), "Класс:", "#label_main")
        dropdown([g["name"] for g in DIAL_GRADES], dev_dial_grade, pygame.Rect(cx + 190, form_y + 178, 300, 34))
        d_cost = calc_dial_dev_cost(dev_dial_size, dev_dial_style, dev_dial_material, dev_dial_grade)
        d_days = calc_dial_dev_days(dev_dial_size, dev_dial_style, dev_dial_material, dev_dial_grade)
        lbl(pygame.Rect(cx, form_y + 224, 600, 28), f"Стоимость: {fmt_money(d_cost)}   |   Срок: {d_days} дн. (~{format_duration(d_days)})", "#label_main")
        btn(pygame.Rect(cx + CONTENT_W - 530, form_y + 224, 250, 40), "Нарисовать циферблат", "#btn_primary")
        btn(pygame.Rect(cx + CONTENT_W - 270, form_y + 224, 250, 40), "Загрузить картинку", "#btn_primary")
        lic_y = form_y + 276
        lbl(pygame.Rect(cx, lic_y, 500, 24), "Лицензии производителей циферблатов", "#subheader")
        btn(pygame.Rect(cx, lic_y + 30, 420, 42), "Открыть рынок лицензий циферблатов", "#btn_normal")

    elif active_tab == "Разработка корпусов":
        lbl(pygame.Rect(cx, cy, 400, 28), "Разработка корпусов часов", "#header")
        lbl(pygame.Rect(cx, cy + 34, 400, 22), "Активные разработки:", "#subheader")
        case_active_label = lbl(pygame.Rect(cx + 10, cy + 58, CONTENT_W - 60, 56), "", "#label_main")
        lbl(pygame.Rect(cx, cy + 122, 400, 22), "Корпуса в наличии:", "#subheader")
        case_owned_label = lbl(pygame.Rect(cx + 10, cy + 146, CONTENT_W - 60, 56), "", "#label_main")
        update_case_labels()

        form_y = cy + 212
        lbl(pygame.Rect(cx, form_y, 400, 24), "Собственная разработка корпуса", "#subheader")
        lbl(pygame.Rect(cx, form_y + 30, 200, 30), "Название корпуса:", "#label_main")
        pygame_gui.elements.UITextEntryLine(relative_rect=pygame.Rect(cx + 210, form_y + 26, 400, 34), manager=ui_manager, initial_text=dev_case_name)
        lbl(pygame.Rect(cx, form_y + 68, 200, 30), "Форма корпуса:", "#label_main")
        dropdown(CASE_SHAPES, dev_case_shape, pygame.Rect(cx + 210, form_y + 64, 220, 34))
        lbl(pygame.Rect(cx, form_y + 106, 200, 30), "Материал:", "#label_main")
        dropdown(CASE_MATERIALS, dev_case_material, pygame.Rect(cx + 210, form_y + 102, 260, 34))
        lbl(pygame.Rect(cx, form_y + 144, 200, 30), "Герметичность:", "#label_main")
        dropdown(CASE_WATERS, dev_case_water, pygame.Rect(cx + 210, form_y + 140, 220, 34))
        lbl(pygame.Rect(cx, form_y + 182, 200, 30), "Класс исполнения:", "#label_main")
        dropdown([g["name"] for g in CASE_GRADES], dev_case_grade, pygame.Rect(cx + 210, form_y + 178, 300, 34))
        case_cost = calc_case_dev_cost(dev_case_shape, dev_case_material, dev_case_water, dev_case_grade)
        case_days = calc_case_dev_days(dev_case_shape, dev_case_material, dev_case_water, dev_case_grade)
        lbl(pygame.Rect(cx, form_y + 226, 600, 28), f"Стоимость: {fmt_money(case_cost)}   |   Срок: {case_days} дн. (~{format_duration(case_days)})", "#label_main")
        btn(pygame.Rect(cx + CONTENT_W - 340, form_y + 226, 310, 40), "Разработать корпус", "#btn_primary")
        lic_y = form_y + 276
        lbl(pygame.Rect(cx, lic_y, 500, 24), "Лицензии производителей корпусов", "#subheader")
        btn(pygame.Rect(cx, lic_y + 30, 420, 42), "Открыть рынок лицензий корпусов", "#btn_normal")


def build_dial_editor():
    clear_ui()
    lbl(pygame.Rect(30, 20, 500, 36), "РЕДАКТОР ЦИФЕРБЛАТА", "#header")
    lbl(pygame.Rect(CANVAS_X, CANVAS_Y - 26, 300, 24), "Холст (256×256):", "#subheader")
    lbl(pygame.Rect(PAL_X0, PAL_Y0 - 26, 300, 22), "Палитра:", "#subheader")

    y = PAL_Y0 + 2 * PAL_STEP + 10
    tool_brush_oid = "#btn_primary" if dial_tool == "brush" else "#btn_normal"
    tool_eraser_oid = "#btn_primary" if dial_tool == "eraser" else "#btn_normal"
    btn(pygame.Rect(PAL_X0, y, 110, 34), "Кисть", tool_brush_oid)
    btn(pygame.Rect(PAL_X0 + 120, y, 110, 34), "Ластик", tool_eraser_oid)

    sizes = [2, 5, 10]
    for i, s in enumerate(sizes):
        oid = "#btn_primary" if dial_brush_size == s else "#btn_normal"
        btn(pygame.Rect(PAL_X0 + i * 96, y + 40, 88, 34), f"Толщина {s}", oid)

    btn(pygame.Rect(PAL_X0, y + 80, 160, 34), "Очистить", "#btn_normal")
    btn(pygame.Rect(PAL_X0 + 170, y + 80, 200, 34), "Загрузить на холст", "#btn_normal")

    rx = 320
    lbl(pygame.Rect(rx, 60, 400, 28), "Параметры циферблата", "#header")
    lbl(pygame.Rect(rx, 100, 180, 30), "Название:", "#label_main")
    pygame_gui.elements.UITextEntryLine(relative_rect=pygame.Rect(rx + 190, 96, 400, 34), manager=ui_manager, initial_text=dev_dial_name)
    lbl(pygame.Rect(rx, 140, 180, 30), "Размер:", "#label_main")
    dropdown(DIAL_SIZES, dev_dial_size, pygame.Rect(rx + 190, 136, 180, 34))
    lbl(pygame.Rect(rx, 180, 180, 30), "Стиль:", "#label_main")
    dropdown(DIAL_STYLES, dev_dial_style, pygame.Rect(rx + 190, 176, 240, 34))
    lbl(pygame.Rect(rx, 220, 180, 30), "Материал:", "#label_main")
    dropdown(DIAL_MATERIALS, dev_dial_material, pygame.Rect(rx + 190, 216, 240, 34))
    lbl(pygame.Rect(rx, 260, 180, 30), "Класс:", "#label_main")
    dropdown([g["name"] for g in DIAL_GRADES], dev_dial_grade, pygame.Rect(rx + 190, 256, 300, 34))

    d_cost = calc_dial_dev_cost(dev_dial_size, dev_dial_style, dev_dial_material, dev_dial_grade)
    d_days = calc_dial_dev_days(dev_dial_size, dev_dial_style, dev_dial_material, dev_dial_grade)
    lbl(pygame.Rect(rx, 306, 600, 28), f"Стоимость: {fmt_money(d_cost)}   |   Срок: {d_days} дн. (~{format_duration(d_days)})", "#label_main")

    btn(pygame.Rect(rx, 600, 360, 46), "Сохранить и запустить разработку", "#btn_primary")
    btn(pygame.Rect(rx + 380, 600, 200, 46), "Отмена", "#btn_normal")


def build_shop():
    clear_ui()
    pnl(pygame.Rect(10, 10, WIDTH - 20, 60), "#content_panel")
    lbl(pygame.Rect(30, 20, 400, 40), "МАГАЗИН СТАНКОВ", "#header")
    btn(pygame.Rect(WIDTH - 300, 20, 270, 40), "Назад в производство", "#btn_normal")
    pnl(pygame.Rect(10, 80, WIDTH - 20, HEIGHT - 90), "#content_panel")
    for i, m in enumerate(MACHINE_CATALOG):
        card_y = 100 + i * 140
        pnl(pygame.Rect(20, card_y, WIDTH - 40, 130), "#section_card")
        lbl(pygame.Rect(150, card_y + 15, 800, 28), f"{m['name']}  —  {fmt_money(m['price'])}", "#label_main")
        lbl(pygame.Rect(150, card_y + 48, 800, 24), f"Тип: {m['type']}   |   Ремонт: {fmt_money(m['repair_cost'])}   |   Обновление: {fmt_money(m['upgrade_cost'])}", "#label_dim")
        btn(pygame.Rect(WIDTH - 310, card_y + 40, 250, 44), f"Купить за {fmt_money(m['price'])}", "#btn_primary")


def build_license_shop():
    clear_ui()
    pnl(pygame.Rect(10, 10, WIDTH - 20, 60), "#content_panel")
    lbl(pygame.Rect(30, 20, 600, 40), "РЫНОК ЛИЦЕНЗИЙ МЕХАНИЗМОВ", "#header")
    btn(pygame.Rect(20, HEIGHT - 60, 300, 44), "Назад к разработке", "#btn_normal")
    pnl(pygame.Rect(10, 80, WIDTH - 20, HEIGHT - 150), "#content_panel")
    mechs = session.get("mechanisms", []) if session else []
    owned_ids = {m.get("id") for m in mechs}
    total_pages = max(1, (len(LICENSE_MARKET) + LICENSES_PER_PAGE - 1) // LICENSES_PER_PAGE)
    global license_page
    license_page = max(0, min(license_page, total_pages - 1))
    start_idx = license_page * LICENSES_PER_PAGE
    page_items = LICENSE_MARKET[start_idx:start_idx + LICENSES_PER_PAGE]
    for i, lic in enumerate(page_items):
        col = i % 2
        row = i // 2
        bx = 30 + col * 620
        by = 100 + row * 175
        pnl(pygame.Rect(bx, by, 600, 165), "#section_card")
        lbl(pygame.Rect(bx + 15, by + 12, 560, 24), f"{lic['name']}  —  {fmt_money(lic['price'])}", "#label_main")
        lbl(pygame.Rect(bx + 15, by + 38, 560, 22), f"Фирма: {lic['firm']}", "#label_dim")
        lbl(pygame.Rect(bx + 15, by + 60, 560, 22), f"{lic['type']}  |  {lic['size']}  |  {lic['grade']}", "#label_dim")
        lbl(pygame.Rect(bx + 15, by + 82, 560, 22), f"Престиж: {lic['prestige']}  |  Себестоимость: {fmt_money(lic['prod_cost'])}", "#label_dim")
        if lic["id"] in owned_ids:
            lbl(pygame.Rect(bx + 15, by + 116, 300, 30), "[ Лицензия куплена ]", "#subheader")
        else:
            b = btn(pygame.Rect(bx + 15, by + 114, 260, 40), f"Купить за {fmt_money(lic['price'])}", "#btn_primary")
            b.lic_id = lic["id"]
    if license_page > 0:
        btn(pygame.Rect(WIDTH // 2 - 220, HEIGHT - 60, 160, 44), "‹ Назад", "#btn_normal")
    lbl(pygame.Rect(WIDTH // 2 - 60, HEIGHT - 55, 120, 34), f"{license_page + 1} / {total_pages}", "#label_main")
    if license_page < total_pages - 1:
        btn(pygame.Rect(WIDTH // 2 + 60, HEIGHT - 60, 160, 44), "Вперёд ›", "#btn_normal")


def build_case_license_shop():
    clear_ui()
    pnl(pygame.Rect(10, 10, WIDTH - 20, 60), "#content_panel")
    lbl(pygame.Rect(30, 20, 600, 40), "РЫНОК ЛИЦЕНЗИЙ КОРПУСОВ", "#header")
    btn(pygame.Rect(20, HEIGHT - 60, 340, 44), "Назад к разработке корпусов", "#btn_normal")
    pnl(pygame.Rect(10, 80, WIDTH - 20, HEIGHT - 150), "#content_panel")
    cases = session.get("cases", []) if session else []
    owned_ids = {c.get("id") for c in cases}
    total_pages = max(1, (len(CASE_LICENSE_MARKET) + CASE_LICENSES_PER_PAGE - 1) // CASE_LICENSES_PER_PAGE)
    global case_license_page
    case_license_page = max(0, min(case_license_page, total_pages - 1))
    start_idx = case_license_page * CASE_LICENSES_PER_PAGE
    page_items = CASE_LICENSE_MARKET[start_idx:start_idx + CASE_LICENSES_PER_PAGE]
    for i, lic in enumerate(page_items):
        col = i % 2
        row = i // 2
        bx = 30 + col * 620
        by = 100 + row * 175
        pnl(pygame.Rect(bx, by, 600, 165), "#section_card")
        lbl(pygame.Rect(bx + 15, by + 12, 560, 24), f"{lic['name']}  —  {fmt_money(lic['price'])}", "#label_main")
        lbl(pygame.Rect(bx + 15, by + 38, 560, 22), f"Фирма: {lic['firm']}", "#label_dim")
        lbl(pygame.Rect(bx + 15, by + 60, 560, 22), f"{lic['shape']}  |  {lic['material']}  |  {lic['water']}", "#label_dim")
        lbl(pygame.Rect(bx + 15, by + 82, 560, 22), f"{lic['grade']}  |  Престиж: {lic['prestige']}  |  Себест.: {fmt_money(lic['prod_cost'])}", "#label_dim")
        if lic["id"] in owned_ids:
            lbl(pygame.Rect(bx + 15, by + 116, 300, 30), "[ Лицензия куплена ]", "#subheader")
        else:
            b = btn(pygame.Rect(bx + 15, by + 114, 260, 40), f"Купить за {fmt_money(lic['price'])}", "#btn_primary")
            b.case_lic_id = lic["id"]
    if case_license_page > 0:
        btn(pygame.Rect(WIDTH // 2 - 220, HEIGHT - 60, 160, 44), "‹ Назад", "#btn_normal")
    lbl(pygame.Rect(WIDTH // 2 - 60, HEIGHT - 55, 120, 34), f"{case_license_page + 1} / {total_pages}", "#label_main")
    if case_license_page < total_pages - 1:
        btn(pygame.Rect(WIDTH // 2 + 60, HEIGHT - 60, 160, 44), "Вперёд ›", "#btn_normal")


def build_dial_license_shop():
    clear_ui()
    pnl(pygame.Rect(10, 10, WIDTH - 20, 60), "#content_panel")
    lbl(pygame.Rect(30, 20, 700, 40), "РЫНОК ЛИЦЕНЗИЙ ЦИФЕРБЛАТОВ", "#header")
    btn(pygame.Rect(20, HEIGHT - 60, 340, 44), "Назад к разработке циферблатов", "#btn_normal")
    pnl(pygame.Rect(10, 80, WIDTH - 20, HEIGHT - 150), "#content_panel")
    dials = session.get("dials", []) if session else []
    owned_ids = {d.get("id") for d in dials}
    total_pages = max(1, (len(DIAL_LICENSE_MARKET) + DIAL_LICENSES_PER_PAGE - 1) // DIAL_LICENSES_PER_PAGE)
    global dial_license_page
    dial_license_page = max(0, min(dial_license_page, total_pages - 1))
    start_idx = dial_license_page * DIAL_LICENSES_PER_PAGE
    page_items = DIAL_LICENSE_MARKET[start_idx:start_idx + DIAL_LICENSES_PER_PAGE]
    for i, lic in enumerate(page_items):
        col = i % 2
        row = i // 2
        bx = 30 + col * 620
        by = 100 + row * 175
        pnl(pygame.Rect(bx, by, 600, 165), "#section_card")
        lbl(pygame.Rect(bx + 15, by + 12, 560, 24), f"{lic['name']}  —  {fmt_money(lic['price'])}", "#label_main")
        lbl(pygame.Rect(bx + 15, by + 38, 560, 22), f"Фирма: {lic['firm']}", "#label_dim")
        lbl(pygame.Rect(bx + 15, by + 60, 560, 22), f"{lic['size']}  |  {lic['style']}  |  {lic['material']}", "#label_dim")
        lbl(pygame.Rect(bx + 15, by + 82, 560, 22), f"{lic['grade']}  |  Престиж: {lic['prestige']}  |  Себест.: {fmt_money(lic['prod_cost'])}", "#label_dim")
        if lic["id"] in owned_ids:
            lbl(pygame.Rect(bx + 15, by + 116, 300, 30), "[ Лицензия куплена ]", "#subheader")
        else:
            b = btn(pygame.Rect(bx + 15, by + 114, 260, 40), f"Купить за {fmt_money(lic['price'])}", "#btn_primary")
            b.dial_lic_id = lic["id"]
    if dial_license_page > 0:
        btn(pygame.Rect(WIDTH // 2 - 220, HEIGHT - 60, 160, 44), "‹ Назад", "#btn_normal")
    lbl(pygame.Rect(WIDTH // 2 - 60, HEIGHT - 55, 120, 34), f"{dial_license_page + 1} / {total_pages}", "#label_main")
    if dial_license_page < total_pages - 1:
        btn(pygame.Rect(WIDTH // 2 + 60, HEIGHT - 60, 160, 44), "Вперёд ›", "#btn_normal")


def open_dial_editor():
    global dial_canvas, dial_drawing, dial_last_pos, state
    dial_canvas = pygame.Surface((CANVAS_SIZE, CANVAS_SIZE), pygame.SRCALPHA)
    dial_canvas.fill(CANVAS_BG)
    dial_drawing = False
    dial_last_pos = None
    state = STATE_DIAL_EDITOR


def save_dial_asset(surface):
    os.makedirs("assets/dials", exist_ok=True)
    n = 1
    while os.path.exists(f"assets/dials/dial_{n}.png"):
        n += 1
    path = f"assets/dials/dial_{n}.png"
    pygame.image.save(surface, path)
    return path


def pick_image_file():
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        path = filedialog.askopenfilename(filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp *.gif")])
        root.destroy()
        return path if path else None
    except Exception:
        return None


def load_image_onto_canvas(path):
    global dial_canvas
    if dial_canvas is None:
        dial_canvas = pygame.Surface((CANVAS_SIZE, CANVAS_SIZE), pygame.SRCALPHA)
    try:
        img = pygame.image.load(path).convert_alpha()
        w, h = img.get_size()
        scale = min(CANVAS_SIZE / w, CANVAS_SIZE / h)
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        img = pygame.transform.smoothscale(img, (nw, nh))
        dial_canvas.fill(CANVAS_BG)
        dial_canvas.blit(img, ((CANVAS_SIZE - nw) // 2, (CANVAS_SIZE - nh) // 2))
        return True
    except Exception:
        return False


def start_dial_development(name, size, style, material, grade, image_path):
    if not session:
        return False
    cost = calc_dial_dev_cost(size, style, material, grade)
    days_total = calc_dial_dev_days(size, style, material, grade)
    if session["mode"] != "Песочница" and session["money"] < cost:
        return False
    if session["mode"] != "Песочница":
        session["money"] -= cost
    grade_info = next((g for g in DIAL_GRADES if g["name"] == grade), DIAL_GRADES[0])
    prod_cost = int(grade_info["prod_cost"] * DIAL_MAT_PROD.get(material, 1.0))
    prestige = grade_info["prestige"] + DIAL_STYLE_PRESTIGE.get(style, 0) + DIAL_MAT_PRESTIGE.get(material, 0)
    proj_num = len(session.get("dial_dev_projects", [])) + len(session.get("dials", [])) + 1
    if not name.strip():
        name = f"Циферблат Ц-{proj_num:02d}"
    session.setdefault("dial_dev_projects", []).append({
        "id": f"own_dial_{proj_num}",
        "name": name, "size": size, "style": style, "material": material, "grade": grade,
        "source": "Своя разработка", "prestige": prestige, "prod_cost": prod_cost,
        "image_path": image_path, "days_total": days_total, "days_left": days_total,
    })
    return True


def in_canvas(mx, my):
    return CANVAS_X <= mx < CANVAS_X + CANVAS_SIZE and CANVAS_Y <= my < CANVAS_Y + CANVAS_SIZE


def canvas_coords(mx, my):
    cx = max(0, min(CANVAS_SIZE - 1, mx - CANVAS_X))
    cy = max(0, min(CANVAS_SIZE - 1, my - CANVAS_Y))
    return cx, cy


def palette_index_at(mx, my):
    for i in range(len(PALETTE_COLORS)):
        col = i % PAL_COLS
        row = i // PAL_COLS
        x = PAL_X0 + col * PAL_STEP
        y = PAL_Y0 + row * PAL_STEP
        if x <= mx <= x + PAL_CELL and y <= my <= y + PAL_CELL:
            return i
    return None


def draw_on_canvas(x1, y1, x2, y2):
    if dial_canvas is None:
        return
    color = CANVAS_BG if dial_tool == "eraser" else dial_brush_color
    r = dial_brush_size
    if x1 == x2 and y1 == y2:
        pygame.draw.circle(dial_canvas, color, (x1, y1), r)
    else:
        pygame.draw.line(dial_canvas, color, (x1, y1), (x2, y2), r * 2)
        pygame.draw.circle(dial_canvas, color, (x1, y1), r)
        pygame.draw.circle(dial_canvas, color, (x2, y2), r)


def draw_buyer_dashboard_overlay(surf):
    if not session or not buyer_ui_meta:
        return
    if buyer_ui_meta.get("mode") != "buyers":
        return

    cx = buyer_ui_meta["cx"]
    cy = buyer_ui_meta["cy"]
    market = buyer_ui_meta["market"]
    eff_p = buyer_ui_meta["eff_p"]
    real_p = buyer_ui_meta["real_p"]
    kpi_y = buyer_ui_meta["kpi_y"]
    kpi_w = buyer_ui_meta["kpi_w"]
    kpi_h = buyer_ui_meta["kpi_h"]
    rows_start_y = buyer_ui_meta["rows_start_y"]
    stock = buyer_ui_meta["stock"]

    rep = session.get("country_rep", {}).get(selected_country, 0)
    market_size_str = f"{market['market_size'] / 1_000_000:.1f} млн ₽"

    kpi_data = [
        ("ПРЕСТИЖ", str(real_p), f"≥ {market['prestige_req']}", "#3b82f6"),
        ("РЕПУТАЦИЯ", f"{rep}/100", f"тренд {market['trend']}", "#10b981"),
        ("СКЛАД", str(stock), "часов готово", "#f59e0b"),
        ("РЫНОК", market_size_str, f"налог {market['tax']}", "#8b5cf6"),
    ]
    for i, (title, val, sub, accent) in enumerate(kpi_data):
        kx = cx + i * (kpi_w + 10)
        draw_round_rect(surf, accent, pygame.Rect(kx, kpi_y, 4, kpi_h), radius=2)
        surf.blit(FONT_SM.render(title, True, (148, 163, 184)), (kx + 12, kpi_y + 4))
        surf.blit(FONT_MD.render(val, True, (248, 250, 252)), (kx + 12, kpi_y + 18))
        surf.blit(FONT_SM.render(sub, True, (100, 116, 139)), (kx + 12, kpi_y + 38))

    badge_colors = [(250, 204, 21), (203, 213, 225), (217, 119, 6), (59, 130, 246), (100, 116, 139)]
    for i, b in enumerate(market["buyers"]):
        ry = rows_start_y + i * 84

        bcol = badge_colors[min(i, len(badge_colors) - 1)]
        pygame.draw.circle(surf, bcol, (cx + 29, ry + 41), 17)
        pygame.draw.circle(surf, (15, 23, 42), (cx + 29, ry + 41), 17, 2)
        rsurf = FONT_MD.render(f"#{i + 1}", True, (15, 23, 42))
        surf.blit(rsurf, (cx + 29 - rsurf.get_width() // 2, ry + 41 - rsurf.get_height() // 2))

        surf.blit(FONT_MD.render(b["name"], True, (241, 245, 249)), (cx + 54, ry + 8))
        surf.blit(FONT_SM.render(f"{b['city']} · {b['tier']}", True, (148, 163, 184)), (cx + 54, ry + 32))

        surf.blit(FONT_SM.render("СПРОС", True, (148, 163, 184)), (cx + 285, ry + 10))
        surf.blit(FONT_MD.render(f"{b['demand']}%", True, (96, 165, 250)), (cx + 340, ry + 8))
        draw_progress_bar(surf, cx + 285, ry + 34, 120, 8, b["demand"], (59, 130, 246))

        prog = session.get("buyer_progress", {}).get(b["id"], {"loyalty": b["loyalty"], "deals": 0})
        dyn_rating = min(100, b["rating"] + prog["deals"] * 2)
        surf.blit(FONT_MD.render(f"★ {dyn_rating}/100", True, (250, 204, 21)), (cx + 415, ry + 8))
        surf.blit(FONT_SM.render(f"Лоял. {prog['loyalty']}%", True, (148, 163, 184)), (cx + 415, ry + 32))
        draw_progress_bar(surf, cx + 415, ry + 56, 100, 6, prog["loyalty"], (16, 185, 129))

        ok_p = eff_p >= b["prestige_req"]
        pcol = (16, 185, 129) if ok_p else (239, 68, 68)
        surf.blit(FONT_SM.render(f"Престиж ≥{b['prestige_req']}", True, pcol), (cx + 525, ry + 8))

        need_w = max(1, int(b["order_value"] // 150000))
        ok_w = session["mode"] == "Песочница" or stock >= need_w
        wcol = (16, 185, 129) if ok_w else (239, 68, 68)
        surf.blit(FONT_SM.render(f"Склад {stock}/{need_w}", True, wcol), (cx + 525, ry + 28))

        surf.blit(FONT_SM.render(f"Сумма: {fmt_money(b['order_value'])}", True, (226, 232, 240)), (cx + 525, ry + 48))


build_menu()
running = True
need_rebuild = False

while running:
    time_delta = clock.tick(60) / 1000.0
    need_rebuild = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        ui_manager.process_events(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and state == STATE_DIAL_EDITOR:
            mx, my = event.pos
            if in_canvas(mx, my):
                dial_drawing = True
                cx, cy = canvas_coords(mx, my)
                draw_on_canvas(cx, cy, cx, cy)
                dial_last_pos = (cx, cy)
            else:
                idx = palette_index_at(mx, my)
                if idx is not None:
                    dial_brush_color = PALETTE_COLORS[idx]
                    dial_tool = "brush"

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dial_drawing = False
            dial_last_pos = None

        if event.type == pygame.MOUSEMOTION and state == STATE_DIAL_EDITOR and dial_drawing:
            mx, my = event.pos
            if in_canvas(mx, my):
                cx, cy = canvas_coords(mx, my)
                if dial_last_pos is not None:
                    draw_on_canvas(dial_last_pos[0], dial_last_pos[1], cx, cy)
                else:
                    draw_on_canvas(cx, cy, cx, cy)
                dial_last_pos = (cx, cy)
            else:
                dial_last_pos = None

        if event.type == pygame_gui.UI_TEXT_ENTRY_CHANGED:
            if isinstance(event.ui_element, pygame_gui.elements.UITextEntryLine):
                if state == STATE_DIAL_EDITOR or active_tab == "Разработка циферблатов":
                    dev_dial_name = event.text
                elif active_tab == "Разработка механизмов":
                    dev_mech_name = event.text
                elif active_tab == "Разработка корпусов":
                    dev_case_name = event.text

        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            text = event.ui_element.text
            lic_id = getattr(event.ui_element, "lic_id", None)
            case_lic_id = getattr(event.ui_element, "case_lic_id", None)
            dial_lic_id = getattr(event.ui_element, "dial_lic_id", None)
            buyer_id = getattr(event.ui_element, "buyer_id", None)
            save_slot = getattr(event.ui_element, "save_slot", None)
            slot_name = getattr(event.ui_element, "slot_name", None)

            if save_slot and session:
                save_to_slot(save_slot, session)
                need_rebuild = True
                continue

            if slot_name:
                if text == "Загрузить":
                    saves = load_saves()
                    data = saves.get(slot_name)
                    if data:
                        session = data
                        state = STATE_GAME
                        active_tab = "Производство"
                        time_paused = False
                        time_scale_idx = 0
                        day_progress = 0.0
                    need_rebuild = True
                elif text == "Удалить":
                    delete_slot(slot_name)
                    need_rebuild = True
                continue

            if text == "Недоступно" and state == STATE_GAME and active_tab == "Рейтинг покупателей" and session:
                session["deal_log"] = "✗ Сделка недоступна: не хватает престижа или часов на складе."
                need_rebuild = True
                continue

            if buyer_id and session:
                market = get_market_by_name(selected_country)
                buyer = next((b for b in market["buyers"] if b["id"] == buyer_id), None)
                if buyer:
                    ok, msg = execute_buyer_deal(selected_country, buyer)
                    if not ok:
                        session["deal_log"] = f"✗ {msg}"
                need_rebuild = True
                continue

            if lic_id and session:
                lic = next((x for x in LICENSE_MARKET if x["id"] == lic_id), None)
                if lic and (session["mode"] == "Песочница" or session["money"] >= lic["price"]):
                    if session["mode"] != "Песочница":
                        session["money"] -= lic["price"]
                    session["mechanisms"].append({
                        "id": lic["id"], "name": lic["name"], "type": lic["type"],
                        "size": lic["size"], "grade": lic["grade"],
                        "source": f"Лицензия ({lic['firm']})",
                        "prestige": lic["prestige"], "prod_cost": lic["prod_cost"],
                    })
                need_rebuild = True
                continue

            if case_lic_id and session:
                lic = next((x for x in CASE_LICENSE_MARKET if x["id"] == case_lic_id), None)
                if lic and (session["mode"] == "Песочница" or session["money"] >= lic["price"]):
                    if session["mode"] != "Песочница":
                        session["money"] -= lic["price"]
                    session["cases"].append({
                        "id": lic["id"], "name": lic["name"], "shape": lic["shape"],
                        "material": lic["material"], "water": lic["water"], "grade": lic["grade"],
                        "source": f"Лицензия ({lic['firm']})",
                        "prestige": lic["prestige"], "prod_cost": lic["prod_cost"],
                    })
                need_rebuild = True
                continue

            if dial_lic_id and session:
                lic = next((x for x in DIAL_LICENSE_MARKET if x["id"] == dial_lic_id), None)
                if lic and (session["mode"] == "Песочница" or session["money"] >= lic["price"]):
                    if session["mode"] != "Песочница":
                        session["money"] -= lic["price"]
                    session["dials"].append({
                        "id": lic["id"], "name": lic["name"], "size": lic["size"],
                        "style": lic["style"], "material": lic["material"], "grade": lic["grade"],
                        "source": f"Лицензия ({lic['firm']})",
                        "prestige": lic["prestige"], "prod_cost": lic["prod_cost"],
                        "image_path": "",
                    })
                need_rebuild = True
                continue

            if text in COUNTRY_NAMES and state == STATE_GAME and active_tab in ("Рейтинг покупателей", "Рейтинг компаний"):
                selected_country = text
                need_rebuild = True
                continue

            if text == "Новая игра":
                state = STATE_NEW_GAME
                need_rebuild = True
            elif text == "Настройки":
                state = STATE_SETTINGS
                need_rebuild = True
            elif text == "Сохранения":
                state = STATE_SAVES
                need_rebuild = True
            elif text == "Выход":
                running = False
            elif text == "Назад":
                state = STATE_MENU
                need_rebuild = True
            elif text == "Создать новую игру":
                session = new_session(selected_difficulty, selected_mode)
                state = STATE_GAME
                active_tab = "Производство"
                time_paused = False
                time_scale_idx = 0
                day_progress = 0.0
                need_rebuild = True
            elif text in NAV_TABS:
                active_tab = text
                state = STATE_GAME
                need_rebuild = True
            elif text == "В главное меню":
                state = STATE_MENU
                need_rebuild = True
            elif text == "Открыть магазин станков":
                state = STATE_SHOP
                need_rebuild = True
            elif text == "Назад в производство":
                state = STATE_GAME
                active_tab = "Производство"
                need_rebuild = True
            elif text == "Открыть рынок лицензий механизмов":
                state = STATE_LICENSE_SHOP
                license_page = 0
                need_rebuild = True
            elif text == "Назад к разработке":
                state = STATE_GAME
                active_tab = "Разработка механизмов"
                need_rebuild = True
            elif text == "Открыть рынок лицензий корпусов":
                state = STATE_CASE_LICENSE_SHOP
                case_license_page = 0
                need_rebuild = True
            elif text == "Назад к разработке корпусов":
                state = STATE_GAME
                active_tab = "Разработка корпусов"
                need_rebuild = True
            elif text == "Открыть рынок лицензий циферблатов":
                state = STATE_DIAL_LICENSE_SHOP
                dial_license_page = 0
                need_rebuild = True
            elif text == "Назад к разработке циферблатов":
                state = STATE_GAME
                active_tab = "Разработка циферблатов"
                need_rebuild = True
            elif text == "‹ Назад":
                if state == STATE_LICENSE_SHOP:
                    license_page = max(0, license_page - 1)
                elif state == STATE_CASE_LICENSE_SHOP:
                    case_license_page = max(0, case_license_page - 1)
                elif state == STATE_DIAL_LICENSE_SHOP:
                    dial_license_page = max(0, dial_license_page - 1)
                need_rebuild = True
            elif text == "Вперёд ›":
                if state == STATE_LICENSE_SHOP:
                    license_page += 1
                elif state == STATE_CASE_LICENSE_SHOP:
                    case_license_page += 1
                elif state == STATE_DIAL_LICENSE_SHOP:
                    dial_license_page += 1
                need_rebuild = True
            elif text == "Пауза":
                time_paused = True
                need_rebuild = True
            elif text == "Продолжить":
                time_paused = False
                need_rebuild = True
            elif text.startswith("Скорость ×"):
                try:
                    scale = int(text.split("×")[1])
                    if scale in TIME_SCALES:
                        time_scale_idx = TIME_SCALES.index(scale)
                except Exception:
                    pass
                need_rebuild = True
            elif text.startswith("Купить за "):
                for m in MACHINE_CATALOG:
                    if text == f"Купить за {fmt_money(m['price'])}":
                        if session and (session["mode"] == "Песочница" or session["money"] >= m["price"]):
                            if session["mode"] != "Песочница":
                                session["money"] -= m["price"]
                            session["machines"].append({
                                "id": m["id"], "level": 1, "load": 0, "broken": False, "wear": 0
                            })
                        need_rebuild = True
                        break
            elif text.startswith("Ремонт #"):
                idx = int(text.split("#")[1])
                if session and 0 <= idx < len(session["machines"]):
                    mach = session["machines"][idx]
                    info = get_by_id(mach["id"])
                    cost = info["repair_cost"] if info else 10000
                    if session["mode"] == "Песочница" or session["money"] >= cost:
                        if session["mode"] != "Песочница":
                            session["money"] -= cost
                        mach["broken"] = False
                        mach["wear"] = 0
                        need_rebuild = True
            elif text.startswith("Обновить #"):
                idx = int(text.split("#")[1])
                if session and 0 <= idx < len(session["machines"]):
                    mach = session["machines"][idx]
                    info = get_by_id(mach["id"])
                    if info and mach.get("level", 1) < info["max_level"]:
                        cost = info["upgrade_cost"]
                        if session["mode"] == "Песочница" or session["money"] >= cost:
                            if session["mode"] != "Песочница":
                                session["money"] -= cost
                            mach["level"] = mach.get("level", 1) + 1
                            need_rebuild = True
            elif text.startswith("Продать #"):
                idx = int(text.split("#")[1])
                if session and 0 <= idx < len(session["machines"]):
                    mach = session["machines"][idx]
                    info = get_by_id(mach["id"])
                    if info:
                        base = info["price"]
                        lvl = mach.get("level", 1)
                        refund = int(base * min(0.8, 0.6 + 0.1 * (lvl - 1)))
                        if session["mode"] != "Песочница":
                            session["money"] += refund
                        session["machines"].pop(idx)
                        need_rebuild = True
            elif text == "Разработать механизм" and session:
                cost = calc_mech_dev_cost(dev_mech_type, dev_mech_size, dev_mech_grade)
                days_total = calc_mech_dev_days(dev_mech_type, dev_mech_size, dev_mech_grade)
                if session["mode"] == "Песочница" or session["money"] >= cost:
                    if session["mode"] != "Песочница":
                        session["money"] -= cost
                    grade_info = next((g for g in MECH_GRADES if g["name"] == dev_mech_grade), MECH_GRADES[0])
                    prod_cost = grade_info["prod_cost"]
                    prestige = grade_info["prestige"]
                    if dev_mech_type == "Электронный":
                        prod_cost = int(prod_cost * 0.6)
                        prestige = max(1, prestige - 1)
                    proj_num = len(session.get("mech_dev_projects", [])) + len(session.get("mechanisms", [])) + 1
                    prefix = "Э" if dev_mech_type == "Электронный" else "М"
                    custom_name = dev_mech_name.strip()
                    mech_name = custom_name if custom_name else f"Калибр {prefix}-{proj_num:02d}"
                    session.setdefault("mech_dev_projects", []).append({
                        "id": f"own_{proj_num}", "name": mech_name, "type": dev_mech_type,
                        "size": dev_mech_size, "grade": dev_mech_grade,
                        "source": "Своя разработка", "prestige": prestige, "prod_cost": prod_cost,
                        "days_total": days_total, "days_left": days_total,
                    })
                    dev_mech_name = ""
                    need_rebuild = True
            elif text == "Разработать корпус" and session:
                cost = calc_case_dev_cost(dev_case_shape, dev_case_material, dev_case_water, dev_case_grade)
                days_total = calc_case_dev_days(dev_case_shape, dev_case_material, dev_case_water, dev_case_grade)
                if session["mode"] == "Песочница" or session["money"] >= cost:
                    if session["mode"] != "Песочница":
                        session["money"] -= cost
                    grade_info = next((g for g in CASE_GRADES if g["name"] == dev_case_grade), CASE_GRADES[0])
                    prod_cost = int(grade_info["prod_cost"] * CASE_MAT_PROD_MULT.get(dev_case_material, 1.0) * CASE_SHAPE_COST_MULT.get(dev_case_shape, 1.0))
                    prestige = grade_info["prestige"] + CASE_MAT_PRESTIGE_BONUS.get(dev_case_material, 0)
                    proj_num = len(session.get("case_dev_projects", [])) + len(session.get("cases", [])) + 1
                    custom_name = dev_case_name.strip()
                    case_name = custom_name if custom_name else f"Корпус К-{proj_num:02d}"
                    session.setdefault("case_dev_projects", []).append({
                        "id": f"own_case_{proj_num}", "name": case_name, "shape": dev_case_shape,
                        "material": dev_case_material, "water": dev_case_water, "grade": dev_case_grade,
                        "source": "Своя разработка", "prestige": prestige, "prod_cost": prod_cost,
                        "days_total": days_total, "days_left": days_total,
                    })
                    dev_case_name = ""
                    need_rebuild = True
            elif text == "Нарисовать циферблат":
                open_dial_editor()
                need_rebuild = True
            elif text == "Загрузить картинку" and session:
                path = pick_image_file()
                if path:
                    try:
                        img = pygame.image.load(path).convert_alpha()
                        img = pygame.transform.smoothscale(img, (256, 256))
                        saved = save_dial_asset(img)
                        start_dial_development(dev_dial_name, dev_dial_size, dev_dial_style, dev_dial_material, dev_dial_grade, saved)
                        dev_dial_name = ""
                    except Exception:
                        pass
                need_rebuild = True
            elif text == "Кисть":
                dial_tool = "brush"
                need_rebuild = True
            elif text == "Ластик":
                dial_tool = "eraser"
                need_rebuild = True
            elif text.startswith("Толщина "):
                try:
                    dial_brush_size = int(text.split()[1])
                except Exception:
                    pass
                need_rebuild = True
            elif text == "Очистить" and dial_canvas is not None:
                dial_canvas.fill(CANVAS_BG)
            elif text == "Загрузить на холст":
                path = pick_image_file()
                if path:
                    load_image_onto_canvas(path)
            elif text == "Сохранить и запустить разработку" and session and dial_canvas is not None:
                saved = save_dial_asset(dial_canvas)
                if start_dial_development(dev_dial_name, dev_dial_size, dev_dial_style, dev_dial_material, dev_dial_grade, saved):
                    dev_dial_name = ""
                    state = STATE_GAME
                    active_tab = "Разработка циферблатов"
                need_rebuild = True
            elif text == "Отмена":
                state = STATE_GAME
                active_tab = "Разработка циферблатов"
                need_rebuild = True
            elif text in ("Собрать 1 шт.", "Собрать партию (5 шт.)") and session:
                mechs = session.get("mechanisms", [])
                cases = session.get("cases", [])
                dials = session.get("dials", [])
                if mechs and cases and dials:
                    qty = 1 if text == "Собрать 1 шт." else 5
                    mi = min(assemble_mech_idx, len(mechs) - 1)
                    ci = min(assemble_case_idx, len(cases) - 1)
                    di = min(assemble_dial_idx, len(dials) - 1)
                    m = mechs[mi]
                    c = cases[ci]
                    d = dials[di]
                    base_cost, prestige, _ = calc_watch_stats(m, c, d)
                    total_cost = base_cost * qty
                    if session["mode"] == "Песочница" or session["money"] >= total_cost:
                        if session["mode"] != "Песочница":
                            session["money"] -= total_cost
                        add_watch_to_stock(session, m, c, d, qty)
                        session["deal_log"] = f"Собрано {qty} шт.: {m['name']} / {c['name']} / {d['name']}"
                    need_rebuild = True

        if event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
            if event.text in DIFFICULTIES:
                selected_difficulty = event.text
            elif event.text in MODES:
                selected_mode = event.text
            elif event.text in MECH_TYPES:
                dev_mech_type = event.text
                need_rebuild = True
            elif event.text in MECH_SIZES:
                dev_mech_size = event.text
                need_rebuild = True
            elif event.text in [g["name"] for g in MECH_GRADES]:
                dev_mech_grade = event.text
                need_rebuild = True
            elif event.text in CASE_SHAPES:
                dev_case_shape = event.text
                need_rebuild = True
            elif event.text in CASE_MATERIALS:
                dev_case_material = event.text
                need_rebuild = True
            elif event.text in CASE_WATERS:
                dev_case_water = event.text
                need_rebuild = True
            elif event.text in [g["name"] for g in CASE_GRADES]:
                dev_case_grade = event.text
                need_rebuild = True
            elif event.text in DIAL_SIZES:
                dev_dial_size = event.text
                need_rebuild = True
            elif event.text in DIAL_STYLES:
                dev_dial_style = event.text
                need_rebuild = True
            elif event.text in DIAL_MATERIALS:
                dev_dial_material = event.text
                need_rebuild = True
            elif event.text in [g["name"] for g in DIAL_GRADES]:
                dev_dial_grade = event.text
                need_rebuild = True
            else:
                if session:
                    mechs = session.get("mechanisms", [])
                    cases = session.get("cases", [])
                    dials = session.get("dials", [])
                    for i, m in enumerate(mechs):
                        if event.text == f"{m['name']} [{m.get('size','')}]":
                            assemble_mech_idx = i
                            need_rebuild = True
                            break
                    for i, c in enumerate(cases):
                        if event.text == f"{c['name']} [{c.get('shape','')}]":
                            assemble_case_idx = i
                            need_rebuild = True
                            break
                    for i, d in enumerate(dials):
                        if event.text == f"{d['name']} [{d.get('size','')}]":
                            assemble_dial_idx = i
                            need_rebuild = True
                            break

        if event.type == pygame_gui.UI_HORIZONTAL_SLIDER_MOVED:
            val = int(event.value)
            if abs(event.ui_element.relative_rect.y - 200) < 10:
                settings["volume"] = val
            else:
                settings["brightness"] = val
            save_settings()

    if need_rebuild:
        if state == STATE_MENU:
            build_menu()
        elif state == STATE_SETTINGS:
            build_settings()
        elif state == STATE_NEW_GAME:
            build_new_game()
        elif state == STATE_SAVES:
            build_saves()
        elif state == STATE_GAME:
            build_game()
        elif state == STATE_SHOP:
            build_shop()
        elif state == STATE_LICENSE_SHOP:
            build_license_shop()
        elif state == STATE_CASE_LICENSE_SHOP:
            build_case_license_shop()
        elif state == STATE_DIAL_LICENSE_SHOP:
            build_dial_license_shop()
        elif state == STATE_DIAL_EDITOR:
            build_dial_editor()

    if state == STATE_GAME and session and not time_paused:
        scale = TIME_SCALES[time_scale_idx]
        speed_mult = get_machine_speed_mult(session)
        for mach in session["machines"]:
            if not mach.get("broken", False):
                mach["load"] = min(100, mach.get("load", 0) + time_delta * 5 * scale)

        day_progress += time_delta * scale / BASE_DAY_SECONDS
        while day_progress >= 1.0:
            day_progress -= 1.0
            advance_day(session["date"])
            session["day"] = session.get("day", 1) + 1

            for mach in session["machines"]:
                if not mach.get("broken", False):
                    wear_inc = 2 + mach.get("level", 1)
                    mach["wear"] = min(100, mach.get("wear", 0) + wear_inc)
                    if mach["wear"] >= 100:
                        mach["broken"] = True
                        mach["load"] = 0

            for proj_key, out_key in [
                ("mech_dev_projects", "mechanisms"),
                ("case_dev_projects", "cases"),
                ("dial_dev_projects", "dials"),
            ]:
                projects = session.get(proj_key, [])
                if projects:
                    still = []
                    for proj in projects:
                        dec = max(1, int(round(speed_mult)))
                        proj["days_left"] -= dec
                        if proj["days_left"] <= 0:
                            fin = dict(proj)
                            fin.pop("days_left", None)
                            fin.pop("days_total", None)
                            session.setdefault(out_key, []).append(fin)
                            need_rebuild = True
                        else:
                            still.append(proj)
                    session[proj_key] = still

        update_top_bar()
        update_dev_labels()
        update_case_labels()
        update_dial_labels()

    ui_manager.update(time_delta)

    b = settings["brightness"] / 100.0
    if bg_image:
        bg_copy = bg_image.copy()
        bg_copy.fill((int(255 * b), int(255 * b), int(255 * b)), special_flags=pygame.BLEND_RGB_MULT)
        screen.blit(bg_copy, (0, 0))
    else:
        screen.fill((int(20 * b), int(20 * b), int(25 * b)))

    if state == STATE_GAME:
        for path, x, y, size in dial_draw_queue:
            thumb = get_dial_thumb(path, size)
            if thumb:
                screen.blit(thumb, (x, y))

        if active_tab == "Рейтинг покупателей":
            draw_buyer_dashboard_overlay(screen)
            
    if state == STATE_DIAL_EDITOR and dial_canvas is not None:
        screen.blit(dial_canvas, (CANVAS_X, CANVAS_Y))
        pygame.draw.rect(screen, (200, 200, 200), pygame.Rect(CANVAS_X - 2, CANVAS_Y - 2, CANVAS_SIZE + 4, CANVAS_SIZE + 4), 2)
        for i, col in enumerate(PALETTE_COLORS):
            c = i % PAL_COLS
            r = i // PAL_COLS
            px = PAL_X0 + c * PAL_STEP
            py = PAL_Y0 + r * PAL_STEP
            pygame.draw.rect(screen, col, pygame.Rect(px, py, PAL_CELL, PAL_CELL))
            if col == dial_brush_color and dial_tool == "brush":
                pygame.draw.rect(screen, (255, 255, 255), pygame.Rect(px - 2, py - 2, PAL_CELL + 4, PAL_CELL + 4), 2)
            else:
                pygame.draw.rect(screen, (90, 100, 115), pygame.Rect(px - 1, py - 1, PAL_CELL + 2, PAL_CELL + 2), 1)

    if state == STATE_SHOP:
        for i, m in enumerate(MACHINE_CATALOG):
            img = machine_images.get(m["id"])
            if img:
                screen.blit(img, (40, 100 + i * 140 + 17))

    ui_manager.draw_ui(screen)
    pygame.display.flip()

pygame.quit()
