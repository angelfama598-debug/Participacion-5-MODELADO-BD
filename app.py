from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
# Configuración de la base de datos local
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///biblioteca.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- 1. DEFINICIÓN DE MODELOS (REQUERIMIENTO 1 y 2) ---

# Tabla intermedia para la relación N-M entre Libro y Genero
libro_genero = db.Table('libro_genero',
    db.Column('libro_id', db.Integer, db.ForeignKey('libros.id'), primary_key=True),
    db.Column('genero_id', db.Integer, db.ForeignKey('generos.id'), primary_key=True)
)

class Autor(db.Model):
    __tablename__ = 'autores'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    nacionalidad = db.Column(db.String(100))
    libros = db.relationship('Libro', backref='autor', cascade="all, delete-orphan", lazy=True)

class Libro(db.Model):
    __tablename__ = 'libros'
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    anio = db.Column(db.Integer)
    autor_id = db.Column(db.Integer, db.ForeignKey('autores.id'), nullable=False)
    generos = db.relationship('Genero', secondary=libro_genero, backref=db.backref('libros', lazy='dynamic'))

class Genero(db.Model):
    __tablename__ = 'generos'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)

# --- 2. IMPLEMENTACIÓN DE FUNCIONES ---

def init_db():
    """Crea la base de datos y las tablas"""
    with app.app_context():
        db.create_all()
        print("✅ Base de datos 'biblioteca.db' creada correctamente.")

def insertar_datos():
    """Inserta 3 autores, 5 libros y 4 géneros con sus asociaciones"""
    with app.app_context():
        # Crear Autores
        a1 = Autor(nombre="Gabriel García Márquez", nacionalidad="Colombiana")
        a2 = Autor(nombre="Miguel de Cervantes", nacionalidad="Española")
        a3 = Autor(nombre="Isaac Asimov", nacionalidad="Ruso-Estadounidense")

        # Crear Géneros
        g1 = Genero(nombre="Ficción")
        g2 = Genero(nombre="Historia")
        g3 = Genero(nombre="Tecnología")
        g4 = Genero(nombre="Ciencia")

        # Crear Libros y asignar Autor (Relación 1-N)
        l1 = Libro(titulo="Cien años de soledad", anio=1967, autor=a1)
        l2 = Libro(titulo="El amor en los tiempos del cólera", anio=1985, autor=a1)
        l3 = Libro(titulo="Don Quijote de la Mancha", anio=1605, autor=a2)
        l4 = Libro(titulo="Fundación", anio=1951, autor=a3)
        l5 = Libro(titulo="Yo, Robot", anio=1950, autor=a3)

        # Asociar Libros con Géneros (Relación N-M)
        l1.generos.append(g1)
        l4.generos.extend([g3, g4])
        l5.generos.append(g3)

        db.session.add_all([a1, a2, a3, g1, g2, g3, g4, l1, l2, l3, l4, l5])
        db.session.commit()
        print("✅ Datos iniciales insertados con éxito.")

def consultar_datos():
    """Lista autores con sus libros y géneros con sus libros"""
    with app.app_context():
        print("\n--- LISTADO DE AUTORES Y SUS LIBROS ---")
        autores = Autor.query.all()
        for a in autores:
            titulos = [l.titulo for l in a.libros]
            print(f"ID: {a.id} | Autor: {a.nombre} | Libros: {', '.join(titulos)}")

        print("\n--- LISTADO DE GÉNEROS Y SUS LIBROS ---")
        generos = Genero.query.all()
        for g in generos:
            titulos_asoc = [l.titulo for l in g.libros]
            print(f"Género: {g.nombre} | Libros Asociados: {', '.join(titulos_asoc) if titulos_asoc else 'Ninguno'}")

def actualizar_datos():
    """Actualiza el título de un libro"""
    with app.app_context():
        # Buscamos el libro por su título actual
        libro = Libro.query.filter_by(titulo="Yo, Robot").first()
        if libro:
            antiguo = libro.titulo
            libro.titulo = "Yo, Robot (Edición Coleccionista)"
            db.session.commit()
            print(f"\n🔄 Título actualizado: '{antiguo}' -> '{libro.titulo}'")

def eliminar_datos():
    """Elimina un autor y sus libros en cascada"""
    with app.app_context():
        # eliminamos a Cervantes (ID 2)
        autor_a_borrar = db.session.get(Autor, 2)
        if autor_a_borrar:
            nombre = autor_a_borrar.nombre
            db.session.delete(autor_a_borrar)
            db.session.commit()
            print(f"\n El autor '{nombre}' y todos sus libros fueron eliminados (BORRADO EN CASCADA).")

# --- 3. EJECUCIÓN ---

if __name__ == "__main__":
    init_db()
    insertar_datos()
    
    print("\n>>> ESTADO INICIAL <<<")
    consultar_datos()
    
    actualizar_datos()
    eliminar_datos()
    
    print("\n>>> ESTADO FINAL (Después de actualizar y borrar) <<<")
    consultar_datos()