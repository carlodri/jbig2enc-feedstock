#!/bin/bash
set -euxo pipefail

# MESON_ARGS sets the prefix, libdir and build type, and the cross file when
# cross-compiling
meson setup builddir ${MESON_ARGS} --wrap-mode=nofallback

meson compile -C builddir -j "${CPU_COUNT:-1}"
meson install -C builddir
