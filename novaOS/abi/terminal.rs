//! Extension additive de l'ABI native. Les numéros du catalogue désignent des ELF statiques.
include!("generated/terminal.rs");
pub const INPUT: u8 = 1;
pub const OUTPUT: u8 = 2;
pub const ERROR: u8 = 4;
/// Style du nom d’un répertoire sur le terminal série, exige OUTPUT.
pub const DIRECTORY_COLOR: u8 = 64;
/// Présentation VT réservée au propriétaire de la session interactive (INPUT | OUTPUT | EDIT).
pub const SCREEN: u8 = 65;
/// Comptes du PC, réservé au propriétaire de la session interactive. `adresse` désigne un tampon
/// de ACCOUNT_BYTES octets : une demande de `longueur` octets y est remplacée par la réponse, dont
/// la longueur est rendue. Format : module `accounts`. Aucun mot de passe n'y passe.
pub const ACCOUNTS: u8 = 66;
pub const ACCOUNT_BYTES: usize = 4096;
/// Texte mis en forme : le port vaut STYLE, plus STYLE_BOLD ou STYLE_UNDERLINE, plus une
/// couleur. Réservé au propriétaire de la session interactive (INPUT | OUTPUT | EDIT). La forme s'arrête avec le texte.
pub const STYLE: u64 = 0x100;
/// Couleur présente. Les trois bits de poids faible suivent l'ordre ANSI, de noir (0) à blanc (7).
pub const STYLE_COLOR: u64 = 0x08;
pub const STYLE_BOLD: u64 = 0x10;
pub const STYLE_UNDERLINE: u64 = 0x20;
/// Mot de configuration de nsh sur un PC, zéro ailleurs.
pub const PC_SCREEN: usize = 10;
/// Sa session s'affiche à l'écran.
pub const ON_SCREEN: u64 = 1;
/// Il exécute une tâche planifiée, sans écran ni clavier.
pub const ON_SCHEDULE: u64 = 2;
/// Il garde la clé ouverte pendant que les tâches planifiées passent, puis se termine.
pub const ON_WATCH: u64 = 3;
/// Adresse d'une lecture INPUT que des tâches planifiées peuvent interrompre quand personne
/// ne tape : `WOULD_BLOCK`. Sans compte connecté seulement, à une invite vide.
pub const INPUT_IDLE: u64 = 1;
/// Tâches planifiées d'un PC. Avec un tampon de `TASK_BYTES` octets, la tâche en cours y lit
/// ce qu'elle doit faire : trois longueurs en u32, puis la réponse de `accounts::WHO`, son
/// environnement (« NOM=valeur » suivi d'un zéro) et sa commande.
pub const TASK: u8 = 67;
pub const TASK_BYTES: usize = 24 * 1024;
/// Fin d'une tâche qui n'a pas pu entrer dans son dossier de départ.
pub const TASK_NO_HOME: u64 = 0x100;
/// Adresses sans tampon. Avant de fermer la session : attend la tâche en cours, sans excès,
/// et n'en laisse plus commencer.
pub const TASK_FINISH: u64 = 0;
/// Attend qu'il n'y ait plus de tâche, ou que quelqu'un tape.
pub const TASK_WATCH: u64 = 1;
pub const ENTER_SCREEN: u64 = 0;
pub const LEAVE_SCREEN: u64 = 1;
pub const POSITION: u64 = 2;
pub const ERASE_EOL: u64 = 3;
pub const QUERY_SIZE: u64 = 4;
pub const READ_TIMED: u64 = 5;
pub const FRESH_LINE: u64 = 6;
pub const CLEAR_SCREEN: u64 = 7;
/// Efface la ligne du curseur, et `argument` lignes au-dessus. Le curseur revient à la
/// première, comme si elles n'avaient pas été écrites.
pub const ERASE_LINES: u64 = 8;
pub const MAX_AXIS: u16 = 999;
pub const EDIT: u8 = 8;
pub const LAUNCH: u8 = 16;
/// Autorité locale du shell. SPAWN ne la transmet pas aux enfants.
pub const OBSERVE_SESSION: u8 = 128;
/// PID, vivant (1) ou terminé (0), et nombre de pages privées de 4 Kio.
pub const SAMPLE_BYTES: usize = 24;
pub const QUALIFY: u8 = 32;
// Variantes du numéro de programme de SPAWN. Le sélecteur, les statuts et
// le descripteur ordinaire restent ceux de v1. Un lancement de flux ajoute
// la clé de contrôle après le dernier octet des arguments.
/// Droit local à usage unique. Seule cette forme accepte un thread secondaire.
pub const EXEC_TICKET: u64 = 2 << 32;
pub const PIPE_OPEN: u64 = 1 << 32;
pub const PIPE_CAT: u64 = PIPE_OPEN + 1;
pub const PIPE_WC: u64 = PIPE_OPEN + 2;
pub const PIPE_HEAD: u64 = PIPE_OPEN + 3;
// Marqueurs du champ de préparation réservés au banc CLI (QUALIFY).
pub const PIPE_PROBE_WAIT: u64 = u64::MAX;
pub const PIPE_PROBE_REVOKE: u64 = u64::MAX - 1;
pub const HEADER: usize = 40;
pub const ARG_MAX: usize = 2560;
pub const LINE_MAX: usize = 2048;
pub const ARG_COUNT: usize = 32;

