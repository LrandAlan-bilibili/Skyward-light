# Skyward-light

[English](README.md) | 简体中文

**原作者：** [kirklin](https://github.com/kirklin)。感谢 [Skyward Recovery](https://github.com/kirklin/skyward) 的所有[贡献者](https://github.com/kirklin/skyward/graphs/contributors)。本仓库是 Redmi Note 11R（`light`）的非官方适配项目。

适用于 Redmi Note 11R（`light`）的 Skyward Recovery 0.6.1 Alpha6 测试版补丁。

## 修复内容

当 fstab 明确使用 FBE v2、提供非空的 `keydirectory` 但未指定 `metadata_encryption` 时，Alpha6 默认使用 AES-256-XTS 处理元数据加密。若同一挂载点有多条记录，优先读取显式指定算法的配置。

一台 Redmi Note 11R 已实测成功解密 `/data`。其他设备和系统版本尚未验证。Recovery 可能以可写方式挂载分区，测试前请备份重要数据。

## 构建与打包

本仓库提供[增量补丁](alpha6.patch)和[打包脚本](pack-alpha6.py)，不含完整源码或基础镜像。请另行准备匹配的 Alpha5 源码和 `light` 的 Alpha5 KeyMint 测试镜像。

准备 Android NDK r29（API 30）、Rust 的 `aarch64-linux-android` 目标、Android 链接器、已缓存的 Cargo 依赖、Python 3 和 libdeflate。在 Alpha5 源码根目录执行以下命令，将示例路径替换为实际路径，并确保 `new.img` 不存在。

```bash
REPO=/path/to/Skyward-light
git apply "$REPO/alpha6.patch"
cargo build --locked --offline --release --target aarch64-linux-android -p skyward --bin skyward -j2
python3 "$REPO/pack-alpha6.py" /path/to/AlanXBooter-Skyward-Alpha5-KeyMint-Test.img target/aarch64-linux-android/release/skyward new.img
sha256sum new.img
```

真机测试版镜像（64 MiB）的 SHA-256 如下。不同源码或工具链生成的镜像可能有不同的校验值。

`6a7059fc671923116a9b8bf2c5319805325cfce1514622aa2f6f48fd80dea28a`
