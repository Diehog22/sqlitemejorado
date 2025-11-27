
import streamlit as st
import sqlite3
import pandas as pd

ADMIN_USER = "husarph1"
ADMIN_PASS = "SpaceGh0st"
DB_PATH = 'empresa.db'

# ---- DATABASE ----
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Tabla departamentos
    c.execute('''CREATE TABLE IF NOT EXISTS departamentos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    director TEXT,
                    email TEXT,
                    ubicacion TEXT
                )''')

    # Tabla trabajadores vinculada por id_departamento
    c.execute('''CREATE TABLE IF NOT EXISTS trabajadores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    id_departamento INTEGER NOT NULL,
                    salario REAL NOT NULL,
                    correo TEXT NOT NULL,
                    FOREIGN KEY(id_departamento) REFERENCES departamentos(id)
                )''')

    # Insertar datos solo si está vacío
    c.execute("SELECT COUNT(*) FROM departamentos")
    if c.fetchone()[0] == 0:
        departamentos_data = [
            ("Informatica","Ing. Marcos Ruiz","marcos.ruiz@empresa.com","Piso 3, Ala Norte"),
            ("Recursos Humanos","Lic. Ana Pérez","ana.rh@empresa.com","Piso 1, Ala Este"),
            ("Ventas","Sra. Laura Mendez","laura.ventas@empresa.com","Piso 2, Ala Sur"),
            ("Marketing","Mtro. Felipe García","felipe.marketing@empresa.com","Piso 2, Ala Oeste"),
            ("Finanzas","C.P. Laura Peña","laura.fin@empresa.com","Piso 4, Ala Norte"),
            ("Logística","Sr. Jorge Ramos","jorge.log@empresa.com","Planta Baja, Almacén"),
            ("Soporte Técnico","Ing. Andrés Silva","andres.soporte@empresa.com","Piso 3, Ala Este"),
            ("Seguridad","Lic. Hugo Ríos","hugo.seg@empresa.com","Entrada Principal"),
            ("QA","Ing. Diana Molina","diana.qa@empresa.com","Piso 3, Ala Oeste"),
            ("DevOps","Ing. Carlos Vega","carlos.devops@empresa.com","Piso 5, Sala 2"),
            ("Producción","Sra. Paula Herrera","paula.prod@empresa.com","Planta 1, Sección A")
        ]
        c.executemany("INSERT INTO departamentos (nombre, director, email, ubicacion) VALUES (?,?,?,?)", departamentos_data)

    c.execute("SELECT COUNT(*) FROM trabajadores")
    if c.fetchone()[0] == 0:
        # Obtener IDs reales de departamentos
        c.execute("SELECT id, nombre FROM departamentos")
        deptos = {name: id_ for id_, name in c.fetchall()}

        empleados = [
            ("Osmar Sandoval", deptos["Informatica"], 5000, "osmar@empresa.com"),
            ("Ana Pérez", deptos["Recursos Humanos"], 4800, "ana.rh@empresa.com"),
            ("Luis Gómez", deptos["Ventas"], 5200, "luis.ventas@empresa.com"),
            ("María López", deptos["Marketing"], 5100, "maria.marketing@empresa.com"),
            ("Jorge Ruiz", deptos["Informatica"], 6000, "jorge.dev@empresa.com"),
            ("Camila Torres", deptos["Finanzas"], 4700, "camila.fin@empresa.com"),
            ("Pedro Salinas", deptos["Logística"], 4500, "pedro.log@empresa.com"),
            ("Laura Peña", deptos["Finanzas"], 5600, "laura.fin@empresa.com"),
            ("Andrés Silva", deptos["Soporte Técnico"], 4300, "andres.soporte@empresa.com"),
            ("Sofía Díaz", deptos["Marketing"], 5200, "sofia.mark@empresa.com"),
            ("Mateo Cruz", deptos["Ventas"], 6100, "mateo.ventas@empresa.com"),
            ("Elena Castro", deptos["Recursos Humanos"], 4500, "elena.rh@empresa.com"),
            ("Hugo Ríos", deptos["Seguridad"], 3900, "hugo.seg@empresa.com"),
            ("Diana Molina", deptos["QA"], 5500, "diana.qa@empresa.com"),
            ("Carlos Vega", deptos["DevOps"], 6200, "carlos.devops@empresa.com"),
            ("Paula Herrera", deptos["Producción"], 4700, "paula.prod@empresa.com"),
            ("Rubén Castillo", deptos["Producción"], 4600, "ruben.prod@empresa.com"),
            ("Valeria Neri", deptos["Informatica"], 5800, "valeria.dev@empresa.com"),
            ("Tomás Duarte", deptos["Logística"], 4300, "tomas.log@empresa.com"),
            ("Karina Beltrán", deptos["Finanzas"], 5400, "karina.fin@empresa.com")
        ]

        c.executemany(
            "INSERT INTO trabajadores (nombre, id_departamento, salario, correo) VALUES (?,?,?,?)",
            empleados
        )

    conn.commit()
    conn.close()

def get_df(query):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def add_trabajador(nombre, id_departamento, salario, correo):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO trabajadores (nombre, id_departamento, salario, correo) VALUES (?,?,?,?)",
              (nombre, id_departamento, salario, correo))
    conn.commit()
    conn.close()

def add_departamento(nombre, director, email, ubicacion):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO departamentos (nombre, director, email, ubicacion) VALUES (?,?,?,?)",
              (nombre, director, email, ubicacion))
    conn.commit()
    conn.close()

# ---- APP ----
st.title("Panel de Empresa con Relaciones SQL (v3)")

init_db()

tabla = st.sidebar.selectbox("Selecciona tabla", ["trabajadores", "departamentos"])

if tabla == "trabajadores":
    query = '''
        SELECT t.id AS "ID Empleado",
               t.nombre AS "Nombre",
               t.id_departamento AS "ID Departamento",
               d.nombre AS "Departamento",
               t.salario AS "Sueldo (MXN)",
               t.correo AS "Correo"
        FROM trabajadores t
        JOIN departamentos d ON d.id = t.id_departamento
    '''
else:
    query = '''
        SELECT id AS "ID Departamento",
               nombre AS "Nombre del Departamento",
               director AS "Director",
               email AS "Email",
               ubicacion AS "Ubicación"
        FROM departamentos
    '''

df = get_df(query)
st.dataframe(df)

# ---- ADMIN ----
st.markdown("---")
st.subheader("Acceso Administrador")

user = st.text_input("Usuario")
pw = st.text_input("Contraseña", type="password")

if user == ADMIN_USER and pw == ADMIN_PASS:
    st.success("Acceso concedido")

    st.subheader("Añadir trabajador")
    nombre = st.text_input("Nombre del trabajador")

    deptos_df = get_df("SELECT id, nombre FROM departamentos")
    depto_id = st.selectbox("Seleccionar ID Departamento", deptos_df["id"].tolist())

    salario = st.number_input("Salario", min_value=0.0)
    correo = st.text_input("Correo")

    if st.button("Guardar trabajador"):
        add_trabajador(nombre, depto_id, salario, correo)
        st.success("Trabajador agregado con relación por ID.")

    st.subheader("Añadir departamento")
    d_nombre = st.text_input("Nombre del departamento")
    d_director = st.text_input("Director")
    d_email = st.text_input("Email")
    d_ubicacion = st.text_input("Ubicación")

    if st.button("Guardar departamento"):
        add_departamento(d_nombre, d_director, d_email, d_ubicacion)
        st.success("Departamento agregado.")

else:
    if user or pw:
        st.error("Credenciales incorrectas.")
