from pydantic import BaseModel
from typing import Optional

class ClientCreate(BaseModel):
    name: str
    phone: str

class PlanResponse(BaseModel):
    id: int
    name: str
    sessions: int | None
    days: int
    price: int

class MembershipCreate(BaseModel):
    plan_id: int

class VisitResponse(BaseModel):
    remaining_sessions: int | None

class MembershipResponse(BaseModel):
    id: int
    plan_id: int
    purchase_date: str
    is_active: bool

class ClientResponse(BaseModel):
    id: int
    name: str
    phone: str
    active_membership: MembershipResponse | None

class VisitHistoryItem(BaseModel):
    id: int
    membership_id: int
    visit_date: str
