# NovaSDK · Extraction autonome du lot 03

[English](README.en.md) · [Dossier MOE](migration/README.md) · [Commandes](migration/replay.md) · [Documents dans leur contexte](migration/sources.md)

Le SDK fournit la bibliothèque Rust `nova-system` 0.2.3, les interfaces C et C++ existantes et les contrats clients NovaOS v1. Le SHA du dépôt identifie cette extraction MIT. La 0.2.1 corrige l’archive et ajoute les modules `random` et `filter`. La 0.2.2 rend les applications ARM exécutables sur un processeur qui contrôle les sauts indirects ([guide](novaOS/docs/sdk-rust-v0.25.3.md)). Le raccordement au monorepo attend la décision MOE.

| Chemin | Contenu |
|---|---|
| `novaOS/abi`, `novaOS/scripts` | Registres, définitions de trames, génération Rust et C |
| `novaOS/libs/nova-system` | Crate sans bibliothèque standard, liaisons et en-têtes |
| `novaOS/user`, `components/libraries` | Porte d’appel, modules partagés nécessaires et témoins clients |
| `novaOS/tests`, `novaOS/docs` | Exemples, contrats, contrôles et preuves datées |
| `distribution` | Livraison historique Rust, manifeste et recette d’origine |
| `migration`, `tools` | Correspondance des révisions, contrôles, construction isolée |

Construire avec [la recette du kit courant](migration/replay.md). Le paquet historique 0.2.0 correspond à une révision antérieure. Les renvois et commandes des documents importés conservent leur contexte d’origine. Les expériences T3 et les profils réseau gardent leurs limites de qualification.
