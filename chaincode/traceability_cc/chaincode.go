package main

import (
	"encoding/json"
	"fmt"
	"time"

	"github.com/hyperledger/fabric-chaincode-go/shim"
	"github.com/hyperledger/fabric-contract-api-go/contractapi"
)

// Définit la structure de la donnée enregistrée
type TemperatureRecord struct {
	ProductID         string `json:"productID"`
	Timestamp         int64  `json:"timestamp"` 
	TemperatureValue  float64 `json:"temperatureValue"`
	SensorID          string `json:"sensorID"` 
	DigitalSignature  string `json:"digitalSignature"` 
	TxID              string `json:"txID"` 
}

// Définition du Smart Contract
type SmartContract struct {
	contractapi.Contract
}

// Enregistre une nouvelle donnée de température (avec vérification de signature)
func (s *SmartContract) RecordTemperature(ctx contractapi.TransactionContextInterface, dataJSON string) error {
	
	var record TemperatureRecord
	//Convertit la donnée brute reçue (JSON) en l'objet
	err := json.Unmarshal([]byte(dataJSON), &record)
	if err != nil {
		return fmt.Errorf("failed to unmarshal transaction data: %v", err)
	}

	// vérifier l'authenticité de la signature numérique du capteur.
	if !s.isValidSignature(record.SensorID, record.DigitalSignature, record) {
		return fmt.Errorf("signature verification failed for SensorID %s. Transaction rejected.", record.SensorID)
	}

	// Écrit la donnée validée (température, horodatage, signature vérifiée) dans le registre (Ledger) d'Hyperledger Fabric, la rendant immuable
	record.TxID = ctx.GetStub().GetTxID()

	//  Mettre à jour l'état (écriture sur le registre)
	compositeKey, _ := ctx.GetStub().CreateCompositeKey("tempRecord", []string{record.ProductID, fmt.Sprintf("%d", record.Timestamp)})
	
	recordBytes, err := json.Marshal(record)
	if err != nil {
		return err
	}
	
	return ctx.GetStub().PutState(compositeKey, recordBytes)
}

// Fonction utilitaire de vérification de signature (SIMULÉE pour la démo)
func (s *SmartContract) isValidSignature(sensorID string, signature string, record TemperatureRecord) bool {
    // EN PRODUCTION : VÉRIFIER LA SIGNATURE CRYPTOGRAPHIQUE AVEC LA CLÉ PUBLIQUE DU CAPTEUR
	
    // Pour la simulation : on accepte toute signature non vide d'un capteur "connu"
    if signature == "" {
        return false
    }
    // Simulation d'une vérification de signature réussie
    fmt.Printf("Signature validation logic executed successfully for sensor %s.\n", sensorID)
    return true 
}

//permet à un auditeur de récupérer l'historique complet, prouvant ainsi que la chaîne du froid n'a jamais été rompue.
func (s *SmartContract) QueryHistory(ctx contractapi.TransactionContextInterface, productID string) ([]*TemperatureRecord, error) {
	
	resultsIterator, err := ctx.GetStub().GetStateByPartialCompositeKey("tempRecord", []string{productID})
	if err != nil {
		return nil, err
	}
	defer resultsIterator.Close()

	var history []*TemperatureRecord
	
	for resultsIterator.HasNext() {
		queryResponse, err := resultsIterator.Next()
		if err != nil {
			return nil, err
		}

		var record TemperatureRecord
		err = json.Unmarshal(queryResponse.Value, &record)
		if err != nil {
			return nil, err
		}
		history = append(history, &record)
	}

	return history, nil
}

func main() {
	chaincode, err := contractapi.NewChaincode(&SmartContract{})
	if err != nil {
		fmt.Printf("Error creating traceability chaincode: %s", err.Error())
		return
	}

	if err := chaincode.Start(); err != nil {
		fmt.Printf("Error starting traceability chaincode: %s", err.Error())
	}
}