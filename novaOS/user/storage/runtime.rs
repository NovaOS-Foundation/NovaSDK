//! Bibliothèque de la session de stockage, liée séparément dans chaque image.
#[allow(dead_code)]
#[path = "../../abi/native.rs"]
pub mod abi;
#[allow(dead_code)]
#[path = "../../abi/bulk_call.rs"]
pub mod bulk;
#[path = "../gate.rs"]
mod gate;
pub use abi::*;
pub use gate::call;

pub const INFO: u8 = 1;
pub const FIN: u8 = 2;
pub const BAD_FRAME: u8 = 1;
pub const UNSUPPORTED: u8 = 2;
pub const NO_VOLUME: u8 = 3;
pub const WIRE_VERSION: u8 = 1;
pub const TIMEOUT: u64 = 250;
pub const IDENTITY: &[u8; 4] = b"NVFS";

pub type Result<T> = core::result::Result<T, u64>;

// Sûreté : chaque image plate démarre à _start en Ring 3 ou EL0 avec une
// pile privée alignée. L'appel établit le cadre ABI Rust de l'entrée divergeante.
#[cfg(target_arch = "x86_64")]
core::arch::global_asm!(
    ".section .text.demo,\"ax\"",
    ".global _start",
    "_start:",
    "call run",
    "ud2"
);
#[cfg(target_arch = "aarch64")]
core::arch::global_asm!(
    ".section .text.demo,\"ax\"",
    ".global _start",
    "_start: bti c",
    "bl run",
    "brk #0"
);

pub fn value(r: Reply) -> Result<u64> {
    if r.status == OK {
        Ok(r.value)
    } else {
        Err(r.status)
    }
}

pub fn channels() -> Result<(u64, u64)> {
    let requests = value(call(IPC_BOOTSTRAP, 0, 0, 0))?;
    Ok((requests, config(0)))
}

pub fn config(word: usize) -> u64 {
    assert!(word <= 19);
    // Les liaisons du journal sont renouvelées à chaque incarnation. Le noyau
    // publie ces mots alignés avec Release. Seul le noyau authentifie les droits.
    unsafe {
        (&*(0x401000 as *const core::sync::atomic::AtomicU64).add(word))
            .load(core::sync::atomic::Ordering::Acquire)
    }
}

/// Mot 13 d'une session dont le disque est sur la clé de démarrage du PC.
#[allow(dead_code)]
pub const PERSISTANT: u64 = u64::from_le_bytes(*b"NOVACLE1");
/// Attente d'une réponse du support. Une clé peut mettre plusieurs secondes : le noyau
/// renonce le premier (55 s), puis le service, puis le client (60 s).
#[allow(dead_code)]
pub fn patience() -> u64 {
    if config(1) == 41 && config(13) == PERSISTANT { 14_500 } else { TIMEOUT }
}

/// Mots posés par le noyau après la configuration : le compte que sert cette session.
#[allow(dead_code)]
pub fn identite(mot: usize) -> u64 {
    assert!(mot < 512 - 32);
    // Sûreté : même page que `config`, entièrement projetée et écrite avant le démarrage.
    unsafe { (&*(0x401000 as *const core::sync::atomic::AtomicU64).add(32 + mot)).load(core::sync::atomic::Ordering::Acquire) }
}

#[path = "client_io.rs"]
mod client_io;
pub use client_io::*;

pub fn exit(code: u64) -> ! {
    call(PROCESS_EXIT, code, 0, 0);
    loop {
        core::hint::spin_loop();
    }
}

#[panic_handler]
fn panic(_: &core::panic::PanicInfo<'_>) -> ! {
    exit(255)
}
