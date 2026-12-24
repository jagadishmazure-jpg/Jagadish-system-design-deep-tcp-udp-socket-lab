import pytest
from tcp_udp_socket.core import (TcpConnection, three_way_handshake,
    TcpSender, reassemble, simulate_udp, northharvest_messages)

def test_handshake_establishes_both_sides():
    client, server = three_way_handshake()
    assert client.established and server.established

def test_client_state_history():
    client, _ = three_way_handshake()
    assert client.history == ["CLOSED", "SYN_SENT", "ESTABLISHED"]

def test_server_state_history():
    _, server = three_way_handshake()
    assert server.history == ["CLOSED", "LISTEN", "SYN_RECEIVED", "ESTABLISHED"]

def test_invalid_transition_rejected():
    c = TcpConnection("client")
    with pytest.raises(ValueError):
        c.event("recv_ack")

def test_bad_role_rejected():
    with pytest.raises(ValueError):
        TcpConnection("router")

def test_graceful_close_client_side():
    client, _ = three_way_handshake()
    client.event("close")
    assert client.state == "FIN_WAIT"
    client.event("recv_fin_ack")
    assert client.state == "CLOSED"

def test_passive_close_server_side():
    _, server = three_way_handshake()
    server.event("recv_fin")
    assert server.state == "CLOSE_WAIT"
    server.event("close")
    server.event("recv_ack")
    assert server.state == "CLOSED"

def test_sender_delivers_all_when_no_loss():
    s = TcpSender(northharvest_messages())
    assert s.send_all() == [0, 1, 2, 3]

def test_sender_lost_segment_not_delivered():
    s = TcpSender(northharvest_messages())
    assert s.send_all(lost={2}) == [0, 1, 3]

def test_cumulative_ack_marks_prefix():
    s = TcpSender(northharvest_messages())
    s.receive_ack(1)
    assert s.unacked() == [2, 3]

def test_retransmission_only_sends_unacked():
    s = TcpSender(northharvest_messages())
    s.send_all(lost={2})
    s.receive_ack(1)
    assert s.send_all() == [2, 3]
    s.receive_ack(3)
    assert s.complete

def test_transmission_count_includes_retransmits():
    s = TcpSender(northharvest_messages())
    s.send_all(lost={2})
    s.receive_ack(1)
    s.send_all()
    assert s.transmissions == 6

def test_reassemble_in_order():
    delivered, buffered = reassemble([(0, "a"), (1, "b"), (2, "c")])
    assert delivered == ["a", "b", "c"] and buffered == []

def test_reassemble_buffers_out_of_order():
    delivered, buffered = reassemble([(0, "a"), (2, "c")])
    assert delivered == ["a"] and buffered == [2]

def test_reassemble_gap_filled_later():
    delivered, buffered = reassemble([(1, "b"), (0, "a"), (2, "c")])
    assert delivered == ["a", "b", "c"] and buffered == []

def test_udp_no_loss_delivers_all():
    r = simulate_udp(northharvest_messages(), loss_rate=0.0)
    assert r["arrived"] == northharvest_messages() and r["lost_count"] == 0

def test_udp_total_loss():
    r = simulate_udp(northharvest_messages(), loss_rate=1.0)
    assert r["arrived"] == [] and r["lost_count"] == 4

def test_udp_seeded_loss_is_reproducible():
    a = simulate_udp(list(range(20)), loss_rate=0.3, seed=42)
    b = simulate_udp(list(range(20)), loss_rate=0.3, seed=42)
    assert a == b

def test_udp_reorder_keeps_same_datagrams():
    r = simulate_udp(list(range(20)), loss_rate=0.0, reorder=True, seed=3)
    assert sorted(r["arrived"]) == list(range(20))

def test_udp_bad_loss_rate_rejected():
    with pytest.raises(ValueError):
        simulate_udp([1], loss_rate=1.5)
