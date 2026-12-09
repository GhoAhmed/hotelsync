"""HotelSync - point d'entrée de l'API."""
from fastapi import FastAPI

app = FastAPI(title="HotelSync", version="0.1.0")


@app.get("/health")
def health():
    """Sonde de santé utilisée par Kubernetes et le load balancer (US6) -- ."""
    return {"status": "ok"}