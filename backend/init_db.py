from database import engine, Base
import db_models  # noqa: F401 — necesario para que Base conozca los modelos

Base.metadata.create_all(bind=engine)
print("Tablas creadas correctamente")