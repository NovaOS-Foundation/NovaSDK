//! Experimental focused-input wire contract, carried by ordinary IPC DATA.
pub const EVENT: u64 = 1;
pub const END: u64 = 2;
pub const DETACHED: u64 = 3;
/// Experimental since v0.26.0: relative pointer report, see [`Pointer`].
pub const POINTER: u64 = 4;
pub const VERSION: u8 = 1;

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
#[repr(u8)]
pub enum Edge {
    Up = 0,
    Down = 1,
    Repeat = 2,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub struct Event {
    pub usage: u8,
    pub edge: Edge,
    pub modifiers: u8,
}

impl Event {
    pub fn encode(self, generation: u32) -> [u8; 8] {
        let mut data = [
            VERSION,
            self.edge as u8,
            self.usage,
            self.modifiers,
            0,
            0,
            0,
            0,
        ];
        data[4..].copy_from_slice(&generation.to_le_bytes());
        data
    }

    pub fn decode(bytes: &[u8]) -> Option<(u32, Self)> {
        let &[VERSION, edge, usage, modifiers, a, b, c, d] = bytes else {
            return None;
        };
        let generation = u32::from_le_bytes([a, b, c, d]);
        if generation == 0 || usage < 4 {
            return None;
        }
        let edge = match edge {
            0 => Edge::Up,
            1 => Edge::Down,
            2 => Edge::Repeat,
            _ => return None,
        };
        Some((
            generation,
            Self {
                usage,
                modifiers,
                edge,
            },
        ))
    }
}

/// Relative pointer state after one report (HID 1.11 appendix B, Boot Mouse).
/// `buttons` is the complete current state, bit 0 primary, 1 secondary, 2 middle,
/// 3 and 4 auxiliary. Displacements are counts since the previous event; `dy` and
/// `wheel` are positive downward and away from the user, as in HID.
#[derive(Clone, Copy, Debug, Default, Eq, PartialEq)]
pub struct Pointer {
    pub buttons: u8,
    pub dx: i16,
    pub dy: i16,
    pub wheel: i8,
}

impl Pointer {
    pub const LEN: usize = 12;
    pub const BUTTONS: u8 = 0x1f;

    pub fn encode(self, generation: u32) -> [u8; Self::LEN] {
        let mut data = [0; Self::LEN];
        data[0] = VERSION;
        data[1] = self.buttons;
        data[2..4].copy_from_slice(&self.dx.to_le_bytes());
        data[4..6].copy_from_slice(&self.dy.to_le_bytes());
        data[6] = self.wheel as u8;
        data[8..].copy_from_slice(&generation.to_le_bytes());
        data
    }

    /// Strict: exact length, version 1, reserved byte zero, known buttons only.
    pub fn decode(bytes: &[u8]) -> Option<(u32, Self)> {
        let &[VERSION, buttons, x0, x1, y0, y1, wheel, 0, a, b, c, d] = bytes else {
            return None;
        };
        let generation = u32::from_le_bytes([a, b, c, d]);
        if generation == 0 || buttons & !Self::BUTTONS != 0 {
            return None;
        }
        Some((
            generation,
            Self {
                buttons,
                dx: i16::from_le_bytes([x0, x1]),
                dy: i16::from_le_bytes([y0, y1]),
                wheel: wheel as i8,
            },
        ))
    }
}

/// Per-capability ordering. Two endpoints can independently use the same generation.
#[derive(Default)]
pub struct Route {
    active: Option<u32>,
    retired: u32,
}
impl Route {
    pub fn accept(&mut self, generation: u32) -> bool {
        if generation <= self.retired || self.active.is_some_and(|v| v != generation) {
            return false;
        }
        self.active = Some(generation);
        true
    }
    pub fn detach(&mut self, generation: u32) -> bool {
        if !self.accept(generation) {
            return false;
        }
        self.active = None;
        self.retired = generation;
        true
    }
}

#[cfg(test)]
mod pointer_tests {
    use super::*;

    #[test]
    fn pointer_round_trip_and_strict_decode() {
        let p = Pointer { buttons: 5, dx: -300, dy: 127, wheel: -1 };
        let raw = p.encode(7);
        assert_eq!(raw, [1, 5, 0xd4, 0xfe, 127, 0, 0xff, 0, 7, 0, 0, 0]);
        assert_eq!(Pointer::decode(&raw), Some((7, p)));
        for (i, v) in [(0, 2), (1, 0x20), (1, 0x80), (7, 1)] {
            let mut bad = raw;
            bad[i] = v;
            assert_eq!(Pointer::decode(&bad), None, "{i}");
        }
        assert_eq!(Pointer::decode(&Pointer::default().encode(0)), None);
        assert_eq!(Pointer::decode(&raw[..11]), None);
        assert_eq!(Pointer::decode(&[raw.as_slice(), &[0]].concat()), None);
        // A keyboard event never decodes as a pointer event, nor the reverse.
        let key = Event { usage: 4, edge: Edge::Down, modifiers: 0 }.encode(7);
        assert_eq!(Pointer::decode(&key), None);
        assert_eq!(Event::decode(&raw), None);
        assert!(![EVENT, END, DETACHED].contains(&POINTER));
    }
}
