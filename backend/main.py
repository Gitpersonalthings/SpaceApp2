from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import math

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Diccionario de densidades de población por región (personas/km²)
POPULATION_DENSITIES = {
    "ocean": 0,
    "desert": 1,
    "rural": 50,
    "suburban": 500,
    "urban": 5000,
    "megacity": 10000
}

def get_population_density(lat: float, lon: float):
    """Estima la densidad de población basada en coordenadas"""
    # Ciudades principales y sus densidades
    cities = [
        {"lat": 40.7128, "lon": -74.0060, "density": 10000, "radius": 50},  # Nueva York
        {"lat": 51.5074, "lon": -0.1278, "density": 5500, "radius": 40},    # Londres
        {"lat": 48.8566, "lon": 2.3522, "density": 21000, "radius": 30},     # París
        {"lat": 35.6762, "lon": 139.6503, "density": 6200, "radius": 60},    # Tokyo
        {"lat": -23.5505, "lon": -46.6333, "density": 7400, "radius": 40},   # São Paulo
        {"lat": 19.4326, "lon": -99.1332, "density": 6000, "radius": 35},    # Ciudad de México
    ]
    
    # Verificar si está cerca de una ciudad principal
    for city in cities:
        distance = math.sqrt((lat - city["lat"])**2 + (lon - city["lon"])**2) * 111  # km approx
        if distance < city["radius"]:
            return city["density"]
    
    # Verificar si es océano (simplificado)
    if abs(lat) > 60:  # Regiones polares
        return 1
    if (lon > 150 or lon < -120) and abs(lat) < 60:  # Pacífico
        return 0
    if (-70 < lon < 15) and (-60 < lat < 70):  # Atlántico
        if -10 < lon < 30 and -35 < lat < 37:  # Europa/África
            return 200
        return 0
    
    # Valor por defecto para tierra
    return 50

@app.get("/")
def root():
    return {"message": "API Working"}

@app.post("/calculate")
def calculate(diameter: float = 500, velocity: float = 20, latitude: float = 0, longitude: float = 0):
    """
    Cálculos basados en física real de impactos
    diameter: metros
    velocity: km/s
    latitude, longitude: coordenadas del impacto
    """
    # Constantes físicas
    DENSITY_ASTEROID = 3000  # kg/m³ (asteroide rocoso típico)
    JOULES_TO_MEGATONS = 4.184e15
    
    # Calcular masa del asteroide
    radius = diameter / 2
    volume = (4/3) * math.pi * radius**3
    mass = DENSITY_ASTEROID * volume
    
    # Energía cinética del impacto
    velocity_ms = velocity * 1000  # convertir a m/s
    energy_joules = 0.5 * mass * velocity_ms**2
    energy_megatons = energy_joules / JOULES_TO_MEGATONS
    
    # Diámetro del cráter (Scaling law de Holsapple-Schmidt)
    crater_diameter = 1.8 * diameter * (velocity/20)**0.44
    crater_diameter_km = crater_diameter / 1000
    
    # Radio de destrucción total (overpressure > 20 psi)
    total_destruction_km = 2.5 * energy_megatons**(1/3)
    
    # Radio de daño severo (overpressure > 5 psi)
    severe_damage_km = 5.0 * energy_megatons**(1/3)
    
    # Magnitud sísmica equivalente (Gutenberg-Richter)
    if energy_joules > 0:
        seismic_magnitude = 0.67 * math.log10(energy_joules) - 5.87
        seismic_magnitude = max(0, min(seismic_magnitude, 10))
    else:
        seismic_magnitude = 0
    
    # Altura de tsunami si impacta en océano
    population_density = get_population_density(latitude, longitude)
    is_ocean = population_density == 0
    tsunami_height = math.sqrt(energy_megatons) * 10 if is_ocean and energy_megatons > 100 else 0
    
    # Estimación de población afectada basada en ubicación real
    area_affected = math.pi * severe_damage_km**2
    population_affected = int(area_affected * population_density)
    
    return {
        "diameter": diameter,
        "velocity": velocity,
        "mass_kg": mass,
        "energy_megatons": round(energy_megatons, 2),
        "crater_km": round(crater_diameter_km, 2),
        "total_destruction_radius_km": round(total_destruction_km, 2),
        "severe_damage_radius_km": round(severe_damage_km, 2),
        "seismic_magnitude": round(seismic_magnitude, 1),
        "tsunami_potential_height_m": round(tsunami_height, 1) if tsunami_height > 0 else 0,
        "estimated_affected_population": population_affected,
        "location": {
            "latitude": latitude,
            "longitude": longitude,
            "is_ocean": is_ocean,
            "population_density": population_density
        },
        "comparison": {
            "hiroshima_bombs": round(energy_megatons / 0.015, 1),  # Hiroshima = 15 kilotons
            "tsar_bomba": round(energy_megatons / 50, 2),  # Tsar Bomba = 50 megatons
        }
    }

if __name__ == "__main__":
    print("🚀 Starting Asteroid Impact Simulator API...")
    print("📍 Server running at http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
