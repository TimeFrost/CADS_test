import streamlit as st
import requests
import os
import json
import datetime


# URLи мікросервісів (припустимо, що вони запущені локально)
CALC_SERVICE_URL = os.getenv("CALC_SERVICE_URL", "http://localhost:8001/calculate-bioprep")
DATA_SERVICE_URL = os.getenv("DATA_SERVICE_URL", "http://localhost:8002/field-data")

if 'history' not in st.session_state:
    st.session_state.history = []

st.set_page_config(page_title="Калькулятор Біопрепаратів для Фермерів 🌾")
st.title("🌱 Розрахунок Норми Біопрепарату")

### Ручне введення параметрів
st.header("1. Ручне введення параметрів поля")

with st.form("manual_form"):
    culture = st.selectbox("Культура", ["Пшениця", "Кукурудза", "Соняшник", "Інше"])
    biomass = st.number_input("Біомаса пожнивних залишків (т/га)", min_value=0.1, max_value=20.0, value=5.0, step=0.1)
    yield_t = st.number_input("Очікувана/Фактична урожайність (т/га)", min_value=0.1, max_value=30.0, value=7.0,
                              step=0.1)

    submitted_manual = st.form_submit_button("Розрахувати")

    if submitted_manual:
        data = {
            "culture": culture,
            "biomass_t_ha": biomass,
            "yield_t_ha": yield_t
        }

        try:
            response = requests.post(CALC_SERVICE_URL, json=data)
            if response.status_code == 200:
                result = response.json()
                st.success(f"✅ Розрахунок успішний! Обсяг біопрепарату: **{result['bioprep_volume_l_ha']} л/га**")
                st.info(f"На основі {result['biomass_t_ha']} т/га біомаси та норми {result['prep_rate_l_t']} л/т.")
                st.session_state.history.append({
                    "type": "Manual",
                    "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "input": data,
                    "result": result
                })
            else:
                st.error(f"❌ Помилка розрахунку: {response.text}")
        except requests.exceptions.ConnectionError:
            st.error("❌ Не вдалося підключитися до Calculator Service. Перевірте, чи він запущений на порту 8001.")

st.markdown("---")

### Інтеграція через API (Мок Data Space)
st.header("2. Отримати дані поля через API (Data Space Мок)")

with st.form("api_form"):
    field_id = st.text_input("Введіть ID поля (наприклад, field_123 або field_456)", value="field_123")
    submitted_api = st.form_submit_button("Отримати дані та Розрахувати")

    if submitted_api:
        try:
            # 1. Отримання даних з Data Integration Service
            data_response = requests.get(f"{DATA_SERVICE_URL}/{field_id}")

            if data_response.status_code == 200:
                field_data = data_response.json()
                st.write(f"Отримані дані для поля {field_id}: {field_data}")

                # 2. Розрахунок з використанням отриманих даних
                calc_response = requests.post(CALC_SERVICE_URL, json=field_data)

                if calc_response.status_code == 200:
                    result = calc_response.json()
                    st.success(
                        f"✅ Розрахунок з API-даними успішний! Обсяг біопрепарату: **{result['bioprep_volume_l_ha']} л/га**")
                    st.session_state.history.append({
                        "type": "API/Data Space",
                        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "field_id": field_id,
                        "input": field_data,
                        "result": result
                    })
                else:
                    st.error(f"❌ Помилка розрахунку: {calc_response.text}")

            elif data_response.status_code == 404:
                st.error(f"❌ Помилка: Поле з ID '{field_id}' не знайдено.")
            else:
                st.error(f"❌ Помилка отримання даних: {data_response.text}")

        except requests.exceptions.ConnectionError:
            st.error("❌ Не вдалося підключитися до Data Service. Перевірте, чи він запущений на порту 8002.")

st.markdown("---")

## 📜 Історія Розрахунків
st.header("3. Історія Розрахунків")

if st.session_state.history:
    st.info(f"Збережено **{len(st.session_state.history)}** розрахунків у поточній сесії.")

    # 1. Готуємо дані у форматі JSON
    history_json = json.dumps(st.session_state.history, indent=4, ensure_ascii=False)

    # 2. Кнопка для завантаження
    st.download_button(
        label="📥 Завантажити Історію (JSON)",
        data=history_json,
        file_name="bioprep_history.json",
        mime="application/json"
    )

    # 3. Відображення останніх 5 записів
    st.subheader("Останні 5 записів")

    # Реверсуємо список, щоб найновіші були першими
    recent_history = st.session_state.history[-5:][::-1]

    for item in recent_history:
        with st.expander(f"[{item['timestamp']}] {item['type']} - {item['result']['bioprep_volume_l_ha']} л/га"):
            st.json(item)

else:
    st.warning("Історія розрахунків поки порожня. Зробіть свій перший розрахунок!")

# Щоб запустити: streamlit run frontend_app.py