import tkinter as tk
from tkinter import messagebox
import mysql.connector
from tkinter import ttk


def conectar_bd():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Heavendescend",
        database="clinica_veterinaria"
    )


# ------------------ VENTANA 1: LOGIN ------------------ #
def abrir_login():
    login_win = tk.Toplevel(root)
    login_win.title("Login")
    login_win.geometry("320x220")
    login_win.resizable(False, False)

    login_win.columnconfigure(0, weight=1)

    tk.Label(
        login_win,
        text="Bienvenido a la base de datos",
        font=("Arial", 11, "bold")
    ).grid(row=0, column=0, columnspan=2, pady=10)

    tk.Label(login_win, text="Usuario:").grid(row=1, column=0, sticky="e", padx=10)
    entry_user = tk.Entry(login_win)
    entry_user.grid(row=1, column=1, padx=10)

    tk.Label(login_win, text="Contraseña:").grid(row=2, column=0, sticky="e", padx=10)
    entry_pass = tk.Entry(login_win, show="*")
    entry_pass.grid(row=2, column=1, padx=10)

    def validar_login():
        if entry_user.get() and entry_pass.get():
            messagebox.showinfo("Login", "Acceso concedido")
            login_win.destroy()
            ventana_menu_principal()
        else:
            messagebox.showerror("Error", "Ingrese usuario y contraseña")

    tk.Button(
        login_win,
        text="Ingresar",
        width=15,
        command=validar_login
    ).grid(row=3, column=0, columnspan=2, pady=20)


# ------------------ VENTANA 2: MENÚ PRINCIPAL ------------------ #
def ventana_menu_principal():
    menu_win = tk.Toplevel(root)
    menu_win.title("Menú principal")
    menu_win.geometry("350x200")

    tk.Label(menu_win, text="Elija lo que quiere hacer:",
             font=("Arial", 11, "bold")).pack(pady=10)

    def abrir_modificar_bd():
        ventana_admin_crud()  # ← Cambiado al nuevo nombre

    def abrir_reportes():
        ventana_reportes()

    tk.Button(menu_win, text="Modificar / Visualizar BD",
              width=25, command=abrir_modificar_bd).pack(pady=5)

    tk.Button(menu_win, text="Ver reportes",
              width=25, command=abrir_reportes).pack(pady=5)


