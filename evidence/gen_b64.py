import base64, hashlib

script = '''#!/bin/bash
set -e

echo "== step1: pvcreate on md1 =="
pvcreate -y /dev/md1

echo "== step2: get new PV uuid =="
NEWUUID=$(pvs --noheadings -o uuid /dev/md1 | tr -d ' ')
echo "NEW PV UUID: $NEWUUID"

echo "== step3: write clean metadata =="
mkdir -p /etc/lvm/archive
cat > /etc/lvm/archive/pool1_00002-manual.vg <<MDEOF
contents = "Text Format Volume Group"
version = 1

description = "manual rebuild"

creation_host = "DX4600"
creation_time = 1790000000

pool1 {
\tid = "HsRozc-naA2-X1uH-2YZ3-0aLE-1A3G-tstegy"
\tseqno = 3
\tformat = "lvm2"
\tstatus = ["RESIZEABLE", "READ", "WRITE"]
\tflags = []
\textent_size = 8192
\tmax_lv = 0
\tmax_pv = 0
\tmetadata_copies = 0

\tphysical_volumes {

\t\tpv0 {
\t\t\tid = "$NEWUUID"
\t\t\tdevice = "/dev/md1"

\t\t\tstatus = ["ALLOCATABLE"]
\t\t\tflags = []
\t\t\tdev_size = 15595788288
\t\t\tpe_start = 2048
\t\t\tpe_count = 1903782
\t\t}
\t}

\tlogical_volumes {

\t\tstorage0 {
\t\t\tid = "enIkVf-bb74-XaIv-hbf7-kT7J-wIQW-QRWdAZ"
\t\t\tstatus = ["READ", "WRITE", "VISIBLE"]
\t\t\tflags = []
\t\t\tcreation_time = 1790791253
\t\t\tcreation_host = "UGREEN-40A4"
\t\t\tsegment_count = 1

\t\t\tsegment1 {
\t\t\t\tstart_extent = 0
\t\t\t\textent_count = 1903782

\t\t\t\ttype = "striped"
\t\t\t\tstripe_count = 1

\t\t\t\tstripes = [
\t\t\t\t\t"pv0", 0
\t\t\t\t]
\t\t\t}
\t\t}
\t}

}
MDEOF

echo "== step4: vgcfgrestore =="
vgcfgrestore -f /etc/lvm/archive/pool1_00002-manual.vg pool1

echo "== step5: activate VG =="
vgchange -ay pool1
lvs

echo "== step6: check filesystem signature =="
blkid /dev/pool1/storage0 || true
lsblk -f /dev/pool1/storage0

echo "== DONE =="
echo "if blkid shows xfs, run:"
echo "  mkdir -p /mnt/rescue && mount -t xfs -o ro,norecovery /dev/pool1/storage0 /mnt/rescue && ls /mnt/rescue | head"
'''

b = base64.b64encode(script.encode()).decode()
with open(r"D:\桌面\workbuddy归档\04_系统与权限\fix_pool1_base64.txt", "w") as f:
    f.write(b + "\n")
print("BASE64:")
print(b)
print()
print("MD5:", hashlib.md5(script.encode()).hexdigest())
print("B64LEN:", len(b))
