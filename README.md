# Орбита — полностью локальный RAG

Учебный ассистент по правилам **вымышленного** коворкинга. Python, Qdrant Local,
Ollama (EmbeddingGemma + Qwen), Streamlit и CLI. Все запросы после загрузки
зависимостей и моделей выполняются на компьютере, без API-ключей.

## Быстрый запуск (PowerShell)

Нужны Python 3.11–3.14, [uv](https://docs.astral.sh/uv/getting-started/installation/)
и [Ollama](https://ollama.com/download). Запустите приложение Ollama.

```powershell
uv sync --locked
ollama pull embeddinggemma:300m
ollama pull qwen3.5:4b
uv run orbit doctor
uv run orbit ingest
uv run streamlit run app.py
```

Откройте <http://127.0.0.1:8501>. При первом запуске загрузка моделей может занять
время. Если нужная модель уже установлена, повторная загрузка не требуется.

CLI доступен независимо от Streamlit:

```powershell
uv run orbit ask "Сколько стоит Спутник и можно ли его заморозить?"
uv run orbit search "Можно ли отменить переговорную за три часа?"
uv run orbit ask "Сколько стоит Спутник в коворкинге Орбита?" --no-rag
uv run orbit stats
uv run orbit evaluate --output reports/retrieval.json
uv run orbit evaluate --with-answers --output reports/end_to_end.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output reports/guest_regressions.json
uv run pytest
uv run ruff check .
```

## Что показать на курсе

- [Описание проекта и соответствие 9 пунктам](PROJECT.md).
- [Паспорт датасета](data/DATASET_CARD.md), [исходные документы](data/sources).
- [Сценарий ролика на 2–3 минуты](docs/DEMO.md).
- [Подготовка сдачи](docs/SUBMISSION.md).

Видео ещё предстоит записать владельцу проекта и добавить ссылку в `PROJECT.md`.
Код опубликован в [публичном Git-репозитории](https://github.com/NexXxtee/rag-epam).
Персональный файл сдачи нужно заполнить после публикации видео.

## Настройки

Переменные окружения читаются при запуске; `.env` автоматически не загружается.

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `ORBIT_OLLAMA_URL` | `http://127.0.0.1:11434` | Адрес локального Ollama |
| `ORBIT_EMBED_MODEL` | `embeddinggemma:300m` | Модель векторизации |
| `ORBIT_CHAT_MODEL` | `qwen3.5:4b` | Генерация ответов |
| `ORBIT_TOP_K` | `4` | Число кандидатов (1–8) |
| `ORBIT_MIN_SCORE` | `0.40` | Минимальное cosine similarity |
| `ORBIT_TIMEOUT` | `180` | Тайм-аут каждого HTTP-запроса, секунды |
| `ORBIT_DATA_DIR` | `data/sources` в проекте | Исходные `.md` |
| `ORBIT_DB_PATH` | `.local/qdrant` в проекте | Персистентная база |

Пример смены генератора на другую уже установленную модель:

```powershell
$env:ORBIT_CHAT_MODEL = "qwen2.5:7b-instruct"
uv run orbit ask "Какая скидка у студентов?"
```

Смена генератора не требует индексации. Смена embeddings или документов требует
`uv run orbit ingest`. Команда идемпотентна: неизменённый индекс переиспользуется.
`--rebuild` создаёт новое поколение индекса. Предыдущие поколения остаются на диске;
активный индекс переключается только после успешного сохранения всех векторов.

## Если что-то не запускается

- **Нет связи с Ollama:** откройте Ollama или выполните `ollama serve` в отдельном
  терминале. `ollama list` должен показать обе модели.
- **Модель отсутствует:** выполните указанную в ошибке команду `ollama pull`.
- **Индекс отсутствует / устарел:** `uv run orbit ingest`.
- **БД занята:** дождитесь завершения текущей индексации или запроса. Qdrant Local
  допускает один процесс на каталог БД. Открытый, но не обрабатывающий запрос UI
  не удерживает БД. Для нескольких процессов нужен Qdrant Server.
- **Медленная генерация:** дайте модели прогреться, увеличьте `ORBIT_TIMEOUT` или
  выберите меньшую совместимую модель. GPU полезен, но не обязателен.
- **Пустой результат:** проверьте исходники и оценки через `orbit search`.
  Порог — эвристика, а не вероятность правильного ответа.

База, модели, виртуальное окружение и журналы не включаются в Git. `uv.lock`
фиксирует Python-зависимости. Дигест embedding-модели сохраняется в индексе;
обновление весов требует повторной индексации. Теги Ollama изменяемы, поэтому
результаты на другом компьютере могут отличаться.
