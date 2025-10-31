from pathlib import Path
import zipfile
import shutil

from .handlers.handler_factory import HandlerFactory
from .tests.base_test import BenchmarkTest
from .handlers.base_handler import TestResult


class BenchmarkRunner:
    
    def __init__(self):
        self.handler_factory = HandlerFactory()
        self.results = []

    def run_suite(self, 
                  project_zip_path: Path, 
                  test_suite: list[BenchmarkTest]):
        
        project_path = Path('tmp', project_zip_path.stem)
        print(f"--- Starting Benchmark for {project_zip_path.name} ---")
        print(f"⚙️ Extracting {project_zip_path} ...")
        success = unzip_file(project_zip_path, project_path)
        if not success:
            self.results.append(TestResult("Decompression", False, "Failed to unzip project"))
            return self.results
        
        try:
            # 2. Obtener la Estrategia de Lenguaje (Patrón Fábrica)
            handler = self.handler_factory.get_handler(project_path)

            # 3. Preparar el entorno (usando la estrategia)
            print(f"⚙️ Setting up environment (if needed) for {project_path}...")
            setup_result = handler.setup_environment(project_path)
            self.results.append(setup_result)
            if not setup_result.success:
                print("❌ Error in setup, aborting tests.")
                return

            # 4. Ejecutar cada Estrategia de Prueba (Patrón Estrategia)
            print(f"🚀 Running test suite...")
            for i, test in enumerate(test_suite, 1):
                # Aquí, el Runner (Contexto) pasa el Handler (Estrategia)
                # a la Prueba (¡otra Estrategia!).
                print(f"Test {i}: ⚙️ Executing {test.name}...")
                result = test.execute(project_path, handler)
                self.results.append(result)
        
        except Exception as e:
            self.results.append(TestResult("Generic error", False, str(e)))

        print(f'➡️ Test suite completed.')
        print(f"⚙️ Cleaning up temporary files in {project_path}...")
        remove_directory_recursively(project_path)
        print("--- Benchmark Finalizado ---")
        return self.results
    

def unzip_file(zip_file_path: str, 
               destination_directory: str = None, 
               password: str = None) -> bool:
    """
    Unzips a ZIP archive to a specified directory.

    :param zip_file_path: Path to the ZIP file (string or Path object).
    :param destination_directory: Directory where content will be extracted 
                                  (string or Path object). Defaults to the current working directory.
    :param password: Password for encrypted files (string or bytes).
    :return: True if the decompression was successful, False otherwise.
    """
    
    # 1. Convert paths to Path objects for consistent handling
    zip_path = Path(zip_file_path)

    if destination_directory is None:
        # Use the current working directory if no destination is specified
        dest_path = Path.cwd() 
    else:
        dest_path = Path(destination_directory)
    
    # 2. Create the destination directory if it doesn't exist
    # 'parents=True' creates any necessary parent directories.
    # 'exist_ok=True' prevents an error if the directory already exists.
    dest_path.mkdir(parents=True, exist_ok=True)
    
    # 3. Encode password if it's a string
    pwd_bytes = password.encode('utf-8') if isinstance(password, str) else password

    try:
        # Open the ZIP file in read mode ('r')
        with zipfile.ZipFile(zip_path, 'r') as zip_archive:
            # Extract all files. 'path' accepts a Path object.
            zip_archive.extractall(path=dest_path, pwd=pwd_bytes)
            print(f"  ✅ Success: '{zip_path.name}' has been unzipped to '{dest_path}'")
            return True

    except FileNotFoundError:
        print(f"  ❌ Error: ZIP file not found at: '{zip_path}'")
        return False
    except zipfile.BadZipFile:
        print(f"  ❌ Error: The file '{zip_path.name}' is not a valid or is a corrupted ZIP file.")
        return False
    except RuntimeError as e:
        if 'Bad password' in str(e):
            print("  ❌ Error: Incorrect password for the encrypted file.")
        else:
            print(f"  ❌ Runtime Error occurred: {e}")
        return False
    except Exception as e:
        print(f"  ❌ An unexpected error occurred during decompression: {e}")
        return False


def remove_directory_recursively(path_to_remove: str | Path):
    """
    Removes a directory and all its contents recursively.
    If the path is a file, use Path.unlink() instead.
    
    :param path_to_remove: The path (directory) to remove.
    """
    target_path = Path(path_to_remove)
    
    # Safety check: Ensure the path exists before attempting to remove it
    if not target_path.exists():
        return

    try:
        if target_path.is_dir():
            # Use shutil.rmtree() for directories and all contents
            shutil.rmtree(target_path)
            print(f"  ✅ Successfully removed directory and contents: {target_path}")
        elif target_path.is_file():
            # Use Path.unlink() for files
            target_path.unlink()
            print(f"  ✅ Successfully removed file: {target_path}")
        else:
            print(f"  ⚠️ Path exists but is neither a file nor a directory: {target_path}")

    except OSError as e:
        # Catch permissions errors or other OS-level issues
        print(f"  ❌ Error removing path {target_path}: {e}")