# ЛР 4. Сервис заявок ИТ-отдела

Готовая версия для локальной работы. Нужны Node.js 24, Python 3.12 с pip и запущенный MySQL 8.4. Команды ниже рассчитаны на PowerShell. Начинайте в папке it-service-desk, в которой расположены frontend, backend и e2e.

Учебный комплект уже применён. Команду подготовки из раздела 2 методички не повторяйте. В готовой сборке исходников оставлена реализованная версия frontend. Запускать приложение на общедоступном сервере нельзя без доработки аутентификации и прав доступа.

## Установка

```powershell
python -m venv backend/.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
cd frontend
npm ci
cd ..
```

## Подключение базы

Если выполняли ЛР 3, скопируйте свой backend/.env в backend текущего проекта. При наличии базы и настроенной учётной записи повторять bootstrap и загружать seed не нужно.

Только для новой базы выполните команды из корня. При запуске скрипта введите пароль администратора, затем новый пароль приложения длиной от 12 символов.

```powershell
.\backend\.venv\Scripts\python.exe database/bootstrap.py
Copy-Item backend/.env.example backend/.env
```

Сохраните backend/.env в UTF-8. Пример для локального сервера приведён ниже. Замените значение последней строки.

```dotenv
STORAGE=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=service_desk
DB_USER=service_desk_app
DB_PASSWORD='пароль пользователя приложения'
```

## Запуск

В первом терминале из корня выполните
```powershell
cd backend
.\.venv\Scripts\python.exe -m flask --app app run --debug --port 5000
```

Во втором терминале из корня выполните
```powershell
cd frontend
npm start
```

Откройте http://localhost:4200/tickets и http://localhost:4200/api/health. Ожидается HTTP 200 и storage=mysql. Сервер Angular перенаправляет /api/** на http://127.0.0.1:5000. При изменении proxy.conf.json перезапустите npm start. Для отладки через F5 остановите Flask в терминале, выберите в VS Code интерпретатор backend/.venv/Scripts/python.exe и конфигурацию «ЛР2: Flask». Точки останова расположены в ticket-form.ts на строке 62, routes.py на строке 41 и repository.py на строке 97.

## Проверка

В третьем терминале из корня запустите тесты и сборку. В комплект входят 9 исходных тестов и один дополнительный тест сбоя DELETE. Папка e2e требует запущенных серверов и локальной учебной базы с оборудованием 101. Сценарий CRUD создаёт и удаляет собственную заявку.

```powershell
cd frontend
npm test -- --watch=false
npm run build
cd ../e2e
npm ci
npx playwright install chromium
npm test
cd ..
```

### Проверки Flask

Для проверок пригодна только отдельная база с суффиксом _test. Таблицы в ней будут пересозданы. Если база из ЛР 3 уже подготовлена, пропустите следующий фрагмент. Иначе под администратором MySQL выполните его один раз, заменив пароль.

```sql
CREATE DATABASE service_desk_course_test CHARACTER SET utf8mb4;
CREATE USER 'course_test'@'localhost' IDENTIFIED BY 'ReplaceThisTestPassword123!';
GRANT ALL PRIVILEGES ON service_desk_course_test.* TO 'course_test'@'localhost';
```

Из корня в одном PowerShell запустите

```powershell
$env:TEST_DB_NAME='service_desk_course_test'
$env:TEST_DB_HOST='127.0.0.1'
$env:TEST_DB_PORT='3306'
$env:TEST_DB_USER='course_test'
$cred = Get-Credential -UserName course_test -Message 'Пароль тестовой БД'
$env:TEST_DB_PASSWORD=$cred.GetNetworkCredential().Password
.\backend\.venv\Scripts\python.exe tools/require_test_db.py
if ($LASTEXITCODE -ne 0) { throw 'Проверьте тестовую базу' }
cd backend
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest -q -m integration
cd ..
```

Ожидаются 46 passed, включая 14 интеграционных проверок. При skipped проверьте переменные окружения. Протоколы текущей работы находятся в results/lr4. В scene.txt первый DELETE с кодом 503 смоделирован в Chromium, второй выполнен сервером. В pdb.txt записаны остановки на сервере. Конфигурация .github/workflows/frontend.yml проверяет только Angular. Серверные тесты и E2E выполнены локально.

Не публикуйте .env, пароли, .venv, node_modules, .course-backups, папки сборки и локальные отчёты браузера.

### Демонстрация ошибки удаления

При работающих Flask и Angular после установки Playwright откройте терминал в e2e. До реального удаления созданной заявки выполните `node demo-delete.cjs 6`, подставив свой номер. Скрипт открывает карточку в отдельном браузере, перехватывает DELETE и возвращает 503 без изменения базы. Изображение сохраняется в test-results/delete-503.png. Скопируйте его до следующего запуска npm test. Скрипт выполняется отдельно от трёх приёмочных тестов.
