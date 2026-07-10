from agents.writer import WriterAgent
from memory.state_manager import StateManager
from memory.ontology import Character, CharacterState
import json

def test_writer():
    """Тест агента-писателя"""
    
    # Инициализация онтологии
    sm = StateManager()
    sm.initialize(
        title="Ушедшая тень",
        genre="психологическая драма",
        theme="борьба между надеждой и принятием неизбежного"
    )
    
    # Добавление персонажа
    char = Character(
        full_name="Александр Иванов",
        role="protagonist",
        current_state=CharacterState(
            location="дом",
            emotion="усталость"
        ),
        knowledge=["вернулся из командировки"]
    )
    sm.add_character("alexander", char)
    
    # Добавление фактов мира
    sm.ontology.world_facts = [
        "современная Россия, провинциальный город",
        "осень, дождливая погода"
    ]
    
    # План сцены 1 (из плана Архитектора)
    scene_plan = {
        "scene_number": 1,
        "location": "дом Александра",
        "time": "вечер",
        "characters_present": ["Александр"],
        "key_events": [
            "Александр возвращается домой после долгой командировки",
            "Обнаруживает, что квартира пустая",
            "Находит записку от жены на кухонном столе"
        ],
        "emotional_arc": "от усталости и ожидания покоя к шоку и растерянности",
        "subtext": "читатель должен почувствовать нарастающее беспокойство через детали",
        "target_word_count": 800
    }
    
    print(" Генерация сцены 1...")
    print(f"   Локация: {scene_plan['location']}")
    print(f"   События: {scene_plan['key_events'][0]}")
    
    writer = WriterAgent()
    result = writer.write_scene(scene_plan, sm.get_context(), 1)
    
    print("\n✅ Сцена написана!")
    
    # Вывод текста
    scene_text = result.get('scene_text', '')
    print(f"\n Текст сцены ({len(scene_text.split())} слов):")
    print("=" * 60)
    print(scene_text[:500] + "..." if len(scene_text) > 500 else scene_text)
    print("=" * 60)
    
    # Обновления онтологии
    char_updates = result.get('character_updates', {})
    if char_updates:
        print(f"\n🔄 Обновления персонажей:")
        for char_id, updates in char_updates.items():
            print(f"   {char_id}: {updates}")
    
    new_facts = result.get('new_facts', [])
    if new_facts:
        print(f"\n Новые факты:")
        for fact in new_facts:
            print(f"   - {fact}")
    
    timeline_event = result.get('timeline_event', {})
    if timeline_event:
        print(f"\n⏰ Событие таймлайна:")
        print(f"   Время: {timeline_event.get('time')}")
        print(f"   Описание: {timeline_event.get('description')}")
    
    # Сохранение
    with open('output/scene_1.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n💾 Сцена сохранена в output/scene_1.json")

if __name__ == "__main__":
    test_writer()