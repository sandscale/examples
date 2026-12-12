import os
import pathlib
import shlex
import subprocess
import sys
import tempfile

from sandscale import Sandscale

API = os.environ.get("SANDSCALE_BASE_URL", "https://api.sandscale.dev")
here = pathlib.Path(__file__).resolve().parent

client = Sandscale()
box = client.sandboxes.create(template="builtin:base", timeout_seconds=300)
region = box.region

try:
    work = pathlib.Path(tempfile.mkdtemp(prefix="sandscale-ssh-"))
    key = work / "id_ed25519"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "sandscale-example", "-f", str(key)], check=True)

    # A short-lived certificate for this one sandbox, signed by your organization's SSH authority.
    cert = client.sandboxes.ssh_certificate(box.id, (work / "id_ed25519.pub").read_text().strip(), region=region)
    (work / "id_ed25519-cert.pub").write_text(cert.certificate + "\n")
    (work / "known_hosts").write_text(cert.known_hosts + "\n")
    print(f"certificate {cert.raw.get('key_id')} valid until {cert.raw.get('valid_before')}")

    # Nothing listens for SSH on the network: each session is a WebSocket on the API origin.
    proxy = f"{shlex.quote(sys.executable)} {shlex.quote(str(here / 'ws_proxy.py'))} {shlex.quote(API.replace('https://', 'wss://') + cert.raw['connect_path'])}"
    ssh = [
        "ssh", "-F", "/dev/null", "-i", str(key),
        "-o", f"CertificateFile={work / 'id_ed25519-cert.pub'}",
        "-o", f"UserKnownHostsFile={work / 'known_hosts'}",
        "-o", "StrictHostKeyChecking=yes",
        "-o", f"ProxyCommand={proxy}",
        f"{cert.raw['user']}@{cert.raw['host']}",
    ]
    out = subprocess.run(ssh + ["echo connected as $(whoami) to $(hostname); uname -sr"], capture_output=True, text=True, timeout=60)
    print(out.stdout.strip())
    if out.returncode != 0:
        print(out.stderr.strip(), file=sys.stderr)
    assert out.returncode == 0 and "connected as" in out.stdout
    print("\nThe same command line works in your terminal; add -t for an interactive shell.")
finally:
    client.sandboxes.stop(box.id, region=region)
