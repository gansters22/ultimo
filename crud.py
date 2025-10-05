from sqlalchemy.orm import Session
import models, schemas
from fastapi import HTTPException, status
from passlib.context import CryptContext
from typing import Optional

# Configuración de Seguridad
# ----------------------------------------------------------------------
# Usamos Argon2 (el estándar recomendado)
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verificar si la contraseña coincide con el hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Crear hash de la contraseña con Argon2"""
    return pwd_context.hash(password)


# --- Funciones de Usuario (User CRUD) ---
# ----------------------------------------------------------------------

def get_user(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> list[models.User]:
    return db.query(models.User).offset(skip).limit(limit).all()


def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    """Crear un nuevo usuario con hashing de contraseña."""
    # 1. Verificar si el usuario ya existe
    if get_user_by_email(db, email=user.email):
        # Asegúrate de que esta HTTPException coincida con la que usas en main.py
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El email ya está registrado"
        )

    # 2. Hashear la contraseña
    hashed_password = get_password_hash(user.password)

    # 3. Preparar los datos del modelo
    user_data = user.model_dump(exclude={"password"}, exclude_none=True)
    user_data["hashed_password"] = hashed_password

    # 4. Crear, agregar y confirmar
    db_user = models.User(**user_data)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, email: str, password: str, user_type: str) -> Optional[models.User]:
    """Autenticar usuario."""
    user = get_user_by_email(db, email=email)

    if not user or user.user_type != user_type:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user


# *** NUEVA FUNCIÓN CRUCIAL PARA LA ACTUALIZACIÓN DEL PERFIL ***
def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate) -> Optional[models.User]:
    """Actualiza los datos de un usuario (excepto la contraseña)."""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()

    if db_user is None:
        return None

    # Usar exclude_unset=True para solo actualizar los campos que fueron enviados
    update_data = user_update.model_dump(exclude_unset=True, exclude_none=True)

    for key, value in update_data.items():
        setattr(db_user, key, value)

    db.commit()
    db.refresh(db_user)
    return db_user


# --- Funciones de Ítems (Item CRUD) ---
# (Se mantienen sin cambios, solo asegurando .model_dump() o .model_dump(exclude_unset=True))

def get_items(db: Session, skip: int = 0, limit: int = 100) -> list[models.Item]:
    return db.query(models.Item).offset(skip).limit(limit).all()


def create_user_item(db: Session, item: schemas.ItemCreate, user_id: int) -> models.Item:
    """Crea un ítem asignado a un usuario específico"""
    db_item = models.Item(**item.model_dump(), owner_id=user_id)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def update_item(db: Session, item_id: int, item: schemas.ItemUpdate) -> Optional[models.Item]:
    """Actualiza un ítem existente"""
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()

    if db_item is None:
        return None

        # Usar exclude_unset=True para solo actualizar los campos que fueron enviados
    update_data = item.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)

    db.commit()
    db.refresh(db_item)
    return db_item


def delete_item(db: Session, item_id: int) -> bool:
    """Elimina un ítem por ID"""
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()

    if db_item is None:
        return False

    db.delete(db_item)
    db.commit()
    return True