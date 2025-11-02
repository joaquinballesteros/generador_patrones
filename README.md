# coevaluacion_formacion


## Design Pattern Benchmark Framework
This project is an extensible analysis framework designed to validate the implementation of design patterns (e.g., Strategy, Adapter, Singleton) in software projects. The tool is multi-language (supporting Python, Java) and uses a combination of static (AST) and dynamic analysis to generate quality metrics (like Cyclomatic Complexity and LOC) and conformance reports.

Its highly decoupled architecture allows a user to map their project's class names to the pattern's roles using a simple JSON mapping file. The tool takes a project (.zip) and a mapping file (.json) as input and generates a comprehensive set of reports (HTML, JSON, CSV) evaluating the project against the selected pattern's test suite.

### Key Features
- **Multi-Language:** Natively supports Python, and Java (both Maven and generic projects), using an extensible Handler architecture.
- **Multi-Pattern:** Configured for any design pattern (e.g., Strategy, Adapter, Singleton). The Builder and Registry architecture makes adding new patterns simple.
- **Quality Metrics:** Uses AST analysis (e.g., ast, javalang) to calculate key metrics: Lines of Code (LOC), Cyclomatic Complexity (CC), Class, Interface, and Method counts.
- **Structural Analysis:** Validates the pattern's static structure (e.g., ClassExistsTest, InterfaceContractTest, FieldTypeTest).
- **Behavioral Analysis:** (For Python) Executes dynamic conformance tests generated with Jinja2 to verify runtime behavior.
- **JSON-Based Configuration:** Projects remain unmodified. A JSON mapping file tells the benchmark which classes and methods fulfill each "role" of the pattern (e.g., "context": "ShoppingCart").
- **Flexible Reporting:** Generates detailed reports in HTML, JSON, CSV, and Markdown.

### Python dependencies
- pytest
- javalang
- Jinja2

### How to use it
1. Go to the Benchmark tool: `cd benchmark_tool/`
2. Execute the main entry point:
    `python main.py [-h] project_path mapping_file`

    - Inputs: 
      - The `project_path` is the path to the .zip project file to analyze.
      - The `mapping_file` is the path to the .json file that maps the roles of the pattern.
    - Outputs:
      - The `reports/` folder is generated with the results of executing the test suite. 
