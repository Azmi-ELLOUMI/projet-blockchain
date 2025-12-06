from flask import Flask, request, jsonify
 #Flask : Le corps principal de l'application web. 
 # request : Utilisé pour accéder aux données (JSON) envoyées dans les requêtes POST. 
 # jsonify : Utilisé pour renvoyer des réponses au format JSON standard.
import json
import time
import hashlib
# Importation simulée du SDK Fabric (remplacer par le SDK réel en production)

app = Flask(__name__)
#Créer une empreinte unique (un hash) des données brutes de la transaction.
def generate_payload_hash(data):
    """Génère le hash de la charge utile pour la signature."""
    payload = f"{data['productID']}-{data['timestamp']}-{data['temperatureValue']}-{data['sensorID']}"
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()
#Simuler l'action de la clé privée du capteur.
def simulate_sign(payload_hash, sensor_id):
    """Simule la signature numérique basée sur l'ID du capteur."""
    # En réalité, ceci impliquerait un chiffrement asymétrique (clé privée)
    
    # Simulation: La signature est l'hash combiné avec un secret lié à l'appareil.
    secret_marker = "VALID-IOT-KEY"
    simulated_signature = hashlib.sha256(f"{payload_hash}{sensor_id}{secret_marker}".encode('utf-8')).hexdigest()
    
    return simulated_signature



@app.route('/api/v1/sensor/record', methods=['POST'])
#Définit l'URL pour recevoir les nouvelles données de température (via la méthode HTTP POST).
def record_temperature_data():
    """ Simule l'envoi de données signées par un capteur. """
    try:
        raw_data = request.json
        
        # 1. Préparation de la Transaction
        temperature_data = {
            "productID": raw_data.get('productID'),
            "timestamp": int(time.time() * 1000), # Horodatage du capteur
            "temperatureValue": raw_data.get('temperatureValue'),
            "sensorID": raw_data.get('sensorID'),
        }

        # 2. Signature Numérique (Authentification)
        payload_hash = generate_payload_hash(temperature_data)
        digital_signature = simulate_sign(payload_hash, temperature_data['sensorID'])

        # 3. Création de l'objet final à envoyer au Chaincode
        final_record = temperature_data
        final_record['digitalSignature'] = digital_signature
        
        # 4. Appel au Chaincode (SIMULATION)
        # Remplacez ceci par l'appel réel au SDK Fabric: 
        # sdk.submit_transaction('mychannel', 'traceabilityCC', 'RecordTemperature', json.dumps(final_record))

        print("\n--- APPEL AU CHAINCODE SIMULÉ (recordTemperature) ---")
        print(f"Donnée envoyée au Chaincode pour validation de signature: {json.dumps(final_record, indent=2)}")
        print("----------------------------------------------------\n")
        
        return jsonify({"status": "SUCCESS", "message": "Transaction submitted for endorsement (Signature check ongoing in Chaincode)."}), 202

    except Exception as e:
        return jsonify({"status": "ERROR", "message": str(e)}), 400

# ===================================================================================
# B. POINT DE TERMINAISON DE L'AUDITEUR (Consultation d'historique)
# ===================================================================================

@app.route('/api/v1/auditor/history/<product_id>', methods=['GET'])
def query_product_history(product_id):
    """ Permet à l'auditeur de consulter l'historique complet du produit. """
    
    # 1. Appel au Chaincode (SIMULATION)
    # Remplacez ceci par l'appel réel au SDK Fabric: 
    # history_data = sdk.evaluate_transaction('mychannel', 'traceabilityCC', 'QueryHistory', product_id)

    # Simulation d'une réponse (pour démonstration sans Fabric actif)
    simulated_history = [
        {"productID": product_id, "temperatureValue": 4.5, "timestamp": 1678886400000, "sensorID": "S_4321", "signature": "verified", "txID": "tx_a7b8c9"},
        {"productID": product_id, "temperatureValue": 5.1, "timestamp": 1678886500000, "sensorID": "S_4321", "signature": "verified", "txID": "tx_d1e2f3"},
    ]

    return jsonify({"productID": product_id, "history": simulated_history}), 200

# ===================================================================================
# Lancement de l'API
# ===================================================================================

if __name__ == '__main__':
    print("Micro-API Client démarrée sur http://127.0.0.1:8080")
    print("Utilisez POST /api/v1/sensor/record pour l'envoi de données.")
    print("Utilisez GET /api/v1/auditor/history/{id} pour la consultation.")
    app.run(debug=True, port=8080)