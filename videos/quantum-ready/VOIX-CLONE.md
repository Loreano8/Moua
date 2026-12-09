# Cloner une voix pour narrer une vidéo HyperFrames

Outil : **OmniVoice** (k2-fsa), TTS open source, local, 600+ langues, clonage zero-shot.
Dépôt : https://github.com/k2-fsa/OmniVoice · Modèle : `k2-fsa/OmniVoice` sur Hugging Face (~2,5 Go).
Ici, il a servi à narrer `videos/quantum-ready` avec la voix de la créatrice / du créateur (avec son accord).
OmniVoice s'installe avec pip : on ne le clone pas dans ce dépôt.

## Installation (venv isolé)
```bash
python3 -m venv ~/omnivoice-venv
# Sans GPU / conteneur cloud :
~/omnivoice-venv/bin/pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
~/omnivoice-venv/bin/pip install omnivoice
# Mac Apple Silicon : pip install torch==2.8.0 torchaudio==2.8.0, puis device "mps" dans scripts/clone-voice.py
# GPU NVIDIA : torch cu128, puis ("cuda:0", torch.float16)
```
Le modèle se télécharge au premier lancement. Dans une session Claude Code, télécharger/exécuter un modèle tiers peut demander l'accord explicite de l'utilisateur.

## Étapes
1. **Référence** : 10 à 15 s de la voix, au calme, sans musique. Dans `assets/myvoice/` :
   `ffmpeg -i mon.m4a -ac 1 -ar 24000 -ss <début> -to <fin> -af "loudnorm=I=-20:TP=-2" ref.wav`
2. **Transcription exacte** de la référence dans `assets/myvoice/ref.txt` (faster-whisper puis correction à la main).
   La langue de la référence doit être celle du texte, sinon la voix garde l'accent de la référence.
3. **Texte** : une réplique par fichier `assets/vo/NN.txt`, et `assets/beats.json` avec `start`/`end` de chaque réplique.
4. **Génération** : `~/omnivoice-venv/bin/python scripts/clone-voice.py` (en arrière-plan : environ 1 min 30 par réplique sur CPU, 4 threads).
   Chaque réplique est générée à la durée de l'ancienne grâce au paramètre `duration` : le montage reste synchronisé.
5. **Contrôle** : retranscrire chaque réplique et la comparer au script. Le modèle peut avaler un mot (il a omis « Ethereum » une fois) : régénérer 2 prises et garder la bonne.
6. **Assemblage** : poser chaque `NN.wav` à son instant de départ dans `assets/voiceover.wav`, puis `hyperframes transcribe assets/voiceover.wav --model small.en` pour les horaires de mots (sous-titres et animations).

## Licence et consentement
- Ne cloner que sa propre voix, ou celle d'une personne qui est d'accord.
- La fiche du modèle annonce Apache-2.0, mais le tokenizer audio embarqué est sous licence « Boson Higgs Audio 2 Community » : OK pour un usage perso, à relire pour un usage commercial.
- `assets/myvoice/` et `assets/voiceover.wav` sont dans `.gitignore` : ne jamais commiter une voix.
