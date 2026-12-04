# GCC LTO objects in Cargo's static library cannot be linked by Corrosion.
%global _lto_cflags %{nil}
%global _cmake_generator Ninja

Name:           omareel
Version:        0.5.0
Release:        1%{?dist}
Summary:        Wayland screen recorder and video editor
License:        MIT AND ISC AND OFL-1.1
URL:            https://github.com/omacom/omareel
# Create both archives from the same checkout as described in docs/FEDORA-BAZZITE.md.
Source0:        %{name}-%{version}.tar.gz
Source1:        %{name}-%{version}-vendor.tar.gz

BuildRequires:  cargo
BuildRequires:  cmake >= 3.22
BuildRequires:  cmake-rpm-macros
BuildRequires:  corrosion
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  layer-shell-qt-devel
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  qt6-qtbase-devel >= 6.8
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtmultimedia-devel
BuildRequires:  qt6-qtshadertools-devel
BuildRequires:  qt6-qtsvg-devel
BuildRequires:  rust >= 1.86
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(libavcodec)
BuildRequires:  pkgconfig(libavfilter)
BuildRequires:  pkgconfig(libavformat)
BuildRequires:  pkgconfig(libavutil)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libevdev)
BuildRequires:  pkgconfig(libswscale)
BuildRequires:  pkgconfig(libturbojpeg)
BuildRequires:  pkgconfig(libva)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(xkbcommon)

# FFmpeg tools also pull in the libraries opened by dlopen().
Requires:       (ffmpeg-free%{?_isa} or ffmpeg%{?_isa})
Requires:       fontconfig
Requires:       hicolor-icon-theme
Requires:       qt6-qtdeclarative%{?_isa}
Requires:       qt6-qtmultimedia%{?_isa}
Requires:       qt6-qtsvg%{?_isa}
Requires:       qt6-qtwayland%{?_isa}
Recommends:     pulseaudio-utils
Recommends:     slurp
Suggests:       gifsicle
Suggests:       xdg-desktop-portal

%description
Omareel records screens on Hyprland and edits recordings with a synthetic
cursor, automatic zooms, and a webcam overlay. Projects can be exported to
MP4 or GIF.

%prep
%autosetup -a 1
mkdir -p .cargo
cat > .cargo/config.toml <<'EOF'
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"
EOF

%build
export CARGO_NET_OFFLINE=true
# The overlay exclusion plugin requires an exact match to the host Hyprland commit.
%cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo \
    -DBUILD_TESTING=OFF \
    -DOMAREEL_BUILD_HYPRLAND_PLUGIN=OFF
%cmake_build

%install
%cmake_install
# The Arch package ships this size as well. Upstream CMake installs the other sizes.
install -Dpm 0644 pkg/icons/omareel-512.png \
    %{buildroot}%{_datadir}/icons/hicolor/512x512/apps/omareel.png

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/omareel.desktop
test "$(readlink %{buildroot}%{_bindir}/omarecord)" = omareel
test "$(QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME= \
    %{buildroot}%{_bindir}/omareel --version)" = "omareel %{version}"

%files
%license LICENSE LICENSES/*.txt
%doc README.md docs/USAGE.md
%{_bindir}/omareel
%{_bindir}/omarecord
%{_datadir}/applications/omareel.desktop
%{_datadir}/icons/hicolor/scalable/apps/omareel.svg
%{_datadir}/icons/hicolor/16x16/apps/omareel.png
%{_datadir}/icons/hicolor/32x32/apps/omareel.png
%{_datadir}/icons/hicolor/48x48/apps/omareel.png
%{_datadir}/icons/hicolor/64x64/apps/omareel.png
%{_datadir}/icons/hicolor/128x128/apps/omareel.png
%{_datadir}/icons/hicolor/256x256/apps/omareel.png
%{_datadir}/icons/hicolor/512x512/apps/omareel.png
