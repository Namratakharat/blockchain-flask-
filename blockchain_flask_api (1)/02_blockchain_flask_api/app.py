from __future__ import annotations
from flask import Flask, jsonify, request
from blockchain import Blockchain, Block
import argparse, requests

app = Flask(__name__)
bc = Blockchain(difficulty=4)

@app.get("/chain")
def get_chain():
    return jsonify({
        "length": len(bc.chain),
        "chain": [b.__dict__ for b in bc.chain]
    }), 200

@app.post("/transactions/new")
def new_transaction():
    data = request.get_json(force=True)
    required = ["sender", "recipient", "amount"]
    if not all(k in data for k in required):
        return jsonify({"error": "Missing fields"}), 400
    idx = bc.add_transaction(data["sender"], data["recipient"], float(data["amount"]), data.get("metadata"))
    return jsonify({"message": f"Transaction will be added to Block {idx}"}), 201

@app.get("/mine")
def mine():
    block = bc.mine(reward_address=request.args.get("miner", "miner-001"))
    if not block:
        return jsonify({"message": "No transactions to mine"}), 200
    return jsonify({"message": "Block mined", "block": block.__dict__}), 200

@app.post("/nodes/register")
def register_nodes():
    values = request.get_json(force=True)
    nodes = values.get("nodes")
    if nodes is None or not isinstance(nodes, list):
        return jsonify({"error": "Please supply a list of node URLs"}), 400
    for node in nodes:
        bc.register_node(node)
    return jsonify({"message": "New nodes have been added", "total_nodes": list(bc.nodes)}), 201

@app.get("/nodes/resolve")
def consensus():
    replaced = False
    max_length = len(bc.chain)
    new_chain = None

    for node in bc.nodes:
        try:
            r = requests.get(f"{node}/chain", timeout=3)
            data = r.json()
            length = data["length"]
            chain = []
            for b in data["chain"]:
                chain.append(Block(index=b["index"], timestamp=b["timestamp"], transactions=b["transactions"], previous_hash=b["previous_hash"], nonce=b["nonce"]))
            if length > max_length and bc.is_chain_valid(chain):
                max_length = length
                new_chain = chain
        except Exception:
            continue

    if new_chain:
        bc.chain = new_chain
        replaced = True

    return jsonify({"replaced": replaced, "length": len(bc.chain)}), 200

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    app.run(host="0.0.0.0", port=args.port)
