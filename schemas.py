from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime, date


# --- Base Schemas ---

class ItemBase(BaseModel):
    title: str
    description: Optional[str] = None


class ItemCreate(ItemBase):
    pass


class ItemUpdate(ItemBase):
    pass


class Item(ItemBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True


# --- Esquemas de Usuario (Base y Crear) ---

class UserBase(BaseModel):
    email: EmailStr
    fullname: str
    phone: str
    user_type: str  # 'psychologist' o 'client'


class UserCreate(UserBase):
    password: str
    # Campos para registro (se manejarán opcionales en el CRUD)
    specialty: Optional[str] = None
    license_number: Optional[str] = None
    experience_years: Optional[int] = None
    birthdate: Optional[date] = None
    consultation_reason: Optional[str] = None
    emergency_contact: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str
    user_type: str


# *** CORRECCIÓN CRÍTICA: NUEVO SCHEMA DE ACTUALIZACIÓN ***
class UserUpdate(BaseModel):
    """
    Schema para actualizar parcialmente el perfil.
    Todos los campos deben ser Optional.
    """
    # Campos principales
    fullname: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None

    # Campos específicos del rol (Opcionales para la actualización)
    specialty: Optional[str] = None
    license_number: Optional[str] = None
    experience_years: Optional[int] = None
    birthdate: Optional[date] = None
    consultation_reason: Optional[str] = None
    emergency_contact: Optional[str] = None


# --- Esquemas de Respuesta (Leer) ---

class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    # Campos opcionales que se devuelven (pueden ser None si no se establecen)
    specialty: Optional[str] = None
    license_number: Optional[str] = None
    experience_years: Optional[int] = None
    birthdate: Optional[date] = None
    consultation_reason: Optional[str] = None
    emergency_contact: Optional[str] = None
    items: list[Item] = []

    # Nota: Si tu modelo ORM tiene 'hashed_password', este esquema de respuesta
    # debe asegurar que se omita antes de enviarse al cliente.

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    user: User
    redirect: str
    message: str