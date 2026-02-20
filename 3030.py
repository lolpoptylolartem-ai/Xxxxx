import logging
import json
import os
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import (
    Application, 
    CommandHandler,
    CallbackQueryHandler,
    PreCheckoutQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from telegram.request import HTTPXRequest
from datetime import datetime, timedelta
import random
import string
import uuid

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Константы
CURRENCY = "XTR"
PROVIDER_TOKEN = ""
BOT_TOKEN = "8571670339:AAG7ZjMBlIgZVh4w58ReeZ5klJk0W2beOwU"
ADMIN_ID = 2024747823
BOT_CREATION_DATE = "16.02.2026"

# Настройки подключения
CONNECTION_POOL_SIZE = 8
CONNECT_TIMEOUT = 30.0
READ_TIMEOUT = 30.0
WRITE_TIMEOUT = 30.0
POOL_TIMEOUT = 1.0

# Файлы для хранения данных
DATA_FILE = "bot_data.json"
USERS_FILE = "users_data.json"
CHECKS_FILE = "checks_data.json"
BANNED_FILE = "banned_users.json"

# ПОДАРКИ
GIFTS = {
    "heart": {
        "id": "5170145012310081615", 
        "name": "❤️ Сердце (14 февраля)", 
        "price": 15, 
        "emoji": "❤️",
        "category": "basic",
        "available_in_shop": True
    },
    "bear": {
        "id": "5170233102089322756", 
        "name": "🧸 Мишка (14 февраля)", 
        "price": 15, 
        "emoji": "🧸",
        "category": "basic",
        "available_in_shop": True
    },
    "surprise_box": {
        "id": "5170250947678437525", 
        "name": "👑 Коробка сюрприз", 
        "price": 25, 
        "emoji": "👑",
        "category": "basic",
        "available_in_shop": False
    },
    "rose": {
        "id": "5168103777563050263", 
        "name": "🌹 Роза", 
        "price": 25, 
        "emoji": "🌹",
        "category": "medium",
        "available_in_shop": True
    },
    "cake": {
        "id": "5170144170496491616", 
        "name": "🎂 Торт", 
        "price": 50, 
        "emoji": "🎂",
        "category": "premium",
        "available_in_shop": True
    },
    "flowers": {
        "id": "5170314324215857265", 
        "name": "💐 Цветы", 
        "price": 50, 
        "emoji": "💐",
        "category": "premium",
        "available_in_shop": True
    },
    "cup": {
        "id": "5168043875654172773", 
        "name": "🏆 Кубок", 
        "price": 100, 
        "emoji": "🏆",
        "category": "vip",
        "available_in_shop": True
    },
    "ring": {
        "id": "5170690322832818290", 
        "name": "💍 Кольцо", 
        "price": 100, 
        "emoji": "💍",
        "category": "vip",
        "available_in_shop": True
    },
    "crystal": {
        "id": "5170521118301225164", 
        "name": "💎 Кристалл", 
        "price": 100, 
        "emoji": "💎",
        "category": "vip",
        "available_in_shop": True
    },
    "bottle": {
        "id": "6028601630662853006", 
        "name": "🍾 Бутылка", 
        "price": 50, 
        "emoji": "🍾",
        "category": "premium",
        "available_in_shop": True
    },
    "newyear_tree": {
        "id": "5922558454332916696",
        "name": "🎄 НОВОГОДНЯЯ ЁЛКА",
        "price": 50,
        "emoji": "🎄",
        "category": "newyear",
        "available_in_shop": False
    },
    "newyear_bear": {
        "id": "5956217000635139069",
        "name": "🧸 НОВОГОДНИЙ МИШКА",
        "price": 50,
        "emoji": "🧸",
        "category": "newyear",
        "available_in_shop": False
    }
}

# МИНИ-ИГРЫ
GAMES = {
    "roulette": {
        "name": "🎰 Рулетка",
        "emoji": "🎰",
        "price": 5,
        "win_chance": 0.25,
        "win_multiplier": 4,
    },
    "darts": {
        "name": "🎯 Дартс",
        "emoji": "🎯", 
        "price": 5,
        "win_chance": 0.25,
        "win_multiplier": 4,
    },
    "basketball": {
        "name": "🏀 Баскетбол",
        "emoji": "🏀",
        "price": 5,
        "win_chance": 0.25,
        "win_multiplier": 4,
    },
    "football": {
        "name": "⚽ Футбол",
        "emoji": "⚽",
        "price": 5,
        "win_chance": 0.25,
        "win_multiplier": 4,
    }
}

# ДОНАТЫ
DONATIONS = {
    "bronze": {
        "name": "🥉 Бронзовый спонсор",
        "emoji": "🥉",
        "price": 10,
        "description": "Маленькая помощь для большого будущего!",
        "badge": "🥉"
    },
    "silver": {
        "name": "🥈 Серебряный спонсор", 
        "emoji": "🥈",
        "price": 25,
        "description": "Спасибо за поддержку! Ты лучший!",
        "badge": "🥈"
    },
    "gold": {
        "name": "🥇 Золотой спонсор",
        "emoji": "🥇", 
        "price": 50,
        "description": "Элитная поддержка бота!",
        "badge": "🥇"
    },
    "platinum": {
        "name": "💎 Платиновый спонсор",
        "emoji": "💎",
        "price": 100,
        "description": "VIP поддержка! Ты легенда!",
        "badge": "💎"
    },
    "vip": {
        "name": "👑 VIP спонсор",
        "emoji": "👑",
        "price": 250,
        "description": "Королевская поддержка! Ты Бог!",
        "badge": "👑"
    },
    "legend": {
        "name": "⭐ Легендарный спонсор",
        "emoji": "⭐",
        "price": 500,
        "description": "Легенда! Ты сделал мой день!",
        "badge": "⭐"
    }
}

class BotDatabase:
    """Класс для хранения всей статистики бота."""
    
    def __init__(self):
        self.users = {}
        self.checks = {}
        self.banned_users = {}
        self.total_sold = 0
        self.total_stars_earned = 0
        self.total_users = 0
        self.daily_sales = {}
        self.donations = {}
        self.total_donations = 0
        self.top_donors = []
        
        self.game_stats = {
            "roulette": {"plays": 0, "wins": 0},
            "darts": {"plays": 0, "wins": 0},
            "basketball": {"plays": 0, "wins": 0},
            "football": {"plays": 0, "wins": 0},
        }
        
        self.gifts_sold = {gift_key: 0 for gift_key in GIFTS.keys()}
        
        self.load_data()
        self.load_banned()
    
    def load_data(self):
        """Загружает данные из файла."""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r') as f:
                    data = json.load(f)
                    self.total_sold = data.get('total_sold', 0)
                    self.total_stars_earned = data.get('total_stars_earned', 0)
                    self.total_users = data.get('total_users', 0)
                    self.gifts_sold = data.get('gifts_sold', self.gifts_sold)
                    self.daily_sales = data.get('daily_sales', {})
                    self.game_stats = data.get('game_stats', self.game_stats)
                    self.total_donations = data.get('total_donations', 0)
                    self.donations = data.get('donations', {})
                    self.top_donors = data.get('top_donors', [])
            except Exception as e:
                logger.error(f"Ошибка загрузки данных: {e}")
        
        if os.path.exists(USERS_FILE):
            try:
                with open(USERS_FILE, 'r') as f:
                    self.users = json.load(f)
            except Exception as e:
                logger.error(f"Ошибка загрузки пользователей: {e}")
                self.users = {}
        
        if os.path.exists(CHECKS_FILE):
            try:
                with open(CHECKS_FILE, 'r') as f:
                    self.checks = json.load(f)
            except Exception as e:
                logger.error(f"Ошибка загрузки чеков: {e}")
                self.checks = {}
    
    def load_banned(self):
        """Загружает список забаненных."""
        if os.path.exists(BANNED_FILE):
            try:
                with open(BANNED_FILE, 'r') as f:
                    self.banned_users = json.load(f)
            except Exception as e:
                logger.error(f"Ошибка загрузки бана: {e}")
    
    def save_data(self):
        """Сохраняет данные в файл."""
        try:
            with open(DATA_FILE, 'w') as f:
                json.dump({
                    'total_sold': self.total_sold,
                    'total_stars_earned': self.total_stars_earned,
                    'total_users': self.total_users,
                    'gifts_sold': self.gifts_sold,
                    'daily_sales': self.daily_sales,
                    'game_stats': self.game_stats,
                    'total_donations': self.total_donations,
                    'donations': self.donations,
                    'top_donors': self.top_donors,
                }, f)
            
            with open(USERS_FILE, 'w') as f:
                json.dump(self.users, f)
            
            with open(CHECKS_FILE, 'w') as f:
                json.dump(self.checks, f)
            
            with open(BANNED_FILE, 'w') as f:
                json.dump(self.banned_users, f)
        except Exception as e:
            logger.error(f"Ошибка сохранения данных: {e}")
    
    def is_banned(self, user_id):
        """Проверяет, забанен ли пользователь."""
        return str(user_id) in self.banned_users
    
    def ban_user(self, user_id, reason="Нарушение правил"):
        """Банит пользователя."""
        self.banned_users[str(user_id)] = {
            'banned_at': str(datetime.now()),
            'reason': reason
        }
        self.save_data()
        return True
    
    def unban_user(self, user_id):
        """Разбанивает пользователя."""
        if str(user_id) in self.banned_users:
            del self.banned_users[str(user_id)]
            self.save_data()
            return True
        return False
    
    def register_user(self, user_id, username, first_name, referrer=None):
        """Регистрирует нового пользователя."""
        if str(user_id) not in self.users:
            self.users[str(user_id)] = {
                'user_id': user_id,
                'username': username,
                'first_name': first_name,
                'referrer': referrer,
                'registered_at': str(datetime.now()),
                'purchases': 0,
                'total_spent': 0,
                'purchased_gifts': [],
                'activated_checks': [],
                'donations': 0,
                'donation_badge': None,
                'ref_link': self.generate_ref_code(user_id),
                'referrals_list': [],
                'referral_earnings': 0,
                'game_stats': {
                    "roulette": {"plays": 0, "wins": 0},
                    "darts": {"plays": 0, "wins": 0},
                    "basketball": {"plays": 0, "wins": 0},
                    "football": {"plays": 0, "wins": 0},
                },
                'balance': 0,
            }
            
            if referrer and referrer in self.users:
                if 'referrals_list' not in self.users[referrer]:
                    self.users[referrer]['referrals_list'] = []
                self.users[referrer]['referrals_list'].append(str(user_id))
            
            self.total_users += 1
            self.save_data()
            return True
        return False
    
    def generate_ref_code(self, user_id):
        """Генерирует реферальный код."""
        return f"ref_{user_id}_{''.join(random.choices(string.ascii_letters + string.digits, k=6))}"
    
    def record_donation(self, user_id, username, first_name, amount, donation_type):
        """Записывает донат."""
        self.total_donations += amount
        
        donation_id = str(uuid.uuid4())[:8]
        if str(user_id) not in self.donations:
            self.donations[str(user_id)] = []
        
        self.donations[str(user_id)].append({
            'id': donation_id,
            'amount': amount,
            'type': donation_type,
            'badge': DONATIONS[donation_type]['badge'],
            'date': str(datetime.now())
        })
        
        if str(user_id) in self.users:
            self.users[str(user_id)]['donations'] = self.users[str(user_id)].get('donations', 0) + amount
            
            total_donated = self.users[str(user_id)]['donations']
            if total_donated >= 500:
                self.users[str(user_id)]['donation_badge'] = "⭐"
            elif total_donated >= 250:
                self.users[str(user_id)]['donation_badge'] = "👑"
            elif total_donated >= 100:
                self.users[str(user_id)]['donation_badge'] = "💎"
            elif total_donated >= 50:
                self.users[str(user_id)]['donation_badge'] = "🥇"
            elif total_donated >= 25:
                self.users[str(user_id)]['donation_badge'] = "🥈"
            elif total_donated >= 10:
                self.users[str(user_id)]['donation_badge'] = "🥉"
        
        self.update_top_donors()
        self.save_data()
        return donation_id
    
    def update_top_donors(self):
        """Обновляет топ донатеров."""
        donors = []
        for user_id, user_data in self.users.items():
            donations = user_data.get('donations', 0)
            if donations > 0:
                donors.append({
                    'user_id': user_id,
                    'name': user_data.get('first_name', 'Аноним'),
                    'username': user_data.get('username', ''),
                    'donations': donations,
                    'badge': user_data.get('donation_badge', '')
                })
        
        donors.sort(key=lambda x: x['donations'], reverse=True)
        self.top_donors = donors[:10]
    
    def create_check(self, creator_id, gift_key, message=None):
        """Создает чек на подарок (только для админа)."""
        check_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        if int(creator_id) != ADMIN_ID:
            return None, "❌ Только администратор может создавать чеки!"
        
        if gift_key not in GIFTS:
            return None, "❌ Подарок не найден!"
        
        self.checks[check_code] = {
            'code': check_code,
            'creator_id': str(creator_id),
            'gift_key': gift_key,
            'gift_name': GIFTS[gift_key]['name'],
            'gift_id': GIFTS[gift_key]['id'],
            'created_at': str(datetime.now()),
            'activated': False,
            'activated_by': None,
            'activated_at': None,
            'message': message or "🎁 Подарок от бота!"
        }
        
        self.save_data()
        return check_code, None
    
    def activate_check(self, check_code, user_id, username, first_name):
        """Активирует чек и отправляет подарок."""
        if check_code not in self.checks:
            return False, "❌ Чек не найден!"
        
        check = self.checks[check_code]
        
        if check['activated']:
            return False, "❌ Этот чек уже был активирован!"
        
        check['activated'] = True
        check['activated_by'] = str(user_id)
        check['activated_at'] = str(datetime.now())
        
        if str(user_id) in self.users:
            if 'activated_checks' not in self.users[str(user_id)]:
                self.users[str(user_id)]['activated_checks'] = []
            
            self.users[str(user_id)]['activated_checks'].append({
                'code': check_code,
                'gift': check['gift_key'],
                'gift_name': check['gift_name'],
                'activated_at': str(datetime.now())
            })
        
        self.save_data()
        return True, check
    
    def record_purchase(self, user_id, gift_key, price):
        """Записывает покупку с учетом рефералов."""
        self.total_sold += 1
        self.total_stars_earned += price
        self.gifts_sold[gift_key] = self.gifts_sold.get(gift_key, 0) + 1
        
        today = str(datetime.now().date())
        if today not in self.daily_sales:
            self.daily_sales[today] = 0
        self.daily_sales[today] += price
        
        if str(user_id) in self.users:
            self.users[str(user_id)]['purchases'] += 1
            self.users[str(user_id)]['total_spent'] += price
            self.users[str(user_id)]['purchased_gifts'].append({
                'gift': gift_key,
                'price': price,
                'date': str(datetime.now())
            })
            
            referrer = self.users[str(user_id)].get('referrer')
            if referrer and referrer in self.users:
                bonus = int(price * 0.05)
                self.users[referrer]['referral_earnings'] = self.users[referrer].get('referral_earnings', 0) + bonus
        
        self.save_data()
    
    def record_game_play(self, user_id, game_key, won, winnings=0):
        """Записывает результат игры."""
        if str(user_id) in self.users:
            self.game_stats[game_key]['plays'] += 1
            if won:
                self.game_stats[game_key]['wins'] += 1
            
            if 'game_stats' not in self.users[str(user_id)]:
                self.users[str(user_id)]['game_stats'] = {}
            if game_key not in self.users[str(user_id)]['game_stats']:
                self.users[str(user_id)]['game_stats'][game_key] = {"plays": 0, "wins": 0}
            
            self.users[str(user_id)]['game_stats'][game_key]['plays'] += 1
            if won:
                self.users[str(user_id)]['game_stats'][game_key]['wins'] += 1
            
            if 'balance' not in self.users[str(user_id)]:
                self.users[str(user_id)]['balance'] = 0
            
            self.users[str(user_id)]['balance'] += winnings - 5
            self.save_data()
    
    def get_all_users_list(self):
        """Возвращает список всех пользователей для админа."""
        users_list = []
        for uid, data in self.users.items():
            users_list.append({
                'id': uid,
                'username': data.get('username', 'нет'),
                'first_name': data.get('first_name', 'нет'),
                'registered': data.get('registered_at', ''),
                'purchases': data.get('purchases', 0),
                'total_spent': data.get('total_spent', 0),
                'referrals': len(data.get('referrals_list', [])),
                'earnings': data.get('referral_earnings', 0),
                'banned': uid in self.banned_users
            })
        return users_list
    
    def get_stats(self):
        """Возвращает общую статистику."""
        return {
            'total_sold': self.total_sold,
            'total_stars': self.total_stars_earned,
            'total_users': self.total_users,
            'gifts_sold': self.gifts_sold,
            'daily_sales': self.daily_sales,
            'game_stats': self.game_stats,
            'total_checks': len(self.checks),
            'activated_checks': len([c for c in self.checks.values() if c['activated']]),
            'active_checks': len([c for c in self.checks.values() if not c['activated']]),
            'total_donations': self.total_donations,
            'donors_count': len(self.donations),
            'top_donors': self.top_donors,
            'banned_count': len(self.banned_users)
        }
    
    def get_user_profile(self, user_id):
        """Возвращает профиль пользователя."""
        return self.users.get(str(user_id), None)

# Создаем базу данных
db = BotDatabase()

# Весенний фон для сообщений
SPRING_BG = "🌸🌼🌺"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Приветствие с меню."""
    # Проверяем на бан
    if update.effective_user and db.is_banned(update.effective_user.id):
        await update.message.reply_text(
            f"{SPRING_BG}\n\n"
            "⛔ **ВЫ ЗАБЛОКИРОВАНЫ!** ⛔\n\n"
            "Причина: Нарушение правил бота.\n"
            "Для разблокировки свяжитесь с администратором."
        )
        return
    
    user = update.effective_user
    user_id = user.id
    username = user.username or "нет_юзернейма"
    first_name = user.first_name
    
    referrer = None
    if context.args and context.args[0].startswith('ref_'):
        ref_code = context.args[0]
        for uid, data in db.users.items():
            if data.get('ref_link') == ref_code:
                referrer = uid
                break
    
    if context.args and not context.args[0].startswith('ref_'):
        check_code = context.args[0].upper()
        return await activate_check_command(update, context, check_code)
    
    db.register_user(user_id, username, first_name, referrer)
    stats = db.get_stats()
    user_data = db.get_user_profile(user_id)
    badge = user_data.get('donation_badge', '') if user_data else ''
    
    text = f"""
{SPRING_BG}🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸

╔══════════════════════╗
║     🎁 SHOP BOT 🎁    ║
╚══════════════════════╝

🌟 **Добро пожаловать, {first_name}! {badge}** 🌟

📊 **СТАТИСТИКА БОТА:**
• 👥 Пользователей: **{stats['total_users']}**
• 💝 Продано подарков: **{stats['total_sold']}**
• ⭐ Оборот звёзд: **{stats['total_stars']}**
• 💰 Собрано донатов: **{stats['total_donations']} ⭐**

🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸

👇 **Выбери действие:**
"""
    
    keyboard = [
        [InlineKeyboardButton("🎁 Все подарки", callback_data="all_gifts")],
        [InlineKeyboardButton("🎮 Мини-игры", callback_data="games_menu")],
        [InlineKeyboardButton("💰 ПОДДЕРЖАТЬ БОТА 🔥", callback_data="donate_menu")],
        [InlineKeyboardButton("🏆 Топ донатеров", callback_data="top_donors")],
        [InlineKeyboardButton("🎉 С Новым 2026 Годом!", callback_data="newyear")],
        [InlineKeyboardButton("📊 Статистика", callback_data="stats")],
        [InlineKeyboardButton("👤 Мой профиль", callback_data="profile")],
        [InlineKeyboardButton("🔗 Реферальная ссылка", callback_data="ref_link")],
    ]
    
    if user_id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("👑 Админ панель", callback_data="admin")])
    
    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )

async def activate_check_command(update: Update, context: ContextTypes.DEFAULT_TYPE, check_code):
    """Активация чека по ссылке."""
    try:
        user = update.effective_user
        user_id = user.id
        username = user.username or "нет_юзернейма"
        first_name = user.first_name
        
        # Проверяем на бан
        if db.is_banned(user_id):
            await update.message.reply_text(
                f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔"
            )
            return
        
        db.register_user(user_id, username, first_name)
        success, result = db.activate_check(check_code, user_id, username, first_name)
        
        if not success:
            await update.message.reply_text(result)
            return
        
        check = result
        try:
            for attempt in range(3):
                try:
                    gift_message = f"🎁 {check['message']}"
                    await context.bot.send_gift(
                        user_id=user_id,
                        gift_id=check['gift_id'],
                        text=gift_message
                    )
                    break
                except Exception as e:
                    logger.error(f"Попытка {attempt + 1} отправки подарка failed: {e}")
                    if attempt == 2:
                        raise
                    await asyncio.sleep(1)
            
            await update.message.reply_text(
                f"{SPRING_BG}\n\n"
                f"✅ **Чек успешно активирован!**\n\n"
                f"🎁 **Подарок:** {check['gift_name']}\n"
                f"💝 **Отправитель:** Администратор\n\n"
                f"✨ Подарок уже в твоем профиле Telegram!"
            )
            
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"✅ **Чек активирован!**\n\n"
                     f"👤 **Активировал:** {first_name} (@{username})\n"
                     f"🎁 **Подарок:** {check['gift_name']}\n"
                     f"📦 **Код чека:** `{check_code}`"
            )
            
        except Exception as e:
            logger.error(f"Ошибка отправки подарка по чеку: {e}")
            await update.message.reply_text(
                "❌ Ошибка при отправке подарка. Администратор уже уведомлен."
            )
    except Exception as e:
        logger.error(f"Ошибка в activate_check_command: {e}")
        await update.message.reply_text("❌ Произошла ошибка. Попробуй позже.")

async def donate_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню донатов."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  💰 ПОДДЕРЖАТЬ БОТА 🔥 ║
╚══════════════════════╝

🔥 **Помоги боту развиваться!** 🔥

Твоя поддержка поможет:
✨ Улучшать функционал
🎮 Добавлять новые игры
🎁 Создавать больше подарков
🚀 Делать бота еще круче!

💎 **ВЫБЕРИ УРОВЕНЬ ПОДДЕРЖКИ:**

🥉 **Бронзовый** – 10 ⭐
   Маленькая помощь для большого будущего!

🥈 **Серебряный** – 25 ⭐
   Спасибо за поддержку! Ты лучший!

🥇 **Золотой** – 50 ⭐
   Элитная поддержка бота!

💎 **Платиновый** – 100 ⭐
   VIP поддержка! Ты легенда!

👑 **VIP** – 250 ⭐
   Королевская поддержка! Ты Бог!

⭐ **Легендарный** – 500 ⭐
   Легенда! Ты сделал мой день!

👇 **Выбери сумму доната:**
"""
        
        keyboard = [
            [InlineKeyboardButton("🥉 Бронзовый (10⭐)", callback_data="donate_bronze")],
            [InlineKeyboardButton("🥈 Серебряный (25⭐)", callback_data="donate_silver")],
            [InlineKeyboardButton("🥇 Золотой (50⭐)", callback_data="donate_gold")],
            [InlineKeyboardButton("💎 Платиновый (100⭐)", callback_data="donate_platinum")],
            [InlineKeyboardButton("👑 VIP (250⭐)", callback_data="donate_vip")],
            [InlineKeyboardButton("⭐ Легендарный (500⭐)", callback_data="donate_legend")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в donate_menu: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def donate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка доната."""
    try:
        query = update.callback_query
        await query.answer()
        
        donation_type = query.data.replace("donate_", "")
        
        if donation_type not in DONATIONS:
            await query.edit_message_text("Ошибка! Неверный тип доната.")
            return
        
        donation = DONATIONS[donation_type]
        context.user_data['donation_type'] = donation_type
        context.user_data['donation_amount'] = donation['price']
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  💰 ПОДДЕРЖКА БОТА  ║
╚══════════════════════╝

{donation['emoji']} **{donation['name']}**

💰 **Сумма:** {donation['price']} ⭐
💬 **Описание:** {donation['description']}

🔥 **Ты получишь:**
• {donation['badge']} Бейдж в профиль
• 📈 Место в топе донатеров
• 💖 Нашу бесконечную благодарность

✅ **Подтверди поддержку:**
"""
        
        keyboard = [
            [
                InlineKeyboardButton(f"✅ Поддержать за {donation['price']}⭐", callback_data="confirm_donate"),
                InlineKeyboardButton("❌ Отмена", callback_data="donate_menu")
            ]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в donate: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def confirm_donate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Подтверждение доната."""
    try:
        query = update.callback_query
        await query.answer()
        
        donation_type = context.user_data.get('donation_type')
        amount = context.user_data.get('donation_amount')
        
        if not donation_type or not amount:
            await query.edit_message_text("Ошибка! Попробуй снова.")
            return
        
        prices = [LabeledPrice(label=f"Поддержка бота ({donation_type})", amount=amount)]
        
        await context.bot.send_invoice(
            chat_id=query.message.chat_id,
            title=f"Поддержка бота",
            description=f"Спасибо за поддержку! Ты помогаешь боту развиваться!",
            payload=f"donate_{donation_type}_{amount}_{query.from_user.id}",
            provider_token=PROVIDER_TOKEN,
            currency=CURRENCY,
            prices=prices,
            max_tip_amount=0,
            suggested_tip_amounts=[]
        )
    except Exception as e:
        logger.error(f"Ошибка в confirm_donate: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def top_donors(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает топ донатеров."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        stats = db.get_stats()
        top_donors = stats.get('top_donors', [])
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  🏆 ТОП ДОНАТЕРОВ   ║
╚══════════════════════╝

👑 **Самые щедрые спонсоры:**

"""
        
        if not top_donors:
            text += "😢 Пока нет донатеров\n\nБудь первым! Поддержи бота! 🔥"
        else:
            for i, donor in enumerate(top_donors, 1):
                name = donor['name']
                if len(name) > 10:
                    name = name[:10] + "..."
                
                badge = donor.get('badge', '')
                amount = donor['donations']
                
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "📌"
                text += f"{medal} **{i}.** {badge} {name} – {amount} ⭐\n"
        
        text += f"\n💰 **Всего собрано:** {stats['total_donations']} ⭐"
        text += f"\n👥 **Всего донатеров:** {stats['donors_count']}"
        
        keyboard = [
            [InlineKeyboardButton("💰 Поддержать бота", callback_data="donate_menu")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в top_donors: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Админ панель."""
    try:
        query = update.callback_query
        await query.answer()
        
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Доступ запрещен!")
            return
        
        stats = db.get_stats()
        users = db.get_all_users_list()
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     👑 АДМИН ПАНЕЛЬ  ║
╚══════════════════════╝

**📊 ОБЩАЯ СТАТИСТИКА:**
• 👥 Пользователей: {stats['total_users']}
• 💝 Продано подарков: {stats['total_sold']}
• ⭐ Оборот звёзд: {stats['total_stars']}
• 💰 Собрано донатов: {stats['total_donations']} ⭐
• 👥 Донатеров: {stats['donors_count']}
• ⛔ Забанено: {stats['banned_count']}

**📦 СТАТИСТИКА ЧЕКОВ:**
• 📋 Всего создано: {stats['total_checks']}
• ✅ Активировано: {stats['activated_checks']}
• ⏳ Активных: {stats['active_checks']}

**📦 ПРОДАЖИ ПО ПОДАРКАМ:**
❤️ Сердце (15⭐): {stats['gifts_sold'].get('heart', 0)}
🧸 Мишка (15⭐): {stats['gifts_sold'].get('bear', 0)}
🌹 Роза (25⭐): {stats['gifts_sold'].get('rose', 0)}
🎂 Торт (50⭐): {stats['gifts_sold'].get('cake', 0)}
💐 Цветы (50⭐): {stats['gifts_sold'].get('flowers', 0)}
🏆 Кубок (100⭐): {stats['gifts_sold'].get('cup', 0)}
💍 Кольцо (100⭐): {stats['gifts_sold'].get('ring', 0)}
💎 Кристалл (100⭐): {stats['gifts_sold'].get('crystal', 0)}
🍾 Бутылка (50⭐): {stats['gifts_sold'].get('bottle', 0)}
🎄 Нов. Ёлка: {stats['gifts_sold'].get('newyear_tree', 0)}
🧸 Нов. Мишка: {stats['gifts_sold'].get('newyear_bear', 0)}
👑 Коробка: {stats['gifts_sold'].get('surprise_box', 0)}

**🎮 СТАТИСТИКА ИГР:**
🎰 Рулетка: {stats['game_stats']['roulette']['plays']} игр, {stats['game_stats']['roulette']['wins']} побед
🎯 Дартс: {stats['game_stats']['darts']['plays']} игр, {stats['game_stats']['darts']['wins']} побед
🏀 Баскетбол: {stats['game_stats']['basketball']['plays']} игр, {stats['game_stats']['basketball']['wins']} побед
⚽ Футбол: {stats['game_stats']['football']['plays']} игр, {stats['game_stats']['football']['wins']} побед

**📈 ПОСЛЕДНИЕ 5 ПОЛЬЗОВАТЕЛЕЙ:**
"""
        
        for user in users[-5:]:
            status = "⛔" if user['banned'] else "✅"
            text += f"{status} {user['first_name']} (@{user['username']}) - ID: {user['id']} - Реф: {user['referrals']}\n"
        
        keyboard = [
            [InlineKeyboardButton("📝 Создать чек", callback_data="admin_create_check")],
            [InlineKeyboardButton("📋 Все чеки", callback_data="admin_all_checks")],
            [InlineKeyboardButton("⛔ Бан / Разбан", callback_data="admin_ban_menu")],
            [InlineKeyboardButton("📨 Рассылка", callback_data="admin_mailing")],
            [InlineKeyboardButton("📊 Все пользователи", callback_data="admin_all_users")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в admin_panel: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def admin_all_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает всех пользователей."""
    try:
        query = update.callback_query
        await query.answer()
        
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Доступ запрещен!")
            return
        
        users = db.get_all_users_list()
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  📋 ВСЕ ПОЛЬЗОВАТЕЛИ ║
╚══════════════════════╝

**Всего: {len(users)}**

ID | Имя | Юзер | Рефералы | Покупки | Статус
─────────────────
"""
        
        for user in users[-20:]:  # Показываем последние 20
            status = "⛔" if user['banned'] else "✅"
            text += f"{user['id']} | {user['first_name'][:10]} | @{user['username']} | {user['referrals']} | {user['purchases']} | {status}\n"
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="admin")]]
        
        if len(text) > 4000:
            parts = [text[i:i+4000] for i in range(0, len(text), 4000)]
            for part in parts:
                await query.message.reply_text(part)
            await query.message.reply_text("✅ Список отправлен частями", reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await query.edit_message_text(
                text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
    except Exception as e:
        logger.error(f"Ошибка в admin_all_users: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def admin_mailing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню рассылки."""
    try:
        query = update.callback_query
        await query.answer()
        
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Доступ запрещен!")
            return
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  📨 РАССЫЛКА         ║
╚══════════════════════╝

**Выбери тип рассылки:**

1. Всем пользователям
2. Только активным (с покупками)
3. Только по реферальной системе

Используй команды:
/mailing_all Текст
/mailing_active Текст
/mailing_ref Текст
"""
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="admin")]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    except Exception as e:
        logger.error(f"Ошибка в admin_mailing: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def mailing_all_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Рассылка всем пользователям."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Доступ запрещен!")
        return
    
    text = ' '.join(context.args)
    if not text:
        await update.message.reply_text("Использование: /mailing_all Текст сообщения")
        return
    
    await update.message.reply_text(f"📨 Начинаю рассылку {len(db.users)} пользователям...")
    
    sent = 0
    failed = 0
    
    for uid in db.users.keys():
        if not db.is_banned(int(uid)):  # Не отправляем забаненным
            try:
                await context.bot.send_message(chat_id=int(uid), text=f"{SPRING_BG}\n\n{text}")
                sent += 1
                await asyncio.sleep(0.05)
            except Exception as e:
                failed += 1
                logger.error(f"Ошибка отправки {uid}: {e}")
    
    await update.message.reply_text(f"✅ Рассылка завершена!\nОтправлено: {sent}\nОшибок: {failed}")

async def mailing_active_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Рассылка только активным пользователям."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Доступ запрещен!")
        return
    
    text = ' '.join(context.args)
    if not text:
        await update.message.reply_text("Использование: /mailing_active Текст сообщения")
        return
    
    active_users = [uid for uid, data in db.users.items() if data.get('purchases', 0) > 0]
    
    await update.message.reply_text(f"📨 Начинаю рассылку {len(active_users)} активным пользователям...")
    
    sent = 0
    failed = 0
    
    for uid in active_users:
        if not db.is_banned(int(uid)):
            try:
                await context.bot.send_message(chat_id=int(uid), text=f"{SPRING_BG}\n\n{text}")
                sent += 1
                await asyncio.sleep(0.05)
            except Exception as e:
                failed += 1
                logger.error(f"Ошибка отправки {uid}: {e}")
    
    await update.message.reply_text(f"✅ Рассылка завершена!\nОтправлено: {sent}\nОшибок: {failed}")

async def mailing_ref_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Рассылка пользователям с рефералами."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Доступ запрещен!")
        return
    
    text = ' '.join(context.args)
    if not text:
        await update.message.reply_text("Использование: /mailing_ref Текст сообщения")
        return
    
    ref_users = [uid for uid, data in db.users.items() if len(data.get('referrals_list', [])) > 0]
    
    await update.message.reply_text(f"📨 Начинаю рассылку {len(ref_users)} пользователям с рефералами...")
    
    sent = 0
    failed = 0
    
    for uid in ref_users:
        if not db.is_banned(int(uid)):
            try:
                await context.bot.send_message(chat_id=int(uid), text=f"{SPRING_BG}\n\n{text}")
                sent += 1
                await asyncio.sleep(0.05)
            except Exception as e:
                failed += 1
                logger.error(f"Ошибка отправки {uid}: {e}")
    
    await update.message.reply_text(f"✅ Рассылка завершена!\nОтправлено: {sent}\nОшибок: {failed}")

async def admin_ban_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню бана/разбана."""
    try:
        query = update.callback_query
        await query.answer()
        
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Доступ запрещен!")
            return
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  ⛔ УПРАВЛЕНИЕ БАНАМИ ║
╚══════════════════════╝

**Команды:**
/ban ID причина - забанить
/unban ID - разбанить

**Пример:**
/ban 123456789 Спам в чате
/unban 123456789

**Текущие забаненные:**
"""
        
        banned = db.banned_users
        if banned:
            for uid, data in banned.items():
                user_data = db.users.get(uid, {})
                name = user_data.get('first_name', 'Unknown')
                text += f"• {name} (ID: {uid}) - {data['reason']} [{data['banned_at'][:10]}]\n"
        else:
            text += "• Пока нет забаненных\n"
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="admin")]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    except Exception as e:
        logger.error(f"Ошибка в admin_ban_menu: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def ban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда для бана."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ ДОСТУП ЗАПРЕЩЕН!")
        return
    
    try:
        args = context.args
        if len(args) < 1:
            await update.message.reply_text("Использование: /ban ID [причина]")
            return
        
        user_id = int(args[0])
        reason = ' '.join(args[1:]) if len(args) > 1 else "Нарушение правил"
        
        db.ban_user(user_id, reason)
        
        await update.message.reply_text(f"✅ Пользователь {user_id} забанен!\nПричина: {reason}")
        
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!\n\nПричина: {reason}"
            )
        except:
            pass
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")

async def unban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда для разбана."""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ ДОСТУП ЗАПРЕЩЕН!")
        return
    
    try:
        args = context.args
        if len(args) < 1:
            await update.message.reply_text("Использование: /unban ID")
            return
        
        user_id = int(args[0])
        
        if db.unban_user(user_id):
            await update.message.reply_text(f"✅ Пользователь {user_id} разбанен!")
            
            try:
                await context.bot.send_message(
                    chat_id=user_id,
                    text=f"{SPRING_BG}\n\n✅ ВАС РАЗБЛОКИРОВАЛИ!\n\nМожете снова пользоваться ботом."
                )
            except:
                pass
        else:
            await update.message.reply_text(f"❌ Пользователь {user_id} не найден в списке забаненных.")
        
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка: {e}")

async def admin_create_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню создания чека для админа."""
    try:
        query = update.callback_query
        await query.answer()
        
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Доступ запрещен!")
            return
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  👑 СОЗДАНИЕ ЧЕКА   ║
╚══════════════════════╝

**Выбери подарок для чека:**

💰 **В МАГАЗИНЕ:**
❤️ Сердце (14 фев) – 15 ⭐
🧸 Мишка (14 фев) – 15 ⭐
🌹 Роза – 25 ⭐
🎂 Торт – 50 ⭐
💐 Цветы – 50 ⭐
🏆 Кубок – 100 ⭐
💍 Кольцо – 100 ⭐
💎 Кристалл – 100 ⭐
🍾 Бутылка – 50 ⭐

🎄 **ТОЛЬКО В ЧЕКАХ:**
👑 Коробка сюрприз – 25 ⭐
🎄 Новогодняя ёлка – 50 ⭐
🧸 Новогодний мишка – 50 ⭐

👇 **Выбери подарок:**
"""
        
        keyboard = [
            [InlineKeyboardButton("❤️ Сердце (15⭐)", callback_data="admin_check_heart")],
            [InlineKeyboardButton("🧸 Мишка (15⭐)", callback_data="admin_check_bear")],
            [InlineKeyboardButton("👑 Коробка сюрприз (25⭐)", callback_data="admin_check_surprise_box")],
            [InlineKeyboardButton("🌹 Роза (25⭐)", callback_data="admin_check_rose")],
            [InlineKeyboardButton("🎂 Торт (50⭐)", callback_data="admin_check_cake")],
            [InlineKeyboardButton("💐 Цветы (50⭐)", callback_data="admin_check_flowers")],
            [InlineKeyboardButton("🍾 Бутылка (50⭐)", callback_data="admin_check_bottle")],
            [InlineKeyboardButton("🏆 Кубок (100⭐)", callback_data="admin_check_cup")],
            [InlineKeyboardButton("💍 Кольцо (100⭐)", callback_data="admin_check_ring")],
            [InlineKeyboardButton("💎 Кристалл (100⭐)", callback_data="admin_check_crystal")],
            [InlineKeyboardButton("🎄 Новогодняя ёлка (50⭐)", callback_data="admin_check_newyear_tree")],
            [InlineKeyboardButton("🧸 Новогодний мишка (50⭐)", callback_data="admin_check_newyear_bear")],
            [InlineKeyboardButton("🔙 Назад", callback_data="admin")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в admin_create_check: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def admin_create_check_for_gift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Создание чека для выбранного подарка (админ)."""
    try:
        query = update.callback_query
        await query.answer()
        
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Доступ запрещен!")
            return
        
        gift_key = query.data.replace("admin_check_", "")
        
        if gift_key not in GIFTS:
            await query.edit_message_text("Подарок не найден!")
            return
        
        gift = GIFTS[gift_key]
        
        check_code, error = db.create_check(ADMIN_ID, gift_key)
        
        if error:
            await query.edit_message_text(error)
            return
        
        bot_username = (await context.bot.get_me()).username
        check_link = f"https://t.me/{bot_username}?start={check_code}"
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  ✅ ЧЕК СОЗДАН      ║
╚══════════════════════╝

🎁 **Подарок:** {gift['name']}
📦 **Код чека:** `{check_code}`

🔗 **Ссылка для активации:**
`{check_link}`

💬 **Текст подарка:**
"🎁 Подарок от бота!"

📋 **Как использовать:**
1. Отправь код или ссылку получателю
2. Человек переходит по ссылке
3. Моментально получает подарок!

👇 **Выбери действие:**
"""
        
        keyboard = [
            [InlineKeyboardButton("📋 Копировать код", callback_data=f"copy_{check_code}")],
            [InlineKeyboardButton("📝 Создать еще чек", callback_data="admin_create_check")],
            [InlineKeyboardButton("📋 Все чеки", callback_data="admin_all_checks")],
            [InlineKeyboardButton("🔙 Админ панель", callback_data="admin")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в admin_create_check_for_gift: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def admin_all_checks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает все чеки (для админа)."""
    try:
        query = update.callback_query
        await query.answer()
        
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Доступ запрещен!")
            return
        
        checks = db.get_all_checks()
        
        if not checks:
            await query.edit_message_text(
                f"{SPRING_BG}\n\n📦 **Чеки не найдены**\n\nСоздайте первый чек!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("📝 Создать чек", callback_data="admin_create_check"),
                    InlineKeyboardButton("🔙 Назад", callback_data="admin")
                ]]),
                parse_mode='Markdown'
            )
            return
        
        active_checks = {code: check for code, check in checks.items() if not check['activated']}
        activated_checks = {code: check for code, check in checks.items() if check['activated']}
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║  📋 ВСЕ ЧЕКИ       ║
╚══════════════════════╝

"""
        
        if active_checks:
            text += "**⏳ АКТИВНЫЕ ЧЕКИ:**\n"
            for code, check in list(active_checks.items())[:5]:
                text += f"• `{code}` – {check['gift_name']}\n"
            if len(active_checks) > 5:
                text += f"• ...и еще {len(active_checks) - 5} чеков\n"
            text += "\n"
        
        if activated_checks:
            text += "**✅ АКТИВИРОВАННЫЕ:**\n"
            for code, check in list(activated_checks.items())[:5]:
                text += f"• `{code}` – {check['gift_name']}\n"
            if len(activated_checks) > 5:
                text += f"• ...и еще {len(activated_checks) - 5} чеков\n"
        
        text += f"\n**📊 СТАТИСТИКА:**\n"
        text += f"• Всего чеков: {len(checks)}\n"
        text += f"• Активных: {len(active_checks)}\n"
        text += f"• Активировано: {len(activated_checks)}"
        
        keyboard = [
            [InlineKeyboardButton("📝 Создать чек", callback_data="admin_create_check")],
            [InlineKeyboardButton("🔙 Админ панель", callback_data="admin")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в admin_all_checks: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def newyear_greeting(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает новогоднее поздравление."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     🎉 2026 🎉       ║
╚══════════════════════╝

❄️ **С НОВЫМ 2026 ГОДОМ!** ❄️

✨ Пусть этот год принесет:
• 🎁 Много подарков
• 💫 Море звезд
• 😊 Счастье и удачу

📅 **Дата создания бота:** {BOT_CREATION_DATE}

❄️ **С праздником, дорогие друзья!** ❄️
"""
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back")]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в newyear_greeting: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def all_gifts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает все подарки (только доступные в магазине)."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     🎁 ВСЕ ПОДАРКИ   ║
╚══════════════════════╝

**💝 14 ФЕВРАЛЯ (15 ⭐):**
❤️ Сердце – 15 ⭐
🧸 Мишка – 15 ⭐

**🌹 СРЕДНИЕ (25 ⭐):**
🌹 Роза – 25 ⭐

**✨ ПРЕМИУМ (50 ⭐):**
🎂 Торт – 50 ⭐
💐 Цветы – 50 ⭐
🍾 Бутылка – 50 ⭐

**👑 VIP (100 ⭐):**
🏆 Кубок – 100 ⭐
💍 Кольцо – 100 ⭐
💎 Кристалл – 100 ⭐

⚠️ **Коробка сюрприз и новогодние подарки**
   доступны только по чекам от администратора!

👇 **Выбери подарок:**
"""
        
        keyboard = [
            [InlineKeyboardButton("❤️ Сердце (15⭐)", callback_data="buy_heart")],
            [InlineKeyboardButton("🧸 Мишка (15⭐)", callback_data="buy_bear")],
            [InlineKeyboardButton("🌹 Роза (25⭐)", callback_data="buy_rose")],
            [InlineKeyboardButton("🎂 Торт (50⭐)", callback_data="buy_cake")],
            [InlineKeyboardButton("💐 Цветы (50⭐)", callback_data="buy_flowers")],
            [InlineKeyboardButton("🍾 Бутылка (50⭐)", callback_data="buy_bottle")],
            [InlineKeyboardButton("🏆 Кубок (100⭐)", callback_data="buy_cup")],
            [InlineKeyboardButton("💍 Кольцо (100⭐)", callback_data="buy_ring")],
            [InlineKeyboardButton("💎 Кристалл (100⭐)", callback_data="buy_crystal")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в all_gifts: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def games_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню мини-игр."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        user_id = query.from_user.id
        user_data = db.get_user_profile(user_id)
        balance = user_data.get('balance', 0) if user_data else 0
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     🎮 МИНИ-ИГРЫ     ║
╚══════════════════════╝

💰 **Твой баланс:** {balance} ⭐

🎯 **Доступные игры:**
• 🎰 Рулетка – 5 ⭐ (шанс 25%)
• 🎯 Дартс – 5 ⭐ (шанс 25%)
• 🏀 Баскетбол – 5 ⭐ (шанс 25%)
• ⚽ Футбол – 5 ⭐ (шанс 25%)

🏆 **ВЫИГРЫШ: x4 от ставки!**
   При ставке 5 ⭐ можно выиграть 20 ⭐

👇 **Выбери игру:**
"""
        
        keyboard = [
            [InlineKeyboardButton("🎰 Рулетка (5⭐)", callback_data="play_roulette")],
            [InlineKeyboardButton("🎯 Дартс (5⭐)", callback_data="play_darts")],
            [InlineKeyboardButton("🏀 Баскетбол (5⭐)", callback_data="play_basketball")],
            [InlineKeyboardButton("⚽ Футбол (5⭐)", callback_data="play_football")],
            [InlineKeyboardButton("💰 Пополнить баланс", callback_data="add_balance")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в games_menu: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает статистику."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        stats = db.get_stats()
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     📊 СТАТИСТИКА    ║
╚══════════════════════╝

**👥 ПОЛЬЗОВАТЕЛИ:**
• Всего: {stats['total_users']}
• Активных сегодня: {len([u for u in db.users.values() if u.get('purchases', 0) > 0])}

**💝 ПРОДАЖИ:**
• Всего подарков: {stats['total_sold']}
• Оборот звёзд: {stats['total_stars']} ⭐

**💰 ДОНАТЫ:**
• Всего собрано: {stats['total_donations']} ⭐
• Всего донатеров: {stats['donors_count']}

**📦 ПО КАТЕГОРИЯМ:**
❤️ Сердце: {stats['gifts_sold'].get('heart', 0)}
🧸 Мишка: {stats['gifts_sold'].get('bear', 0)}
🌹 Роза: {stats['gifts_sold'].get('rose', 0)}
🎂 Торт: {stats['gifts_sold'].get('cake', 0)}
💐 Цветы: {stats['gifts_sold'].get('flowers', 0)}
🏆 Кубок: {stats['gifts_sold'].get('cup', 0)}
💍 Кольцо: {stats['gifts_sold'].get('ring', 0)}
💎 Кристалл: {stats['gifts_sold'].get('crystal', 0)}
🍾 Бутылка: {stats['gifts_sold'].get('bottle', 0)}
👑 Коробка: {stats['gifts_sold'].get('surprise_box', 0)}
🎄 Ёлка: {stats['gifts_sold'].get('newyear_tree', 0)}
🧸 НГ Мишка: {stats['gifts_sold'].get('newyear_bear', 0)}

**🎮 СТАТИСТИКА ИГР:**
🎰 Рулетка: {stats['game_stats']['roulette']['plays']} игр, {stats['game_stats']['roulette']['wins']} побед
🎯 Дартс: {stats['game_stats']['darts']['plays']} игр, {stats['game_stats']['darts']['wins']} побед
🏀 Баскетбол: {stats['game_stats']['basketball']['plays']} игр, {stats['game_stats']['basketball']['wins']} побед
⚽ Футбол: {stats['game_stats']['football']['plays']} игр, {stats['game_stats']['football']['wins']} побед

**📈 ПРОДАЖИ ПО ДНЯМ:**
"""
        
        sorted_days = sorted(stats['daily_sales'].items(), reverse=True)[:5]
        for day, amount in sorted_days:
            text += f"• {day}: {amount} ⭐\n"
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back")]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в show_stats: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает профиль пользователя."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        user_id = query.from_user.id
        user_data = db.get_user_profile(user_id)
        
        if not user_data:
            await query.edit_message_text("Профиль не найден!")
            return
        
        referrals = len(user_data.get('referrals_list', []))
        earnings = user_data.get('referral_earnings', 0)
        
        game_stats = user_data.get('game_stats', {})
        total_games = sum(g.get('plays', 0) for g in game_stats.values())
        total_wins = sum(g.get('wins', 0) for g in game_stats.values())
        win_rate = (total_wins / total_games * 100) if total_games > 0 else 0
        
        activated_checks = user_data.get('activated_checks', [])
        donations = user_data.get('donations', 0)
        donation_badge = user_data.get('donation_badge', '')
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     👤 МОЙ ПРОФИЛЬ   ║
╚══════════════════════╝

**🆔 ID:** `{user_id}`
**👤 Имя:** {user_data['first_name']} {donation_badge}
**📱 Username:** @{user_data['username']}

**💰 ИГРОВОЙ БАЛАНС:** {user_data.get('balance', 0)} ⭐
**💝 ДОНАТОВ:** {donations} ⭐
**📦 АКТИВИРОВАНО ЧЕКОВ:** {len(activated_checks)}

**📊 МОЯ СТАТИСТИКА:**
• Куплено подарков: {user_data['purchases']}
• Потрачено звёзд: {user_data['total_spent']} ⭐
• 👥 Приглашено друзей: {referrals}
• 💰 Заработано с рефералов: {earnings} ⭐

**🎮 СТАТИСТИКА ИГР:**
• Всего игр: {total_games}
• Побед: {total_wins}
• Процент побед: {win_rate:.1f}%

**🎁 ПОСЛЕДНИЕ ПОКУПКИ:**
"""
        
        for purchase in user_data['purchased_gifts'][-3:]:
            gift_name = GIFTS.get(purchase['gift'], {}).get('name', 'Подарок')
            text += f"• {gift_name} — {purchase['price']}⭐\n"
        
        if not user_data['purchased_gifts']:
            text += "• Пока нет покупок\n"
        
        keyboard = [
            [InlineKeyboardButton("🔗 Реферальная ссылка", callback_data="ref_link")],
            [InlineKeyboardButton("🎮 Игровая статистика", callback_data="game_stats")],
            [InlineKeyboardButton("📦 Мои чеки", callback_data="my_activated_checks")],
            [InlineKeyboardButton("💰 Поддержать бота", callback_data="donate_menu")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в profile: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def my_activated_checks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает активированные чеки пользователя."""
    try:
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        user_data = db.get_user_profile(user_id)
        
        if not user_data:
            await query.edit_message_text("Профиль не найден!")
            return
        
        activated_checks = user_data.get('activated_checks', [])
        
        if not activated_checks:
            await query.edit_message_text(
                f"{SPRING_BG}\n\n📦 **У вас пока нет активированных чеков**",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 Назад", callback_data="profile")
                ]]),
                parse_mode='Markdown'
            )
            return
        
        text = f"{SPRING_BG}\n╔══════════════════════╗\n║  📦 МОИ ЧЕКИ       ║\n╚══════════════════════╝\n\n"
        
        for check in activated_checks[-10:]:
            text += f"• {check['gift_name']} – {check['activated_at'][:10]}\n"
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="profile")]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в my_activated_checks: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def game_stats_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает подробную статистику игр пользователя."""
    try:
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        user_data = db.get_user_profile(user_id)
        
        if not user_data:
            await query.edit_message_text("Профиль не найден!")
            return
        
        game_stats = user_data.get('game_stats', {})
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     🎮 СТАТИСТИКА ИГР  ║
╚══════════════════════╝

**💰 Текущий баланс:** {user_data.get('balance', 0)} ⭐

**🎰 РУЛЕТКА:**
• Игр: {game_stats.get('roulette', {}).get('plays', 0)}
• Побед: {game_stats.get('roulette', {}).get('wins', 0)}

**🎯 ДАРТС:**
• Игр: {game_stats.get('darts', {}).get('plays', 0)}
• Побед: {game_stats.get('darts', {}).get('wins', 0)}

**🏀 БАСКЕТБОЛ:**
• Игр: {game_stats.get('basketball', {}).get('plays', 0)}
• Побед: {game_stats.get('basketball', {}).get('wins', 0)}

**⚽ ФУТБОЛ:**
• Игр: {game_stats.get('football', {}).get('plays', 0)}
• Побед: {game_stats.get('football', {}).get('wins', 0)}
"""
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="profile")]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в game_stats_detail: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def ref_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает реферальную ссылку."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        user_id = query.from_user.id
        bot_username = (await context.bot.get_me()).username
        
        user_data = db.get_user_profile(user_id)
        if user_data and 'ref_link' in user_data:
            ref_code = user_data['ref_link']
        else:
            ref_code = f"ref_{user_id}"
        
        ref_url = f"https://t.me/{bot_username}?start={ref_code}"
        
        referrals = len(user_data.get('referrals_list', []))
        earnings = user_data.get('referral_earnings', 0)
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     🔗 РЕФЕРАЛЫ      ║
╚══════════════════════╝

**Твоя реферальная ссылка:**
`{ref_url}`

**📊 СТАТИСТИКА:**
• Приглашено друзей: {referrals}
• Заработано с рефералов: {earnings} ⭐
• Бонус: 5% от покупок

**💡 Как это работает:**
1. Отправь ссылку друзьям
2. Друг переходит по ссылке
3. Ты получаешь 5% от его покупок

👇 **Нажми чтобы копировать ссылку**
"""
        
        keyboard = [
            [InlineKeyboardButton("📋 Копировать ссылку", callback_data=f"copy_{ref_url}")],
            [InlineKeyboardButton("🔙 Назад", callback_data="profile")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в ref_link: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def buy_gift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Покупка подарка."""
    try:
        query = update.callback_query
        await query.answer()
        
        gift_key = query.data.replace("buy_", "")
        
        if gift_key not in GIFTS:
            await query.message.reply_text("Подарок не найден!")
            return
        
        if not GIFTS[gift_key].get('available_in_shop', True):
            await query.edit_message_text(
                f"{SPRING_BG}\n\n❌ Этот подарок недоступен в магазине!\nОн доступен только по чекам от администратора."
            )
            return
        
        gift = GIFTS[gift_key]
        context.user_data['gift_key'] = gift_key
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     💝 ПОКУПКА       ║
╚══════════════════════╝

**{gift['name']}**
💰 Цена: {gift['price']} ⭐

📦 **В наличии:** Да
✨ **Категория:** {gift['category']}

⚠️ **После оплаты подарок сразу придет в твой профиль!**

✅ **Подтверди покупку:**
"""
        
        keyboard = [
            [
                InlineKeyboardButton(f"✅ Купить за {gift['price']} ⭐", callback_data="confirm_payment"),
                InlineKeyboardButton("❌ Отмена", callback_data="back")
            ]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в buy_gift: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def confirm_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Подтверждение и отправка инвойса."""
    try:
        query = update.callback_query
        await query.answer()
        
        gift_key = context.user_data.get('gift_key', 'heart')
        
        if gift_key not in GIFTS:
            await query.edit_message_text("Ошибка! Подарок не найден.")
            return
        
        gift = GIFTS[gift_key]
        prices = [LabeledPrice(label=gift['name'], amount=gift['price'])]
        
        await context.bot.send_invoice(
            chat_id=query.message.chat_id,
            title=gift['name'],
            description=f"Покупка подарка {gift['name']}",
            payload=f"gift_{gift_key}_{query.from_user.id}",
            provider_token=PROVIDER_TOKEN,
            currency=CURRENCY,
            prices=prices,
            max_tip_amount=0,
            suggested_tip_amounts=[]
        )
    except Exception as e:
        logger.error(f"Ошибка в confirm_payment: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def pre_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Проверка платежа."""
    try:
        query = update.pre_checkout_query
        await query.answer(ok=True)
    except Exception as e:
        logger.error(f"Ошибка в pre_checkout: {e}")

async def successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Успешная оплата."""
    try:
        message = update.message
        user_id = message.from_user.id
        user_name = message.from_user.full_name
        username = message.from_user.username or "нет_юзернейма"
        
        payload = message.successful_payment.invoice_payload
        parts = payload.split('_')
        
        if parts[0] == 'balance':
            amount = int(parts[1])
            user_data = db.get_user_profile(user_id)
            if user_data:
                if 'balance' not in user_data:
                    user_data['balance'] = 0
                user_data['balance'] += amount
                db.save_data()
            
            await message.reply_text(
                f"{SPRING_BG}\n\n"
                f"✅ **Баланс пополнен!**\n\n"
                f"💰 Начислено: +{amount} ⭐\n"
                f"💎 Текущий баланс: {user_data.get('balance', 0)} ⭐\n\n"
                f"🎮 **Можешь играть в мини-игры!**"
            )
            
        elif parts[0] == 'donate':
            donation_type = parts[1]
            amount = int(parts[2])
            
            donation_id = db.record_donation(user_id, username, user_name, amount, donation_type)
            donation = DONATIONS[donation_type]
            
            await message.reply_text(
                f"{SPRING_BG}\n\n"
                f"🔥 **СПАСИБО ЗА ПОДДЕРЖКУ!** 🔥\n\n"
                f"{donation['emoji']} **{donation['name']}**\n"
                f"💰 **Сумма:** {amount} ⭐\n\n"
                f"✨ Ты получил бейдж {donation['badge']} в профиль!\n"
                f"📈 Ты в топе донатеров!\n\n"
                f"**Спасибо что помогаешь боту развиваться!** ❤️"
            )
            
            await context.bot.send_message(
                chat_id=ADMIN_ID,
                text=f"💰 **НОВЫЙ ДОНАТ!** 🔥\n\n"
                     f"👤 **Пользователь:** {user_name} (@{username})\n"
                     f"🎁 **Тип:** {donation['name']}\n"
                     f"💎 **Сумма:** {amount} ⭐\n"
                     f"🏆 **Всего донатов:** {db.total_donations} ⭐"
            )
            
        else:
            gift_key = parts[1]
            
            if gift_key not in GIFTS:
                await message.reply_text("Ошибка! Подарок не найден.")
                return
            
            gift = GIFTS[gift_key]
            price = gift['price']
            
            try:
                for attempt in range(3):
                    try:
                        await context.bot.send_gift(
                            user_id=user_id,
                            gift_id=gift['id'],
                            text=f"🎁 Подарок от бота! Спасибо за покупку! ✨"
                        )
                        break
                    except Exception as e:
                        logger.error(f"Попытка {attempt + 1} отправки подарка failed: {e}")
                        if attempt == 2:
                            raise
                        await asyncio.sleep(1)
                
                db.record_purchase(user_id, gift_key, price)
                stats = db.get_stats()
                
                await message.reply_text(
                    f"{SPRING_BG}\n\n"
                    f"✅ **Покупка успешна!**\n\n"
                    f"{gift['name']} отправлен в твой профиль!\n"
                    f"Потрачено: {price} ⭐\n\n"
                    f"📊 **Статистика бота:**\n"
                    f"• Всего продаж: {stats['total_sold']}\n"
                    f"• Оборот: {stats['total_stars']} ⭐"
                )
                
                if user_id != ADMIN_ID:
                    await context.bot.send_message(
                        chat_id=ADMIN_ID,
                        text=f"💰 **НОВАЯ ПРОДАЖА!**\n\n"
                             f"Пользователь: {user_name} (ID: {user_id})\n"
                             f"Подарок: {gift['name']}\n"
                             f"Цена: {price} ⭐\n"
                             f"Всего продаж: {stats['total_sold']}\n"
                             f"Оборот: {stats['total_stars']} ⭐"
                    )
                
            except Exception as e:
                logger.error(f"Ошибка отправки подарка: {e}")
                await message.reply_text(
                    "❌ Ошибка при отправке подарка. Администратор уже уведомлен."
                )
                
                await context.bot.send_message(
                    chat_id=ADMIN_ID,
                    text=f"⚠️ **ОШИБКА ОТПРАВКИ!**\n\n"
                         f"Пользователь: {user_name}\n"
                         f"Подарок: {gift['name']}\n"
                         f"Ошибка: {str(e)}"
                )
    except Exception as e:
        logger.error(f"Ошибка в successful_payment: {e}")

async def play_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Запуск игры."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        game_key = query.data.replace("play_", "")
        
        if game_key not in GAMES:
            await query.edit_message_text("Игра не найдена!")
            return
        
        game = GAMES[game_key]
        user_id = query.from_user.id
        user_data = db.get_user_profile(user_id)
        
        if not user_data:
            await query.edit_message_text("Ошибка! Профиль не найден.")
            return
        
        balance = user_data.get('balance', 0)
        
        if balance < game['price']:
            await query.edit_message_text(
                f"{SPRING_BG}\n\n"
                f"❌ Недостаточно средств!\n\n"
                f"💰 Твой баланс: {balance} ⭐\n"
                f"💎 Нужно: {game['price']} ⭐\n\n"
                f"Пополни баланс в меню игр!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("💰 Пополнить", callback_data="add_balance"),
                    InlineKeyboardButton("🔙 Назад", callback_data="games_menu")
                ]])
            )
            return
        
        context.user_data['current_game'] = game_key
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     {game['emoji']} {game['name']}    ║
╚══════════════════════╝

💰 **Ставка:** {game['price']} ⭐
🏆 **Выигрыш:** {game['price'] * game['win_multiplier']} ⭐
🎲 **Шанс:** 25%

❓ **Готов сыграть?**

👇 **Подтверди:**
"""
        
        keyboard = [
            [
                InlineKeyboardButton(f"✅ Играть за {game['price']}⭐", callback_data="confirm_game"),
                InlineKeyboardButton("❌ Отмена", callback_data="games_menu")
            ]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в play_game: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def confirm_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Подтверждение и запуск игры."""
    try:
        query = update.callback_query
        await query.answer()
        
        game_key = context.user_data.get('current_game')
        
        if not game_key or game_key not in GAMES:
            await query.edit_message_text("Ошибка! Игра не найдена.")
            return
        
        game = GAMES[game_key]
        user_id = query.from_user.id
        
        won = random.random() < game['win_chance']
        winnings = game['price'] * game['win_multiplier'] if won else 0
        
        db.record_game_play(user_id, game_key, won, winnings)
        
        user_data = db.get_user_profile(user_id)
        balance = user_data.get('balance', 0)
        
        if won:
            result_text = f"""
{SPRING_BG}
╔══════════════════════╗
║        🎉 ПОБЕДА      ║
╚══════════════════════╝

{game['emoji']} **{game['name']}**

✨ **Ты выиграл!** ✨
💰 Выигрыш: +{winnings} ⭐
💸 Ставка: -{game['price']} ⭐
📈 Чистый доход: +{winnings - game['price']} ⭐

💰 **Новый баланс:** {balance} ⭐
"""
        else:
            result_text = f"""
{SPRING_BG}
╔══════════════════════╗
║        😔 ПРОИГРЫШ   ║
╚══════════════════════╝

{game['emoji']} **{game['name']}**

😢 **В этот раз не повезло...**
💸 Потеряно: -{game['price']} ⭐

💰 **Новый баланс:** {balance} ⭐

🍀 **Попробуй еще раз!**
"""
        
        keyboard = [
            [InlineKeyboardButton("🎮 Играть еще", callback_data=f"play_{game_key}")],
            [InlineKeyboardButton("🎲 Другие игры", callback_data="games_menu")],
            [InlineKeyboardButton("🔙 Главное меню", callback_data="back")]
        ]
        
        await query.edit_message_text(
            result_text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в confirm_game: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def add_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Пополнение баланса для игр."""
    try:
        query = update.callback_query
        await query.answer()
        
        # Проверяем на бан
        if query.from_user.id != ADMIN_ID and db.is_banned(query.from_user.id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     💰 ПОПОЛНЕНИЕ    ║
╚══════════════════════╝

**Выбери сумму для пополнения:**

💎 10 ⭐ – 10 звёзд
💎 25 ⭐ – 25 звёзд  
💎 50 ⭐ – 50 звёзд
💎 100 ⭐ – 100 звёзд

👇 **Нажми на сумму:**
"""
        
        keyboard = [
            [InlineKeyboardButton("💎 10 ⭐", callback_data="buy_balance_10")],
            [InlineKeyboardButton("💎 25 ⭐", callback_data="buy_balance_25")],
            [InlineKeyboardButton("💎 50 ⭐", callback_data="buy_balance_50")],
            [InlineKeyboardButton("💎 100 ⭐", callback_data="buy_balance_100")],
            [InlineKeyboardButton("🔙 Назад", callback_data="games_menu")]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в add_balance: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def buy_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Покупка баланса для игр."""
    try:
        query = update.callback_query
        await query.answer()
        
        amount = int(query.data.replace("buy_balance_", ""))
        context.user_data['balance_amount'] = amount
        context.user_data['purchase_type'] = 'balance'
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     💰 ПОПОЛНЕНИЕ    ║
╚══════════════════════╝

**Пополнение баланса на {amount} ⭐**

💰 Сумма: {amount} ⭐
📱 Способ: Telegram Stars

✅ **Подтверди покупку:**
"""
        
        keyboard = [
            [
                InlineKeyboardButton(f"✅ Купить за {amount} ⭐", callback_data="confirm_balance_payment"),
                InlineKeyboardButton("❌ Отмена", callback_data="add_balance")
            ]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в buy_balance: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def confirm_balance_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Подтверждение покупки баланса."""
    try:
        query = update.callback_query
        await query.answer()
        
        amount = context.user_data.get('balance_amount', 10)
        
        prices = [LabeledPrice(label=f"Пополнение баланса на {amount} ⭐", amount=amount)]
        
        await context.bot.send_invoice(
            chat_id=query.message.chat_id,
            title=f"Пополнение баланса на {amount} ⭐",
            description=f"Пополнение игрового баланса на {amount} звезд",
            payload=f"balance_{amount}_{query.from_user.id}",
            provider_token=PROVIDER_TOKEN,
            currency=CURRENCY,
            prices=prices,
            max_tip_amount=0,
            suggested_tip_amounts=[]
        )
    except Exception as e:
        logger.error(f"Ошибка в confirm_balance_payment: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

async def back(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Возврат в главное меню."""
    try:
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        first_name = query.from_user.first_name
        
        # Проверяем на бан
        if user_id != ADMIN_ID and db.is_banned(user_id):
            await query.edit_message_text(f"{SPRING_BG}\n\n⛔ ВЫ ЗАБЛОКИРОВАНЫ!⛔")
            return
        
        user_data = db.get_user_profile(user_id)
        badge = user_data.get('donation_badge', '') if user_data else ''
        
        stats = db.get_stats()
        
        text = f"""
{SPRING_BG}
╔══════════════════════╗
║     🎁 SHOP BOT 🎁    ║
╚══════════════════════╝

🌟 **{first_name}, добро пожаловать! {badge}** 🌟

📊 **СТАТИСТИКА БОТА:**
• 👥 Пользователей: **{stats['total_users']}**
• 💝 Продано подарков: **{stats['total_sold']}**
• ⭐ Оборот звёзд: **{stats['total_stars']}**
• 💰 Собрано донатов: **{stats['total_donations']} ⭐**

🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸🌸

👇 **Выбери действие:**
"""
        
        keyboard = [
            [InlineKeyboardButton("🎁 Все подарки", callback_data="all_gifts")],
            [InlineKeyboardButton("🎮 Мини-игры", callback_data="games_menu")],
            [InlineKeyboardButton("💰 ПОДДЕРЖАТЬ БОТА 🔥", callback_data="donate_menu")],
            [InlineKeyboardButton("🏆 Топ донатеров", callback_data="top_donors")],
            [InlineKeyboardButton("🎉 С Новым 2026 Годом!", callback_data="newyear")],
            [InlineKeyboardButton("📊 Статистика", callback_data="stats")],
            [InlineKeyboardButton("👤 Мой профиль", callback_data="profile")],
            [InlineKeyboardButton("🔗 Реферальная ссылка", callback_data="ref_link")],
        ]
        
        if user_id == ADMIN_ID:
            keyboard.append([InlineKeyboardButton("👑 Админ панель", callback_data="admin")])
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Ошибка в back: {e}")
        await query.edit_message_text("❌ Произошла ошибка. Попробуй позже.")

def main():
    """Запуск бота."""
    try:
        request = HTTPXRequest(
            connection_pool_size=CONNECTION_POOL_SIZE,
            connect_timeout=CONNECT_TIMEOUT,
            read_timeout=READ_TIMEOUT,
            write_timeout=WRITE_TIMEOUT,
            pool_timeout=POOL_TIMEOUT
        )
        
        application = Application.builder().token(BOT_TOKEN).request(request).build()

        # Основные команды
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("ban", ban_command))
        application.add_handler(CommandHandler("unban", unban_command))
        application.add_handler(CommandHandler("mailing_all", mailing_all_command))
        application.add_handler(CommandHandler("mailing_active", mailing_active_command))
        application.add_handler(CommandHandler("mailing_ref", mailing_ref_command))
        
        # Callback handlers
        application.add_handler(CallbackQueryHandler(all_gifts, pattern="^all_gifts$"))
        application.add_handler(CallbackQueryHandler(games_menu, pattern="^games_menu$"))
        application.add_handler(CallbackQueryHandler(donate_menu, pattern="^donate_menu$"))
        application.add_handler(CallbackQueryHandler(top_donors, pattern="^top_donors$"))
        application.add_handler(CallbackQueryHandler(newyear_greeting, pattern="^newyear$"))
        application.add_handler(CallbackQueryHandler(show_stats, pattern="^stats$"))
        application.add_handler(CallbackQueryHandler(profile, pattern="^profile$"))
        application.add_handler(CallbackQueryHandler(game_stats_detail, pattern="^game_stats$"))
        application.add_handler(CallbackQueryHandler(my_activated_checks, pattern="^my_activated_checks$"))
        application.add_handler(CallbackQueryHandler(ref_link, pattern="^ref_link$"))
        application.add_handler(CallbackQueryHandler(admin_panel, pattern="^admin$"))
        application.add_handler(CallbackQueryHandler(admin_create_check, pattern="^admin_create_check$"))
        application.add_handler(CallbackQueryHandler(admin_all_checks, pattern="^admin_all_checks$"))
        application.add_handler(CallbackQueryHandler(admin_ban_menu, pattern="^admin_ban_menu$"))
        application.add_handler(CallbackQueryHandler(admin_mailing, pattern="^admin_mailing$"))
        application.add_handler(CallbackQueryHandler(admin_all_users, pattern="^admin_all_users$"))
        application.add_handler(CallbackQueryHandler(add_balance, pattern="^add_balance$"))
        application.add_handler(CallbackQueryHandler(back, pattern="^back$"))
        
        # Donate handlers
        for donate_type in DONATIONS.keys():
            application.add_handler(CallbackQueryHandler(donate, pattern=f"^donate_{donate_type}$"))
        
        application.add_handler(CallbackQueryHandler(confirm_donate, pattern="^confirm_donate$"))
        
        # Admin check handlers
        for gift_key in GIFTS.keys():
            application.add_handler(CallbackQueryHandler(admin_create_check_for_gift, pattern=f"^admin_check_{gift_key}$"))
        
        # Game handlers
        for game_key in GAMES.keys():
            application.add_handler(CallbackQueryHandler(play_game, pattern=f"^play_{game_key}$"))
        
        application.add_handler(CallbackQueryHandler(confirm_game, pattern="^confirm_game$"))
        
        # Balance purchase handlers
        for amount in [10, 25, 50, 100]:
            application.add_handler(CallbackQueryHandler(buy_balance, pattern=f"^buy_balance_{amount}$"))
        
        application.add_handler(CallbackQueryHandler(confirm_balance_payment, pattern="^confirm_balance_payment$"))
        
        # Gift purchase handlers
        for gift_key in GIFTS.keys():
            if GIFTS[gift_key].get('available_in_shop', True):
                application.add_handler(CallbackQueryHandler(buy_gift, pattern=f"^buy_{gift_key}$"))
        
        application.add_handler(CallbackQueryHandler(confirm_payment, pattern="^confirm_payment$"))
        application.add_handler(PreCheckoutQueryHandler(pre_checkout))
        application.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment))

        print("╔══════════════════════════╗")
        print("║   🎁 БОТ ЗАПУЩЕН!       ║")
        print("╚══════════════════════════╝")
        print(f"👑 Админ ID: {ADMIN_ID}")
        print(f"💝 Всего подарков: {len(GIFTS)}")
        print(f"🎮 Мини-игр: {len(GAMES)}")
        print(f"💰 Уровней донатов: {len(DONATIONS)}")
        print(f"📅 Дата создания: {BOT_CREATION_DATE}")
        print("🌸 Весенний фон активен")
        print("📦 Система чеков активна (только для админа)")
        print("⛔ Система банов активна")
        print("✅ Таймауты увеличены для стабильной работы")
        
        application.run_polling(
            drop_pending_updates=True,
            allowed_updates=['message', 'callback_query', 'pre_checkout_query'],
            close_loop=False
        )
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске: {e}")
        print(f"❌ Ошибка запуска: {e}")
        print("🔄 Перезапусти бота через 5 секунд...")
        time.sleep(5)
        main()

if __name__ == "__main__":
    import time
    main()