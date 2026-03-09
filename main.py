import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


class AnalizadorSemanticoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analizador Semántico")
        self.root.geometry("980x650")
        self.root.minsize(900, 600)

        self.tabla_simbolos = {}
        self.errores = []

        self.crear_interfaz()

    def crear_interfaz(self):
        contenedor = ttk.Frame(self.root, padding=10)
        contenedor.pack(fill="both", expand=True)

        titulo = ttk.Label(
            contenedor,
            text="Analizador Semántico de Variables y Asignaciones",
            font=("Arial", 16, "bold"),
        )
        titulo.pack(anchor="w", pady=(0, 10))

        descripcion = ttk.Label(
            contenedor,
            text=(
                "Soporta declaraciones como: int x;  float y;\n"
                "Y asignaciones como: x = 4;  y = x + 3.5;"
            ),
            justify="left",
        )
        descripcion.pack(anchor="w", pady=(0, 10))

        botones = ttk.Frame(contenedor)
        botones.pack(fill="x", pady=(0, 10))

        ttk.Button(botones, text="Analizar", command=self.analizar_desde_editor).pack(side="left", padx=5)
        ttk.Button(botones, text="Abrir .txt", command=self.abrir_archivo).pack(side="left", padx=5)
        ttk.Button(botones, text="Guardar código", command=self.guardar_archivo).pack(side="left", padx=5)
        ttk.Button(botones, text="Limpiar", command=self.limpiar_todo).pack(side="left", padx=5)
        ttk.Button(botones, text="Cargar ejemplo", command=self.cargar_ejemplo).pack(side="left", padx=5)
        ttk.Button(botones, text="Salir", command=self.root.destroy).pack(side="right", padx=5)

        paneles = ttk.Panedwindow(contenedor, orient="horizontal")
        paneles.pack(fill="both", expand=True)

        panel_izquierdo = ttk.Frame(paneles, padding=5)
        panel_derecho = ttk.Frame(paneles, padding=5)
        paneles.add(panel_izquierdo, weight=3)
        paneles.add(panel_derecho, weight=2)

        ttk.Label(panel_izquierdo, text="Código fuente", font=("Arial", 12, "bold")).pack(anchor="w")
        self.editor = tk.Text(panel_izquierdo, wrap="none", font=("Consolas", 11), undo=True)
        self.editor.pack(fill="both", expand=True, pady=(5, 0))

        scroll_y_editor = ttk.Scrollbar(panel_izquierdo, orient="vertical", command=self.editor.yview)
        scroll_y_editor.place(relx=1.0, rely=0.08, relheight=0.92, anchor="ne")
        self.editor.configure(yscrollcommand=scroll_y_editor.set)

        ttk.Label(panel_derecho, text="Resultado", font=("Arial", 12, "bold")).pack(anchor="w")
        self.salida = tk.Text(panel_derecho, height=12, wrap="word", font=("Arial", 10), state="disabled")
        self.salida.pack(fill="both", expand=False, pady=(5, 10))

        ttk.Label(panel_derecho, text="Tabla de símbolos", font=("Arial", 12, "bold")).pack(anchor="w")

        columnas = ("Variable", "Tipo")
        self.tabla = ttk.Treeview(panel_derecho, columns=columnas, show="headings", height=12)
        self.tabla.heading("Variable", text="Variable")
        self.tabla.heading("Tipo", text="Tipo")
        self.tabla.column("Variable", width=140, anchor="center")
        self.tabla.column("Tipo", width=120, anchor="center")
        self.tabla.pack(fill="both", expand=True)

        self.cargar_ejemplo()

    def reiniciar(self):
        self.tabla_simbolos = {}
        self.errores = []

    def declarar_variable(self, tipo, nombre, linea):
        if nombre in self.tabla_simbolos:
            self.errores.append(f"Error en línea {linea}: la variable '{nombre}' ya fue declarada.")
        else:
            self.tabla_simbolos[nombre] = tipo

    def obtener_tipo_valor(self, token, linea):
        token = token.strip()

        if re.fullmatch(r"\d+", token):
            return "int"

        if re.fullmatch(r"\d+\.\d+", token):
            return "float"

        if token in self.tabla_simbolos:
            return self.tabla_simbolos[token]

        self.errores.append(f"Error en línea {linea}: la variable '{token}' no ha sido declarada.")
        return None

    def evaluar_expresion(self, expresion, linea):
        tokens = re.split(r"(\+|\-|\*|/)", expresion)
        tipos = []

        for token in tokens:
            token = token.strip()
            if token == "" or token in ['+', '-', '*', '/']:
                continue

            tipo = self.obtener_tipo_valor(token, linea)
            if tipo:
                tipos.append(tipo)

        if "float" in tipos:
            return "float"
        if "int" in tipos:
            return "int"
        return None

    def procesar_linea(self, linea, num_linea):
        linea = linea.strip()

        if not linea:
            return

        decl = re.fullmatch(r"(int|float)\s+([a-zA-Z_]\w*)\s*;", linea)
        if decl:
            tipo, nombre = decl.groups()
            self.declarar_variable(tipo, nombre, num_linea)
            return

        asign = re.fullmatch(r"([a-zA-Z_]\w*)\s*=\s*(.+)\s*;", linea)
        if asign:
            variable, expresion = asign.groups()

            if variable not in self.tabla_simbolos:
                self.errores.append(
                    f"Error en línea {num_linea}: la variable '{variable}' no ha sido declarada."
                )
                return

            tipo_variable = self.tabla_simbolos[variable]
            tipo_expresion = self.evaluar_expresion(expresion, num_linea)

            if tipo_expresion is None:
                return

            if tipo_variable == "int" and tipo_expresion == "float":
                self.errores.append(
                    f"Error en línea {num_linea}: no se puede asignar un float a la variable int '{variable}'."
                )
            return

        self.errores.append(f"Error en línea {num_linea}: instrucción no válida -> {linea}")

    def analizar_codigo(self, lineas):
        self.reiniciar()

        for i, linea in enumerate(lineas, start=1):
            self.procesar_linea(linea, i)

        self.actualizar_resultado()

    def actualizar_resultado(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        for nombre, tipo in self.tabla_simbolos.items():
            self.tabla.insert("", "end", values=(nombre, tipo))

        self.salida.configure(state="normal")
        self.salida.delete("1.0", tk.END)

        if self.errores:
            self.salida.insert(tk.END, "Se encontraron errores semánticos:\n\n")
            for error in self.errores:
                self.salida.insert(tk.END, f"- {error}\n")
        else:
            self.salida.insert(tk.END, "Análisis semántico correcto.\n\n")
            self.salida.insert(tk.END, "No se encontraron errores.\n")

        self.salida.configure(state="disabled")

    def analizar_desde_editor(self):
        codigo = self.editor.get("1.0", tk.END).splitlines()
        self.analizar_codigo(codigo)

    def abrir_archivo(self):
        ruta = filedialog.askopenfilename(
            title="Abrir archivo",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return

        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                contenido = archivo.read()
            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", contenido)
            messagebox.showinfo("Archivo cargado", "El archivo fue cargado correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el archivo.\n\n{e}")

    def guardar_archivo(self):
        ruta = filedialog.asksaveasfilename(
            title="Guardar código",
            defaultextension=".txt",
            filetypes=[("Archivos de texto", "*.txt"), ("Todos los archivos", "*.*")],
        )
        if not ruta:
            return

        try:
            contenido = self.editor.get("1.0", tk.END)
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(contenido)
            messagebox.showinfo("Guardado", "El código se guardó correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el archivo.\n\n{e}")

    def limpiar_todo(self):
        self.editor.delete("1.0", tk.END)
        self.salida.configure(state="normal")
        self.salida.delete("1.0", tk.END)
        self.salida.configure(state="disabled")

        for item in self.tabla.get_children():
            self.tabla.delete(item)

        self.reiniciar()

    def cargar_ejemplo(self):
        ejemplo = (
            "int a;\n"
            "float b;\n"
            "a = 10;\n"
            "b = a + 2.5;\n"
            "a = b;\n"
        )
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", ejemplo)


if __name__ == "__main__":
    root = tk.Tk()
    app = AnalizadorSemanticoApp(root)
root.mainloop()