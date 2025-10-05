from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import crud, models, schemas
# Asegúrate de que database.py tiene SessionLocal y engine
from database import SessionLocal, engine

# Crear las tablas en la base de datos
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="EyePsicol API")

# Configurar CORS (Mantienes la configuración actual)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica los dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ===== ENDPOINTS DE AUTENTICACIÓN =====

@app.post("/register/", response_model=schemas.User)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Registrar un nuevo usuario (psicólogo o cliente)
    """
    try:
        # La verificación de email duplicado se hace dentro de crud.create_user
        db_user = crud.create_user(db=db, user=user)
        # Usamos model_validate para garantizar que se apliquen los exclude_fields del Schema
        return schemas.User.model_validate(db_user)
    except HTTPException as e:
        raise e
    except Exception as e:
        # Esto captura errores inesperados, como problemas de DB
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail=f"Error al crear usuario: {str(e)}")


@app.post("/login/")
def login_user(user_login: schemas.UserLogin, db: Session = Depends(get_db)):
    """
    Iniciar sesión de usuario
    """
    user = crud.authenticate_user(
        db=db,
        email=user_login.email,
        password=user_login.password,
        user_type=user_login.user_type
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas o tipo de usuario incorrecto"
        )

    # Esto asegura que la contraseña hasheada no se envíe al cliente
    user_response = schemas.User.model_validate(user)

    # Determinar la ruta de redirección según el tipo de usuario
    redirect_url = "/pages/panel_psicologo.html" if user.user_type == "psychologist" else "/pages/panel_cliente.html"

    # Retorna los datos del usuario para que el frontend los guarde en localStorage
    return {
        "user": user_response,
        "redirect": redirect_url,
        "message": f"Bienvenido {user.fullname}"
    }


# ===== ENDPOINTS DE USUARIOS =====

@app.get("/users/", response_model=list[schemas.User])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Obtener lista de usuarios
    """
    users = crud.get_users(db, skip=skip, limit=limit)
    return users


@app.get("/users/{user_id}", response_model=schemas.User)
def read_user(user_id: int, db: Session = Depends(get_db)):
    """
    Obtener información de un usuario específico
    """
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    return db_user


# *** NUEVO ENDPOINT CRUCIAL PARA LA ACTUALIZACIÓN DEL PERFIL ***
@app.put("/users/{user_id}", response_model=schemas.User)
def update_user_route(user_id: int, user: schemas.UserUpdate, db: Session = Depends(get_db)):
    """
    Actualizar la información personal de un usuario.
    """
    db_user = crud.update_user(db, user_id=user_id, user_update=user)

    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

    return db_user


# ===== ENDPOINTS DE ITEMS =====

@app.post("/users/{user_id}/items/", response_model=schemas.Item)
def create_item_for_user(
        user_id: int, item: schemas.ItemCreate, db: Session = Depends(get_db)
):
    """
    Crear un item para un usuario
    """
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    return crud.create_user_item(db=db, item=item, user_id=user_id)


@app.get("/items/", response_model=list[schemas.Item])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Obtener lista de items
    """
    items = crud.get_items(db, skip=skip, limit=limit)
    return items


@app.put("/items/{item_id}", response_model=schemas.Item)
def update_item_route(item_id: int, item: schemas.ItemUpdate, db: Session = Depends(get_db)):
    """
    Actualizar un item
    """
    db_item = crud.update_item(db, item_id=item_id, item=item)
    if db_item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item no encontrado")
    return db_item


@app.delete("/items/{item_id}")
def delete_item_route(item_id: int, db: Session = Depends(get_db)):
    """
    Eliminar un item
    """
    success = crud.delete_item(db, item_id=item_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item no encontrado")
    return {"ok": True}


# ===== ENDPOINT DE SALUD =====

@app.get("/")
def root():
    """
    Endpoint raíz para verificar que la API está funcionando
    """
    return {
        "message": "API de EyePsicol funcionando correctamente",
        "version": "1.0.0",
    }