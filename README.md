# ECDH Key Exchange Demo (Flask)

## Overview

This project is a lightweight **Flask-based demonstration of Elliptic Curve Diffie–Hellman (ECDH)** key exchange. It visually walks through the steps of two parties (Alice and Bob) establishing a shared secret over an insecure channel using modern elliptic curve cryptography.

The application is intended for **educational and demonstration purposes**, showing how ECDH works across different curve types using the Python `cryptography` library, not for production cryptographic use.

The implementation supports:
- NIST curves (e.g., `secp256r1`)
- Modern X25519 key exchange
- Deterministic verification via shared-secret hashing

---

## Features

- Interactive ECDH key exchange flow rendered in a web browser
- Supports both `secp*` curves and `X25519`
- Uses Python `cryptography` primitives correctly for key exchange
- Displays step-by-step events for both parties
- Shared secret verification via short hash comparison
- Minimal dependencies and setup

---

## Technology Stack
Dependencies are defined in `requirements.txt`
- **Python 3.9+**
- **Flask** – lightweight web framework
- **cryptography** – industry-standard cryptographic primitives

Project Structure 
```text
.
├── ecdh.py              # Flask application and ECDH logic
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```
---

## How It Works

At a high level, the application performs the following steps:

1. Alice and Bob each generate an elliptic curve key pair
2. Public keys are exchanged over a simulated insecure channel
3. Each party independently computes the shared secret
4. The shared secrets are hashed and compared

Matching hashes confirm successful key agreement

The core ECDH logic selects the correct exchange mechanism based on curve type:
- ec.ECDH() for NIST curves
- Direct exchange for X25519

--- 

## Installation

1. Clone the repository
```text
git clone https://github.com/your-username/ecdh-demo.git
cd ecdh-demo
```
2. Create and activate a virtual environment (recommended)
```text
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate      # Windows
```
3. Install dependencies: `pip install -r requirements.txt`

--- 

## Running the Application

Start the Flask development server: 
```text 
python ecdh.py
```
By default, the application runs at: 
```text 
http://127.0.0.1:5000
```
The server runs in debug mode, which is appropriate for local development and demonstrations only.

--- 

## Security Notes

- This project is not hardened for production use
- Debug mode is enabled
- Secrets are displayed as hashes for demonstration only
- No authentication, authorization, or transport security is implemented
- This repository is intended for:
    - Cryptography learning
    - Security architecture discussions
    - Interview or portfolio demonstrations
    - Internal technical walkthroughs
