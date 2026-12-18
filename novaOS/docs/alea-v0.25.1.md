# Aléa cryptographique pour les programmes — v0.25.1

[English](alea-v0.25.1.en.md) · [ABI publique](abi.md) · [Index du registre](registre-abi.md)

## Contrat

| Élément | Valeur |
|---|---|
| Sélecteur | `RANDOM_FILL = 0x1007d` (module `native`) |
| Arguments | adresse du tampon, longueur de 1 à `RANDOM_MAX` (256), zéro |
| Résultat | longueur remplie |
| Droits | aucun droit additionnel ; tout processus peut l’appeler, y compris un thread secondaire |
| Erreurs | `BAD_ARGUMENT` (longueur nulle ou supérieure à 256, troisième argument non nul) ; `BAD_ADDRESS` (plage absente, non inscriptible ou hors de l’espace utilisateur) |
| API Rust | `nova_system::random::fill(&mut [u8])` (découpe par morceaux de 256 octets) et `nova_system::random::u64()` |

Le tampon n’est jamais rempli partiellement : en cas d’erreur, aucun octet n’est écrit.

## Source de l’aléa

Le noyau tient un générateur ChaCha20 à effacement de clé après chaque demande. La graine initiale combine par SHA-256 l’instruction matérielle disponible (RDSEED/RDRAND sur x86_64, RNDR sur AArch64), les glissements KASLR et HHDM tirés par le chargeur, la gigue du compteur de cycles, puis la graine UEFI de l’identifiant de démarrage. Chaque demande réinjecte un échantillon matériel quand il existe.

## Usage

TLS, SSH, nonces, sels et clés éphémères (programmes réseau prévus à partir de v0.26.1) doivent employer cet appel plutôt qu’un générateur local à graine fixe.
