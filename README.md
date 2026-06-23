# 5-нұсқа: Қойма қорларын есепке алудың автоматтандырылған жүйесі
## Smart Warehouse Tracker — экзаменационное задание

Структура проекта:

```
warehouse_project/
├── sql/
│   ├── 01_schema.sql              # 3 таблицы (Categories, Items, Transactions) + триггер контроля остатка
│   ├── 02_seed_and_test.sql       # тестовые данные
│   └── 03_analytical_queries.sql  # 5 аналитических SQL-запросов
├── analytics/
│   ├── generate_sample_data.py    # генератор синтетических данных (6 месяцев истории)
│   ├── warehouse_analysis.py      # расчёт остатков + 3 визуализации + прогноз
│   ├── transactions_sample.csv    # сгенерированные данные
│   ├── current_balance.csv        # текущие остатки по товарам
│   ├── forecast_next_month.csv    # прогноз расхода на след. месяц
│   ├── chart_top_deficit_items.png
│   ├── chart_category_share.png
│   └── chart_outflow_trend_forecast.png
├── docs/
│   └── Объяснение_проекта_5вариант.docx
└── README.md
```

## Как запустить

### SQL-часть (PostgreSQL, через pgAdmin)
1. Открой pgAdmin → создай базу данных (например `warehouse_db`).
2. Открой Query Tool → по очереди выполни (F5):
   - `sql/01_schema.sql`
   - `sql/02_seed_and_test.sql`
   - `sql/03_analytical_queries.sql`

### Аналитика и визуализация (Python, через PyCharm)
```bash
pip install pandas matplotlib numpy
python generate_sample_data.py
python warehouse_analysis.py
```

## Краткое описание решений по этапам — см. файл `Объяснение_проекта_5вариант.docx`
