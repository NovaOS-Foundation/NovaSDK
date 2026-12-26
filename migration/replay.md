## Reproduction hors ligne · Offline reproduction

Python 3.12+, Git, Rust stable 1.99.1 (rustup), `nightly-2026-12-18` + `rust-src` (build.py aarch64, dépendances de la bibliothèque Rust déjà en cache, voir le [guide](../novaOS/docs/sdk-rust-v0.25.3.md)), Apple Clang 21, `x86_64-unknown-none` et `aarch64-unknown-none-softfloat` préinstallés. Définir BUILD sur un répertoire privé existant de OS-build. Conserver 30 Gio libres. Utiliser un clone Git complet à la révision approuvée. Le registre local ne peut pas authentifier seul sa propre révision.

Preinstall the tools and targets above. Use a full checkout at a trusted commit and an existing private BUILD directory under OS-build with 30 GiB left free throughout. The local manifest cannot authenticate its own revision.

```sh
set -eu
: "${BUILD:?}"
work=$(mktemp -d "$BUILD/sdk03.XXXXXXXX")
export TMPDIR="$work/" PYTHONDONTWRITEBYTECODE=1 CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0
export RUSTUP_TOOLCHAIN=stable
py=$(command -v python3)
"$py" -B -c 'import sys; assert sys.version_info >= (3, 12)'
export PATH="$(dirname "$(rustup which --toolchain stable rustc)"):/usr/bin:$PATH"
unset CARGO_TARGET_DIR RUSTFLAGS CARGO_ENCODED_RUSTFLAGS RUSTC_WRAPPER RUSTC_WORKSPACE_WRAPPER NOVA_RUST_TOOLCHAIN
"$py" -B tools/verify.py "$work"
"$py" -B tools/layout.py > "$work/layouts.json"
cmp migration/layouts.json "$work/layouts.json"
"$py" -B tools/kit.py "$work/kit"
(cd "$work/kit" && "$py" -B build.py aarch64 && "$py" -B build.py x86_64)
"$py" -B tools/qualify.py "$work/run"
```

Après une modification des sources : `git add`, puis `python3 -B tools/manifest.py --write`. `migration/current.json` décrit la révision présente, `inventory.json` l’extraction d’origine, jamais modifiée.

After changing sources: `git add`, then `python3 -B tools/manifest.py --write`. `migration/current.json` describes the present revision; `inventory.json` keeps the original extraction and never changes.

Le kit neuf contient 103 fichiers et un reçu `kit.json`. Le crate est dans `libs/nova-system`, les en-têtes dans `include/nova`, le script de liaison dans `link`. Dans le kit, `"$py" -B sdk.py --arch x86_64 --protocol tcp --out "$work/tcp"` construit les témoins réseau. Les fonctionnalités Cargo restent explicites. Le dépôt garde les chemins historiques pour la traçabilité.

The fresh kit contains 103 files plus a receipt. Use the crate, headers, linker script and optional network witness command above. Cargo features remain explicit. Repository paths retain their original layout.

## Comparaison facultative · Optional differential check

Valable seulement à la livraison `df8e59a`, où les deux côtés ont les mêmes sources. · Only valid at delivery `df8e59a`, where both sides hold the same sources.

OS désigne le dépôt Git complet d'origine avec les fichiers projetés à la révision verrouillée. La projection lit les objets Git. Le comparateur lit les fichiers du témoin et vérifie leur identité. Les trois constructions utilisent successivement le même chemin neuf. Conserver les résultats utiles puis retirer uniquement ses propres temporaires.

OS denotes the full historical repository with the selected inputs at the locked revision. Projection reads Git objects. Comparison verifies the working files and reuses a single fresh build path across three cold builds. Keep evidence before removing only your own temporary output.

```sh
: "${OS:?}"
"$py" -B tools/verify.py "$work" --os "$OS"
"$py" -B migration/project.py "$OS" "$work/projected" "$work/history.json"
cmp migration/history.json "$work/history.json"
"$py" -B tools/compare.py "$OS" "$work"
```

## Assemblage témoin · Integration witness

Le contrôle suivant est réservé à la comparaison avec 02C. L’assembleur existant matérialise la révision indiquée depuis les trois dépôts locaux complets. Dans cette seule copie neuve, vérifier les 123 entrées contre l’inventaire puis remplacer leurs octets par les octets identiques du SDK avant compilation. La comparaison stricte finale vise le chemin de référence. Sur un autre chemin, comparer deux constructions successives au même emplacement et instruire les différences. Conserver le cache Cargo de l’intégrateur. Employer le Python récent également pour make en restaurant son chemin de recherche usuel.

The following is optional integration evidence. Use the existing assembler with three full local repositories. Only in its new disposable copy, verify all inputs and substitute byte-identical SDK contents before building. The final check expects the reference path. Elsewhere compare two builds at one location and investigate differences. Supply the integrator’s offline Cargo cache and make sure make finds the recent Python too.

```sh
set -eu
: "${UTILS:?}" "${FS:?}" "${OS:?}"
sdk=$PWD
export PATH="$(dirname "$py"):$PATH" NOVAOS_TMPDIR="$work"
a="$work/assembly"
test ! -e "$a" && test ! -L "$a" || exit 1
(cd "$OS" && "$py" -B components/novacoreutils.py assemble "$UTILS" "$a" --novafs-repo "$FS" --revision ba398f73d57c37738fabfc0e0f1fae6bbee55532)
"$py" -B - "$a" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "tools")
from kit import ROOT, inventory, read_source, require
a = Path(sys.argv[1]).resolve(strict=True)
files, _ = inventory()
for n, spec in files.items():
    p = a / n
    require(p.stat().st_nlink == 1 and read_source(a, n, spec) == read_source(ROOT, n, spec), n)
for n, spec in files.items():
    (a / n).write_bytes(read_source(ROOT, n, spec))
PY
make -j8 -C "$a/novaOS" sources-check abi-check
for arch in aarch64 x86_64
do
  make -j8 -C "$a/novaOS" ARCH="$arch" kernel
done
"$py" -B "$sdk/tools/check_assembly.py" "$a"
```

Dans l’arbre NovaOS complet à la révision source, lancer aussi `PATH="/usr/bin:$PATH" "$py" -B novaOS/tests/abi_registre.py -v`. Pour vérifier l’ancienne distribution, exécuter `"$py" -B distribution/scripts/sdk_rust.py --check` dans une extraction isolée de `bb286f2dd44b57662049e4579f45696be7817d24`.

Run the registry command in the complete original NovaOS tree at the source revision. Run the package check only in an isolated export of the historical projection above.
