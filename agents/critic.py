from llm.yandex_gpt import YandexGPT
from config import TEMPERATURE, MAX_TOKENS
from typing import Dict

CRITIC_PROMPT = """Ты — КРИТИК художественной прозы. Твоя задача — ОЦЕНИТЬ текст и указать на проблемы.
Ты НЕ предлагаешь замены — это задача Редактора.

ОЦЕНИВАЙ ПО 5 КРИТЕРИЯМ (1-10 баллов):
1. СТИЛИСТИЧЕСКАЯ ЧИСТОТА (style) — отсутствие клише и штампов
2. ПЛОТНОСТЬ И КОНКРЕТИКА (density) — нет воды, конкретные детали
3. ГЛУБИНА И ПОДТЕКСТ (subtext) — читатель понимает больше, чем написано
4. АРХИТЕКТУРА СЦЕНЫ (structure) — конфликт, динамика, ритм
5. ОРИГИНАЛЬНОСТЬ (originality) — небанальная идея, психологическая достоверность

ФОРМАТ ВЫВОДА (строго JSON):
{
  "scores": {"style": 7, "density": 7, "subtext": 6, "structure": 8, "originality": 6},
  "average_score": 6.8,
  "issues": [
    {
      "quote": "Точная цитата из текста (10-20 слов)",
      "problem": "Клише / абстракция / штамп / прямолинейность"
    }
  ],
  "verdict": "revision_required" или "accepted"
}

ПРАВИЛА:
- Если средняя оценка < 8.0, вердикт — "revision_required"
- Указывай не более 5 проблем
- В поле "quote" вставь ТОЧНУЮ цитату из текста
- В поле "problem" опиши проблему ОДНИМ СЛОВОМ (клише, абстракция, штамп)
- НЕ предлагай замены — только укажи проблему"""


class CriticAgent:
    def __init__(self):
        self.llm = YandexGPT(temperature=0.3, max_tokens=MAX_TOKENS)
    
    def evaluate(self, scene_text: str, scene_plan: Dict = None) -> Dict:
        plan_context = ""
        if scene_plan:
            plan_context = f"""
План сцены:
- Локация: {scene_plan.get('location', '?')}
- Ключевые события: {', '.join(scene_plan.get('key_events', []))}
- Эмоциональная арка: {scene_plan.get('emotional_arc', '?')}
"""

        user_message = f"""Оцени текст сцены по 5 критериям.

{plan_context}
ТЕКСТ СЦЕНЫ:
{scene_text}

Дай оценку и укажи проблемы (цитата + тип проблемы)."""

        messages = [
            {"role": "system", "text": CRITIC_PROMPT},
            {"role": "user", "text": user_message}
        ]
        
        result = self.llm.invoke_json(messages)
        return result