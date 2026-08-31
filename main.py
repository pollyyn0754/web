from http.server import BaseHTTPRequestHandler, HTTPServer
import traceback
import os

# Для начала определим настройки запуска
hostName = "localhost"  # Адрес для доступа по сети
serverPort = 8080  # Порт для доступа по сети


class MyServer(BaseHTTPRequestHandler):
    """
    Специальный класс, который отвечает за
    обработку входящих запросов от клиентов
    """

    def send_error_page(self, code, details=""):
        """Отправка страницы с ошибкой из HTML-файла"""
        error_files = {
            404: "404.html",
            500: "500.html"
        }

        error_file = error_files.get(code)
        if error_file and os.path.exists(error_file):
            try:
                with open(error_file, "r", encoding="utf-8") as file:
                    html_content = file.read()
                # Заменяем плейсхолдеры на реальные данные
                html_content = html_content.replace("{code}", str(code))
                html_content = html_content.replace("{details}", details if details else "")

                self.send_response(code)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(bytes(html_content, "utf-8"))
                return True
            except Exception as e:
                # Если не удалось прочитать файл ошибки, отправляем простой текст
                pass

        # Если файл ошибки не найден, отправляем простую страницу
        simple_error = f"""
        <!DOCTYPE html>
        <html>
        <head><meta charset="UTF-8"><title>Ошибка {code}</title></head>
        <body>
            <h1>Ошибка {code}</h1>
            <p>{'404 - Страница не найдена' if code == 404 else '500 - Внутренняя ошибка сервера'}</p>
            {f'<p><strong>Подробности:</strong> {details}</p>' if details else ''}
            <a href="/home.html">Вернуться на главную</a>
        </body>
        </html>
        """
        self.send_response(code)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(bytes(simple_error, "utf-8"))
        return False

    def serve_html_file(self, filename):
        """Универсальный метод для отдачи HTML-файлов"""
        try:
            with open(filename, "r", encoding="utf-8") as file:
                html_content = file.read()
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(bytes(html_content, "utf-8"))
            return True
        except FileNotFoundError:
            self.send_error_page(404, f"Файл {filename} не существует")
            return False
        except Exception as e:
            self.send_error_page(500, f"Ошибка при чтении файла: {str(e)}")
            return False

    def do_GET(self):
        """Метод для обработки входящих GET-запросов"""
        try:
            print(f"📥 Запрос: {self.path}")
            
            # Обработка разных путей
            if self.path == "/" or self.path == "/index.html":
                # Перенаправляем на home.html
                self.send_response(302)
                self.send_header("Location", "/contacts.html")
                self.end_headers()
                return
            
            elif self.path == "/home.html":
                self.serve_html_file("home.html")
            
            elif self.path == "/category.html":
                self.serve_html_file("category.html")
            
            elif self.path == "/contacts.html":
                self.serve_html_file("contacts.html")
            
            elif self.path == "/catalog.html":
                self.serve_html_file("catalog.html")
            
            elif self.path == "/404.html":
                self.serve_html_file("404.html")
            
            elif self.path == "/500.html":
                self.serve_html_file("500.html")
            
            else:
                # Если путь не найден - ошибка 404
                self.send_error_page(404, f"Путь '{self.path}' не существует")

        except Exception as e:
            # Если произошла любая другая ошибка - ошибка 500
            error_trace = traceback.format_exc()
            self.send_error_page(500, f"Внутренняя ошибка: {str(e)}\n\n{error_trace}")


if __name__ == "__main__":
    # Инициализация веб-сервера
    webServer = HTTPServer((hostName, serverPort), MyServer)
    print("="*60)
    print("🚀 СЕРВЕР ЗАПУЩЕН")
    print("="*60)
    print(f"📍 Адрес: http://{hostName}:{serverPort}")
    print(f"📂 Доступные страницы:")
    print(f"   - http://{hostName}:{serverPort}/              -> Перенаправляет на home.html")
    print(f"   - http://{hostName}:{serverPort}/home.html     Главная страница")
    print(f"   - http://{hostName}:{serverPort}/category.html Категории")
    print(f"   - http://{hostName}:{serverPort}/contacts.html Контакты")
    print(f"   - http://{hostName}:{serverPort}/catalog.html  Каталог")
    print(f"   - http://{hostName}:{serverPort}/404.html      Страница 404")
    print(f"   - http://{hostName}:{serverPort}/500.html      Страница 500")
    print(f"\n💡 Для остановки сервера нажмите Ctrl+C")
    print("="*60 + "\n")

    try:
        # Старт веб-сервера
        webServer.serve_forever()
    except KeyboardInterrupt:
        print("\n\n⏹️  Получен сигнал остановки сервера...")
        pass

    # Корректная остановка веб-сервера
    webServer.server_close()
    print("✅ Сервер успешно остановлен.")