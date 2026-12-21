# UAO SYSTEM — CAHIER DES CHARGES COMPLET

**Produit :** UAO System — Universal Audio Engine  
**Dépôt de référence :** `zuinemahmoud/UAO-System`, branche `main`  
**Données utilisateur :** `~/UAO-DATA/`  
**Configuration privée :** `~/.config/uao-system/`  
**Plateforme prioritaire :** Android / Termux, puis Linux  
**Langue de référence des documents :** français  
**Statut :** développement progressif ; seules les fonctions testées et intégrées sont annoncées comme disponibles.

---

## 1. Vision et objectif

UAO est un système audio universel, local-first, modulaire et extensible destiné aux artistes, producteurs, studios et labels. Il doit réunir dans une seule application une bibliothèque musicale, des outils d'analyse, de nettoyage, de mastering, d'amélioration, de comparaison, de métadonnées, d'identification et d'export.

L'expérience normale doit être pilotée par sélection et menus, pas par une succession de commandes techniques :

**Démarrer → Bibliothèque → Rechercher / parcourir → Sélectionner → Choisir un module → Examiner les paramètres → Confirmer → Exécuter → Vérifier → Consulter le résultat.**

La CLI avancée reste disponible pour automatisation, diagnostics et opérations expertes. Elle ne doit pas devenir l'expérience principale.

## 2. Principes non négociables

1. **Originaux intouchables :** aucun module ne supprime, déplace, renomme ou écrase une source.
2. **Aucune action cachée :** aucun DSP, tag, watermark, conversion ou upload sans choix explicite et confirmation.
3. **Vérification réelle :** aucune réussite annoncée avant contrôle du résultat réellement produit.
4. **Incertitude explicite :** mesure absente = « non mesuré » ; aucune valeur inventée.
5. **Isolation des erreurs :** l'échec d'une piste ne bloque pas les autres pistes d'un lot.
6. **Traçabilité :** chaque opération produit un rapport privé exploitable.
7. **Séparation des rôles :** interface, orchestrateur, modules, adaptateurs audio et stockage ne se mélangent pas.
8. **Local-first :** aucun audio ni rapport privé n'est envoyé automatiquement vers un service distant.
9. **Compatibilité modeste :** fonctionnement léger sur Android/Termux et matériel limité.
10. **Documentation vivante :** toute décision validée, modification, correction, test ou limite doit être inscrite dans le cahier des charges et dans `AI_CONTEXT.md` au cours de la même livraison.
11. **Vérité d'implémentation :** prévu, en cours, intégré, testé et publié sont cinq états différents.
12. **Git sous contrôle du propriétaire :** les IA peuvent lire, analyser et préparer des propositions ; seul le propriétaire autorise et exécute les commandes Git de publication depuis son Termux.

## 3. Gouvernance, dépôts et collaboration IA

### 3.1 Dépôts séparés

- `zuinemahmoud/UAO-System` : nouveau produit universel, source de vérité UAO = branche `main`.
- `zuinemahmoud/MFTH` : projet MFTH indépendant, patrimoine technique et référence de migration.
- Le code, les réglages, les clés, l'identité, les données de production et les masters MFTH ne doivent pas être déplacés ou modifiés par le travail UAO.

### 3.2 Autorité et publication

- Le propriétaire est le seul à autoriser et exécuter les commits et pushes depuis Termux.
- ChatGPT, Gemini, DeepSeek et toute autre IA travaillent en lecture seule sur les dépôts distants.
- Les IA peuvent examiner les sources, proposer des patches, écrire des tests et préparer des fichiers à intégrer.
- Aucune IA ne reçoit de jeton GitHub en écriture et aucune IA ne pousse directement sur `main`.
- Ne jamais affirmer qu'un dépôt est verrouillé aux collaborateurs ou applications sans audit effectif des permissions GitHub.
- Ne jamais modifier les collaborateurs, droits, protections de branche ou visibilité sans autorisation explicite.
- GitHub `main` est la source de vérité ; les copies Termux sont synchronisées depuis `main`.

