---
workflow: general-video
flow: automation
storyboard: no
message: "Activer le Code Mode de Claude Code prend deux lignes dans PowerShell ; voici comment, et comment s'en servir."
destination: facebook-reels
aspect: 1080x1920
language: fr
length: 70.5s
---

## Intent

Démo tutoriel à envoyer à un ami, tirée du guide « Activer et utiliser le Code Mode de Claude Code ». Pas de voix off : des titres et un terminal PowerShell animé expliquent chaque étape. Aucune information personnelle (chemins génériques `C:\Users\vous`, `mon-projet`).

Scènes : intro · le principe (une action à la fois ou un programme) · étape 1 mise à jour (2.1.323 minimum) · étape 2 se placer dans son dossier · étape 3 les deux lignes + « Yes, turn on Code Mode » · étape 4 la ligne « is on » · l'utiliser (Ctrl+O pour voir le code) · tester avec et sans (/context, /usage) · le garder allumé (settings.json).

## Assets

- assets/audio/bgm.m4a — musique originale générée par scripts/make-bgm.py (88 BPM, 70,5 s)
- assets/sfx/*.mp3 — bruitages repris du projet smallest-desk (bibliothèque HyperFrames, licence Pixabay)
- assets/vendor/gsap.min.js — GSAP en local pour un rendu hors ligne et déterministe

## Notes

- Choix de l'utilisateur : 16:9, texte à l'écran + musique, environ 60 s (70,5 s une fois les temps de lecture respectés), vidéo finie directement.
- Le code montré avec Ctrl+O est l'exemple de la documentation officielle (code.claude.com/docs/en/code-mode), présenté comme tel.
- La barre « mémoire » de la scène « Le principe » est une illustration, signalée à l'écran ; aucun chiffre d'économie n'est avancé.
- Projet passé de hyperframes 0.8.78 à 0.10.2 à la création ; `npm run check` passe sans erreur ni avertissement.
- Version verticale (1080×1920) de videos/code-mode-demo, mêmes temps, musique et bruitages. Faite pour être envoyée et regardée en plein écran (messagerie, galerie) : les zones sûres TikTok/Reels/Shorts sont volontairement ignorées (`data-layout-allow-safe-zone` sur chaque scène) pour garder le texte du terminal lisible sur toute la largeur. À reprendre si la vidéo doit être publiée sur ces plateformes.
- Version Reel Facebook : tout le texte tient entre 290 et 1 240 px de haut et à plus de 65 px des bords (marges Reels courantes : 14 % en haut, 35 % en bas, 6 % sur les côtés, chiffres de sources tierces, Meta ne les publie pas). Scènes compactées ; la scène Ctrl+O montre un extrait (3 premières instructions) de l'exemple de la doc officielle. Légende du post : POST.md.
