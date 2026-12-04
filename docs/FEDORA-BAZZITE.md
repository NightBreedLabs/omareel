# Omareel on Fedora and Bazzite

- Use the RPM on Fedora Workstation or in a Fedora Distrobox on Bazzite. For a native Bazzite launch, the per-user build below uses the Qt and FFmpeg libraries already installed on the host.
- Use the same Fedora release and CPU architecture for the build and installation. For a native Bazzite launch, match the Fedora base and Qt version on the host. Omareel uses Qt private APIs and loads the FFmpeg library versions it was built against.
- The editor can open existing `.omareel` and `.omarecord` bundles. Screen capture still uses `hyprctl` for monitor and window selection, including with the native Wayland backend. Treat Niri and KDE Plasma as editor-only for this build.

## Build and install the Fedora RPM

- Run these commands in Fedora or inside the Fedora Distrobox created below. Start at the repository root with a checkout matching the spec version. Fedora 45 is the example target.

  ```bash
  sudo dnf install rpm-build redhat-rpm-config dnf5-plugins git
  spec=packaging/fedora/omareel.spec
  sudo dnf builddep "$spec"
  ```

- Archive the checked-in source and vendor the locked Rust dependencies from that same archive. Cargo needs internet access for this step. The RPM build uses the resulting vendor archive offline.

  ```bash
  version=$(rpmspec -q --srpm --qf '%{version}\n' "$spec")
  rpmtop=$(mktemp -d "$HOME/omareel-rpmbuild.XXXXXX")
  mkdir -p "$rpmtop/SOURCES"

  git archive --format=tar.gz --prefix="omareel-$version/" \
    -o "$rpmtop/SOURCES/omareel-$version.tar.gz" HEAD
  tar -xzf "$rpmtop/SOURCES/omareel-$version.tar.gz" -C "$rpmtop"
  (
    cd "$rpmtop/omareel-$version" &&
      cargo vendor --locked vendor > /dev/null &&
      tar -czf "$rpmtop/SOURCES/omareel-$version-vendor.tar.gz" vendor
  )
  rpmbuild -ba --define "_topdir $rpmtop" "$spec"
  ```

- Install the application RPM from the architecture directory printed by the build. The package includes the launcher, icons, and the legacy `omarecord` command. Use `sudo dnf remove omareel` to uninstall it.

  ```bash
  rpm_arch=$(rpm --eval '%{_arch}')
  sudo dnf install "$rpmtop/RPMS/$rpm_arch"/omareel-[0-9]*.rpm
  omareel --version
  omareel
  ```

## Bazzite Distrobox

- From a terminal in the Bazzite desktop session, create and enter the Fedora box. Keep the checkout under your home directory so it is available on both sides. Run the RPM commands above inside the box. [Bazzite software guide](https://docs.bazzite.gg/Installing_and_Managing_Software/software-intro/)

  ```bash
  distrobox create --name omareel-fedora --image registry.fedoraproject.org/fedora:45
  distrobox enter omareel-fedora
  ```

- Inside the box, export the installed desktop entry to the Bazzite application menu. The menu entry launches Omareel inside the box. Use the same export command with `--delete` before uninstalling. [Distrobox export reference](https://distrobox.it/usage/distrobox-export/)

  ```bash
  distrobox-export --app /usr/share/applications/omareel.desktop
  ```

- From Bazzite, launch from the menu or pass a project path under your shared home directory to the container command.

  ```bash
  distrobox enter omareel-fedora -- omareel edit "$HOME/Videos/omareel/Recording.omareel"
  ```

## Bazzite native per-user install

- Use the same Fedora release as the Bazzite base. Check `rpm -E %fedora`, `rpm -q qt6-qtbase`, and `ffmpeg -version` on the host and in the box. If the libraries differ or are absent on the host, use the Distrobox launcher.
- Inside the matching Fedora box, install the spec's build dependencies as shown above. From the checkout in shared home, build and install into a dedicated user directory. The initial Cargo build may fetch the locked dependencies.

  ```bash
  prefix="$HOME/.local/opt/omareel"
  cmake -S . -B build-fedora-local -G Ninja \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$prefix" \
    -DBUILD_TESTING=OFF -DOMAREEL_BUILD_HYPRLAND_PLUGIN=OFF
  cmake --build build-fedora-local
  cmake --install build-fedora-local
  ```

- On the Bazzite host, check for unresolved linked libraries and launch the installed binary by path. The `omarecord` alias is in the same directory. To uninstall, remove the dedicated `~/.local/opt/omareel` tree.

  ```bash
  ldd "$HOME/.local/opt/omareel/bin/omareel"
  "$HOME/.local/opt/omareel/bin/omareel" --version
  "$HOME/.local/opt/omareel/bin/omareel"
  ```

## Playback, export, and capture checks

- Open a known-good bundle and try an MP4 export. Fedora's `ffmpeg-free` has limited codec support. Check for the CPU H.264 encoder with `ffmpeg -hide_banner -encoders | grep -w libx264` in the environment running Omareel. If it is missing, a compatible full FFmpeg build such as RPM Fusion's `ffmpeg` can provide it. Keep the FFmpeg libraries and tools on the same package stack. [Fedora ffmpeg-free package](https://packages.fedoraproject.org/pkgs/ffmpeg/ffmpeg-free/), [RPM Fusion multimedia guide](https://rpmfusion.org/Howto/Multimedia)
- For Hyprland capture, check that `hyprctl -j monitors` works in the launch environment. Region selection can use `slurp`, and capture may fall back to `gpu-screen-recorder` when the native Wayland protocol is unavailable. Install and check the recorder separately if you need that fallback.
- The Fedora RPM and per-user build omit the Hyprland overlay-exclusion plugin, which has to match the running Hyprland commit. When using the fallback recorder, `--no-bar --no-selfview` keeps those overlays out of the capture. See [Omareel usage](USAGE.md#overlays-and-capture).
- If container playback or capture fails, check Wayland and session D-Bus access, audio with `pactl info`, and access to the relevant GPU device under `/dev/dri` from inside the box. Omareel can record without click and key data when it cannot read the input devices.
