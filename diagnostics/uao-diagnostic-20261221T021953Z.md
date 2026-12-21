# UAO System — diagnostic technique

- UTC: 20261221T021953Z
- Rapport expurgé automatiquement ; aucun audio, token, profil ou clé n'est collecté.

## Dépôt
```text
branch: main
head: 64bbd37
remote: https://github.com/[owner]/UAO-System.git
tracked changes before diagnostics: clean
```

## Versions et dépendances
```text
Python 3.14.11
pip 26.3.1 from /data/data/com.termux/files/usr/lib/python3.14/site-packages/pip (python 3.14)
git: available
ffmpeg: available
ffprobe: available
fpcalc: available
audiowmark: available
```

## Structure suivie
```text
ANALYZE_ENGINE_NOTES.md
ARCHITECTURE.md
CAHIER_DES_CHARGES.md
CHANGELOG.md
PLAN_DE_TEST.md
README.md
pyproject.toml
tests/test_analyzer.py
tests/test_cli.py
tests/test_compare.py
tests/test_library_app.py
uao/__init__.py
uao/analyzer.py
uao/app.py
uao/cli.py
uao/compare.py
uao/core.py
uao/library.py
uao/modules.py
```

## Tests
```text
test_analyze_without_tools_falls_back_to_wav_and_preserves_source (test_analyzer.TestAudioAnalyzer.test_analyze_without_tools_falls_back_to_wav_and_preserves_source) ... ok
test_detect_tools_returns_both_adapters (test_analyzer.TestAudioAnalyzer.test_detect_tools_returns_both_adapters) ... ok
test_external_tool_timeout_is_reported_cleanly (test_analyzer.TestAudioAnalyzer.test_external_tool_timeout_is_reported_cleanly) ... ok
test_loudness_parses_ebu_r128_values (test_analyzer.TestAudioAnalyzer.test_loudness_parses_ebu_r128_values) ... ok
test_missing_ffmpeg_does_not_erase_probe_metadata (test_analyzer.TestAudioAnalyzer.test_missing_ffmpeg_does_not_erase_probe_metadata) ... ok
test_non_wav_without_ffprobe_is_hash_only (test_analyzer.TestAudioAnalyzer.test_non_wav_without_ffprobe_is_hash_only) ... ok
test_probe_parses_audio_stream_and_format (test_analyzer.TestAudioAnalyzer.test_probe_parses_audio_stream_and_format) ... ok
test_probe_reports_decode_failure (test_analyzer.TestAudioAnalyzer.test_probe_reports_decode_failure) ... ok
test_symlink_is_rejected (test_analyzer.TestAudioAnalyzer.test_symlink_is_rejected) ... ok
test_analysis_reads_synthetic_wav_without_modifying_it (test_cli.TestUAOFoundation.test_analysis_reads_synthetic_wav_without_modifying_it) ... ok
test_changed_file_during_hash_is_rejected (test_cli.TestUAOFoundation.test_changed_file_during_hash_is_rejected) ... ok
test_help_commands_exist (test_cli.TestUAOFoundation.test_help_commands_exist) ... ok
test_nested_output_is_rejected_before_directory_creation (test_cli.TestUAOFoundation.test_nested_output_is_rejected_before_directory_creation) ... ok
test_non_audio_files_are_ignored (test_cli.TestUAOFoundation.test_non_audio_files_are_ignored) ... ok
test_non_wav_formats_are_reported_as_hash_only (test_cli.TestUAOFoundation.test_non_wav_formats_are_reported_as_hash_only) ... ok
test_output_resolver_does_not_create_directories (test_cli.TestUAOFoundation.test_output_resolver_does_not_create_directories) ... ok
test_planned_commands_are_documented (test_cli.TestUAOFoundation.test_planned_commands_are_documented) ... ok
test_private_config_file_permissions_are_restricted (test_cli.TestUAOFoundation.test_private_config_file_permissions_are_restricted) ... ok
test_private_config_rejects_non_object_json (test_cli.TestUAOFoundation.test_private_config_rejects_non_object_json) ... ok
test_private_config_rejects_symlink (test_cli.TestUAOFoundation.test_private_config_rejects_symlink) ... ok
test_profile_accepts_known_text_fields (test_cli.TestUAOFoundation.test_profile_accepts_known_text_fields) ... ok
test_profile_rejects_non_text_values (test_cli.TestUAOFoundation.test_profile_rejects_non_text_values) ... ok
test_profile_rejects_null_characters (test_cli.TestUAOFoundation.test_profile_rejects_null_characters) ... ok
test_profile_rejects_unknown_fields (test_cli.TestUAOFoundation.test_profile_rejects_unknown_fields) ... ok
test_profile_rejects_values_over_500_characters (test_cli.TestUAOFoundation.test_profile_rejects_values_over_500_characters) ... ok
test_recursive_scan_is_optional (test_cli.TestUAOFoundation.test_recursive_scan_is_optional) ... ok
test_separate_folders_are_accepted (test_cli.TestUAOFoundation.test_separate_folders_are_accepted) ... ok
test_source_and_output_must_be_separate (test_cli.TestUAOFoundation.test_source_and_output_must_be_separate) ... ok
test_state_rejects_non_string_paths (test_cli.TestUAOFoundation.test_state_rejects_non_string_paths) ... ok
test_state_rejects_relative_paths (test_cli.TestUAOFoundation.test_state_rejects_relative_paths) ... ok
test_comparison_reports_candidate_minus_reference_deltas (test_compare.TestCompare.test_comparison_reports_candidate_minus_reference_deltas) ... ok
test_orchestrator_requires_exactly_two_tracks (test_compare.TestCompare.test_orchestrator_requires_exactly_two_tracks) ... ok
test_orchestrator_writes_private_comparison_report (test_compare.TestCompare.test_orchestrator_writes_private_comparison_report) ... ok
test_same_file_is_rejected (test_compare.TestCompare.test_same_file_is_rejected) ... ok
test_analysis_requires_confirmation_and_writes_private_report (test_library_app.TestLibraryFoundation.test_analysis_requires_confirmation_and_writes_private_report) ... ok
test_data_layout_creates_only_named_folders (test_library_app.TestLibraryFoundation.test_data_layout_creates_only_named_folders) ... ok
test_library_scan_is_read_only_and_natural_sorted (test_library_app.TestLibraryFoundation.test_library_scan_is_read_only_and_natural_sorted) ... ok
test_registry_exposes_analyze_and_compare_as_available (test_library_app.TestLibraryFoundation.test_registry_exposes_analyze_and_compare_as_available) ... ok
test_search_matches_filename (test_library_app.TestLibraryFoundation.test_search_matches_filename) ... ok
test_unavailable_module_is_rejected_before_execution (test_library_app.TestLibraryFoundation.test_unavailable_module_is_rejected_before_execution) ... ok

----------------------------------------------------------------------
Ran 40 tests in 0.808s

OK
```

## Compilation Python
```text
compileall: OK
```

## Vérification documentaire
```text
CAHIER_DES_CHARGES.md: present (23162 bytes)
AI_CONTEXT.md: present (6676 bytes)
ARCHITECTURE.md: present (4918 bytes)
PLAN_DE_TEST.md: present (5459 bytes)
README.md: present (3355 bytes)
CHANGELOG.md: present (3874 bytes)
```

## État Git avant publication du rapport
```text
## main...origin/main
 M CAHIER_DES_CHARGES.md
?? AI_CONTEXT.md
```

## Limites
- Rapport volontairement limité aux informations techniques non sensibles.
- Aucun contenu de profil, configuration privée, variable d'environnement, clé, token, fichier audio ou rapport de production n'est inclus.
- Les tests reflètent uniquement ce qui a été exécuté sur cet appareil à cette date.
