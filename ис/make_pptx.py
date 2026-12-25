from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BG = RGBColor(5, 7, 15)
CARD = RGBColor(15, 23, 42)
CYAN = RGBColor(0, 240, 255)
PURPLE = RGBColor(168, 85, 247)
WHITE = RGBColor(241, 245, 249)
MUTED = RGBColor(148, 163, 184)
GREEN = RGBColor(74, 222, 128)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

def add_bg(slide):
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    bg.line.fill.background()

def add_text(slide, text, left, top, width, height, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.bold = bold
    r.font.name = 'Segoe UI'
    return tb

def add_card(slide, left, top, width, height, title, body, num=""):
    box = slide.shapes.add_shape(5, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = CARD
    box.line.color.rgb = RGBColor(30, 41, 59)
    add_text(slide, num, left + 0.3, top + 0.2, 1, 0.4, 14, CYAN, True)
    add_text(slide, title, left + 0.3, top + 0.6, width - 0.6, 0.6, 18, WHITE, True)
    add_text(slide, body, left + 0.3, top + 1.25, width - 0.6, height - 1.4, 12, MUTED)

def add_header(slide, section, title, num):
    add_text(slide, section, 0.8, 0.4, 6, 0.4, 11, CYAN, True)
    add_text(slide, title, 0.8, 0.8, 11, 0.8, 30, WHITE, True)
    add_text(slide, f"CYBER ARENA · v1.0.0", 10.2, 0.4, 2.5, 0.4, 10, MUTED, False, PP_ALIGN.RIGHT)
    add_text(slide, f"CyberArena · ИС компьютерного клуба", 0.8, 7.0, 6, 0.3, 10, MUTED)
    add_text(slide, f"{num:02d} / 16", 11.8, 7.0, 1, 0.3, 10, MUTED, False, PP_ALIGN.RIGHT)

# 1. Title
s = prs.slides.add_slide(blank); add_bg(s)
add_text(s, "УЧЕБНЫЙ ПРОЕКТ · 2026", 0.8, 0.8, 6, 0.4, 12, CYAN, True)
add_text(s, "CyberArena", 0.8, 1.6, 11, 1.4, 60, WHITE, True)
add_text(s, "информационная система\nкомпьютерного клуба", 0.8, 3.1, 8, 1.2, 28, CYAN, True)
add_text(s, "Зоны и ПК · онлайн-бронирование · 16 тарифов · бар · личный кабинет · админ-панель", 0.8, 4.6, 11, 0.6, 16, MUTED)
add_text(s, "Выполнил: [ФИО, группа]\nВерсия веб-сервиса · v1.0.0", 0.8, 5.8, 6, 0.8, 14, WHITE)

# 2. Relevance
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "01 · АКТУАЛЬНОСТЬ И ЦЕЛЬ", "Зачем клубу собственная ИС", 2)
cards = [
    ("01", "Учёт зон и ПК", "Зоны Standard, VIP, PS5 и live-статусы free / busy / maintenance."),
    ("02", "Клиенту — один сервис", "Бронь ПК, тариф, время, бар и история заказов в кабинете."),
    ("03", "Владельцу — контроль", "Статусы ПК, баланс клиентов, все брони, зоны и тарифы."),
    ("ЦЕЛЬ", "Единая ИС по ER-модели", "От витрины и бронирования до бара и админ-панели."),
    ("6", "таблиц БД", "Users, Zones, Computers, tariffs, Bookings, orders."),
    ("16", "тарифов", "Почасовые, пакеты, ночные, VIP, PS5, буткемп, 24/7."),
]
for i, (n, t, b) in enumerate(cards):
    add_card(s, 0.8 + (i % 3) * 4.0, 1.9 + (i // 3) * 2.4, 3.7, 2.1, t, b, n)

# 3. Features
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "02 · ВОЗМОЖНОСТИ", "Что умеет сайт", 3)
feats = [
    ("01", "Зоны и компьютеры", "3 зоны, характеристики железа, статусы ПК."),
    ("02", "16 тарифов", "Почасовые, пакеты, ночные, VIP, PS5, суточные."),
    ("03", "Онлайн-бронирование", "Выбор ПК, тарифа и времени, расчёт end_time."),
    ("04", "Личный кабинет и бар", "История броней и заказ напитков/снеков (orders)."),
    ("05", "Отмена и возврат", "Возврат средств на баланс и освобождение ПК."),
    ("06", "Админ-панель", "ПК, пользователи, зоны, тарифы, брони, заказы."),
]
for i, (n, t, b) in enumerate(feats):
    add_card(s, 0.8 + (i % 3) * 4.0, 1.9 + (i // 3) * 2.4, 3.7, 2.1, t, b, n)

# 4. Zones
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "03 · ГЛАВНАЯ И ЗОНЫ", "Зоны, которым можно доверять", 4)
add_text(s, "• Hero-статистика: RTX 4070 Ti, 240 Hz, 16 тарифов, 24/7\n• Зоны: Standard 150 ₽/ч, VIP 300 ₽/ч, PS5 Zone 250 ₽/ч\n• Индикация статусов ПК: free / busy / maintenance\n• Витрина и тарифы доступны без регистрации", 0.8, 2.0, 6.5, 2.5, 16, WHITE)
box = s.shapes.add_shape(5, Inches(7.6), Inches(1.9), Inches(5.0), Inches(4.3)); box.fill.solid(); box.fill.fore_color.rgb = CARD; box.line.color.rgb = CYAN
add_text(s, "[Вставить скриншот главной:\nзоны + форма брони]", 7.9, 3.5, 4.4, 1.2, 16, MUTED, True, PP_ALIGN.CENTER)

# 5. Tariffs
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "04 · КАТАЛОГ ТАРИФОВ", "16 тарифов и пакетов", 5)
add_text(s, "• Почасовой Стандарт 150 ₽ / VIP 300 ₽\n• 2 ч (260 ₽), 3 ч (380 ₽), Дневной 5 ч (550 ₽)\n• Утренний 08:00–14:00 (450 ₽), Студенческий (280 ₽)\n• Ночной 22:00–08:00 (850 ₽), Абонемент 10 ч (1200 ₽)\n• Выходные 12 ч (1100 ₽), VIP 3 ч (750 ₽), VIP Ночной (1500 ₽)\n• Буткемп 10 ч VIP (2200 ₽), PS5 1 ч (250 ₽) / 3 ч (650 ₽)\n• Суточный безлимит 24/7 (1800 ₽)\n• Клик по тарифу подставляет его в форму брони", 0.8, 2.0, 11.5, 4.2, 15, WHITE)

# 6. Booking
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "05 · ОНЛАЙН-БРОНИРОВАНИЕ", "Бронь за 3 шага", 6)
add_text(s, "1. Выбор свободного ПК (status = 'free')\n2. Выбор тарифа из 16 вариантов\n3. Указание времени старта\n→ Сервер считает end_time = start + duration_minutes\n→ Проверка balance >= price\n→ Запись в Bookings, списание, ПК → busy", 0.8, 2.0, 6.5, 3.5, 16, WHITE)
box = s.shapes.add_shape(5, Inches(7.6), Inches(1.9), Inches(5.0), Inches(4.3)); box.fill.solid(); box.fill.fore_color.rgb = CARD; box.line.color.rgb = CYAN
add_text(s, "[Скриншот формы\nбронирования]", 7.9, 3.5, 4.4, 1.2, 16, MUTED, True, PP_ALIGN.CENTER)

# 7. Cabinet
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "06 · ЛИЧНЫЙ КАБИНЕТ И БАР", "Один раз вошёл — всё под рукой", 7)
add_text(s, "• История броней: зона, ПК, тариф, время, сумма\n• Статусы: active / completed / cancelled\n• Заказ из бара к активной брони (orders):\n   Coca-Cola 100 ₽, Чипсы 120 ₽, Энергетик 150 ₽\n• Автопересчёт Bookings.total_price и баланса\n• Отмена брони с возвратом средств", 0.8, 2.0, 6.5, 3.5, 16, WHITE)
box = s.shapes.add_shape(5, Inches(7.6), Inches(1.9), Inches(5.0), Inches(4.3)); box.fill.solid(); box.fill.fore_color.rgb = CARD; box.line.color.rgb = CYAN
add_text(s, "[Скриншот /bookings]", 7.9, 3.5, 4.4, 1.2, 16, MUTED, True, PP_ALIGN.CENTER)

