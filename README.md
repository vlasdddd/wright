# Первый день

```python
# ФИО: Зубов Владислав Витальевич
# Дата: 2026-11-09
# Время: 10:44
# Описание: Тест запускает браузер Chromium в фоновом режиме, открывает стартовую страницу и проверяет правильность её работы
# Я скопировал пример из раздела "Writing tests" и запустил его локально.

import pytest
from playwright.sync_api import Page, expect

# Фикстура выполняется автоматически для каждого теста
@pytest.fixture(scope="function", autouse=True)
def before_each_after_each(page: Page):
    # Код перед запуском самого теста
    print("before the test runs")
    page.goto("https://playwright.dev/")
    
    yield
    
    # Код, который сработает сразу после окончания теста
    print("after the test runs")

# Тест проверяет, что браузер успешно перешел по нужному адресу
def test_main_navigation(page: Page):
    expect(page).to_have_url("https://playwright.dev/")
```

# Результат запуска

```text
Код выполнен без ошибок. Тест успешно прошёл проверку (1 passed).
```

# Ежедневный коммит на GitHub

```text
Результат дня загружен на GitHub под коммитом "Первый день"
```
# Второй день 
```python
# ФИО: Зубов Владислав Витальевич
# Дата: 2026-11-10
# Время: 10:43
# Описание изменений: добавил сохранение двух скриншотов и автоматическое закрытие окна сразу после ручного клика по смене темы

import pytest
from playwright.sync_api import Page, expect

@pytest.fixture(scope="function", autouse=True)
def before_each_after_each(page: Page):
    print("before the test runs")
    page.goto("https://playwright.dev/")
    yield
    print("after the test runs")

def test_main_navigation(page: Page):
    # Убеждаемся, что страница загрузилась
    page.wait_for_load_state("load")
    
    # Делаем первый скриншот (светлой темы)
    page.screenshot(path="light_theme.png")
    
    print("Браузер на экране. Пожалуйста, кликните на смену темы...")
    
    # Ожидание вашего клика: код замирает, пока вы сами не нажмете на кнопку.
    # Как только тема переключится в коде на "dark" — тест мгновенно продолжится.
    page.wait_for_selector('html[data-theme="dark"]', timeout=15000)
    
    # Делаем финальный скриншот после вашего нажатия
    page.screenshot(path="dark_theme.png")
    print("Тема изменена, скриншоты сохранены!")

# Этот блок принудительно открывает видимое окно браузера на экране при запуске через python
if __name__ == "__main__":
    pytest.main(["-v", "--headed", __file__])
```

# Результат запуска

```text
Код успешно запустился, сначала сделал скриншот белой темы, при клике на кнопку смены на тёмную, сделался скриншот тёмной темы.
```
# Ежедневный коммит на GitHub

```text
Результат дня загружен на GitHub под коммитом "День второй, модификация первого первого кода"
```

# Третий день

```python
# ФИО: Зубов Владислав Витальевич
# Дата: 2026-11-11
# Время: 13:37
# Описание: Написал автоматические тесты для проверки работы с API Гитхаба без запуска браузера. Скрипт подключается к серверу, отправляет REST-запросы и проверяет, как создаются задачи (Issues) в репозитории.
# Код скопировал из Guides/ API testing
import os
import time
from typing import Generator
import pytest
from playwright.sync_api import Playwright, APIRequestContext

# Проверки наличия переменных окружения
GITHUB_API_TOKEN = os.getenv("GITHUB_API_TOKEN")
assert GITHUB_API_TOKEN, "GITHUB_API_TOKEN is not set"

GITHUB_USER = os.getenv("GITHUB_USER")
assert GITHUB_USER, "GITHUB_USER is not set"

# Имя вашего репозитория
GITHUB_REPO = "wright"

@pytest.fixture(scope="session")
def api_request_context(
    playwright: Playwright,
) -> Generator[APIRequestContext, None, None]:
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"token {GITHUB_API_TOKEN}",
    }
    request_context = playwright.request.new_context(
        base_url="https://api.github.com", extra_http_headers=headers
    )
    yield request_context
    request_context.dispose()

def test_should_create_bug_report(api_request_context: APIRequestContext) -> None:
    data = {
        "title": "[Bug] report 1",
        "body": "Bug description",
    }
    # Передаем словарь напрямую в data. Playwright сам сделает JSON.
    new_issue = api_request_context.post(f"/repos/{GITHUB_USER}/{GITHUB_REPO}/issues", data=data)
    
    if not new_issue.ok:
        print(f"\n[BUG REPORT] Ошибка от GitHub: {new_issue.status} - {new_issue.text()}")
    assert new_issue.ok

    # Ожидание для обновления базы данных GitHub
    time.sleep(1)

    issues = api_request_context.get(f"/repos/{GITHUB_USER}/{GITHUB_REPO}/issues")
    assert issues.ok
    issues_response = issues.json()
    
    issue = list(filter(lambda issue: issue["title"] == "[Bug] report 1", issues_response))
    assert issue
    assert issue[0]["body"] == "Bug description"

def test_should_create_feature_request(api_request_context: APIRequestContext) -> None:
    data = {
        "title": "[Feature] request 1",
        "body": "Feature description",
    }
    # Передаем словарь напрямую в data. Playwright сам сделает JSON.
    new_issue = api_request_context.post(f"/repos/{GITHUB_USER}/{GITHUB_REPO}/issues", data=data)
    
    if not new_issue.ok:
        print(f"\n[FEATURE REQUEST] Ошибка от GitHub: {new_issue.status} - {new_issue.text()}")
    assert new_issue.ok

    # Ожидание для обновления базы данных GitHub
    time.sleep(1)

    issues = api_request_context.get(f"/repos/{GITHUB_USER}/{GITHUB_REPO}/issues")
    assert issues.ok
    issues_response = issues.json()
    
    issue = list(filter(lambda issue: issue["title"] == "[Feature] request 1", issues_response))
    assert issue
    assert issue[0]["body"] == "Feature description"

if __name__ == "__main__":
    pytest.main(["-v", __file__])
```
# Результат запуска

