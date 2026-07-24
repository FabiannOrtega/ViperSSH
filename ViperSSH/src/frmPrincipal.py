import tkinter as tk
from tkinter import messagebox ,ttk,Label
from frmAgregarServer import frmAgregarServer
from frmEditarComando import frmEditarComando
from frmEditarServer import frmEditarServer 
from frmAgregarComando import frmAgregarComando
from Data.Servidor import Servidor, CrudServidores
from Data.Comando import CrudComandos
from Connection.Conexion import Conexion
import paramiko
import threading
import json

class InterfazPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.crud_servidores = CrudServidores()
        self.crud_comandos = CrudComandos() 
        self.centrar_ventana(1000, 600)
        self.overrideredirect(True)  
        self.configure(bg="#1f365a")
        self.x = 0
        self.y = 0
        self.config_barra_titulo()  
        self.config_menu()
        self.update_idletasks()
        self.cargar_servidores_en_lista()

    def config_barra_titulo(self):
        self.barra_titulo = tk.Frame(self, bg="#0a2a4f", height=30)
        self.barra_titulo.pack(fill=tk.X, side=tk.TOP)

        titulo = tk.Label(self.barra_titulo, text="💻ViperSSH", fg="white", bg="#0a2a4f", font=("Segoe UI", 10, "bold"))
        titulo.pack(side=tk.LEFT, padx=10)

        #Botones ventana
        btn_cerrar = tk.Button(self.barra_titulo, text="✕", command=self.destroy,
                               bg="#0a2a4f", fg="white", bd=0, font=("Segoe UI", 10), width=4)
        btn_cerrar.pack(side=tk.RIGHT)
        
        btn_maximizar = tk.Button(self.barra_titulo, text="🗗", command=self.maximizar,
                               bg="#0a2a4f", fg="white", bd=0, font=("Segoe UI", 10), width=4)
        btn_maximizar.pack(side=tk.RIGHT)

        btn_min = tk.Button(self.barra_titulo, text="—", command=self.iconify,
                            bg="#0a2a4f", fg="white", bd=0, font=("Segoe UI", 10), width=4)
        btn_min.pack(side=tk.RIGHT)

        #evento para mover la ventana
        self.barra_titulo.bind("<Button-1>", self.en_click)
        self.barra_titulo.bind("<B1-Motion>", self.en_arrastre)
    #fin_Config_Barra_titulo

    def config_menu(self):
        #Frame superior
        self.top_frame = tk.Frame(self, height=300, bg="#1f365a")
        self.top_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=False)

        #FRAME SERVIDORES
        left_frame = tk.Frame(self.top_frame, width=500, bg="#2f3e52")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        #Contenedor para botones horizontales
        botones_izq = tk.Frame(left_frame, bg="#2f3e52")
        botones_izq.pack(pady=5, padx=10, anchor="w")
        tk.Label(botones_izq, text="Servidores disponibles", bg="#2f3e52", fg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Button(botones_izq, text="🖥➕",bg="#2f3e52", fg="white" ,relief="flat",cursor="hand2", command=self.abrir_AgregarServer).pack(side=tk.LEFT, padx=5)
        tk.Button(botones_izq, text="🖥➖",bg="#2f3e52", fg="white" ,relief="flat",cursor="hand2", command=self.eliminar_servidor).pack(side=tk.LEFT, padx=5)
        tk.Button(botones_izq, text="🖥✔️",bg="#2f3e52", fg="white" ,relief="flat",cursor="hand2", command=self.abrir_editar_server).pack(side=tk.LEFT, padx=5)
        # Subframe para Listbox + Scroll
        frame_lista_izq = tk.Frame(left_frame, bg="#2f3e52")
        frame_lista_izq.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        scroll_izq = tk.Scrollbar(frame_lista_izq, orient=tk.VERTICAL)
        scroll_izq.pack(side=tk.RIGHT, fill=tk.Y)

        #LIST BOX SERVIDORES ---
        self.lista_izquierda = tk.Listbox(frame_lista_izq,bg="#2f3e52", fg="white", font=("Segoe UI", 11),exportselection=0, yscrollcommand=scroll_izq.set)
        self.lista_izquierda.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_izq.config(command=self.lista_izquierda.yview)
        self.cargar_servidores_en_lista()#aqui cargamos los servidores ---

        #FRAME COMANDOS
        right_frame = tk.Frame(self.top_frame, width=500, bg="#2f3e52")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
       
        #Contenedor para botones derechos en horizontal
        botones_der = tk.Frame(right_frame, bg="#2f3e52")
        botones_der.pack(pady=5, padx=10, anchor="w")
        tk.Label(botones_der, text="Comandos del servidor", bg="#2f3e52", fg="white", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Button(botones_der, text="➕",bg="#2f3e52", fg="white" ,relief="flat",cursor="hand2",command=self.abrir_AgregarComando).pack(side=tk.LEFT, padx=5)
        tk.Button(botones_der, text="➖",bg="#2f3e52", fg="white" ,relief="flat",cursor="hand2", command=self.eliminar_comando).pack(side=tk.LEFT, padx=5)
        tk.Button(botones_der, text="🗘",font=("ebrima", 16, "bold"),bg="#2f3e52", fg="white" ,relief="flat",cursor="hand2", command=self.abrir_editar_comando).pack(side=tk.LEFT, padx=5)
        tk.Button(botones_der, text="▶︎",font=("Arial", 18, "bold"),bg="#2f3e52", fg="white" ,relief="flat",cursor="hand2", command=self.obtener_selecciones).pack(side=tk.LEFT, padx=5)
        frame_lista_der = tk.Frame(right_frame, bg="#2f3e52")
        frame_lista_der.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

        #LIST BOX COMANDOS ---
        scroll_der = tk.Scrollbar(frame_lista_der, orient=tk.VERTICAL)
        scroll_der.pack(side=tk.RIGHT, fill=tk.Y)
        self.lista_derecha = tk.Listbox(frame_lista_der, bg="#2f3e52", fg="lime",font=("Segoe UI", 11),exportselection=0, yscrollcommand=scroll_der.set)
        self.lista_derecha.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_der.config(command=self.lista_derecha.yview)
        self.lista_izquierda.bind("<<ListboxSelect>>", self.cargar_comandos_servidor)# <<--- ESTA ES LA CLAVE
        self.cargar_servidores_en_lista()

    #Consola
        consola_frame = tk.Frame(self, height=200, bg="#1f365a")
        consola_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.lbl_estado = tk.Label(consola_frame, text="Esperando ejecución...", bg="#1f365a", fg="white", font=("Segoe UI", 10))
        self.lbl_estado.pack(side=tk.BOTTOM, pady=(2, 5))#etiqueta debajo

        self.consola_text = tk.Text(consola_frame, wrap=tk.WORD, bg="black", fg="lime",
                                    insertbackground="white", font=("Courier New", 12))
        self.consola_text.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        self.consola_text.insert(tk.END, ">> Consola iniciada...\n")
    #fin consola

    def en_click(self, event):
        self.x = event.x
        self.y = event.y
    #finClick

    def en_arrastre(self, event):
        en_x = event.x - self.x
        en_y = event.y - self.y
        new_x = self.winfo_x() + en_x
        new_y = self.winfo_y() + en_y
        self.geometry(f"+{new_x}+{new_y}")
    #fin_Arrastre

    def maximizar(self):
        if self.state() == 'zoomed':
            self.state('normal')#Restaura al tamaño normal
        else:
            self.state('zoomed')#Maximiza
    #fin Maximiza

    def centrar_ventana(self, ancho=1000, alto=600):
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")
    #finCentrarVentana

    def abrir_AgregarServer(self):
        ventana_secundaria = frmAgregarServer(self)
        ventana_secundaria.grab_set() 
    #finAgregarServer
    
    def abrir_AgregarComando(self):
        ventana_secundaria = frmAgregarComando(self)

        ventana_secundaria.grab_set()     
    #finAgregarServer

    def cargar_servidores_en_lista(self):
        """Carga los servidores desde el archivo y los muestra en el Listbox"""
        print("DEBUG (cargar_servidores_en_lista): --- INICIANDO RECARGA DE SERVIDORES ---")
        print("DEBUG (cargar_servidores_en_lista): Limpiando lista izquierda (Listbox)...")
        
        self.lista_izquierda.delete(0, tk.END)

        print("DEBUG (cargar_servidores_en_lista): Llamando a crud_servidores.obtener_servidores()...")
        servidores = self.crud_servidores.obtener_servidores()

        if servidores:
            print(f"DEBUG (cargar_servidores_en_lista): Se obtuvieron {len(servidores)} servidores.")
            print("DEBUG (cargar_servidores_en_lista): Contenido de servidores obtenidos (nombres):")
            for servidor in servidores:
                self.lista_izquierda.insert(tk.END, f"{servidor.nombre}")
                print(f"  - {servidor.nombre}")
            print("DEBUG (cargar_servidores_en_lista): Servidores insertados en el Listbox.")
        else:
            print("DEBUG (cargar_servidores_en_lista): No se encontraron servidores para cargar.")
        print("DEBUG (cargar_servidores_en_lista): --- RECARGA DE SERVIDORES FINALIZADA ---")
        self.update_idletasks() 

    def cargar_comandos_servidor(self, event=None):
        print("DEBUG (InterfazPrincipal): Entrando a cargar_comandos_servidor.")
        
        #ANTES DE OBTENER LOS COMANDOS, FUERZA LA RECARGA DESDE LA FUENTE PERSISTENTE
        self.crud_comandos.recargar_comandos() # <--- metodo CLAVE
        print("DEBUG (InterfazPrincipal): Comandos de CrudComandos recargados para asegurar data fresca.")

        self.lista_derecha.delete(0, tk.END)
        print("DEBUG (InterfazPrincipal): lista_derecha limpiada.")

        comandos_data = self.crud_comandos.comandos # Ahora, esta variable tendrá la data más reciente
        print(f"DEBUG (InterfazPrincipal): Contenido actual de crud_comandos.comandos al cargar: {comandos_data}")

        seleccion = self.lista_izquierda.curselection()
        if not seleccion:
            print("DEBUG (InterfazPrincipal): No hay servidor seleccionado en lista_izquierda. Saliendo.")
            return

        item_seleccionado = self.lista_izquierda.get(seleccion[0])
        nombre_servidor = item_seleccionado.split(" - ")[0]
        print(f"DEBUG (InterfazPrincipal): Servidor seleccionado (parseado): '{nombre_servidor}'")

        if nombre_servidor in comandos_data:
            comandos_para_mostrar = comandos_data[nombre_servidor]
            print(f"DEBUG (InterfazPrincipal): Comandos encontrados para '{nombre_servidor}': {comandos_para_mostrar}")

            if not comandos_para_mostrar:
                print(f"DEBUG (InterfazPrincipal): La lista de comandos para '{nombre_servidor}' está vacía.")
            
            for comando in comandos_para_mostrar:
                self.lista_derecha.insert(tk.END, comando)
                print(f"DEBUG (InterfazPrincipal): Insertado en lista_derecha: '{comando}'")
        else:
            print(f"DEBUG (InterfazPrincipal): No se encontraron comandos para el servidor '{nombre_servidor}' en la data.")

        print("DEBUG (InterfazPrincipal): Saliendo de cargar_comandos_servidor.")


    def ejecutar_comando_en_hilo(self, servidor_info, comando, servidor_nombre):
        """Contiene la lógica de conexión SSH que bloquea, ejecutada en un hilo separado."""
        
        # Extracción de datos del servidor
        ip = servidor_info["ipAdd"]
        usuario = servidor_info["usuario"]
        contrasena_cifrada = servidor_info["contrasenia"]

        # Las actualizaciones de la UI son menos problemáticas en la consola/estado
        # pero para popups (messagebox) es mejor usar self.after() o hacerlo en el hilo principal
        self.consola_text.insert(tk.END, f"==========================================================\n")
        self.consola_text.insert(tk.END, f"Iniciando ejecución de '{comando}' en servidor '{servidor_nombre}'...\n")
        self.consola_text.insert(tk.END, f"==========================================================\n")
        self.lbl_estado.config(text=f"Conectando a {servidor_nombre}...")

        try:
            # Desencriptar la contraseña
            contrasena = Servidor.desencriptar_contra(contrasena_cifrada)
            
            # EJECUCIÓN DEL COMANDO: Esta es la parte que toma tiempo.
            exito, resultado = Conexion(ip, usuario, contrasena, comando)
            
            # Se usa self.after para asegurar que la actualización de la UI ocurra de forma segura en el hilo principal
            self.after(0, lambda: self._actualizar_ui_post_ejecucion(exito, resultado))

        except Exception as e:
            # Manejo de errores que ocurran ANTES de la conexión (e.g., error de desencriptación)
            error_msg = f"Error fatal al preparar la conexión para '{servidor_nombre}':\n{str(e)}"
            self.after(0, lambda: self._actualizar_ui_post_error(error_msg))

    def _actualizar_ui_post_ejecucion(self, exito, resultado):
        """Actualiza la consola y el estado de forma segura en el hilo principal."""
        
        if exito:
            self.lbl_estado.config(text="Comando Ejecutado ✅")
        else:
            self.lbl_estado.config(text="Error de Ejecución ❌")

        self.consola_text.insert(tk.END, resultado + "\n")
        self.consola_text.see(tk.END) # Scroll a la última línea

    def _actualizar_ui_post_error(self, error_msg):
        """Manejo seguro de errores en el hilo principal."""
        messagebox.showerror("Error de Proceso", error_msg)
        self.consola_text.insert(tk.END, f"ERROR CRÍTICO: {error_msg}\n")
        self.lbl_estado.config(text="Error ❌")
        self.consola_text.see(tk.END)

                
    #Con esta funcion seleccionamos el comando y el servidor y se ejecuta
    def obtener_selecciones(self):
        #Se obtienen las selecciones de los Listbox
        seleccion_izquierda = self.lista_izquierda.curselection()
        seleccion_derecha = self.lista_derecha.curselection()

        #Verificamos que haya una seleccion en ambos Listbox
        if seleccion_izquierda and seleccion_derecha:
            #Obtenemos el nombre del servidor y el comando seleccionado
            item_seleccionado = self.lista_izquierda.get(seleccion_izquierda[0])
            servidor_nombre = item_seleccionado.split(" - ")[0] # Uso seguro
            comando = self.lista_derecha.get(seleccion_derecha[0])
    
            # Buscar los datos del servidor en servidores.json
            try:
                with open("servidores.json", "r") as archivo:
                    servidores = json.load(archivo)
    
                # Busca el servidor por nombre
                servidor_info = next((s for s in servidores if s["nombre"] == servidor_nombre), None)

                #Si no se encuentra el servidor, mostrar un mensaje de error
                if not servidor_info:
                    messagebox.showerror("Error", f"No se encontró el servidor '{servidor_nombre}' en servidores.json")
                    return
        
                # ¡EL CAMBIO CLAVE! Inicia la conexión en un hilo separado.
                thread = threading.Thread(
                    target=self.ejecutar_comando_en_hilo, 
                    args=(servidor_info, comando, servidor_nombre)
                )
                thread.start()
        
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar datos del servidor:\n{e}")
                self.lbl_estado.config(text="Error ❌")
        else:
            messagebox.showwarning("Falta selección", "Por favor seleccione el servidor y comando que desea ejecutar")
    #finobtenerSelecciones

    #eliminarUnServer
    def eliminar_servidor(self):
        #Seleccionamos el servidor desde el Listbox
        seleccion_izquierda = self.lista_izquierda.curselection()

        if not seleccion_izquierda:
            messagebox.showwarning("Selección vacía", "Por favor seleccione un servidor")
            return
        #obtenemos el indice del servidor seleccionado
        index = seleccion_izquierda[0]
        servidor = self.crud_servidores.obtener_servidores()[index]
        nombre_servidor = servidor.nombre

        try:
            if messagebox.askyesno("Confirmar", f"¿Desea eliminar el servidor?"):
                #Elimina los comandos asociados al servidor
                self.crud_comandos.eliminar_comandos_por_servidor(nombre_servidor)

                self.crud_servidores.eliminar_servidor(index)
            
                #Actualiza la lista del Listbox izquierdo
                self.lista_izquierda.delete(index)

                self.cargar_servidores_en_lista()
                self.cargar_comandos_servidor()

                #Recarga la lista de servidores
                self.cargar_servidores_en_lista()

                #Limpia la lista de comandos en el Listbox derecho
                self.lista_derecha.delete(0, tk.END)

                messagebox.showinfo("Servidor eliminado", "El servidor y sus comandos han sido eliminados correctamente.")
        except Exception as e:
            messagebox.showwarning("Error", f"Ha ocurrido un error: {str(e)}")
    #finEliminarServidor

    def abrir_editar_server(self):
        seleccion = self.lista_izquierda.curselection()
        if not seleccion:
            messagebox.showwarning("Selección vacía", "Por favor seleccione un servidor para editar.")
            return

        index = seleccion[0]
        ventana_editar = frmEditarServer(self, index)
        ventana_editar.grab_set()
        self.wait_window(ventana_editar)  # Espera a que se cierre la ventana

        #recarga la lista después de cerrar la ventana de edición
        self.cargar_servidores_en_lista()

    def abrir_editar_comando(self):
        seleccion_comando = self.lista_derecha.curselection()
        if not seleccion_comando:
            messagebox.showwarning("Selección vacía", "Por favor seleccione un comando.")
            return

        seleccion_servidor = self.lista_izquierda.curselection()
        if not seleccion_servidor:
            messagebox.showwarning("Selección vacía", "Por favor seleccione un servidor.")
            return

        item_servidor = self.lista_izquierda.get(seleccion_servidor[0])
        nombre_servidor = item_servidor.split(" - ")[0]
        comando_a_editar = self.lista_derecha.get(seleccion_comando[0])

        try:
            ventana_edicion = frmEditarComando(
                master=self,
                servidor_nombre=nombre_servidor,
                comando_original=comando_a_editar
            )
            ventana_edicion.grab_set()
            self.wait_window(ventana_edicion)
            self.cargar_comandos_servidor()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la ventana de edición:\n{str(e)}")

    def eliminar_comando(self):
        # Seleccionamos el servidor y el comando desde los Listboxes
        seleccion_izquierda = self.lista_izquierda.curselection()
        seleccion_derecha = self.lista_derecha.curselection()

        if not seleccion_izquierda:
            messagebox.showwarning("Selección vacía", "Por favor seleccione un servidor")
            return

        if not seleccion_derecha:
            messagebox.showwarning("Selección vacía", "Por favor seleccione un comando")
            return

        # Obtenemos el nombre del servidor y el comando seleccionado
        item_seleccionado = self.lista_izquierda.get(seleccion_izquierda[0])
        nombre_servidor = item_seleccionado.split(" - ")[0]  # Extrae solo el nombre antes del guión
        comando_seleccionado = self.lista_derecha.get(seleccion_derecha[0])

        try:
            if messagebox.askyesno("Confirmar", f"¿Desea eliminar el comando?"):
                # Eliminar el comando asociado al servidor
                self.crud_comandos.eliminar(nombre_servidor, comando_seleccionado)

                # Actualizar la lista de comandos
                self.cargar_comandos_servidor()

                # Mensaje de éxito
                messagebox.showinfo("Comando eliminado", f"El comando '{comando_seleccionado}' ha sido eliminado correctamente.")
        except Exception as e:
            messagebox.showwarning("Error", f"Ha ocurrido un error: {str(e)}")
    #finEliminarComando 
#finClassInterfazPrincipal