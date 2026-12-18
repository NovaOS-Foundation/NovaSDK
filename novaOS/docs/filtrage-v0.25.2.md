# Filtrage des appels système (v0.25.2)

`SYSCALL_FILTER` (`0x1007e`) restreint définitivement les appels permis au processus appelant. Arguments : masque bas, masque haut, zéro. Le bit *n* du masque de 128 bits désigne le sélecteur `0x1_0000 + n` de l’ABI v1.

- La restriction est cumulative : le nouveau masque est l’intersection avec l’ancien. Aucun appel ne peut rendre un droit retiré.
- `PROCESS_EXIT` et `SYSCALL_FILTER` restent toujours permis.
- Les processus lancés ensuite héritent du masque de leur créateur. Les fils d’exécution partagent celui du processus.
- Un appel filtré termine le processus, avec la faute `ABI` de cause `filtre`. Il ne renvoie pas d’erreur, afin qu’un code compromis ne puisse pas sonder les appels permis.
- Erreur : `BAD_ARGUMENT` si le troisième argument n’est pas nul.

API Rust : `nova_system::filter::{Calls, restrict}`.
