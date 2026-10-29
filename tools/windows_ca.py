"""Make a public CA bundle using Windows trust, without accessing private keys.

Only needed on managed Windows networks that add a trusted corporate/AV root.
Never disables TLS verification. Not a production runtime dependency.
"""
import ssl
from pathlib import Path

import certifi

target = Path(__file__).resolve().parents[1] / ".tools" / "windows-ca.pem"
certs = [Path(certifi.where()).read_text(encoding="ascii")]
for store in ("ROOT", "CA"):
    for cert, encoding, trust in ssl.enum_certificates(store):
        if encoding == "x509_asn" and (trust is True or "1.3.6.1.5.5.7.3.1" in trust):
            certs.append(ssl.DER_cert_to_PEM_cert(cert))
target.write_text("\n".join(certs), encoding="ascii")
print(f"CA públicas guardadas en {target}")
