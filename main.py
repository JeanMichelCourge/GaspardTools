#!/usr/bin/env python3
"""
Transcription temps réel en français avec faster-whisper
Installation : pip install faster-whisper sounddevice numpy
"""

import threading
import queue
import time
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

# ─── CONFIG ───────────────────────────────────────────────────────────────────


MODEL_SIZE    = "turbo"       # Si t'as un pc de GUEUX : tiny < base < small < medium < turbo pour la latence
DEVICE        = "cpu"
COMPUTE_TYPE  = "float32"       # met "uint8" si ton pc est un grille-pain

SAMPLE_RATE   = 16000        # Whisper attend du 16kHz
CHUNK_SECONDS = 10            # durée de chaque chunk analysé en s
OVERLAP_SEC   = 0.5          # overlap pour éviter les coupures de mots
SILENCE_THRESH = 0.001        # seuil RMS en dessous duquel on ignore le chunk (0.1 suffit si tu parles face au pc)

# ─── INIT ─────────────────────────────────────────────────────────────────────

print("Chargement du modèle...")
model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
print("Modèle prêt. Parlez en français (Ctrl+C pour arrêter)\n")
print("─" * 60)

audio_queue = queue.Queue()
overlap_buffer = np.zeros(int(SAMPLE_RATE * OVERLAP_SEC), dtype=np.float32)

output_file = open("transcriptECONOMIE.txt", "w", encoding="utf-8") # change le nom du fichier stv

# ─── CALLBACK MICRO ───────────────────────────────────────────────────────────

def audio_callback(indata, frames, time_info, status):
    """Appelé par sounddevice à chaque chunk capturé."""
    if status:
        print(f"[warn] {status}")
    audio_queue.put(indata[:, 0].copy())  # mono

# ─── THREAD DE TRANSCRIPTION ──────────────────────────────────────────────────

def transcription_worker():
    global overlap_buffer

    chunk_size  = int(SAMPLE_RATE * CHUNK_SECONDS)
    buffer      = np.zeros(0, dtype=np.float32)

    while True:
        # Accumule les données jusqu'à avoir un chunk complet
        try:
            data = audio_queue.get(timeout=1)
            buffer = np.concatenate([buffer, data])
        except queue.Empty:
            continue

        if len(buffer) < chunk_size:
            continue

        # Extrait le chunk + overlap précédent
        chunk = np.array(buffer[:chunk_size], dtype=np.float32)
        buffer = np.array(buffer[chunk_size:], dtype=np.float32)

        audio_with_overlap = np.concatenate([overlap_buffer, chunk])
        overlap_buffer = chunk[-int(SAMPLE_RATE * OVERLAP_SEC):]

        # Ignore les silences
        rms = np.sqrt(np.mean(audio_with_overlap**2))
        #print(f"[debug] rms={rms:.4f}, buffer_len={len(audio_with_overlap)}")
        if rms < SILENCE_THRESH:
            continue

        # Transcription
        segments, _ = model.transcribe(
            audio_with_overlap,
            language="fr",
            beam_size=2,          # beam_size réduit pour la vitesse
            vad_filter=True,
            without_timestamps=True,
        )

        text = " ".join(s.text.strip() for s in segments).strip()
        if text:
            ts = time.strftime("%H:%M:%S")
            print(f"[{ts}] {text}")
            output_file.write(f"[{ts}] {text}\n")
            output_file.flush()  # écrit immédiatement, pas qu'à la fermeture

# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":

    worker = threading.Thread(target=transcription_worker, daemon=True)
    worker.start()

    try:
        with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                dtype="float32",
                blocksize=int(SAMPLE_RATE * 0.5),  # blocs de 0.5s envoyés à la queue
                callback=audio_callback,
        ):
            while True:
                time.sleep(0.1)

    except KeyboardInterrupt:
        output_file.close()
        print("Arrêt.")