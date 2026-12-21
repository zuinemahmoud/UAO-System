from __future__ import annotations

from pathlib import Path
from typing import Any

from uao.analyzer import analyze_file
from uao.core import UAOError

NUMERIC_FIELDS = (
    ("duration_seconds", "Durée", "s"),
    ("sample_rate", "Fréquence d’échantillonnage", "Hz"),
    ("channels", "Canaux", ""),
    ("bits_per_sample", "Profondeur", "bits"),
    ("bit_rate_bps", "Débit", "bit/s"),
)
LOUDNESS_FIELDS = (
    ("integrated_lufs", "Loudness intégré", "LUFS"),
    ("lra_lu", "Dynamique LRA", "LU"),
    ("true_peak_dbtp", "Crête vraie", "dBTP"),
)
CATEGORICAL_FIELDS = (
    ("container", "Conteneur"),
    ("codec", "Codec"),
    ("channel_layout", "Disposition des canaux"),
    ("sample_format", "Format d’échantillon"),
)


def _numeric_delta(reference: Any, candidate: Any):
    if isinstance(reference, bool) or isinstance(candidate, bool):
        return None
    if not isinstance(reference, (int, float)) or not isinstance(candidate, (int, float)):
        return None
    return candidate - reference


def compare_files(reference_path: Path, candidate_path: Path) -> dict:
    """Compare two audio files using read-only analysis; candidate minus reference."""
    reference_path = Path(reference_path).expanduser()
    candidate_path = Path(candidate_path).expanduser()
    if reference_path.resolve() == candidate_path.resolve():
        raise UAOError("La référence et le fichier comparé doivent être deux fichiers distincts.")

    reference = analyze_file(reference_path)
    candidate = analyze_file(candidate_path)
    ref_meta = reference.get("metadata") or {}
    cand_meta = candidate.get("metadata") or {}
    ref_loud = reference.get("loudness") or {}
    cand_loud = candidate.get("loudness") or {}

    technical = {}
    for key, label, unit in NUMERIC_FIELDS:
        left, right = ref_meta.get(key), cand_meta.get(key)
        technical[key] = {
            "label": label, "unit": unit, "reference": left, "candidate": right,
            "delta_candidate_minus_reference": _numeric_delta(left, right),
        }
    for key, label, unit in LOUDNESS_FIELDS:
        left, right = ref_loud.get(key), cand_loud.get(key)
        technical[key] = {
            "label": label, "unit": unit, "reference": left, "candidate": right,
            "delta_candidate_minus_reference": _numeric_delta(left, right),
        }

    categorical = {}
    for key, label in CATEGORICAL_FIELDS:
        left, right = ref_meta.get(key), cand_meta.get(key)
        categorical[key] = {
            "label": label, "reference": left, "candidate": right,
            "different": left != right if left is not None and right is not None else None,
        }

    warnings = []
    for role, report in (("Référence", reference), ("Fichier comparé", candidate)):
        for warning in report.get("warnings", []):
            warnings.append(f"{role}: {warning}")
    if any(value["delta_candidate_minus_reference"] is None for value in technical.values()):
        warnings.append("Certaines différences numériques sont indisponibles : outils ou métadonnées manquants.")

    return {
        "reference": {"file": reference["file"], "sha256": reference["sha256"],
                      "status": reference["status"], "metadata": ref_meta, "loudness": ref_loud},
        "candidate": {"file": candidate["file"], "sha256": candidate["sha256"],
                      "status": candidate["status"], "metadata": cand_meta, "loudness": cand_loud},
        "identical_content": reference["sha256"] == candidate["sha256"],
        "technical_differences": technical,
        "format_differences": categorical,
        "warnings": warnings,
        "status": "warning" if warnings else "success",
        "read_only": True,
        "interpretation": "Les deltas sont calculés fichier comparé moins référence. Aucun score de qualité n’est calculé.",
    }
