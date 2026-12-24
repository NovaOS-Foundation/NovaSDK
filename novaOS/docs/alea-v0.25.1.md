# Aléa cryptographique pour les programmes — v0.25.1

[English](alea-v0.25.1.en.md) · [ABI publique](abi.md) · [Index du registre](registre-abi.md)

## Contrat

| Élément | Valeur |
|---|---|
| Sélecteur | `RANDOM_FILL = 0x1007d` (module `native`) |
| Arguments | adresse du tampon, longueur de 1 à `RANDOM_MAX` (256), zéro |
| Résultat | longueur remplie |
| Droits | aucun droit additionnel ; tout processus peut l’appeler, y compris un thread secondaire |
| Erreurs | `BAD_ARGUMENT` (longueur nulle ou supérieure à 256, troisième argument non nul) ; `BAD_ADDRESS` (plage absente, non inscriptible ou hors de l’espace utilisateur) ; `REFUSED` (aucune source fiable, depuis la v0.25.3) |
| API Rust | `nova_system::random::fill(&mut [u8])` (découpe par morceaux de 256 octets) et `nova_system::random::u64()` |

Le tampon n’est jamais rempli partiellement : en cas d’erreur, aucun octet n’est écrit.

## Source de l’aléa

L’appel exige un générateur matériel en état : RDSEED ou RDRAND sur x86_64, RNDR sur AArch64. Sans lui, il répond `REFUSED` jusqu’au redémarrage. Un programme ne doit alors créer ni clé ni nonce, et ne doit pas se rabattre sur un générateur local.

Le noyau tient un générateur ChaCha20 à effacement de clé après chaque demande. La graine initiale combine par SHA-256 l’instruction matérielle disponible (RDSEED/RDRAND sur x86_64, RNDR sur AArch64), les glissements KASLR et HHDM tirés par le chargeur, la gigue du compteur de cycles, puis l’identifiant de démarrage. Ce dernier est lisible par tout programme et ne rend donc pas la source fiable. Chaque demande réinjecte un échantillon matériel quand il existe.

## Usage

TLS, SSH, nonces, sels et clés éphémères (programmes réseau prévus à partir de v0.26.1) doivent employer cet appel plutôt qu’un générateur local à graine fixe.