# 8-9. Admin
for idx, (sec, title, bullets) in enumerate([
    ("07 · АДМИН-ПАНЕЛЬ", "Весь клуб — на одном экране", "• Смена статусов ПК (free/busy/maintenance)\n• Пользователи: email, роль, баланс, «Пополнить»\n• Таблица зон Zones\n• Таблица тарифов tariffs (16 шт.)\n• Изменения сразу видны на сайте"),
    ("08 · БРОНИ И ЗАКАЗЫ", "Прозрачная история операций", "• Все брони через JOIN 4 таблиц\n• Пользователь, ПК, зона, тариф, время, сумма\n• Таблица заказов бара orders по booking_id\n• Контроль активных и отменённых броней\n• Доступ только для роли admin"),
]):
    s = prs.slides.add_slide(blank); add_bg(s); add_header(s, sec, title, 8 + idx)
    add_text(s, bullets, 0.8, 2.0, 6.5, 3.5, 16, WHITE)
    box = s.shapes.add_shape(5, Inches(7.6), Inches(1.9), Inches(5.0), Inches(4.3)); box.fill.solid(); box.fill.fore_color.rgb = CARD; box.line.color.rgb = CYAN
    add_text(s, f"[Скриншот /admin\n({title})]", 7.9, 3.5, 4.4, 1.2, 16, MUTED, True, PP_ALIGN.CENTER)

