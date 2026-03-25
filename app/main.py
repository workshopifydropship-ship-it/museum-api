"""
Museum API - Main application file
"""

from fastapi import FastAPI, HTTPException, Query
from typing import Optional, List
import random
from faker import Faker
from datetime import datetime, timedelta
import math

# Создание приложения
app = FastAPI(
    title="Museum Exhibition Management API",
    description="A comprehensive REST API for managing museum exhibitions, artifacts, owners, and movements",
    version="1.0.0"
)

# Инициализация Faker для генерации русских данных
fake = Faker('ru_RU')

# ============== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==============

def generate_owners(count: int = 5):
    """Генерирует тестовых владельцев"""
    owners = []
    for i in range(1, count + 1):
        owner = {
            "id": i,
            "email": fake.email(),
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "middle_name": fake.middle_name(),
            "birth_date": fake.date_of_birth(minimum_age=25, maximum_age=80).strftime('%Y-%m-%d')
        }
        owners.append(owner)
    return owners

def generate_types():
    """Генерирует типы экспонатов"""
    type_names = ['Картина', 'Скульптура', 'Графика', 'Фотография', 'Керамика', 'Текстиль', 'Мебель', 'Икона']
    types = []
    for i, name in enumerate(type_names, 1):
        types.append({
            "id": i,
            "name": name
        })
    return types

def generate_places(count: int = 8):
    """Генерирует места выставок"""
    cities = ['Москва', 'Санкт-Петербург', 'Казань', 'Нижний Новгород', 'Екатеринбург', 'Новосибирск', 'Владивосток']
    places = []
    for i in range(1, count + 1):
        city = random.choice(cities)
        place = {
            "id": i,
            "location": f"{city}, ул. {fake.street_name()}, д. {random.randint(1, 50)}",
            "scale": random.choice([10, 50, 100, 200, 500])
        }
        places.append(place)
    return places

def generate_wings(count: int = 20):
    """Генерирует экспонаты"""
    types = generate_types()
    type_names = [t['name'] for t in types]
    prefixes = ['Редкий', 'Уникальный', 'Древний', 'Современный', 'Античный', 'Ценный', 'Исторический']
    
    wings = []
    for i in range(1, count + 1):
        wing = {
            "id": i,
            "owner_id": random.randint(1, 5),
            "type_id": random.randint(1, len(types)),
            "profit": round(random.uniform(0.3, 3.5), 2),
            "name": f"{random.choice(prefixes)} {random.choice(type_names)} {random.randint(1, 999)}",
            "created_at": fake.date_between(start_date='-10y', end_date='-1y').strftime('%Y-%m-%d')
        }
        wings.append(wing)
    return wings

def generate_moves(count: int = 50):
    """Генерирует перемещения экспонатов"""
    moves = []
    for i in range(1, count + 1):
        move = {
            "id": i,
            "wing_id": random.randint(1, 20),
            "place_id": random.randint(1, 8),
            "price": round(random.uniform(1000, 500000), 2),
            "dt": fake.date_between(start_date='-3y', end_date='today').strftime('%Y-%m-%d')
        }
        moves.append(move)
    return moves

# Генерация тестовых данных
owners_db = generate_owners(5)
types_db = generate_types()
places_db = generate_places(8)
wings_db = generate_wings(20)
moves_db = generate_moves(50)

# ============== КОРНЕВОЙ ЭНДПОИНТ ==============

@app.get("/")
def root():
    """Главная страница API"""
    return {
        "message": "🏛️ Museum Exhibition Management API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "owners": "/api/v1/owners/",
            "wings": "/api/v1/wings/",
            "places": "/api/v1/places/",
            "moves": "/api/v1/moves/",
            "types": "/api/v1/types/",
            "analytics": "/api/v1/analytics/"
        }
    }

# ============== ЭНДПОИНТЫ ДЛЯ ВЛАДЕЛЬЦЕВ (OWNERS) ==============

@app.get("/api/v1/owners/")
def get_owners():
    """Получить всех владельцев"""
    return owners_db

@app.get("/api/v1/owners/{owner_id}")
def get_owner(owner_id: int):
    """Получить владельца по ID"""
    for owner in owners_db:
        if owner["id"] == owner_id:
            return owner
    raise HTTPException(status_code=404, detail="Owner not found")

