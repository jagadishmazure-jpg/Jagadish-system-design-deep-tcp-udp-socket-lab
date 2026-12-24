"""TCP handshake state machine, ACK/retransmission, UDP simulation.

Offline simulation with fictional NorthHarvest payloads. No sockets.
"""
import random


class TcpConnection:
    """Simplified TCP endpoint state machine (client or server side)."""

    TRANSITIONS = {
        ("CLOSED", "active_open"): "SYN_SENT",
        ("CLOSED", "passive_open"): "LISTEN",
        ("LISTEN", "recv_syn"): "SYN_RECEIVED",
        ("SYN_SENT", "recv_syn_ack"): "ESTABLISHED",
        ("SYN_RECEIVED", "recv_ack"): "ESTABLISHED",
        ("ESTABLISHED", "close"): "FIN_WAIT",
        ("FIN_WAIT", "recv_fin_ack"): "CLOSED",
        ("ESTABLISHED", "recv_fin"): "CLOSE_WAIT",
        ("CLOSE_WAIT", "close"): "LAST_ACK",
        ("LAST_ACK", "recv_ack"): "CLOSED",
    }

    def __init__(self, role):
        if role not in ("client", "server"):
            raise ValueError("role must be client or server")
        self.role = role
        self.state = "CLOSED"
        self.history = ["CLOSED"]

    def event(self, name):
        key = (self.state, name)
        if key not in self.TRANSITIONS:
            raise ValueError(f"invalid transition {self.state} --{name}-->")
        self.state = self.TRANSITIONS[key]
        self.history.append(self.state)
        return self.state

    @property
    def established(self):
        return self.state == "ESTABLISHED"


def three_way_handshake():
    """Drive a client and server through SYN, SYN-ACK, ACK."""
    client, server = TcpConnection("client"), TcpConnection("server")
    server.event("passive_open")          # LISTEN
    client.event("active_open")           # SYN_SENT  (SYN)
    server.event("recv_syn")              # SYN_RECEIVED (SYN-ACK sent)
    client.event("recv_syn_ack")          # ESTABLISHED (ACK sent)
    server.event("recv_ack")              # ESTABLISHED
    return client, server


class TcpSender:
    """Segments with sequence numbers; retransmit whatever is not ACKed."""

    def __init__(self, payloads):
        self.segments = {i: p for i, p in enumerate(payloads)}
        self.acked = set()
        self.transmissions = 0

    def send_all(self, lost=frozenset()):
        """Send every unacked segment; `lost` seq numbers vanish in transit."""
        delivered = []
        for seq in sorted(self.segments):
            if seq in self.acked:
                continue
            self.transmissions += 1
            if seq not in lost:
                delivered.append(seq)
        return delivered

    def receive_ack(self, cumulative_ack):
        """Cumulative ACK: everything up to and including it arrived."""
        for seq in self.segments:
            if seq <= cumulative_ack:
                self.acked.add(seq)

    def unacked(self):
        return sorted(set(self.segments) - self.acked)

    @property
    def complete(self):
        return not self.unacked()


def reassemble(received):
    """Receiver side: deliver payloads in order, buffer out-of-order ones.

    `received` is a list of (seq, payload) in arrival order. Returns
    (delivered_payloads, buffered_seqs).
    """
    delivered, buffer, expected = [], {}, 0
    for seq, payload in received:
        buffer[seq] = payload
        while expected in buffer:
            delivered.append(buffer.pop(expected))
            expected += 1
    return delivered, sorted(buffer)


def simulate_udp(datagrams, loss_rate=0.0, reorder=False, seed=7):
    """UDP simulation: datagrams may vanish or arrive out of order.

    No ACK, no retransmission: what arrives is what you get.
    """
    if not 0 <= loss_rate <= 1:
        raise ValueError("loss_rate must be in [0, 1]")
    rng = random.Random(seed)
    arrived = [d for d in datagrams if rng.random() >= loss_rate]
    if reorder:
        rng.shuffle(arrived)
    return {"sent": list(datagrams), "arrived": arrived,
            "lost_count": len(datagrams) - len(arrived)}


def northharvest_messages():
    return ["order NH-1001 created", "order NH-1001 paid",
            "order NH-1001 packed", "order NH-1001 shipped"]
