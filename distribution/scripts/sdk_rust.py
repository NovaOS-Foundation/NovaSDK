"""Assemble ou vérifie l'archive source autonome nova-system."""
import argparse
import gzip
import hashlib
import io
import os
from pathlib import Path
import re
import tarfile
import tomllib


DIST = Path(__file__).resolve().parents[1]
OS = DIST.parent / "novaOS"
LIB = OS / "libs/nova-system"
EXAMPLE = OS / "tests/external-threads"


def script_fixe():
    """Script de liens des applications : adresse fixe, sans segment DYNAMIC.

    Le noyau refuse tout DYNAMIC hors d'un exécutable relogeable, même vide.
    """
    texte = (OS / "user/novafs/service.ld").read_text()
    for avant, apres in ((". = DEFINED(NOVA_BASE_FIXE) ? NOVA_BASE_FIXE : 0x10000;", ". = 0x1000000;"),
                         ("  dynamic PT_DYNAMIC FLAGS(6);\n", ""),
                         (" :rw :dynamic", " :rw")):
        if texte.count(avant) != 1:
            raise ValueError(f"service.ld a changé, à relire : {avant.strip()}")
        texte = texte.replace(avant, apres)
    return texte.encode()


def sources():
    """Toutes les sources atteintes depuis la bibliothèque, par `mod` et `#[path]`."""
    vus, suite = set(), [LIB / "src/lib.rs"]
    while suite:
        fichier = suite.pop()
        if fichier in vus:
            continue
        vus.add(fichier)
        # Un module en ligne n'a pas de fichier : seules les déclarations finissant par « ; ».
        for attributs, nom in re.findall(r'^((?:[ \t]*#\[[^\n]*\]\n)*)[ \t]*(?:pub(?:\([^)]*\))? )?mod (\w+);',
                                         fichier.read_text(), re.M):
            chemin = re.search(r'#\[path = "([^"]+)"\]', attributs)
            dossier = fichier.parent if chemin or fichier.name in ("lib.rs", "mod.rs") else fichier.with_suffix("")
            choix = [dossier / chemin[1]] if chemin else [dossier / f"{nom}.rs", dossier / nom / "mod.rs"]
            cible = next((Path(os.path.normpath(c)) for c in choix if c.is_file()), None)
            if cible is None:
                raise ValueError(f"module introuvable : {nom}, demandé par {fichier}")
            suite.append(cible)
    return vus


def assemble():
    version = tomllib.loads((LIB / "Cargo.toml").read_text())["package"]["version"]
    name = f"nova-system-{version}"
    files = {
        "LICENSE": OS / "LICENSE",
        "README.md": OS / "docs/sdk-rust-v0.25.3.md",
        "sdk-rust-v0.25.3.en.md": OS / "docs/sdk-rust-v0.25.3.en.md",
        "build.py": LIB / "build.py",
        "libs/nova-system/Cargo.toml": LIB / "Cargo.toml",
    }
    for path in sources():
        files[str(path.relative_to(OS))] = path
    for part in ("Cargo.toml", "Cargo.lock", "main.rs", "checks.rs", "fp_aarch64.S", "fp_x86_64.S"):
        files[f"examples/threads/{part}"] = EXAMPLE / part

    contents = {member: path.read_bytes() for member, path in files.items()}
    contents["link/novaos.ld"] = script_fixe()
    # Dans l'archive, le guide français s'appelle README.md.
    guide = "sdk-rust-v0.25.3.en.md"
    contents[guide] = contents[guide].replace(b"(sdk-rust-v0.25.3.md)", b"(README.md)")
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for member, content in sorted(contents.items()):
            info = tarfile.TarInfo(f"{name}/{member}")
            info.size = len(content)
            info.mode = 0o644
            archive.addfile(info, io.BytesIO(content))
    return name, raw.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="vérifier les deux fichiers distribués")
    args = parser.parse_args()
    name, contents = assemble()
    archive = DIST / "sdk" / f"{name}.tar.gz"
    checksum = archive.with_name(archive.name + ".sha256")
    if args.check:
        data = archive.read_bytes()
        if gzip.decompress(data) != contents:
            parser.exit(1, "Le SDK distribué diffère des sources.\n")
    else:
        data = gzip.compress(contents, compresslevel=9, mtime=0)
        archive.parent.mkdir(exist_ok=True)
        archive.write_bytes(data)
    expected = f"{hashlib.sha256(data).hexdigest()}  {archive.name}\n"
    if args.check:
        if checksum.read_text() != expected:
            parser.exit(1, "L’empreinte du SDK distribué est incorrecte.\n")
    else:
        checksum.write_text(expected)
    print(archive)


if __name__ == "__main__":
    main()
