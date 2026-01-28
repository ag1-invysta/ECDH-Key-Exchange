from flask import Flask, render_template_string, request
from cryptography.hazmat.primitives.asymmetric import ec, x25519
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
import base64, hashlib

app = Flask(__name__)

def perform_ecdh(private_key, peer_public_key, curve_name):
    if curve_name.startswith("secp"):
        return private_key.exchange(ec.ECDH(), peer_public_key)
    else:
        return private_key.exchange(peer_public_key)

def short_hash(data):
    return hashlib.sha256(data).hexdigest()[:16]

TEMPLATE = """
<!doctype html>
<html>
<head>
  <title>ECDH Demo</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 2em; }
    .lifeline-wrapper { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; position: relative; }
    .lifeline-labels { display: contents; }
    .lifeline-labels div { text-align: center; font-weight: bold; margin-bottom: 0.5em; }
    .lifeline-track { display: contents; }
    .lifeline-col { border-left: 2px dashed #ccc; padding: 0 10px; min-height: 100px; position: relative; }
    .event-box { background: #eef; padding: 0.5em; border-radius: 5px; border: 1px solid #ccc; margin: 2em 0; position: relative; }
    .arrow-box { background: #f9f9f9; padding: 0.5em; border-radius: 5px; border: 1px solid #ccc; margin: 2em 0; text-align: center; font-weight: bold; position: relative; }
  </style>
</head>
<body>
<h2>Elliptic Curve Diffie-Hellman (ECDH) Key Exchange</h2>
<form method="POST">
  <label>Select curve:</label>
  <select name="curve">
    <option value="secp256r1">SECP256R1 (NIST P-256)</option>
    <option value="secp384r1">SECP384R1 (NIST P-384)</option>
    <option value="x25519">X25519</option>
  </select><br><br>
  <input type="submit" value="Run ECDH Demo">
</form>

{% if steps %}
  <hr>
  <h3>Sequence Diagram</h3>
  <div class="lifeline-wrapper">
    <div class="lifeline-labels">
      <div>Alice</div>
      <div>Network</div>
      <div>Bob</div>
    </div>
    <div id="lifeline-entries" class="lifeline-track">
      <div class="lifeline-col" id="alice-col"></div>
      <div class="lifeline-col" id="net-col"></div>
      <div class="lifeline-col" id="bob-col"></div>
    </div>
  </div>
  <script>
    const steps = {{ steps | tojson }};
    const aliceCol = document.getElementById('alice-col');
    const netCol = document.getElementById('net-col');
    const bobCol = document.getElementById('bob-col');

    let cascadeOffset = 0;

    for (let i = 0; i < steps.length; i++) {
      const step = steps[i];
      const box = document.createElement('div');
      let localOffset = cascadeOffset;

      if (step.actor === 'bob' && i > 0 && steps[i - 1].text.includes("receives and stores Alice")) {
        localOffset -= 2.4;
      }

      const finalStepHashes = [
        "Alice computes shared secret",
        "Bob computes shared secret",
        "✅ Shared secret"
      ];
      if (finalStepHashes.some(h => step.text.startsWith(h))) {
        localOffset = cascadeOffset + 1;
        cascadeOffset--;  // prevent step drift to maintain alignment
      }

      box.style.marginTop = (localOffset * 2.5) + 'em';
      cascadeOffset++;

      box.textContent = step.text;
      if (step.type === 'event') {
        box.className = 'event-box';
        if (step.actor === 'alice') aliceCol.appendChild(box);
        else if (step.actor === 'bob') bobCol.appendChild(box);
        else netCol.appendChild(box);
      } else if (step.type === 'arrow') {
        box.className = 'arrow-box';
        netCol.appendChild(box);
      }
    }
  </script>
{% endif %}

</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    steps = []

    if request.method == 'POST':
        curve = request.form.get("curve", "secp256r1")

        if curve == "secp256r1":
            alice_key = ec.generate_private_key(ec.SECP256R1())
            bob_key = ec.generate_private_key(ec.SECP256R1())
        elif curve == "secp384r1":
            alice_key = ec.generate_private_key(ec.SECP384R1())
            bob_key = ec.generate_private_key(ec.SECP384R1())
        elif curve == "x25519":
            alice_key = x25519.X25519PrivateKey.generate()
            bob_key = x25519.X25519PrivateKey.generate()
        else:
            return render_template_string(TEMPLATE, steps=[{"type": "event", "text": "Invalid curve"}])

        alice_pub = alice_key.public_key()
        bob_pub = bob_key.public_key()

        try:
            alice_pub_bytes = alice_pub.public_bytes(Encoding.Raw, PublicFormat.Raw)
            bob_pub_bytes = bob_pub.public_bytes(Encoding.Raw, PublicFormat.Raw)
        except Exception:
            alice_pub_bytes = alice_pub.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)
            bob_pub_bytes = bob_pub.public_bytes(Encoding.X962, PublicFormat.UncompressedPoint)

        alice_pub_hash = short_hash(alice_pub_bytes)
        bob_pub_hash = short_hash(bob_pub_bytes)

        alice_shared = perform_ecdh(alice_key, bob_pub, curve)
        bob_shared = perform_ecdh(bob_key, alice_pub, curve)

        steps.append({"type": "event", "text": f"Alice generates (public,private) key pair", "actor": "alice"})
        steps.append({"type": "event", "text": f"Bob generates (public,private) key pair", "actor": "bob"})
        steps.append({"type": "event", "text": f"Alice sends public key (hash: {alice_pub_hash})", "actor": "alice"})
        steps.append({"type": "arrow", "text": "Alice sends her public key to Bob over the network"})
        steps.append({"type": "event", "text": f"Bob receives and stores Alice's public key", "actor": "bob"})
        steps.append({"type": "event", "text": f"Bob sends his public key to Alice (hash: {bob_pub_hash})", "actor": "bob"})
        steps.append({"type": "arrow", "text": "Bob sends his public key to Alice over the network"})
        steps.append({"type": "event", "text": "Alice receives and stores Bob's public key", "actor": "alice"})
        steps.append({"type": "event", "text": f"Alice computes shared secret (hash: {short_hash(alice_shared)})", "actor": "alice"})
        steps.append({"type": "event", "text": f"Bob computes shared secret (hash: {short_hash(bob_shared)})", "actor": "bob"})
        steps.append({"type": "event", "text": "✅ Shared secret successfully established", "actor": "net"})

    return render_template_string(TEMPLATE, steps=steps)

if __name__ == '__main__':
    app.run(debug=True)

