from flask import Flask, render_template_string, request
import random
from sympy import isprime, nextprime

app = Flask(__name__)

def generate_safe_prime(bits=256):
    while True:
        q = nextprime(random.getrandbits(bits - 1))
        p = 2 * q + 1
        if isprime(p):
            return p, 2

TEMPLATE = """
<!doctype html>
<html>
<head>
  <title>Diffie-Hellman Demo</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 2em; }
    .lifeline-wrapper { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; position: relative; }
    .lifeline-labels { display: contents; }
    .lifeline-labels div { text-align: center; font-weight: bold; margin-bottom: 0.5em; }
    .lifeline-track { display: contents; }
    .lifeline-col { border-left: 2px dashed #ccc; padding: 0 10px; min-height: 100px; position: relative; }
    .event-box { background: #eef; padding: 0.5em; border-radius: 5px; border: 1px solid #ccc; margin: 1em 0; }
    .arrow-box { background: #f9f9f9; padding: 0.5em; border-radius: 5px; border: 1px solid #ccc; margin: 1em 0; text-align: center; font-weight: bold; }
    .sync-row { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; margin: 2em 0; }
    .sync-row .event-box, .sync-row .arrow-box { margin: 0; }
  </style>
</head>
<body>
<h2>Diffie-Hellman Key Exchange</h2>
<form method="POST">
  <label><input type="checkbox" name="use_safe_prime" {% if use_safe_prime %}checked{% endif %}> Use generated safe prime</label><br><br>
  Prime p: <input name="p" value="{{ p }}" type="number" {% if use_safe_prime %}readonly{% endif %} required><br><br>
  Generator g: <input name="g" value="{{ g }}" type="number" {% if use_safe_prime %}readonly{% endif %} required><br><br>
  <input type="submit" value="Run Demo">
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
  <div id="sync-section"></div>
  <script>
    const steps = {{ steps | tojson }};
    const aliceCol = document.getElementById('alice-col');
    const netCol = document.getElementById('net-col');
    const bobCol = document.getElementById('bob-col');
    const syncSection = document.getElementById('sync-section');

    for (let i = 0; i < steps.length; i++) {
      const step = steps[i];

      if (
        step.type === 'event' &&
        step.text.startsWith('Alice computes public key') &&
        steps[i + 1] && steps[i + 1].type === 'arrow' && steps[i + 1].text.startsWith('Alice sends A')
      ) {
        const row = document.createElement('div');
        row.className = 'sync-row';

        const aliceBox = document.createElement('div');
        const netBox = document.createElement('div');
        const empty3 = document.createElement('div');

        aliceBox.className = 'event-box';
        netBox.className = 'arrow-box';

        aliceBox.textContent = step.text;
        netBox.textContent = steps[i + 1].text;

        row.appendChild(aliceBox);
        row.appendChild(netBox);
        row.appendChild(empty3);

        syncSection.appendChild(row);
        i++;
        continue;
      }

      if (
        step.type === 'event' &&
        step.text.startsWith('Bob computes public key') &&
        steps[i + 1] && steps[i + 1].type === 'arrow' && steps[i + 1].text.startsWith('Bob sends B')
      ) {
        const row = document.createElement('div');
        row.className = 'sync-row';

        const empty1 = document.createElement('div');
        const netBox = document.createElement('div');
        const bobBox = document.createElement('div');

        netBox.className = 'arrow-box';
        bobBox.className = 'event-box';

        bobBox.textContent = step.text;
        netBox.textContent = steps[i + 1].text;

        row.appendChild(empty1);
        row.appendChild(netBox);
        row.appendChild(bobBox);

        syncSection.appendChild(row);
        i++;
        continue;
      }

      const box = document.createElement('div');
      if (step.type === 'arrow') {
        box.className = 'arrow-box';
        box.textContent = step.text;
        netCol.appendChild(box);
      } else if (step.type === 'sync') {
        const syncRow = document.createElement('div');
        syncRow.className = 'sync-row';

        const aliceBox = document.createElement('div');
        const netBox = document.createElement('div');
        const bobBox = document.createElement('div');

        aliceBox.className = netBox.className = bobBox.className = 'event-box';
        aliceBox.textContent = step.alice;
        netBox.textContent = step.network;
        bobBox.textContent = step.bob;

        syncRow.appendChild(aliceBox);
        syncRow.appendChild(netBox);
        syncRow.appendChild(bobBox);
        syncSection.appendChild(syncRow);
      } else if (step.type === 'event') {
        box.className = 'event-box';
        box.textContent = step.text;
        if (step.actor === 'alice') aliceCol.appendChild(box);
        else if (step.actor === 'bob') bobCol.appendChild(box);
        else netCol.appendChild(box);
      }
    }
  </script>
{% endif %}

</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    p = 23
    g = 5
    steps = []
    use_safe_prime = False

    if request.method == 'POST':
        try:
            use_safe_prime = 'use_safe_prime' in request.form

            if use_safe_prime:
                p, g = generate_safe_prime(bits=256)
            else:
                p = int(request.form['p'])
                g = int(request.form['g'])

            steps.append({"type": "event", "text": f"Public Parameters: Prime (p) = {p}, Generator (g) = {g}"})

            a = random.randint(2, p - 2)
            A = pow(g, a, p)
            steps.append({"type": "event", "text": f"Alice chooses private key a = {a}", "actor": "alice"})
            steps.append({"type": "event", "text": f"Alice computes public key A = g^a mod p = {A}", "actor": "alice"})
            steps.append({"type": "arrow", "text": f"Alice sends A = {A} to Bob"})

            b = random.randint(2, p - 2)
            B = pow(g, b, p)
            steps.append({"type": "event", "text": f"Bob chooses private key b = {b}", "actor": "bob"})
            steps.append({"type": "event", "text": f"Bob computes public key B = g^b mod p = {B}", "actor": "bob"})
            steps.append({"type": "arrow", "text": f"Bob sends B = {B} to Alice"})

            secret_alice = pow(B, a, p)
            secret_bob = pow(A, b, p)

            if secret_alice == secret_bob:
                steps.append({
                    "type": "sync",
                    "alice": f"Alice computes shared secret s = B^a mod p = {secret_alice}",
                    "bob": f"Bob computes shared secret s = A^b mod p = {secret_bob}",
                    "network": f"✅ Shared secret established: {secret_alice}"
                })
            else:
                steps.append({
                    "type": "sync",
                    "alice": f"Alice computes shared secret s = B^a mod p = {secret_alice}",
                    "bob": f"Bob computes shared secret s = A^b mod p = {secret_bob}",
                    "network": f"❌ Shared secret mismatch!"
                })

        except Exception as e:
            steps.append({"type": "event", "text": f"Error: {str(e)}"})

    return render_template_string(TEMPLATE, p=p, g=g, steps=steps, use_safe_prime=use_safe_prime)

if __name__ == '__main__':
    app.run(debug=True)

