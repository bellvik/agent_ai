from .ontology import Ontology, Character, CharacterState, TimelineEvent
from typing import Dict, List, Optional
from datetime import datetime
import uuid

class StateManager:
    """Управление состоянием онтологии"""
    
    def __init__(self):
        self.ontology: Optional[Ontology] = None
    
    def initialize(self, title: str, genre: str, theme: str) -> Ontology:
        """Инициализация онтологии"""
        self.ontology = Ontology(
            title=title,
            genre=genre,
            theme=theme,
            characters={},
            world_facts=[],
            timeline=[],
            current_scene=0,
            total_scenes=0,
            changelog=[]
        )
        self._log_change("initialize", "Инициализация онтологии")
        return self.ontology
    
    def add_character(self, char_id: str, character: Character) -> None:
        """Добавление персонажа"""
        if self.ontology is None:
            raise ValueError("Онтология не инициализирована")
        
        self.ontology.characters[char_id] = character
        self._log_change("add_character", f"Добавлен персонаж: {character.full_name}")
    
    def update_character_state(self, char_id: str, new_state: CharacterState) -> None:
        """Обновление состояния персонажа"""
        if self.ontology is None:
            raise ValueError("Онтология не инициализирована")
        
        if char_id not in self.ontology.characters:
            raise ValueError(f"Персонаж {char_id} не найден")
        
        self.ontology.characters[char_id].current_state = new_state
        self._log_change("update_character_state", f"Обновлено состояние {char_id}")
    
    def add_timeline_event(self, event: TimelineEvent) -> None:
        """Добавление события на таймлайн"""
        if self.ontology is None:
            raise ValueError("Онтология не инициализирована")
        
        self.ontology.timeline.append(event)
        self._log_change("add_timeline_event", f"Событие: {event.description}")
    
    def set_scene(self, scene_number: int, total_scenes: int) -> None:
        """Установка текущей сцены"""
        if self.ontology is None:
            raise ValueError("Онтология не инициализирована")
        
        self.ontology.current_scene = scene_number
        self.ontology.total_scenes = total_scenes
        self._log_change("set_scene", f"Сцена {scene_number}/{total_scenes}")
    
    def get_context(self) -> Dict:
        """Получение контекста онтологии для агентов"""
        if self.ontology is None:
            raise ValueError("Онтология не инициализирована")
        
        return self.ontology.dict()
    
    def _log_change(self, action: str, description: str) -> None:
        """Запись изменения в changelog"""
        if self.ontology is None:
            return
        
        self.ontology.changelog.append({
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "description": description
        })
    
    def save_to_file(self, filepath: str) -> None:
        """Сохранение онтологии в файл"""
        if self.ontology is None:
            raise ValueError("Онтология не инициализирована")
        
        import json
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.ontology.dict(), f, ensure_ascii=False, indent=2)