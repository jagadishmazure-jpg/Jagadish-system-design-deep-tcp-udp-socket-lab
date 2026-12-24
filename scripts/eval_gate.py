import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from tcp_udp_socket.core import three_way_handshake, TcpSender, simulate_udp, northharvest_messages
client, server = three_way_handshake()
assert client.established and server.established
s = TcpSender(northharvest_messages())
s.send_all(lost={2}); s.receive_ack(1); s.send_all(); s.receive_ack(3)
assert s.complete and s.transmissions == 6
assert simulate_udp([1, 2, 3], loss_rate=1.0)["lost_count"] == 3
print("PASS tcp/udp gate: handshake, retransmission, and UDP loss simulation verified")
