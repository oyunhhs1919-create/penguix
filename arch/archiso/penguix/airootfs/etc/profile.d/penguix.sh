if [ "$(tty)" = "/dev/tty1" ] && [ -z "${PENGUIX_INSTALL_STARTED:-}" ]; then
    export PENGUIX_INSTALL_STARTED=1
    penguixinstall
fi
PS1='\u@penguix:\w\$ '
export PS1
