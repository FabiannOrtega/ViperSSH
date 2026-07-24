import tkinter as tk
from tkinter import messagebox
from Data.Comando import CrudComandos

class frmEditarComando(tk.Toplevel):
    def __init__(self, master=None, servidor_nombre=None, comando_original=None):
        super().__init__(master)
        self.title("Editar Comando")
        self.centrar_ventana(400, 200)
        self.configure(bg="#1f365a")
        self.overrideredirect(True)
        self.crud_comandos = CrudComandos()
        self.servidor_nombre = servidor_nombre
        self.comando_original = comando_original

        self.crear_interfaz()

    def crear_interfaz(self):
        contenedor = tk.Frame(self, bg="#1f365a")
        contenedor.pack(padx=20, pady=20, expand=True)

        tk.Label(contenedor, text="✏️ Editar Comando", bg="#1f365a", fg="white",
                 font=("Segoe UI", 12, "bold")).pack(pady=10)

        self.entry_comando = tk.Entry(contenedor, width=40)
        self.entry_comando.insert(0, self.comando_original)
        self.entry_comando.pack(pady=10)

        boton_frame = tk.Frame(contenedor, bg="#1f365a")
        boton_frame.pack(pady=10)

        tk.Button(boton_frame, text="Aceptar", bg="#2e8b57", fg="white", relief="flat",
                  command=self.guardar_cambios).pack(side=tk.LEFT, padx=10)

        tk.Button(boton_frame, text="Cancelar", bg="#a83232", fg="white", relief="flat",
                  command=self.destroy).pack(side=tk.LEFT, padx=10)

    def guardar_cambios(self):
        nuevo_comando = self.entry_comando.get().strip()

        if not nuevo_comando:
            messagebox.showwarning("Campo vacío", "El comando no puede estar vacío.")
            return

        try:
            # Actualizar el comando
            self.crud_comandos.modificar(self.servidor_nombre, self.comando_original, nuevo_comando)

            #Notifica a la ventana principal que se actualizó
            if hasattr(self.master, 'comando_actualizado'):
                self.master.comando_actualizado()

            messagebox.showinfo("Éxito", "Se ha modificado la información del comando")
            self.destroy()

        except Exception as e:
            messagebox.showerror("Error", f"Ha ocurrido un error modificando el comando:\n{str(e)}")


    def centrar_ventana(self, ancho=400, alto=200):
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")