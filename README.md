<p align="center">
  <img src="assets/header.svg" alt="MikroTik CHR Containerized — RouterOS in Docker via QEMU" width="100%">
</p>

<p align="center">
  <a href="https://github.com/sponsors/RamezHany"><img src="https://img.shields.io/badge/Sponsor-My%20open%20source-%23EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="GitHub Sponsors"/></a>
  <a href="https://github.com/RamezHany/Mikrotik-CHR-Containerized"><img src="https://img.shields.io/badge/Star-on%20GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="Star on GitHub"/></a>
</p>

# MikroTik CHR Containerized

MikroTik RouterOS (Cloud Hosted Router / CHR) running inside Docker via QEMU — a **plain vanilla** image built for reproducible deployments.

- **Vanilla by design:** The official RouterOS binary is downloaded directly from MikroTik at image build time and verified with a pinned SHA-256 checksum.
- **Nothing baked in:** The base disk contains no pre-configured users, passwords, or custom branding.
- **Post-boot provisioning:** Administrative users and branding packages (`.dpk`) are cleanly applied after boot via automated API provisioning.
- **Resource sizing:** Configured by default with 4 vCPUs, 4096 MB RAM, and a 1 GB disk — all tunable via environment variables (`QEMU_CPUS`, `QEMU_RAM`, `DISK_SIZE`).
- **Flexible hosting:** Built for the Dokploy template (RouterOS as a one-click deployment), but runs with Docker Compose or plain Docker on any host.

