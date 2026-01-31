import sys  
import cv2  
import sqlite3  
import requests
import json
from pyzbar.pyzbar import decode 
from datetime import datetime 
from PyQt6.QtWidgets import (  
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,  
    QTableWidget, QTableWidgetItem, QLabel, QPushButton,  
    QMessageBox, QFileDialog, QSizePolicy, QLineEdit, QDialog,  
    QDialogButtonBox, QFormLayout, QDateEdit, QComboBox, QTextEdit,  
    QScrollArea, QFrame, QGroupBox, QCheckBox, QProgressBar, QStyledItemDelegate, QGridLayout
)  
from PyQt6.QtCore import Qt, QDate, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QPixmap, QImage, QColor, QBrush

APP_STYLE = """
    QMainWindow {
        background-color: #ffffff;
    }
    
    QWidget {
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 14px;
        color: #333333;
    }
    
    QLabel#mainTitle {
        color: #2c3e50;
        font-size: 28px;
        font-weight: bold;
        padding: 15px 0;
    }
    
    QLabel#sectionTitle {
        color: #3498db;
        font-size: 20px;
        font-weight: bold;
        margin: 10px 0;
    }
    
    QPushButton {
        background-color: #3498db;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 14px;
        min-height: 40px;
    }
    
    QPushButton:hover {
        background-color: #2980b9;
    }
    
    QPushButton:pressed {
        background-color: #21618c;
    }
    
    QPushButton#primaryButton {
        background-color: #2ecc71;
    }
    
    QPushButton#primaryButton:hover {
        background-color: #27ae60;
    }
    
    QPushButton#dangerButton {
        background-color: #e74c3c;
    }
    
    QPushButton#dangerButton:hover {
        background-color: #c0392b;
    }
    
    QPushButton#secondaryButton {
        background-color: #95a5a6;
    }
    
    QPushButton#secondaryButton:hover {
        background-color: #7f8c8d;
    }
    
    QTableWidget {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        alternate-background-color: #f8f9fa;
        selection-background-color: #e3f2fd;
        selection-color: #333333;
        gridline-color: #e0e0e0;
        font-size: 13px;
    }
    
    QTableWidget::item {
        padding: 12px 8px;
        border-right: 1px solid #f0f0f0;
    }
    
    QTableWidget::item:selected {
        background-color: #e3f2fd;
        color: #333333;
    }
    
    QHeaderView::section {
        background-color: #3498db;
        color: white;
        padding: 14px 8px;
        border: none;
        font-weight: bold;
        font-size: 13px;
        border-right: 1px solid #2980b9;
    }
    
    QGroupBox {
        border: 2px solid #e0e0e0;
        border-radius: 10px;
        margin-top: 20px;
        padding-top: 25px;
        font-weight: bold;
        font-size: 16px;
        color: #2c3e50;
        background-color: white;
    }
    
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 15px;
        padding: 0 10px 0 10px;
        color: #3498db;
        background-color: white;
    }
    
    /* Поля ввода */
    QLineEdit, QTextEdit, QPlainTextEdit {
        border: 2px solid #e0e0e0;
        border-radius: 6px;
        padding: 10px;
        background-color: white;
        selection-background-color: #3498db;
        font-size: 14px;
        color: #333333;
    }
    
    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
        border: 2px solid #3498db;
    }
    
    QComboBox {
        border: 2px solid #e0e0e0;
        border-radius: 6px;
        padding: 8px;
        background-color: white;
        min-height: 30px;
        color: #333333;
    }
    
    QComboBox:focus {
        border: 2px solid #3498db;
    }
    
    QDateEdit {
        border: 2px solid #e0e0e0;
        border-radius: 6px;
        padding: 8px;
        background-color: white;
        color: #333333;
    }
    
    QDateEdit:focus {
        border: 2px solid #3498db;
    }
    
    QLabel#statLabel {
        padding: 15px;
        border-radius: 10px;
        font-weight: 600;
        font-size: 14px;
        text-align: center;
        color: #333333;
    }
    
    QLabel#statTotal {
        background-color: #e8f4fc;
        border: 2px solid #3498db;
    }
    
    QLabel#statWarning {
        background-color: #fff8e1;
        border: 2px solid #ffb300;
    }
    
    QLabel#statDanger {
        background-color: #ffebee;
        border: 2px solid #e74c3c;
    }
"""

class ColorDelegate(QStyledItemDelegate):
    def init(self, parent=None):
        super().init(parent)
    
    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        
        if index.column() == 5:
            try:
                days_left = int(index.data(Qt.ItemDataRole.DisplayRole))
                
                option.backgroundBrush = QBrush()
                option.font.setBold(False)
                option.palette.setColor(option.palette.ColorRole.Text, QColor(0, 0, 0)) 
                if days_left < 0:
                    option.backgroundBrush = QBrush(QColor(255, 228, 228)) 
                    option.font.setBold(True)
                elif days_left == 0:
                    option.backgroundBrush = QBrush(QColor(255, 243, 205))  
                    option.font.setBold(True)
                elif days_left == 1:
                    option.backgroundBrush = QBrush(QColor(255, 253, 205))  
                    option.font.setBold(True)
                else:
                    option.backgroundBrush = QBrush(QColor(228, 255, 228))  
            except (ValueError, TypeError):
                option.backgroundBrush = QBrush(QColor(248, 249, 250))  
                pass
                
    def paint(self, painter, option, index):
        if index.column() == 0: 
            try:
                days_item = index.model().index(index.row(), 5)
                days_left = int(days_item.data()) if days_item.data() else 0
                
                if days_left < 0:
                    color = QColor(255, 228, 228)
                elif days_left == 0:
                    color = QColor(255, 243, 205)
                elif days_left == 1:
                    color = QColor(255, 253, 205)
                else:
                    color = QColor(228, 255, 228)
                
                painter.save()
                painter.fillRect(option.rect, color)
                painter.restore()
                
            except:
                pass
        
        super().paint(painter, option, index)

class APIConfig:
    OPEN_FOOD_FACTS_BASE_URL = "https://world.openfoodfacts.org/api/v0/product"
    SPOONACULAR_API_KEY = "7a2dec72d8684162b56b26c5666b5bc2" 
    SPOONACULAR_BASE_URL = "https://api.spoonacular.com"
    
    @staticmethod
    def get_open_food_facts_url(barcode):
        return f"{APIConfig.OPEN_FOOD_FACTS_BASE_URL}/{barcode}.json"
    
    @staticmethod
    def get_spoonacular_recipes_url(ingredients):
        return f"{APIConfig.SPOONACULAR_BASE_URL}/recipes/findByIngredients"

