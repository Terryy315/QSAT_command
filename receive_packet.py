import socket
import yamcs
import RSEncoder
from time import sleep
TM_GNURADIO = "127.0.0.1"
TM_GNURADIO_PORT = 52002
RATE = 0.1
class receive_CCSDS():

    def receive_packet(self):
        tm_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        tm_socket.bind((TM_GNURADIO, TM_GNURADIO_PORT))
        while True:
            data, _ = tm_socket.recvfrom(4096)
            if data is not None:
                print(data)
                self.last_tm = data
                yamcs.send_tm(self, self.last_tm)

            