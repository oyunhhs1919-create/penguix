if [ "$(tty)" = "/dev/tty1" ] && [ -z "${PENGUIX_WELCOME:-}" ]; then
    export PENGUIX_WELCOME=1
    if command -v dialog >/dev/null 2>&1; then
        choice=$(dialog --clear --title "Penguix 1.0" \
            --menu "Hos geldiniz. Ne yapmak istersiniz?" 15 60 3 \
            1 "Penguix'i kur (disk)" \
            2 "Canli masaustu (startx)" \
            3 "Kabuk (shell)" 3>&1 1>&2 2>&3) || choice=3
        clear
        case "$choice" in
            1) penguixinstall ;;
            2) startx 2>/dev/null || echo "Masaustu icin: startx" ;;
        esac
    else
        penguixinstall
    fi
fi
PS1='\u@penguix:\w\$ '
export PS1
