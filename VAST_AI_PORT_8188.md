# Port 8188 für Qwen-Image-Edit API auf Vast.ai öffnen

## Deine Vast.ai Konfiguration

- **Instance IP:** 79.117.62.136
- **Port Range:** 52121-52197
- **Container Port (Server läuft auf):** 8188
- **Instance ID:** 29431564

## Bereits geöffnete Ports

- `52180` → `1111/tcp`
- `52126` → `22/tcp` (SSH)
- `52179` → `52179/tcp`
- `52197` → `6006/tcp`
- `52121` → `8080/tcp`
- `52171` → `8384/tcp`

## Port-Mapping hinzufügen

### Im Vast.ai Dashboard:

1. **Öffne deine Instance** (ID: 29431564)

2. **Gehe zu "Ports" oder "Networking" Tab**

3. **Klicke auf "Add Port" oder "Add Port Mapping"**

4. **Füge folgende Konfiguration hinzu:**
   ```
   Container Port: 8188
   Host Port: 52122  (oder einen anderen freien Port aus 52122-52178, 52181-52196)
   Protocol: TCP
   ```

5. **Speichere die Änderungen**

6. **Warte kurz bis Port aktiv ist** (normalerweise sofort)

## Verfügbare freie Host-Ports (Empfehlung)

Empfohlen: **52122** (direkt nach 52121)

Weitere freie Ports:
- 52122, 52123, 52124, 52125
- 52127-52170
- 52172-52178
- 52181-52196

## Externe URLs (nach Konfiguration)

**Wenn Host Port 52122 gewählt wird:**

- **Web-UI:** `http://79.117.62.136:52122`
- **API Stats:** `http://79.117.62.136:52122/system_stats`
- **API Prompt:** `http://79.117.62.136:52122/prompt`
- **Bild anzeigen:** `http://79.117.62.136:52122/view?filename=qwen_txt2img_00001_.png`

## Alternative: SSH Tunnel (Temporär)

Falls du schnell testen möchtest ohne Port-Mapping:

```bash
# Auf deinem lokalen Rechner:
ssh -p 52126 root@79.117.62.136 -L 8188:localhost:8188

# Dann im Browser:
# http://localhost:8188
```

## Test nach Konfiguration

```bash
# Von außen testen:
curl http://79.117.62.136:52122/system_stats

# Oder im Browser öffnen:
# http://79.117.62.136:52122
```

## Aktueller Server-Status

- ✅ Server läuft auf Container Port 8188
- ✅ Lauscht auf: `0.0.0.0:8188`
- ⚠️ Port-Mapping im Vast.ai Dashboard: Muss noch hinzugefügt werden

## Zusammenfassung

**Container Port:** 8188 (läuft bereits)  
**Host Port:** 52122 (im Dashboard hinzufügen)  
**Externe URL:** http://79.117.62.136:52122

