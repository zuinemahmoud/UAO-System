from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from uao.analyzer import analyze_file
from uao.compare import compare_files
from uao.core import UAOError
from uao.library import Track


@dataclass(frozen=True)
class ModuleSpec:
    key: str
    label: str
    available: bool
    read_only: bool
    description: str
    reason: str = ""


class ModuleRegistry:
    def __init__(self):
        self._modules = {
            "analyze": ModuleSpec("analyze", "Analyser", True, True,
                                   "Analyse technique et mesure EBU R128 en lecture seule."),
            "cleaning": ModuleSpec("cleaning", "Nettoyer", False, False,
                                    "Corrections audio sélectionnées.", "Module en développement."),
            "master": ModuleSpec("master", "Mastering", False, False,
                                 "Mastering avec cible explicite.", "Module en développement."),
            "enhance": ModuleSpec("enhance", "Améliorer", False, False,
                                  "Amélioration optionnelle.", "Module en développement."),
            "compare": ModuleSpec("compare", "Comparer", True, True,
                                  "Compare deux fichiers : propriétés, loudness et empreintes, sans modification."),
            "metadata": ModuleSpec("metadata", "Métadonnées / artwork", False, False,
                                   "Édition contrôlée des tags.", "Module en développement."),
            "fingerprint": ModuleSpec("fingerprint", "Empreinte audio", False, True,
                                      "Identification acoustique.", "Dépendance non intégrée."),
            "watermark": ModuleSpec("watermark", "Watermark", False, False,
                                    "Ajout et vérification de watermark.", "Module en développement."),
            "export": ModuleSpec("export", "Exporter / convertir", False, False,
                                 "Conversion avec paramètres explicites.", "Module en développement."),
        }

    def all(self) -> list[ModuleSpec]:
        return list(self._modules.values())

    def get(self, key: str) -> ModuleSpec:
        try:
            return self._modules[key]
        except KeyError as exc:
            raise UAOError(f"Module inconnu: {key}") from exc


class Orchestrator:
    """Safe runner for read-only Analyze and Compare modules."""
    def __init__(self, reports_dir: Path, registry: ModuleRegistry | None = None):
        self.reports_dir = reports_dir
        self.registry = registry or ModuleRegistry()

    def plan(self, module_key: str, tracks: list[Track]) -> dict:
        if not tracks:
            raise UAOError("Aucun morceau sélectionné.")
        module = self.registry.get(module_key)
        if not module.available:
            raise UAOError(f"{module.label} indisponible: {module.reason}")
        if module_key == "compare" and len(tracks) != 2:
            raise UAOError("Compare nécessite exactement deux fichiers : référence puis fichier comparé.")
        if module_key == "analyze" and len(tracks) < 1:
            raise UAOError("Analyze nécessite au moins un fichier.")
        return {"module": module.key, "label": module.label,
                "track_count": len(tracks), "read_only": module.read_only,
                "tracks": [track.name for track in tracks],
                "comparison_order": ["reference", "candidate"] if module_key == "compare" else None}

    def execute(self, module_key: str, tracks: list[Track], confirmed: bool = False) -> dict:
        plan = self.plan(module_key, tracks)
        if not confirmed:
            raise UAOError("Confirmation explicite requise avant exécution.")
        if module_key not in {"analyze", "compare"}:
            raise UAOError("Aucun moteur d'exécution n'est enregistré pour ce module.")
        results = []
        if module_key == "compare":
            try:
                comparison = compare_files(Path(tracks[0].path), Path(tracks[1].path))
                results.append({"status": comparison["status"], "comparison": comparison})
            except Exception as exc:
                results.append({"status": "failed", "error": str(exc)})
        else:
            for track in tracks:
                try:
                    analysis = analyze_file(Path(track.path))
                    results.append({"track": track.name, "status": analysis["status"],
                                    "warnings": analysis["warnings"],
                                    "source_sha256": analysis["sha256"], "analysis": analysis})
                except Exception as exc:
                    results.append({"track": track.name, "status": "failed", "error": str(exc)})

        payload = {"created_at": datetime.now(timezone.utc).isoformat(),
                   "module": module_key, "plan": plan, "results": results,
                   "read_only": True}
        report_path = self._write_report(payload, prefix="comparison" if module_key == "compare" else "analysis")
        payload["report_path"] = str(report_path)
        return payload

    def _write_report(self, payload: dict, prefix: str = "report") -> Path:
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        fd, temporary = tempfile.mkstemp(prefix=".uao-report-", dir=str(self.reports_dir))
        target = self.reports_dir / (prefix + "-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
        try:
            os.fchmod(fd, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(payload, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
            os.chmod(target, 0o600)
            return target
        except Exception:
            try:
                os.unlink(temporary)
            except OSError:
                pass
            raise