### 3.3 Collaboration entre IA

Chaque mission déléguée doit préciser : périmètre, fichiers concernés, interfaces attendues, dépendances, règles de sécurité, tests obligatoires, livrables et interdiction de pousser sur `main`. Les propositions reçues sont auditées avant intégration. Éviter les modifications concurrentes et les doublons. Un seul agent coordonne l'intégration.

## 4. Documentation obligatoire et mémoire de projet

Deux documents sont obligatoires et complémentaires :

- `CAHIER_DES_CHARGES.md` : référence complète et détaillée du produit, architecture, modules, décisions, migration MFTH, sécurité, tests, phases et état réel.
- `AI_CONTEXT.md` : mémoire opérationnelle courte destinée à toute IA. Elle résume le projet depuis le début, les règles absolues, le dernier état connu, les décisions et la prochaine action.

**Règle de début de session :** toute IA ou tout intervenant doit lire `AI_CONTEXT.md` en premier, puis consulter dans le cahier des charges les sections pertinentes et vérifier le dernier état GitHub (`main`, commits, fichiers et tests) avant de proposer ou modifier quoi que ce soit. Ne jamais demander au propriétaire de répéter une information déjà documentée.

**Règle de fin de tâche :** mettre à jour les deux documents avant de considérer une tâche terminée. Ajouter une entrée datée au journal du cahier des charges et actualiser le résumé opérationnel dans `AI_CONTEXT.md`. Documenter aussi les échecs, limites, tests non effectués et éléments en attente. Ne pas prétendre que la documentation est publiée tant que le propriétaire n'a pas exécuté le push et que GitHub n'a pas été vérifié.

## 5. Expérience utilisateur et bibliothèque

### 5.1 Démarrage et navigation

Au lancement, ouvrir la Music Library. Navigation cible :

1. Bibliothèque musicale
2. Récents / projets
3. Opérations par lot
4. Presets et préférences
5. Rapports et historique
6. État des modules et dépendances
7. Aide
8. Quitter

Premier lancement : créer les dossiers de données, expliquer les choix et proposer le dossier musical par défaut. Ne jamais importer, déplacer ou copier automatiquement les fichiers audio.

### 5.2 Dossiers

Le dépôt et les données utilisateur sont séparés.

`~/UAO-System/` : code et Git uniquement.

`~/UAO-DATA/` :
- `MUSIC/` : bibliothèque par défaut.
- `OUTPUT/` : résultats générés, organisés par module/projet.
- `REFERENCES/` : références audio en lecture seule.
- `REPORTS/` : rapports privés.
- `TEMP/` : espaces temporaires isolés.

`~/.config/uao-system/` :
- `profile.json`
- `settings.json`
- `library.json`
- `state.json`

Ne scanner que les racines configurées. Ne jamais scanner tout le téléphone par défaut. L'accès Android partagé est facultatif et doit être expliqué.

### 5.3 Recherche et sélection

Recherche par nom/titre, artiste, album, format et métadonnées disponibles. Parcours récursif limité aux racines configurées, tri naturel, pagination et grandes bibliothèques sans charger les fichiers audio en mémoire. Sélection d'une piste, plusieurs pistes, d'un dossier, d'un album ou d'un résultat filtré. Les doublons peuvent déclencher un avertissement par taille/hash mais ne sont jamais supprimés automatiquement.

### 5.4 Menu contextuel cible

- Analyze
- Cleaning
- Master
- Enhance
- Compare
- Metadata / Artwork
- Fingerprint / Identify
- Watermark
- Export / Convert
- History / Reports

Les modules indisponibles restent identifiables comme en développement, avec leurs dépendances et leur état réel. Chaque action qui écrit un fichier affiche paramètres, destination et plan avant confirmation.

## 6. Architecture logicielle

