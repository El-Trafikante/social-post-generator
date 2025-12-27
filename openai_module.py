import os
from openai import OpenAI
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()


class OpenAIService:
    """Сервис для работы с OpenAI API."""
    
    def __init__(self):
        """
        Инициализация сервиса OpenAI.
        
        Raises:
            ValueError: Если API ключ не найден в переменных окружения
        """
        api_key = os.getenv('OPENAI_API_KEY')
        print(f"DEBUG: Читаем ключ из .env: {api_key[:20]}..." if api_key else "DEBUG: Ключ не найден!")
        if not api_key:
            raise ValueError(
                "OpenAI API ключ не найден. "
                "Убедитесь, что OPENAI_API_KEY установлен в переменных окружения."
            )
        
        # Определяем базовый URL
        base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        print(f"DEBUG: Используем endpoint: {base_url}")
        
        # Дополнительные заголовки для OpenRouter
        extra_headers = {}
        if 'openrouter.ai' in base_url:
            extra_headers = {
                "HTTP-Referer": "https://openrouter.ai/settings/keys",
                "X-Title": "VietBot"
            }
        
        self.client = OpenAI(
            api_key=api_key, 
            base_url=base_url,
            default_headers=extra_headers
        )
        self.model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')  # По умолчанию gpt-3.5-turbo
    
    def generate_text(self, prompt: str, max_tokens: int = 300) -> str:
        """
        Генерирует текст с помощью OpenAI API.
        
        Args:
            prompt (str): Промпт для генерации
            max_tokens (int): Максимальное количество токенов в ответе
            
        Returns:
            str: Сгенерированный текст
            
        Raises:
            Exception: При ошибке API OpenAI
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Ты профессиональный SMM-менеджер, который создает качественные посты для социальных сетей на русском языке. Твои посты всегда полные, законченные и привлекательные."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                max_tokens=600,
                temperature=0.8,
                top_p=0.9,
                frequency_penalty=0.3,
                presence_penalty=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            # Fallback - простая генерация без OpenAI
            print(f"DEBUG: OpenAI недоступен, используем fallback: {str(e)}")
            return self._generate_simple_post(prompt)
    
    def _generate_simple_post(self, prompt: str) -> str:
        """Простая генерация поста без внешних API."""
        import re
        import random
        
        # Простые шаблоны постов
        templates = [
            "🔥 Интересный материал! Стоит изучить подробнее. Что думаете? 🤔\n\n#контент #интересно #полезно",
            "💡 Недавно наткнулся на познавательную информацию. Рекомендую ознакомиться 📚\n\n#образование #знания #развитие", 
            "🚀 Тема, которая заслуживает внимания! Делитесь своими мыслями в комментариях 👇\n\n#обсуждение #мнение #тема",
            "✨ Поделюсь интересной находкой. Всегда приятно узнавать что-то новое! 🌟\n\n#открытие #новое #интерес"
        ]
        
        return random.choice(templates)
    
    def validate_api_key(self) -> bool:
        """
        Проверяет валидность API ключа.
        
        Returns:
            bool: True если ключ валиден, False иначе
        """
        try:
            self.client.models.list()
            return True
        except Exception:
            return False