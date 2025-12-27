// Основной JavaScript для фронтенда
class PostGenerator {
    constructor() {
        this.form = document.getElementById('postForm');
        this.generateBtn = document.getElementById('generateBtn');
        this.testBtn = document.getElementById('testBtn');
        this.btnText = document.getElementById('btnText');
        this.spinner = document.getElementById('spinner');
        this.resultSection = document.getElementById('result');
        this.generatedPost = document.getElementById('generatedPost');
        this.charCount = document.getElementById('charCount');
        this.copyBtn = document.getElementById('copyBtn');
        this.errorDiv = document.getElementById('error');
        this.status = document.getElementById('status');
        
        this.initializeEventListeners();
        this.checkAPIHealth();
    }

    initializeEventListeners() {
        // Обработчик отправки формы
        this.form.addEventListener('submit', (e) => {
            e.preventDefault();
            this.generatePost();
        });

        // Обработчик кнопки копирования
        this.copyBtn.addEventListener('click', () => {
            this.copyToClipboard();
        });

        // Обработчик тестовой кнопки
        this.testBtn.addEventListener('click', () => {
            this.testGenerate();
        });

        // Автоматическое обновление счетчика символов
        this.generatedPost.addEventListener('input', () => {
            this.updateCharCount();
        });

        // Валидация URL в реальном времени
        const urlInput = document.getElementById('url');
        urlInput.addEventListener('input', () => {
            this.validateURL(urlInput.value);
        });
    }

    async checkAPIHealth() {
        try {
            const response = await fetch('/api/health');
            if (response.ok) {
                this.status.innerHTML = '🟢 API готов к работе';
                this.status.className = 'status-ok';
            } else {
                throw new Error('API недоступен');
            }
        } catch (error) {
            this.status.innerHTML = '🔴 API недоступен';
            this.status.className = 'status-error';
            console.error('Ошибка проверки API:', error);
        }
    }

    validateURL(url) {
        const urlInput = document.getElementById('url');
        try {
            new URL(url);
            urlInput.style.borderColor = '#28a745';
            return true;
        } catch {
            if (url) {
                urlInput.style.borderColor = '#dc3545';
            } else {
                urlInput.style.borderColor = '#e0e0e0';
            }
            return false;
        }
    }