Couches :

1. Présentation : CLI interactive, navigation clavier, recherche, progression et résultats.
2. Orchestrateur : validation, planification, confirmation, isolation des erreurs.
3. Bibliothèque : index, recherche, sélection et identité des sources.
4. Modules : Analyze, Cleaning, Master, Enhance, Compare, Metadata, Fingerprint, Watermark, Export.
5. Adaptateurs : FFmpeg, FFprobe, Mutagen, Chromaprint/fpcalc, audiowmark et outils optionnels.
6. Sécurité/stockage : chemins, hash, collision, atomicité, permissions, verrouillage et récupération.
7. Historique/rapports : état privé, paramètres, outils, résultats et vérifications.

Les modules utilisent des contrats request/result documentés. Ils n'importent pas les détails internes d'autres modules et ne déclenchent pas silencieusement une autre opération.

### 6.1 Contrat d'un module

Chaque module déclare :
- nom, version et état ;
- formats supportés ;
- dépendances et capacités détectées ;
- mode lecture seule ou écriture ;
- validation des entrées ;
- paramètres et valeurs par défaut ;
- règles de destination et de collision ;
- opérations DSP éventuelles ;
- critères de vérification ;
- avertissements et codes d'erreur ;
- tests synthétiques et tests d'intégration.

### 6.2 Cycle de vie d'un travail

Résoudre la sélection → capturer l'identité source → vérifier les dépendances, chemins et espace → afficher le plan → demander confirmation → exécuter dans un espace isolé → vérifier la source et la sortie → finaliser atomiquement vers une destination sans collision → écrire l'historique privé → nettoyer le temporaire.

Si la source change pendant le traitement, invalider le résultat de cette piste. Ne jamais écrire dans le chemin source ni écraser une sortie existante.

## 7. État réel du produit UAO

État de référence constaté sur le dépôt au 21 décembre 2026, à revalider à chaque session :

- Base Python légère (Python >= 3.10), packaging et point d'entrée CLI.
- Configuration privée locale, validation de profil et permissions restrictives.
- Séparation source/destination et validation des chemins.
- Structure de données locale.
- Inventaire audio en lecture seule, recherche et sélection de base.
- Registre des modules et orchestrateur avec confirmation.
- Rapports JSON privés.
- Analyze : FFprobe si disponible, mesure EBU R128 via FFmpeg, repli WAV standard library, SHA-256 et détection de changement source.
- Compare : exactement deux fichiers, référence puis candidat, comparaison technique et EBU R128, hash et deltas candidat moins référence ; lecture seule.
- Dernier commit connu avant publication de cette documentation : `64bbd37` — `Add read-only audio comparison module`.
- Dernier test connu : 40 tests réussis ; statut Git `main...origin/main` propre après publication de Compare.

Non intégré / ne pas annoncer disponible :
- Cleaning
- Mastering
- Enhance
- Metadata / Artwork
- Fingerprint
- Watermark
- Export
- Interface bibliothèque complète et navigation cible entièrement finalisée.

La présence d'un nom dans le menu ou dans le registre ne signifie pas que le module est opérationnel. Revalider par le code et les tests actuels.

## 8. Modules — exigences détaillées

### 8.1 Analyze

Lecture seule. Rapporter conteneur/codec, durée, fréquence, canaux/layout, profondeur/format d'échantillon si exposés, débit si pertinent, LUFS intégré, LRA, true peak, erreurs de décodage et diagnostics disponibles. FFprobe pour les propriétés ; FFmpeg EBU R128 pour les mesures. Valeurs indisponibles = null / « non mesuré ». Formats ciblés : WAV, FLAC, MP3, M4A/AAC, AIFF/AIF, OGG et Opus, selon capacités runtime.

### 8.2 Cleaning

