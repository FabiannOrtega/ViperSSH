import tkinter as tk
from tkinter import Toplevel
from tkinter import messagebox
from Data.Servidor import Servidor, CrudServidores


class frmAgregarServer(tk.Toplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Agregar Servidor")
        self.centrar_ventana(400, 300)
        self.overrideredirect(True)#Quita la decoración de la ventana
        self.configure(bg="#1f365a")

        contenedor = tk.Frame(self, bg="#1f365a")
        contenedor.pack(padx=20, pady=20, expand=True)

        titulo = tk.Label(contenedor, text="➕ Agregar Servidor", bg="#1f365a", fg="white",
                          font=("Segoe UI", 12, "bold"))
        titulo.grid(row=0, column=0, columnspan=2, pady=10)

        #Campos del formulario
        tk.Label(contenedor, text="Nombre:", bg="#1f365a", fg="white").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.nombre = tk.Entry(contenedor, width=30)
        self.nombre.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(contenedor, text="Dirección IP:", bg="#1f365a", fg="white").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.ipAdd = tk.Entry(contenedor, width=30)
        self.ipAdd.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(contenedor, text="Usuario:", bg="#1f365a", fg="white").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.usuario = tk.Entry(contenedor, width=30)
        self.usuario.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(contenedor, text="Contraseña:", bg="#1f365a", fg="white").grid(row=4, column=0, sticky="e", padx=5, pady=5)
        self.contrasenia = tk.Entry(contenedor, width=30, show="*")
        self.contrasenia.grid(row=4, column=1, padx=5, pady=5)
        
        #Contenedor para centrar los botones
        boton_frame = tk.Frame(contenedor, bg="#1f365a")
        boton_frame.grid(row=5, column=0, columnspan=2, pady=20)

        #Botón Guardar
        btn_guardar = tk.Button(boton_frame, text="Aceptar", fg="white", bg="#2e8b57",
                                relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
                                command=self.guardar_servidor)
        btn_guardar.pack(side=tk.LEFT, padx=10)

        #Botón Cerrar
        cerrar_btn = tk.Button(boton_frame, text="Cancelar", fg="white", bg="#a83232",
                               relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
                               command=self.destroy)
        cerrar_btn.pack(side=tk.LEFT, padx=10)

    def centrar_ventana(self, ancho=400, alto=300):
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def guardar_servidor(self):
        nombre = self.nombre.get()
        ip = self.ipAdd.get()
        usuario = self.usuario.get()
        contrasena = self.contrasenia.get()

        if not nombre or not ip or not usuario or not contrasena:
            messagebox.showwarning("Campos vacíos", "Por favor complete todos los campos.")
            return
        try:
            #objeto Servidor
            nuevo_servidor = Servidor(nombre, ip, usuario, contrasena)

            #instancia del gestor CRUD y guardar
            crud = CrudServidores()  # Usa por defecto 'servidores.json'
            crud.agregar_servidor(nuevo_servidor)  # Esto llama a guardar_servidores internamente
            self.master.lista_izquierda.insert(tk.END, f"{nombre}")

            messagebox.showinfo("Mensaje","Se ha agregado un nuevo servidor")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"“Ha ocurrido un error agregando el servidor:\n{str(e)}")
    #finGuardarServidor        
#finClassAgregarServer
        
