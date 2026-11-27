# Ceph distributed storage lab

A reproducible design for exercising Ceph object storage inside a disposable virtual machine. **No Ceph cluster, failure drill, or storage benchmark has been run in the authoring environment.** Unit tests only verify the standalone SHA-256 helper.

```mermaid
flowchart LR
  subgraph VM[Disposable isolated virtual machine]
    C[Ceph client] --> M[Monitor / manager]
    C --> P[Replicated pool]
    P --> O1[OSD 1: virtual disk]
    P --> O2[OSD 2: virtual disk]
    P --> O3[OSD 3: virtual disk]
  end
```

## Safety boundary

Use a fresh VM, never the host or an existing machine. Attach three new empty virtual disks dedicated to the VM; record their identities and sizes in the hypervisor before boot. Never use, format, wipe, or pass through physical disks. Take a VM snapshot and confirm backups before experimentation. Ceph normally expects whole devices and may destroy data on selected devices. Do not run disk setup commands until each virtual device has been positively identified inside the guest.

A single VM with three OSDs demonstrates replication across virtual devices, **not** host-level high availability. For genuine host failure tolerance, use three independent VM hosts with separate failure domains and a properly designed CRUSH map.

## Installation and exercise

1. Create a disposable Ubuntu VM with enough resources for three small virtual OSDs, networking limited to the lab, and three empty virtual disks. Use the [MicroCeph installation documentation](https://canonical-microceph.readthedocs-hosted.com/latest/tutorial/single-node/) for your exact release. Install and bootstrap MicroCeph **inside that VM only**.
2. One possible **VM-only** alternative to dedicated virtual disks is `sudo microceph disk add loop,4G,3`, which creates three file-backed OSDs inside the disposable guest. Check available guest disk space first. Do not run it on the host. If using dedicated virtual disks instead, identify the three dedicated virtual disks using `lsblk -o NAME,SIZE,TYPE,MODEL,SERIAL` and the hypervisor. Follow the official MicroCeph disk-add instructions for those exact devices. Stop if any device identity is uncertain; do not select a host disk or a guest system disk.
3. Run `sudo microceph.ceph status`, `sudo microceph.ceph osd tree` and `sudo microceph.ceph df`. Create a test pool using the version-appropriate official Ceph commands. For a single-host exercise, replication across OSDs requires an explicitly configured OSD-level CRUSH failure domain; do not imply that three replicas on one host survive a host failure. Keep the default safe configuration until the CRUSH rule and pool settings are understood.
For a disposable **single-node VM only**, after confirming that all three intended virtual OSDs are present and healthy, the following explicit example creates an OSD-level rule and a replicated pool. Verify the commands against the MicroCeph/Ceph release in the guest. These change cluster configuration and must never be run on an existing cluster:

```sh
sudo microceph.ceph osd crush rule create-replicated lab-osd-rule default osd
sudo microceph.ceph osd pool create lab-objects 32
sudo microceph.ceph osd pool set lab-objects crush_rule lab-osd-rule
sudo microceph.ceph osd pool set lab-objects size 3
sudo microceph.ceph osd pool get lab-objects size
sudo microceph.ceph -s
```

Do not lower `min_size` to hide an availability problem. Wait for placement groups to become healthy before writing.

4. With a healthy test pool, upload an independently generated file with `rados -p <lab-pool> put <object-name> <source-file>`, retrieve with `rados -p <lab-pool> get <object-name> <retrieved-file>`, and compare with `python3 src/integrity.py <source-file> <retrieved-file>`. Run client commands with the guest's configured Ceph credentials; never export them into this repository.
5. In the disposable VM, optionally stop one OSD through the supported manager for your version. Record `ceph -s` before, during and after recovery. A single-host cluster or insufficient available OSDs may go degraded or unavailable. Restart the same OSD and confirm recovery; do not claim success without checking health and retrieval. Do not mark out or remove OSDs automatically.

## Measurements, tests, cleanup

Run `python -m unittest discover -s tests -v` for the hash helper. Capture `ceph df`, `ceph osd df`, elapsed file transfer time, and guest CPU/memory before and during the run; document file size, replica count, VM resources, and versions. See [resource report](docs/resource-report.md) and [troubleshooting](docs/troubleshooting.md).

When finished, shut down and delete only the disposable VM and the virtual disks created for it using the hypervisor. This destroys their contents. Never run host-side disk cleanup commands against physical devices. The VM snapshot can be restored instead when applicable.
