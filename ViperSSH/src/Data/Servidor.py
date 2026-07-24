import json
import ipaddress
from cryptography.fernet import Fernet

class ValidacionError(Exception):
    pass

class OperacionError(Exception):
    pass

CLAVE_SECRETA = b'y4E4zPlXVRQbz5u9azvQGphC2BMuCgTnDpyPge9EFL8='
fernet = Fernet(CLAVE_SECRETA)

class Servidor:
    def __init__(self, nombre, ipAdd, usuario, contrasenia, encriptar=True):
        self.nombre = nombre
        self.ipAdd = ipAdd
        self.usuario = usuario
        self.contrasenia = self.encriptar_contra(contrasenia) if encriptar else contrasenia

    def encriptar_contra(self, contrasenia):
        return fernet.encrypt(contrasenia.encode()).decode()

    @staticmethod
    def desencriptar_contra(contrasena_cifrada):
        return fernet.decrypt(contrasena_cifrada.encode()).decode()

    def to_dict(self):
        return {
            'nombre': self.nombre,
            'ipAdd': self.ipAdd,
            'usuario': self.usuario,
            'contrasenia': self.contrasenia
        }

    @staticmethod
    def from_dict(data):
        return Servidor(
            nombre=data['nombre'],
            ipAdd=data['ipAdd'],
            usuario=data['usuario'],
            contrasenia=data['contrasenia'],
            encriptar=False
        )

# --- INICIO DE CAMBIOS CRUCIALES PARA CrudServidores ---

class CrudServidores:
    def __init__(self, archivo='servidores.json'):
        self.archivo = archivo
        # Hemos eliminado self.servidores y self.cargar_servidores() de aquí.
        # Los datos se cargarán bajo demanda por _cargar_desde_archivo.

    def _cargar_desde_archivo(self):
        """Método interno para cargar todos los servidores desde el archivo JSON."""
        try:
            with open(self.archivo, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [Servidor.from_dict(s_dict) for s_dict in data]
        except FileNotFoundError:
            # print(f"ADVERTENCIA: Archivo '{self.archivo}' no encontrado. Creando uno nuevo.")
            return [] # Devuelve una lista vacía si el archivo no existe
        except json.JSONDecodeError:
            # print(f"ERROR: Archivo '{self.archivo}' mal formateado o vacío. Iniciando con lista vacía.")
            return [] # Devuelve una lista vacía si el archivo está vacío o corrupto
        except Exception as e:
            print(f"ERROR al cargar '{self.archivo}': {e}.")
            return []

    def _guardar_en_archivo(self, servidores):
        """Método interno para guardar toda la lista de servidores en el archivo JSON."""
        try:
            with open(self.archivo, 'w', encoding='utf-8') as f:
                json.dump([s.to_dict() for s in servidores], f, indent=4)
        except Exception as e:
            raise IOError(f"Error al guardar servidores en '{self.archivo}': {e}")

    def obtener_servidores(self):
        """Método público para obtener todos los servidores. SIEMPRE lee desde el archivo."""
        return self._cargar_desde_archivo() # <--- ¡Este es el cambio clave!

    def agregar_servidor(self, servidor):
        servidores = self._cargar_desde_archivo() # Carga los datos actuales
        self._validar_servidor(servidor, servidores) # Pasa la lista actual para validación
        servidores.append(servidor)
        self._guardar_en_archivo(servidores)

    def eliminar_servidor(self, index):
        servidores = self._cargar_desde_archivo() # Carga los datos actuales
        if 0 <= index < len(servidores):
            del servidores[index]
            self._guardar_en_archivo(servidores)
        else:
            raise OperacionError("Índice fuera de rango al eliminar")

    def modificar_servidor(self, index, nuevo_servidor):
        servidores = self._cargar_desde_archivo() # Carga los datos actuales
        if 0 <= index < len(servidores):
            # Pasa la lista actual y el índice que se está modificando para la validación
            self._validar_servidor(nuevo_servidor, servidores, index_actual=index)
            servidores[index] = nuevo_servidor
            self._guardar_en_archivo(servidores)
        else:
            raise OperacionError("Índice fuera de rango al modificar")

    # _validar_servidor modificado para manejar actualizaciones (comprobando contra otros servidores)
    def _validar_servidor(self, servidor_a_validar, lista_servidores_existente, index_actual=None):
        errores = []
        if not servidor_a_validar.nombre:
            errores.append("El nombre es obligatorio")
        if not servidor_a_validar.ipAdd:
            errores.append("La dirección IP es obligatoria")
        else:
            try:
                ipaddress.ip_address(servidor_a_validar.ipAdd)
            except ValueError:
                errores.append("La dirección IP no es válida")
        if not servidor_a_validar.usuario:
            errores.append("El usuario es obligatorio")
       
        for i, s_existente in enumerate(lista_servidores_existente):
            if i == index_actual: 
                continue
            if s_existente.nombre == servidor_a_validar.nombre:
                errores.append(f"Ya existe un servidor con el nombre '{servidor_a_validar.nombre}'")
            if s_existente.ipAdd == servidor_a_validar.ipAdd:
                errores.append(f"Ya existe un servidor con la dirección IP '{servidor_a_validar.ipAdd}'")

        if errores:
            raise ValidacionError("; ".join(errores))

# --- FIN DE CAMBIOS CRUCIALES PARA CrudServidores ---