# --------- VENTANA ADMINISTRATIVA: CRUD CON PROCEDIMIENTOS --------- #
def ventana_admin_crud():
    admin_win = tk.Toplevel(root)
    admin_win.title("Administración de Base de Datos")
    admin_win.geometry("1000x650")

    notebook = ttk.Notebook(admin_win)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)

    entidades = {
        "Dueño": {
            "proc": "crud_dueño",
            "campos_form": [
                ("Nombre", 30),
                ("Email", 30),
                ("Celular", 15),
                ("Dirección", 30),
                ("Estado", 15),
            ],
            "campos_db": ["ID", "Nombre", "Email", "Celular", "Dirección", "Estado", "Fecha Registro"]
        },
        "Mascota": {
            "proc": "crud_mascota",
            "campos_form": [
                ("Nombre", 25),
                ("Especie", 15),
                ("Raza", 20),
                ("Fecha Nac. (YYYY-MM-DD)", 12),
                ("Sexo (M/F)", 5),
                ("Estado", 15),
                ("ID Dueño", 10)
            ],
            "campos_db": ["ID", "Nombre", "Especie", "Raza", "Fecha Nac.", "Sexo", "Estado", "ID Dueño"]
        },
        "Personal": {
            "proc": "crud_personal",
            "campos_form": [
                ("Nombre", 30),
                ("Salario", 12),
                ("Tipo", 20),
                ("ID Local", 10)
            ],
            "campos_db": ["ID", "Nombre", "Salario", "Tipo", "ID Local"]
        },
        "Local": {
            "proc": "crud_local",
            "campos_form": [
                ("Nombre", 30),
                ("Dirección", 35),
                ("Teléfono", 15)
            ],
            "campos_db": ["ID", "Nombre", "Dirección", "Teléfono"]
        },
        "Producto": {
            "proc": "crud_producto",
            "campos_form": [
                ("Nombre", 30),
                ("Tipo", 20),
                ("Stock", 10),
                ("Precio", 12)
            ],
            "campos_db": ["ID", "Nombre", "Tipo", "Stock", "Precio"]
        }
    }

    def get_param_count(proc_name):
        return {
            "crud_dueño": 8,
            "crud_mascota": 9,
            "crud_personal": 6,
            "crud_local": 5,
            "crud_producto": 6,
        }.get(proc_name, 10)

    def crear_pestaña(entidad, config):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=entidad)

        form_frame = tk.LabelFrame(frame, text=f"Formulario: {entidad}", padx=10, pady=10)
        form_frame.pack(fill="x", padx=5, pady=5)

        entries = []
        row, col = 0, 0
        for etiqueta, ancho in config["campos_form"]:
            tk.Label(form_frame, text=etiqueta + ":").grid(row=row, column=col, sticky="w", padx=2, pady=2)
            entry = tk.Entry(form_frame, width=ancho)
            entry.grid(row=row, column=col + 1, padx=2, pady=2)
            entries.append(entry)
            col += 2
            if col >= 6:
                col = 0
                row += 1

        btn_frame = tk.Frame(form_frame)
        btn_frame.grid(row=row + 1, column=0, columnspan=6, pady=10)

        def limpiar():
            for e in entries: e.delete(0, tk.END)

        def cargar_datos():
            for item in tree.get_children(): tree.delete(item)
            try:
                conn = conectar_bd()
                cursor = conn.cursor()
                params = ['R', None] + [None] * 20
                cursor.callproc(config["proc"], params[:get_param_count(config["proc"])])
                for result in cursor.stored_results():
                    for fila in result.fetchall():
                        tree.insert("", "end", values=fila)
                conn.close()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudieron cargar los datos:\n{str(e)}")

        def crud_op(operacion, tree_view=None):
            try:
                conn = conectar_bd()
                cursor = conn.cursor()
                valores = [e.get() if e.get() != "" else None for e in entries]

                if operacion == 'C':
                    params = ['C', None] + valores + [None] * 20
                    cursor.callproc(config["proc"], params[:get_param_count(config["proc"])])
                    conn.commit()
                    messagebox.showinfo("Éxito", f"{entidad} creado")
                    limpiar()
                elif operacion == 'U':
                    item = tree_view.selection()
                    if not item:
                        messagebox.showwarning("Advertencia", "Seleccione un registro")
                        return
                    id_registro = tree_view.item(item[0], "values")[0]
                    params = ['U', id_registro] + valores + [None] * 20
                    cursor.callproc(config["proc"], params[:get_param_count(config["proc"])])
                    conn.commit()
                    messagebox.showinfo("Éxito", f"{entidad} actualizado")
                    limpiar()
                elif operacion == 'D':
                    item = tree_view.selection()
                    if not item:
                        messagebox.showwarning("Advertencia", "Seleccione un registro")
                        return
                    id_registro = tree_view.item(item[0], "values")[0]
                    if messagebox.askyesno("Confirmar", f"¿Eliminar {entidad} ID {id_registro}?"):
                        params = ['D', id_registro] + [None] * 20
                        cursor.callproc(config["proc"], params[:get_param_count(config["proc"])])
                        conn.commit()
                        messagebox.showinfo("Éxito", f"{entidad} eliminado")
                conn.close()
                cargar_datos()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(btn_frame, text="Crear", command=lambda: crud_op('C')).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Actualizar", command=lambda: crud_op('U', tree)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Eliminar", command=lambda: crud_op('D', tree)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Cargar Todos", command=cargar_datos).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Limpiar", command=limpiar).pack(side="left", padx=5)

        # >>>>>>>>>>>>>>>>>>>> BARRA DE BÚSQUEDA  <<<<<<<<<<<<<<<<<<<<
        search_frame = tk.Frame(frame)
        search_frame.pack(fill="x", padx=5, pady=5)

        tk.Label(search_frame, text="Buscar (ID o nombre):").pack(side="left")
        entry_busqueda = tk.Entry(search_frame, width=30)
        entry_busqueda.pack(side="left", padx=5)

        def buscar_datos():
            termino = entry_busqueda.get().strip()
            for item in tree.get_children():
                tree.delete(item)
            try:
                conn = conectar_bd()
                cursor = conn.cursor()

                if not termino:
                    cargar_datos()
                    return

                # Si es un número → buscar por ID usando el PROCEDIMIENTO
                if termino.isdigit():
                    id_buscar = int(termino)
                    params = ['R', id_buscar] + [None] * 20
                    cursor.callproc(config["proc"], params[:get_param_count(config["proc"])])
                    for result in cursor.stored_results():
                        for fila in result.fetchall():
                            tree.insert("", "end", values=fila)
                else:
                    # Si es texto → buscar por nombre (SQL directo)
                    if entidad == "Dueño":
                        query = "SELECT id_dueño, nombre_dueño, email, celular, direccion, estado_dueño, fecha_registro FROM Dueño WHERE nombre_dueño LIKE %s"
                    elif entidad == "Mascota":
                        query = "SELECT id_mascota, nombre_mascota, especie, raza, fecha_nacimiento, sexo, estado, id_dueño FROM Mascota WHERE nombre_mascota LIKE %s"
                    elif entidad == "Personal":
                        query = "SELECT id_personal, nombre_personal, salario, tipo_personal, id_local FROM Personal WHERE nombre_personal LIKE %s"
                    elif entidad == "Local":
                        query = "SELECT id_local, nombre_local, direccion, telefono FROM Local WHERE nombre_local LIKE %s"
                    elif entidad == "Producto":
                        query = "SELECT id_producto, nombre_producto, tipo, stock, precio FROM Producto WHERE nombre_producto LIKE %s"
                    else:
                        cargar_datos()
                        return
                    cursor.execute(query, (f"%{termino}%",))
                    for fila in cursor.fetchall():
                        tree.insert("", "end", values=fila)
                conn.close()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(search_frame, text="Buscar", command=buscar_datos).pack(side="left", padx=5)
        # >>>>>>>>>>>>>>>>>>>> FIN BARRA DE BÚSQUEDA  <<<<<<<<<<<<<<<<<<<<

        tree_frame = tk.Frame(frame)
        tree_frame.pack(fill="both", expand=True, padx=5, pady=5)
        tree = ttk.Treeview(tree_frame, columns=config["campos_db"], show="headings")
        for col in config["campos_db"]:
            tree.heading(col, text=col)
            tree.column(col, width=90, anchor="center")
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")

        def on_double_click(event):
            item = tree.selection()
            if item:
                vals = tree.item(item[0], "values")
                limpiar()
                for i in range(min(len(entries), len(vals) - 1)):
                    if vals[i + 1] is not None:
                        entries[i].insert(0, str(vals[i + 1]))

        tree.bind("<Double-1>", on_double_click)

        cargar_datos()
        return tree

    for entidad, config in entidades.items():
        crear_pestaña(entidad, config)

    tk.Button(
        admin_win,
        text="Cerrar",
        command=admin_win.destroy,
        bg="#d9534f",
        fg="white",
        width=15
    ).pack(pady=10)