class FoodAPI:
    @staticmethod
    def get_product_info(barcode):
        try:
            url = APIConfig.get_open_food_facts_url(barcode)
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 1: 
                    product = data.get('product', {})
                    name = product.get('product_name', '')
                    if not name:
                        name = product.get('product_name_ru', '')
                    if not name:
                        name = product.get('product_name_en', '')
                    categories = product.get('categories', '')
                    category = FoodAPI._parse_category(categories)
                    brand = product.get('brands', '')
                    return {
                        'name': name if name else f"Продукт {barcode}",
                        'category': category,
                        'brand': brand,
                        'found': True
                    }
            return {'found': False, 'name': f"Продукт {barcode}", 'category': 'Другое'}
        except Exception as e:
            print(f"Ошибка API запроса: {e}")
            return {'found': False, 'name': f"Продукт {barcode}", 'category': 'Другое'}
    
    @staticmethod
    def _parse_category(categories_str):
        if not categories_str:
            return "Другое"
        categories = categories_str.split(',')
        categories = [cat.strip().lower() for cat in categories]
        category_mapping = {
            'молочные': 'Молочные продукты',
            'молоко': 'Молочные продукты',
            'сыр': 'Молочные продукты',
            'йогурт': 'Молочные продукты',
            'кефир': 'Молочные продукты',
            'творог': 'Молочные продукты',
            'мясо': 'Мясные продукты',
            'колбас': 'Мясные продукты',
            'сосиск': 'Мясные продукты',
            'ветчин': 'Мясные продукты',
            'овощ': 'Овощи',
            'фрукт': 'Фрукты',
            'хлеб': 'Хлебобулочные',
            'булка': 'Хлебобулочные',
            'батон': 'Хлебобулочные',
            'яйц': 'Яйца',
            'напит': 'Напитки',
            'сок': 'Напитки',
            'вода': 'Напитки',
            'крупа': 'Бакалея',
            'макарон': 'Бакалея',
            'мука': 'Бакалея',
            'заморожен': 'Замороженные продукты'
        }
        for cat in categories:
            for key, value in category_mapping.items():
                if key in cat:
                    return value
        return "Другое"

class NotificationManager:
    def __init__(self):
        self.notified_items = set()
    
    def check_expirations(self, db, notify_expiring=True, notify_expired=True):
        try:
            cursor = db.connection.cursor()
            cursor.execute("""
                SELECT fi.id, p.name, fi.expiration_date,
                       julianday(fi.expiration_date) - julianday('now') as days_left
                FROM fridge_items fi
                JOIN products p ON fi.product_id = p.id
                WHERE fi.expiration_date IS NOT NULL
            """)
            
            items = cursor.fetchall()
            cursor.close()
            
            messages = []
            for item_id, name, exp_date, days_left in items:
                try:
                    days_left = int(float(days_left)) if days_left else 0
                    
                    if notify_expiring and 0 <= days_left <= 1 and item_id not in self.notified_items:
                        messages.append({
                            'type': 'warning',
                            'message': f"⚠️ {name} истекает через {days_left} дней! ({exp_date})"
                        })
                        self.notified_items.add(item_id)
                    
                    elif notify_expired and days_left < 0 and item_id not in self.notified_items:
                        messages.append({
                            'type': 'danger',
                            'message': f"❌ {name} просрочен! Истек: {exp_date}"
                        })
                        self.notified_items.add(item_id)
                except:
                    continue
            
            return messages
        except Exception as e:
            print(f"Ошибка проверки сроков: {e}")
            return []