@app.get("/api/v1/owners/{email}/wings")
def get_owner_wings(email: str):
    """Получить все экспонаты владельца по email"""
    # Находим владельца по email
    owner = None
    for o in owners_db:
        if o["email"] == email:
            owner = o
            break
    
    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")
    
    # Находим все экспонаты владельца
    owner_wings = []
    for wing in wings_db:
        if wing["owner_id"] == owner["id"]:
            owner_wings.append(wing)
    
    return {
        "owner": owner["email"],
        "owner_name": f"{owner['last_name']} {owner['first_name']}",
        "artifacts_count": len(owner_wings),
        "artifacts": owner_wings
    }

# ============== ЭНДПОИНТЫ ДЛЯ ЭКСПОНАТОВ (WINGS) ==============

@app.get("/api/v1/wings/")
def get_wings(
    min_profit: Optional[float] = None,
    max_profit: Optional[float] = None,
    profit_lt: Optional[float] = None,
    sort: Optional[str] = None,
    limit: Optional[int] = None
):
    """
    Получить все экспонаты с фильтрацией
    
    - min_profit: минимальная прибыль
    - max_profit: максимальная прибыль
    - profit_lt: прибыль меньше указанного значения
    - sort: сортировка (age - по возрасту)
    - limit: ограничение количества
    """
    result = wings_db.copy()
    
    # Фильтр по диапазону прибыли
    if min_profit is not None and max_profit is not None:
        result = [w for w in result if min_profit <= w['profit'] <= max_profit]
    
    # Фильтр прибыль меньше
    if profit_lt is not None:
        result = [w for w in result if w['profit'] < profit_lt]
    
    # Сортировка по возрасту (по дате создания)
    if sort == 'age':
        result.sort(key=lambda x: x['created_at'])
    
    # Лимит
    if limit is not None:
        result = result[:limit]
    
    return result

@app.get("/api/v1/wings/{wing_id}")
def get_wing(wing_id: int):
    """Получить экспонат по ID"""
    for wing in wings_db:
        if wing["id"] == wing_id:
            return wing
    raise HTTPException(status_code=404, detail="Wing not found")

@app.put("/api/v1/wings/{wing_id}")
def update_wing(wing_id: int, name: str, profit: float):
    """Обновить информацию об экспонате"""
    for wing in wings_db:
        if wing["id"] == wing_id:
            wing["name"] = name
            wing["profit"] = profit
            return wing
    raise HTTPException(status_code=404, detail="Wing not found")

# ============== ЭНДПОИНТЫ ДЛЯ МЕСТ (PLACES) ==============

@app.get("/api/v1/places/")
def get_places():
    """Получить все места выставок"""
    return places_db

@app.get("/api/v1/places/{place_id}")
def get_place(place_id: int):
    """Получить место по ID"""
    for place in places_db:
        if place["id"] == place_id:
            return place
    raise HTTPException(status_code=404, detail="Place not found")

# ============== ЭНДПОИНТЫ ДЛЯ ПЕРЕМЕЩЕНИЙ (MOVES) ==============

@app.get("/api/v1/moves/")
def get_moves(
    limit: int = Query(100, description="Количество записей"),
    sort_by: str = Query("dt", description="Поле для сортировки"),
    order: str = Query("desc", description="Порядок сортировки")
):
    """Получить все перемещения с сортировкой"""
    result = moves_db.copy()
    
    # Сортировка
    reverse = (order == "desc")
    if sort_by == "dt":
        result.sort(key=lambda x: x["dt"], reverse=reverse)
    elif sort_by == "price":
        result.sort(key=lambda x: x["price"], reverse=reverse)
    
    return result[:limit]

@app.post("/api/v1/moves/")
def create_move(wing_id: int, place_id: int, price: float, dt: str):
    """Создать новое перемещение"""
    new_id = max(m["id"] for m in moves_db) + 1
    move = {
        "id": new_id,
        "wing_id": wing_id,
        "place_id": place_id,
        "price": price,
        "dt": dt
    }
    moves_db.append(move)
    return move

@app.delete("/api/v1/moves/{move_id}")
def delete_move(move_id: int):
    """Удалить перемещение"""
    for i, move in enumerate(moves_db):
        if move["id"] == move_id:
            deleted = moves_db.pop(i)
            return {"message": f"Move {move_id} deleted successfully", "deleted": deleted}
    raise HTTPException(status_code=404, detail="Move not found")

# ============== ЭНДПОИНТЫ ДЛЯ ТИПОВ (TYPES) ==============

@app.get("/api/v1/types/")
def get_types():
    """Получить все типы экспонатов"""
    return types_db

@app.get("/api/v1/types/{type_id}")
def get_type(type_id: int):
    """Получить тип по ID"""
    for t in types_db:
        if t["id"] == type_id:
            return t
    raise HTTPException(status_code=404, detail="Type not found")

