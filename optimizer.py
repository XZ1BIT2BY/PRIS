import math

def calculate_distance(x1, y1, x2, y2):
    return math.sqrt((x2 - x1)**2 + (y2 - y1)**2)

def optimize_routes(orders, warehouse_x=0, warehouse_y=0):
    """
    Простой жадный алгоритм: ближайший следующий заказ.
    В реальном продакшене здесь был бы вызов API к OR-Tools или ML модели.
    """
    if not orders:
        return []
    
    routes = []
    current_x, current_y = warehouse_x, warehouse_y
    pending = orders.copy()
    
    while pending:
        # Находим ближайший заказ
        nearest = min(pending, key=lambda o: calculate_distance(current_x, current_y, o.dest_x, o.dest_y))
        routes.append(nearest)
        current_x, current_y = nearest.dest_x, nearest.dest_y
        pending.remove(nearest)
        
    return routes