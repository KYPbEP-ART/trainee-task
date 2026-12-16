from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime, timedelta

engine = create_engine('sqlite:///fitness.db') # создаст fitness.db и будем с ней работать

Base = declarative_base() # CRIATE TABLE

class Client(Base):
    __tablename__ = 'clients'

    id    = Column(Integer, primary_key=True)
    name  = Column(String,  nullable=False)
    phone = Column(String,  nullable=False, unique=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    memberships = relationship("Membership", back_populates="client")
    visits = relationship("Visit", back_populates="client")

class Plan(Base):
    __tablename__ = 'plans'

    id       = Column(Integer,  primary_key=True)
    name     = Column(String,   nullable=False)
    sessions = Column(Integer,  nullable=True)
    days     = Column(Integer,  nullable=False)
    price    = Column(Integer,  nullable=False)

class Membership(Base):
    __tablename__ = 'memberships'

    id        = Column(Integer, primary_key=True)
    client_id = Column(Integer, ForeignKey('clients.id'), nullable=False)
    plan_id   = Column(Integer, ForeignKey('plans.id'),   nullable=False)

    purchase_date = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True, nullable=False)

    plan   = relationship("Plan") 
    client = relationship("Client", back_populates="memberships")
    visits = relationship("Visit",  back_populates="membership")

class Visit(Base):
    __tablename__ =  'visits'

    id            = Column(Integer, primary_key=True)
    client_id     = Column(Integer, ForeignKey('clients.id'),    nullable=False)
    membership_id = Column(Integer, ForeignKey('memberships.id'), nullable=False)

    visit_date = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client",         back_populates="visits")
    membership = relationship("Membership", back_populates="visits")

def init_db():
    """Создаем таблицы и заполняем"""

    Base.metadata.create_all(engine)

    Session = sessionmaker(engine)
    session = Session()

    try:
        # проверка есть ли информация в базе
        if session.query(Plan).count() == 0:
            plans_to_add = [
                Plan(id=1, name="Разовое",   sessions=1,    days=7,  price=1000),
                Plan(id=2, name="8 занятий", sessions=8,    days=30, price=6000),
                Plan(id=3, name="Безлимит",  sessions=None, days=30, price=9000),
            ]
            session.add_all(plans_to_add)
            session.commit()
            print("Тарифы заполнены")
        else:
            print("Тарифы уже есть")

    finally:
        session.close()

def is_membership_active(membership: Membership, session) -> bool:
    """Проверяет, активен ли абонемент"""
    if not membership.is_active:
        return False
    
    plan = membership.plan
    expiry_date = membership.purchase_date + timedelta(days=plan.days)
    if datetime.utcnow() > expiry_date:
        return False
    
    if plan.sessions is None:
        return True
    
    visits_count = session.query(Visit).filter(
        Visit.membership_id == membership.id
    ).count()
    
    return visits_count < plan.sessions


def get_active_membership(client_id: int, session) -> Membership | None:
    """Возвращает активный абонемент клиента или None"""
    memberships = session.query(Membership).filter(
        Membership.client_id == client_id,
        Membership.is_active == True
    ).all()
    
    for membership in memberships:
        if is_membership_active(membership, session):
            return membership
    
    return None

init_db()