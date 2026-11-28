Сервис расчета координат и скорости спутников по орбитальным данным Celestrak

## Стек тех.
- FastAPI 
- httpx 
- Pydantic 

## Эндпоинты
- `POST /calculate` — расчет по орбитальным элементам вручную
- `GET /calculate/{norad_id}` — берет свежие данные по NORAD ID (номер спутника) и считает координаты

## Запуск
cd src
python -m uvicorn app.main:app --reload

документация: http://127.0.0.1:8000/docs

## Структура
- `src/app/` — main.py, routes.py, schemas.py
- `src/satpass/` —  orbit_calculate.py, celestrak.py