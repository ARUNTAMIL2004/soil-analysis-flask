from flask import Flask, request, jsonify, render_template
import numpy as np
from PIL import Image
import io
import mysql.connector
from tensorflow.keras.models import load_model

app = Flask(__name__)

# Load trained model
model = load_model("soil_model.h5")
print("MODEL INPUT SHAPE:", model.input_shape)

# Soil classes
class_names = ["Alluvial", "Black", "Clay", "Red"]

# Soil info
soil_info = {
    "Alluvial": {
        "description": "Highly fertile soil found near river basins.",
        "crops": "Rice, Wheat, Sugarcane",
        "districts": "Thanjavur, Trichy"
    },
    "Black": {
        "description": "Clayey soil with high moisture retention.",
        "crops": "Cotton, Soybean",
        "districts": "Coimbatore, Salem"
    },
    "Clay": {
        "description": "Heavy soil with poor drainage capacity.",
        "crops": "Paddy",
        "districts": "Nagapattinam"
    },
    "Red": {
        "description": "Iron rich soil with low nitrogen.",
        "crops": "Millets, Groundnut",
        "districts": "Vellore, Dharmapuri"
    }
}

# MySQL connection
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="soil_db"
    )

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        if "file" not in request.files:
            return jsonify({"error": "No image uploaded"}), 400

        file = request.files["file"]

        # Image preprocessing
        img = Image.open(io.BytesIO(file.read())).convert("RGB")
        img = img.resize((64, 64))
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=0)

        # Prediction
        prediction = model.predict(img_array)
        soil_type = class_names[np.argmax(prediction)]
        info = soil_info[soil_type]

        # Save to MySQL
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO soil_results (soil_type, description, crops, districts) VALUES (%s, %s, %s, %s)",
            (soil_type, info["description"], info["crops"], info["districts"])
        )
        db.commit()
        cursor.close()
        db.close()

        return jsonify({
            "soil_type": soil_type,
            "description": info["description"],
            "crops": info["crops"],
            "districts": info["districts"]
        })

    except Exception as e:
        print("ERROR:", e)   # 🔥 shows real issue in terminal
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run()