Distinct de Enhance et Master. Analyser d'abord, afficher les problèmes détectés et les corrections possibles, puis laisser l'utilisateur sélectionner chaque opération. Pistes possibles, indépendantes : clics/pops, DC offset, silence, réparation de canaux, réduction de bruit, de-click. Rendu vers un nouveau fichier et vérification. Aucun nettoyage automatique caché.

### 8.3 Mastering — migration prioritaire MFTH

Le module Master UAO doit réutiliser le travail de mastering déjà réalisé dans **MFTH Audio Engine V9**. Il ne faut pas recommencer la conception du moteur depuis zéro, ni substituer une chaîne théorique générique au moteur existant.

Référence technique principale de migration :
- dépôt `zuinemahmoud/MFTH`, branche `main` ;
- fichier `mfth-v9.py` : moteur V9 historique, à auditer et porter ;
- `MFTH_AUDIO_ENGINE.py` : moteur MFTH central présent dans le dépôt ; son rôle/version et relation avec V9 doivent être vérifiés dans le code et l'historique Git avant sélection de fonctions ;
- V10 est une version ultérieure/historique distincte. Elle n'est pas le point de départ demandé pour le module UAO. Ne pas imposer V10 ni fusionner ses traitements avec V9.

Travail exigé :
1. Lire `AI_CONTEXT.md` UAO et ce cahier avant toute intervention.
2. Récupérer depuis GitHub la version exacte V9 et son historique utile.
3. Cartographier les fonctions, paramètres, filtres, mesures, dépendances, validations, sorties, transactions et effets de bord.
4. Distinguer le cœur DSP réellement utilisé des fonctions MFTH spécifiques : identité, chemins Android MFTH, IDs, registres, clés, watermark, fingerprints, tags fixes, organisation de production.
5. Porter le moteur V9 dans une architecture UAO propre sans modifier le dépôt MFTH.
6. Préserver la chaîne DSP V9 lors du premier portage ; aucune modification sonore ne doit être faite sans comparaison, preuve et validation explicite.
7. Adapter les chemins, profils, noms, rapports et paramètres à UAO ; ne pas imposer l'identité MFTH.
8. Ajouter tests synthétiques, tests de non-régression, tests FFmpeg/FFprobe et contrôles d'intégrité source/sortie.
9. Mesurer le fichier réellement rendu, pas seulement les paramètres demandés.
10. Documenter exactement toute divergence entre MFTH V9 et le port UAO.

Le moteur doit séparer : analyse d'entrée, DSP, rendu, mesure post-rendu, correction/itération si la logique V9 le prévoit, encodage, vérification d'intégrité, rapport et finalisation atomique. Les profils et cibles doivent être explicites et configurables. Les valeurs MFTH ne deviennent jamais des valeurs universelles par défaut.

**Protection absolue :** originaux immuables, aucune sortie écrasée, espace temporaire isolé, hash source avant/après, échec explicite, pas de faux SUCCESS. Les fonctions annexes MFTH ne sont portées que dans leurs modules UAO dédiés après audit.

### 8.4 Enhance

Module créatif/technique distinct. Chaque effet est facultatif, expliqué, sélectionnable et testable. Aucun DSP implicite.

### 8.5 Compare

Lecture seule, exactement deux fichiers, ordre référence puis candidat. Compare les valeurs disponibles : durée, fréquence, canaux, profondeur, débit, LUFS, LRA, true peak, conteneur, codec, layout et format d'échantillon. Deltas = candidat moins référence. Valeurs absentes conservées comme inconnues avec avertissements. Aucun score artistique ou jugement subjectif.

### 8.6 Metadata / Artwork

Afficher les tags existants avant modification. L'utilisateur sélectionne les champs. Préserver les champs non concernés. Proposer les pochettes comme suggestions à confirmer. Ne jamais inventer artiste, label, éditeur, copyright, date ou droits. Écrire une nouvelle copie, relire tags et artwork et vérifier.

### 8.7 Fingerprint / identification

