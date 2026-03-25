import streamlit as st
import pandas as pd
import plotly.express as px
from scipy import stats
import os

# Налаштування сторінки
st.set_page_config(page_title="Аналіз транзакцій", layout="wide")

st.title("🏦 Панель аналітики банківських операцій")
st.markdown("---")

# Оновлена назва файлу, яку програма шукає в репозиторії
DATA_FILE = "transactions.csv"

if os.path.exists(DATA_FILE):
    # Читання даних
    df = pd.read_csv(DATA_FILE)
    
    # Перетворення дати та сортування
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')

    # --- МЕТРИКИ ЗВЕРХУ ---
    total_amount = df['amount'].sum()
    avg_transaction = df['amount'].mean()
    
    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Загальний обіг", f"{total_amount:,.2f} грн")
    col_m2.metric("Сер. чек", f"{avg_transaction:,.2f} грн")
    col_m3.metric("Транзакцій", len(df))

    # --- БІЧНА ПАНЕЛЬ (ФІЛЬТРИ) ---
    st.sidebar.header("⚙️ Фільтрація")
    
    # Категорії
    all_categories = df['type'].unique()
    selected_cats = st.sidebar.multiselect("Категорії:", options=all_categories, default=all_categories)
    
    # Дати
    min_d, max_d = df['date'].min().date(), df['date'].max().date()
    date_range = st.sidebar.date_input("Період:", [min_d, max_d])

    # Застосування фільтрів
    mask = (df['type'].isin(selected_cats)) & \
           (df['date'].dt.date >= date_range[0]) & \
           (df['date'].dt.date <= date_range[1])
    
    filtered_df = df[mask]

    # --- ВІЗУАЛІЗАЦІЯ ---
    st.subheader("📊 Графічний звіт")
    c1, c2 = st.columns([2, 1])

    with c1:
        fig_line = px.line(
            filtered_df, x='date', y='amount', color='type', markers=True,
            title="Динаміка витрат",
            labels={'date': 'Дата', 'amount': 'Сума', 'type': 'Тип'}
        )
        st.plotly_chart(fig_line, use_container_width=True)

    with c2:
        fig_pie = px.pie(
            filtered_df, values='amount', names='type',
            title="Частка категорій",
            labels={'type': 'Тип', 'amount': 'Сума'}
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # --- АНОМАЛІЇ (Z-SCORE) ---
    st.divider()
    st.subheader("🚨 Пошук аномалій")
    
    if len(filtered_df) > 2:
        filtered_df['z_score'] = stats.zscore(filtered_df['amount'])
        # Поріг 2 означає суттєве відхилення від середнього
        anomalies = filtered_df[filtered_df['z_score'].abs() > 2]

        if not anomalies.empty:
            st.warning(f"Знайдено {len(anomalies)} нетипових операцій:")
            res_table = anomalies[['date', 'type', 'amount']].copy()
            res_table.columns = ['Дата', 'Тип', 'Сума (грн)']
            st.dataframe(res_table, use_container_width=True)
        else:
            st.success("✅ Всі операції в межах норми.")
    else:
        st.info("Додайте більше записів у файл для аналізу аномалій.")

else:
    st.error(f"⚠️ Файл '{DATA_FILE}' не знайдено! Перейменуйте файл у GitHub на 'transactions.csv'.")