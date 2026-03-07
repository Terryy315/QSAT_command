import socket
from time import sleep

TM_SEND_ADDRESS = '100.90.149.12'
TM_SEND_PORT = 10015

TC_RECEIVE_ADDRESS = '100.93.86.74' #where the commands are coming from, so the PC
TC_RECEIVE_PORT = 10025
RATE = 0.1
def send_tm(self, ccsds_packet):
    tm_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    tm_socket.sendto(ccsds_packet, (TM_SEND_ADDRESS, TM_SEND_PORT))
    self.tm_counter += 1

def receive_tc(self):
    tc_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    tc_socket.bind((TC_RECEIVE_ADDRESS, TC_RECEIVE_PORT))
    while True:
        data, _ = tc_socket.recvfrom(4096)
        self.last_tc = data
        self.tc_counter += 1
        sleep(RATE)