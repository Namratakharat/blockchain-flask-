# Blockchain with Flask API

A simple blockchain exposed via RESTful endpoints using Flask.

## Features
- Add transactions via POST
- Mine a block
- Get full chain
- Register and resolve peers (basic consensus with longest valid chain)

## Endpoints
- `GET /chain` : returns the full blockchain
- `POST /transactions/new` : add a new transaction (JSON body: sender, recipient, amount, metadata?)
- `GET /mine` : mines a block (includes reward)
- `POST /nodes/register` : register peer nodes (body: { "nodes": ["http://host:port", ...] })
- `GET /nodes/resolve` : replace chain with the longest valid one among peers

## Quick Start
```bash
pip install -r requirements.txt
python app.py --port 5000
```
Then try in another terminal:
```bash
curl http://localhost:5000/chain
```
