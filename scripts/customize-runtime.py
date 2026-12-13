from pathlib import Path
root = Path(__file__).resolve().parents[1]
p = root/'runtime/frontend-3ds/src/app.rs'
s = p.read_text()
# This customization is applied once to the pinned upstream tree.
assert 'collection_started' not in s, 'Runtime already customized'
s=s.replace('use ctru::prelude::*;', 'use ctru::prelude::*;\nuse ctru::services::romfs::RomFS;')
s=s.replace('    let apt = Apt::new()', '    let _romfs = RomFS::new().expect("Could not mount bundled games");\n    let apt = Apt::new()',1)
s=s.replace('        fatal: None,','        fatal: None,\n        collection_started: Instant::now(),',1)
s=s.replace('    fatal: Option<String>,','    fatal: Option<String>,\n    collection_started: Instant,',1)
start=s.index('    fn refresh_entries(&mut self) {')
end=s.index('    fn page_count(',start)
s=s[:start]+'''    fn refresh_entries(&mut self) {
        self.entries = crate::collection::GAMES.iter().map(|(name, path)| FileEntry {
            name: (*name).to_owned(),
            path: PathBuf::from(path),
            kind: EntryKind::Swf,
        }).collect();
        self.cursor = self.cursor.min(1);
    }

'''+s[end:]
start=s.index('    fn draw_launcher(&mut self) {')
end=s.index('    fn draw_details(',start)
s=s[:start]+'''    fn draw_launcher(&mut self) {
        self.draw_collection(false);
    }

    fn draw_collection(&mut self, loading: bool) {
        self.top_console = None;
        self.bottom_console = None;
        let seconds = self.collection_started.elapsed().as_secs_f32();
        let selected = self.cursor;
        let top = renderer::configure_top_for_software();
        unsafe {
            ctru_sys::gfxSetScreenFormat(ctru_sys::GFX_BOTTOM, ctru_sys::GSP_BGR8_OES);
            ctru_sys::gfxSetDoubleBuffering(ctru_sys::GFX_BOTTOM, false);
        }
        for (frame, is_top) in [(top, true), (renderer::bottom_framebuffer(), false)] {
            if let Some(frame) = frame {
                unsafe {
                    let buf = frame.as_mut_slice();
                    let mut fb = crate::ui_text::FbTarget {
                        buf, width: frame.width, height: frame.height,
                        stride: frame.stride_bytes, bpp: frame.bpp, format: frame.format,
                    };
                    if is_top { crate::collection::top(&mut fb, selected, seconds, loading); }
                    else { crate::collection::bottom(&mut fb, selected); }
                    let _ = ctru_sys::GSPGPU_FlushDataCache(buf.as_ptr() as *mut _, buf.len() as u32);
                    ctru_sys::gfxScreenSwapBuffers(
                        if is_top { ctru_sys::GFX_TOP } else { ctru_sys::GFX_BOTTOM }, false);
                }
            }
        }
    }

'''+s[end:]
s=s.replace('    while app.apt.main_loop() {','    let mut animation_frame = 0u32;\n    while app.apt.main_loop() {',1)
s=s.replace('        let input = app.hid.keys_down() & !blocked_launcher;','''        let input = app.hid.keys_down() & !blocked_launcher;
        animation_frame = animation_frame.wrapping_add(1);
        if animation_frame % 3 == 0 { app.draw_launcher(); }
        if input.contains(KeyPad::TOUCH) {
            let (x, y) = app.hid.touch_position();
            if (14..306).contains(&x) {
                if (48..91).contains(&y) { app.cursor = 0; }
                else if (101..144).contains(&y) { app.cursor = 1; }
                app.draw_launcher();
            }
        }''',1)
s=s.replace('input.contains(KeyPad::DPAD_UP)', 'input.intersects(KeyPad::DPAD_UP | KeyPad::CPAD_UP)')
s=s.replace('input.contains(KeyPad::DPAD_DOWN)', 'input.intersects(KeyPad::DPAD_DOWN | KeyPad::CPAD_DOWN)')
s=s.replace('input.contains(KeyPad::DPAD_LEFT)', 'input.intersects(KeyPad::DPAD_LEFT | KeyPad::CPAD_LEFT)')
s=s.replace('input.contains(KeyPad::DPAD_RIGHT)', 'input.intersects(KeyPad::DPAD_RIGHT | KeyPad::CPAD_RIGHT)')
s=s.replace('app.move_cursor(-(PAGE_SIZE as isize));','app.move_cursor(-1);').replace('app.move_cursor(PAGE_SIZE as isize);','app.move_cursor(1);')
s=s.replace('            app.go_up();','            // Collection has no parent directory.')
s=s.replace('    fn run_swf(&mut self, path: &Path) {\n        self.enter_game_mode();','''    fn run_swf(&mut self, path: &Path) {
        // Give visible feedback before SWF decompression and player construction.
        for _ in 0..18 {
            if !self.apt.main_loop() { return; }
            self.gfx.wait_for_vblank();
            self.draw_collection(true);
        }
        self.enter_game_mode();''')
s=s.replace('.with_gamepad_button_mapping(gamepad_mapping())','.with_gamepad_button_mapping(gamepad_mapping(name.contains("deluxe")))')
s=s.replace('fn gamepad_mapping() ->', 'fn gamepad_mapping(deluxe: bool) ->')
s=s.replace('(GamepadButton::South, KeyCode::ENTER)', '(GamepadButton::South, KeyCode::SPACE)')
s=s.replace('(GamepadButton::East, KeyCode::ESCAPE)', '(GamepadButton::East, if deluxe { KeyCode::A } else { KeyCode::UP })')
s=s.replace('(GamepadButton::North, KeyCode::X)', '(GamepadButton::North, KeyCode::D)')
s=s.replace('(GamepadButton::West, KeyCode::Y)', '(GamepadButton::West, if deluxe { KeyCode::S } else { KeyCode::A })')
s=s.replace('"Ruffle 3DS"', '"Mario Combat Collection"')
s=s.replace('"A or R: click / hold to drag"', '"B: jump   Y: attack   X: extra"')
s=s.replace('"Touch: enter cursor mode / aim"', '"A: Space   START: Enter"')
s=s.replace('"SELECT+START: file list"', '"SELECT+START: game selector"')
s=s.replace('"SELECT: movement / hide cursor"', '"Touch + R: menu click; SELECT: move"')
p.write_text(s)
p=root/'runtime/frontend-3ds/src/main.rs'
s=p.read_text();p.write_text('#[cfg(target_os = "horizon")]\nmod collection;\n\n'+s)
p=root/'runtime/frontend-3ds/Cargo.toml'
s=p.read_text().replace('ctru-rs = { git = "https://github.com/rust3ds/ctru-rs" }','ctru-rs = { git = "https://github.com/rust3ds/ctru-rs", features = ["romfs"] }').replace('description = "Ruffle 3DS (unofficial port)"','description = "Mario Combat Collection"')
p.write_text(s)
p=root/'runtime/frontend-3ds/dist/ruffle_3ds.rsf'
s=p.read_text().replace('"Ruffle 3DS"','"Mario Combat"').replace('CTR-P-RUF3','CTR-P-MC2G').replace('0xF3D01','0xF3D27')
p.write_text(s)
print('Customized launcher, RomFS, controls and title identity.')