# ============== АНАЛИТИЧЕСКИЕ ЭНДПОИНТЫ ==============

@app.get("/api/v1/analytics/owner-most-wings")
def owner_most_wings():
    """Владелец с наибольшим количеством экспонатов"""
    owner_counts = {}
    for wing in wings_db:
        owner_id = wing["owner_id"]
        owner_counts[owner_id] = owner_counts.get(owner_id, 0) + 1
    
    if not owner_counts:
        return {"message": "No data available"}
    
    # Находим владельца с максимумом
    max_owner_id = max(owner_counts, key=owner_counts.get)
    max_count = owner_counts[max_owner_id]
    
    # Находим информацию о владельце
    owner = None
    for o in owners_db:
        if o["id"] == max_owner_id:
            owner = o
            break
    
    return {
        "owner_id": max_owner_id,
        "owner_name": f"{owner['last_name']} {owner['first_name']}" if owner else "Unknown",
        "email": owner["email"] if owner else "Unknown",
        "artifacts_count": max_count
    }

@app.get("/api/v1/analytics/most-expensive-wing")
def most_expensive_wing():
    """Самый дорогой экспонат по стоимости перемещения"""
    if not moves_db:
        return {"message": "No data available"}
    
    # Находим самое дорогое перемещение
    most_expensive = max(moves_db, key=lambda x: x["price"])
    
    # Находим информацию об экспонате
    wing = None
    for w in wings_db:
        if w["id"] == most_expensive["wing_id"]:
            wing = w
            break
    
    # Находим информацию о месте
    place = None
    for p in places_db:
        if p["id"] == most_expensive["place_id"]:
            place = p
            break
    
    return {
        "wing_name": wing["name"] if wing else "Unknown",
        "price": most_expensive["price"],
        "date": most_expensive["dt"],
        "location": place["location"] if place else "Unknown"
    }

@app.get("/api/v1/analytics/most-profitable-wing")
def most_profitable_wing():
    """Самый прибыльный экспонат"""
    if not wings_db:
        return {"message": "No data available"}
    
    most_profitable = max(wings_db, key=lambda x: x["profit"])
    
    # Находим владельца
    owner = None
    for o in owners_db:
        if o["id"] == most_profitable["owner_id"]:
            owner = o
            break
    
    # Находим тип
    type_obj = None
    for t in types_db:
        if t["id"] == most_profitable["type_id"]:
            type_obj = t
            break
    
    return {
        "wing_id": most_profitable["id"],
        "wing_name": most_profitable["name"],
        "profit": most_profitable["profit"],
        "owner": f"{owner['last_name']} {owner['first_name']}" if owner else "Unknown",
        "type": type_obj["name"] if type_obj else "Unknown"
    }

@app.get("/api/v1/analytics/most-profitable-place")
def most_profitable_place():
    """Самое прибыльное место"""
    place_revenue = {}
    for move in moves_db:
        place_id = move["place_id"]
        place_revenue[place_id] = place_revenue.get(place_id, 0) + move["price"]
    
    if not place_revenue:
        return {"message": "No data available"}
    
    # Находим место с максимумом
    max_place_id = max(place_revenue, key=place_revenue.get)
    max_revenue = place_revenue[max_place_id]
    
    # Находим информацию о месте
    place = None
    for p in places_db:
        if p["id"] == max_place_id:
            place = p
            break
    
    # Считаем количество перемещений
    moves_count = sum(1 for m in moves_db if m["place_id"] == max_place_id)
    
    return {
        "place_id": max_place_id,
        "location": place["location"] if place else "Unknown",
        "total_revenue": float(max_revenue),
        "moves_count": moves_count
    }

@app.get("/api/v1/analytics/most-popular-type")
def most_popular_type():
    """Самый популярный тип экспонатов"""
    type_counts = {}
    for wing in wings_db:
        type_id = wing["type_id"]
        type_counts[type_id] = type_counts.get(type_id, 0) + 1
    
    if not type_counts:
        return {"message": "No data available"}
    
    # Находим тип с максимумом
    max_type_id = max(type_counts, key=type_counts.get)
    max_count = type_counts[max_type_id]
    
    # Находим информацию о типе
    type_obj = None
    for t in types_db:
        if t["id"] == max_type_id:
            type_obj = t
            break
    
    return {
        "type_id": max_type_id,
        "type_name": type_obj["name"] if type_obj else "Unknown",
        "artifacts_count": max_count
    }

