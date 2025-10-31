# coevaluacion_formacion


## Benchmark structure
benchmark_tool/
|
|-- main.py             # Orquestador: descomprime el .zip, detecta lenguaje, inicia el runner
|-- benchmark_runner.py # El "Contexto" principal
|
|-- handlers/
|   |-- __init__.py
|   |-- base_handler.py   # Define ABC LanguageHandler y TestResult
|   |-- java_handler.py   # Estrategia Concreta para Java
|   |-- python_handler.py # Estrategia Concreta para Python
|   |-- cpp_handler.py    # Estrategia Concreta para C++
|   +-- handler_factory.py # Decide qué handler usar (Factory Pattern)
|
|-- tests/
|   |-- __init__.py
|   |-- base_test.py      # Define ABC BenchmarkTest
|   +-- structural_tests.py # Clases: CompilationTest, ClassExistsTest, etc.
|   +-- behavioral_tests.py # Clases: UnitTestsPassTest, etc.
|
|-- suites/
|   |-- __init__.py
|   |-- strategy_pattern_suite.py # Función que devuelve una lista de tests
|                                 # [CompilationTest(), ClassExistsTest("IStrategy"), ...]
|
|-- reports/
|   +-- report_generator.py # Toma una lista de TestResults y crea un (JSON/HTML)
|
+-- project_zips/
    +-- my_project_java_v1.zip
    +-- my_project_python_v2.zip