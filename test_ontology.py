from memory.state_manager import StateManager
from memory.ontology import Character, CharacterState, TimelineEvent

def test_ontology():
    """Тест базовой онтологии"""
    sm = StateManager()
    
    # Инициализация
    ontology = sm.initialize(
        title="Тестовый рассказ",
        genre="Драма",
        theme="Выбор между карьерой и семьёй"
    )
    print(f"✅ Онтология инициализирована: {ontology.title}")
    
    # Добавление персонажа
    char = Character(
        full_name="Иван Петров",
        role="protagonist",
        current_state=CharacterState(
            location="кухня",
            emotion="тревога"
        ),
        knowledge=["Мария ушла"]
    )
    sm.add_character("ivan", char)
    print(f"✅ Добавлен персонаж: {char.full_name}")
    
    # Обновление состояния
    new_state = CharacterState(
        location="улица",
        emotion="решимость"
    )
    sm.update_character_state("ivan", new_state)
    print(f"✅ Состояние обновлено: {sm.ontology.characters['ivan'].current_state.location}")
    
    # Добавление события
    event = TimelineEvent(
        event_id="evt_001",
        scene=1,
        time="18:00",
        description="Иван возвращается домой",
        participants=["ivan"],
        location="улица → кухня"
    )
    sm.add_timeline_event(event)
    print(f"✅ Добавлено событие: {event.description}")
    
    # Установка сцены
    sm.set_scene(1, 5)
    print(f"✅ Установлена сцена: {sm.ontology.current_scene}/{sm.ontology.total_scenes}")
    
    # Получение контекста
    context = sm.get_context()
    print(f"✅ Контекст получен: {len(context['characters'])} персонажей, {len(context['timeline'])} событий")
    
    # Сохранение
    sm.save_to_file("output/test_ontology.json")
    print(f"✅ Онтология сохранена в output/test_ontology.json")
    
    print("\n📋 Changelog:")
    for entry in sm.ontology.changelog:
        print(f"  - {entry['action']}: {entry['description']}")

if __name__ == "__main__":
    test_ontology()