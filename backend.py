"""
FastAPI бэкенд для генерации постов в соцсетях.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai_module import OpenAIService
from free_ai_module import FreeAIService

# Загружаем переменные окружения
load_dotenv(override=True)  # Принудительно перезагружаем .env файл

print(f"DEBUG: OPENAI_API_KEY из backend.py: {os.getenv('OPENAI_API_KEY')[:20]}..." if os.getenv('OPENAI_API_KEY') else "DEBUG: Ключ не найден в backend.py!")

app = FastAPI(
    title="Social Post Generator API",
    description="API для генерации постов в социальных сетях",
    version="1.0.0"
)

# Настройка CORS для фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем статические файлы фронтенда
app.mount("/static", StaticFiles(directory="frontend"), name="static")


class PostRequest(BaseModel):
    url: str
    style: str = "ироничный"


class PostResponse(BaseModel):
    post: str
    length: int
    success: bool
    error: str = None


class SocialPostService:
    """Сервис для генерации постов."""
    
    def __init__(self):
        self.ai_services = {}
    
    def get_ai_service(self, provider: str):
        """Получает AI сервис для указанного провайдера."""
        if provider not in self.ai_services:
            if provider == "openai":
                self.ai_services[provider] = OpenAIService()
            else:
                self.ai_services[provider] = FreeAIService(provider)
        return self.ai_services[provider]
    
    def extract_text_from_url(self, url: str) -> str:
        """Извлекает текст с веб-страницы."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, timeout=10, headers=headers)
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
    
    def generate_post(self, url: str, style: str, provider: str) -> str:
        """Генерирует пост для социальных сетей."""
        try:
            print(f"DEBUG: Начинаем генерацию для URL: {url}")
            
            # Извлекаем текст со страницы
            page_text = self.extract_text_from_url(url)
            print(f"DEBUG: Извлечено {len(page_text)} символов текста")
            
            # Создаем промпт для генерации поста
            prompt = f"""Ты профессиональный SMM-специалист. Создай {style} пост для социальных сетей на русском языке.

КОНТЕНТ:
{page_text[:2000]}

ТРЕБОВАНИЯ:
- Пост на русском языке
- Стиль: {style}
- Длина: 300-500 символов
- Добавь 2-3 релевантных эмодзи
- Включи 3-5 хештегов
- Сделай пост привлекательным и читаемым
- НЕ используй английские слова

Напиши ТОЛЬКО готовый пост без комментариев:"""
            
            # Получаем AI сервис
            ai_service = self.get_ai_service(provider)
            print(f"DEBUG: Используем AI сервис: {provider}")
            
            # Генерируем пост
            post = ai_service.generate_text(prompt)
            print(f"DEBUG: Сгенерирован пост длиной {len(post)} символов")
            
            # Ограничиваем длину поста
            if len(post) > 800:
                post = post[:797] + "..."
            
            return post
            
        except Exception as e:
            raise Exception(f"Ошибка при генерации поста: {str(e)}")


# Создаем экземпляр сервиса
post_service = SocialPostService()


@app.get("/")
async def serve_frontend():
    """Служит главную страницу фронтенда."""
    return FileResponse("frontend/index.html")


@app.get("/style.css")
async def serve_css():
    """Служит CSS файл."""
    return FileResponse("frontend/style.css")


@app.get("/script.js")
async def serve_js():
    """Служит JavaScript файл."""
    return FileResponse("frontend/script.js")


@app.get("/diagnostic")
async def serve_diagnostic():
    """Служит страницу диагностики."""
    return FileResponse("frontend/diagnostic.html")


@app.get("/api/providers")
async def get_providers():
    """Возвращает список доступных AI провайдеров."""
    return {
        "providers": [
            {"id": "openai", "name": "OpenAI", "type": "платный", "description": "Качественный, но платный"},
            {"id": "gemini", "name": "Google Gemini", "type": "бесплатный", "description": "Бесплатный лимит"},
            {"id": "groq", "name": "Groq", "type": "бесплатный", "description": "Быстрый, бесплатный лимит"},
            {"id": "huggingface", "name": "Hugging Face", "type": "бесплатный", "description": "Бесплатные модели"},
            {"id": "cohere", "name": "Cohere", "type": "бесплатный", "description": "Бесплатный лимит"},
            {"id": "ollama", "name": "Ollama", "type": "локальный", "description": "Локальные модели"}
        ]
    }


@app.post("/api/generate", response_model=PostResponse)
async def generate_post(request: PostRequest):
    """Генерирует пост для социальных сетей."""
    try:
        print(f"Получен запрос: URL={request.url}, Стиль={request.style}, Провайдер=openai")
        
        post = post_service.generate_post(
            url=request.url,
            style=request.style,
            provider="openai"
        )
        
        print(f"Сгенерирован пост: {post[:100]}...")
        
        return PostResponse(
            post=post,
            length=len(post),
            success=True
        )
        
    except Exception as e:
        error_message = str(e)
        print(f"Ошибка генерации: {error_message}")
        
        return PostResponse(
            post="",
            length=0,
            success=False,
            error=error_message
        )


@app.get("/api/health")
async def health_check():
    """Проверка здоровья API."""
    return {"status": "ok", "message": "Social Post Generator API работает"}


@app.post("/api/test")
async def test_generate():
    """Тестовый endpoint для быстрой проверки."""
    return PostResponse(
        post="🚀 Тестовый пост успешно сгенерирован! Это означает, что API работает корректно. ✨",
        length=88,
        success=True
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)