    async generatePost() {
        const formData = new FormData(this.form);
        const url = formData.get('url');
        const style = formData.get('style');

        // Валидация
        if (!url || !this.validateURL(url)) {
            this.showError('Пожалуйста, введите корректный URL');
            return;
        }

        this.setLoading(true);
        this.hideError();

        try {
            const response = await fetch('/api/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    url: url,
                    style: style
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();

            if (result.success) {
                this.displayResult(result.post, result.length);
            } else {
                throw new Error(result.error || 'Неизвестная ошибка');
            }

        } catch (error) {
            console.error('Ошибка генерации:', error);
            this.showError(`Ошибка генерации поста: ${error.message}`);
        } finally {
            this.setLoading(false);
        }
    }

    async testGenerate() {
        this.hideError();
        
        try {
            const response = await fetch('/api/test', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();

            if (result.success) {
                this.displayResult(result.post, result.length);
            } else {
                throw new Error(result.error || 'Тестовая ошибка');
            }

        } catch (error) {
            console.error('Ошибка тестирования:', error);
            this.showError(`Ошибка тестирования: ${error.message}`);
        }
    }

    setLoading(isLoading) {
        if (isLoading) {
            this.generateBtn.disabled = true;
            this.btnText.style.display = 'none';
            this.spinner.style.display = 'inline-block';
            this.generateBtn.innerHTML = 'Генерируем пост... <div class="spinner"></div>';
        } else {
            this.generateBtn.disabled = false;
            this.btnText.style.display = 'inline';
            this.spinner.style.display = 'none';
            this.generateBtn.innerHTML = '<span id="btnText">✨ Сгенерировать пост</span>';
        }
    }

    displayResult(post, length) {
        this.generatedPost.value = post;
        this.updateCharCount(length);
        
        // Показываем блок результата с анимацией
        this.resultSection.classList.add('show');
        
        // Плавная прокрутка к результату
        setTimeout(() => {
            this.resultSection.scrollIntoView({ 
                behavior: 'smooth',
                block: 'start'
            });
        }, 200);

        // Добавляем эффект появления
        this.generatedPost.classList.add('loading');
        setTimeout(() => {
            this.generatedPost.classList.remove('loading');
        }, 500);
    }

    updateCharCount(length = null) {
        const count = length || this.generatedPost.value.length;
        this.charCount.textContent = `${count}/800 символов`;
        
        // Цветовая индикация длины
        if (count > 800) {
            this.charCount.style.color = '#dc3545';
        } else if (count > 600) {
            this.charCount.style.color = '#ffc107';
        } else {
            this.charCount.style.color = '#28a745';
        }
    }

    async copyToClipboard() {
        const text = this.generatedPost.value;
        if (!text) {
            this.showError('Нет текста для копирования');
            return;
        }

        try {
            await navigator.clipboard.writeText(text);
            
            // Показываем успешное копирование
            const originalText = this.copyBtn.textContent;
            this.copyBtn.textContent = '✅ Скопировано!';
            this.copyBtn.classList.add('copied');
            
            setTimeout(() => {
                this.copyBtn.textContent = originalText;
                this.copyBtn.classList.remove('copied');
            }, 2000);

        } catch (error) {
            console.error('Ошибка копирования:', error);
            
            // Fallback для старых браузеров
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            
            try {
                document.execCommand('copy');
                this.copyBtn.textContent = '✅ Скопировано!';
            } catch (fallbackError) {
                this.showError('Не удалось скопировать текст');
            }
            
            document.body.removeChild(textArea);
        }
    }

    showError(message) {
        this.errorDiv.textContent = message;
        this.errorDiv.classList.add('show');
        
        // Автоматически скрываем ошибку через 5 секунд
        setTimeout(() => {
            this.hideError();
        }, 5000);
    }

    hideError() {
        this.errorDiv.classList.remove('show');
    }
}

// Дополнительные утилиты
class UIEffects {
    static addRippleEffect(element, event) {
        const ripple = document.createElement('div');
        const rect = element.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = event.clientX - rect.left - size / 2;
        const y = event.clientY - rect.top - size / 2;
        
        ripple.style.cssText = `
            position: absolute;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.6);
            transform: scale(0);
            animation: ripple 0.6s linear;
            width: ${size}px;
            height: ${size}px;
            left: ${x}px;
            top: ${y}px;
            pointer-events: none;
        `;
        
        element.appendChild(ripple);
        
        setTimeout(() => {
            ripple.remove();
        }, 600);
    }
}

// Добавляем CSS для анимации ripple
const style = document.createElement('style');
style.textContent = `
    @keyframes ripple {
        to {
            transform: scale(2);
            opacity: 0;
        }
    }
    
    .generate-btn {
        position: relative;
        overflow: hidden;
    }
`;
document.head.appendChild(style);

// Добавляем эффект ripple к кнопке
document.addEventListener('DOMContentLoaded', () => {
    const generateBtn = document.getElementById('generateBtn');
    generateBtn.addEventListener('click', (e) => {
        UIEffects.addRippleEffect(generateBtn, e);
    });
});

// Инициализация приложения
document.addEventListener('DOMContentLoaded', () => {
    new PostGenerator();
    
    // Добавляем плавные переходы для всех интерактивных элементов
    const interactiveElements = document.querySelectorAll('input, select, button, textarea');
    interactiveElements.forEach(element => {
        element.style.transition = 'all 0.3s ease';
    });
    
    console.log('🚀 Social Post Generator загружен');
});

// Обработка ошибок JavaScript
window.addEventListener('error', (e) => {
    console.error('Глобальная ошибка:', e.error);
});

// Service Worker для офлайн работы (опционально)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}