import json
import os

class CrudComandos:
    def __init__(self, archivo='comandos.json'):
        self.archivo = archivo
        self.comandos = self._cargar_comandos() # Carga al iniciar

    def _cargar_comandos(self):
        if os.path.exists(self.archivo) and os.path.getsize(self.archivo) > 0:
            try:
                with open(self.archivo, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {} # Si el archivo está corrupto o vacío, retorna un diccionario vacío
        return {} # Si el archivo no existe o está vacío

    def _guardar_comandos(self):
        with open(self.archivo, 'w') as f:
            json.dump(self.comandos, f, indent=4)

    def agregar(self, nombre_servidor, comando):
        if nombre_servidor not in self.comandos:
            self.comandos[nombre_servidor] = []
        self.comandos[nombre_servidor].append(comando)
        self._guardar_comandos() # <--- IMPORTANTE: Guarda después de agregar

    def obtener(self, nombre_servidor):
        return self.comandos.get(nombre_servidor, [])

    def eliminar(self, nombre_servidor, comando):
        if nombre_servidor in self.comandos and comando in self.comandos[nombre_servidor]:
            self.comandos[nombre_servidor].remove(comando)
            self._guardar_comandos() # <--- IMPORTANTE: Guarda después de eliminar

    def eliminar_comandos_por_servidor(self, nombre_servidor):
        if nombre_servidor in self.comandos:
            del self.comandos[nombre_servidor]
            self._guardar_comandos() # <--- IMPORTANTE: Guarda después de eliminar por servidor

    def modificar(self, nombre_servidor, comando_original, comando_nuevo):
        if nombre_servidor not in self.comandos:
            raise Exception(f"Servidor '{nombre_servidor}' no encontrado.")

        if comando_original not in self.comandos[nombre_servidor]:
            raise Exception("Comando original no encontrado en el servidor.")

        index = self.comandos[nombre_servidor].index(comando_original)
        self.comandos[nombre_servidor][index] = comando_nuevo
        self._guardar_comandos()
        
    # --- MÉTODO CLAVE A AÑADIR O ASEGURAR QUE EXISTA ---
    def recargar_comandos(self):
        """Vuelve a cargar los comandos desde el archivo de persistencia."""
        self.comandos = self._cargar_comandos()
        print("DEBUG (CrudComandos): Comandos recargados desde el archivo.")