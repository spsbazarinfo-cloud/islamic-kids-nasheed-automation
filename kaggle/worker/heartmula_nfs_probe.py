"""Controlled NFS mount probe: only reads small JSON files from HeartMuLaGen.

No model weights are accessed. Cache is capped at 128 MiB; all files live in /tmp.
"""
import hashlib, json, os, shutil, subprocess, urllib.request

def main():
    result = {"attempted": True, "status": "failed", "backend": "NFS",
              "version": "v0.15.0", "repo_id": "HeartMuLa/HeartMuLaGen",
              "cache_limit_mib": 128, "files_read": [], "bytes_read": 0}
    bindir, mountpoint, cache = "/tmp/hf-mount-bin", "/tmp/hf-mount-test", "/tmp/hf-mount-cache"
    os.makedirs(bindir, exist_ok=True); os.makedirs(mountpoint, exist_ok=True); os.makedirs(cache, exist_ok=True)
    env = os.environ.copy(); env["PATH"] = bindir + os.pathsep + env.get("PATH", "")
    started = False
    try:
        if shutil.disk_usage("/tmp").free < 1024**3: raise RuntimeError("Less than 1 GiB free on /tmp")
        url = "https://api.github.com/repos/huggingface/hf-mount/releases/tags/v0.15.0"
        req = urllib.request.Request(url, headers={"Accept":"application/vnd.github+json","User-Agent":"SPSBazar-NFS-probe"})
        with urllib.request.urlopen(req, timeout=30) as r: release = json.loads(r.read())
        assets = {a["name"]:a for a in release.get("assets",[])}
        for name in ("hf-mount-x86_64-linux","hf-mount-nfs-x86_64-linux"):
            asset = assets.get(name)
            if not asset: raise RuntimeError("Release asset missing: "+name)
            target = os.path.join(bindir,name)
            req = urllib.request.Request(asset["browser_download_url"],headers={"User-Agent":"SPSBazar-NFS-probe"})
            with urllib.request.urlopen(req,timeout=120) as r, open(target,"wb") as out: shutil.copyfileobj(r,out)
            expected=(asset.get("digest") or "").replace("sha256:","")
            if expected:
                h=hashlib.sha256()
                with open(target,"rb") as f:
                    for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
                if h.hexdigest()!=expected: raise RuntimeError("SHA256 mismatch: "+name)
            with open(target,"rb") as f:
                if f.read(4)!=bytes([127,69,76,70]): raise RuntimeError("Not Linux ELF: "+name)
            os.chmod(target,0o755)
        # The controller locates its backend by the canonical sibling name.
        shutil.copy2(os.path.join(bindir,"hf-mount-x86_64-linux"),os.path.join(bindir,"hf-mount"))
        shutil.copy2(os.path.join(bindir,"hf-mount-nfs-x86_64-linux"),os.path.join(bindir,"hf-mount-nfs"))
        cmd=[os.path.join(bindir,"hf-mount"),"start","--cache-dir",cache,
             "--cache-size",str(128*1024*1024),"repo",result["repo_id"],mountpoint]
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=120,env=env)
        result["start_exit_code"]=r.returncode
        result["start_stdout"]=(r.stdout or "")[-1200:]; result["start_stderr"]=(r.stderr or "")[-2000:]
        if r.returncode: raise RuntimeError("hf-mount start failed: "+str(r.returncode))
        started=True; result["is_mountpoint"]=os.path.ismount(mountpoint)
        found=[]
        for root,dirs,names in os.walk(mountpoint):
            dirs[:]=dirs[:20]
            for name in names:
                full=os.path.join(root,name); found.append((os.path.relpath(full,mountpoint),full))
                if len(found)>=100: break
            if len(found)>=100: break
        result["listed_file_count"]=len(found)
        for rel,full in [x for x in found if x[0].lower().endswith(".json")][:3]:
            if os.path.getsize(full)>1024*1024: continue
            with open(full,"rb") as f: data=f.read(1024*1024+1)
            json.loads(data.decode("utf-8"))
            result["files_read"].append({"path":rel,"bytes":len(data)}); result["bytes_read"]+=len(data)
        if not result["files_read"]: raise RuntimeError("No small JSON metadata file could be read")
        result["status"]="nfs_mount_and_metadata_read_success"
    except Exception as e: result["error"]=repr(e)
    finally:
        if started:
            try:
                r=subprocess.run([os.path.join(bindir,"hf-mount"),"stop",mountpoint],
                                 capture_output=True,text=True,timeout=30,env=env)
                result["stop_exit_code"]=r.returncode
            except Exception as e: result["stop_error"]=repr(e)
            if os.path.ismount(mountpoint) and shutil.which("umount"):
                try: subprocess.run(["umount",mountpoint],capture_output=True,timeout=20)
                except Exception as e: result["umount_error"]=repr(e)
        result["mountpoint_clean_after_test"]=not os.path.ismount(mountpoint)
        result["tmp_free_gib"]=round(shutil.disk_usage("/tmp").free/1024**3,2)
    return result

if __name__=="__main__":
    result=main()
    print("HEARTMULA_NFS_PROBE_RESULT="+json.dumps(result,ensure_ascii=False))