Adaptateur Chromaprint/fpcalc si installé. Empreintes et réponses de services privées par défaut. Identification en ligne facultative et soumise au consentement. Une recherche échouée ne modifie pas l'audio et ne bloque pas les autres modules.

### 8.8 Watermark

Ajout et vérification facultatifs via un outil pris en charge tel qu'audiowmark. Les clés restent locales, privées, jamais créées/remplacées sans autorisation explicite. Ne pas déduire la vérification du seul code retour. Un watermark n'est pas une preuve légale ni un dépôt de copyright.

### 8.9 Export / conversion

Choix explicite du format, profondeur, fréquence, canaux et débit. Expliquer les limites du lossy et de l'upsampling. Vérifier les propriétés finales ; ne jamais prétendre récupérer l'information perdue.

### 8.10 Rapports / historique

Rapport privé : date, module/version, hash et propriétés source, paramètres sélectionnés, versions des outils, sorties/hashes, vérifications, avertissements, erreurs et statut. Les rapports restent locaux par défaut. Les diagnostics publics doivent être explicitement demandés et expurgés de chemins personnels, profils, audio, clés, tokens, fingerprints et données privées.

## 9. Référence de migration MFTH — patrimoine technique

MFTH est un projet séparé et une source technique. UAO doit en extraire les éléments utiles, pas copier l'application complète ni son identité.

### 9.1 À auditer et réutiliser si validé

- FFprobe pour propriétés et validation des flux audio.
- FFmpeg pour mesure EBU R128, rendu et vérification de décodage.
- Chaîne DSP et logique de mastering de V9, conservées à l'identique au premier port.
- Corrections de loudness en passes mesurées, si présentes et validées dans V9.
- Contrôle True Peak / LUFS / LRA après rendu.
- Production FLAC 24 bits / 48 kHz si c'est la sortie V9 vérifiée.
- SHA-256, détection de doublons, noms sans collision.
- Espaces temporaires, écritures atomiques, locks, registres d'état et isolation par piste.
- Vérification de tags et artwork, fingerprints et watermark uniquement comme modules séparés et après audit.

### 9.2 Ne jamais universaliser

Identité Mahmoud Zuine / MFTH Studio / Made in Morocco / MUSIC FROM THE HEART, IDs MFTH, clés, payloads, registres, chemins `/storage/emulated/0/MFTH`, structure Singles/Albums, tags légaux fixes, profils et cibles de mastering MFTH. Les valeurs doivent provenir du profil/projet UAO et d'un choix explicite.

### 9.3 DSP protégé

Ne pas fusionner des chaînes provenant de versions différentes. Ne pas modifier EQ, compression, multibande, Mid/Side, exciter, widening, limiter ou loudness target sans audit comparatif. Toute amélioration doit fournir : chaîne exacte, raison, fichiers synthétiques, mesures avant/après, écoute/validation humaine si nécessaire, et preuve de non-dégradation. Un gain de volume seul n'est pas une amélioration.

## 10. Sécurité et qualité technique

- Configuration privée sous `~/.config/uao-system/`, permissions owner-only, écritures atomiques.
- Rejeter les symlinks et configurations malformées.
- Racines source et destination séparées et non imbriquées.
- Hash source avant/après toute écriture.
- Sorties uniques, pas d'écrasement.
- Espaces temporaires isolés et nettoyés après succès/échec.
- Appels externes sous forme de listes d'arguments, jamais shell construit depuis l'entrée utilisateur.
- Timeouts et sorties de logs bornées.
- Secrets, tokens, audio, rapports privés, profil, clés et empreintes privées exclus de Git.
- Tests sur audio synthétique uniquement ; jamais utiliser les masters réels comme fixtures.
- Tests de non-régression après chaque module.
- Mode monochrome, `NO_COLOR` et redimensionnement terminal gérés.
- Une interruption ne doit pas laisser de sortie faussement validée.

## 11. Compatibilité et dépendances

