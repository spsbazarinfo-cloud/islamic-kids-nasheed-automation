"""Diagnose Kaggle NFS prerequisites before any HeartMuLa model download.

Downloads only the small hf-mount client and, when apt metadata is already
available, the nfs-common .deb. It never installs system packages. A real
mount is attempted only when mount.nfs exists and CAP_SYS_ADMIN is present.
"""
import hashlib
import json
import os
import shutil
import subprocess
import urllib.request

REPO_ID = "HeartMuLa/HeartMuLaGen"
HF_MOUNT_VERSION = "v0.15.0"
CACHE_LIMIT = 128 * 1024 * 1024


def run(cmd, timeout=60, env=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        return {"returncode": p.returncode, "stdout": (p.stdout or "")[-1500:],
                "stderr": (p.stderr or "")[-2000:]}
    except Exception as exc:
        return {"error": repr(exc)}


def capabilities():
    result = {"uid": os.getuid() if hasattr(os, "getuid") else None,
              "cap_eff": None, "cap_sys_admin": False, "nfs_kernel_supported": False}
    try:
        with open("/proc/self/status", encoding="utf-8") as f:
            for line in f:
                if line.startswith("CapEff:"):
                    value = line.split()[1]
                    result["cap_eff"] = value
                    result["cap_sys_admin"] = bool(int(value, 16) & (1 << 21))
                    break
    except Exception as exc:
        result["capability_read_error"] = repr(exc)
    try:
        with open("/proc/filesystems", encoding="utf-8") as f:
            result["nfs_kernel_supported"] = any(
                line.strip().endswith("nfs") or line.strip().endswith("nfs4")
                for line in f
            )
    except Exception as exc:
        result["filesystem_read_error"] = repr(exc)
    return result


def download_hf_mount(bindir):
    url = "https://api.github.com/repos/huggingface/hf-mount/releases/tags/" + HF_MOUNT_VERSION
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "SPSBazar-NFS-probe"})
    with urllib.request.urlopen(req, timeout=30) as response:
        release = json.loads(response.read())
    assets = {a["name"]: a for a in release.get("assets", [])}
    for name in ("hf-mount-x86_64-linux", "hf-mount-nfs-x86_64-linux"):
        asset = assets.get(name)
        if not asset:
            raise RuntimeError("Release asset missing: " + name)
        target = os.path.join(bindir, name)
        req = urllib.request.Request(asset["browser_download_url"],
                                     headers={"User-Agent": "SPSBazar-NFS-probe"})
        with urllib.request.urlopen(req, timeout=120) as response, open(target, "wb") as out:
            shutil.copyfileobj(response, out)
        expected = (asset.get("digest") or "").replace("sha256:", "")
        if expected:
            digest = hashlib.sha256()
            with open(target, "rb") as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    digest.update(block)
            if digest.hexdigest() != expected:
                raise RuntimeError("SHA256 mismatch: " + name)
        with open(target, "rb") as f:
            if f.read(4) != bytes([127, 69, 76, 70]):
                raise RuntimeError("Not Linux ELF: " + name)
        os.chmod(target, 0o755)
    shutil.copy2(os.path.join(bindir, "hf-mount-x86_64-linux"),
                 os.path.join(bindir, "hf-mount"))
    shutil.copy2(os.path.join(bindir, "hf-mount-nfs-x86_64-linux"),
                 os.path.join(bindir, "hf-mount-nfs"))


