from openai import OpenAI
from config import YC_FOLDER_ID, YC_API_KEY, YC_BASE_URL, YC_MODEL, TEMPERATURE, MAX_TOKENS
import json
import re
from typing import List, Dict

class YandexGPT:
    """Обёртка над YandexGPT через OpenAI-compatible API"""
    
    def __init__(
        self,
        temperature: float = TEMPERATURE,
        max_tokens: int = MAX_TOKENS
    ):
        if not YC_API_KEY:
            raise ValueError("YC_API_KEY не установлен в .env")
        
        self.client = OpenAI(
            api_key=YC_API_KEY,
            base_url=YC_BASE_URL,
            project=YC_FOLDER_ID
        )
        self.model = YC_MODEL
        self.temperature = temperature
        self.max_tokens = max_tokens
    
    def invoke(self, messages: List[Dict[str, str]]) -> str:
        """Вызов модели"""
        # Преобразуем messages в формат OpenAI
        openai_messages = []
        for msg in messages:
            role = msg["role"]
            if role == "system":
                role = "system"
            elif role == "user":
                role = "user"
            elif role == "assistant":
                role = "assistant"
            
            openai_messages.append({
                "role": role,
                "content": msg["text"]
            })
        
        response = self.client.responses.create(
            model=self.model,
            temperature=self.temperature,
            instructions="",  # System message уже в messages
            input=openai_messages,
            max_output_tokens=self.max_tokens
        )
        
        return response.output_text
    
    def invoke_json(self, messages: List[Dict[str, str]], max_retries: int = 3) -> Dict:
        """Вызов с гарантированным JSON"""
        # Добавляем инструкцию вернуть JSON
        if messages and messages[0]["role"] == "system":
            messages = messages.copy()
            messages[0] = {
                "role": "system",
                "text": messages[0]["text"] + "\n\nВАЖНО: Ответь СТРОГО в формате валидного JSON. Никакого текста до или после JSON."
            }
        
        for attempt in range(max_retries):
            try:
                response = self.invoke(messages)
                json_str = self._extract_json(response)
                return json.loads(json_str)
            except json.JSONDecodeError:
                if attempt == max_retries - 1:
                    raise ValueError(f"Невалидный JSON после {max_retries} попыток: {response[:500]}")
    
    @staticmethod
    def _extract_json(text: str) -> str:
        """Извлечение JSON из текста"""
        # Если есть ```json ... ```
        match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
        if match:
            return match.group(1).strip()
        
        # Иначе ищем первую { и последнюю }
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1:
            return text[start:end + 1]
        
        return text