Full documentation is available in the [`docs/`](docs/) directory and served via GitHub Pages at:  
👉 **[https://ramezhany.github.io/Mikrotik-CHR-Containerized/](https://ramezhany.github.io/Mikrotik-CHR-Containerized/)**

## Status

- 📦 <!-- mikrotik-downloads:start -->**410 total downloads** (272 [Docker Hub](https://hub.docker.com/r/ramezhany1/mikrotik-chr-containerized) pulls + 138 [GHCR](https://github.com/RamezHany/Mikrotik-CHR-Containerized/pkgs/container/mikrotik-chr-containerized) downloads)<!-- mikrotik-downloads:end --> and counting (updated daily).
- ✅ **v1.0.0 released** — the image is published on GHCR and Docker Hub (`7.20.4` and `latest`).
- ✅ **Tested live on Dokploy** — deployed on a real Dokploy server: RouterOS 7.20.4 boots cleanly, WinBox / WebFig / SSH are reachable, and the configuration persists across redeploys.
- 🚀 **Official Dokploy template submitted** — [Dokploy/templates PR #1330](https://github.com/Dokploy/templates/pull/1330): the blueprint passed the templates repo validation (all CI checks green) and is awaiting maintainer review.

> ⚠️ **Official MikroTik software — full speed needs a license.** This image packages the **genuine, unmodified** MikroTik CHR (Cloud Hosted Router), downloaded directly from MikroTik's official servers and checksum-verified. Without activation it runs in CHR's **free mode, limited by MikroTik to 1 Mbit/s per interface**. Activate the free 60-day trial or buy a license (P1 / P10 / P-Unlimited) from your MikroTik account at **[mikrotik.com](https://mikrotik.com)** — see [Licensing & Activation](#licensing--activation) below.

---

## 1. Quickstart (Use Our Image)

The fastest path to running RouterOS CHR is pulling the published pre-built image. Most users start and stop here.

### Pull the Image

The published image is hosted on both GitHub Container Registry (GHCR) and Docker Hub:

**GitHub Container Registry (GHCR):**
```bash
docker pull ghcr.io/ramezhany/mikrotik-chr-containerized:7.20.4
```

**Docker Hub (Mirror):**
```bash
docker pull ramezhany1/mikrotik-chr-containerized:7.20.4
```
*(Tag `latest` is also available: `docker pull ramezhany1/mikrotik-chr-containerized:latest`)*

> [!WARNING]
> **Registry Naming Notice:**
> - **Docker Hub username:** `ramezhany1` (with a `1`)
> - **GitHub / GHCR owner:** `ramezhany` (no `1`)
> - **Repository:** `RamezHany/mikrotik-chr-containerized`

### Run with Docker Compose (Recommended)

1. Clone this repository:
   ```bash
   git clone https://github.com/RamezHany/mikrotik-chr-containerized.git
   cd mikrotik-chr-containerized
   ```

2. Start the router:
   ```bash
   docker compose up -d
   ```

*(Alternative: run it directly with `docker run` — the same settings as the compose):*
```bash
docker run -d \
  --name mikrotik-chr \
  --privileged \
  --cap-add NET_ADMIN \
  --device /dev/net/tun \
  -e QEMU_RAM=4096 \
  -e QEMU_CPUS=4 \
  -e DISK_SIZE=1G \
  -v mikrotik_data:/routeros/data \
  -p 8291:8291 \
  -p 8728:8728 \
  -p 808:80 \
  -p 322:22 \
  -p 1010:443 \
  --restart unless-stopped \
  ghcr.io/ramezhany/mikrotik-chr-containerized:7.20.4
```

**Three composes, one image.** This repository ships three compose files:

- `docker-compose.yml` — the ready-to-run one used above (published image, nothing to build).
- `docker-compose.dokploy.yml` — the exact compose submitted as the official Dokploy template; on Dokploy you can deploy the same setup as a one-click template.
- `docker-compose.dev.yml` — builds the image from source and carries the `provision` profile used in [One-Shot Provisioning](#one-shot-provisioning) below.

See [DEPLOY.md](DEPLOY.md) for the full deployment guide.

### First Login

A pristine CHR instance boots with factory default credentials:
- **Username:** `admin`
- **Password:** *(blank — press Enter)*

Connect immediately via:
- **WebFig (Browser):** `http://<host-ip>:808`
- **WinBox:** Connect to `<host-ip>:8291`
- **SSH:** `ssh -p 322 admin@<host-ip>`

> [!CAUTION]
> Do not leave the router with default credentials. Automated bots on the public internet scan for open RouterOS instances to hijack them. Change the password immediately, or run the one-shot provisioning runner below.

### Updating RouterOS

The image ships RouterOS 7.20.4, but you are **not** stuck on it. The guest is a genuine CHR, so RouterOS can be upgraded **in place, from inside the router**, to the latest stable release — no new image and no redeploy needed:

- **WebFig / WinBox:** *System → Packages → Check for Updates*, then **Download & Install** (stable channel).
- **Terminal:** `/system package update check-for-updates`, then `/system package update download`, then reboot to apply.

The guest needs internet access for the check, which the container's NAT provides out of the box. The upgrade **persists** across container restarts and redeploys because the guest disk lives on the named volume; it is only lost if you delete the volume, which reinstalls the image's shipped version.

> [!NOTE]
> Verified end-to-end on 2026-11-14: a fresh deploy from this compose came up, took its address, reached the internet, and was upgraded in place to the latest stable, **RouterOS 7.25.1** — running normally afterwards.


![WinBox System Resources: RouterOS 7.25.1 running on the containerized CHR](docs/images/winbox-routeros-7.25.1-resources.png)

*The same instance after the in-place upgrade: RouterOS 7.25.1 (build 2026-11-02) on the template sizing — 4 vCPUs, 4 GiB RAM, ~1 GiB disk.*

![WinBox: Resources and License windows of the upgraded instance](docs/images/winbox-routeros-7.25.1-overview.png)

![WinBox License window: CHR free level](docs/images/winbox-license-free.png)

*Upgrades need no paid license: the instance runs on the CHR free level (1 Mbit/s per interface) and updates normally.*

### One-Shot Provisioning

Once your `branding.dpk` package is placed in the project root directory alongside `docker-compose.dev.yml` (the provisioning profile lives in the development compose), apply branding, create your administrator, and secure the router with:

```bash
docker compose -f docker-compose.dev.yml --profile provision run --rm provision
```

> [!NOTE]
> **The scripts and the branding package in this repo are an example — make them yours.**
> `provision.py`, `defconfig.rsc`, and the `.dpk` workflow are one worked example of the provisioning model, including the example administrator name used in the docs. They are here to be copied and adapted, not used as-is:
>
> - Choose **your own** admin username and a strong password — never deploy the example credentials.
> - Generate **your own** branding package in [MikroTik's Branding Maker](https://mikrotik.com) — your logo, your router identity, your company URL.
> - Edit `defconfig.rsc` so a factory reset lands on **your** defaults, not the example's.
>
> The image stays vanilla either way; [PROVISIONING.md](PROVISIONING.md) explains the full model.

For detailed quickstart instructions, see **[docs/quickstart.md](docs/quickstart.md)**.

---

## 2. Build Your Own from Scratch

If you want to customize the image, inspect the internals, or build your own from source:

1. **The Vanilla Principle:** Pin the official RouterOS version and SHA-256 checksum (`7c1420075d27d1e72b132faf39805fc171e558b2ab8d54629bf4fc7bf7e44967` for `7.20.4`) and verify with `sha256sum -c` during image build.
2. **Build the Image:**
   ```bash
   docker build -t ghcr.io/ramezhany/mikrotik-chr-containerized:7.20.4 .
   ```

   Or build and run it in one step with the development compose: `docker compose -f docker-compose.dev.yml up -d --build`.
3. **Bridge/TAP Networking:** An internal bridge `br0` (`172.24.0.1/16`) and TAP interface `tap0` are created inside the container network namespace. A lightweight DHCP server (`udhcpd`) leases `172.24.0.2` to the RouterOS virtual NIC. Outbound NAT (`MASQUERADE`) provides internet access, and full inbound DNAT forwards exposed host traffic to `172.24.0.2`.
4. **Hardware Sizing:** Tunable via `QEMU_CPUS` (default 4), `QEMU_RAM` (default 4096), and `DISK_SIZE` (default 1G).

For the full step-by-step breakdown of the Dockerfile, entrypoint, and network plumbing, see **[docs/build-your-own.md](docs/build-your-own.md)**.

---

## 3. Provisioning & Branding

The image ships plain vanilla. Custom branding and initial administrative access are applied post-deploy by [`provision.py`](PROVISIONING.md):

1. **API Automation:** Logs in over the RouterOS API (`8728`) as `admin` (blank password).
2. **Account Creation:** Adds a full-access administrator (default `ramez` / `ramez`, group `full`) and verifies the new login on a second connection.
3. **Package Installation:** Serves `branding.dpk` via an ephemeral HTTP server, triggers `/tool/fetch` on the router, verifies file size, and issues `/system/reboot`.
4. **Hardening:** Disables the built-in `admin` account **LAST** after the new credentials and packages are confirmed.

### Factory Reset Survival (`defconfig.rsc`)

Branding packages created with MikroTik's Branding Maker (`mikrotik.com` → **Account** → **Other** → **Branding Maker**) can contain an ASCII console logo, system identity, and URLs.

> [!IMPORTANT]
> **Lesson learned:** If a `.dpk` is built without a default configuration script, running `/system reset-configuration` completely wipes custom users and returns the router to stock unauthenticated defaults.  
> By uploading [`defconfig.rsc`](defconfig.rsc) into the **"Default configuration"** field of the Branding Maker, the branded administrator, disabled default admin, and service hardening are embedded directly into the package. A factory reset automatically re-executes this configuration on reboot.

For details, see [PROVISIONING.md](PROVISIONING.md) and [docs/build-your-own.md](docs/build-your-own.md#7-branding--the-default-configuration).

---

## 4. Security: Why Credentials Change Immediately

Changing the default credentials the moment the router boots is not cosmetic — it is the **first and most vital security act**:

- **Active Scanning & Hijacking:** Internet-wide bots actively scan for default RouterOS instances. Once discovered, bots connect as `admin` / blank, change the password, and lock the legitimate owner out of their own router.
- **Closing the Attack Surface:** Our provisioning workflow completely disables the built-in `admin` account (`disabled=yes`) and leaves only the operator's private account created from their own package. Because every operator creates their own credentials, there is no shared default password.
- **Service Hardening:** Obsolete, unencrypted plaintext protocols (`telnet` on 23, `ftp` on 21) are disabled by [`defconfig.rsc`](defconfig.rsc).
- **Branding as Attribution:** Branding is attribution: it marks the appliance as configured and administered by the operator (identity `RMZ`, ASCII terminal banner, `ramez-hany.com`), acting as an administrative signature on the deployment.

Read the complete security rationale in **[docs/build-your-own.md#8-security-why-credentials-change-the-moment-the-router-boots](docs/build-your-own.md#8-security-why-credentials-change-the-moment-the-router-boots)**.

---

## 5. Port Mapping Reference & Philosophy

RouterOS services keep their **default ports inside the container**; only host-side ports shift to avoid clashes with host daemons or web proxies:

| Host Port | RouterOS Port | Protocol | Service | Description |
| :--- | :--- | :--- | :--- | :--- |
| **`8291`** | `8291` | TCP | WinBox | MikroTik desktop management client |
| **`8728`** | `8728` | TCP | RouterOS API | Plain API port used by `provision.py` |
| **`808`** | `80` | TCP | WebFig (HTTP) | Web management interface (host moves to `808` to free host port `80`) |
| **`322`** | `22` | TCP | SSH | Secure shell (host moves to `322` to avoid host SSH collision) |
| **`1010`** | `443` | TCP | SSTP Passthrough | Direct passthrough to RouterOS port `443` (host moves to `1010` to keep `443` open for reverse proxies) |

### Why 443, 80, and 22 Move (and 21/23 are Disabled)

- **Host Coexistence:** Host servers usually run their own SSH on port 22 and web proxies (Traefik, Nginx) on 80 and 443. Shifting host ports to 322, 808, and 1010 prevents binding clashes. If your host is dedicated and not using 22/80/443, 1:1 mapping works fine.
- **Plaintext Ports Disabled:** Port 21 (FTP) and Port 23 (Telnet) are not remapped; they are explicitly disabled in RouterOS for security.
- **Uncontested Ports Unchanged:** WinBox 8291 and API 8728 retain standard ports on both host and container.

> [!NOTE]
> This project does **not** configure VPN services, PPP users, or certificates. Port 1010 is mapped directly to container port 443 solely as an available passthrough path if you choose to configure SSTP inside RouterOS.

---

## 6. Verification Summary

The implementation was built and validated on Windows using Docker Desktop (TCG software emulation):

- **Image Checksum Validation:** SHA-256 verified against official MikroTik release.
- **Hardware Specs Confirmed:** 4 vCPUs (`cpu-count: 4`), 4096 MB RAM (`total-memory: 4294967296`), 1 GB disk space (`total-hdd-space: 1027608576`).
- **All Ports Verified:** WebFig (808 HTTP 200), WinBox (8291 TCP), API (8728 TCP/Login), SSTP (1010 TCP), and SSH (322 TCP shell login).
- **Reset Survival:** `/system reset-configuration` confirmed to automatically restore the branded admin and service hardening from `defconfig.rsc`.
- **Restart Persistence:** `docker compose restart` confirmed volume `/routeros/data` persists disk state without reset.

See the complete test evidence in **[docs/build-your-own.md](docs/build-your-own.md#9-verification-checklist-windows-test-evidence)**.

---

## Notes & Licensing

- **Persistence:** RouterOS disk state is stored on the `mikrotik_data` volume (`/routeros/data/chr.vdi`). Container restarts preserve all configuration.
- **Project License (this repo only):** Licensed under the [MIT License](LICENSE) — see Copyright & Trademarks below for what it does *not* cover.

### Licensing & Activation

This project does **not** include, grant, or resell any RouterOS license. The CHR inside the image is the **official MikroTik CHR release** — downloaded from MikroTik's official servers at image build time and verified against a pinned SHA-256 checksum. It is not cracked, patched, or modified in any way.

CHR is commercial software by **SIA Mikrotīkls**. It runs without activation in a **free level limited to 1 Mbit/s per interface**. To unlock full speed you activate a license on MikroTik's official website:

1. Create a free account at **[mikrotik.com/client](https://mikrotik.com/client)**.
2. Boot this image and note your CHR's **System ID** (WinBox / WebFig → *System → License*).
3. In your MikroTik account, open **CHR Licenses**: start the free **60-day trial**, or purchase a paid license — **P1** (1 Gbit/s per interface), **P10** (10 Gbit/s), or **P-Unlimited**.
4. Assign the license to your CHR's System ID — RouterOS activates it online; no license key file is involved.

Official references: **[mikrotik.com](https://mikrotik.com)** · [CHR product page](https://mikrotik.com/product/chr) · [CHR licensing documentation](https://help.mikrotik.com/docs/display/ROS/CHR+Licensing)

### Copyright & Trademarks

**MikroTik**, **RouterOS**, and **CHR** are registered trademarks of **SIA Mikrotīkls** (Latvia), and all rights in RouterOS and CHR belong exclusively to SIA Mikrotīkls. The MIT license of this repository covers **only** the container packaging written for this project (Dockerfile, entrypoint, provisioning scripts, and documentation) — it does **not** cover RouterOS/CHR itself, which remains governed by MikroTik's own license terms. This is an independent community project: it is not affiliated with, sponsored, or endorsed by SIA Mikrotīkls.