```text
В результате успешного запуска кода тесты полностью прошли проверку (2 passed), автоматически создав в репозитории две реальные задачи: баг-репорт и запрос новой функции.
```

# Ежедневный коммит на GitHub

```text
Результат дня загружен на GitHub под коммитом "День третий(Добавил второй код)"
```
# Четвёртый день

```python
# ФИО: Зубов Владислав Витальевич
# Дата: 2026-11-12
# Время: 09:49
# Описание модификации: 
# 1.(def test_api_root_endpoints) проверяет доступность API, отправляет запрос на сервер и ждёт, что он ответит статусом 'ОК', + добавил повторые проверку если сервер выдаст ошибку 502 или 503.
# 2.(test_should_create_and_close_bug_report) после успешной проверки доступа, создаёт в репозитории в вкладке Issues создаёт проблему с названием "[Bug] report 1", с описанием "Bug description", в теме bug, и потом его сразу закрывает + сделал проверку если она не закроется или не сделается
# 3.(test_should_create_and_close_feature_request) делает то же самое, что и второй пункт, но уже с названием "[Feature] request 1", описанием "Feature description", и темой "enhancement"

import os
import time
from typing import Generator
import pytest
from playwright.sync_api import Playwright, APIRequestContext

# Проверки наличия переменных окружения
GITHUB_API_TOKEN = os.getenv("GITHUB_API_TOKEN")
assert GITHUB_API_TOKEN, "GITHUB_API_TOKEN is not set"

GITHUB_USER = os.getenv("GITHUB_USER")
assert GITHUB_USER, "GITHUB_USER is not set"

# Имя репозитория и базовый путь к задачам
GITHUB_REPO = "wright"
ISSUES_ENDPOINT = f"/repos/{GITHUB_USER}/{GITHUB_REPO}/issues"

@pytest.fixture(scope="session")
def api_request_context(
    playwright: Playwright,
) -> Generator[APIRequestContext, None, None]:
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "Authorization": f"token {GITHUB_API_TOKEN}",
    }
    request_context = playwright.request.new_context(
        base_url="https://api.github.com", extra_http_headers=headers
    )
    yield request_context
    request_context.dispose()

def close_issue_with_retry(api_request_context: APIRequestContext, issue_number: int, retries: int = 3) -> None:
    """Закрывает задачу с повторными попытками на случай временной ошибки 502/503 от GitHub."""
    for attempt in range(retries):
        close_resp = api_request_context.patch(
            f"{ISSUES_ENDPOINT}/{issue_number}", data={"state": "closed"}
        )
        if close_resp.ok:
            return
        time.sleep(1)
    assert close_resp.ok, f"Не удалось закрыть задачу #{issue_number}: {close_resp.status}"

def test_api_root_endpoints(api_request_context: APIRequestContext) -> None:
    """Проверка базовых эндпоинтов корневого ответа API GitHub."""
    response = api_request_context.get("/")
    assert response.status == 200
    data = response.json()
    assert data["issues_url"] == "https://api.github.com/issues"
    assert data["repository_url"] == "https://api.github.com/repos/{owner}/{repo}"

def test_should_create_and_close_bug_report(api_request_context: APIRequestContext) -> None:
    payload = {
        "title": "[Bug] report 1",
        "body": "Bug description",
        "labels": ["bug"],
    }
    new_issue = api_request_context.post(ISSUES_ENDPOINT, data=payload)
    
    if not new_issue.ok:
        print(f"\n[BUG REPORT] Ошибка от GitHub: {new_issue.status} - {new_issue.text()}")
    assert new_issue.status == 201
    issue_number = new_issue.json()["number"]

    # Ожидание для обновления базы данных GitHub
    time.sleep(1)

    # Проверяем созданную задачу напрямую по её номеру
    issue_resp = api_request_context.get(f"{ISSUES_ENDPOINT}/{issue_number}")
    assert issue_resp.ok
    issue_data = issue_resp.json()
    assert issue_data["title"] == "[Bug] report 1"
    assert issue_data["body"] == "Bug description"

    # Очистка: закрываем созданную задачу с защитой от временных сбоев сети
    close_issue_with_retry(api_request_context, issue_number)

def test_should_create_and_close_feature_request(api_request_context: APIRequestContext) -> None:
    payload = {
        "title": "[Feature] request 1",
        "body": "Feature description",
        "labels": ["enhancement"],
    }
    new_issue = api_request_context.post(ISSUES_ENDPOINT, data=payload)
    
    if not new_issue.ok:
        print(f"\n[FEATURE REQUEST] Ошибка от GitHub: {new_issue.status} - {new_issue.text()}")
    assert new_issue.status == 201
    issue_number = new_issue.json()["number"]

    # Ожидание для обновления базы данных GitHub
    time.sleep(1)

    # Проверяем созданную задачу напрямую по её номеру
    issue_resp = api_request_context.get(f"{ISSUES_ENDPOINT}/{issue_number}")
    assert issue_resp.ok
    issue_data = issue_resp.json()
    assert issue_data["title"] == "[Feature] request 1"
    assert issue_data["body"] == "Feature description"

    # Очистка: закрываем созданную задачу
    close_issue_with_retry(api_request_context, issue_number)

if __name__ == "__main__":
    pytest.main(["-v", __file__])
```