# ------------------ VENTANA 3: REPORTES ------------------ #
def ventana_reportes():
    rep_win = tk.Toplevel(root)
    rep_win.title("Ver reportes")
    rep_win.geometry("350x250")

    tk.Label(rep_win, text="Elija el tipo de reporte que quiera ver:",
             font=("Arial", 11, "bold")).pack(pady=10)

    opciones = [
        "Reporte de Deudas de Clientes",
        "Reporte de Inventario",
        "Reporte de Clientes Atendidos",
        "Reporte Financiero Mensual"
    ]

    seleccion = tk.StringVar(value=opciones[0])

    for op in opciones:
        tk.Radiobutton(rep_win, text=op, variable=seleccion, value=op).pack(anchor="w", padx=20)

    def ver_reporte():
        conn = conectar_bd()
        cursor = conn.cursor()

        opcion = seleccion.get()

        if opcion == "Reporte de Deudas de Clientes":
            cursor.execute("""
                SELECT 
                    d.nombre_dueño AS NOMBRE_DEL_DUEÑO,
                    m.nombre_mascota AS MASCOTA,
                    f.numero_factura AS FACTURA_PENDIENTE,
                    f.fecha_emision AS FECHA_EMISION,
                    f.monto_total AS MONTO_ADEUDADO
                FROM Factura f
                JOIN Cita c ON f.id_cita = c.id_cita
                JOIN Mascota m ON c.id_mascota = m.id_mascota
                JOIN Dueño d ON m.id_dueño = d.id_dueño
                WHERE f.estado = 'pendiente'
                ORDER BY f.fecha_emision DESC
            """)

        elif opcion == "Reporte de Inventario":
            cursor.execute("""
                SELECT 
                    tipo_producto AS TIPO,
                    id_producto AS ID,
                    stock AS CANTIDAD_EN_STOCK,
                    COALESCE(fecha_caducidad, 'N/A') AS FECHA_DE_CADUCIDAD
                FROM Producto
                WHERE tipo_producto IN ('medicina', 'vacuna', 'alimento', 'juguete')
                ORDER BY tipo_producto, id_producto
            """)

        elif opcion == "Reporte de Clientes Atendidos":
            cursor.execute("""
                SELECT 
                    d.nombre_dueño AS NOMBRE_DEL_DUEÑO,
                    m.nombre_mascota AS MASCOTA,
                    c.fecha_cita AS FECHA_ATENCION,
                    p.nombre_personal AS VETERINARIO,
                    c.diagnostico AS DIAGNOSTICO
                FROM Cita c
                JOIN Mascota m ON c.id_mascota = m.id_mascota
                JOIN Dueño d ON m.id_dueño = d.id_dueño
                JOIN Personal p ON c.id_personal = p.id_personal
                ORDER BY c.fecha_cita DESC
            """)

        elif opcion == "Reporte Financiero Mensual":
            cursor.execute("""
                SELECT 
                    DATE_FORMAT(f.fecha_emision, '%Y-%m') AS MES,
                    COUNT(*) AS TOTAL_FACTURAS,
                    SUM(f.monto_total) AS MONTO_TOTAL,
                    AVG(f.monto_total) AS PROMEDIO_FACTURA
                FROM Factura f
                WHERE f.estado = 'pagada'
                GROUP BY DATE_FORMAT(f.fecha_emision, '%Y-%m')
                ORDER BY MES DESC
            """)

        else:
            messagebox.showerror("Error", "Reporte no reconocido")
            conn.close()
            return

        resultados = cursor.fetchall()
        columnas = [desc[0] for desc in cursor.description]
        conn.close()
        mostrar_resultados(opcion, columnas, resultados)

    tk.Button(rep_win, text="Ver reporte", command=ver_reporte).pack(pady=10)
    tk.Button(
        rep_win,
        text="Cerrar",
        command=rep_win.destroy,
        bg="#d9534f",
        fg="white",
        width=15
    ).pack(pady=10)


def mostrar_resultados(titulo, columnas, datos):
    win = tk.Toplevel(root)
    win.title(titulo)
    win.geometry("900x400")

    tree = ttk.Treeview(win, columns=columnas, show="headings")
    for col in columnas:
        tree.heading(col, text=col)
        tree.column(col, width=150, anchor="center")
    for fila in datos:
        tree.insert("", "end", values=fila)
    tree.pack(fill="both", expand=True)

    scrollbar = ttk.Scrollbar(win, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")


# ------------------ VENTANA PRINCIPAL INVISIBLE ------------------ #
root = tk.Tk()
root.withdraw()

abrir_login()
root.mainloop()