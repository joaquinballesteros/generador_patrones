import subprocess
import os

class CommandRunner:
    """Clase genérica para ejecutar comandos externos (compiladores, runners de tests)."""
    
    @staticmethod
    def run_command(command, cwd=None):
        """Ejecuta un comando en el sistema y devuelve el resultado."""
        try:
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                check=False # No lanza excepción si el código de retorno no es 0
            )
            return result
        except FileNotFoundError:
            return None # Señal de que el comando base (ej. 'javac') no existe

    def compile_java(self, config, base_path):
        """Compila el código Java usando 'javac'."""
        lang_config = config['languages']['java']
        source_path = os.path.join(base_path, lang_config['source_dir'])
        
        # Comando javac, compila todos los archivos de la carpeta fuente
        command = ["javac", os.path.join(source_path, f"*{lang_config['compile_extension']}")]
        
        result = self.run_command(command)
        if result and result.returncode == 0:
            print("✅ Java: Compilación Exitosa.")
            return True
        elif result is None:
            print("❌ Java: ERROR 'javac' no encontrado.")
        else:
            print(f"❌ Java: Fallo de Compilación. {result.stderr.splitlines()[0]}...")
        return False

    def execute_java_tests(self, config, base_path):
        """Ejecuta los tests de JUnit para Java."""
        lang_config = config['languages']['java']
        compiled_path = os.path.join(base_path, lang_config['source_dir'])
        test_path = os.path.join(base_path, lang_config['test_dir'])
        
        jar_path = lang_config['junit_runner_jar']
        if not os.path.exists(jar_path):
            print(f"❌ JUnit: JAR no encontrado en {jar_path}")
            return False

        # Usar ':' para separar rutas en el classpath (común en entornos de evaluación Linux/macOS)
        classpath = f"{compiled_path}:{test_path}" 

        command = [
            "java", "-jar", jar_path, 
            "--scan-classpath", "--classpath", classpath
        ]
        
        result = self.run_command(command)
        
        if result and result.returncode == 0 and "FAILURES: 0" in result.stdout:
            print("✅ Java: Tests de Comportamiento (JUnit) Superados.")
            return True
        else:
            print(f"❌ Java: Tests de Comportamiento (JUnit) Fallidos.")
            # Omitir salida detallada aquí por brevedad, pero en un entorno real es crucial.
            return False

    def execute_python_tests(self, config, base_path):
        """Ejecuta los tests de comportamiento de Python usando pytest."""
        lang_config = config['languages']['python']
        source_path = os.path.join(base_path, lang_config['source_dir'])
        
        # Ejecutar pytest en el directorio de código
        command = ["pytest", source_path]
        
        result = self.run_command(command)
        
        if result and result.returncode == 0:
            print("✅ Python: Tests de Comportamiento (Pytest) Superados.")
            return True
        else:
            print(f"❌ Python: Tests de Comportamiento (Pytest) Fallidos.")
            return False