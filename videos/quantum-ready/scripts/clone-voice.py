"""Narrate a HyperFrames project with a cloned voice (OmniVoice, https://github.com/k2-fsa/OmniVoice).

Usage (from the project folder, with the OmniVoice venv's python):
    python scripts/clone-voice.py

Reads   assets/myvoice/ref.wav + ref.txt   (14 s of the speaker's own voice + its exact transcript)
        assets/vo/NN.txt                   (one script line per file)
        assets/beats.json                  (start/end of each line, from the previous voice track)
Writes  assets/myvoice/NN.wav              (24 kHz), each at the duration of the previous line so the edit stays in sync.
Afterwards: assemble NN.wav at the beat starts into assets/voiceover.wav, run `hyperframes transcribe`
on it, and check every line against its script (the model can drop a word).
Only clone a voice with its owner's consent. Voice files are git-ignored on purpose.
"""
import json
import sys
import time
from pathlib import Path

import soundfile as sf
import torch
from omnivoice import OmniVoice

DEVICE = {"cpu": ("cpu", torch.float32)}  # Mac Apple Silicon: ("mps", torch.float32); NVIDIA: ("cuda:0", torch.float16)
device, dtype = DEVICE["cpu"]
torch.set_num_threads(4)

proj = Path(__file__).resolve().parent.parent
voice = proj / "assets/myvoice"
ref_text = (voice / "ref.txt").read_text()
beats = json.loads((proj / "assets/beats.json").read_text())["beats"]

t0 = time.time()
model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=device, dtype=dtype)
print("model loaded in", round(time.time() - t0, 1), "s", flush=True)

for i, beat in enumerate(beats, 1):
    text = (proj / f"assets/vo/{i:02d}.txt").read_text().strip()
    target = round(beat["end"] - beat["start"], 2)
    t1 = time.time()
    out = model.generate(text=text, ref_audio=str(voice / "ref.wav"), ref_text=ref_text, duration=target)
    audio = out[0] if isinstance(out, (list, tuple)) else out
    audio = audio.squeeze().cpu().numpy() if hasattr(audio, "cpu") else audio
    sf.write(voice / f"{i:02d}.wav", audio, 24000)
    print(f"line {i}: target {target}s, got {len(audio) / 24000:.2f}s in {time.time() - t1:.0f}s", flush=True)
