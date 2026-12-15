if [ "$(tty)" = "/dev/tty1" ] && [ -z "${PENGUIX_INSTALL_STARTED:-}" ]; then
    export PENGUIX_INSTALL_STARTED=1
    archinstall --config /root/penguix.json
fi
