from pulp import LpProblem, LpMaximize, LpVariable, LpStatus, LpStatusOptimal, value
from flask import Flask, render_template, request

# Modelo de Programación Matemática - Optimización de Ventanas
# Variables de decisión:
# X1 = cantidad de ventanas con marco de madera
# X2 = cantidad de ventanas con marco de aluminio

# Función objetivo: Maximizar ganancia
# Z = 60*X1 + 30*X2

# Restricciones (desigualdades):
# Empleado 1 (marco de madera): X1 <= 6
# Empleado 2 (marco de aluminio): X2 <= 4
# Empleado 3 (vidrio): 6*X1 + 8*X2 <= 48
# No negatividad: X1 >= 0, X2 >= 0


app=Flask(__name__)

@app.route('/')
def home():
        
        return ''' 

<h1> ¡Bienvenido a la aplicación de optimización de ventanas! </h1>

<ul>

    <li><a href="optimize?a=&b=12"> Ruta de optimización </a>  </li>

</ul>

'''




@app.route("/optimize", methods=["GET","POST"])
def modelo():
   if request.method == "POST": 
    if request.form.get("madera") and request.form.get("aluminio"): 
        madera=float(request.form.get("madera"))
        aluminio=float(request.form.get("aluminio"))    
        #modelación con pulp
        ventanas=LpProblem("Optimización_de_Ventanas", LpMaximize)
        x1=LpVariable("ventanas de madera",0) # cantidad de ventanas con marco de madera
        x2=LpVariable("ventanas de aluminio",0)  # cantidad de ventanas con marco de aluminio

        ventanas+=60*x1 +30*x2, "Ganancia total"
        ventanas+=x1 <= 6, "Empleado 1 (marco de madera)"
        ventanas+=x2 <= 4, "Empleado 2 (marco de aluminio)"
        ventanas+=6*x1 + 8*x2 <= 48, "Empleado 3 (vidrio)"
        ventanas.solve()
        #return f"{x1.varValue}, {x2.varValue}, {value(ventanas.objective)}, {LpStatus[ventanas.status]}"
        #return (f"X1 (Ventanas con marco de madera): {x1.varValue}"  f"X2 (Ventanas con marco de aluminio): {x2.varValue}"  f"Ganancia máxima: {value(ventanas.objective)}" f"Estado de la solución: {LpStatus[ventanas.status]}"  )
    return render_template("optimize.html", x1=x1.varValue, x2=x2.varValue, ganancia=value(ventanas.objective), estado=LpStatus[ventanas.status])
if __name__ == '__main__':    app.run(debug=True)
