# Skyward-light

English | [简体中文](README.zh-CN.md)

**Original project:** [Skyward Recovery](https://github.com/kirklin/skyward) by [kirklin](https://github.com/kirklin) and [contributors](https://github.com/kirklin/skyward/graphs/contributors). This repository is an unofficial Redmi Note 11R (`light`) port.


Redmi Note 11R (`light`) | Skyward 0.6.1 | Alpha6 test build

This incremental patch handles FBE v2 with a metadata key directory but no explicit metadata cipher. The tester confirmed `/data` decryption on one device. Back up first: recovery may mount data writable.

## Build from the matching Alpha5 source tree

With Android NDK r29, API 30, configured Rust Android linker and cached dependencies:

1. Run `git apply /path/to/alpha6.patch` from the source root.
2. Run `cargo build --locked --offline --release --target aarch64-linux-android -p skyward --bin skyward -j2`.
3. With Python 3 and libdeflate, run `python3 /path/to/pack-alpha6.py Alpha5-KeyMint-Test.img target/aarch64-linux-android/release/skyward new.img`. Use the matching light Alpha5 image and a new output path. Base files are not included.

Tested 64 MiB Alpha6 image SHA-256: `6a7059fc671923116a9b8bf2c5319805325cfce1514622aa2f6f48fd80dea28a`.
