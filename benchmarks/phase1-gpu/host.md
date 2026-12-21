## Host (run 2, 2026-12-21 07:02 UTC, Vast.ai instance)
```
NVIDIA-SMI 595.99.02   Driver Version: 595.99.02   CUDA Version: 13.2
GPU 0: NVIDIA RTX 6000 Ada Generation, 49140 MiB, 180 W cap
(426 MiB in use by the template's own ComfyUI, pid 1204)
Ubuntu 24.04.5 LTS, kernel 6.8.0-151-generic, 20 vCPU
RAM 62 GiB, swap 7 GiB
Disk: overlay 260G, 22G used after install (239G free)
```
Template services already listening (not ours): Caddy on *:8188 and *:8288,
template ComfyUI on 127.0.0.1:18188. Our isolated ComfyUI ran on 127.0.0.1:8388.
Template ComfyUI at 426f5eea before and after the run (untouched).
