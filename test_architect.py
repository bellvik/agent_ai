from agents.architect import ArchitectAgent
import json

def test_architect():
    """Тест агента-архитектора"""
    architect = ArchitectAgent()
    
    idea = "Мужчина возвращается домой после долгой командировки и обнаруживает, что жена ушла. Он находит записку и должен решить — искать её или отпустить."
    genre = "психологическая драма"
    
    print(f" Идея: {idea[:80]}...")
    print(f"🎭 Жанр: {genre}")
    print("\n⏳ Генерация плана...")
    
    plan = architect.create_plan(idea, genre)
    
    print("\n✅ План создан!")
    print(f"\n Название: {plan.get('title', 'не указано')}")
    print(f"🎭 Жанр: {plan.get('genre', 'не указано')}")
    print(f"💡 Тема: {plan.get('theme', 'не указано')}")
    
    protagonist = plan.get('protagonist', {})
    print(f"\n👤 Главный герой: {protagonist.get('name', 'не указано')}")
    print(f"   Начальное состояние: {protagonist.get('initial_state', 'не указано')}")
    print(f"   Финальное состояние: {protagonist.get('final_state', 'не указано')}")
    print(f"   Внутренний конфликт: {protagonist.get('internal_conflict', 'не указано')}")
    
    scenes = plan.get('scenes', [])
    print(f"\n📚 Сцен: {len(scenes)}")
    for scene in scenes:
        print(f"   Сцена {scene.get('scene_number')}: {scene.get('location', '?')} ({scene.get('time', '?')})")
        print(f"      События: {', '.join(scene.get('key_events', [])[:2])}")
    
    characters = plan.get('characters', [])
    print(f"\n Персонажей: {len(characters)}")
    for char in characters:
        print(f"   - {char.get('full_name', '?')} ({char.get('role', '?')})")
    
    world_facts = plan.get('world_facts', [])
    print(f"\n🌍 Факты мира: {len(world_facts)}")
    for fact in world_facts:
        print(f"   - {fact}")
    
    # Сохранение плана
    with open('output/plan.json', 'w', encoding='utf-8') as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    print(f"\n💾 План сохранён в output/plan.json")

if __name__ == "__main__":
    test_architect()