Cœur Python >= 3.10, léger et sans dépendance obligatoire si possible. FFmpeg/FFprobe comme adaptateurs principaux. Outils optionnels : Mutagen, fpcalc/Chromaprint, audiowmark et bibliothèques DSP spécialisées. Détection des dépendances par module : l'absence de watermark ne doit pas désactiver Analyze ou Library. Termux est une cible de première classe.

## 12. Tests et critères d'acceptation

- Tests unitaires isolés, données synthétiques.
- Tests de chemins, symlinks, permissions, collisions, écritures atomiques.
- Vérification du hash source avant/après.
- Tests de panne et d'interruption.
- Tests avec dépendances présentes et absentes.
- Tests d'intégration FFmpeg/FFprobe sur fichiers synthétiques.
- Mesure post-rendu sur le fichier final.
- Vérification FLAC (codec, fréquence, profondeur, canaux, durée, intégrité).
- Tests de lots avec échec isolé.
- Tests CLI et navigation sans couleur / `NO_COLOR`.
- Tests de non-régression Analyze et Compare après intégration de Master.
- Toute fonction est « disponible » seulement après tests appropriés et documentation alignée.

## 13. Phases de développement

1. Gouvernance, documentation, architecture et diagnostics.
2. Bibliothèque, recherche, sélection et navigation.
3. Orchestrateur, rapports et historique.
4. Analyze.
5. Compare.
6. Master : portage contrôlé du moteur MFTH V9.
7. Cleaning.
8. Metadata / Artwork.
9. Enhance.
10. Fingerprint.
11. Watermark.
12. Export.
13. Lots, intégration, sécurité, performance et ergonomie Termux.

L'ordre peut évoluer si une dépendance technique l'impose, mais toute modification doit être justifiée et documentée.

## 14. Procédure de diagnostic et partage

Le propriétaire peut exécuter un script Termux consolidé qui :
- vérifie dépôt, branche, commit, état Git, Python, dépendances, structure, tests et fichiers de documentation ;
- produit un rapport texte daté dans `~/UAO-DATA/REPORTS/` ou un dossier diagnostics dédié ;
- exclut audio, secrets, tokens, profil, configuration privée, chemins absolus personnels et rapports de production ;
- effectue une revue de sécurité des données du rapport ;
- prépare le rapport expurgé pour publication dans le dépôt uniquement après confirmation du propriétaire ;
- publie avec Git depuis le Termux du propriétaire, jamais depuis une IA.

Aucun diagnostic public ne doit contenir les sorties de `env`, les fichiers `.env`, tokens, clés, données audio, profil ou contenu privé. Le script de diagnostic doit être non destructif et ne doit pas modifier le moteur audio.

## 15. Journal des décisions et livraisons

Chaque entrée contient date, décision/travail, fichiers touchés, tests, résultat, limites, état Git (commit si vérifié) et prochaine étape. Les deux documentations sont actualisées dans la même livraison.

### 2026-12-21 — État initial consolidé et migration V9 clarifiée

- Dépôt UAO : `zuinemahmoud/UAO-System`, `main`.
- Dernier commit connu avant la mise à jour documentaire : `64bbd37`, Compare en lecture seule.
- Dernière suite connue : 40 tests réussis.
- MFTH est séparé ; le moteur MFTH existe déjà.
- Correction majeure : Master UAO doit porter le moteur MFTH Audio Engine V9 existant. V10 n'est pas le point de départ. Pas de réécriture depuis zéro.
- `AI_CONTEXT.md` devient la première lecture obligatoire de chaque IA/session.
- Le propriétaire seul exécute les commandes Git de publication depuis Termux.
- Cette livraison documentaire et le diagnostic initial restent à publier et vérifier par le propriétaire.

### À compléter lors de chaque nouvelle tâche

- Date :
- Décision / changement :
- Fichiers modifiés :
- Tests exécutés et résultats :
- Limites / risques :
- Commit GitHub vérifié :
- Prochaine action :
