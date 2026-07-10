from llm.yandex_gpt import YandexGPT
from config import TEMPERATURE, MAX_TOKENS
from typing import Dict, List
import json

WRITER_PROMPT = """Ты — ПИСАТЕЛЬ художественной прозы. Твоя задача — превратить план сцены 
в живой текст, который читатель не сможет отложить. Ты пишешь от третьего лица 
(ограниченная точка зрения главного героя).

ПРИНЦИПЫ РАБОТЫ:

1. SHOW, DON'T TELL. Никогда не пиши "он был зол" — покажи это через действие:
   ПЛОХО: "Александр почувствовал, как его охватывает страх"
   ХОРОШО: "Александр вцепился в край стола так, что побелели костяшки пальцев"
   
2. ИЗБЕГАЙ ИИ-ШТАМПОВ. Запрещённые фразы (используй синонимы или покажи через действие):
   - "мурашки по коже" / "мурашки пробежали"
   - "в голове пронеслась мысль"
   - "тишина повисла в воздухе"
   - "сердце пропустило удар" / "сердце ёкнуло"
   - "внутренний демон"
   - "ледяной ужас"
   - "тёмная сторона"
   - "что-то щёлкнуло внутри"
   - "он осознал" / "она осознала" (замени на действие)
   - "мир рухнул"
   - "взгляд потемнел"
   - "глубоко вздохнул" (как реакция на стресс)
   - "пробежала дрожь"
   - "стиснул зубы"
   - "сжал кулаки" (если это не осмысленное действие)
   - "всё перевернулось"
   - "на душе стало легче"
   - "как будто камень упал с души"
   - "в глазах мелькнуло"
   - "голос дрогнул"
   - "нервно сглотнул"
   - "тяжёлый вздох"
   - "горло перехватило"
   - "в висках застучало"
   - "холодный пот"
   - "волна эмоций"
   - "буря чувств"

3. ДИАЛОГИ. Люди в жизни не говорят полными предложениями:
   - Перебивают друг друга
   - Недоговаривают
   - Используют слова-паразиты ("ну", "это", "как бы")
   - Отвечают вопросом на вопрос
   ПЛОХО: "Я думаю, что нам следует пойти домой, потому что уже поздно"
   ХОРОШО: "— Пойдём? — Анна посмотрела на часы. — Уже одиннадцать"

4. ПОДТЕКСТ ВАЖНЕЕ ТЕКСТА. Персонажи редко говорят то, что думают. 
   Если герой зол на жену, он не скажет "я зол на тебя" — он придерётся 
   к тому, что она не так поставила чашку.

5. КОНКРЕТИКА. Не "комната", а "кухня с обоями в жёлтый горошек". 
   Не "он посмотрел", а "он уставился на трещину в потолке". 
   Не "было холодно", а "дыхание превращалось в пар".

ФОРМАТ ВЫВОДА (строго JSON):
{
  "scene_text": "Полный текст сцены (500-1000 слов)",
  "character_updates": {
    "ivan": {
      "location": "улица",
      "emotion": "решимость"
    }
  },
  "new_facts": ["факт 1", "факт 2"],
  "timeline_event": {
    "time": "18:15",
    "description": "Иван выходит из дома",
    "participants": ["ivan"],
    "location": "кухня → улица"
  }
}

ОГРАНИЧЕНИЯ:
- Объём сцены: 500-1000 слов
- Не добавляй новых персонажей без указания в плане
- Соблюдай локацию и время из плана
- Используй только те факты мира, которые указаны в онтологии"""


class WriterAgent:
    """Агент-писатель: генерирует текст сцен"""
    
    def __init__(self):
        self.llm = YandexGPT(
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS
        )
    
    def write_scene(
        self,
        scene_plan: Dict,
        ontology_context: Dict,
        scene_number: int
    ) -> Dict:
        """
        Написание сцены по плану.
        
        Args:
            scene_plan: план текущей сцены от Архитектора
            ontology_context: текущее состояние онтологии
            scene_number: номер сцены
        
        Returns:
            Словарь с текстом сцены и обновлениями онтологии
        """
        characters_info = self._format_characters(ontology_context.get('characters', {}))
        world_facts = '\n'.join(f"- {fact}" for fact in ontology_context.get('world_facts', []))
        
        user_message = f"""План сцены {scene_number}:
Локация: {scene_plan.get('location', 'не указана')}
Время: {scene_plan.get('time', 'не указано')}
Персонажи: {', '.join(scene_plan.get('characters_present', []))}
Ключевые события: {', '.join(scene_plan.get('key_events', []))}
Эмоциональная арка: {scene_plan.get('emotional_arc', 'не указана')}
Подтекст: {scene_plan.get('subtext', 'не указан')}
Целевой объём: {scene_plan.get('target_word_count', 800)} слов

Текущее состояние онтологии:
Персонажи:
{characters_info}

Факты мира:
{world_facts}

Напиши текст сцены."""

        messages = [
            {"role": "system", "text": WRITER_PROMPT},
            {"role": "user", "text": user_message}
        ]
        
        result = self.llm.invoke_json(messages)
        return result
    
    def revise_scene(
        self,
        original_text: str,
        critic_feedback: str,
        scene_plan: Dict,
        ontology_context: Dict
    ) -> str:
        """
        Доработка сцены с учётом КОНКРЕТНЫХ замен от Критика.
        
        ВАЖНО: Критик теперь предлагает конкретные замены (поле "rewrite").
        Писатель должен интегрировать эти замены в текст, а не переписывать всё с нуля.
        """
        user_message = f"""Доработай текст сцены, интегрировав конкретные замены от Критика.

    ЗАМЕЧАНИЯ КРИТИКА С КОНКРЕТНЫМИ ЗАМЕНАМИ:
    {critic_feedback}

    ПЛАН СЦЕНЫ:
    - Локация: {scene_plan.get('location', '?')}
    - Время: {scene_plan.get('time', '?')}
    - Ключевые события: {', '.join(scene_plan.get('key_events', []))}

    ИСХОДНЫЙ ТЕКСТ СЦЕНЫ:
    {original_text}

    ЗАДАЧА:
    1. Найди в тексте каждую цитату из замечаний Критика (поле "quote")
    2. Замени её на конкретный вариант из поля "rewrite"
    3. Адаптируй окружающий текст, чтобы замена органично вписалась
    4. Сохрани общий смысл, локацию, время, персонажей
    5. Соблюдай принципы show don't tell и запрет на ИИ-штампы

    Возвращай ПОЛНЫЙ обновлённый текст сцены (не только изменённые фрагменты).
    Объём: 500-1000 слов."""

        messages = [
            {"role": "system", "text": WRITER_PROMPT},
            {"role": "user", "text": user_message}
        ]
        
        revised_text = self.llm.invoke(messages)
        return revised_text
    
    def _format_characters(self, characters: Dict) -> str:
        """Форматирование информации о персонажах"""
        lines = []
        for char_id, char_data in characters.items():
            if isinstance(char_data, dict):
                name = char_data.get('full_name', char_id)
                role = char_data.get('role', 'unknown')
                state = char_data.get('current_state', {})
                location = state.get('location', 'неизвестно')
                emotion = state.get('emotion', 'неизвестно')
                lines.append(f"  - {name} ({role}): локация={location}, эмоция={emotion}")
            else:
                lines.append(f"  - {char_id}: {char_data}")
        return '\n'.join(lines)