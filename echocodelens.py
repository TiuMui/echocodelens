# Copyright 2026 Timur Mustafin

# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at

#     http://www.apache.org/licenses/LICENSE-2.0

# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import subprocess
import sys
import time
from pathlib import Path
from urllib import request

CURRENT_PLATFORM = sys.platform
PAUSE = 3

ROLES = {
    'Ревьюер': 'System prompt for reviewer',
    # 'Программист': 'System prompt for programmer',
}

OLLAMA_BASE_URL = 'http://localhost:11434/api'
OLLAMA_TAGS_URL = f'{OLLAMA_BASE_URL}/tags'
NO_OLLAMA = """ОШИБКА: Команда 'ollama' не найдена.
Убедитесь, что Ollama установлена."""
NO_LLM = """Список языковых моделей пуст.
Установите хотя бы одну через Ollama.'"""


# ----- БЛОК РАБОТЫ С OLLAMA -----

def check_ollama_server() -> bool:

    """Проверяет доступность сервера Ollama.

    Через запрос к API Ollama.
    Возвращает: True или False.
    """

    try:
        with request.urlopen(OLLAMA_TAGS_URL, timeout=5) as response:
            return response.status == 200
    except Exception:
        return False


def start_ollama_server() -> None:

    """Запускает сервер Ollama.

    Командой 'ollama serve' в фоновом режиме.
    Ничего не возвращает.
    """

    out_null = subprocess.DEVNULL
    try:
        if CURRENT_PLATFORM == 'win32':
            subprocess.Popen(
                ['ollama', 'serve'],
                stdout=out_null,
                stderr=out_null,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        else:
            subprocess.Popen(
                ['ollama', 'serve'],
                stdout=out_null,
                stderr=out_null,
                start_new_session=True
            )
    except FileNotFoundError:
        print(NO_OLLAMA)
    except Exception as error:
        print(f'ОШИБКА: {error}')


def fetch_available_models() -> list[str]:

    """Получает список доступных языковых моделей.

    Выполняет запрос к API Ollama, получает ответ, парсит JSON.
    Возвращает: список имен моделей.
    """

    try:
        with request.urlopen(OLLAMA_TAGS_URL, timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
            models = [m['name'] for m in data.get('models', [])]
            return models
    except Exception as error:
        print(f"Ошибка при получении списка моделей: {error}")
        return []


def generate_analysis(model: str, system_prompt: str, content: str) -> str:

    """Взаимодействует с нейронной сетью для генерации ответа.

    Формирует JSON, отправляет POST-запрос к API Ollama с данными.
    Преобразует ответ от нейросети в строку.
    Принимает:
        model: имя модели;
        system_prompt: системная инструкция (роль);
        content: содержимое кода и контекст истории.
    Возвращает: ответ от нейросети.
    """


# ----- БЛОК РАБОТЫ С ФАЙЛАМИ И КОНТЕКСТОМ -----

def validate_code_file_path(user_path: str) -> Path:

    """Проверяет наличие и доступность файла по указанному пути.

    Принимает: путь к файлу с кодом.
    Возвращает: путь к файлу в виде объекта pathlib.Path.
    """

    if not user_path or not isinstance(user_path, str):
        raise ValueError('путь должен быть непустой строкой')

    code_path_obj = Path(user_path).resolve()
    if not code_path_obj.exists():
        raise FileNotFoundError(f'"{user_path}" - такой путь не существует')

    if code_path_obj.is_dir():
        raise IsADirectoryError(
            f'"{user_path}" - это директория'
        )
    if not code_path_obj.is_file():
        raise ValueError(
            f'"{user_path}" - это не файл'
        )

    try:
        with code_path_obj.open('r', encoding='utf-8'):
            pass
        return code_path_obj
    except PermissionError:
        raise PermissionError(f'нет доступа к файлу {code_path_obj}')
    except Exception as error:
        raise Exception(f'при проверке файла: {error}') from error


def get_file_content(path: Path) -> str:

    """Читает содержимое файла из переданного пути.

    Принимает:
        path: путь к файлу в виде объекта pathlib.Path.
    Возвращает: содержимое файла в виде строки.
    """

    try:
        with path.open('r', encoding='utf-8') as file:
            content = file.read()
        if not content.strip():
            raise ValueError('файл пустой')
        return content
    except ValueError as error:
        raise error
    except UnicodeDecodeError:
        raise UnicodeDecodeError('файл не читается как UTF-8.')
    except Exception as error:
        raise Exception(f'при чтении файла: {error}') from error


def find_previous_analysis(dir_path: Path) -> list[Path]:

    """Ищет файлы предыдущих результатов проверки кода.

    Сканирует директорию файла с кодом на наличие .md файлов, соответствующих
    файлу с проверяемым кодом (по паттерну их именования), содержащих
    результаты прошлых проверок этого кода.
    Принимает:
        dir_path: путь к лиректории с файлом кода в виде объекта pathlib.Path.
    Возвращает: список путей в виде объекта pathlib.Path к найденным
        файлам истории.
    """


def get_next_review_index(dir_path: Path) -> int:

    """Определяет порядковый номер текущей проверки кода (ревью).

    Анализирует существующие файлы .md с результатами прошлых проверок кода
    в директории и вычисляет порядковый номер (N) для текущего ревью.
    Принимает:
        dir_path: путь к лиректории с файлом кода в виде объекта pathlib.Path.
    Возвращает: порядковый номер текущей проверки кода (начиная с 1).
    """


def save_analysis_to_file(dir_path: Path, analysis: str) -> Path:

    """Сохраняет результат проверки кода в файл.

    Формирует <имя_файла>.md по заданному шаблону:
    DDMMYYYY_HHMMSS_N_ИмяФайлаСКодом.md и сохраняет содержимое ответа
    нейронной сети в этот файл в заданной директории.
    Принимает:
        dir_path: путь к лиректории с файлом кода в виде объекта pathlib.Path;
        analysis: текст анализа от нейросети.
    Возвращает: путь к файлу с результатом проверки кода
        в виде объекта pathlib.Path.
    """


# ----- БЛОК ИНТЕРФЕЙСА (CLI) -----

def get_user_choice(options: list[str], question: str) -> str:

    """Выводит список опций и запрашивает ввод пользователя.

    Обрабатывает ошибки ввода.
    Принимает:
        options: cписок доступных вариантов;
        question: текст вопроса для пользователя.
    Возвращает: выбранный пользователем вариант.
    """

    options_indices = [str(i) for i in range(1, len(options) + 1)]

    print(f'\n{question}')
    for number, option in enumerate(options, 1):
        print(f'{number} - {option}')

    while True:
        user_choice = input('\nВведите номер варианта > ').strip()

        try:
            if user_choice not in options_indices:
                raise Exception('нет такого варианта.')

            choice_index = int(user_choice) - 1
            return options[choice_index]

        except Exception as error:
            print(f'Неверный ввод: {error}')


def get_user_response(question: str) -> str:
    """Запрашивает ввод пользователя.

    Принимает:
        question: текст вопроса для пользователя.
    Возвращает: ответ пользователя.
    """

    print(f'\n{question}')
    return input('> ').strip()


def get_valid_code_file_path_and_content() -> tuple[Path, str]:
    """Получает валидное содержимое файла с кодом.

    С помощью вспомогательных функций:
        - запрашивает у пользователя путь к файлу с кодом;
        - валидирует путь к файлу с кодом;
        - получает и валидирует содержимое файла.
    Работает в цикле, пока не получит валидный результат.
    Возвращает: кортеж с валидными путем к файлу с кодом и его содержимым.
    """

    code_user_path = get_user_response('Введите путь к файлу с кодом:')
    message = '\nПовторите ввод пути:'
    while True:
        try:
            code_valid_path = validate_code_file_path(code_user_path)
            code_valid_content = get_file_content(code_valid_path)
            return code_valid_path, code_valid_content
        except ValueError as error:
            code_user_path = get_user_response(
                f'Ошибка данных: {error}. {message}'
            )
            continue
        except FileNotFoundError as error:
            code_user_path = get_user_response(
                f'Ошибка поиска: {error}. {message}'
            )
            continue
        except IsADirectoryError as error:
            code_user_path = get_user_response(
                f'Ошибка пути: {error}. {message}'
            )
            continue
        except PermissionError as error:
            code_user_path = get_user_response(
                f'Ошибка доступа: {error}. {message}'
            )
            continue
        except UnicodeDecodeError as error:
            code_user_path = get_user_response(
                f'Ошибка кодировки: {error}. {message}'
            )
            continue
        except Exception as error:
            code_user_path = get_user_response(
                f'ОШИБКА {error}. {message}'
            )
            continue


# ----- БЛОК ОСНОВНОГО ЦИКЛА -----

def run_analysis_pipeline() -> None:

    """Главная функция управления логикой программы.

    1. Проверка/запуск сервера Ollama, получение доступных моделей.
    2. Запрос модели и ее роли.
    3. Запрос пути к файлу с кодом и валидация.
    4. Поиск истории и запрос о ее включении.
    5. Формирование промпта: роль, история, код.
    6. Вызов генерации анализа.
    7. Сохранение результата и вывод финального сообщения.

    Дополнительно: вывод промежуточных сообщений пользователю.
    """

    # ----- ПРОВЕРКА СТАТУСА ЛОКАЛЬНОГО СЕРВЕРА OLLAMA -----
    print('Проверка статуса сервера Ollama...')
    if not check_ollama_server():
        print('Сервер Ollama не запущен. Запуск в фоновом режиме...')
        start_ollama_server()
        time.sleep(PAUSE)
    if check_ollama_server():
        print('Сервер Ollama активен.')
    else:
        print('Сервер Ollama не может быть запущен.')
        sys.exit()

    # ----- ВЫБОР НЕОБХОДИМОЙ ЯЗЫКОВОЙ МОДЕЛИ -----
    print('Загрузка списка языковых моделей...')
    models = fetch_available_models()
    if not models:
        print(NO_LLM)
        sys.exit()
    if len(models) > 1:
        model_request = 'Выберите языковую модель для анализа кода:'
        selected_models = get_user_choice(models, model_request)
        print(f'Выбрана модель: {selected_models}')
    else:
        selected_models = models[0]
        print(f'Будет использована модель: {selected_models}')

    # ----- ВЫБОР РОЛИ ИИ В АНАЛИЗЕ КОДА -----
    roles = [role for role in ROLES]
    if len(roles) > 1:
        role_request = 'Выберите роль ИИ для анализа кода:'
        selected_role = get_user_choice(roles, role_request)
        print(f'Выбрана роль: {selected_role}')
    else:
        selected_role = roles[0]
        print(f'Роль ИИ: {selected_role}')

    # ----- РАБОТА С ФАЙЛОМ С КОДОМ -----
    code_path, code_content = get_valid_code_file_path_and_content()
    print(f'Файл "{code_path.name}" будет проанализирован...')

    # ----- ВРЕМЕННЫЕ ПРОВЕРКИ -----
    print(models)
    print(f'Объект pathlib.Path: {code_path}', type(code_path), sep='\n')
    print(code_content)


if __name__ == '__main__':
    run_analysis_pipeline()
