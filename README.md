# HotelSync

API de gestion des chambres, disponibilités et réservations d'un hôtel,
avec synchronisation vers les agences de voyage en ligne (OTA).

## Démarrer en local

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
# Documentation interactive : http://localhost:8000/docs
```

## Organisation

- Branches : GitHub Flow (`main` toujours déployable, une branche par user story)
- Toute modification passe par une pull request relue, avec la CI verte