/// Programmes du catalogue, au rang que SPAWN attend. Un nom vide n'est pas lancé par un
/// utilisateur.
pub const PROGRAMS: [&str; 15] =
    ["pwd", "ls", "cat", "head", "mkdir", "rm", "", "cp", "mv", "touch", "more", "wc", "tail", "rmdir", "vi"];

/// Demandes au service des comptes par le port ACCOUNTS.
///
/// Demande : un octet d'opération, puis ses champs, chacun précédé de sa longueur sur un octet.
/// Réponse : un octet d'état, un nombre u32 petit-boutiste, puis du texte UTF-8, une ligne par
/// objet, colonnes séparées par des tabulations. Le mot de passe est saisi par le noyau.
pub mod accounts {
    /// Compte connecté : nom, 1 pour un administrateur, groupes séparés par des virgules.
    pub const WHO: u8 = 1;
    /// Champ : nom.
    pub const LOGIN: u8 = 2;
    pub const LOGOUT: u8 = 3;
    pub const LOCK: u8 = 4;
    /// Champs : nom, puis « 1 » pour un administrateur, puis méthode exigée. Le premier compte est
    /// toujours administrateur.
    pub const ADD: u8 = 5;
    pub const DELETE: u8 = 6;
    pub const SUSPEND: u8 = 7;
    pub const RESUME: u8 = 8;
    /// Champ : nom, ou aucun pour son propre mot de passe.
    pub const PASSWORD: u8 = 9;
    pub const GROUP_ADD: u8 = 10;
    pub const GROUP_DELETE: u8 = 11;
    /// Champs : nom, groupe.
    pub const JOIN: u8 = 12;
    pub const LEAVE: u8 = 13;
    /// Champ : rang de la première ligne. Le nombre rendu est le total.
    /// Nom, 1 pour un administrateur, 1 si suspendu, groupes, méthode exigée, 1 si ses ports USB sont bloqués.
    pub const LIST: u8 = 14;
    /// Même champ. Heure UTC, action, auteur, cible, nombre.
    pub const AUDIT: u8 = 15;
    /// Champ : nom. Réponse de WHO.
    pub const ID: u8 = 16;
    /// Champ : nom. Identifiant du compte, en 32 chiffres hexadécimaux, pour lui donner un fichier.
    pub const REFERENCE: u8 = 17;
    /// Sans champ. Accord et mot de passe pour la demande que le service de fichiers vient
    /// de poser (`files::SEAL`), et qu'il décrit lui-même.
    pub const AUTHORIZE: u8 = 18;
    /// Champ : minutes pendant lesquelles un programme autorisé sur une donnée surprotégée
    /// n'a plus à redemander, zéro pour jamais. Sans champ, rend ce réglage.
    pub const DURATION: u8 = 19;
    /// Sans champ. Remplace son code de secours : l'ancien ne vaut plus rien.
    pub const RECOVERY: u8 = 20;
    /// Table crontab, en octets quelconques. Nom, vide pour la sienne, puis rang du premier
    /// octet voulu en u32. Le nombre rendu est la longueur totale.
    pub const TABLE_READ: u8 = 21;
    /// Nom de même, longueur totale et rang du morceau en u32, puis ce morceau. La table
    /// n'est remplacée qu'avec le dernier, en une fois.
    pub const TABLE_WRITE: u8 = 22;
    /// Nom de même.
    pub const TABLE_DELETE: u8 = 23;
    /// Sans champ. Noms des clés de sécurité de son compte, un par ligne.
    pub const KEYS: u8 = 24;
    /// Champ : nom de la clé. La première fait exiger une clé à chaque connexion.
    pub const KEY_ADD: u8 = 25;
    pub const KEY_REMOVE: u8 = 26;
    /// Champ : nom d'un compte, dont un administrateur retire les clés et les codes à 6 chiffres.
    pub const KEY_FREE: u8 = 27;
    /// Champs : nom, puis méthode exigée à partir de sa prochaine connexion, vide pour aucune.
    pub const REQUIRE: u8 = 28;
    /// Sans champ. Un si une application donne des codes à 6 chiffres pour ce compte.
    pub const TOTP: u8 = 29;
    /// Sans champ. Remplace ses clés de sécurité, s'il en a.
    pub const TOTP_ADD: u8 = 30;
    pub const TOTP_REMOVE: u8 = 31;
    /// Cartes à puce PIV, mêmes règles que `KEYS`, `KEY_ADD` et `KEY_REMOVE`. Les unes
    /// remplacent les autres.
    pub const CARDS: u8 = 32;
    pub const CARD_ADD: u8 = 33;
    pub const CARD_REMOVE: u8 = 34;
    /// Sans champ. Ports USB bloqués : 1 pour tout le serveur, plus 2 pour son compte.
    pub const USB_STATE: u8 = 35;
    /// Champ : nom d'un compte, ou aucun pour tout le serveur. Pour un administrateur.
    pub const USB_BLOCK: u8 = 36;
    pub const USB_ALLOW: u8 = 37;
    pub const TABLE_BYTES: usize = 16 * 1024;
    pub const DURATION_DEFAULT: u8 = 15;
    pub const DURATION_MAX: u8 = 60;

