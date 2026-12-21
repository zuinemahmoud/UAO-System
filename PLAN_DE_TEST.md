# UAO SYSTEM — PLAN DE TEST

## Initial scaffold
- [ ] Application starts.
- [ ] Help lists all planned commands.
- [ ] Interactive shell exits cleanly.
- [ ] ASCII interface works in Termux.
- [ ] Colour fallback works.

## Setup
- [ ] First-run setup collects user-provided information.
- [ ] Empty or unknown legal fields remain unset.
- [ ] Profile is stored locally and privately.
- [ ] Profile is excluded from Git.

## Folder safety
- [ ] Source and output folders are independent.
- [ ] Original files remain byte-identical.
- [ ] Existing outputs are never silently overwritten.

## Audio modules
- [ ] Analyze and compare are read-only.
- [ ] Cleaning is optional.
- [ ] Master follows the approved DSP reference.
- [ ] Enhance uses only approved processing.
- [ ] Fingerprint, watermark and tags are independently selectable.
- [ ] Tests use synthetic audio only.

## Publication
- [ ] No secrets, keys, audio or private reports in Git.
- [ ] Documentation is synchronized with implementation.
