"""
generate_sample_data.py
========================
Генерирует расширенный синтетический набор складских транзакций
(имитация выгрузки из таблицы Transactions + справочника Items).

Результат: transactions_sample.csv
Поля: transaction_id, item_id, item_name, category, operation_type,
      quantity, transaction_date
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(7)

CATEGORIES = {
    "Электроника": ["Бейсіз тінтуір", "USB-кабель", "Құлаққап", "Веб-камера"],
    "Канцелярия": ["A4 қағазы", "Шарикті қалам", "Дәптер", "Сте́плер"],
    "Құрылыс материалдары": ["Цемент", "Бояу", "Шегелер", "Кірпіш"],
    "Тағам өнімдері": ["Күріш", "Қант", "Май", "Ұн"],
}

# Формируем список товаров
items = []
item_id = 1

for category, names in CATEGORIES.items():
    for name in names:
        base_daily_outflow = {
            "Электроника": 4,
            "Канцелярия": 12,
            "Құрылыс материалдары": 6,
            "Тағам өнімдері": 25,
        }[category]

        items.append({
            "item_id": item_id,
            "item_name": name,
            "category": category,
            "base_outflow": base_daily_outflow,
        })
        item_id += 1

start_date = datetime(2025, 10, 1)
n_days = 180  # ~6 месяцев истории

rows = []
trans_id = 1

for day_offset in range(n_days):
    current_date = start_date + timedelta(days=day_offset)

    for item in items:

        # Приход (нерегулярный)
        if random.random() < 0.15:
            qty_in = max(
                10,
                int(random.gauss(
                    item["base_outflow"] * 12,
                    item["base_outflow"] * 3
                ))
            )

            rows.append({
                "transaction_id": trans_id,
                "item_id": item["item_id"],
                "item_name": item["item_name"],
                "category": item["category"],
                "operation_type": "Кіріс",
                "quantity": qty_in,
                "transaction_date": current_date.strftime("%Y-%m-%d"),
            })
            trans_id += 1

        # Расход
        qty_out = max(
            0,
            int(random.gauss(
                item["base_outflow"],
                item["base_outflow"] * 0.4
            ))
        )

        if qty_out > 0:
            rows.append({
                "transaction_id": trans_id,
                "item_id": item["item_id"],
                "item_name": item["item_name"],
                "category": item["category"],
                "operation_type": "Шығыс",
                "quantity": qty_out,
                "transaction_date": current_date.strftime("%Y-%m-%d"),
            })
            trans_id += 1

        # Списание (брак)
        if random.random() < 0.01:
            qty_write_off = max(
                1,
                int(random.gauss(item["base_outflow"] * 0.5, 2))
            )

            rows.append({
                "transaction_id": trans_id,
                "item_id": item["item_id"],
                "item_name": item["item_name"],
                "category": item["category"],
                "operation_type": "Есептен шығару",
                "quantity": qty_write_off,
                "transaction_date": current_date.strftime("%Y-%m-%d"),
            })
            trans_id += 1

# -----------------------------
# Сохранение файла (ВАЖНО: без /home/claude)
# -----------------------------

OUTPUT_FILE = Path(__file__).parent / "transactions_sample.csv"

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(
    f"Сгенерировано {len(rows)} строк транзакций "
    f"по {len(items)} товарам -> {OUTPUT_FILE}"
)