from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel


# --------- Client ---------
class Client(BaseModel):
    id: Optional[str] = None        # uuid из базы
    name: Optional[str] = None
    phone: Optional[str] = None
    whatsapp: Optional[str] = None
    address: Optional[str] = None
    created_at: Optional[datetime] = None


# --------- Job (заказ / объект) ---------
class Job(BaseModel):
    id: Optional[str] = None
    client_id: Optional[str] = None
    location_name: Optional[str] = None  # "Billiard hall", "Villa in JVC"
    date: Optional[datetime] = None
    service_type: Optional[str] = None   # "AC cleaning"
    estimated_price: Optional[float] = None
    final_price: Optional[float] = None
    payment_status: Optional[str] = None  # "pending" / "paid"
    created_at: Optional[datetime] = None


# --------- Inspection (осмотр / отчёт) ---------
class Inspection(BaseModel):
    id: Optional[str] = None
    job_id: Optional[str] = None
    inspector_name: Optional[str] = None
    raw_notes: Optional[str] = None      # что инспектор написал
    ai_report: Optional[str] = None      # текст, который сгенерит GPT
    created_at: Optional[datetime] = None


# --------- Фото до / после ---------
PhotoType = Literal["before", "after"]


class InspectionPhoto(BaseModel):
    id: Optional[str] = None
    inspection_id: Optional[str] = None
    photo_type: PhotoType = "before"     # "before" или "after"
    storage_path: Optional[str] = None   # путь в Supabase Storage
    created_at: Optional[datetime] = None