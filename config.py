from dotenv import load_dotenv
import os

load_dotenv()

# YandexGPT конфигурация
YC_FOLDER_ID = os.getenv("YC_FOLDER_ID")
YC_API_KEY = os.getenv("YC_API_KEY")

# Используем OpenAI-compatible API
YC_BASE_URL = "https://ai.api.cloud.yandex.net/v1"
YC_MODEL = f"gpt://{YC_FOLDER_ID}/yandexgpt-5.1/latest"

# Параметры генерации
TEMPERATURE = 0.6  # Для художественных текстов
MAX_TOKENS = 4000

# Параметры экспериментов
MAX_ITERATIONS_PER_SCENE = 5
MAX_TOTAL_ITERATIONS = 40
QUALITY_THRESHOLD = 8.0