from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


# Модель вхідних даних
class FieldParams(BaseModel):
    culture: str
    biomass_t_ha: float  # Біомаса пожнивних залишків, т/га
    yield_t_ha: float  # Урожайність, т/га (може бути для довідки)


# Фіксовані норми внесення (МОК)
# Норма N_біо в літрах на 1 тонну біомаси
PREP_RATE_PER_TONNE = {
    "пшениця": 0.5,  # 0.5 л на 1 тонну соломи/коренів
    "кукурудза": 0.6,
    "соняшник": 0.7,
    "інше": 0.6
}


@app.post("/calculate-bioprep")
def calculate_bioprep_volume(params: FieldParams):
    """
    Розраховує обсяг біопрепарату на гектар.
    """
    # Визначаємо норму біопрепарату на тонну біомаси
    prep_rate = PREP_RATE_PER_TONNE.get(params.culture.lower(), PREP_RATE_PER_TONNE["інше"])

    # Розрахунок: Обсяг = Біомаса * Норма
    bioprep_volume_l_ha = params.biomass_t_ha * prep_rate

    return {
        "culture": params.culture,
        "biomass_t_ha": params.biomass_t_ha,
        "prep_rate_l_t": prep_rate,
        "bioprep_volume_l_ha": round(bioprep_volume_l_ha, 2)
    }

# Щоб запустити: uvicorn calc_service:app --reload --port 8001