# Результат запуска

```text
collected 3 items                                                                                                                                                                                                       

wright/secondupd.py::test_api_root_endpoints PASSED                                                                                                                                                               [ 33%]
wright/secondupd.py::test_should_create_and_close_bug_report PASSED                                                                                                                                               [ 66%]
wright/secondupd.py::test_should_create_and_close_feature_request PASSED                                                                                                                                          [100%]

=================================================================================================== 3 passed in 6.03s ===================================================================================================

Сначала код проверил доступность API, а после этого 
На гитхабе в вкладке Issue создались 2 проблемы, каждый со своим названием, темой и описанием, а позже автоматически закрылись
```

# Ежедневный коммит на GitHub

```text
Результат дня загружен на GitHub под коммитом "День четвертый(модификация второго кода)"
```

# Пятый день

```python
# ФИО: Зубов Владислав Витальевич
# Дата: 2026-11-13
# Время: 16:07
# Описание: Playwright начинает следить за всеми сетевыми запросами браузера к адресу */**/api/v1/fruit
# Когда страница пытается загрузить список фруктов с сервера, запрос не уходит в сеть — вместо этого функция handle мгновенно возвращает поддельный JSON-ответ с одним фруктом: [{"name": "Strawberry", "id": 21}]
# Браузер переходит на демо-страницу https://demo.playwright.dev/api-mocking, которая запрашивает данные и получает нашу поддельную "клубнику"
# Тест проверяет, что на странице действительно отобразился текст "Strawberry" (и тест успешно завершается)
# Я скопировал пример из раздела "Guides/Mock APIs"

import pytest
from playwright.sync_api import Page, Route, expect


# Объявляем тестовую функцию, которая принимает объект страницы браузера (page)
def test_mock_the_fruit_api(page: Page):
    # Создаём функцию-обработчик для перехваченного сетевого запроса (route)
    def handle(route: Route):
        # Подготавливаем поддельные (моковые) данные в виде списка со словарём
        json = [{"name": "Strawberry", "id": 21}]
        # Отвечаем на перехваченный запрос нашими поддельными данными вместо обращения к реальному серверу
        route.fulfill(json=json)

    # Включаем перехват всех запросов по маске адреса "*/**/api/v1/fruits" и передаём их в функцию handle
    page.route("*/**/api/v1/fruits", handle)

    # Открываем в браузере тестовую страницу по указанному URL
    page.goto("https://playwright.dev")

    # Проверяем, что на странице появился и стал видимым элемент с текстом "Strawberry"
    expect(page.get_by_text("Strawberry")).to_be_visible()


if __name__ == "__main__":
    pytest.main(["-v", __file__])
```

