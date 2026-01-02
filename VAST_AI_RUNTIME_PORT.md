# Port bei laufender Vast.ai Instance öffnen (OHNE Neustart)

Es gibt mehrere Möglichkeiten, den Port 8188 bei einer bereits laufenden Instance zu öffnen:

## ✅ Methode 1: Cloudflare Tunnel über Instance Portal (Empfohlen - Kein Neustart!)

Diese Methode funktioniert **sofort ohne Neustart**:

### Schritte:

1. **Öffne das Instance Portal:**
   - Gehe zu deiner Instance im Vast.ai Dashboard
   - Klicke auf den **"Open"** Button (öffnet das Instance Portal)

2. **Erstelle einen Tunnel:**
   - Im Instance Portal gehe zum Tab **"Tunnels"**
   - Gib die lokale URL ein: `http://localhost:8188`
   - Klicke auf **"Create New Tunnel"**

3. **Erhalte die externe URL:**
   - Nach kurzer Zeit erhältst du eine URL im Format:
     `https://[zufällige-wörter].trycloudflare.com`
   - Diese URL ist von außen erreichbar!

### Vorteile:
- ✅ **Kein Neustart nötig**
- ✅ **Funktioniert sofort**
- ✅ **HTTPS automatisch**
- ✅ **Server läuft weiter**

### Nachteile:
- ⚠️ Zusätzliche Latenz (Cloudflare Proxy)
- ⚠️ URL ändert sich bei Neustart

---

## ✅ Methode 2: SSH Tunnel (Sofort verfügbar)

Diese Methode funktioniert **sofort ohne Neustart**:

### Schritte:

**Auf deinem lokalen Rechner:**

```bash
ssh -p 52126 root@79.117.62.136 -L 8188:localhost:8188
```

**Dann im Browser:**
```
http://localhost:8188
```

### Vorteile:
- ✅ **Kein Neustart nötig**
- ✅ **Funktioniert sofort**
- ✅ **Keine Latenz**
- ✅ **Server läuft weiter**

### Nachteile:
- ⚠️ SSH-Verbindung muss offen bleiben
- ⚠️ Nur von lokalem Rechner aus erreichbar

---

## ⚠️ Methode 3: Docker-Optionen ändern (Erfordert Neustart)

Diese Methode **erfordert einen Neustart** der Instance:

### Schritte:

1. Gehe zu Instance → **"Bearbeiten"** (Stift-Symbol)
2. Füge zu Docker-Optionen hinzu: `-p 70000:8188`
3. **Speichere und starte Instance NEU**
4. Klicke auf **"IP Port Info"** um Port zu sehen

### Vorteile:
- ✅ **Fester Port** (bei Port > 70000)
- ✅ **Direkter Zugriff** (keine Tunnels)
- ✅ **Von überall erreichbar**

### Nachteile:
- ❌ **Neustart erforderlich**
- ❌ **Server muss neu gestartet werden**

---

## 🎯 Empfehlung für laufende Instance:

**Für sofortigen Zugriff:** 
→ **Methode 1: Cloudflare Tunnel** (Instance Portal)

**Für temporären Zugriff:**
→ **Methode 2: SSH Tunnel**

**Für dauerhaften Zugriff:**
→ **Methode 3: Docker-Optionen** (mit Neustart)

---

## Quick Start (Cloudflare Tunnel):

1. Klicke auf **"Open"** in deiner Instance
2. Tab **"Tunnels"**
3. URL eingeben: `http://localhost:8188`
4. **"Create New Tunnel"** klicken
5. Fertig! URL wird angezeigt

**Kein Neustart nötig! 🎉**

---

## Referenz

- Instance Portal: https://docs.vast.ai/documentation/instances/connect/instance-portal
- SSH Tunneling: https://docs.vast.ai/instances/sshscp