    pub const OK: u8 = 0;
    pub const FORBIDDEN: u8 = 1;
    /// Nom ou mot de passe faux, sans distinction.
    pub const FAILED: u8 = 2;
    /// Trop d'essais. Le nombre est l'attente en secondes.
    pub const WAIT: u8 = 3;
    pub const INVALID: u8 = 4;
    pub const EXISTS: u8 = 5;
    pub const MISSING: u8 = 6;
    pub const IN_USE: u8 = 7;
    pub const FULL: u8 = 8;
    pub const NO_MEMORY: u8 = 9;
    /// La clé des comptes n'est pas ouverte.
    pub const NO_KEY: u8 = 10;
    pub const UNREADABLE: u8 = 11;
    /// Écriture non confirmée. Tout le monde est déconnecté jusqu'à la réouverture de la clé.
    pub const UNCERTAIN: u8 = 12;
    /// Clé neuve, sans aucun compte.
    pub const EMPTY: u8 = 13;
    pub const CANCELLED: u8 = 14;
    pub const MISMATCH: u8 = 15;
    pub const CONNECTED: u8 = 16;
    pub const NOBODY: u8 = 17;
    /// Mot de passe trop court ou trop long.
    pub const PASSWORD_LENGTH: u8 = 18;
    /// Ce compte n'a pas de table crontab.
    pub const NO_TABLE: u8 = 19;
    /// Ce compte n'a pas de clé de sécurité.
    pub const NO_SECURITY_KEY: u8 = 20;
    /// Clé de sécurité retirée, muette ou pas touchée à temps.
    pub const KEY_GONE: u8 = 21;
    /// Clé sans FIDO2, sans hmac-secret, ou qui exige son code à chaque usage.
    pub const KEY_UNSUITABLE: u8 = 22;
    /// Elle exige son code PIN pour une inscription.
    pub const KEY_PIN: u8 = 23;
    pub const KEY_KNOWN: u8 = 24;
    /// Elle n'est pas inscrite pour ce compte.
    pub const KEY_UNKNOWN: u8 = 25;
    /// Sa réponse est mal formée, mal signée ou rejouée.
    pub const KEY_FALSE: u8 = 26;
    /// Un administrateur exige cette méthode.
    pub const REQUIRED: u8 = 27;
    pub const NO_TOTP: u8 = 28;
    /// L'heure du PC est inconnue : aucun code à 6 chiffres ne peut être vérifié.
    pub const NO_CLOCK: u8 = 29;
    pub const PIN_FALSE: u8 = 30;
    pub const PIN_BLOCKED: u8 = 31;
    /// Carte sans clé utilisable, préparée par un autre outil : NovaOS n'y crée rien.
    pub const CARD_MANAGED: u8 = 32;
    pub const CARD_UNSUITABLE: u8 = 33;
    pub const HEADER: usize = 5;
}

/// Un scalaire affichable tel quel sur le terminal. Les sauts de ligne sont traités par le flux.
pub fn printable(c: char) -> bool {
    !c.is_control()
        && !matches!(
            c,
            '\u{061c}' | '\u{200e}' | '\u{200f}'
            | '\u{202a}'..='\u{202e}' | '\u{2066}'..='\u{2069}'
        )
}