class Database:  
    def __init__(self):  
        self.connection = sqlite3.connect('kitchen_assistant.db', check_same_thread=False)  
        self.create_tables()  
        self.insert_sample_data()
    
    def create_tables(self):  
        cursor = self.connection.cursor()  
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notification_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                notify_expiring INTEGER DEFAULT 1,
                notify_expired INTEGER DEFAULT 1,
                check_interval INTEGER DEFAULT 3600
            )
        """)
        
        cursor.execute("""  
            CREATE TABLE IF NOT EXISTS products (  
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                       barcode TEXT UNIQUE,  
                name TEXT NOT NULL,  
                category TEXT,  
                shelf_life_days INTEGER  
            )  
        """)  
        
        cursor.execute("""  
            CREATE TABLE IF NOT EXISTS fridge_items (  
                id INTEGER PRIMARY KEY AUTOINCREMENT,  
                product_id INTEGER,  
                quantity TEXT,  
                expiration_date DATE,  
                added_date DATE DEFAULT (CURRENT_DATE),  
                FOREIGN KEY (product_id) REFERENCES products(id)  
            )  
        """)  
        
        cursor.execute("SELECT COUNT(*) FROM notification_settings")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO notification_settings DEFAULT VALUES")
        
        self.connection.commit()
        cursor.close()  
    
    def insert_sample_data(self):  
        cursor = self.connection.cursor()  
        cursor.execute("SELECT COUNT(*) FROM products")  
        if cursor.fetchone()[0] == 0:  
            sample_products = [  
                ("4607065000118", "Молоко Простоквашино", "Молочные продукты", 7),  
                ("4607065000125", "Кефир Простоквашино", "Молочные продукты", 5),  
                ("4620001234567", "Хлеб Бородинский", "Хлебобулочные", 3),  
                ("4630001234567", "Яйца куриные", "Яйца", 30),  
                ("4640001234567", "Сыр Российский", "Молочные продукты", 14),  
                ("4650001234567", "Йогурт", "Молочные продукты", 10),
                ("4660001234567", "Колбаса", "Мясные продукты", 14),
                ("4670001234567", "Творог", "Молочные продукты", 7),
                ("4680001234567", "Сметана", "Молочные продукты", 10),
                ("4690001234567", "Масло сливочное", "Молочные продукты", 30),
            ]  
            cursor.executemany("""  
                INSERT INTO products (barcode, name, category, shelf_life_days)
                VALUES (?, ?, ?, ?)  
            """, sample_products)  
            self.connection.commit()  
        cursor.close()

class RecipeAPI:
    def __init__(self):
        self.food_api = FoodAPI()
    
    def generate_recipes_from_api(self, ingredients_list):
        try:
            if not APIConfig.SPOONACULAR_API_KEY or APIConfig.SPOONACULAR_API_KEY == "YOUR_SPOONACULAR_API_KEY_HERE":
                return self.generate_local_recipes(ingredients_list)
            
            ingredients = ','.join(ingredients_list)
            url = APIConfig.get_spoonacular_recipes_url(ingredients)
            params = {
                'ingredients': ingredients,
                'number': 5, 
                'apiKey': APIConfig.SPOONACULAR_API_KEY,
                'language': 'ru', 
                'ranking': 2,  
                'ignorePantry': True  
            }
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                recipes_data = response.json()
                return self._format_api_recipes(recipes_data, ingredients_list)
            else:
                return self.generate_local_recipes(ingredients_list)
        except Exception as e:
            print(f"Ошибка API рецептов: {e}")
            return self.generate_local_recipes(ingredients_list)
    
    def _format_api_recipes(self, recipes_data, original_ingredients):
        if not recipes_data:
            return "Не удалось получить рецепты из API"
        result = "🍽 РЕЦЕПТЫ ИЗ SPOONACULAR API\n\n"
        result += f"На основе продуктов: {', '.join(original_ingredients)}\n\n"
        
        for i, recipe in enumerate(recipes_data[:3], 1):
            title = recipe.get('title', 'Без названия')
            result += f"📖 РЕЦЕПТ {i}: {title}\n\n"
            used_ingredients = recipe.get('usedIngredients', [])
            if used_ingredients:
                result += "✅ Используемые ингредиенты:\n"
                for ingredient in used_ingredients[:5]:
                    ing_name = ingredient.get('name', '')
                    russian_name = self._translate_ingredient(ing_name)
                    result += f"• {russian_name or ing_name} - {ingredient.get('amount', '')} {ingredient.get('unit', '')}\n"
            
            missed = recipe.get('missedIngredients', [])
            if missed:
                result += "\n❌ Отсутствующие ингредиенты:\n"
                for ingredient in missed[:3]:
                    ing_name = ingredient.get('name', '')
                    russian_name = self._translate_ingredient(ing_name)
                    result += f"• {russian_name or ing_name}\n"
            
            result += f"\n🍽 Количество порций: {recipe.get('servings', 'Не указано')}\n"
            result += f"⏱️ Время приготовления: {recipe.get('readyInMinutes', 'Не указано')} минут\n"
            result += f"📊 Сложность: {'Средняя'}\n" 
            
            recipe_id = recipe.get('id', '')
            if recipe_id:
                result += f"🔗 Подробный рецепт: https://spoonacular.com/recipes/{recipe_id}\n"
            
            result += "\n" + "="*50 + "\n\n"
        return result
    
    def _translate_ingredient(self, ingredient_name):
        translations = {
            'egg': 'яйцо', 'eggs': 'яйца', 'milk': 'молоко', 'bread': 'хлеб',
            'cheese': 'сыр', 'butter': 'масло', 'salt': 'соль', 'sugar': 'сахар',
            'flour': 'мука', 'water': 'вода', 'oil': 'масло растительное',
            'onion': 'лук', 'garlic': 'чеснок', 'tomato': 'помидор',
            'potato': 'картофель', 'carrot': 'морковь', 'chicken': 'курица',
            'beef': 'говядина', 'pork': 'свинина', 'fish': 'рыба', 'rice': 'рис',
            'pasta': 'паста', 'yogurt': 'йогурт', 'cream': 'сливки', 'honey': 'мед',
            'vinegar': 'уксус', 'pepper': 'перец', 'lemon': 'лимон', 'apple': 'яблоко',
            'banana': 'банан', 'orange': 'апельсин', 'strawberry': 'клубника',
            'chocolate': 'шоколад', 'coffee': 'кофе', 'tea': 'чай'
        }
        ingredient_lower = ingredient_name.lower()
        if ingredient_lower in translations:
            return translations[ingredient_lower]
        for eng, rus in translations.items():
            if eng in ingredient_lower:
                return rus
        return None
    
    def generate_local_recipes(self, ingredients_list):
        try:
            if not ingredients_list:
                return "❌ В холодильнике нет продуктов для генерации рецептов"
            
            recipes = []
            vegetables = [ing for ing in ingredients_list if any(veg in ing.lower() for veg in ['огурец', 'помидор', 'овощ', 'салат', 'морковь', 'капуст'])]
            if vegetables:
                veg_names = ", ".join(vegetables[:3])
                recipes.append({
                    "name": f"Салат из {veg_names}",
                    "ingredients": [f"{veg} по вкусу" for veg in vegetables[:3]] + ["Масло 2 ст.л.", "Соль, перец по вкусу"],
                    "steps": f"1. Нарежьте {veg_names}\n2. Добавьте масло, соль и перец\n3. Перемешайте и подавайте",
                    "time": "10 минут",
                    "difficulty": "легко"
                })
            sandwich_items = [ing for ing in ingredients_list if any(item in ing.lower() for item in ['хлеб', 'сыр', 'колбас', 'масло'])]
            if sandwich_items:
                item_names = ", ".join(sandwich_items[:3])
                recipes.append({
                    "name": "Домашние бутерброды",
                    "ingredients": [f"{item} по вкусу" for item in sandwich_items[:3]],
                    "steps": f"1. Нарежьте {item_names}\n2. Соберите бутерброды\n3. Подавайте свежими",
                    "time": "5 минут",
                    "difficulty": "легко"
                })
            if any('яйц' in ing.lower() for ing in ingredients_list):
                recipes.append({
                    "name": "Простая яичница",
                    "ingredients": ["Яйца 2-3 шт", "Соль по вкусу", "Масло 1 ст.л."],
                    "steps": "1. Разогрейте сковороду с маслом\n2. Разбейте яйца\n3. Жарьте 3-5 минут до готовности",
                    "time": "10 минут",
                    "difficulty": "легко"
                })
            
            result = ""
            if recipes:
                result = "🍽 ЛОКАЛЬНЫЕ РЕЦЕПТЫ\n\n"
                for i, recipe in enumerate(recipes, 1):
                    result += f"📖 РЕЦЕПТ {i}: {recipe['name']}\n\n"
                    result += "📋 Ингредиенты:\n"
                    for ing in recipe['ingredients']:
                        result += f"• {ing}\n"
                    result += f"\n⏱️ Время приготовления: {recipe['time']}\n"
                    result += f"📊 Сложность: {recipe['difficulty']}\n"
                    result += f"\n👩‍🍳 Приготовление:\n{recipe['steps']}\n"
                    result += "\n" + "="*50 + "\n\n"
            else:
                result = f"К сожалению, не удалось найти подходящие рецепты для продуктов: {', '.join(ingredients_list)}\n"
            
            return result
        except Exception as e:
            return f"Ошибка при генерации рецептов: {str(e)}"

class MainWindow(QMainWindow):  
    def __init__(self):  
        super().__init__()  
        self.db = Database()  
        self.notification_manager = NotificationManager()
        self.setWindowTitle("🍳 Трекер срока годности продуктов")  
        self.setGeometry(100, 100, 1400, 850)
        self.setStyleSheet(APP_STYLE)
        self.setup_ui()
        self.setup_notifications()
    
    def setup_ui(self):  
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(30, 20, 30, 20)
        main_layout.setSpacing(20)
        
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        title_container = QWidget()
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        
        title_icon = QLabel("🍳")
        title_icon.setStyleSheet("font-size: 36px;")
        title_layout.addWidget(title_icon)
        
        title = QLabel("Трекер срока годности продуктов")
        title.setObjectName("mainTitle")
        title_layout.addWidget(title)
        title_layout.addStretch()
        
        header_layout.addWidget(title_container)
        header_layout.addStretch()
        
        settings_btn = QPushButton("⚙️ Настройки")
        settings_btn.setObjectName("secondaryButton")
        settings_btn.setFixedSize(120, 40)
        settings_btn.clicked.connect(self.open_settings)
        header_layout.addWidget(settings_btn)
        
        main_layout.addWidget(header_widget)
        
        stats_widget = self.create_stats_widget()
        main_layout.addWidget(stats_widget)
        
        menu_widget = self.create_menu_widget()
        main_layout.addWidget(menu_widget)
        
        self.notifications_widget = self.create_notifications_widget()
        main_layout.addWidget(self.notifications_widget)
        
        self.update_stats()
    
    def create_stats_widget(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        
        stats_group = QGroupBox("📊 Статистика холодильника")
        stats_group.setFixedHeight(120)
        stats_layout = QHBoxLayout(stats_group)
        
        self.total_items_label = QLabel("Всего продуктов:\n0")
        self.total_items_label.setObjectName("statLabel")
        self.total_items_label.setObjectName("statTotal")
        self.total_items_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.expiring_items_label = QLabel("Истекают сегодня:\n0")
        self.expiring_items_label.setObjectName("statLabel")
        self.expiring_items_label.setObjectName("statWarning")
        self.expiring_items_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.expired_items_label = QLabel("Просрочено:\n0")
        self.expired_items_label.setObjectName("statLabel")
        self.expired_items_label.setObjectName("statDanger")
        self.expired_items_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        for label in [self.total_items_label, self.expiring_items_label, self.expired_items_label]:
            label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            stats_layout.addWidget(label)
        
        layout.addWidget(stats_group)
        return widget
    
    def create_menu_widget(self):
        widget = QWidget()
        layout = QGridLayout(widget)
        layout.setSpacing(15)
        layout.setContentsMargins(0, 0, 0, 0)
        
        buttons = [  
            ("🧊 Холодильник", self.open_fridge_window, "#3498db", 0, 0),  
            ("📋 Рецепты", self.open_recipes_window, "#2ecc71", 0, 1),  
            ("➕ Добавить продукт", self.open_add_product_window, "#e74c3c", 1, 0),  
            ("⚡️ Техподдержка", self.open_support_window, "#f39c12", 1, 1)
        ]  
        
        for text, handler, color, row, col in buttons:  
            btn = QPushButton(text)
            btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Medium))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    border-radius: 10px;
                    padding: 25px 10px;
                    font-size: 14px;
                    min-height: 80px;
                }}
                QPushButton:hover {{
                    background-color: {self.darken_color(color)};
                }}
            """)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            btn.clicked.connect(handler)
            layout.addWidget(btn, row, col)
        
        return widget
    
    def create_notifications_widget(self):
        widget = QGroupBox("🔔 Последние уведомления")
        widget.setFixedHeight(100)
        layout = QVBoxLayout(widget)
        layout.setSpacing(5)
        
        self.notification_label = QLabel("Уведомлений нет")
        self.notification_label.setStyleSheet("padding: 10px; background-color: #f8f9fa; border-radius: 5px; color: #7f8c8d;")
        self.notification_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.notification_label.setWordWrap(True)
        layout.addWidget(self.notification_label)
        
        return widget
    
    def darken_color(self, color):
        colors = {
            "#3498db": "#2980b9",
            "#2ecc71": "#27ae60",
            "#e74c3c": "#c0392b",
            "#f39c12": "#d68910"
        }
        return colors.get(color, color)
    
    def setup_notifications(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_notifications)
        self.timer.start(60000)
    
    def check_notifications(self):
        try:
            cursor = self.db.connection.cursor()
            cursor.execute("SELECT * FROM notification_settings WHERE id = 1")
            settings = cursor.fetchone()
            cursor.close()
            
            if settings:
                notify_expiring = bool(settings[1])
                notify_expired = bool(settings[2])
                
                messages = self.notification_manager.check_expirations(
                    self.db, notify_expiring, notify_expired
                )
                
                if messages:
                    latest_message = messages[0]
                    self.notification_label.setText(latest_message['message'])
                    
                    if latest_message['type'] == 'danger':
                        self.notification_label.setStyleSheet("padding: 10px; background-color: #ffebee; border-radius: 5px; color: #c62828;")
                        QMessageBox.warning(self, "Уведомление", latest_message['message'])
                    else:
                        self.notification_label.setStyleSheet("padding: 10px; background-color: #fff8e1; border-radius: 5px; color: #5d4037;")
                    
                    self.update_stats()
                    
        except Exception as e:
            print(f"Ошибка проверки уведомлений: {e}")
    
    def update_stats(self):
        try:
            cursor = self.db.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM fridge_items")
            total = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM fridge_items 
                WHERE DATE(expiration_date) = DATE('now')
            """)
            expiring_today = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM fridge_items 
                WHERE DATE(expiration_date) < DATE('now')
            """)
            expired = cursor.fetchone()[0]
            
            cursor.close()
            
            self.total_items_label.setText(f"Всего продуктов:\n{total}")
            self.expiring_items_label.setText(f"Истекают сегодня:\n{expiring_today}")
            self.expired_items_label.setText(f"Просрочено:\n{expired}")
            
        except Exception as e:
            print(f"Ошибка обновления статистики: {e}")
    
    def open_fridge_window(self):  
        self.fridge_window = FridgeWindow(self.db)  
        self.fridge_window.show()

    def open_recipes_window(self):  
        self.recipes_window = RecipesWindow(self.db)  
        self.recipes_window.show()

    def open_add_product_window(self):  
        self.add_product_window = AddProductWindow(self.db)  
        self.add_product_window.product_added.connect(self.update_stats)
        self.add_product_window.show()

    def open_support_window(self):  
        self.support_window = SupportWindow()
        self.support_window.show()

    def open_settings(self):
        self.settings_window = SettingsWindow(self.db)
        self.settings_window.show()

