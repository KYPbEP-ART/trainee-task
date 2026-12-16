from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from models import engine, Plan, Client, Membership, Visit, is_membership_active, get_active_membership
from schemas import ClientCreate, PlanResponse, MembershipCreate, VisitResponse, ClientResponse, MembershipResponse, VisitHistoryItem


app = FastAPI()

def get_db():
    db = Session(bind=engine)
    try:
        yield db
    finally:
        db.close()

@app.get("/plans", response_model=List[PlanResponse])
def get_plans(db: Session = Depends(get_db)):
    """список всех тарифов"""

    plans = db.query(Plan).all()
    return plans 

@app.post("/clients", response_model=ClientResponse, status_code=201)
def create_client(client_data: ClientCreate, db: Session = Depends(get_db)):
    """Создает нового клиента"""

    existing_client = db.query(Client).filter_by(phone=client_data.phone).first()
    if existing_client is not None:
        raise HTTPException(status_code=409)
    
    new_client = Client(name=client_data.name, phone=client_data.phone)
    db.add(new_client)
    db.commit()
    db.refresh(new_client)
    
    return {
        "id": new_client.id,
        "name": new_client.name,
        "phone": new_client.phone,
        "active_membership": None
    }

@app.get("/clients/{client_id}", response_model=ClientResponse)
def get_client(client_id: int, db: Session = Depends(get_db)):
    """клиента и его активный абонемент"""

    client = db.query(Client).filter(Client.id == client_id).first()
    if client is None:
        raise HTTPException(status_code=404)
    
    active_membership = get_active_membership(client_id, db)
    
    membership_data = None
    if active_membership:
        membership_data = {
            "id": active_membership.id,
            "plan_id": active_membership.plan_id,
            "purchase_date": active_membership.purchase_date.isoformat(),
            "is_active": active_membership.is_active
        }
    
    return {
        "id": client.id,
        "name": client.name,
        "phone": client.phone,
        "active_membership": membership_data
    }

@app.post("/clients/{client_id}/memberships", response_model=MembershipResponse, status_code=201)
def sell_membership(client_id: int, membership_data: MembershipCreate, db: Session = Depends(get_db)):
    """Продает абонемент клиенту"""

    client = db.query(Client).filter(Client.id == client_id).first()
    if client is None:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    
    plan = db.query(Plan).filter(Plan.id == membership_data.plan_id).first()
    if plan is None:
        raise HTTPException(status_code=404, detail="Тариф не найден")
    
    active_membership = get_active_membership(client_id, db)
    if active_membership is not None:
        raise HTTPException(status_code=409, detail="У клиента уже есть активный абонемент")
    
    new_membership = Membership(
        client_id=client_id,
        plan_id=membership_data.plan_id,
        is_active=True
    )
    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)
    
    return {
        "id": new_membership.id,
        "plan_id": new_membership.plan_id,
        "purchase_date": new_membership.purchase_date.isoformat(),
        "is_active": new_membership.is_active
    }

@app.post("/clients/{client_id}/visits", response_model=VisitResponse, status_code=201)
def mark_visit(client_id: int, db: Session = Depends(get_db)):
    """Отмечает посещение клиента"""

    active_membership = get_active_membership(client_id, db)
    if active_membership is None:
        raise HTTPException(status_code=400, detail="Нет активного абонемента")
    
    new_visit = Visit(client_id=client_id, membership_id=active_membership.id)
    db.add(new_visit)
    db.commit()
    
    plan = active_membership.plan
    if plan.sessions is None:
        remaining = None
    else:
        visits_count = db.query(Visit).filter(Visit.membership_id == active_membership.id).count()
        remaining = plan.sessions - visits_count
    
    return {"remaining_sessions": remaining}

@app.get("/clients/{client_id}/visits", response_model=List[VisitHistoryItem])
def get_visit_history(client_id: int, db: Session = Depends(get_db)):
    """Возвращает историю посещений"""

    client = db.query(Client).filter(Client.id == client_id).first()
    if client is None:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    
    visits = db.query(Visit).filter(Visit.client_id == client_id).order_by(Visit.visit_date.desc()).all()
    
    return [
        {
            "id": visit.id,
            "membership_id": visit.membership_id,
            "visit_date": visit.visit_date.isoformat()
        }
        for visit in visits
    ]

@app.get("/clients", response_model=List[ClientResponse])
def search_client_by_phone(phone: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """Поиск клиента по телефону"""

    if phone is None:
        clients = db.query(Client).all()
    else:
        clients = db.query(Client).filter(Client.phone == phone).all()
    
    result = []
    for client in clients:
        active_membership = get_active_membership(client.id, db)
        membership_data = None
        if active_membership:
            membership_data = {
                "id": active_membership.id,
                "plan_id": active_membership.plan_id,
                "purchase_date": active_membership.purchase_date.isoformat(),
                "is_active": active_membership.is_active
            }
        
        result.append({
            "id": client.id,
            "name": client.name,
            "phone": client.phone,
            "active_membership": membership_data
        })
    
    return result