import tkinter as tk
from tkinter import messagebox
import ipaddress
from Data.Servidor import Servidor, CrudServidores, ValidacionError

class frmEditarServer(tk.Toplevel):
    def __init__(self, master=None, index=None):
        super().__init__(master)
        self.title("Editar Servidor")
        self.centrar_ventana(400, 300)
        self.overrideredirect(True)
        self.configure(bg="#1f365a")
        
        self.index = index
        self.actualizado = False
        self.crud = CrudServidores()
        
        try:
            # servidores (esto llama a cargar_servidores internamente en CrudServidores)
            self.servidores = self.crud.obtener_servidores()
            
            #Valida que tenemos servidores cargados
            if self.servidores is None:
                messagebox.showerror("Error", "No se pudieron cargar los servidores.")
                self.destroy()
                return
                
            #Valida indice
            if index is None or not isinstance(index, int) or index < 0 or index >= len(self.servidores):
                messagebox.showerror("Error", "Índice de servidor no válido.")
                self.destroy()
                return
                
            self.servidor_actual = self.servidores[index]
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar servidores: {str(e)}")
            self.destroy()
            return
        self.crear_interfaz()

    def crear_interfaz(self):
        contenedor = tk.Frame(self, bg="#1f365a")
        contenedor.pack(padx=20, pady=20, expand=True)

        titulo = tk.Label(contenedor, text="✏️ Editar Servidor", bg="#1f365a", fg="white",
                          font=("Segoe UI", 12, "bold"))
        titulo.grid(row=0, column=0, columnspan=2, pady=10)

        # Campos del formulario
        tk.Label(contenedor, text="Nombre:", bg="#1f365a", fg="white").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.nombre = tk.Entry(contenedor, width=30)
        self.nombre.insert(0, self.servidor_actual.nombre)
        self.nombre.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(contenedor, text="Dirección IP:", bg="#1f365a", fg="white").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.ipAdd = tk.Entry(contenedor, width=30)
        self.ipAdd.insert(0, self.servidor_actual.ipAdd)
        self.ipAdd.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(contenedor, text="Usuario:", bg="#1f365a", fg="white").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.usuario = tk.Entry(contenedor, width=30)
        self.usuario.insert(0, self.servidor_actual.usuario)
        self.usuario.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(contenedor, text="Contraseña:", bg="#1f365a", fg="white").grid(row=4, column=0, sticky="e", padx=5, pady=5)
        self.contrasenia = tk.Entry(contenedor, width=30, show="*")
        self.contrasenia.insert(0, "********")
        self.contrasenia.bind("<FocusIn>", lambda e: self.contrasenia.delete(0, tk.END) if self.contrasenia.get() == "********" else None)
        self.contrasenia.grid(row=4, column=1, padx=5, pady=5)
        
        # Botones
        boton_frame = tk.Frame(contenedor, bg="#1f365a")
        boton_frame.grid(row=5, column=0, columnspan=2, pady=20)

        btn_guardar = tk.Button(boton_frame, text="Aceptar", fg="white", bg="#2e8b57",
                                 relief="flat", cursor="hand2", font=("Segoe UI", 10, "bold"),
                                 command=self.guardar_cambios)
        btn_guardar.pack(side=tk.LEFT, padx=10)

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

    def guardar_cambios(self):
        nombre = self.nombre.get()
        ip = self.ipAdd.get()
        usuario = self.usuario.get()
        contrasena = self.contrasenia.get()

        if not nombre or not ip or not usuario:
            messagebox.showwarning("Campos vacíos", "Por favor complete los campos obligatorios.")
            return
            
        # Si la contraseña no ha sido modificada 
        # se mantiene la contraseña original 
        # Si se introduce una nueva, se encripta.
        if contrasena == "********":
            nuevo_servidor = Servidor(
                nombre=nombre,
                ipAdd=ip,
                usuario=usuario,
                contrasenia=self.servidor_actual.contrasenia, # Mantiene la contraseña cifrada original
                encriptar=False # No la reencripta, asume que ya está encriptada o se mantiene como está
            )
        else:
            nuevo_servidor = Servidor(
                nombre=nombre,
                ipAdd=ip,
                usuario=usuario,
                contrasenia=contrasena, # Nueva contraseña, se encriptará dentro del constructor de Servidor
                encriptar=True
            )

        try:
            ipaddress.ip_address(ip) # Valida formato IP
            self.crud.modificar_servidor(self.index, nuevo_servidor)
                     
            self.actualizado = True # 
            messagebox.showinfo("Éxito", "Se ha modificado la información del servidor")
            self.destroy() # Cierra la ventana de edicion
                
        except ValueError as ve:
            messagebox.showerror("Error", f"Dirección IP no válida: {str(ve)}")
        except ValidacionError as ve:
            messagebox.showerror("Error de validación", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"Ha ocurrido un error modificando el servidor:\n{str(e)}")