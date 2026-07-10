"""
ЭКСПЕРИМЕНТ №1: Двухагентная система (Писатель + Критик)

Гипотеза: двух агентов достаточно для генерации качественного рассказа.
Проверка: генерируем рассказ из 3 сцен, Критик оценивает каждую, 
Писатель дорабатывает при оценке < 8.0.

Ожидаемые проблемы (по разделу 2.2 отчёта):
- Перегрузка Критика (не может одновременно следить за стилем и логикой)
- Отсутствие структурного планирования
- Накопление логических ошибок
"""

from agents.writer import WriterAgent
from agents.critic import CriticAgent
from memory.state_manager import StateManager
from memory.ontology import Character, CharacterState
import json
import time
from datetime import datetime

# Параметры эксперимента
MAX_REVISIONS = 3  # максимум доработок на сцену
QUALITY_THRESHOLD = 8.0
NUM_SCENES = 3

# Идея для рассказа
IDEA = "Мужчина возвращается домой после долгой командировки и обнаруживает, что жена ушла. Он находит записку и должен решить — искать её или отпустить."
GENRE = "психологическая драма"


def run_experiment():
    """Запуск эксперимента №1"""
    
    print("=" * 70)
    print("ЭКСПЕРИМЕНТ №1: Двухагентная система (Писатель + Критик)")
    print("=" * 70)
    print(f"Идея: {IDEA}")
    print(f"Жанр: {GENRE}")
    print(f"Сцен: {NUM_SCENES}")
    print(f"Порог качества: {QUALITY_THRESHOLD}")
    print(f"Макс. доработок на сцену: {MAX_REVISIONS}")
    print("=" * 70)
    
    # Инициализация
    writer = WriterAgent()
    critic = CriticAgent()
    sm = StateManager()
    
    sm.initialize(
        title="Эксперимент 1",
        genre=GENRE,
        theme="борьба между надеждой и принятием"
    )
    
    # Добавляем персонажа
    sm.add_character("alexander", Character(
        full_name="Александр Иванов",
        role="protagonist",
        current_state=CharacterState(location="дом", emotion="усталость"),
        knowledge=["вернулся из командировки"]
    ))
    
    sm.ontology.world_facts = [
        "современная Россия, провинциальный город",
        "осень, дождливая погода"
    ]
    
    # Планы сцен (упрощённые, без Архитектора)
    scenes_plans = [
        {
            "scene_number": 1,
            "location": "дом Александра",
            "time": "вечер",
            "characters_present": ["Александр"],
            "key_events": [
                "Александр возвращается домой после долгой командировки",
                "Обнаруживает, что квартира пустая",
                "Находит записку от жены на кухонном столе"
            ],
            "emotional_arc": "от усталости к шоку и растерянности",
            "subtext": "нарастающее беспокойство через детали",
            "target_word_count": 600
        },
        {
            "scene_number": 2,
            "location": "квартира друга",
            "time": "ночь",
            "characters_present": ["Александр", "Дмитрий"],
            "key_events": [
                "Александр приходит к другу Дмитрию",
                "Делится своими переживаниями",
                "Дмитрий высказывает своё мнение"
            ],
            "emotional_arc": "от отчаяния к попытке понять",
            "subtext": "друг знает больше, чем говорит",
            "target_word_count": 600
        },
        {
            "scene_number": 3,
            "location": "парк",
            "time": "утро",
            "characters_present": ["Александр"],
            "key_events": [
                "Александр приходит в парк, где гулял с женой",
                "Вспоминает совместные моменты",
                "Принимает решение"
            ],
            "emotional_arc": "от боли к принятию",
            "subtext": "решение не окончательное, есть надежда",
            "target_word_count": 600
        }
    ]
    
    # Метрики
    total_iterations = 0
    all_scores = []
    start_time = time.time()
    final_story = []
    
    # Генерация сцен
    for scene_plan in scenes_plans:
        scene_num = scene_plan["scene_number"]
        print(f"\n{'=' * 70}")
        print(f"СЦЕНА {scene_num}: {scene_plan['location']} ({scene_plan['time']})")
        print(f"{'=' * 70}")
        
        # Первая попытка
        print(f"\n[Итерация 1] Писатель генерирует черновик...")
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
            
            # Доработка
            print(f"  ⚠️ Требуется доработка. Замечания:")
            for issue in issues[:3]:
                print(f"     - {issue.get('problem', '?')}")
                print(f"       Предложение: {issue.get('suggestion', '?')}")
            
            # Формируем запрос на доработку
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
            # Пытаемся извлечь текст из ответа
            
        
        final_story.append(scene_text)
        print(f"\n✅ Сцена {scene_num} завершена ({len(scene_text.split())} слов)")
    
    # Итоги
    elapsed = time.time() - start_time
    avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
    
    print(f"\n{'=' * 70}")
    print("ИТОГИ ЭКСПЕРИМЕНТА №1")
    print(f"{'=' * 70}")
    print(f"Всего итераций: {total_iterations}")
    print(f"Средняя оценка: {avg_score:.1f} / 10")
    print(f"Время выполнения: {elapsed:.0f} сек ({elapsed/60:.1f} мин)")
    print(f"Объём рассказа: {sum(len(s.split()) for s in final_story)} слов")
    print(f"{'=' * 70}")
    
    # Сохранение результатов
    results = {
        "experiment": 1,
        "hypothesis": "Двух агентов (Писатель + Критик) достаточно для качественного рассказа",
        "configuration": "2 агента: Writer + Critic, без Архитектора и Контролёра логики",
        "results": {
            "total_iterations": total_iterations,
            "average_score": avg_score,
            "execution_time_sec": elapsed,
            "story_word_count": sum(len(s.split()) for s in final_story),
            "scores_per_scene": all_scores
        },
        "story": final_story
    }
    
    with open('output/experiment_1_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    with open('output/experiment_1_story.txt', 'w', encoding='utf-8') as f:
        f.write(f"ЭКСПЕРИМЕНТ №1: {GENRE}\n")
        f.write(f"Идея: {IDEA}\n\n")
        for i, scene in enumerate(final_story, 1):
            f.write(f"{'=' * 60}\n")
            f.write(f"СЦЕНА {i}\n")
            f.write(f"{'=' * 60}\n\n")
            f.write(scene)
            f.write("\n\n")
    
    print(f"\n💾 Результаты сохранены:")
    print(f"   - output/experiment_1_results.json")
    print(f"   - output/experiment_1_story.txt")
    
    return results


if __name__ == "__main__":
    run_experiment()