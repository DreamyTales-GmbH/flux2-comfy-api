# Port 8188 auf Vast.ai öffnen

Der ComfyUI Server läuft bereits im Container auf Port 8188.
Um den Server von außen erreichbar zu machen, gibt es zwei Möglichkeiten:

## Option 1: Port über Vast.ai Dashboard öffnen (Empfohlen)

1. **Gehe zu deinem Vast.ai Dashboard**
   - https://cloud.vast.ai/

2. **Öffne deine laufende Instance**

3. **Klicke auf "Configure" oder "Ports"**

4. **Füge Port-Mapping hinzu:**
   - **Container Port:** `8188`
   - **Host Port:** `8188` (oder wähle einen freien Port, z.B. 8189, 8190)
   - **Protocol:** TCP

5. **Speichere die Änderungen**

6. **Warte bis der Port aktiv ist** (normalerweise sofort)

7. **Die externe URL wird im Dashboard angezeigt:**
   - Format: `http://<vast-ai-server-ip>:<host-port>`
   - Beispiel: `http://79.117.62.136:8188`

## Option 2: SSH Tunnel (Für temporären Zugriff)

Falls du schnell testen möchtest ohne Port im Dashboard zu öffnen:

```bash
# Auf deinem lokalen Rechner:
ssh -L 8188:localhost:8188 root@79.117.62.136

# Dann öffne im Browser:
# http://localhost:8188
```

## Option 3: Port direkt im Container prüfen/ändern

Falls du den Port direkt konfigurieren möchtest:

```bash
# Prüfe aktuellen Port
ss -tlnp | grep 8188

# Server läuft bereits auf 0.0.0.0:8188 ✅
# Keine Änderung nötig!
```

## Verfügbare URLs (nach Port-Öffnung im Dashboard)

- **Web-UI:** `http://<vast-ai-ip>:8188`
- **API Stats:** `http://<vast-ai-ip>:8188/system_stats`
- **API Prompt:** `http://<vast-ai-ip>:8188/prompt`
- **Bild anzeigen:** `http://<vast-ai-ip>:8188/view?filename=qwen_txt2img_00001_.png`

## Aktueller Status

- ✅ Server läuft
- ✅ Lauscht auf: `0.0.0.0:8188`
- ✅ Container IP: `172.17.0.2`
- ✅ Vast.ai Server IP: `79.117.62.136`
- ⚠️ Port-Mapping im Vast.ai Dashboard: Muss noch konfiguriert werden

## Test nach Konfiguration

```bash
# Von außen testen:
curl http://79.117.62.136:8188/system_stats

# Oder im Browser öffnen:
# http://79.117.62.136:8188
```

## Wichtige Hinweise

- **Port-Änderungen im Dashboard sind sofort aktiv**
- **Kein Container-Neustart nötig** - der Server läuft bereits korrekt
- **Firewall wird automatisch von Vast.ai verwaltet**
- **Port-Nummer kann im Dashboard angepasst werden**

