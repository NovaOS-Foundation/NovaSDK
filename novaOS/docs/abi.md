# ABI native NovaOS v1 — v0.7.0

[Index des appels noyau, des opérations de service et des fonctions du SDK](registre-abi.md) · [Qualification initiale du registre ABI v1](qualification-registre-abi-v1.md) · [Qualification intégrée des 46 sélecteurs et des ELF v0.20.0](integration-abi-tmp-v0.21.0.md).

Les numéros proviennent du [registre canonique](../abi/syscalls.toml). Le noyau et le SDK Rust utilisent son produit `abi/native.rs`. Les deux architectures utilisent des mots de 64 bits et un ordre little-endian. Un sélecteur vaut `(1 << 16) | opération`. Un appelant peut reconnaître une version incompatible avant d’interpréter sa réponse. Les valeurs attribuées dans cette version sont fixes. Une rupture future exige une nouvelle version et une notice de migration.

La v0.8.0 ajoute les sélecteurs `0x10020` à `0x10029`. Les appels ci-dessous conservent leurs valeurs et leur convention de retour. [Extension IPC](ipc-abi.md)

Le port privé du pilote utilise `0x10040`. La préparation de v0.11.0 attribue `0x10041` à `HEAP_RESIZE`. Cette extension publique traite les bornes en octets du tas privé avec les conventions de registres ci-dessous. Le troisième argument réservé doit être nul. [Contrat, erreurs et qualification du tas](novafs-integration-v0.11.0.md#tas-privé-et-abi)

La v0.13.0 attribue `0x10042` à `SPAWN` et `0x10043` à `CONSOLE`. Ces appels utilisent les mêmes registres et conventions de retour sur les deux architectures. [Lancement, arguments et droits du terminal](cli-v0.13.0.md#contrat-de-lancement-et-de-console)

La v0.16.2 ajoute le sélecteur de présentation 65 à `CONSOLE`. Il exige les droits conjoints du propriétaire de la session interactive. [Opérations et bornes](vi-v0.16.2.md#contrat-terminal)

La v0.25.1 attribue `0x1007d` à `RANDOM_FILL`. L’appel remplit de 1 à 256 octets d’un tampon inscriptible du processus avec le générateur cryptographique du noyau. Le troisième argument doit être nul. Sans générateur matériel en état, l’appel répond `REFUSED`. [Contrat, erreurs et usage](alea-v0.25.1.md)

La v0.25.2 attribue `0x1007e` à `SYSCALL_FILTER`. L’appel restreint définitivement les appels permis au processus et à ses futurs enfants ; un appel filtré ou hors de la table termine le processus. [Contrat et usage](filtrage-v0.25.2.md)


## Appel et retour

| Architecture | Instruction | Sélecteur | Arguments a, b, c | Retour statut, valeur |
| --- | --- | --- | --- | --- |
| x86_64 Ring 3 | `syscall` | RAX | RDI, RSI, RDX | RAX, RDX |
| AArch64 EL0t | `svc #0x4e` | x8 | x0, x1, x2 | x0, x1 |

Les arguments inutilisés sont ignorés. Un succès renvoie le statut zéro. En cas d’erreur, la valeur est zéro. Sur x86, RCX et R11 sont détruits par l’instruction. Les autres GPR hors résultats, RSP et les sélecteurs de données sont préservés. Les drapeaux arithmétiques et DF sont conservés, IF est imposé et IOPL reste nul. Sur ARM, x2 à x30, SP_EL0, TPIDR_EL0 et NZCV sont préservés. Le retour utilise EL0t et autorise les IRQ. Les routines de l’image indépendante dans `user/gate.rs` montrent comment déclarer les registres et les effets mémoire à Rust.

| Sélecteur | Appel | Arguments | Valeur en cas de succès |
| --- | --- | --- | --- |
| `0x10001` | `process_id` | Aucun | Numéro du processus courant |
| `0x10002` | `thread_id` | Aucun | Numéro de génération unique du thread courant |
| `0x10003` | `thread_yield` | Aucun | Zéro, à la reprise du thread |
| `0x10004` | `process_exit` | a = code de sortie u64 | Terminaison définitive |
| `0x10005` | `process_wait` | a = clé d’attente, b = adresse du résultat, c = 32 | 32 octets écrits |
| `0x10006` | `debug_write` | a = adresse des octets, b = longueur | Nombre d’octets acceptés |

`debug_write` accepte de 1 à 256 octets ASCII entre `0x20` et `0x7e`. Le noyau copie et filtre le message avant d’ajouter son préfixe PID et sa fin de ligne. Le quota est de seize messages acceptés pour la durée de vie du processus. Un message rejeté ne consomme aucune unité.

| Statut u64 | Signification |
| ---: | --- |
| 0 | Succès |
| 1 | Version du sélecteur inconnue |
| 2 | Numéro inconnu dans la version 1 |
| 3 | Longueur, alignement ou texte invalide |
| 4 | Plage utilisateur inaccessible ou permission matérielle insuffisante |
| 5 | Droit absent, incorrect ou déjà consommé |
| 6 | Quota de diagnostics atteint |

## Résultat d’attente et droits

`WaitInfo` est alignée sur 8 octets et mesure exactement 32 octets. Le noyau sérialise les champs individuellement. Aucun remplissage de pile, adresse noyau ou descripteur interne n’est copié.

| Offset | Type | Champ |
| ---: | --- | --- |
| 0 | u32 | Version, actuellement 1 |
| 4 | u32 | Taille, actuellement 32 |
| 8 | u64 | Identifiant du processus terminé |
| 16 | u64 | Nature de la terminaison, 0 pour une sortie, 1 pour une faute |
| 24 | u64 | Code de sortie, ou zéro en cas de faute |

Le lanceur de confiance peut transférer son droit unique de suivi à un nouveau processus. La référence interne contient le slot et la génération de la cible. Son type `WaitRight` autorise exclusivement l’attente. La clé transmise au programme est comparée à celle installée dans le processus appelant avant la résolution de l’objet. Connaître le PID ou la clé d’un autre processus ne confère aucun droit.

Une cible vivante fait bloquer l’appelant. L’inscription et la vérification du prédicat sont atomiques sur CPU0. Après collecte des pages et de la pile, le collecteur réveille le détenteur. Un droit conservé maintient le statut de terminaison disponible après la restitution des pages. Le noyau consomme le droit après une copie réussie. Une adresse devenue invalide rend l’erreur 4 et permet une nouvelle attente avec une autre destination. La fin du détenteur libère un droit inutilisé. Les droits sont accordés à la création vers un objet plus ancien. La v1 possède un emplacement d’attente par processus.

## Frontière de privilèges

Sur x86, STAR sélectionne le code noyau `0x28` et la base de retour `0x40`. Les sélecteurs de retour CPL3 sont `0x53` pour CS et `0x4b` pour SS. LSTAR contient l’adresse de la porte assembleur. FMASK masque notamment IF, TF, DF et AC. EFER.SCE est activé après les MSR. Dès l’entrée, le stub sauvegarde le RSP utilisateur dans un mot superviseur propre au BSP et charge RSP0 depuis le TSS avant son premier accès à la pile. NMI et erreur machine disposent d’une IST terminale pour couvrir cette fenêtre. [Manuel système Intel, SYSCALL et SYSRET](https://cdrdv2-public.intel.com/874249/253668-090-sdm-vol-3a.pdf)

Le PC doit appartenir à la page RX privée et SP à la pile du processus, sommet inclus. Ces pages restent possédées pendant l’appel. Sur un cadre valide, le retour ordinaire emprunte `sysretq`. TF ou DF empruntent `iretq` sur un cadre intégral validé. Une adresse invalide termine le processus sur sa pile noyau. SYSENTER demeure désactivé. Le noyau active SMAP et SMEP si CPUID les annonce.

Sur ARM, le vecteur synchrone venant d’EL0 sauvegarde tous les GPR, ELR, SPSR, SP_EL0 et TLS sur SP_EL1 avant le dispatch. Il contrôle le mode enregistré, la classe SVC64 et l’immédiat. Le PC de retour doit aussi être aligné sur 4 octets, SP sur 16. Le retour `eret` reconstruit un SPSR EL0t. Si le processeur annonce FEAT_PAN, le noyau active PAN et configure SCTLR_EL1.SPAN pour sa réactivation à l’exception. [Modèle d’exceptions Arm](https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Learn%20the%20Architecture/Exception%20model.pdf) · [Registre PAN](https://developer.arm.com/documentation/ddi0601/latest/AArch64-Registers/PAN--Privileged-Access-Never)

Les interruptions sont réautorisées après la sauvegarde du contexte. Une préemption matérielle, une cession ou une attente suspendent alors la pile noyau privée. Les deux portes masquent les IRQ avant de restaurer les registres et la pile utilisateur.

## Copies utilisateur

`copy_from_user` et `copy_to_user` bornent la longueur, vérifient l’addition de l’adresse et rejettent la moitié haute. Pour chaque page, elles vérifient la propriété du mapping, les entrées parentes, le descripteur matériel de feuille, les permissions et l’appartenance du cadre à la RAM gérée. Les primitives traduisent au plus deux segments pour une opération de 256 octets.

La validation complète et le transfert par le HHDM superviseur s’effectuent sous le même verrou mémoire, IRQ locales masquées. Aucune adresse traduite n’en sort. Une seconde page absente laisse la destination intacte. Une opération bloquante conserve uniquement l’adresse numérique, refait la traduction après le réveil et vérifie à nouveau les permissions. [Sondes QEMU et mesures physiques](mesures-v0.7.0.md)

## Migration et limites

Les binaires de démonstration v0.6.0 utilisant `int 0x81` ou `svc #0x51` doivent être recompilés. L’image livrée utilise les six sélecteurs natifs. Le système reste mono-CPU, avec un seul thread utilisateur créé par processus et un espace à adresses fixes. Le mot de transition x86, la synchronisation locale et les invalidations de TLB devront évoluer pour plusieurs CPU. Le quota du journal est par processus. Les validations portent sur QEMU TCG et l’isolation architecturale.


## Observation de la session depuis v0.16.3

`PROCESS_SAMPLE` (0x10045) exige le droit local `OBSERVE_SESSION` (0x80) attribué à la création du lanceur interactif. Les arguments sont un indice, une adresse utilisateur et une taille de 24 octets. L’indice 0 sélectionne l’appelant. L’indice 1 sélectionne l’enfant que son droit d’attente désigne encore, y compris après sa sortie et avant la collecte. Le noyau vérifie le droit avant de consulter la cible. Pour un objet présent, il copie trois entiers u64 little-endian (PID, vivant = 1 ou terminé = 0, pages privées de 4 Kio) et renvoie 1. Lorsque l’enfant est absent il renvoie 0 sans écrire. Un indice inconnu ou une taille incorrecte donnent BAD_ARGUMENT. Une destination inaccessible pour un objet présent donne BAD_ADDRESS. Le lancement d’un ELF filtre les ports transmis et exclut le droit d’observation. La fin de la session détruit l’autorité du lanceur. [Définitions natives](../abi/terminal.rs) · [Qualification](nsh-v0.16.3.md)

Sur le port SCREEN, FRESH_LINE (6) termine la ligne si le dernier texte du terminal la laisse ouverte. CLEAR_SCREEN (7) efface l’écran et place le curseur en haut à gauche. L’entrée en écran alternatif conserve l’état de ligne de l’écran principal. À la sortie, le terminal restaure cet état pour une reprise à la bonne ligne. Ces deux nouvelles actions exigent les droits INPUT, OUTPUT et EDIT du propriétaire du terminal et un argument nul.

Le port CONSOLE `ACCOUNTS` (66) porte une demande au service des comptes d'un PC. L'adresse désigne un tampon de 4 096 octets (`ACCOUNT_BYTES`), l'argument la longueur de la demande, de 1 à 4 096 : la réponse prend sa place et l'appel rend sa longueur. Le module `accounts` décrit les opérations, les états et le format. L'appel exige INPUT, OUTPUT et EDIT, donc un programme lancé par `nsh` reçoit DENIED. Il attend la fin de la demande, saisie comprise. Aucun mot de passe n'y passe : le noyau le fait saisir et le remet au seul service. Il rend REFUSED hors d'un PC, et REVOKED si le service est arrêté. Disponible depuis NovaOS v0.26.5.

Le service fichier garde des droits sur le volume d'un compte de PC. `ACCESS` (31) les lit, avec le handle et le nom facultatif de STAT et LOOKUP_AT : nom du propriétaire et du groupe sur 32 octets chacun, mode sur deux octets, puis 1 si l'objet a ses propres droits. `SET_ACCESS` (32) change le mode, le groupe ou le propriétaire d'un chemin transmis par PATH_FRAGMENT. Il n'appartient qu'à la session principale : une vue déléguée à un programme reçoit DENIED. Sur un volume sans droits, les deux rendent UNSUPPORTED. Les autres opérations rendent DENIED quand un droit manque, et le vérifient à chaque accès. Disponible depuis NovaOS v0.26.6. [Règles](fichiers-v0.26.6.md)

Depuis NovaOS v0.26.7, `ACCESS` ajoute un octet de protection : en clair, chiffré, surprotégé fermé ou ouvert, et si l'objet est une copie. `SEAL` (33) appartient aussi à la session principale. Il pose une demande sur un chemin : surprotéger, ouvrir à un programme désigné par son rang dans `terminal::PROGRAMS`, ou rendre une copie ordinaire. S'il rend 1, `AUTHORIZE` (18) du port `ACCOUNTS` fait poser la question par le noyau. `SEAL` exécute ensuite la demande. Ni l'un ni l'autre ne rend de clé, et une ouverture ne sert qu'au prochain lancement de ce programme. Un objet surprotégé et fermé rend SEALED, un contenu altéré rend ALTERED. `DURATION` (19) et `RECOVERY` (20) règlent la durée des accords et remplacent le code de secours. [Règles](chiffrement-v0.26.7.md)

Le port CONSOLE `TASK` (67) sert aux tâches planifiées d'un PC. Dans une tâche, il remet à `nsh` son compte, son environnement et sa commande, dans un tampon de 24 Kio (`TASK_BYTES`). Dans une session, `TASK_FINISH` laisse dix secondes à la tâche en cours avant la fermeture, et `TASK_WATCH` garde ouverte une session réservée aux tâches. Tout autre programme reçoit DENIED. `TABLE_READ` (21), `TABLE_WRITE` (22) et `TABLE_DELETE` (23) du port `ACCOUNTS` lisent, remplacent et suppriment une table de tâches : la sienne, ou celle d'un autre pour un administrateur. INPUT avec l'argument `INPUT_IDLE` rend WOULD_BLOCK si des tâches attendent alors que personne n'est connecté ni ne tape. Sur le port SCREEN, `ERASE_LINES` (8) efface la ligne du curseur et celles du dessus, au nombre donné. Disponible depuis NovaOS v0.26.8. [Règles](taches-v0.26.8.md)

Un port CONSOLE de `STYLE` (0x100) à 0x13f écrit un texte mis en forme : `STYLE_BOLD` (0x10) pour le gras, `STYLE_UNDERLINE` (0x20) pour le souligné depuis NovaOS v0.26.8, `STYLE_COLOR` (0x08) avec une couleur ANSI de 0 à 7 dans les trois bits de poids faible. L’adresse, la longueur et les caractères admis sont ceux d’OUTPUT. La forme s’arrête avec le texte : aucun état ne reste dans le terminal. L’appel exige INPUT, OUTPUT et EDIT, donc un programme lancé par `nsh` reçoit DENIED et ne peut pas imiter l’invite. Une forme vide, une couleur sans `STYLE_COLOR` ou un autre bit donnent BAD_ARGUMENT. Disponible depuis NovaOS v0.26.4.

## Extension expérimentale de la phase 1 de v0.20.0

Les sélecteurs natifs `0x10060` à `0x10068` couvrent les membres d’un processus, leur TLS et leurs attentes. Le noyau valide désormais le retour utilisateur sur la pile du membre appelant. [Contrat, droits et qualification](rust-threads-v0.20.0.md#contrat-des-appels-natifs)

Le SDK 0.2.0 reprend la même convention de jonction `THREAD_JOIN(droit, 0, 0)`. Une attente annulée conserve le droit de collecte du processus. Le nouveau wrapper Rust permet à son propriétaire de le transmettre. Le délai relatif est une opération de `THREAD_WAIT` sur un mot atomique. [Propriété et qualification de phase 2](rust-sdk-phase2-v0.20.0.md)

## Développement v0.21.0 · identité d’instance

La branche de phase 1 ajoute une extension interne à l’ABI v1. Les binaires v0.20.0 conservent leurs sélecteurs, leurs structures et leurs conventions de retour. Le SDK public 0.2.0 garde son contrat de compatibilité. Le numéro local reste disponible. Les opérations expérimentales sensibles exigent désormais le triplet BootID, InstanceID et génération, en plus des droits de l’appelant. [Contrat des instances](reconciliation-v0300/contrat-instances-services.md) · [Sélecteurs actuels et qualification du BootID](bootid-phase1-v0.21.0.md)