@app.get("/api/v1/analytics/wing-move-frequency/{wing_id}")
def wing_move_frequency(wing_id: int):
    """Частота перемещений экспоната"""
    # Находим экспонат
    wing = None
    for w in wings_db:
        if w["id"] == wing_id:
            wing = w
            break
    
    if not wing:
        raise HTTPException(status_code=404, detail="Wing not found")
    
    # Находим все перемещения экспоната
    wing_moves = []
    for move in moves_db:
        if move["wing_id"] == wing_id:
            wing_moves.append(move)
    
    # Сортируем по дате
    wing_moves.sort(key=lambda x: x["dt"])
    
    if len(wing_moves) < 2:
        return {
            "wing_name": wing["name"],
            "total_moves": len(wing_moves),
            "message": "Not enough data to calculate frequency"
        }
    
    # Рассчитываем средний интервал между перемещениями
    dates = [datetime.strptime(m["dt"], '%Y-%m-%d') for m in wing_moves]
    intervals = [(dates[i+1] - dates[i]).days for i in range(len(dates)-1)]
    avg_interval = sum(intervals) / len(intervals)
    
    return {
        "wing_id": wing_id,
        "wing_name": wing["name"],
        "total_moves": len(wing_moves),
        "first_move": wing_moves[0]["dt"],
        "last_move": wing_moves[-1]["dt"],
        "average_days_between_moves": round(avg_interval, 1),
        "movement_frequency": f"Каждые {round(avg_interval)} дней в среднем"
    }

@app.get("/api/v1/analytics/move-cost-forecast")
def move_cost_forecast():
    """Прогноз затрат на основе исторических данных"""
    if not moves_db:
        return {"message": "No data available"}
    
    # Группируем перемещения по месяцам
    monthly_costs = {}
    for move in moves_db:
        # Получаем год-месяц из даты
        date_obj = datetime.strptime(move["dt"], '%Y-%m-%d')
        month_key = date_obj.strftime('%Y-%m')
        
        if month_key not in monthly_costs:
            monthly_costs[month_key] = []
        monthly_costs[month_key].append(move["price"])
    
    # Рассчитываем среднюю стоимость по месяцам
    monthly_avg = []
    for month, prices in sorted(monthly_costs.items()):
        monthly_avg.append({
            "month": month,
            "avg_cost": sum(prices) / len(prices),
            "total_cost": sum(prices),
            "moves_count": len(prices)
        })
    
    # Простой прогноз на следующие 3 месяца
    if len(monthly_avg) >= 3:
        # Берем последние 3 месяца для тренда
        recent = monthly_avg[-3:]
        avg_growth = 0
        for i in range(1, len(recent)):
            prev_avg = recent[i-1]["avg_cost"]
            curr_avg = recent[i]["avg_cost"]
            growth = (curr_avg - prev_avg) / prev_avg
            avg_growth += growth
        avg_growth = avg_growth / (len(recent) - 1)
        
        # Прогнозируем
        last_month = datetime.strptime(monthly_avg[-1]["month"], '%Y-%m')
        forecast = []
        for i in range(1, 4):
            next_month = last_month + timedelta(days=32*i)  # Приблизительно месяц
            month_str = next_month.strftime('%Y-%m')
            predicted_cost = monthly_avg[-1]["avg_cost"] * (1 + avg_growth * i)
            forecast.append({
                "month": month_str,
                "predicted_avg_cost": round(predicted_cost, 2)
            })
    else:
        # Если данных мало, используем простое среднее
        avg_cost = sum(m["price"] for m in moves_db) / len(moves_db)
        last_month = datetime.now()
        forecast = []
        for i in range(1, 4):
            next_month = last_month + timedelta(days=32*i)
            forecast.append({
                "month": next_month.strftime('%Y-%m'),
                "predicted_avg_cost": round(avg_cost * (1 + 0.05 * i), 2)  # +5% каждый месяц
            })
    
    return {
        "historical_data": monthly_avg[-6:] if len(monthly_avg) > 6 else monthly_avg,
        "forecast": forecast,
        "based_on": f"Данные за {len(monthly_avg)} месяцев",
        "confidence": round(0.7 + (len(monthly_avg) / 100), 2)  # Простая метрика уверенности
    }

# ============== ТЕСТОВЫЙ ЭНДПОИНТ ==============

@app.get("/api/v1/test")
def test():
    """Тестовый эндпоинт для проверки работы API"""
    return {
        "message": "API is working!",
        "timestamp": datetime.now().isoformat(),
        "status": "ok"
    }