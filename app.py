from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Reserva(db.Model):

    id = db.Column(db.Integer, primary_key=True)
    nombre_cliente = db.Column(db.String(100), nullable=False)
    telefono_cliente = db.Column(db.String(20), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    hora = db.Column(db.String(5), nullable=False)
    num_personas = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(20), default='pendiente')
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Reserva id={self.id}, cliente='{self.nombre_cliente}'>"

# --- Código para crear la base de datos ---
with app.app_context():
    db.create_all()

# --- Rutas de Flask ---
@app.route("/")
def hello_world():
    return "<p>¡Hola, mundo! El servidor del chatbot está en funcionamiento.</p>"

@app.route("/reservar", methods=["POST"])
def add_reserva():
    # Simulamos los datos que vendrían de un formulario o de la API de WhatsApp
    datos_reserva = request.get_json()
    
    nombre = datos_reserva.get("nombre")
    telefono = datos_reserva.get("telefono")
    # Convertir string a objeto de fecha
    fecha = datetime.strptime(datos_reserva.get("fecha"), "%Y-%m-%d").date() 
    hora = datos_reserva.get("hora")
    personas = datos_reserva.get("personas")

    # Validación básica de datos
    if not all([nombre, telefono, fecha, hora, personas]):
        return jsonify({"error": "Faltan datos para la reserva"}), 400

    try:
        # Creamos una nueva instancia del modelo Reserva
        nueva_reserva = Reserva(
            nombre_cliente=nombre,
            telefono_cliente=telefono,
            fecha=fecha,
            hora=hora,
            num_personas=personas,
            estado='confirmada'
        )
        
        # Agregamos la nueva reserva a la sesión de la base de datos
        db.session.add(nueva_reserva)
        # Guardamos los cambios en la base de datos
        db.session.commit()
        
        return jsonify({
            "status": "success",
            "message": "Reserva creada con éxito",
            "reserva_id": nueva_reserva.id
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
