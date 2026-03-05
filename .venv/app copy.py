from flask import Flask, request, render_template_string
from pulp import LpProblem, LpMaximize, LpVariable, LpStatus, value

app = Flask(__name__)

# Plantilla HTML con Bootstrap y paleta de rojos
template = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Optimización de Ventanas</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
    <style>
        body {
            background-color: #f8d7da; /* rojo claro */
        }
        .card-custom {
            max-width: 600px;
            margin: auto;
            background-color: #fff5f5;
            border: 2px solid #dc3545;
            border-radius: 10px;
        }
        .btn-custom {
            background-color: #dc3545;
            color: white;
        }
        .btn-custom:hover {
            background-color: #a71d2a;
            color: white;
        }
        h1, h2 {
            color: #a71d2a;
        }
    </style>
</head>
<body>
    <div class="container mt-4">
        <!-- Logo Universidad del Valle -->
        <div class="text-center mb-4">
            <img src="https://upload.wikimedia.org/wikipedia/commons/0/0d/Logo_univalle.png" 
                 alt="Logo Universidad del Valle" 
                 width="120">
        </div>

        <div class="card card-custom p-4 shadow">
            <h1 class="text-center">Optimización de Ventanas</h1>
            <p class="text-center">Configura los parámetros y ejecuta el modelo</p>
            
            <form method="post" action="/optimize">
                <div class="mb-3">
                    <label class="form-label">Ganancia por ventana de madera</label>
                    <select class="form-select" name="ganancia_madera">
                        <option value="60">60</option>
                    </select>
                </div>
                <div class="mb-3">
                    <label class="form-label">Ganancia por ventana de aluminio</label>
                    <select class="form-select" name="ganancia_aluminio">
                        <option value="30">30</option>
                    </select>
                </div>
                <div class="mb-3">
                    <label class="form-label">Máximo ventanas de madera (Empleado 1)</label>
                    <input type="number" class="form-control" name="max_madera" value="6">
                </div>
                <div class="mb-3">
                    <label class="form-label">Máximo ventanas de aluminio (Empleado 2)</label>
                    <input type="number" class="form-control" name="max_aluminio" value="4">
                </div>
                <div class="mb-3">
                    <label class="form-label">Capacidad de vidrio (Empleado 3)</label>
                    <input type="number" class="form-control" name="max_vidrio" value="48">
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
    # Capturar parámetros del formulario
    ganancia_madera = int(request.form["ganancia_madera"])
    ganancia_aluminio = int(request.form["ganancia_aluminio"])
    max_madera = int(request.form["max_madera"])
    max_aluminio = int(request.form["max_aluminio"])
    max_vidrio = int(request.form["max_vidrio"])

    # Definir modelo
    ventanas = LpProblem("Optimización_de_Ventanas", LpMaximize)
    x1 = LpVariable("Ventanas_Madera", lowBound=0)
    x2 = LpVariable("Ventanas_Aluminio", lowBound=0)

    # Función objetivo
    ventanas += ganancia_madera * x1 + ganancia_aluminio * x2, "Ganancia_Total"

    # Restricciones
    ventanas += x1 <= max_madera, "Empleado_1_Madera"
    ventanas += x2 <= max_aluminio, "Empleado_2_Aluminio"
    ventanas += 6*x1 + 8*x2 <= max_vidrio, "Empleado_3_Vidrio"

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