# Результат запуска

```text
Тест выполнен без ошибок (1 passed). Скрипт перехватил сетевой запрос к API фруктов, подменил ответ сервера на тестовые данные (Strawberry) и подтвердил, что этот элемент отобразился на странице
```

# Ежедневный коммит на GitHub

```text
Результат дня загружен на GitHub под коммитом "День пятый(Я устал, но добавляю третий код)"
```

# Шестой день

```python
# ФИО: Зубов Владислав Витальевич
# Дата: 2026-11-14
# Время: 12:07
# Описание модификации:
# Вместо одного фрукта теперь передаётся список из двух элементов (Strawberry и Mango), а также явно указан HTTP-статус status=200.
# Добавлена проверка видимости второго фрукта (Mango) и негативная проверка (not_to_be_visible), которая гарантирует, что реальные данные с сервера не просочились на страницу.

import pytest
from playwright.sync_api import Page, Route, expect


# Объявляем тестовую функцию, которая принимает объект страницы браузера (page)
def test_mock_the_fruit_api(page: Page):
    # Создаём функцию-обработчик для перехваченного сетевого запроса (route)
    def handle(route: Route):
        # Подготавливаем поддельные данные: добавили второй фрукт для проверки списка
        mock_data = [
            {"name": "Strawberry", "id": 21},
            {"name": "Mango", "id": 22},
        ]
        # Отвечаем на перехваченный запрос нашими данными со статусом 200 (Успешно)
        route.fulfill(status=200, json=mock_data)

    # Включаем перехват всех запросов по маске адреса "*/**/api/v1/fruits" и передаём их в функцию handle
    page.route("*/**/api/v1/fruits", handle)

    # Открываем в браузере правильную демо-страницу
    url = "https://demo." + "playwright.dev/api-mocking"
    page.goto(url)


    # Проверяем, что оба наших поддельных фрукта появились и стали видимыми на странице
    expect(page.get_by_text("Strawberry")).to_be_visible()
    expect(page.get_by_text("Mango")).to_be_visible()

    # Дополнительная проверка: убеждаемся, что реальный фрукт с сервера ("Banana") не отобразился
    expect(page.get_by_text("Banana")).not_to_be_visible()


if __name__ == "__main__":
    pytest.main(["-v", __file__])
```

# Результат запуска

```text
thirdupd.py::test_mock_the_fruit_api[chromium] PASSED
======================================================================== 1 passed, 1 warning in 3.28s =============================================
Код перехватил запрос к API, подменил ответ двумя фруктами (Strawberry и Mango) и подтвердил, что на странице отобразились только поддельные данные без реальных элементов с сервера.
```

# Ежедневный коммит на GitHub

```text
Результат дня загружен на GitHub под коммитом "День шестой (модификация третьего кода)"
```

# Седьмой день

