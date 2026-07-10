from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime

class CharacterState(BaseModel):
    """Текущее состояние персонажа"""
    location: str
    emotion: str
    physical_condition: Optional[str] = None

class Character(BaseModel):
    """Персонаж рассказа"""
    full_name: str
    role: str  # protagonist, antagonist, supporting
    current_state: CharacterState
    knowledge: List[str] = Field(default_factory=list)

class TimelineEvent(BaseModel):
    """Событие на таймлайне"""
    event_id: str
    scene: int
    time: str
    description: str
    participants: List[str]
    location: str

class Ontology(BaseModel):
    """Корневая модель онтологии"""
    title: str = ""
    genre: str = ""
    theme: str = ""
    characters: Dict[str, Character] = Field(default_factory=dict)
    world_facts: List[str] = Field(default_factory=list)
    timeline: List[TimelineEvent] = Field(default_factory=list)
    current_scene: int = 0
    total_scenes: int = 0
    changelog: List[Dict] = Field(default_factory=list)