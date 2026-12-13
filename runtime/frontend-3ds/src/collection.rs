//! The collection's two-screen launcher. Artwork is drawn locally; no network assets.
use crate::ui_text::{FbTarget, draw_text};

pub const GAMES: [(&str, &str); 2] = [
    ("Mario Combat", "romfs:/games/mario-combat.swf"),
    (
        "Mario Combat Deluxe",
        "romfs:/games/mario-combat-deluxe.swf",
    ),
];

fn text(fb: &mut FbTarget<'_>, x: f32, y: f32, size: f32, s: &str, c: (u8, u8, u8)) {
    draw_text(fb, x, y, size, s, c);
}

pub fn top(fb: &mut FbTarget<'_>, selected: usize, seconds: f32, loading: bool) {
    fb.clear(12, 17, 30);
    // Moving stars and rising columns keep both cards readable throughout animation.
    for i in 0..24usize {
        let x = (i * 71 + (seconds * 13.0) as usize) % 400;
        let y = (i * 43) % 218;
        fb.fill_rect(x, y, 2, 2, 50, 64, 92);
    }
    text(fb, 22.0, 14.0, 14.0, "NEW NINTENDO 3DS", (149, 169, 200));
    text(fb, 22.0, 34.0, 30.0, "MARIO COMBAT", (255, 247, 232));
    text(
        fb,
        24.0,
        69.0,
        13.0,
        "THE TWO-GAME COLLECTION",
        (246, 187, 83),
    );
    for (i, (name, _)) in GAMES.iter().enumerate() {
        let x = 22 + i * 184;
        let active = i == selected;
        let lift = if active {
            (seconds * 3.0).sin().mul_add(3.0, 3.0) as usize
        } else {
            0
        };
        let y = 110 - lift;
        let (r, g, b) = if active { (246, 187, 83) } else { (53, 65, 87) };
        fb.fill_rect(x, y, 172, 91, r, g, b);
        fb.fill_rect(x + 2, y + 2, 168, 87, 24, 33, 51);
        text(
            fb,
            (x + 12) as f32,
            (y + 9) as f32,
            24.0,
            if i == 0 { "01" } else { "02" },
            (r, g, b),
        );
        text(
            fb,
            (x + 12) as f32,
            (y + 44) as f32,
            16.0,
            if i == 0 { name } else { "Combat Deluxe" },
            (244, 244, 244),
        );
        text(
            fb,
            (x + 12) as f32,
            (y + 66) as f32,
            11.0,
            if active {
                "READY TO PLAY"
            } else {
                "CHOOSE GAME"
            },
            (149, 169, 200),
        );
    }
    text(
        fb,
        24.0,
        217.0,
        13.0,
        if loading {
            "Loading game..."
        } else {
            "D-pad / Circle Pad: choose     A: play"
        },
        (217, 225, 238),
    );
    if loading {
        let x = ((seconds * 180.0) as usize) % 336;
        fb.fill_rect(24 + x, 236, 16, 3, 246, 187, 83);
    }
}

pub fn bottom(fb: &mut FbTarget<'_>, selected: usize) {
    fb.clear(16, 23, 37);
    text(fb, 18.0, 14.0, 19.0, "CHOOSE YOUR GAME", (245, 247, 251));
    for (i, (name, _)) in GAMES.iter().enumerate() {
        let y = 48 + i * 53;
        let c = if selected == i {
            (246, 187, 83)
        } else {
            (103, 127, 162)
        };
        fb.fill_rect(14, y, 292, 43, c.0, c.1, c.2);
        fb.fill_rect(16, y + 2, 288, 39, 25, 36, 55);
        text(fb, 26.0, (y + 11) as f32, 17.0, name, c);
    }
    text(
        fb,
        18.0,
        163.0,
        13.0,
        "Tap a card, then press A to play",
        (183, 199, 221),
    );
    text(
        fb,
        18.0,
        187.0,
        12.0,
        if selected == 1 {
            "B: jump   Y / X: attacks"
        } else {
            "B: jump   Y: attack   A: door"
        },
        (183, 199, 221),
    );
    text(
        fb,
        18.0,
        209.0,
        12.0,
        "START: exit   SELECT+START: return",
        (183, 199, 221),
    );
}
