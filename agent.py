import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai_module import OpenAIService
from free_ai_module import FreeAIService

# Загружаем переменные окружения
load_dotenv()


class SocialPostAgent:
    def __init__(self, provider: str = "openai"):
        """
        Args:
            provider: AI провайдер ('openai', 'gemini', 'ollama')
        """
        self.provider = provider.lower()
        
        if self.provider == "openai":
            self.ai_service = OpenAIService()
        else:
            self.ai_service = FreeAIService(provider)
        
        print(f"Используется провайдер: {self.provider}")
    
    
    def extract_text_from_url(self, url: str) -> str:
        """
        Извлекает текст с веб-страницы.
        
        Args:
            url (str): URL веб-страницы
            
        Returns:
            str: Очищенный текст со страницы
            
        Raises:
            requests.RequestException: При ошибке загрузки страницы
        """
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Удаляем ненужные элементы
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Получаем текст
            text = soup.get_text()
            
            # Очищаем от лишних пробелов и переносов
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            return text[:5000]  # Ограничиваем размер для экономии токенов
            
        except requests.RequestException as e:
            raise Exception(f"Ошибка при загрузке страницы {url}: {str(e)}")
    
    def generate_post(self, url: str, style: str = "ироничный") -> str:
        """
        Генерирует пост для социальных сетей по содержимому веб-страницы.
        
        Args:
            url (str): URL веб-страницы
            style (str): Стиль поста (по умолчанию "ироничный")
            
        Returns:
            str: Сгенерированный пост (до 800 символов)
            
        Raises:
            Exception: При ошибке обработки
        """
        try:
            # Извлекаем текст со страницы
            page_text = self.extract_text_from_url(url)
            
            # Создаем промпт для генерации поста
            prompt = f"""Ты автор постов в соцсетях. Напиши {style} пост по этой теме.

Содержание страницы:
{page_text}

Требования:
- Пост должен быть до 800 символов
- Стиль: {style}
- Пост должен соответствовать содержанию страницы
- Должен быть легко читаемым и пригодным для публикации
- Используй эмодзи для привлечения внимания

Напиши только текст поста, без лишних комментариев."""
            
            # Генерируем пост через выбранный AI сервис
            post = self.ai_service.generate_text(prompt)
            
            # Ограничиваем длину поста
            if len(post) > 800:
                post = post[:797] + "..."
            
            return post
            
        except Exception as e:
            raise Exception(f"Ошибка при генерации поста: {str(e)}")


def main():
    """Пример использования агента."""
    try:
        print("Доступные AI провайдеры:")
        print("1. openai (платный, качественный)")
        print("2. gemini (бесплатный лимит)")
        print("3. groq (быстрый, бесплатный лимит)")
        print("4. huggingface (бесплатный)")
        print("5. cohere (бесплатный лимит)")
        print("6. ollama (локальный)")
        
        provider_choice = input("\nВыберите провайдер (1-6, по умолчанию 2-gemini): ").strip()
        
        provider_map = {
            "1": "openai", 
            "2": "gemini", 
            "3": "groq",
            "4": "huggingface",
            "5": "cohere",
            "6": "ollama"
        }
        provider = provider_map.get(provider_choice, "gemini")
        
        agent = SocialPostAgent(provider)
        
        # Пример использования
        url = input("Введите URL страницы: ")
        style = input("Введите стиль поста (по умолчанию 'ироничный'): ") or "ироничный"
        
        print("\nГенерирую пост...")
        post = agent.generate_post(url, style)
        
        print("\n" + "="*50)
        print("СГЕНЕРИРОВАННЫЙ ПОСТ:")
        print("="*50)
        print(post)
        print("="*50)
        print(f"Длина поста: {len(post)} символов")
        
    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем.")
    except Exception as e:
        print(f"Ошибка: {e}")
        print("\nПроверьте:")
        print("- Правильность API ключей в .env файле")
        print("- Доступность выбранного провайдера")
        print("- Корректность URL")


if __name__ == "__main__":
    main()