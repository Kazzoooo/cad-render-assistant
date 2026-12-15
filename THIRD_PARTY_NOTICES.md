# Third-party components

These notices describe the components listed below. The installation does not require a hosted CAD service.

## Sculta 0.4.6

The Linux CLI and WebAssembly engine are built from [wrong-nebula/sculta at 00e8244](https://github.com/wrong-nebula/sculta/tree/00e82449f6bc806a746f0d839e329c84250fed1c). Sculta is licensed under GPL-3.0-or-later. It is provided without warranty.

- [Complete engine source archive for this release](https://github.com/Kazzoooo/cad-render-assistant/releases/download/v1.1.0/Sculta-0.4.6-source.tar.gz) includes the workspace, grammar, Cargo.lock, offline Cargo dependencies, license texts and build instructions in BUILD.md.
- The original engine source and GPL text are also inside the wheel at `cad_render_assistant/source/sculta`. A wheel is a ZIP archive.
- The package's command runs the native engine as a separate process. The optional Node preview and the standalone edit.html use the same Sculta WebAssembly module. Each editor includes license texts and a reference to the source archive for this release.
- The archive and the wheel preserve the engine's license and attribution. The engine's license is available [from the upstream repository](https://github.com/wrong-nebula/sculta/blob/00e82449f6bc806a746f0d839e329c84250fed1c/LICENSE).

## Native and WebAssembly builds

The wheel contains the following notices in `cad_render_assistant/licenses/`. Source dependencies are pinned by the engine's Cargo.lock.

- [Rust 1.83](https://github.com/rust-lang/rust/tree/1.83.0) standard library and runtime, the Rust Project Developers. See Rust-LICENSE-MIT.txt and Rust-LICENSE-APACHE.txt.
- [musl](https://musl.libc.org/) for the static Linux build. See musl-COPYRIGHT.txt.
- itoa, memchr, proc-macro2, quote, serde, serde_core, serde_derive, serde_json, smallvec, syn, thiserror, thiserror-impl, unicode-ident and zmij. The versioned directories contain the respective copyright and license files, including the Unicode data license.

## Python environment

The public GitHub installation bundle does not redistribute Open CASCADE, OCP, VTK, Node.js, fonts or third-party Python wheels. The user can supply an existing environment. When requested, the installer downloads the exact distributions listed in [requirements-linux.txt](requirements-linux.txt) from PyPI and checks their SHA-256 values. Their respective licenses apply. The optional locally assembled offline archive includes extra notices for OCP and OCCT.