class FridgeWindow(QWidget):  
    def __init__(self, db):  
        super().__init__()  
        self.db = db  
        self.setWindowTitle("🧊 Содержимое холодильника")  
        self.setGeometry(200, 150, 1200, 700)
        self.setStyleSheet(APP_STYLE)
        self.setup_ui()  
        self.load_fridge_items()
    
    def setup_ui(self):  
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)
        
        title = QLabel("🧊 Содержимое холодильника")
        title.setObjectName("sectionTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        toolbar = QWidget()
        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(0, 0, 0, 0)
        
        buttons = [
            ("➕ Добавить", self.open_add_product, "primaryButton"),
            ("🔄 Обновить", self.load_fridge_items, "secondaryButton"),
            ("🗑 Удалить", self.remove_selected_item, "dangerButton"),
            ("📄 Экспорт", self.export_table, "secondaryButton")
        ]
        
        for text, handler, style in buttons:
            btn = QPushButton(text)
            btn.setObjectName(style)
            btn.setFixedHeight(35)
            btn.clicked.connect(handler)
            toolbar_layout.addWidget(btn)
        
        toolbar_layout.addStretch()
        layout.addWidget(toolbar)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Продукт", "Категория", "Количество", "Срок годности", "Осталось дней"
        ])
        
        self.table.setItemDelegate(ColorDelegate(self.table))
        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        self.table.setSortingEnabled(True)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        layout.addWidget(self.table)
        
        info_panel = QWidget()
        info_layout = QHBoxLayout(info_panel)
        info_layout.setContentsMargins(0, 0, 0, 0)
        
        self.status_label = QLabel("Загружено: 0 продуктов")
        self.status_label.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        info_layout.addWidget(self.status_label)
        
        info_layout.addStretch()
        layout.addWidget(info_panel)
    
    def load_fridge_items(self):  
        try:  
            cursor = self.db.connection.cursor()  
            cursor.execute("""  
            SELECT 
                fi.id, 
                p.name, 
                p.category, 
                fi.quantity, 
                fi.expiration_date,  
                CAST(julianday(fi.expiration_date) - julianday('now') AS INTEGER) as days_left  
            FROM fridge_items fi  
            JOIN products p ON fi.product_id = p.id  
            ORDER BY days_left ASC, fi.expiration_date ASC
        """)  
        
            items = cursor.fetchall()  
            self.table.setRowCount(len(items))  
        
            for row, item in enumerate(items):  
                item_id, name, category, quantity, exp_date, days_left = item  
                
                data_items = [
                    str(item_id), name, category, quantity, exp_date, str(days_left)
                ]
                
                for col, data in enumerate(data_items):
                    table_item = QTableWidgetItem(str(data))

                    if col in [0, 4, 5]:
                        table_item.setFlags(table_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    
                    
                    if col in [0, 3, 5]:
                        table_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    
                    if col == 5:
                        if days_left < 0:
                            table_item.setToolTip("⚠️ ПРОСРОЧЕНО!")
                            table_item.setForeground(QColor(220, 53, 69))  
                        elif days_left == 0:
                            table_item.setToolTip("⚠️ Истекает СЕГОДНЯ!")
                            table_item.setForeground(QColor(255, 153, 0))  
                        elif days_left == 1:
                            table_item.setToolTip("⚠️ Истекает ЗАВТРА!")
                            table_item.setForeground(QColor(255, 193, 7)) 
                        elif days_left <= 3:
                            table_item.setToolTip("⚠️ Истекает скоро")
                            table_item.setForeground(QColor(40, 167, 69)) 
                    
                    self.table.setItem(row, col, table_item)
                
                row_color = None
                if days_left < 0:
                    row_color = "background-color: rgb(255, 228, 228);"  
                elif days_left == 0:
                    row_color = "background-color: rgb(255, 243, 205);"  
                elif days_left == 1:
                    row_color = "background-color: rgb(255, 253, 205);"  
                else:
                    row_color = "background-color: rgb(228, 255, 228);"  
              
                if row_color:
                    for col in range(self.table.columnCount()):
                        item = self.table.item(row, col)
                        if item:
                            item.setBackground(QColor(row_color.split('(')[1].split(')')[0].replace('rgb', '').strip()))
        
            self.table.resizeColumnsToContents()
            
            self.table.setColumnWidth(1, 200) 
            self.table.setColumnWidth(2, 150) 
            self.table.setColumnWidth(4, 120) 
            
            cursor.close()  
            
            self.status_label.setText(f"Загружено: {len(items)} продуктов")
            
            if hasattr(self.parent(), 'update_stats'):
                self.parent().update_stats()
                
        except Exception as e:  
            QMessageBox.warning(self, "Ошибка", f"Не удалось загрузить данные: {e}")
    def export_table(self):
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Экспорт таблицы", "", "CSV файлы (*.csv)"
            )
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as file:
                    headers = []
                    for col in range(self.table.columnCount()):
                        headers.append(self.table.horizontalHeaderItem(col).text())
                    file.write(';'.join(headers) + '\n')
                    
                    for row in range(self.table.rowCount()):
                        row_data = []
                        for col in range(self.table.columnCount()):
                            item = self.table.item(row, col)
                            row_data.append(item.text() if item else "")
                        file.write(';'.join(row_data) + '\n')
                    
                QMessageBox.information(self, "Успех", f"Таблица экспортирована в {file_path}")
                
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось экспортировать: {e}")
    
    def remove_selected_item(self):  
        current_row = self.table.currentRow()  
        if current_row == -1:  
            QMessageBox.warning(self, "Ошибка", "Выберите продукт для удаления")  
            return  
            
        item_id_item = self.table.item(current_row, 0)  
        if item_id_item is None:  
            QMessageBox.warning(self, "Ошибка", "Не удалось получить ID продукта")  
            return  
            
        item_id = item_id_item.text()  
        product_name = self.table.item(current_row, 1).text()
        
        reply = QMessageBox.question(
            self, 
            "Подтверждение удаления", 
            f"Вы уверены, что хотите удалить '{product_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:  
                cursor = self.db.connection.cursor()  
                cursor.execute("DELETE FROM fridge_items WHERE id = ?", (item_id,))  
                self.db.connection.commit()  
                cursor.close()  
                self.load_fridge_items()  
                QMessageBox.information(self, "Успех", "✅ Продукт удален из холодильника")  
            except Exception as e:  
                QMessageBox.warning(self, "Ошибка", f"Не удалось удалить продукт: {e}")
    
    def open_add_product(self):  
        self.add_product_window = AddProductWindow(self.db)  
        self.add_product_window.product_added.connect(self.load_fridge_items)
        self.add_product_window.show()

class AddProductWindow(QDialog):  
    product_added = pyqtSignal()
    
    def __init__(self, db):  
        super().__init__()  
        self.db = db  
        self.food_api = FoodAPI()
        self.setWindowTitle("➕ Добавить продукт")  
        self.setGeometry(350, 200, 500, 600)
        self.setStyleSheet(APP_STYLE)
        self.setup_ui()
    
    def setup_ui(self):  
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 20, 25, 20)
        
        title = QLabel("➕ Добавление нового продукта")
        title.setObjectName("sectionTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        self.tab_widget = QWidget()
        tab_layout = QVBoxLayout(self.tab_widget)
        
        method_group = QGroupBox("Способ добавления")
        method_layout = QVBoxLayout(method_group)
        
        self.scan_method_combo = QComboBox()  
        self.scan_method_combo.addItems([
            "📷 Сканировать штрих-код камерой", 
            "🖼 Загрузить изображение штрих-кода",
            "⌨️ Ручной ввод данных"
        ])  
        self.scan_method_combo.currentTextChanged.connect(self.on_scan_method_changed)  
        method_layout.addWidget(self.scan_method_combo)  
        
        tab_layout.addWidget(method_group)
        
        self.scan_container = QGroupBox("Сканирование")
        self.scan_layout = QVBoxLayout(self.scan_container)
        self.scan_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tab_layout.addWidget(self.scan_container)
        
        self.form_container = QGroupBox("Информация о продукте")
        self.form_container.setVisible(False)
        form_layout = QFormLayout(self.form_container)
        form_layout.setVerticalSpacing(10)
        
        self.name_input = QLineEdit()  
        self.name_input.setPlaceholderText("Введите название продукта")
        
        self.barcode_input = QLineEdit()  
        self.barcode_input.setPlaceholderText("Введите штрих-код")
        
        self.category_combo = QComboBox()
        self.category_combo.addItems([
            "Выберите категорию", "Молочные продукты", "Мясные продукты", 
            "Овощи", "Фрукты", "Хлебобулочные", "Яйца", "Напитки", 
            "Бакалея", "Замороженные продукты", "Другое"
        ])
        
        self.quantity_input = QLineEdit()  
        self.quantity_input.setPlaceholderText("Например: 1 литр, 500 г, 10 шт")
        
        self.expiration_date = QDateEdit()  
        self.expiration_date.setDate(QDate.currentDate().addDays(7))
        self.expiration_date.setCalendarPopup(True)
        self.expiration_date.setMinimumDate(QDate.currentDate())
        
        form_layout.addRow("Название*:", self.name_input)  
        form_layout.addRow("Штрих-код:", self.barcode_input)  
        form_layout.addRow("Категория:", self.category_combo)  
        form_layout.addRow("Количество*:", self.quantity_input)  
        form_layout.addRow("Срок годности*:", self.expiration_date)  
        
        tab_layout.addWidget(self.form_container)
        
        self.result_group = QGroupBox("Результат")
        self.result_layout = QVBoxLayout(self.result_group)
        self.result_label = QLabel("Готов к сканированию...")  
        self.result_label.setWordWrap(True)  
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setMinimumHeight(80)
        self.result_layout.addWidget(self.result_label)  
        tab_layout.addWidget(self.result_group)
        
        layout.addWidget(self.tab_widget)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.scan_button = QPushButton("📷 Начать сканирование")
        self.scan_button.clicked.connect(self.scan_barcode_camera)
        self.scan_button.setObjectName("primaryButton")
        
        self.load_button = QPushButton("🖼 Загрузить изображение")
        self.load_button.clicked.connect(self.scan_barcode_gallery)
        self.load_button.setObjectName("secondaryButton")
        
        self.add_button = QPushButton("✅ Добавить продукт")
        self.add_button.clicked.connect(self.add_product)
        self.add_button.setObjectName("primaryButton")
        self.add_button.setEnabled(False)
        
        cancel_button = QPushButton("❌ Отмена")
        cancel_button.clicked.connect(self.reject)
        cancel_button.setObjectName("dangerButton")
        
        button_layout.addWidget(self.scan_button)
        button_layout.addWidget(self.load_button)
        button_layout.addStretch()
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        
        self.on_scan_method_changed(self.scan_method_combo.currentText())
    
    def on_scan_method_changed(self, method):
        for i in reversed(range(self.scan_layout.count())):  
            widget = self.scan_layout.itemAt(i).widget()  
            if widget:  
                widget.setParent(None)  
        
        if "камерой" in method:  
            self.scan_container.setVisible(True)
            self.form_container.setVisible(False)
            self.scan_button.setVisible(True)
            self.load_button.setVisible(False)
            self.add_button.setEnabled(False)
            
            instruction = QLabel(
                "📸 Наведите камеру на штрих-код\n\n"
                "Советы:\n"
                "• Убедитесь, что штрих-код хорошо освещен\n"
                "• Расположите камеру параллельно штрих-коду"
            )
            instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
            instruction.setWordWrap(True)
            self.scan_layout.addWidget(instruction)
            
        elif "изображение" in method:  
            self.scan_container.setVisible(True)
            self.form_container.setVisible(False)
            self.scan_button.setVisible(False)
            self.load_button.setVisible(True)
            self.add_button.setEnabled(False)
            
            instruction = QLabel(
                "🖼 Выберите изображение со штрих-кодом\n\n"
                "Поддерживаемые форматы:\n"
                "• PNG, JPG, JPEG, BMP"
            )
            instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
            instruction.setWordWrap(True)
            self.scan_layout.addWidget(instruction)
            
        else:
            self.scan_container.setVisible(False)
            self.form_container.setVisible(True)
            self.scan_button.setVisible(False)
            self.load_button.setVisible(False)
            self.add_button.setEnabled(True)
            
        self.result_label.setText("Готов к работе...")
    
    def scan_barcode_camera(self):  
        self.result_label.setText("🔄 Инициализация камеры...")  
        QApplication.processEvents()  
        
        for camera_index in [0, 1, 2]:  
            cap = cv2.VideoCapture(camera_index)  
            if cap.isOpened():  
                break  
        else:  
            self.result_label.setText("❌ Ошибка: ни одна камера не доступна")  
            return  
            
        self.result_label.setText("📷 Наведите камеру на штрих-код. Нажмите ESC для отмены.")  
        
        scanned = False  
        while not scanned:  
            ret, frame = cap.read()  
            if not ret:  
                continue  
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)  
            gray = cv2.GaussianBlur(gray, (5, 5), 0)  
            _, thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)  
            
            barcodes = decode(thresh)  
            if not barcodes:  
                barcodes = decode(gray)  
            
            if barcodes:  
                barcode_data = barcodes[0].data.decode("utf-8")  
                scanned = True  
                cap.release()  
                cv2.destroyAllWindows()  
                self.process_barcode(barcode_data)  
                return  
                
            rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  
            h, w, ch = rgb_image.shape  
            bytes_per_line = ch * w  
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)  
            pixmap = QPixmap.fromImage(qt_image).scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio)  
            self.result_label.setPixmap(pixmap)  
                
            if cv2.waitKey(1) & 0xFF == 27:  
                break  
                
        cap.release()  
        cv2.destroyAllWindows()  
        if not scanned:  
            self.result_label.setText("❌ Сканирование отменено")
    def scan_barcode_gallery(self):  
        file_path, _ = QFileDialog.getOpenFileName(  
            self, "Выберите изображение штрих-кода", "",
            "Images (*.png *.jpg *.jpeg *.bmp)"  
        )  
        
        if not file_path:  
            return  
            
        image = cv2.imread(file_path)  
        if image is None:  
            self.result_label.setText("❌ Ошибка загрузки изображения")  
            return  
            
        barcodes = decode(image)  
        
        if not barcodes:  
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)  
            barcodes = decode(gray)  
            
        if not barcodes:  
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)  
            gray = cv2.GaussianBlur(gray, (5, 5), 0)  
            _, thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)  
            barcodes = decode(thresh)  
        
        if barcodes:  
            barcode_data = barcodes[0].data.decode("utf-8")  
            self.process_barcode(barcode_data)  
            
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)  
            h, w, ch = rgb_image.shape  
            bytes_per_line = ch * w  
            qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)  
            pixmap = QPixmap.fromImage(qt_image).scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio)  
            self.result_label.setPixmap(pixmap)  
        else:  
            self.result_label.setText("❌ Штрих-код не обнаружен на изображении")  

    def process_barcode(self, barcode):  
        self.result_label.setText(f"✅ Найден штрих-код: {barcode}")  
        
        product_info = self.get_local_product_info(barcode)  
        
        if product_info:  
            self.fill_form_with_product_info(product_info, barcode)
            QMessageBox.information(self, "Успех", f"Продукт найден в базе: {product_info['name']}")  
        else:  
            self.search_product_via_api(barcode)
    
    def search_product_via_api(self, barcode):
        try:
            product_info = self.food_api.get_product_info(barcode)
            
            if product_info['found']:
                self.fill_form_with_product_info(product_info, barcode)
                QMessageBox.information(self, "Продукт найден в Open Food Facts", 
                                      f"✅ {product_info['name']}")
            else:
                self.result_label.setText(f"❌ Продукт {barcode} не найден. Заполните данные вручную.")  
                self.barcode_input.setText(barcode)  
                self.scan_method_combo.setCurrentText("⌨️ Ручной ввод данных")  
                
        except Exception as e:
            self.result_label.setText(f"❌ Ошибка поиска в API: {str(e)}")  
            self.barcode_input.setText(barcode)  
            self.scan_method_combo.setCurrentText("⌨️ Ручной ввод данных")
    
    def fill_form_with_product_info(self, product_info, barcode):
        self.name_input.setText(product_info['name'])  
        self.barcode_input.setText(barcode)  
        
        category = product_info.get('category', 'Другое')
        index = self.category_combo.findText(category)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)
        else:
            self.category_combo.setCurrentText(category)
            
        shelf_life_days = self.get_shelf_life_by_category(category)
        if shelf_life_days:
            exp_date = QDate.currentDate().addDays(shelf_life_days)  
            self.expiration_date.setDate(exp_date)
            
        self.scan_method_combo.setCurrentText("⌨️ Ручной ввод данных")
        self.result_label.setText(f"✅ Продукт успешно распознан!\nНазвание: {product_info['name']}")
        self.add_button.setEnabled(True)
    def get_local_product_info(self, barcode):  
        try:  
            cursor = self.db.connection.cursor()
            cursor.execute("SELECT name, category, shelf_life_days FROM products WHERE barcode = ?", (barcode,))  
            result = cursor.fetchone()  
            cursor.close()  
            
            if result:  
                return {  
                    'name': result[0],  
                    'category': result[1],  
                    'shelf_life_days': result[2]  
                }  
            
        except Exception as e:  
            print(f"Ошибка поиска продукта: {e}")  
            
        return None

    def get_shelf_life_by_category(self, category):
        shelf_life_map = {
            "Молочные продукты": 7,
            "Мясные продукты": 5,
            "Овощи": 10,
            "Фрукты": 7,
            "Хлебобулочные": 3,
            "Яйца": 30,
            "Напитки": 180,
            "Бакалея": 365,
            "Замороженные продукты": 90,
            "Другое": 14
        }
        return shelf_life_map.get(category, 14)
    
    def add_product(self):  
        name = self.name_input.text().strip()  
        barcode = self.barcode_input.text().strip()  
        category = self.category_combo.currentText()
        quantity = self.quantity_input.text().strip()  
        expiration_date = self.expiration_date.date().toString("yyyy-MM-dd")  
        
        errors = []
        if not name:
            errors.append("Название продукта обязательно для заполнения")
        if not quantity:
            errors.append("Количество обязательно для заполнения")
        if category == "Выберите категорию":
            errors.append("Выберите категорию продукта")
        if self.expiration_date.date() < QDate.currentDate():
            errors.append("Дата окончания срока годности не может быть в прошлом")
        
        if errors:
            QMessageBox.warning(
                self, 
                "Ошибки в форме", 
                "Пожалуйста, исправьте следующие ошибки:\n\n• " + "\n• ".join(errors)
            )  
            return  
            
        try:  
            cursor = self.db.connection.cursor()  
            
            product_id = None
            if barcode:
                cursor.execute("SELECT id FROM products WHERE barcode = ?", (barcode,))  
                product = cursor.fetchone()  
                
                if product:  
                    product_id = product[0]  
                else:  
                    cursor.execute("""
                        INSERT INTO products (barcode, name, category, shelf_life_days) 
                        VALUES (?, ?, ?, ?)
                    """, (barcode, name, category, 7))  
                    product_id = cursor.lastrowid  
            else:
                cursor.execute("""
                    INSERT INTO products (name, category, shelf_life_days) 
                    VALUES (?, ?, ?)
                """, (name, category, 7))  
                product_id = cursor.lastrowid  
            
            cursor.execute("""
                INSERT INTO fridge_items (product_id, quantity, expiration_date) 
                VALUES (?, ?, ?)
            """, (product_id, quantity, expiration_date))  
            
            self.db.connection.commit()  
            cursor.close()  
            
            self.product_added.emit()
            self.accept()  
            
            QMessageBox.information(self, "Успех", 
                f"Продукт успешно добавлен в холодильник!\n\n"
                f"Название: {name}\n"
                f"Количество: {quantity}\n"
                f"Срок годности: {expiration_date}"
            )
            
        except Exception as e:  
            QMessageBox.warning(self, "Ошибка", f"❌ Не удалось добавить продукт: {e}")
