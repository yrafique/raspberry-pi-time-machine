<p align="center">
  <picture>
    <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/hero-phone-dark.svg">
    <source media="(max-width: 600px)" srcset="docs/assets/hero-phone-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
    <img src="docs/assets/hero-light.svg" width="100%" alt="Time Machine on a Raspberry Pi. Three stacks of backups, one per Mac, stand on one small USB drive: weekly slabs at the bottom, daily ones above, thin hourly sheets on top. A Raspberry Pi is cabled to the drive.">
  </picture>
</p>

A guide and a set of Bash scripts that turn a Raspberry Pi and a spare USB drive into a network backup disk for every Mac in the house.

**[See it](#see-it) · [Architecture](#architecture) · [Under the hood](#under-the-hood) · [Quick start](#quick-start)**

<p>
  <a href="LICENSE"><img alt="Licence: MIT" src="https://img.shields.io/badge/licence-MIT-157A35"></a>
  <img alt="Written in Bash" src="https://img.shields.io/badge/scripts-Bash-555">
  <img alt="Runs on Debian 13, Raspberry Pi OS" src="https://img.shields.io/badge/runs_on-Debian_13_%C2%B7_Raspberry_Pi_OS-555">
</p>

It started with a 2 TB drive retired from an old NAS and a Pi 4 with nothing to do. Each Mac gets its own login and its own private share, and finds it in System Settings without anyone typing an address. The hard part is not sharing a folder. It is never erasing the wrong disk, and never letting a backup land on the SD card because the drive was missing.

## See it

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/mac-phone-dark.png">
  <source media="(max-width: 600px)" srcset="docs/assets/mac-phone-light.png">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/mac-dark.png">
  <img src="docs/assets/mac-light.png" width="100%" alt="Time Machine settings on a Mac: the TimeMachine-Personal share, 1.83 TB available, Encrypted, backups from 2026-10-18 to today, next backup Automatic (hourly). The host name is covered.">
</picture>

<sub>A Mac backing up to the Pi every hour. Real screenshot, with the host name covered.</sub>

One script creates the logins, folders and shares. Here it runs, and then one Mac's login tries the other's share:

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/run-shares-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/run-shares-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/run-shares-dark.svg">
  <img src="docs/assets/run-shares-light.svg" width="100%" alt="Terminal. 03-configure-shares.sh creates users and folders, writes the Samba and Bonjour files, and lists TimeMachine-Personal and TimeMachine-Work. The user personal can list its own share. On the work share the answer is tree connect failed, NT_STATUS_ACCESS_DENIED.">
</picture>

<sub>Real output from a throwaway Debian 13 container with Samba 4.22.11, where service restarts were stubbed. The two logins were given passwords between the first command and the second. Saved in [`docs/assets/sample`](docs/assets/sample).</sub>

## Architecture

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/architecture-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/architecture-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/architecture-dark.svg">
  <img src="docs/assets/architecture-light.svg" width="100%" alt="config.env feeds scripts 01 to 04, which configure four services on the Raspberry Pi. avahi-daemon announces the shares to the Macs with multicast DNS on UDP 5353. The Macs send backups to smbd over SMB on TCP 445. smbd writes files over USB 3.0 to one private folder per Mac on an ext4 drive. systemd holds smbd until the drive is mounted. smartd reads the drive's SMART data.">
</picture>

Four standard Debian services do the work. The scripts only write their configuration, so there is nothing of mine running on the Pi afterwards.

## What setup does, and where it stops

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/setup-flow-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/setup-flow-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/setup-flow-dark.svg">
  <img src="docs/assets/setup-flow-light.svg" width="100%" alt="Flow chart of setup-all.sh. After installing packages it asks four questions before it erases anything: is config.env valid, is DISK a block device, is it different from the boot disk, and did you type its path back. Any no stops the setup. Then it erases and mounts the drive, checks the mount, creates users and folders, validates the new Samba configuration, installs it, sets the boot order and health checks, and verifies the result.">
</picture>

Each number is the script that does the step. The guards, answering three bad inputs:

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/assets/run-guards-phone-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/assets/run-guards-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/run-guards-dark.svg">
  <img src="docs/assets/run-guards-light.svg" width="100%" alt="Terminal. 02-prepare-drive.sh refuses three times: a file that is not a block device, the disk the system boots from, and an answer that does not match the device path, which ends with Not confirmed. Nothing was changed.">
</picture>

<sub>Real script output. The disks are simulated: every disk tool was replaced by a stand-in that only prints, so nothing could be erased.</sub>

## Under the hood

### Samba makes a Linux folder look like a Mac backup disk

macOS will only back up to a server that speaks Apple's SMB extensions. Samba's `vfs_fruit` module adds them, and `streams_xattr` keeps Mac metadata in ext4 extended attributes. [`03-configure-shares.sh`](scripts/03-configure-shares.sh) writes one block per Mac. Trimmed:

```ini
[TimeMachine-Personal]
   path = /srv/timemachine/personal
   valid users = personal
   vfs objects = catia fruit streams_xattr
   fruit:time machine = yes
   fruit:metadata = stream
   create mask = 0600
   directory mask = 0700
```

Privacy is enforced twice: `valid users` refuses the wrong login, and the folder belongs to a Linux user with mode `700` and no shell.

### Avahi puts the shares in the Mac's list

A Mac finds backup disks by asking the network for `_adisk._tcp`. The same script writes that record, with one `dk` line per share. The flag `0x82` marks it as a Time Machine disk.

```xml
<type>_adisk._tcp</type>
<txt-record>sys=waMa=0,adVF=0x100</txt-record>
<txt-record>dk0=adVN=TimeMachine-Personal,adVF=0x82</txt-record>
<txt-record>dk1=adVN=TimeMachine-Work,adVF=0x82</txt-record>
```

### systemd keeps backups off the SD card

If the drive is missing at boot, `/srv/timemachine` is just an empty folder on the SD card. A Mac could take that for a lost backup and start again from zero. Two lines prevent it:

```ini
# /etc/fstab: a dead drive may not block the boot
UUID=…  /srv/timemachine  ext4  defaults,noatime,nofail,x-systemd.device-timeout=30  0 2

# smbd.service.d/wait-for-drive.conf: no drive, no Samba
RequiresMountsFor=/srv/timemachine
```

So a Pi with no drive still boots and still answers SSH, and only file sharing stays off. [`04-harden.sh`](scripts/04-harden.sh) writes the second one, and schedules `smartd` to run a short self-test at 03:00 every day and a long one on Sundays, unless the drive is asleep.

<details>
<summary><b>Safe to run again</b>: how the share script edits <code>smb.conf</code> without breaking it</summary>
<br>

1. It copies the untouched file to `smb.conf.orig`, once.
2. In a temporary file, it removes its own marked block and Debian's default `[homes]`, `[printers]` and `[print$]` shares, then writes the block again from `config.env`.
3. `testparm` has to accept the temporary file before `install` puts it in place.

```bash
testparm -s "$tmp" >/dev/null 2>&1 || { …; die "Generated Samba config is invalid. Nothing was installed."; }
install -m 644 "$tmp" "$SMB_CONF"
```

Two runs in a row gave files with the same SHA-256. With `testparm` forced to fail, the old `smb.conf` was unchanged and the script said why.

</details>

<details>
<summary><b>The Samba versions that break macOS 26</b>, and the check for them</summary>
<br>

Samba 4.21.0 to 4.22.5 break Time Machine on macOS 26. [`verify.sh`](scripts/verify.sh) reads the installed version and fails on that range:

```bash
case "$ver" in
  4.21.*|4.22.[0-5]) bad "Samba $ver has the macOS 26 Time Machine bug. Need 4.22.6 or newer." ;;
```

Debian 13 ships 4.22.11. [Troubleshooting](docs/08-troubleshooting.md) has the symptoms and a workaround for the Mac.

</details>

## Quick start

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

| Setting and default | Meaning |
|---|---|
| `DISK=/dev/sda` | The whole drive to erase and use, named as `lsblk` prints it |
| `USERS="personal"` | One name per Mac, separated by spaces |
| `MOUNT_POINT=/srv/timemachine` | Where the drive is mounted |
| `LABEL=TimeMachine` | Name of the filesystem |
| `SMART_DEVICE_TYPE=sat` | How to read drive health. `sat` suits most USB enclosures |

Later, `add-mac.sh <name>` and `remove-mac.sh <name>` add or remove one Mac. Removing keeps its backups unless you pass `--delete-data`.

**The guide, one short chapter per step:** [how it works](docs/01-how-it-works.md) · [prepare the Pi](docs/02-prepare-the-pi.md) · [prepare the drive](docs/03-prepare-the-drive.md) · [install the server](docs/04-install-the-server.md) · [connect your Macs](docs/05-connect-your-macs.md) · [survive reboots](docs/06-persistence-and-hardening.md) · [speed](docs/07-performance.md) · [troubleshooting](docs/08-troubleshooting.md) · [maintenance](docs/09-maintenance.md)

## Design decisions

- **Plain Samba, no container and no NAS image.** Every part is a normal Debian package and a readable config file, so you can see it, change it and fix it.
- **One share and one login per Mac.** A work laptop and a personal one can't read or delete each other's backups, and either can be removed cleanly.
- **You type the device path, not "yes".** A reflex answer can't erase a drive.
- **The drive is mounted by UUID.** Device names can change between boots.

## Limits

- **It is one drive.** This is a second copy, not an off-site backup. If the house floods, both copies are gone.
- **Encryption is your choice.** The Pi stores what the Mac sends. Turn on encryption in Time Machine if others can reach the Pi.
- **No quotas.** One Mac with far more data can crowd out the others. [Chapter 1](docs/01-how-it-works.md) shows the setting for a limit.
- **The first backup is slow.** A 30-second sample over Wi-Fi showed about 15 MB/s, or roughly 9 hours for 500 GB. Use Ethernet for the first one.
- **Name the drive exactly.** The guard against erasing the boot disk compares device names, so use `/dev/sda`, not a `/dev/disk/by-id/` link.
- **Health checks follow the device name.** `smartd` watches the name in `DISK`. If the drive's name changes, update `DISK` and run step 4 again.
- **Clear out a removed Mac's folder** before adding a new Mac. Linux can give the new user the old user's number, and with it the old folder.

## What was tested

| Where | What |
|---|---|
| Raspberry Pi 4 Model B, WD Red 2 TB over USB 3.0, gigabit Ethernet, Debian 13 | The working setup in the screenshot, with a Mac on macOS 26. The drive was erased by hand with the commands in chapter 3, not by the script |
| Clean Debian 13 container, Samba 4.22.11 | Steps 1 and 3, `add-mac.sh`, `remove-mac.sh`, own share opened, other share refused, Bonjour record read back with `avahi-browse`. No Mac, USB drive or systemd was involved |
| Same container, simulated disks | The three refusals of step 2 shown above |
| Not tested here | Step 2 erasing a real drive, `setup-all.sh` from start to finish, a reboot |

There is no automated test suite. If a script misbehaves on your hardware, please [open an issue](https://github.com/yrafique/raspberry-pi-time-machine/issues).

## What is in here

```
scripts/              setup, health check, add or remove a Mac, drive benchmark
docs/                 nine short chapters and their pictures
docs/assets/          pictures on this page, the saved output, and the Python that draws them
config.env.example    the settings above
config/mac/           optional workaround for Macs talking to an affected Samba
tools/diagrams/       Python that draws the pictures in the chapters
requirements-apt.txt  every package, and why it is needed
```

## Licence

[MIT](LICENSE). Not affiliated with Apple or Raspberry Pi. Time Machine and Raspberry Pi are trademarks of their owners.
