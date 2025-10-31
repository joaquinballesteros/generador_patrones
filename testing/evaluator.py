import json
import os
import zipfile
from core.runner import CommandRunner
from core.structural_checker import StructuralChecker

CONFIG_PATH = "config/strategy_config.json"
SUBMISSION_ZIP = "submissions/student_submission.zip" # Archivo de ejemplo
EXTRACT_DIR = "temp_submission"

def load_config():
    """Carga el archivo de configuración JSON."""
    try:
        with open(CONFIG_PATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"ERROR: Archivo de configuración NO encontrado en {CONFIG_PATH}")
        return None

def descompress_submission(zip_path, extract_to):
    """Descomprime el ZIP del alumno y limpia la carpeta temporal."""
    print("--- FASE 1: Preparación ---")
    if os.path.exists(extract_to):
        # Aquí debería haber lógica para borrar la carpeta (os.rmdir/shutil.rmtree)
        pass 
        
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Asegúrate de que el código del alumno no tenga la carpeta 'temp_submission' en el ZIP
            zip_ref.extractall(extract_to) 
        print(f"✅ Descompresión exitosa en '{extract_to}'.")
        return True
    except FileNotFoundError:
        print(f"❌ ERROR: Archivo ZIP no encontrado en {zip_path}")
        return False

def run_evaluation(config):
    """Ejecuta la evaluación completa para cada lenguaje activo."""
    
    runner = CommandRunner()
    checker = StructuralChecker(config)
    
    languages_passed = {}

    # --- Evaluación JAVA ---
    if config['languages']['java']['active']:
        print("\n================== EVALUACIÓN JAVA ==================")
        compilation_ok = runner.compile_java(config, EXTRACT_DIR)
        
        if compilation_ok:
            structure_ok = checker.check_java_structure(EXTRACT_DIR)
            if structure_ok:
                tests_ok = runner.execute_java_tests(config, EXTRACT_DIR)
                languages_passed['java'] = tests_ok
            else:
                languages_passed['java'] = False
        else:
            languages_passed['java'] = False

    # --- Evaluación PYTHON ---
    if config['languages']['python']['active']:
        print("\n================== EVALUACIÓN PYTHON ==================")
        # En Python, el checker estructural también verifica la 'compilación' (importabilidad)
        structure_ok = checker.check_python_structure(EXTRACT_DIR)
        
        if structure_ok:
            tests_ok = runner.execute_python_tests(config, EXTRACT_DIR)
            languages_passed['python'] = tests_ok
        else:
            languages_passed['python'] = False
            
    # --- Resumen Final ---
    print("\n================== RESULTADO FINAL ==================")
    for lang, passed in languages_passed.items():
        print(f"- {lang.upper()}: {'APROBADO' if passed else 'FALLIDO'}")
        
if __name__ == "__main__":
    config = load_config()
    
    if config:
        # Asegúrate de que el path del JAR de JUnit sea correcto antes de ejecutar
        # if not os.path.exists(config['languages']['java']['junit_runner_jar']):
        #     print("ATENCIÓN: La ruta del JAR de JUnit en config.json es incorrecta.")
        #     # return
        
        if descompress_submission(SUBMISSION_ZIP, EXTRACT_DIR):
            run_evaluation(config)