class RecipesWindow(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.recipe_api = RecipeAPI()
        self.setWindowTitle("Рецепты")
        self.setGeometry(200, 200, 900, 700)
        self.setStyleSheet(APP_STYLE)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        title = QLabel("📋 Генератор рецептов")
        title.setObjectName("sectionTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        source_layout = QHBoxLayout()
        source_layout.addWidget(QLabel("Источник рецептов:"))
        
        self.source_combo = QComboBox()
        self.source_combo.addItems(["Локальная база", "Spoonacular API"])
        self.source_combo.currentTextChanged.connect(self.on_source_changed)
        source_layout.addWidget(self.source_combo)
        source_layout.addStretch()
        layout.addLayout(source_layout)
        
        self.api_info_label = QLabel()
        self.api_info_label.setWordWrap(True)
        self.api_info_label.setStyleSheet("padding: 8px; background-color: #fff3cd; border-radius: 5px; color: #856404;")
        self.api_info_label.setVisible(False)
        layout.addWidget(self.api_info_label)
        
        self.ingredients_label = QLabel("Доступные продукты: ")
        self.ingredients_label.setWordWrap(True)
        self.ingredients_label.setStyleSheet("padding: 10px; background-color: #e3f2fd; border-radius: 5px;")
        layout.addWidget(self.ingredients_label)
        
        self.generate_btn = QPushButton("🍳 Сгенерировать рецепты")
        self.generate_btn.setObjectName("primaryButton")
        self.generate_btn.clicked.connect(self.generate_recipes)
        layout.addWidget(self.generate_btn)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        
        self.recipes_widget = QWidget()
        self.recipes_layout = QVBoxLayout(self.recipes_widget)
        self.recipes_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll_area.setWidget(self.recipes_widget)
        
        layout.addWidget(scroll_area)
        
        self.update_available_ingredients()
        self.on_source_changed(self.source_combo.currentText())

    def on_source_changed(self, source):
        if source == "Spoonacular API":
            if APIConfig.SPOONACULAR_API_KEY == "YOUR_SPOONACULAR_API_KEY_HERE":
                self.api_info_label.setText(
                    "⚠️ Для использования Spoonacular API необходим API ключ."
                )
                self.api_info_label.setVisible(True)
                self.generate_btn.setEnabled(False)
            else:
                self.api_info_label.setText(
                    "✅ Используется Spoonacular API."
                )
                self.api_info_label.setVisible(True)
                self.generate_btn.setEnabled(True)
        else:
            self.api_info_label.setVisible(False)
            self.generate_btn.setEnabled(True)

    def generate_recipes(self):
        ingredients = self.get_available_ingredients()
        
        if not ingredients:
            QMessageBox.warning(self, "Ошибка", "В холодильнике нет свежих продуктов для генерации рецептов")
            return
            
        self.generate_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        
        for i in reversed(range(self.recipes_layout.count())):
            widget = self.recipes_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        source = self.source_combo.currentText()
        QTimer.singleShot(500, lambda: self._generate_recipes_async(ingredients, source))
    
    def _generate_recipes_async(self, ingredients, source):
        try:
            if source == "Spoonacular API":
                recipes_text = self.recipe_api.generate_recipes_from_api(ingredients) 
            else:
                recipes_text = self.recipe_api.generate_local_recipes(ingredients)
            
            recipe_frame = QFrame()
            recipe_frame.setStyleSheet("""
                QFrame {
                    background-color: #f8f9fa;
                    border: 2px solid #dee2e6;
                    border-radius: 8px;
                    padding: 15px;
                    margin: 10px;
                }
            """)
            
            recipe_layout = QVBoxLayout(recipe_frame)
            
            recipe_text = QTextEdit()
            recipe_text.setPlainText(recipes_text)
            recipe_text.setReadOnly(True)
            recipe_text.setFont(QFont("Arial", 10))
            recipe_text.setStyleSheet("border: none; background-color: transparent;")
            
            recipe_layout.addWidget(recipe_text)
            self.recipes_layout.addWidget(recipe_frame)
            
        except Exception as e:
            error_label = QLabel(f"❌ Ошибка генерации рецептов: {str(e)}")
            error_label.setStyleSheet("color: #e74c3c; padding: 10px;")
            self.recipes_layout.addWidget(error_label)
            
        finally:
            self.generate_btn.setEnabled(True)
            self.progress_bar.setVisible(False)
    
    def update_available_ingredients(self):
        ingredients = self.get_available_ingredients()
        if ingredients:
            self.ingredients_label.setText(f"Доступные продукты: {', '.join(ingredients)}")
            self.generate_btn.setEnabled(True)
        else:
            self.ingredients_label.setText("В холодильнике нет свежих продуктов для генерации рецептов")
            self.generate_btn.setEnabled(False)

    def get_available_ingredients(self):
        try:
            cursor = self.db.connection.cursor()
            cursor.execute("""
                SELECT DISTINCT p.name 
                FROM fridge_items fi
                JOIN products p ON fi.product_id = p.id
                WHERE julianday(fi.expiration_date) - julianday('now') >= 0
            """)
            ingredients = [row[0] for row in cursor.fetchall()]
            cursor.close()
            return ingredients
        except Exception as e:
            print(f"Ошибка получения ингредиентов: {e}")
            return []

class SettingsWindow(QDialog):
    settings_changed = pyqtSignal()
    
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.setWindowTitle("Настройки")
        self.setGeometry(300, 300, 400, 300)
        self.setStyleSheet(APP_STYLE)
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        group = QGroupBox("Настройки уведомлений")
        form_layout = QFormLayout(group)
        
        self.notify_expiring = QCheckBox()
        self.notify_expired = QCheckBox()
        self.check_interval = QComboBox()
        self.check_interval.addItems(["30 секунд", "1 минута", "10 минут", "30 минут", "1 час"])
        
        form_layout.addRow("Уведомлять о скором истечении срока:", self.notify_expiring)
        form_layout.addRow("Уведомлять о просроченных продуктах:", self.notify_expired)
        form_layout.addRow("Частота проверки:", self.check_interval)
        
        layout.addWidget(group)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.save_settings)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def load_settings(self):
        try:
            cursor = self.db.connection.cursor()
            cursor.execute("SELECT * FROM notification_settings WHERE id = 1")
            settings = cursor.fetchone()
            cursor.close()
            
            if settings:
                self.notify_expiring.setChecked(bool(settings[1]))
                self.notify_expired.setChecked(bool(settings[2]))
                
                intervals = [30, 60, 600, 1800, 3600]
                if settings[3] in intervals:
                    index = intervals.index(settings[3])
                    self.check_interval.setCurrentIndex(index)
                    
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")

    def save_settings(self):
        try:
            intervals = [30, 60, 600, 1800, 3600]
            interval = intervals[self.check_interval.currentIndex()]
            
            cursor = self.db.connection.cursor()
            cursor.execute("""
                UPDATE notification_settings 
                SET notify_expiring = ?, notify_expired = ?, check_interval = ?
                WHERE id = 1
            """, (int(self.notify_expiring.isChecked()), 
                 int(self.notify_expired.isChecked()), interval))
            
            self.db.connection.commit()
            cursor.close()
            
            self.settings_changed.emit()
            self.accept()
            QMessageBox.information(self, "Успех", "Настройки сохранены!")
            
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось сохранить настройки: {e}")

class SupportWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚡️ Техподдержка")
        self.setGeometry(350, 250, 500, 400)
        self.setStyleSheet(APP_STYLE)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)
        
        title = QLabel("⚡️ Техническая поддержка")
        title.setObjectName("sectionTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        info_text = QLabel(
            "<h3>Мы всегда готовы помочь!</h3>"
            "<p>По вопросам работы приложения обращайтесь:</p>"
        )
        info_text.setWordWrap(True)
        info_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_text)
        
        contacts_group = QGroupBox("📞 Контакты")
        contacts_layout = QVBoxLayout(contacts_group)
        
        contacts = [
            ("Телефон:", "+7 (905) 765-15-35"),
            ("Email:", "Чья-то почта"),
            ("Часы работы:", "Пн-Пт: 9:00-18:00")
        ]
        
        for label, value in contacts:
            contact_widget = QWidget()
            contact_layout = QHBoxLayout(contact_widget)
            contact_layout.setContentsMargins(0, 5, 0, 5)
            
            label_widget = QLabel(f"<b>{label}</b>")
            label_widget.setFixedWidth(100)
            
            value_widget = QLabel(value)
            value_widget.setStyleSheet("color: #2c3e50;")
            
            contact_layout.addWidget(label_widget)
            contact_layout.addWidget(value_widget)
            contact_layout.addStretch()
            
            contacts_layout.addWidget(contact_widget)
        
        layout.addWidget(contacts_group)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        close_btn = QPushButton("❌ Закрыть")
        close_btn.clicked.connect(self.accept)
        close_btn.setObjectName("dangerButton")
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        
        footer = QLabel(
            "<p style='color: #7f8c8d; font-size: 12px; text-align: center;'>"
            "© 2024 Трекер срока годности продуктов<br>"
            "Версия 2.0</p>"
        )
        layout.addWidget(footer)

if __name__ == "__main__":  
    app = QApplication(sys.argv)  
    app.setStyle('Fusion')
    app.setStyleSheet(APP_STYLE)
    
    window = MainWindow()  
    window.show()  
    sys.exit(app.exec())