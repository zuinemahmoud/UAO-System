from __future__ import annotations

from pathlib import Path

from uao.core import UAOError
from uao.library import ensure_data_layout, scan_library, search_tracks
from uao.modules import ModuleRegistry, Orchestrator


def _read_choice(prompt: str, valid: set[str]) -> str:
    while True:
        value = input(prompt).strip().lower()
        if value in valid:
            return value
        print("Choix invalide.")


def run() -> int:
    print("\n╔══════════════════════════════════════╗")
    print("║       UAO SYSTEM — MUSIC LIBRARY     ║")
    print("║       Universal Audio Engine         ║")
    print("╚══════════════════════════════════════╝")
    try:
        folders = ensure_data_layout()
        library_root = folders["MUSIC"]
        print(f"\nBibliothèque : {library_root}")
        print("Aucun fichier ne sera déplacé ou modifié.")
        tracks = scan_library(library_root)
        if not tracks:
            print("\nAucun morceau trouvé dans MUSIC.")
            print("Ajoutez vos fichiers audio dans ce dossier, puis relancez UAO.")
            return 0

        registry = ModuleRegistry()
        orchestrator = Orchestrator(folders["REPORTS"], registry)
        while True:
            query = input("\nRecherche (Entrée = tout, q = quitter) : ").strip()
            if query.lower() == "q":
                return 0
            visible = search_tracks(tracks, query)
            if not visible:
                print("Aucun résultat.")
                continue
            print("\nMUSIC LIBRARY")
            for index, track in enumerate(visible, 1):
                details = []
                if track.duration_seconds is not None:
                    details.append(f"{track.duration_seconds:.1f} s")
                if track.sample_rate:
                    details.append(f"{track.sample_rate} Hz")
                suffix = " | ".join(details)
                print(f" {index:>3}. {track.name}" + (f"  [{suffix}]" if suffix else ""))
            print("\nSélection : numéros séparés par des virgules (ex. 1,3,4).")
            raw = input("Morceaux à sélectionner (q = quitter) : ").strip()
            if raw.lower() == "q":
                return 0
            try:
                indexes = sorted({int(part.strip()) for part in raw.split(",")})
                if not indexes or any(i < 1 or i > len(visible) for i in indexes):
                    raise ValueError
            except ValueError:
                print("Sélection invalide.")
                continue
            chosen = [visible[i - 1] for i in indexes]
            print(f"\n{len(chosen)} morceau(x) sélectionné(s)")
            for i, module in enumerate(registry.all(), 1):
                status = "DISPONIBLE" if module.available else "BIENTÔT"
                print(f" {i}. {module.label} — {status}")
            raw_module = input("\nAction (numéro, Entrée pour nouvelle recherche) : ").strip()
            if not raw_module:
                continue
            try:
                module = registry.all()[int(raw_module) - 1]
                plan = orchestrator.plan(module.key, chosen)
                print("\nPLAN À CONFIRMER")
                print(f"Action : {plan['label']} | Morceaux : {plan['track_count']}")
                if module.key == "compare":
                    print(f"Référence (fichier 1) : {chosen[0].name}")
                    print(f"Fichier comparé (fichier 2) : {chosen[1].name}")
                    print("Les écarts seront calculés : fichier 2 moins fichier 1.")
                else:
                    print("Fichiers : " + ", ".join(track.name for track in chosen))
                print("Mode : lecture seule" if plan["read_only"] else "Mode : écriture")
                if _read_choice("Confirmer ? (o/n) : ", {"o", "n"}) != "o":
                    print("Opération annulée.")
                    continue
                result = orchestrator.execute(module.key, chosen, confirmed=True)
                success = sum(item["status"] == "success" for item in result["results"])
                warnings = sum(item["status"] == "warning" for item in result["results"])
                failed = sum(item["status"] == "failed" for item in result["results"])
                print(f"\nTerminé : {success} réussi(s), {warnings} avertissement(s), {failed} échec(s).")
                print(f"Rapport privé : {result.get('report_path', folders['REPORTS'])}")
            except (ValueError, IndexError):
                print("Action invalide.")
            except UAOError as exc:
                print(f"Action indisponible : {exc}")
    except UAOError as exc:
        print(f"[ERREUR] {exc}")
        return 1
