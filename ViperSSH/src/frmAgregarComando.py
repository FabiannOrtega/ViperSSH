import tkinter as tk
from tkinter import Toplevel, messagebox
from Data.Servidor import CrudServidores
from Data.Comando import CrudComandos

class frmAgregarComando(tk.Toplevel):
    def __init__(self, master=None, lista_izquierda=None, lista_derecha=None):
        super().__init__(master)
        self.crud_comandos = CrudComandos()
        self.crud_servidores = CrudServidores()
        self.title("Agregar Comando")
        self.centrar_ventana(400, 300)
        self.overrideredirect(True)
        self.configure(bg="#1f365a")

        contenedor = tk.Frame(self, bg="#1f365a")
        contenedor.pack(padx=20, pady=20, expand=True, fill=tk.BOTH)

        titulo = tk.Label(contenedor, text="➕ Agregar Comando", bg="#1f365a", fg="white",
                          font=("Segoe UI", 12, "bold"))
        titulo.grid(row=0, column=0, columnspan=2, pady=10)

        tk.Label(contenedor, text="Selecciona el servidor:", bg="#1f365a", fg="white").grid(row=1, column=0, sticky="e", padx=5, pady=5)

        servidor_inicial = "Seleccionar servidor"

        self.servidores = self.crud_servidores.obtener_servidores()

        self.servidor_combobox = tk.StringVar(value=servidor_inicial)
        self.servidor_dropdown = tk.OptionMenu(contenedor, self.servidor_combobox, servidor_inicial, *[servidor.nombre for servidor in self.servidores])
        self.servidor_dropdown.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(contenedor, text="Nombre del comando:", bg="#1f365a", fg="white").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.nombre = tk.Entry(contenedor, width=30)
        self.nombre.grid(row=2, column=1, padx=5, pady=5)

        boton_frame = tk.Frame(contenedor, bg="#1f365a")
        boton_frame.grid(row=3, column=0, columnspan=80, pady=20)

        btn_guardar = tk.Button(boton_frame, text="Aceptar", fg="white", bg="#2e8b57",
                                 relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
                                 command=self.guardar_comando)
        btn_guardar.pack(side=tk.LEFT, padx=10)

        cerrar_btn = tk.Button(boton_frame, text="Cancelar", fg="white", bg="#a83232",
                               relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
                               command=self.destroy)
        cerrar_btn.pack(side=tk.LEFT, padx=10)

        # Estas referencias se pasan, pero la lógica de actualización reside en la ventana principal
        self.lista_izquierda = lista_izquierda
        self.lista_derecha = lista_derecha

    def centrar_ventana(self, ancho=400, alto=300):
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

   # Dentro de la clase 'frmAgregarComando' en tu archivo 'frmAgregarComando.py'

    def guardar_comando(self):
        """
        Guarda el comando ingresado en la base de datos y actualiza
        la lista de comandos en la ventana principal si un servidor está seleccionado.
        """
        comando = self.nombre.get().strip() # .strip() para eliminar espacios en blanco al inicio/final
        servidor_seleccionado = self.servidor_combobox.get()

        if not comando:
            messagebox.showwarning("Error", "El campo de nombre del comando está vacío.")
            return

        if servidor_seleccionado == "Seleccionar servidor":
            messagebox.showwarning("Error", "Por favor seleccione un servidor.")
            return

        # Busca el objeto servidor completo usando el nombre seleccionado
        servidor = next((s for s in self.servidores if s.nombre == servidor_seleccionado), None)

        if servidor:
            try:
                # Agrega el comando usando tu CRUD de comandos
                self.crud_comandos.agregar(servidor.nombre, comando)


                if self.master and \
                   hasattr(self.master, 'cargar_comandos_servidor') and \
                   callable(getattr(self.master, 'cargar_comandos_servidor')):

                    # Verificamos si hay algún servidor seleccionado en la lista izquierda de la ventana principal.
                    # 'cargar_comandos_servidor' 
                    if self.master.lista_izquierda.curselection():
                        print(f"DEBUG: Llamando a 'cargar_comandos_servidor' en InterfazPrincipal para refrescar {servidor_seleccionado}.")
                        self.master.cargar_comandos_servidor()
                    else:
                        print("DEBUG: No hay servidor seleccionado en InterfazPrincipal, no se refresca la lista de comandos automáticamente.")
                else:
                    print("DEBUG: InterfazPrincipal (master) no tiene el método 'cargar_comandos_servidor' o no es invocable.")
                # --- FIN LÓGICA DE ACTUALIZACIÓN ---

                messagebox.showinfo("Comando agregado", f"Se ha agregado un nuevo comando")
                self.destroy() # Cierra la ventana actual al guardar
            except Exception as e:
                messagebox.showerror("Error al guardar", f"Ha ocurrido un error agregando el comando: {e}")
        else:
            messagebox.showwarning("Error", "No se encontró el servidor seleccionado en la lista interna.")