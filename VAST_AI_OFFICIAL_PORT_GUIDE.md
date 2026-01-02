# Port 8188 auf Vast.ai öffnen - Offizielle Anleitung

Basierend auf der offiziellen Vast.ai Dokumentation: https://docs.vast.ai/networking

## Methode 1: Docker-Optionen beim Bearbeiten der Instance (Empfohlen)

### Schritt 1: Instance bearbeiten
1. Gehe zu deinem Vast.ai Dashboard
2. Öffne deine Instance (ID: 29431564)
3. Klicke auf das **"Bearbeiten" Symbol (Stift)** deiner Instance
4. Scrolle zu **"Docker-Optionen"** oder **"Docker Options"**

### Schritt 2: Port-Mapping hinzufügen

**Option A: Zufälliger externer Port (automatisch zugewiesen)**
```
-p 8188:8188
```
- Vast.ai weist automatisch einen externen Port aus deinem Port-Range zu
- Port kann sich bei Neustart ändern

**Option B: Fester externer Port (empfohlen)**
```
-p 70000:8188
```
- Verwendet Port 70000 als externen Port (Ports > 70000 sind fest)
- Port bleibt konstant auch nach Neustart
- Server erreichbar unter: `http://79.117.62.136:70000`

**Option C: Port aus deinem Range (52121-52197)**
```
-p 52122:8188
```
- Verwendet Port 52122 als externen Port
- Muss frei sein in deinem Port-Range

### Schritt 3: Instance neu starten
1. **Speichere** die Änderungen
2. **Starte die Instance neu**, damit die neuen Einstellungen wirksam werden

### Schritt 4: Externen Port ermitteln
1. Klicke auf **"IP Port Info"** (i-Symbol) deiner Instance
2. Suche nach dem Eintrag:
   ```
   79.117.62.136:<Externer_Port> -> 8188/tcp
   ```
3. Notiere dir den externen Port

## Methode 2: Über "IP Port Info" Button

1. Gehe zu deiner Instance im Dashboard
2. Klicke auf **"IP Port Info"** Button oben in der Instanzübersicht
3. Suche nach bereits geöffneten Ports oder füge einen neuen hinzu

## Aktuelle Port-Info

- **Instance IP:** 79.117.62.136
- **Port Range:** 52121-52197
- **Container Port:** 8188 (Server läuft bereits ✅)
- **Empfohlener externer Port:** 52122 (aus deinem Range) oder 70000 (fest)

## Externe URL (nach Konfiguration)

Nach dem Hinzufügen von `-p 52122:8188` oder `-p 70000:8188`:

- **Web-UI:** `http://79.117.62.136:52122` (oder `:70000`)
- **API Stats:** `http://79.117.62.136:52122/system_stats`
- **API Prompt:** `http://79.117.62.136:52122/prompt`

## Wichtige Hinweise

1. **Instance muss neu gestartet werden** nach Änderung der Docker-Optionen
2. **Ports > 70000 bleiben fest** auch nach Neustart
3. **Ports < 70000 können sich ändern** bei Neustart
4. **Container Port 8188** muss in den Docker-Optionen gemappt werden

## Schritt-für-Schritt (Empfohlen)

1. ✅ Gehe zu Instance → Bearbeiten (Stift-Symbol)
2. ✅ Füge zu Docker-Optionen hinzu: `-p 70000:8188`
3. ✅ Speichere und starte Instance neu
4. ✅ Klicke auf "IP Port Info"
5. ✅ Prüfe: `79.117.62.136:70000 -> 8188/tcp`
6. ✅ Zugriff: `http://79.117.62.136:70000`

## Alternative: Port aus deinem Range

Wenn du einen Port aus deinem Range (52121-52197) verwenden möchtest:

1. ✅ Füge zu Docker-Optionen hinzu: `-p 52122:8188`
2. ✅ Speichere und starte neu
3. ✅ Prüfe in "IP Port Info"
4. ✅ Zugriff: `http://79.117.62.136:52122`

## Test nach Konfiguration

```bash
# Teste externe Erreichbarkeit
curl http://79.117.62.136:70000/system_stats

# Oder im Browser
# http://79.117.62.136:70000
```

## Referenz

- Offizielle Dokumentation: https://docs.vast.ai/networking
- Instance muss neu gestartet werden nach Port-Änderung
- Port > 70000 = fester Port (empfohlen für Produktion)

