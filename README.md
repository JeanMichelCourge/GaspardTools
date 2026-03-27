# 🎙️ faster-whisper transcripteur FR 

> transcription en **temps réel** en français direct dans ton big terminal

---


## c'est quoi ce truc 🤔

Mon petit Gaspard : tu as toujours voulu suivre une réunion mais Fireflies est interdit chez toi ? Tu veux pas utiliser de remote AI pcq ton M&A deal va leak et tu passeras jamais senior ? Valide ta période d'essai en faisant tout en local !

ton micro parle, le script écoute, whisper transcrit, le texte pop dans ton terminal ET dans un `.txt` — tout ça en local, zéro cloud, zéro abonnement, zéro vie privée vendue. Certifié no noob no arnak

## installation  ⚡

```bash
pip install faster-whisper sounddevice numpy
```

voilà t'as tout. J'espère que je te fais pas install numpy pour la première fois quand-même  

---

## utilisation 🚀

```bash
python main.py
```

parle dans ton micro → le texte apparaît → profit

`Ctrl+C` pour arrêter et fermer le fichier proprement 

---

## config 🛠️

| variable | défaut | c'est quoi |
|---|---|---|
| `MODEL_SIZE` | `turbo` | taille du modèle whisper |
| `COMPUTE_TYPE` | `float32` | précision du calcul |
| `CHUNK_SECONDS` | `10` | durée des chunks analysés |
| `OVERLAP_SEC` | `0.5` | overlap pour pas couper les mots |
| `SILENCE_THRESH` | `0.001` | seuil silence RMS |

### choisir ton modèle selon ton setup 💻

| modèle | pc | vitesse |
|---|---|---|
| `tiny` | grille-pain 2014 | ultra fast mais nul |
| `base` | laptop honnête | fast |
| `small` | correct | correct |
| `medium` | bien | bien |
| `turbo` | belle bête | goatesque |

> si ton pc lag comme un chien : passe `COMPUTE_TYPE` à `"uint8"` en vrai

---

## output 📄

le fichier de sortie s'appelle `transcriptECONOMIE.txt` par défaut — **change le nom dans le code** à la ligne :

```python
output_file = open("transcriptECONOMIE.txt", "w", encoding="utf-8")
```

chaque ligne ressemble à ça :
```
[14:32:07] yap yap
```

---

## prérequis 🔧

- **Python 3.8+** (si t'as Python 2 en big 2026 je te signal gouv )

---

## comment ça marche  🧠

```
micro 🎙️
  → sounddevice capte le son par blocs de 0.5s
  → queue thread-safe
  → thread de transcription accumule jusqu'à 10s
  → faster-whisper transcrit le chunk
  → texte affiché + sauvegardé
```

le VAD filter (`vad_filter=True`) skip automatiquement les silences 

---

## si ça marche pas 😭

- **pas de son** → vérifie que ton micro est pas muté 
- **trop lent** → baisse `MODEL_SIZE` ou passe en `uint8`
- **coupe les mots** → augmente `OVERLAP_SEC` à `1.0`
- **transcrit les silences** → augmente `SILENCE_THRESH` à `0.01`
- **erreur sounddevice** → `pip install sounddevice` et pray

---

*made with ❤️ et faster-whisper — no cap*
