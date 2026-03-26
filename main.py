from fastapi import FastAPI, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from models import engine, SessionLocal, Order, Inventory, init_db
from optimizer import optimize_routes
from pydantic import BaseModel
from fastapi import Form

# Инициализация
init_db()
app = FastAPI(title="TransLogix MVP")
templates = Jinja2Templates(directory="templates")

class OrderCreate(BaseModel):
    customer: str
    dest_x: float
    dest_y: float
    weight: float

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==================== ФРОНТЕНД ЭНДПОИНТЫ ====================

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Главная страница с дашбордом"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/orders-list/")
async def get_orders_list(db: Session = Depends(get_db)):
    """Возвращает HTML-фрагмент таблицы заказов для HTMX"""
    orders = db.query(Order).all()
    rows = ""
    for o in orders:
        status_color = "text-green-600" if o.status == "routed" else "text-yellow-600"
        rows += f"""
        <tr class="border-b hover:bg-gray-50">
            <td class="p-3">#{o.id}</td>
            <td class="p-3 font-medium">{o.customer}</td>
            <td class="p-3">({o.dest_x}, {o.dest_y})</td>
            <td class="p-3">{o.weight} кг</td>
            <td class="p-3 {status_color} font-bold">{o.status}</td>
        </tr>
        """
    return HTMLResponse(content=rows if rows else "<tr><td colspan='5' class='p-4 text-center text-gray-500'>Заказов нет</td></tr>")

@app.post("/api/orders/")
async def create_order_html(
    customer: str = Form(...),
    dest_x: float = Form(...),
    dest_y: float = Form(...),
    weight: float = Form(...),
    db: Session = Depends(get_db)
):
    """Создаёт заказ из form-data и возвращает HTML-уведомление"""
    db_order = Order(
        customer=customer,
        dest_x=dest_x,
        dest_y=dest_y,
        weight=weight,
        status="pending"
    )
    db.add(db_order)
    db.commit()
    return HTMLResponse(
        content=f'<div class="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded">✅ Заказ для {customer} создан!</div>',
        headers={"content-type": "text/html"}
    )

@app.get("/api/optimize/")
async def run_optimization_html(db: Session = Depends(get_db)):
    """Запускает оптимизацию и возвращает HTML-отчёт"""
    orders = db.query(Order).filter(Order.status == "pending").all()
    if not orders:
        return HTMLResponse(content='<div class="text-yellow-600">⚠️ Нет активных заказов для оптимизации.</div>')
    
    optimized = optimize_routes(orders)
    for o in optimized:
        o.status = "routed"
    db.commit()
    
    return HTMLResponse(content=f'<div class="bg-blue-100 border border-blue-400 text-blue-700 px-4 py-3 rounded">✅ Маршрут построен! Обработано заказов: {len(optimized)}</div>')

# ==================== API ДЛЯ ТЕСТИРОВАНИЯ (опционально) ====================
# Эти эндпоинты можно использовать для тестов через Swagger (/docs)

@app.get("/api/health/")
async def health_check():
    """Проверка работоспособности"""
    return {"status": "ok", "service": "TransLogix"}