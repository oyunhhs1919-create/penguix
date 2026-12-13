# Penguix kernels

## Default: `linux-image-penguix-lts`

Wraps the newest Debian LTS kernel. No custom build, no extra maintenance.
Everything below is already enabled in Debian's kernel except the extras.

## Optional: `linux-image-penguix-edge`

Mainline kernel from kernel.org, built by Penguix, for new hardware.
Built with `config-edge.fragment` merged onto the Debian config.

```bash
./kernel/build-kernel.sh 6.12.4
```

This produces `linux-image-penguix-edge_*.deb` and `linux-headers-penguix-edge_*.deb`
in `out/kernel/`.

## Patches

`patches/` holds optional scheduler patches. `BORE` is applied only when
`BORE=1` is set, because it conflicts with sched-ext experiments and needs
its own QA pass.

## What is enabled

| Feature | Why |
|---|---|
| `CONFIG_SCHED_CLASS_EXT` | scx_lavd / scx_bpfland for smooth desktop and gaming |
| `CONFIG_PREEMPT_DYNAMIC` + `preempt=full` | low input latency |
| BBR + fq_codel | better throughput on lossy links |
| `amd-pstate=active` | modern AMD CPU frequency scaling |
| zram (zstd) | compressed swap in RAM |
| PSI + memcg | systemd-oomd can act before the machine freezes |
| BTF | eBPF tools and sched-ext work out of the box |