def obtain_mount_helper(tmp_root):
    result = {"apt_get": shutil.which("apt-get"), "dpkg_deb": shutil.which("dpkg-deb"),
              "apt_cache": shutil.which("apt-cache"), "download_attempted": False,
              "package_downloaded": False, "package_extracted": False,
              "mount_nfs_paths": []}
    apt_get = result["apt_get"]
    if not apt_get:
        result["reason"] = "apt-get unavailable"
        return result
    if not result["dpkg_deb"]:
        result["reason"] = "dpkg-deb unavailable"
        return result
    cache = run(["apt-cache", "policy", "nfs-common"], timeout=20)
    result["apt_policy"] = cache
    # Do not run apt-get update or install packages; use existing package indexes only.
    result["download_attempted"] = True
    pkgdir = os.path.join(tmp_root, "nfs-deb")
    os.makedirs(pkgdir, exist_ok=True)
    dl = run([apt_get, "download", "nfs-common"], timeout=180,
             env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"})
    result["download"] = dl
    debs = [os.path.join(pkgdir, n) for n in os.listdir(pkgdir) if n.endswith(".deb")]
    if not debs:
        # apt-get download writes to current directory; run in package directory.
        try:
            p = subprocess.run([apt_get, "download", "nfs-common"], cwd=pkgdir,
                               capture_output=True, text=True, timeout=180,
                               env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"})
            result["download_retry"] = {"returncode": p.returncode,
                                        "stdout": (p.stdout or "")[-1200:],
                                        "stderr": (p.stderr or "")[-1500:]}
        except Exception as exc:
            result["download_retry"] = {"error": repr(exc)}
        debs = [os.path.join(pkgdir, n) for n in os.listdir(pkgdir) if n.endswith(".deb")]
    if not debs:
        result["reason"] = "Could not fetch nfs-common .deb from existing apt indexes"
        return result
    result["package_downloaded"] = True
    extract = os.path.join(tmp_root, "nfs-common-root")
    os.makedirs(extract, exist_ok=True)
    unpack = run([result["dpkg_deb"], "-x", debs[0], extract], timeout=60)
    result["extract"] = unpack
    if unpack.get("returncode") != 0:
        result["reason"] = "dpkg-deb extraction failed"
        return result
    result["package_extracted"] = True
    for root, dirs, files in os.walk(extract):
        dirs[:] = dirs[:30]
        if "mount.nfs" in files:
            result["mount_nfs_paths"].append(os.path.join(root, "mount.nfs"))
    if result["mount_nfs_paths"]:
        helper = result["mount_nfs_paths"][0]
        result["mount_nfs_ldd"] = run(["ldd", helper], timeout=20) if shutil.which("ldd") else None
    else:
        result["reason"] = "nfs-common package extracted but mount.nfs was not found"
    return result


def probe_tmp_capacity(required_gib=34):
    """Reserve and release real filesystem blocks to test /tmp quota, not just df free space."""
    path = "/tmp/heartmula-nfs-diagnostics/tmp-capacity-probe.bin"
    required_bytes = int(required_gib * 1024**3)
    result = {"path": path, "required_gib": required_gib, "attempted": True,
              "allocated": False, "cleaned": False}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            if hasattr(os, "posix_fallocate"):
                os.posix_fallocate(fd, 0, required_bytes)
                result["allocation_method"] = "posix_fallocate"
            else:
                # Conservative fallback: physically write 256 MiB, not a sparse truncate.
                block = bytes(1024 * 1024)
                written = 0
                while written < 256 * 1024**2:
                    os.write(fd, block)
                    written += len(block)
                result["allocation_method"] = "256MiB_write_fallback"
                result["fallback_written_mib"] = written // (1024**2)
            result["allocated"] = True
        finally:
            os.close(fd)
    except Exception as exc:
        result["error"] = repr(exc)
    finally:
        try:
            if os.path.exists(path):
                os.remove(path)
            result["cleaned"] = not os.path.exists(path)
        except Exception as exc:
            result["cleanup_error"] = repr(exc)
    result["tmp_free_gib_after"] = round(shutil.disk_usage("/tmp").free / 1024**3, 2)
    return result


def main():
    tmp_root = "/tmp/heartmula-nfs-diagnostics"
    bindir = os.path.join(tmp_root, "hf-mount-bin")
    mountpoint = os.path.join(tmp_root, "mount")
    cache = os.path.join(tmp_root, "cache")
    os.makedirs(bindir, exist_ok=True)
    os.makedirs(mountpoint, exist_ok=True)
    os.makedirs(cache, exist_ok=True)
    result = {"attempted": True, "status": "diagnostic_only", "backend": "NFS",
              "hf_mount_version": HF_MOUNT_VERSION, "repo_id": REPO_ID,
              "cache_limit_mib": 128, "files_read": [], "bytes_read": 0}
    result["capabilities"] = capabilities()
    result["tmp_capacity_probe"] = probe_tmp_capacity(34)
    result["system_tools"] = {name: shutil.which(name) for name in
                              ("mount.nfs", "mount.nfs4", "mount", "umount", "fusermount3")}
    result["nfs_common"] = obtain_mount_helper(tmp_root)
    try:
        if shutil.disk_usage("/tmp").free < 1024**3:
            raise RuntimeError("Less than 1 GiB free on /tmp")
        download_hf_mount(bindir)
        env = os.environ.copy()
        env["PATH"] = bindir + os.pathsep + env.get("PATH", "")
        helper_paths = result["nfs_common"].get("mount_nfs_paths", [])
        if helper_paths:
            helper_dir = os.path.dirname(helper_paths[0])
            env["PATH"] = helper_dir + os.pathsep + env["PATH"]
            libdirs = []
            for root, dirs, files in os.walk(os.path.join(tmp_root, "nfs-common-root")):
                if "libnfsidmap.so.1" in files or any(x.startswith("libtirpc.so") for x in files):
                    libdirs.append(root)
            if libdirs:
                env["LD_LIBRARY_PATH"] = os.pathsep.join(libdirs) + os.pathsep + env.get("LD_LIBRARY_PATH", "")
        result["hf_mount_binaries_downloaded"] = True
        caps = result["capabilities"]
        if not helper_paths:
            result["status"] = "blocked_missing_mount_nfs"
        elif not caps["cap_sys_admin"]:
            result["status"] = "blocked_missing_cap_sys_admin"
        elif not caps["nfs_kernel_supported"]:
            result["status"] = "blocked_kernel_nfs_unsupported"
        else:
            cmd = [os.path.join(bindir, "hf-mount"), "start", "--cache-dir", cache,
                   "--cache-size", str(CACHE_LIMIT), "repo", REPO_ID, mountpoint]
            started = run(cmd, timeout=120, env=env)
            result["start"] = started
            if started.get("returncode") == 0:
                result["is_mountpoint"] = os.path.ismount(mountpoint)
                found = []
                for root, dirs, names in os.walk(mountpoint):
                    dirs[:] = dirs[:20]
                    for name in names:
                        found.append((os.path.relpath(os.path.join(root, name), mountpoint),
                                      os.path.join(root, name)))
                        if len(found) >= 100:
                            break
                    if len(found) >= 100:
                        break
                result["listed_file_count"] = len(found)
                for rel, full in [x for x in found if x[0].lower().endswith(".json")][:3]:
                    if os.path.getsize(full) > 1024 * 1024:
                        continue
                    with open(full, "rb") as f:
                        data = f.read(1024 * 1024 + 1)
                    json.loads(data.decode("utf-8"))
                    result["files_read"].append({"path": rel, "bytes": len(data)})
                    result["bytes_read"] += len(data)
                result["status"] = ("nfs_mount_and_metadata_read_success" if result["files_read"]
                                    else "mounted_but_metadata_read_failed")
                stop = run([os.path.join(bindir, "hf-mount"), "stop", mountpoint],
                           timeout=30, env=env)
                result["stop"] = stop
            else:
                result["status"] = "mount_attempt_failed"
    except Exception as exc:
        result["error"] = repr(exc)
        result["status"] = "diagnostic_error"
    finally:
        if os.path.ismount(mountpoint) and shutil.which("umount"):
            result["emergency_unmount"] = run(["umount", mountpoint], timeout=20)
        result["mountpoint_clean_after_test"] = not os.path.ismount(mountpoint)
        result["tmp_free_gib"] = round(shutil.disk_usage("/tmp").free / 1024**3, 2)
    return result


if __name__ == "__main__":
    print("HEARTMULA_NFS_PROBE_RESULT=" + json.dumps(main(), ensure_ascii=False))
