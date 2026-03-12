from flask import Flask, request, render_template_string
from pulp import LpProblem, LpMaximize, LpVariable, LpStatus, value

app = Flask(__name__)

# Plantilla HTML con formulario para ingresar SOLO las utilidades
template = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Optimización de Ventanas</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    <style>
        body { background-color: #f8d7da; }
        .card-custom {
            max-width: 600px;
            margin: auto;
            background-color: #fff5f5;
            border: 2px solid #dc3545;
            border-radius: 10px;
        }
        .btn-custom { background-color: #dc3545; color: white; }
        .btn-custom:hover { background-color: #a71d2a; color: white; }
        h1, h2 { color: #a71d2a; }
    </style>
</head>

<!-- Barra animada superior -->
<div class="barra-animada">
  <div class="contenido">
    <img src="{{ url_for('static', filename='univalle.jpg') }}" 
         alt="Logo Universidad del Valle" width="40" height="40" class="me-2 rounded shadow-sm">
    <span>Universidad del Valle</span>
  </div>
  
</div>

<style>
  .barra-animada {
    position: relative;
    width: 100%;
    overflow: hidden;          /* oculta lo que se sale */
    background-color: #dc3545; /* rojo institucional */
    color: white;
    font-weight: bold;
    padding: 10px 0;
  }

  .barra-animada .contenido {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    white-space: nowrap;       /* evita saltos de línea */
    animation: mover 12s linear infinite; /* velocidad y repetición */
  }

  @keyframes mover {
    0%   { transform: translateX(100%); }
    100% { transform: translateX(-100%); }
  }
</style>
<body>
    <div class="container mt-4">
        <!-- Logo Universidad del Valle -->
        
        <div class="text-center mb-4">
            <img src="{{ url_for('static', filename='univalle.jpg') }}" 
                 alt="Logo Universidad del Valle" width="120" class="shadow-lg rounded">
        </div>

        <div class="card card-custom shadow-lg p-4">
            <h1 class="text-center">Optimización de Ventanas</h1>
            <p class="text-center">Ingresa las utilidades y ejecuta el modelo</p>
            
            <form method="post" action="/optimize">
                <div class="mb-3">
                    <label class="form-label">Ganancia por ventana de madera</label>
                    <input type="number" class="form-control" name="ganancia_madera" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">Ganancia por ventana de aluminio</label>
                    <input type="number" class="form-control" name="ganancia_aluminio" required>
                </div>
                <button type="submit" class="btn btn-custom w-100">Optimizar</button>
            </form>
            
            {% if resultado %}
            <div class="mt-4">
                <h2 class="text-center">Resultados</h2>
                <ul class="list-group">
                    <li class="list-group-item">X1 (Ventanas de madera): {{ resultado['x1'] }}</li>
                    <li class="list-group-item">X2 (Ventanas de aluminio): {{ resultado['x2'] }}</li>
                    <li class="list-group-item">Ganancia máxima: ${{ resultado['ganancia'] }}</li>
                    <li class="list-group-item">Estado: {{ resultado['estado'] }}</li>
                </ul>
            </div>
            {% endif %}
        </div>
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(template)

@app.route("/optimize", methods=["POST"])
def modelo():
    # Capturar SOLO las utilidades desde el formulario
    ganancia_madera = int(request.form["ganancia_madera"])
    ganancia_aluminio = int(request.form["ganancia_aluminio"])

    # Definir modelo con restricciones fijas
    ventanas = LpProblem("Optimización_de_Ventanas", LpMaximize)
    x1 = LpVariable("Ventanas_Madera", lowBound=0)
    x2 = LpVariable("Ventanas_Aluminio", lowBound=0)

    # Función objetivo con utilidades ingresadas
    ventanas += ganancia_madera * x1 + ganancia_aluminio * x2, "Ganancia_Total"

    # Restricciones fijas
    ventanas += x1 <= 6, "Empleado_1_Madera"
    ventanas += x2 <= 4, "Empleado_2_Aluminio"
    ventanas += 6*x1 + 8*x2 <= 48, "Empleado_3_Vidrio"

    # Resolver
    ventanas.solve()

    resultado = {
        "x1": round(x1.varValue, 2),
        "x2": round(x2.varValue, 2),
        "ganancia": round(value(ventanas.objective), 2),
        "estado": LpStatus[ventanas.status]
    }

    return render_template_string(template, resultado=resultado)

if __name__ == "__main__":
    app.run(debug=True)