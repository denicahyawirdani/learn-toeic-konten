"""Membaca packs/core.json di branch lain lewat git, supaya ID permanen tidak bentrok antar-branch yang belum digabung (ADR-0002)."""
import functools, json, os, subprocess

PACK = "packs/core.json"

def git(*a):
    """Keluaran perintah git, atau None bila gagal (bukan repo git, ref tidak ada)."""
    try: r = subprocess.run(["git", *a], capture_output=True, text=True)
    except OSError: return None
    return r.stdout if r.returncode == 0 else None

@functools.lru_cache(maxsize=None)
def _blob(sha):
    return json.loads(git("cat-file", "blob", sha))

def paket_di(ref):
    """Isi packs/core.json di sebuah ref, atau None. Ref yang isinya sama hanya dibaca sekali."""
    sha = git("rev-parse", "--verify", "--quiet", f"{ref}:{PACK}")
    return _blob(sha.strip()) if sha else None

def ref_utama():
    """KONTEN_PEMBANDING bila diisi (CI: branch tujuan pull request), selain itu origin/main, atau main bila tidak ada remote, atau None."""
    pilih = os.environ.get("KONTEN_PEMBANDING")
    return next((r for r in ((pilih,) if pilih else ("origin/main", "main")) if git("rev-parse", "--verify", "--quiet", r + "^{commit}")), None)

def ref_claude():
    """Semua branch claude/* di origin dan lokal."""
    return (git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/claude", "refs/heads/claude") or "").split()

def paket_dasar():
    """(nama, paket) di titik branch ini berpisah dari main: yang ada di sana adalah Konten lama, sisanya baru di branch ini."""
    u = ref_utama()
    if not u: return None, None
    dasar = (git("merge-base", "HEAD", u) or "").strip() or u
    return f"{u} ({dasar[:9]})" if dasar != u else u, paket_di(dasar)

def soal_di_cabang():
    """{ref: {id: Soal}} untuk main dan semua branch claude/*; kosong bila git tidak bisa dibaca."""
    refs = [r for r in ("origin/main", "main") if paket_di(r)] + ref_claude()
    return {r: {q["id"]: q for q in p["bank"]} for r in refs for p in [paket_di(r)] if p}
