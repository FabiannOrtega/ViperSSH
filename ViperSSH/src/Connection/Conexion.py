import paramiko

# Con esta funcion ejecutamos el comando en el servidor seleccionado
def Conexion(ip, usuario, contrasena, comando):
    """
    Establece una conexión SSH, ejecuta un comando, y cierra la conexión.
    Retorna (True, salida) si tiene éxito o (False, mensaje_error) si falla.
    """
    # Usamos SSHClient como context manager para asegurar que client.close() se llame
    with paramiko.SSHClient() as client:
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            # Se conecta al servidor. Se recomienda un timeout de 5-10 segundos para la conexión.
            client.connect(ip, username=usuario, password=contrasena, timeout=5)
            
            # Se ejecuta el comando. El timeout aquí es para la sesión y lectura inicial.
            stdin, stdout, stderr = client.exec_command(comando, timeout=5)

            # Se lee la salida y el error del comando ejecutado
            salida = stdout.read().decode().strip() # .strip() para limpiar espacios/saltos de línea
            error = stderr.read().decode().strip()

            # Si hay error en stderr, devuelve el error y False
            if error:
                 # Añadir el comando para contexto de error
                 return False, f"Comando: '{comando}'\n✖✖✖✖✖✖✖✖✖✖✖✖ Error de ejecución ✖✖✖✖✖✖✖✖✖✖✖✖ ☠: {error}"
            
            # Si tiene éxito, devuelve la salida
            return True, f"Comando: '{comando}'\n▼Respuesta▼:\n{salida}"
        
        except paramiko.AuthenticationException:
            return False, "Error de autenticación: Usuario o contraseña incorrectos.☹"
        except paramiko.SSHException as e:
            return False, f"Error SSH: Problema al establecer la sesión SSH o ejecutar el comando.⚠\n{str(e)}"
        except TimeoutError:
             return False, "Error de Timeout: El servidor no respondió a tiempo⌚."
        except Exception as e:
            # Captura cualquier otro error (e.g., errores de socket, etc.)
            return False, f"Error de conexión general: {str(e)}"
    
# El 'with paramiko.SSHClient() as client:' maneja automáticamente client.close() al salir del bloque.