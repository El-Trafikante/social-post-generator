"""
Модуль для работы с бесплатными AI API.
Поддерживает Google Gemini, Ollama и другие бесплатные сервисы.
"""

import os
import json
import requests
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class FreeAIService:
    """Сервис для работы с бесплатными AI API."""
    
    def __init__(self, provider: str = "gemini"):
        """
        Инициализация сервиса.
        
        Args:
            provider: Провайдер AI ('gemini', 'ollama', 'huggingface', 'groq', 'cohere')
        """
        self.provider = provider.lower()
        
        if self.provider == "gemini":
            self.api_key = os.getenv('GEMINI_API_KEY')
            self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent"
        elif self.provider == "ollama":
            self.base_url = os.getenv('OLLAMA_URL', 'http://localhost:11434')
            self.model = os.getenv('OLLAMA_MODEL', 'llama3.2:1b')
        elif self.provider == "huggingface":
            self.api_key = os.getenv('HUGGINGFACE_API_KEY')
            self.model = os.getenv('HUGGINGFACE_MODEL', 'microsoft/DialoGPT-medium')
            self.base_url = f"https://api-inference.huggingface.co/models/{self.model}"
        elif self.provider == "groq":
            self.api_key = os.getenv('GROQ_API_KEY')
            self.model = os.getenv('GROQ_MODEL', 'mixtral-8x7b-32768')
            self.base_url = "https://api.groq.com/openai/v1/chat/completions"
        elif self.provider == "cohere":
            self.api_key = os.getenv('COHERE_API_KEY')
            self.model = os.getenv('COHERE_MODEL', 'command-r-plus')
            self.base_url = "https://api.cohere.ai/v1/generate"
    
    def generate_text(self, prompt: str, max_tokens: int = 300) -> str:
        """
        Генерирует текст с помощью выбранного провайдера.
        
        Args:
            prompt: Промпт для генерации
            max_tokens: Максимальное количество токенов
            
        Returns:
            str: Сгенерированный текст
        """
        if self.provider == "gemini":
            return self._generate_gemini(prompt, max_tokens)
        elif self.provider == "ollama":
            return self._generate_ollama(prompt, max_tokens)
        elif self.provider == "huggingface":
            return self._generate_huggingface(prompt, max_tokens)
        elif self.provider == "groq":
            return self._generate_groq(prompt, max_tokens)
        elif self.provider == "cohere":
            return self._generate_cohere(prompt, max_tokens)
        else:
            raise ValueError(f"Неподдерживаемый провайдер: {self.provider}")
    
    def _generate_gemini(self, prompt: str, max_tokens: int) -> str:
        """Генерация через Google Gemini API."""
        if not self.api_key:
            raise ValueError("Google Gemini API ключ не найден. Установите GEMINI_API_KEY")
        
        headers = {
            'Content-Type': 'application/json',
        }
        
        data = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": max_tokens,
            }
        }
        
        try:
            response = requests.post(
                f"{self.base_url}?key={self.api_key}",
                headers=headers,
                json=data,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            
            if 'candidates' in result and len(result['candidates']) > 0:
                content = result['candidates'][0]['content']['parts'][0]['text']
                return content.strip()
            else:
                raise Exception("Не удалось получить ответ от Gemini API")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка Gemini API: {str(e)}")
    
    def _generate_ollama(self, prompt: str, max_tokens: int) -> str:
        """Генерация через локальный Ollama."""
        url = f"{self.base_url}/api/generate"
        
        data = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": max_tokens,
            }
        }
        
        try:
            response = requests.post(url, json=data, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '').strip()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка Ollama API: {str(e)}")
    
    def _generate_huggingface(self, prompt: str, max_tokens: int) -> str:
        """Генерация через Hugging Face Inference API."""
        if not self.api_key:
            raise ValueError("Hugging Face API ключ не найден. Установите HUGGINGFACE_API_KEY")
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
        }
        
        data = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": max_tokens,
                "temperature": 0.7,
                "return_full_text": False,
            }
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', '').strip()
            return str(result).strip()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка Hugging Face API: {str(e)}")
    
    def _generate_groq(self, prompt: str, max_tokens: int) -> str:
        """Генерация через Groq API."""
        if not self.api_key:
            raise ValueError("Groq API ключ не найден. Установите GROQ_API_KEY")
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
        }
        
        data = {
            "messages": [
                {
                    "role": "system",
                    "content": "Ты опытный автор контента для социальных сетей."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": 0.7,
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка Groq API: {str(e)}")
    
    def _generate_cohere(self, prompt: str, max_tokens: int) -> str:
        """Генерация через Cohere API."""
        if not self.api_key:
            raise ValueError("Cohere API ключ не найден. Установите COHERE_API_KEY")
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
        }
        
        data = {
            "model": self.model,
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": 0.7,
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result['generations'][0]['text'].strip()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Ошибка Cohere API: {str(e)}")
    
    def validate_connection(self) -> bool:
        """
        Проверяет доступность выбранного провайдера.
        
        Returns:
            bool: True если провайдер доступен
        """
        try:
            if self.provider == "gemini":
                return bool(self.api_key)
            elif self.provider == "ollama":
                response = requests.get(f"{self.base_url}/api/tags", timeout=10)
                return response.status_code == 200
            elif self.provider == "huggingface":
                return bool(self.api_key)
            elif self.provider == "groq":
                return bool(self.api_key)
            elif self.provider == "cohere":
                return bool(self.api_key)
            return False
        except Exception:
            return False


# Пример использования:
if __name__ == "__main__":
    # Тест Gemini API
    try:
        gemini = FreeAIService("gemini")
        if gemini.validate_connection():
            result = gemini.generate_text("Напиши короткий пост о технологиях")
            print("Gemini:", result)
    except Exception as e:
        print(f"Ошибка Gemini: {e}")
    
    # Тест Ollama
    try:
        ollama = FreeAIService("ollama")
        if ollama.validate_connection():
            result = ollama.generate_text("Напиши короткий пост о технологиях")
            print("Ollama:", result)
    except Exception as e:
        print(f"Ошибка Ollama: {e}")