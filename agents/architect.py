from llm.yandex_gpt import YandexGPT
from config import TEMPERATURE, MAX_TOKENS
from typing import Dict
import json

ARCHITECT_PROMPT = """Ты — АРХИТЕКТОР художественного рассказа. Твоя задача — создать структуру, 
в которой каждый элемент работает на финал. Ты не пишешь текст — ты проектируешь 
каркас, по которому будет работать Писатель.

ПРИНЦИПЫ РАБОТЫ:
1. Никаких случайных деталей. Всё, что появляется в первой сцене, должно 
   либо развиться в сюжете, либо быть намеренно обманутым ожиданием.
2. Финал должен быть неожиданным, но подготовленным.
3. Избегай морализаторства. Не подводи итоги за читателя.
4. Пропорциональность частей:
   - Экспозиция: 20% объёма
   - Развитие действия: 50%
   - Кульминация: 20%
   - Развязка: 10%
5. Арки персонажей. Каждый главный персонаж должен изменить своё состояние.

ФОРМАТ ВЫВОДА (строго JSON):
{
  "title": "Название рассказа",
  "genre": "Жанр",
  "theme": "Основная тема в одном предложении",
  "protagonist": {
    "name": "Имя",
    "initial_state": "Состояние в начале",
    "final_state": "Состояние в конце",
    "internal_conflict": "Внутренний конфликт"
  },
  "scenes": [
    {
      "scene_number": 1,
      "location": "Локация",
      "time": "Время",
      "characters_present": ["Имя1", "Имя2"],
      "key_events": ["Событие 1", "Событие 2"],
      "emotional_arc": "Как меняется состояние персонажей",
      "planted_details": ["Деталь 1 (сработает в сцене N)"],
      "subtext": "Что читатель должен понять между строк",
      "target_word_count": 800
    }
  ],
  "characters": [
    {
      "id": "ivan",
      "full_name": "Иван Петров",
      "role": "protagonist",
      "age": 42,
      "occupation": "инженер",
      "initial_location": "кухня",
      "initial_emotion": "усталость"
    }
  ],
  "world_facts": [
    "современная Россия, провинциальный город",
    "идёт дождь"
  ]
}

ОГРАНИЧЕНИЯ:
- Не более 5 сцен для короткого рассказа
- Каждая сцена — от 500 до 1000 слов
- Не создавай больше 3 персонажей"""


class ArchitectAgent:
    """Агент-архитектор: проектирует структуру рассказа"""
    
    def __init__(self):
        self.llm = YandexGPT(
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS
        )
    
    def create_plan(self, idea: str, genre: str = "драма") -> Dict:
        """
        Создание плана рассказа.
        
        Args:
            idea: краткое описание идеи
            genre: жанр рассказа
        
        Returns:
            Словарь с планом рассказа
        """
        messages = [
            {"role": "system", "text": ARCHITECT_PROMPT},
            {"role": "user", "text": f"Идея рассказа: {idea}\nЖанр: {genre}\n\nСоздай структуру рассказа."}
        ]
        
        plan = self.llm.invoke_json(messages)
        return plan