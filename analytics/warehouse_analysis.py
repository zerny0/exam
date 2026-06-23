"""
warehouse_analysis.py
========================
4-кезен. Визуализация и нәтижелерді ұсыну.

Что делает скрипт:
1. Загружает выгрузку транзакций (transactions_sample.csv).
2. Считает текущий фактический остаток по каждому товару
   (Кіріс минус Шығыс минус Есептен шығару).
3. Строит 3 визуализации, как требует задание:
   - Бар-чарт топ-20 дефицитных товаров по текущему остатку
   - Круговая диаграмма структуры склада по категориям (% от общего остатка)
   - Линейный график тренда расхода для прогноза закупок на следующий месяц
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INPUT_CSV = r"C:\Users\Student.INTC\Downloads\warehouse_project\analytics\transactions_sample.csv"
OUT_DIR = r"C:\Users\Student.INTC\Downloads\warehouse_project\analytics"

df = pd.read_csv(INPUT_CSV, parse_dates=["transaction_date"])

# -----------------------------------------------------------------
# 1. Текущий остаток по каждому товару
# -----------------------------------------------------------------
def signed_qty(row):
    if row["operation_type"] == "Кіріс":
        return row["quantity"]
    else:
        return -row["quantity"]

df["signed_quantity"] = df.apply(signed_qty, axis=1)

balance = (
    df.groupby(["item_id", "item_name", "category"])["signed_quantity"]
    .sum()
    .reset_index()
    .rename(columns={"signed_quantity": "current_balance"})
)

print("=" * 70)
print("Текущие остатки по товарам:")
print(balance.sort_values("current_balance").to_string(index=False))
print("=" * 70)

balance.to_csv(f"{OUT_DIR}/current_balance.csv", index=False)
print("Сохранён файл: current_balance.csv")

# -----------------------------------------------------------------
# 2. Бар-чарт: топ-20 дефицитных товаров (здесь товаров всего 16,
#    поэтому возьмём все, отсортированные по возрастанию остатка)
# -----------------------------------------------------------------
top_deficit = balance.sort_values("current_balance").head(20)

plt.figure(figsize=(11, 6))
colors = ["#C0392B" if v < 0 else "#2E75B6" for v in top_deficit["current_balance"]]
plt.barh(top_deficit["item_name"], top_deficit["current_balance"], color=colors)
plt.title("Қоймадағы ең аз қалдықты топ-20 тауар (ең тапшы позициялар)")
plt.xlabel("Ағымдағы қалдық (дана/кг)")
plt.gca().invert_yaxis()
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_top_deficit_items.png", dpi=150)
plt.close()
print("Сохранён график: chart_top_deficit_items.png")

# -----------------------------------------------------------------
# 3. Круговая диаграмма: доля каждой категории в общем остатке склада
# -----------------------------------------------------------------
category_balance = balance.groupby("category")["current_balance"].sum()
category_balance = category_balance.clip(lower=0)  # отрицательные остатки в пироге не показываем

plt.figure(figsize=(7, 7))
plt.pie(
    category_balance.values,
    labels=category_balance.index,
    autopct="%1.1f%%",
    startangle=90,
    colors=["#2E75B6", "#70AD47", "#FFC000", "#C0392B"]
)
plt.title("Қойма құрылымы: тауар санаттары бойынша пайыздық қатынас")
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_category_share.png", dpi=150)
plt.close()
print("Сохранён график: chart_category_share.png")

# -----------------------------------------------------------------
# 4. Линейный график: тренд расхода (по месяцам) + простой
#    линейный прогноз на следующий месяц для каждой категории
# -----------------------------------------------------------------
outgoing = df[df["operation_type"] == "Шығыс"].copy()
outgoing["month"] = outgoing["transaction_date"].dt.to_period("M")

monthly_outflow = (
    outgoing.groupby(["category", "month"])["quantity"]
    .sum()
    .reset_index()
)
monthly_outflow["month_ts"] = monthly_outflow["month"].dt.to_timestamp()

plt.figure(figsize=(11, 6))
forecast_rows = []

for category in monthly_outflow["category"].unique():
    sub = monthly_outflow[monthly_outflow["category"] == category].sort_values("month_ts")
    x = np.arange(len(sub))
    y = sub["quantity"].values

    plt.plot(sub["month_ts"], y, marker="o", label=category)

    # Простая линейная регрессия (метод наименьших квадратов) для прогноза
    if len(x) >= 2:
        coeffs = np.polyfit(x, y, 1)
        next_x = len(x)
        forecast_value = max(0, coeffs[0] * next_x + coeffs[1])
        next_month = sub["month_ts"].max() + pd.DateOffset(months=1)
        plt.scatter([next_month], [forecast_value], marker="*", s=200,
                    edgecolor="black", zorder=5)
        forecast_rows.append({"category": category, "forecast_next_month": round(forecast_value, 1)})

plt.title("Негізгі тауар топтарының шығыс тренді (★ = келесі айға болжам)")
plt.xlabel("Ай")
plt.ylabel("Жалпы шығыс (дана/кг)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/chart_outflow_trend_forecast.png", dpi=150)
plt.close()
print("Сохранён график: chart_outflow_trend_forecast.png")

print("\nПрогноз расхода на следующий месяц по категориям:")
forecast_df = pd.DataFrame(forecast_rows)
print(forecast_df.to_string(index=False))
forecast_df.to_csv(f"{OUT_DIR}/forecast_next_month.csv", index=False)
