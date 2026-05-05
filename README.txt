2. Version
# Jarvis Mark 2 🤖

## Überblick
Flask-basiertes Webinterface zur Steuerung eines Arduino (LED + Sensoren).

## Komponenten
- Arduino + DHT11
- Flask Webserver
- Serielle Kommunikation (USB)

## Arduino flashen
1. Arduino IDE öffnen
2. Ordner `arduino/jarvis_controller`
3. Sketch `jarvis_controller.ino` hochladen

## Starten (lokal)
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py

Ornerübersicht
Jarvis_Mark2/
├── app.py
├── requirements.txt
├── README.md
├── arduino/
│   └── jarvis_controller/
│       └── jarvis_controller.ino
└── templates/
    └── index.html



1. Version
Ordnerübersicht:
Jarvis_Mark2/
├── app.py
├── requirements.txt
├── READ.ME
└── templates/
    └── index.html