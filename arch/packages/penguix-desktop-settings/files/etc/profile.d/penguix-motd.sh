# Penguix login banner (short). Full info: fastfetch
if [ -n "$PS1" ] && [ -z "$PENGUIX_MOTD_SHOWN" ]; then
  export PENGUIX_MOTD_SHOWN=1
  printf '\n  Penguix 1.0  ·  sudo penguix-update  ·  fastfetch\n\n'
fi
