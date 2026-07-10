"""
ЭКСПЕРИМЕНТ №2: Трёхагентная система (Архитектор + Писатель + Критик)

Гипотеза: добавление Архитектора улучшит структурность рассказа и повысит 
среднюю оценку до 8.0+.

Изменения по сравнению с Экспериментом №1:
1. Архитектор создаёт план рассказа (вместо ручного написания планов)
2. Писатель получает метод revise_scene() с системным промптом
3. Критик обязан указывать конкретные цитаты из текста
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.architect import ArchitectAgent
from agents.writer import WriterAgent
from agents.critic import CriticAgent
from memory.state_manager import StateManager
from memory.ontology import Character, CharacterState
import json
import time

# Параметры эксперимента
MAX_REVISIONS = 3
QUALITY_THRESHOLD = 8.0
NUM_SCENES = 3

IDEA = "Мужчина возвращается домой после долгой командировки и обнаруживает, что жена ушла. Он находит записку и должен решить — искать её или отпустить."
GENRE = "психологическая драма"


def run_experiment():
    """Запуск эксперимента №2"""
    
    print("=" * 70)
    print("ЭКСПЕРИМЕНТ №2: Трёхагентная система (Архитектор + Писатель + Критик)")
    print("=" * 70)
    print(f"Идея: {IDEA}")
    print(f"Жанр: {GENRE}")
    print(f"Гипотеза: добавление Архитектора повысит оценку до 8.0+")
    print("=" * 70)
    
    # Инициализация агентов
    architect = ArchitectAgent()
    writer = WriterAgent()
    critic = CriticAgent()
    sm = StateManager()
    
    start_time = time.time()
    
    # Шаг 1: Архитектор создаёт план
    print("\n[Шаг 1] Архитектор создаёт план рассказа...")
    plan = architect.create_plan(IDEA, GENRE)
    
    title = plan.get('title', 'Без названия')
    scenes = plan.get('scenes', [])
    characters = plan.get('characters', [])
    world_facts = plan.get('world_facts', [])
    
    print(f"  Название: {title}")
    print(f"  Сцен: {len(scenes)}")
    print(f"  Персонажей: {len(characters)}")
    
    # Инициализация онтологии
    sm.initialize(
        title=title,
        genre=GENRE,
        theme=plan.get('theme', '')
    )
    
    # Добавление персонажей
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
    
    for scene_plan in scenes[:NUM_SCENES]:  # Ограничиваем число сцен
        scene_num = scene_plan.get('scene_number', len(final_story) + 1)
        print(f"\n{'=' * 70}")
        print(f"СЦЕНА {scene_num}: {scene_plan.get('location', '?')} ({scene_plan.get('time', '?')})")
        print(f"{'=' * 70}")
        
        # Первая попытка
        print(f"\n[Итерация {total_iterations + 1}] Писатель генерирует черновик...")
        result = writer.write_scene(scene_plan, sm.get_context(), scene_num)
        scene_text = result.get('scene_text', '')
        total_iterations += 1
        
        # Цикл доработок
        for revision in range(MAX_REVISIONS):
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
            
            print(f"  ️ Требуется доработка. Замечания:")
            for issue in issues[:3]:
                print(f"     - {issue.get('problem', '?')}")
                if issue.get('quote'):
                    print(f"       Цитата: \"{issue.get('quote', '')[:50]}...\"")
                print(f"       Предложение: {issue.get('suggestion', '?')}")
            
            # Доработка через revise_scene
            critic_feedback = ""
            for issue in issues:
                critic_feedback += f"- Проблема: {issue.get('problem', '?')}\n"
                critic_feedback += f"  Цитата: \"{issue.get('quote', '?')}\"\n"
                critic_feedback += f"  Предложение: {issue.get('suggestion', '?')}\n\n"
            
            scene_text = writer.revise_scene(
                original_text=scene_text,
                critic_feedback=critic_feedback,
                scene_plan=scene_plan,
                ontology_context=sm.get_context()
            )
        
        final_story.append(scene_text)
        print(f"\n✅ Сцена {scene_num} завершена ({len(scene_text.split())} слов)")
    
    # Итоги
    elapsed = time.time() - start_time
    avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
    
    print(f"\n{'=' * 70}")
    print("ИТОГИ ЭКСПЕРИМЕНТА №2")
    print(f"{'=' * 70}")
    print(f"Всего итераций: {total_iterations}")
    print(f"Средняя оценка: {avg_score:.1f} / 10")
    print(f"Время выполнения: {elapsed:.0f} сек ({elapsed/60:.1f} мин)")
    print(f"Объём рассказа: {sum(len(s.split()) for s in final_story)} слов")
    print(f"{'=' * 70}")
    
    # Сравнение с Экспериментом №1
    print(f"\n СРАВНЕНИЕ С ЭКСПЕРИМЕНТОМ №1:")
    print(f"   Эксп. №1: 7.4 балла, 12 итераций, 105 сек")
    print(f"   Эксп. №2: {avg_score:.1f} балла, {total_iterations} итераций, {elapsed:.0f} сек")
    print(f"   Изменение: {avg_score - 7.4:+.1f} балла")
    
    # Сохранение результатов
    results = {
        "experiment": 2,
        "hypothesis": "Добавление Архитектора улучшит структурность и повысит оценку до 8.0+",
        "configuration": "3 агента: Architect + Writer + Critic",
        "changes_from_exp1": [
            "Архитектор создаёт план (вместо ручного написания)",
            "Писатель использует revise_scene() с системным промптом",
            "Критик обязан указывать конкретные цитаты"
        ],
        "results": {
            "total_iterations": total_iterations,
            "average_score": avg_score,
            "execution_time_sec": elapsed,
            "story_word_count": sum(len(s.split()) for s in final_story),
            "scores_per_scene": all_scores
        },
        "story_plan": plan,
        "story": final_story
    }
    
    with open('output/experiment_2_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    with open('output/experiment_2_story.txt', 'w', encoding='utf-8') as f:
        f.write(f"ЭКСПЕРИМЕНТ №2: {title}\n")
        f.write(f"Жанр: {GENRE}\n")
        f.write(f"Тема: {plan.get('theme', '')}\n\n")
        for i, scene in enumerate(final_story, 1):
            f.write(f"{'=' * 60}\n")
            f.write(f"СЦЕНА {i}\n")
            f.write(f"{'=' * 60}\n\n")
            f.write(scene)
            f.write("\n\n")
    
    print(f"\n💾 Результаты сохранены:")
    print(f"   - output/experiment_2_results.json")
    print(f"   - output/experiment_2_story.txt")
    
    return results


if __name__ == "__main__":
    run_experiment()