iso_name="penguix"
iso_label="PENGUIX_$(date +%Y%m)"
iso_publisher="Penguix <https://oyunhhs1919-create.github.io/penguix>"
iso_application="Penguix Live/Install"
iso_version="$(date +%Y.%m.%d)"
install_dir="arch"
buildmodes=('iso')
bootmodes=('bios.syslinux' 'uefi.systemd-boot')
cow_spaces=('/dev/disk/by-label/PENGUIX_PERSIST')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'xz' '-Xbcj' 'x86' '-b' '1M' '-Xdict-size' '1M')
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/root"]="0:0:750"
  ["/root/.automated_script.sh"]="0:0:755"
)
