from fastapi import FastAPI

app = FastAPI()

# МОКИ: Фіктивні дані полів
MOCK_FIELD_DATA = {
    "field_123": {
        "culture": "Пшениця",
        "biomass_t_ha": 4.5,
        "yield_t_ha": 6.8
    },
    "field_456": {
        "culture": "Кукурудза",
        "biomass_t_ha": 8.1,
        "yield_t_ha": 11.5
    }
}

@app.get("/field-data/{field_id}")
def get_field_data(field_id: str):
    """
    Імітація отримання даних поля через API/Data Space.
    """
    if field_id in MOCK_FIELD_DATA:
        return MOCK_FIELD_DATA[field_id]
    else:
        return {"error": "Field not found"}, 404

# Щоб запустити: uvicorn data_service:app --reload --port 8002