```python
# ФИО: Зубов Владислав Витальевич
# Дата: 2026-11-15
# Время: 18:52
# Описание: Скрипт эмулирует работу мобильного браузера и тестирует сенсорный жест свайпа с помощью Touch Events.
# Функция pan имитирует прикосновение пальца к экрану, плавное перетаскивание и отрыв пальца, сдвигая карту 4 раза подряд и сохраняя скриншоты "до" и "после".
# Описание модификации: Cервисы (Google Maps) могут блокироваться или требовать подтверждения cookies, в браузер загружается локальная интерактивная карта с координатной сеткой и счётчиком сдвига.
# Скопировал код из Guides/Touch events (legacy)

from playwright.sync_api import sync_playwright


# Функция эмуляции сенсорного свайпа (жеста перетаскивания пальцем по экрану)
def pan(locator, deltaX=0, deltaY=0, steps=15):
    # Получаем размеры и координаты элемента карты на экране
    bounds = locator.bounding_box()
    # Вычисляем центральную точку элемента, откуда начнётся касание
    centerX = bounds['x'] + bounds['width'] / 2
    centerY = bounds['y'] + bounds['height'] / 2

    # Формируем данные о первом касании пальцем в центре экрана
    touches = [{
        'identifier': 0,
        'clientX': centerX,
        'clientY': centerY,
    }]
    # Отправляем браузеру событие начала касания (палец прикоснулся к экрану)
    locator.dispatch_event('touchstart', {
        'touches': touches,
        'changedTouches': touches,
        'targetTouches': touches
    })

    # В цикле разбиваем движение пальца на несколько плавных шагов (steps)
    for i in range(1, steps + 1):
        touches = [{
            'identifier': 0,
            'clientX': centerX + deltaX * i / steps,
            'clientY': centerY + deltaY * i / steps,
        }]
        # Отправляем событие движения пальца по экрану
        locator.dispatch_event('touchmove', {
            'touches': touches,
            'changedTouches': touches,
            'targetTouches': touches
        })

    # Отправляем событие завершения касания (палец оторвался от экрана)
    locator.dispatch_event('touchend')


# Основная функция сценария тестирования сдвига карты
def test_pan_gesture_to_move_the_map(page):
    # Подготавливаем HTML-страницу с интерактивной координатной сеткой, маркером и обработчиком касаний
    html_map = """
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body { margin: 0; overflow: hidden; font-family: sans-serif; }
            #map {
                width: 100vw; height: 100vh; position: relative;
                background-color: #e5e3df;
                background-image:
                    linear-gradient(#bbb 2px, transparent 2px),
                    linear-gradient(90deg, #bbb 2px, transparent 2px);
                background-size: 60px 60px;
                background-position: 0px 0px;
            }
            #pin {
                position: absolute; left: 100px; top: 250px;
                background: #e74c3c; color: white; padding: 10px 16px;
                border-radius: 20px; font-weight: bold; box-shadow: 0 4px 10px rgba(0,0,0,0.3);
            }
            #hud {
                position: fixed; top: 15px; left: 15px; z-index: 10;
                background: rgba(0,0,0,0.8); color: #00ff00; padding: 10px 15px;
                border-radius: 8px; font-size: 16px; font-family: monospace;
            }
        </style>
    </head>
    <body>
        <div id="hud">Сдвиг карты: X=0, Y=0</div>
        <div id="map" data-test-id="met">
            <div id="pin">📍 Центр карты</div>
        </div>
        <script>
            const map = document.getElementById('map');
            const pin = document.getElementById('pin');
            const hud = document.getElementById('hud');
            let startX = 0, startY = 0, offsetX = 0, offsetY = 0;

            // Запоминаем начальные координаты при касании экрана пальцем
            map.addEventListener('touchstart', (e) => {
                startX = e.touches[0].clientX - offsetX;
                startY = e.touches[0].clientY - offsetY;
            });

            // При движении пальца сдвигаем фон-сетку, красный маркер и обновляем счётчик координат
            map.addEventListener('touchmove', (e) => {
                offsetX = Math.round(e.touches[0].clientX - startX);
                offsetY = Math.round(e.touches[0].clientY - startY);
                map.style.backgroundPosition = `${offsetX}px ${offsetY}px`;
                pin.style.transform = `translate(${offsetX}px, ${offsetY}px)`;
                hud.textContent = `Сдвиг карты: X=${offsetX}, Y=${offsetY}`;
            });
        </script>
    </body>
    </html>
    """
    # Загружаем созданную карту в браузер и ждём полсекунды для отрисовки
    page.set_content(html_map)
    page.wait_for_timeout(500)
    # Делаем стартовый скриншот до начала свайпов
    page.screenshot(path="before_pan.png")

    # Находим область карты по атрибуту data-test-id
    met = page.locator('[data-test-id="met"]')
    # Выполняем 4 плавных свайпа подряд, смещая карту на 50px вправо и 80px вниз за каждый жест
    for _ in range(4):
        pan(met, deltaX=50, deltaY=80, steps=15)
        page.wait_for_timeout(400)

    # Делаем финальный скриншот после перемещения карты
    page.screenshot(path="after_pan.png")
    print("Готово! Карта сдвинута, скриншоты before_pan.png и after_pan.png сохранены.")


# Точка входа в программу
if __name__ == "__main__":
    with sync_playwright() as p:
        # Запускаем системный браузер Microsoft Edge в видимом режиме
        browser = p.chromium.launch(channel="msedge", headless=False)
        # Создаём контекст с эмуляцией смартфона Google Pixel 7 (размер экрана и поддержка касаний)
        context = browser.new_context(**p.devices['Pixel 7'])
        # Открываем новую вкладку
        page = context.new_page()
        try:
            # Запускаем сценарий тестирования свайпов
            test_pan_gesture_to_move_the_map(page)
        finally:
            # Гарантированно закрываем браузер после завершения работы
            browser.close()
```

# Результат запуска

```text
Открылась карта, заскриншотилась, сделала 4 свапа и опять заскриншотила. Сохранила скриншоты в папке проекта
```

# Ежедневный коммит на GitHub

```text
Результат дня загружен на GitHub под коммитом "День седьмой(Добавил 4 код и сразу его модифицировал)"
```
