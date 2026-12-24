# Jagadish-system-design-deep-tcp-udp-socket-lab

By Aventure Cloud

## TCP and UDP: Handshake, ACKs, and Packet Loss (Simulation)

An offline simulation of the TCP three-way handshake as a state machine, segment ACK and retransmission after loss, in-order reassembly, and UDP datagram delivery with loss and reordering. Fictional NorthHarvest order messages are the payload.

All data is fictional (NorthHarvest) and offline. Standard library only;
no keys, no live services.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

The demo prints the real behaviour of the code. The evaluation gate checks
that behaviour and prints PASS only when every check holds.

## Layout

- `tcp_udp_socket/core.py` — the implementation
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate

## Honest limits

Simulation only: no real sockets are opened and no network is touched. Sequence numbers, timers, and loss are modelled with plain numbers and a seeded random generator so every run is reproducible.
