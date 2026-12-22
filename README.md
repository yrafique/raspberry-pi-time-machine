<p align="center">
  <picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/hero-phone-dark.svg">
    <source media="(max-width: 600px)" srcset="docs/assets/hero-phone-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
    <img src="docs/assets/hero-light.svg" width="100%" alt="Time Machine on a Raspberry Pi. Turn a spare USB drive into a backup server for your Macs. A timeline shows the backups that are kept: hourly for 24 hours, daily for a month, weekly until the disk is full.">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licence: MIT" src="https://img.shields.io/badge/licence-MIT-1A7F37"></a>
  <img alt="Written in Bash" src="https://img.shields.io/badge/scripts-Bash-555">
  <img alt="Runs on Debian 13, Raspberry Pi OS" src="https://img.shields.io/badge/runs_on-Debian_13_%C2%B7_Raspberry_Pi_OS-555">
</p>

A guide and a set of scripts that turn a Raspberry Pi and an old USB drive into a network backup disk for Time Machine. Each Mac gets its own login and its own private share, and finds it in System Settings without anyone typing an address.

It started with a 2 TB drive retired from an old NAS and a Pi 4 with nothing to do. Every step here is a command you can paste or a script you can run, with the reason next to it.

## See it

<p align="center"><img src="docs/images/time-machine-working.png" width="680" alt="Time Machine settings on a Mac: the TimeMachine-Personal share, 1.83 TB available, Encrypted, backups from 2026-10-18 to today, next backup Automatic (hourly). The host name is covered."></p>
<p align="center"><sub>A Mac backing up to the Pi every hour. Real screenshot, with the host name covered.</sub></p>

## How it works

<p>
<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/architecture-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/architecture-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" width="100%" alt="Avahi on the Raspberry Pi announces each share to the Macs over Bonjour. The Macs connect to Samba on port 445 through the home network. Samba writes over USB 3 to an ext4 drive with one private folder per Mac. smartd reads the drive's SMART data.">
</picture>
</p>

1. **Avahi** announces every share over Bonjour, so it appears in the Mac's list of backup disks.
2. The Mac signs in to **Samba** with its own user. The `vfs_fruit` module adds the Apple extensions Time Machine needs.
3. Samba writes to that user's folder on the **USB drive**. The other Mac's login is refused.
4. **smartd** schedules a short self-test every day and a long one every Sunday, and leaves the drive alone while it sleeps.

At boot, systemd holds Samba back until the drive is mounted, so a missing drive never means backups landing on the SD card. [Chapter 1](docs/01-how-it-works.md) has the longer version.

## Set it up

You need a Raspberry Pi (a Pi 4 was used here), a USB drive, an Ethernet cable, and Macs on macOS 11 or later.

> [!CAUTION]
> Step 2 **erases the drive**. Copy anything you want to keep first.

On the Pi, over SSH:

```bash
sudo apt-get install -y git
git clone https://github.com/yrafique/raspberry-pi-time-machine.git timemachine-pi
cd timemachine-pi
cp config.env.example config.env
nano config.env                # choose the drive and one name per Mac
sudo ./scripts/setup-all.sh    # asks before it erases anything
```

Then on each Mac: **System Settings → General → Time Machine → Add Backup Disk**.

`setup-all.sh` runs the steps below in order. You can also take them one at a time.

1. `01-install-packages.sh` installs Samba, Avahi and the disk tools. First: [prepare the Pi](docs/02-prepare-the-pi.md).
2. `02-prepare-drive.sh` **erases** the drive, formats it as ext4 and mounts it at boot. More: [prepare the drive](docs/03-prepare-the-drive.md).
3. `03-configure-shares.sh` creates one user, folder and share per Mac, and the Bonjour file. More: [install the server](docs/04-install-the-server.md).
4. `04-harden.sh` sets the boot order, start at boot and drive health checks. More: [survive reboots](docs/06-persistence-and-hardening.md).
5. `verify.sh` checks the drive, services, shares and Bonjour, and changes nothing. If something fails: [troubleshooting](docs/08-troubleshooting.md).

Then [connect your Macs](docs/05-connect-your-macs.md). Later: [speed](docs/07-performance.md) and [maintenance](docs/09-maintenance.md).

### Settings

All of them live in `config.env`, which git ignores.

| Setting and default | Meaning |
|---|---|
| `DISK=/dev/sda` | The whole drive to erase and use, named as `lsblk` prints it |
| `USERS="personal"` | One name per Mac, separated by spaces |
| `MOUNT_POINT=/srv/timemachine` | Where the drive is mounted |
| `LABEL=TimeMachine` | Name of the filesystem |
| `SMART_DEVICE_TYPE=sat` | How to read drive health. `sat` suits most USB enclosures |

## Design decisions

- **Plain Samba, no container and no NAS image.** Every part is a normal Debian package and a readable config file, so you can see it, change it and fix it.
- **One share and one login per Mac.** A work laptop and a personal one can't read or delete each other's backups, and either can be removed cleanly.
- **Safe to run again.** The share script rebuilds only its own block in `smb.conf`, and checks the result with `testparm` before installing it.
- **The drive is mounted by UUID with `nofail`.** Device names can change between boots, and a dead drive should not stop the Pi from starting.

## Limits

- **It is one drive.** This is a second copy, not an off-site backup. If the house floods, both copies are gone.
- **Encryption is your choice.** The Pi stores what the Mac sends. Turn on encryption in Time Machine if others can reach the Pi.
- **No quotas.** One Mac with far more data can crowd out the others. [Chapter 1](docs/01-how-it-works.md) shows the setting for a limit.
- **The first backup is slow.** A 30-second sample over Wi-Fi showed about 15 MB/s, or roughly 9 hours for 500 GB. Use Ethernet for the first one.
- **Samba versions matter.** 4.21.0 to 4.22.5 break Time Machine on macOS 26. Debian 13 ships 4.22.11, and `verify.sh` checks.
- **Name the drive exactly.** The guard against erasing the boot disk compares device names, so use `/dev/sda`, not a `/dev/disk/by-id/` link.
- **Clear out a removed Mac's folder** before adding a new Mac. Linux can give the new user the old user's number, and with it the old folder.

## What was tested

| Where | What |
|---|---|
| Raspberry Pi 4 Model B, WD Red 2 TB over USB 3.0, gigabit Ethernet, Debian 13 | The working setup in the screenshot, with a Mac on macOS 26. The drive was erased by hand with the commands in step 2, not by the script |
| Clean Debian 13 container, Samba 4.22.11 | Steps 1 and 3, `add-mac.sh` and `remove-mac.sh`. A user could open their own share and was refused on another's. No Mac, USB drive or systemd was involved |

There is no automated test suite. If a script misbehaves on your hardware, please [open an issue](https://github.com/yrafique/raspberry-pi-time-machine/issues).

## What is in here

```
scripts/              setup, health check, add or remove a Mac, drive benchmark
docs/                 nine short chapters and their pictures
config.env.example    the settings above
config/mac/           optional workaround for Macs talking to an affected Samba
tools/diagrams/       Python that draws the pictures in the chapters
requirements-apt.txt  every package, and why it is needed
```

## Licence

[MIT](LICENSE). Not affiliated with Apple or Raspberry Pi. Time Machine and Raspberry Pi are trademarks of their owners.
