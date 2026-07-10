"""
ЭКСПЕРИМЕНТ №3: Четырёхагентная система (Архитектор + Писатель + Критик + Редактор)

Гипотеза: разделение функций Критика на два агента (оценка + редактирование) 
повысит качество текста до 8.0+.

Изменения по сравнению с Экспериментом №2:
1. Критик только оценивает и указывает проблемы (без замен)
2. Добавлен Редактор, который переписывает проблемные фразы
3. Упрощён промпт Критика (меньше инструкций, лучше следует формату)
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.architect import ArchitectAgent
from agents.writer import WriterAgent
from agents.critic import CriticAgent
from agents.editor import EditorAgent
from memory.state_manager import StateManager
from memory.ontology import Character, CharacterState
import json
import time

MAX_REVISIONS = 3
QUALITY_THRESHOLD = 8.0
NUM_SCENES = 3

IDEA = "Мужчина возвращается домой после долгой командировки и обнаруживает, что жена ушла. Он находит записку и должен решить — искать её или отпустить."
GENRE = "психологическая драма"


def run_experiment():
    print("=" * 70)
    print("ЭКСПЕРИМЕНТ №3: Четырёхагентная система")
    print("Архитектор + Писатель + Критик + Редактор")
    print("=" * 70)
    print(f"Идея: {IDEA}")
    print(f"Жанр: {GENRE}")
    print(f"Гипотеза: разделение Критика на 2 агента повысит оценку до 8.0+")
    print("=" * 70)
    
    architect = ArchitectAgent()
    writer = WriterAgent()
    critic = CriticAgent()
    editor = EditorAgent()
    sm = StateManager()
    
    start_time = time.time()
    
    # Шаг 1: Архитектор
    print("\n[Шаг 1] Архитектор создаёт план...")
    plan = architect.create_plan(IDEA, GENRE)
    
    title = plan.get('title', 'Без названия')
    scenes = plan.get('scenes', [])
    characters = plan.get('characters', [])
    world_facts = plan.get('world_facts', [])
    
    print(f"  Название: {title}")
    print(f"  Сцен: {len(scenes)}")
    
    # Инициализация онтологии
    sm.initialize(title=title, genre=GENRE, theme=plan.get('theme', ''))
    
    for char in characters:
        char_id = char.get('id', f"char_{len(sm.ontology.characters)}")
        sm.add_character(char_id, Character(
            full_name=char.get('full_name', ''),
            role=char.get('role', 'supporting'),
            current_state=CharacterState(
                location=char.get('initial_location', 'неизвестно'),
                emotion=char.get('initial_emotion', 'нейтрально')
            ),
            knowledge=[]
        ))
    
    sm.ontology.world_facts = world_facts
    
    # Шаг 2: Генерация сцен
    total_iterations = 0
    all_scores = []
    final_story = []
    
    for scene_plan in scenes[:NUM_SCENES]:
        scene_num = scene_plan.get('scene_number', len(final_story) + 1)
        print(f"\n{'=' * 70}")
        print(f"СЦЕНА {scene_num}: {scene_plan.get('location', '?')}")
        print(f"{'=' * 70}")
        
        # Писатель
        print(f"\n[Итерация {total_iterations + 1}] Писатель генерирует...")
        result = writer.write_scene(scene_plan, sm.get_context(), scene_num)
        scene_text = result.get('scene_text', '')
        total_iterations += 1
        
        # Цикл: Критик → Редактор
        for revision in range(MAX_REVISIONS):
            # Критик оценивает
            print(f"\n[Итерация {total_iterations + 1}] Критик оценивает...")
            evaluation = critic.evaluate(scene_text, scene_plan)
            total_iterations += 1
            
            scores = evaluation.get('scores', {})
            avg = evaluation.get('average_score', 0)
            verdict = evaluation.get('verdict', 'revision_required')
            issues = evaluation.get('issues', [])
            
            print(f"  Оценки: стиль={scores.get('style', '?')}, "
                  f"плотность={scores.get('density', '?')}, "
                  f"подтекст={scores.get('subtext', '?')}, "
                  f"структура={scores.get('structure', '?')}, "
                  f"оригинальность={scores.get('originality', '?')}")
            print(f"  Средняя: {avg:.1f} | Вердикт: {verdict}")
            
            all_scores.append(avg)
            
            if verdict == "accepted" or avg >= QUALITY_THRESHOLD:
                print(f"  ✅ Сцена принята!")
                break
            
            print(f"  ⚠️ Найдено проблем: {len(issues)}")
            for issue in issues[:3]:
                print(f"     - {issue.get('problem', '?')}: \"{issue.get('quote', '')[:50]}...\"")
            
            # Редактор исправляет
            print(f"\n[Итерация {total_iterations + 1}] Редактор исправляет...")
            scene_text = editor.revise(scene_text, issues, scene_plan)
            total_iterations += 1
        
        final_story.append(scene_text)
        print(f"\n✅ Сцена {scene_num} завершена ({len(scene_text.split())} слов)")
    
    # Итоги
    elapsed = time.time() - start_time
    avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
    
    print(f"\n{'=' * 70}")
    print("ИТОГИ ЭКСПЕРИМЕНТА №3")
    print(f"{'=' * 70}")
    print(f"Всего итераций: {total_iterations}")
    print(f"Средняя оценка: {avg_score:.1f} / 10")
    print(f"Время выполнения: {elapsed:.0f} сек ({elapsed/60:.1f} мин)")
    print(f"Объём рассказа: {sum(len(s.split()) for s in final_story)} слов")
    print(f"{'=' * 70}")
    
    print(f"\n📊 СРАВНЕНИЕ:")
    print(f"   Эксп. №1: 7.4 балла, 12 итераций (2 агента)")
    print(f"   Эксп. №2: 7.0 балла, 12 итераций (3 агента)")
    print(f"   Эксп. №3: {avg_score:.1f} балла, {total_iterations} итераций (4 агента)")
    
    # Сохранение
    results = {
        "experiment": 3,
        "hypothesis": "Разделение Критика на 2 агента повысит оценку до 8.0+",
        "configuration": "4 агента: Architect + Writer + Critic + Editor",
        "results": {
            "total_iterations": total_iterations,
            "average_score": avg_score,
            "execution_time_sec": elapsed,
            "story_word_count": sum(len(s.split()) for s in final_story),
            "scores_per_scene": all_scores
        },
        "story": final_story
    }
    
    with open('output/experiment_3_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    with open('output/experiment_3_story.txt', 'w', encoding='utf-8') as f:
        f.write(f"ЭКСПЕРИМЕНТ №3: {title}\n\n")
        for i, scene in enumerate(final_story, 1):
            f.write(f"{'=' * 60}\nСЦЕНА {i}\n{'=' * 60}\n\n{scene}\n\n")
    
    print(f"\n💾 Результаты сохранены")
    
    return results


if __name__ == "__main__":
    run_experiment()