//! Aléa cryptographique fourni par le noyau (ChaCha20 à effacement de clé,
//! graine matérielle). Aucun état dans l’espace utilisateur.
use crate::{Result, abi, call};

/// Remplit `out` avec des octets du générateur du noyau.
/// Échoue avec `REFUSED` sans générateur matériel en état : ne créer alors ni
/// clé ni nonce. Les noyaux v0.25.1 et v0.25.2 ne font pas ce contrôle. Les tampons plus longs que `RANDOM_MAX` sont servis par morceaux.
pub fn fill(out: &mut [u8]) -> Result<()> {
    for part in out.chunks_mut(abi::RANDOM_MAX) {
        call(abi::RANDOM_FILL, part.as_mut_ptr() as u64, part.len() as u64, 0)?;
    }
    Ok(())
}

/// Entier de 64 bits uniformément réparti.
pub fn u64() -> Result<u64> {
    let mut bytes = [0u8; 8];
    fill(&mut bytes)?;
    Ok(u64::from_le_bytes(bytes))
}
