#!/usr/bin/env python3
"""Lance l'API locale de l'assistant Clash Royale V33."""
import os
import runpy

BASE = os.path.dirname(os.path.abspath(__file__))
MODULE = os.path.join(BASE, "strategic_assistant_v33(2).py")

if not os.path.isfile(MODULE):
    raise SystemExit("ERREUR : strategic_assistant_v33(2).py doit être dans le même dossier.")

namespace = runpy.run_path(MODULE)
server = namespace.get("run_live_server")
if not callable(server):
    raise SystemExit("ERREUR : la fonction run_live_server est absente.")

print("Démarrage de l'API V33 sur le téléphone...")
server()
