# Використовуємо офіційний образ Python
FROM python:3.11-slim

# Встановлюємо робочу директорію
WORKDIR /app

# Копіюємо файл залежностей та встановлюємо їх
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо код застосунку
COPY . .

# Визначаємо порт, на якому буде працювати застосунок
EXPOSE 8000

# Запускаємо Uvicorn
CMD ["uvicorn", "calc_service:app", "--host", "0.0.0.0", "--port", "8000"]