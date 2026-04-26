from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination
from pydantic import BaseModel

app = FastAPI()

# Autoriser le Frontend à communiquer avec le Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- CONFIGURATION DU RÉSEAU BAYÉSIEN ---
# Structure : [Fenêtre, Alarme, Nuit] influencent le [Risque]
model = DiscreteBayesianNetwork([
    ('Window', 'Risk'), 
    ('Alarm', 'Risk'),
    ('IsNight', 'Risk')
])

# Définition des probabilités de base (Prior probabilities)
cpd_window = TabularCPD(variable='Window', variable_card=2, values=[[0.8], [0.2]]) # 0: Fermé, 1: Ouvert
cpd_alarm = TabularCPD(variable='Alarm', variable_card=2, values=[[0.5], [0.5]])   # 0: OFF, 1: ON
cpd_night = TabularCPD(variable='IsNight', variable_card=2, values=[[0.7], [0.3]]) # 0: Jour, 1: Nuit

# Table de vérité bayésienne (Probabilités de risque combinées)
cpd_risk = TabularCPD(
    variable='Risk', variable_card=2,
    values=[
        # P(Risque=0) - Sécurité OK
        [0.99, 0.95, 0.80, 0.70, 0.90, 0.85, 0.40, 0.20],
        # P(Risque=1) - Danger !
        [0.01, 0.05, 0.20, 0.30, 0.10, 0.15, 0.60, 0.80]
    ],
    evidence=['Window', 'Alarm', 'IsNight'],
    evidence_card=[2, 2, 2]
)

model.add_cpds(cpd_window, cpd_alarm, cpd_night, cpd_risk)
infer = VariableElimination(model)

# Modèle de données pour la requête
class HouseState(BaseModel):
    window_open: bool
    alarm_on: bool
    is_night: bool

@app.post("/analyze")
async def analyze_security(state: HouseState):
    # Inférence mathématique
    result = infer.query(variables=['Risk'], evidence={
        'Window': int(state.window_open),
        'Alarm': int(state.alarm_on),
        'IsNight': int(state.is_night)
    })
    
    prob = float(result.values[1])
    
    return {
        "risk_percentage": round(prob * 100, 1),
        "status": "DANGER" if prob > 0.5 else "ATTENTION" if prob > 0.2 else "SÉCURISÉ",
        "message": "Pensez à fermer vos fenêtres ou activer l'alarme !" if prob > 0.3 else "Votre maison est bien protégée."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)