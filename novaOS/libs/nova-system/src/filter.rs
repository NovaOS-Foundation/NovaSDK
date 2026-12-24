//! Filtrage des appels système (v0.25.2). Une restriction est définitive,
//! cumulative et héritée par les processus lancés ensuite. Un appel retiré
//! termine le processus appelant au lieu de renvoyer une erreur, comme tout
//! numéro hors de cette table (depuis la v0.25.3).
use crate::{Result, abi, call};

/// Ensemble d'appels de l'ABI v1, indexé par le mot bas du sélecteur.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Calls(u128);

impl Calls {
    pub const fn none() -> Self {
        Self(0)
    }
    /// Ajoute un sélecteur de l'ABI v1 ; les autres sont ignorés.
    pub const fn with(self, selector: u64) -> Self {
        if selector >> 16 != abi::VERSION as u64 || selector & 0xffff >= 128 {
            return self;
        }
        Self(self.0 | 1 << (selector & 0x7f))
    }
    pub const fn bits(self) -> u128 {
        self.0
    }
}

/// Ne garde que `allowed` (plus PROCESS_EXIT et SYSCALL_FILTER).
pub fn restrict(allowed: Calls) -> Result<()> {
    call(abi::SYSCALL_FILTER, allowed.0 as u64, (allowed.0 >> 64) as u64, 0).map(|_| ())
}
