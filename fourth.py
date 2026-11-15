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
