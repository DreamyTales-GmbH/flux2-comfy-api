# Port 8188 von außen erreichbar machen

Der ComfyUI Server läuft bereits im Docker Container auf Port 8188.
Um den Server von außen erreichbar zu machen, führe folgende Befehle **AUF DEM HOST-SYSTEM** aus:

## Option 1: Container mit Port-Mapping neu starten

```bash
# Container ID speichern
CONTAINER_ID=f02e8c11558b

# Container als Image speichern
docker commit $CONTAINER_ID qwen-api

# Container stoppen
docker stop $CONTAINER_ID

# Container mit Port-Mapping neu starten
docker run -d -p 8188:8188 --gpus all --name qwen-api qwen-api

# Server im Container starten (falls nicht automatisch)
docker exec -d qwen-api bash -c "cd /home/user/flux2-comfy-api/ComfyUI && python3 main.py --listen 0.0.0.0 --port 8188 --highvram --disable-auto-launch"
```

## Option 2: Firewall öffnen (falls Port bereits gemappt ist)

```bash
# Mit UFW
sudo ufw allow 8188/tcp

# ODER mit iptables
sudo iptables -A INPUT -p tcp --dport 8188 -j ACCEPT
sudo iptables-save
```

## Testen

Nach der Konfiguration teste von außen:

```bash
curl http://79.117.62.136:8188/system_stats
```

## Verfügbare URLs (nach Port-Öffnung)

- **Web-UI:** http://79.117.62.136:8188
- **API Stats:** http://79.117.62.136:8188/system_stats
- **API Prompt:** http://79.117.62.136:8188/prompt
- **Bild anzeigen:** http://79.117.62.136:8188/view?filename=qwen_txt2img_00001_.png

## Aktueller Status

- Server läuft: ✅
- Lauscht auf: 0.0.0.0:8188 ✅
- Container IP: 172.17.0.2
- Externe IP: 79.117.62.136
- Port-Mapping: ❌ Noch nicht konfiguriert