# 10. ER
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "09 · АРХИТЕКТУРА И БД", "6 сущностей по ER-диаграмме", 10)
add_text(s, "• Users: id, full_name, phone, email, password_hash, balance, role\n• Zones: id, name, hourly_rate, specs\n• Computers: id, zone_id → Zones, pc_number, status\n• tariffs: id, name, duration_minutes, price\n• Bookings: id, user_id, computer_id, tariff_id, start_time, end_time, total_price, status\n• orders: id, booking_id, item_name, quantity, price\n\nСвязи 1:N: Zones→Computers→Bookings←Users, tariffs→Bookings, Bookings→orders", 0.8, 1.9, 11.7, 4.5, 14, WHITE)

# 11. Tech stack
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "10 · ТЕХНОЛОГИИ И СТРУКТУРА", "Надёжная основа", 11)
add_text(s, "• Backend: Python 3, Flask, sqlite3, Jinja2\n• Шаблоны: base, index, login, register, bookings, admin\n• Frontend: CSS3 (тёмный неон, glassmorphism, адаптив),\n   JS Fetch API, FontAwesome, Orbitron / Inter\n• Запуск по двум IP: ServerThread + make_server\n   (127.0.0.1 и 127.0.0.2 / LAN / VPN IP)\n• Единая БД: cyberclub.db", 0.8, 2.0, 11.5, 4.0, 16, WHITE)

# 12. Feedback
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "11 · ОБРАТНАЯ СВЯЗЬ", "Что исправили после запуска", 12)
add_card(s, 0.8, 1.9, 3.7, 2.6, "ModuleNotFoundError: flask", "Создали .venv и requirements.txt, зафиксировали Flask==3.0.0.", "01")
add_card(s, 4.8, 1.9, 3.7, 2.6, "Пропал дизайн", "Восстановили static/css/style.css и static/js/main.js, добавили резервные стили.", "02")
add_card(s, 8.8, 1.9, 3.7, 2.6, "Пустые зоны и тарифы", "init_db() проверяет и заполняет каждую таблицу отдельно, не трогая Users.", "03")

# 13. Security
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "12 · БЕЗОПАСНОСТЬ И КАЧЕСТВО", "Надёжность под капотом", 13)
sec = [
    ("Параметризованный SQL", "Запросы через ? — защита от SQL-инъекций."),
    ("Роли и доступ", "@login_required и @admin_required с проверкой в БД."),
    ("Проверка владельца", "Отмена брони и бар — только для своей записи."),
    ("Серверная валидация", "Баланс, статус ПК, тариф и время проверяются на сервере."),
    ("Транзакции", "Bookings, Users.balance и Computers.status меняются вместе."),
    ("Сессии Flask", "Доступ к кабинету и админке без чужих данных."),
]
for i, (t, b) in enumerate(sec):
    add_card(s, 0.8 + (i % 3) * 4.0, 1.9 + (i // 3) * 2.3, 3.7, 2.0, t, b, "✓")

# 14. ER mapping
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "13 · СООТВЕТСТВИЕ ER", "Таблица ↔ код", 14)
add_text(s, "• Users → регистрация, вход, баланс, роль, списание/возврат\n• Zones → 3 зоны, ставки, specs\n• Computers → привязка к зоне, статусы, выбор при брони\n• tariffs → 16 тарифов с длительностью и ценой\n• Bookings → онлайн-бронь, расчёт времени и стоимости\n• orders → бар, привязка к брони, пересчёт суммы", 0.8, 2.0, 11.5, 3.5, 16, WHITE)

# 15. Launch
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "14 · ЗАПУСК", "Как запустить проект", 15)
add_text(s, ".venv\\Scripts\\activate\npip install -r requirements.txt\npython app.py\n\nКлиент: ivan@mail.ru / 123456 (5000 ₽)\nАдмин: admin@club.ru / admin123 (10000 ₽)\nАдреса: http://127.0.0.1:5000 и второй IP из HOSTS", 0.8, 2.0, 11.5, 4.0, 18, WHITE)

# 16. Results
s = prs.slides.add_slide(blank); add_bg(s); add_header(s, "15 · ИТОГИ И РАЗВИТИЕ", "Что сделано и что дальше", 16)
add_text(s, "Сделано:\n• Полноценная ИС клуба: 6 таблиц, 16 тарифов, 6 HTML-шаблонов, 2 IP\n• Полный цикл: витрина → бронь → бар → отмена → админка\n\nРазвитие:\n• Онлайн-оплата и эквайринг\n• WebSockets для live-статусов ПК\n• Telegram-уведомления о брони\n• Аналитика выручки по зонам и тарифам", 0.8, 2.0, 11.5, 4.2, 17, WHITE)

prs.save('CyberArena_Presentation.pptx')
print('OK: CyberArena_Presentation.pptx')