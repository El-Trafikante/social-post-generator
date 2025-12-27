"""
Тестер API ключей для проверки работоспособности.
"""

import os
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

def test_openai():
    """Тест OpenAI API."""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == 'your_openai_api_key_here':
        print("❌ OpenAI: API ключ не настроен")
        return False
    
    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Привет!"}],
            max_tokens=10
        )
        print("✅ OpenAI: Работает")
        return True
    except Exception as e:
        print(f"❌ OpenAI: {str(e)[:100]}...")
        return False

def test_groq():
    """Тест Groq API."""
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key or api_key == 'your_groq_api_key_here':
        print("❌ Groq: API ключ не настроен")
        return False
    
    try:
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
        }
        
        data = {
            "messages": [{"role": "user", "content": "Привет!"}],
            "model": "llama-3.1-70b-versatile",
            "max_tokens": 10,
            "temperature": 0.7,
        }
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Groq: Работает")
            return True
        else:
            print(f"❌ Groq: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Groq: {str(e)[:100]}...")
        return False

def test_gemini():
    """Тест Google Gemini API."""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key or api_key == 'your_gemini_api_key_here':
        print("❌ Gemini: API ключ не настроен")
        return False
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={api_key}"
        
        data = {
            "contents": [{
                "parts": [{"text": "Привет!"}]
            }],
            "generationConfig": {
                "maxOutputTokens": 10,
            }
        }
        
        response = requests.post(url, json=data, timeout=10)
        
        if response.status_code == 200:
            print("✅ Gemini: Работает")
            return True
        else:
            print(f"❌ Gemini: HTTP {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Gemini: {str(e)[:100]}...")
        return False

def main():
    print("🔑 Тестирование API ключей...")
    print("=" * 40)
    
    working_apis = []
    
    if test_openai():
        working_apis.append("OpenAI")
    
    if test_groq():
        working_apis.append("Groq")
    
    if test_gemini():
        working_apis.append("Gemini")
    
    print("=" * 40)
    
    if working_apis:
        print(f"✅ Работающие API: {', '.join(working_apis)}")
        print("\nИспользуйте любой из работающих провайдеров в веб-интерфейсе.")
    else:
        print("❌ Ни один API не работает!")
        print("\nПолучите ключи:")
        print("• OpenAI: https://platform.openai.com/api-keys")
        print("• Groq: https://console.groq.com/keys (БЕСПЛАТНЫЙ!)")
        print("• Gemini: https://aistudio.google.com/app/apikey")
    
    print("\nДля получения бесплатного ключа Groq:")
    print("1. Откройте https://console.groq.com/keys")
    print("2. Зарегистрируйтесь")
    print("3. Создайте API ключ")
    print("4. Вставьте в файл .env как GROQ_API_KEY=ваш_ключ")

if __name__ == "__main__":
    main()