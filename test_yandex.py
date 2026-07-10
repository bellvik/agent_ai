from llm.yandex_gpt import YandexGPT

def test_simple():
    """Простой тест"""
    llm = YandexGPT(temperature=0.3)
    
    messages = [
        {"role": "user", "text": "Напиши одно предложение о закате."}
    ]
    
    response = llm.invoke(messages)
    print("Ответ модели:")
    print(response)
    print("\n✅ YandexGPT работает!")

def test_json():
    """Тест JSON-режима"""
    llm = YandexGPT(temperature=0.3)
    
    messages = [
        {"role": "system", "text": "Ты возвращаешь данные в формате JSON."},
        {"role": "user", "text": "Верни JSON с полями name (строка) и age (число). Придумай персонажа."}
    ]
    
    result = llm.invoke_json(messages)
    print("Распарсенный JSON:")
    print(result)
    print(f"Тип: {type(result)}")
    print("\n✅ JSON-режим работает!")

if __name__ == "__main__":
    print("=" * 50)
    print("ТЕСТ 1: Простой запрос")
    print("=" * 50)
    test_simple()
    
    print("\n" + "=" * 50)
    print("ТЕСТ 2: JSON-режим")
    print("=" * 50)
    test_json()