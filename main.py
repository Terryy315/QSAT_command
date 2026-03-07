#sofware for QSAT ground station, gateway bewteen QUBESAT and MISSION-CONTROL
#Get messages from 
#or forward radio message to 
# yamcs
#2026

import binascii
import io
import socket
import sys
import argparse

from struct import unpack_from
from threading import Thread
from time import sleep


from create_packet import CCSDSPacketCreator
from receive_packet import receive_CCSDS
import RSEncoder
import yamcs

import tx , rx
from xmlrpc.client import ServerProxy


TM_SEND_ADDRESS = 'comms-control'
TM_SEND_PORT = 10015
TC_RECEIVE_ADDRESS = 'comms-control'
TC_RECEIVE_PORT = 10025

GNURADIO_ADDDRESS = '127.0.0.1'
GNURADIO_PORT = 52001

RATE = 0.5


def forward_tm(self):
    raw_packet = receive_CCSDS.receive_packet(self)
    decoded_packet = RSEncoder.decode_with_rs(raw_packet)
    yamcs.send_tm(self, decoded_packet)

def receive_tc(self):
    yamcs.receive_tc(self)
    
def start_gnuradio(self):
    tx.main()

#automatic time-out
def stop_gnuradio(self, packet):
    sleep(0.8)
    s = ServerProxy('http://127.0.0.1:8080')
    self.tc_socket.sendto(packet, (GNURADIO_ADDDRESS, GNURADIO_PORT))
    sleep(1)
    s.stop() #stop the radio
    print("Stopped command sent to GNURADIO")

def radio_out(self, packet):
    print("\nBegin Radio Procedure...")
    #encoded_packet = RSEncoder.encode_with_rs(packet)
    encoded_packet = packet
    print("Message Encoded : " + str(encoded_packet))

    #prepare timeout before beginning gnu radio, gnuradio must be run in main thread
    self.stop_radio = Thread(target=stop_gnuradio, args=(self, packet,))
    self.stop_radio.daemon = True
    self.stop_radio.start()
    #begin GNURADIO
    try:
        tx.main()
        # tm_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # tm_socket.sendto(encoded_packet, (GNURADIO_ADDDRESS, GNURADIO_PORT))
        print("\nPacket sent to Radio")
    except:
        print("Transmission with GNURadio Failed!\n")


    
def radio_in(self):
    print("Start listening on Radio for QUBESAT")
    try:
        rx.main()
    except:
        print("CANNOT START rx.py!")

class QUBESAT():

    def __init__(self, rate):
        self.tm_counter = 0
        self.tc_counter = 0
        self.last_tm_counter = 0
        self.last_tc_counter = 0
        self.tm_thread = None
        self.tm_data = None
        self.tc_thread = None
        self.last_tc = None
        self.rate = rate
        self.tc_socket = None

    def start(self):
        # self.tm_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        self.tm_thread = Thread(target=forward_tm, args=(self,))
        self.tm_thread.daemon = True
        self.tm_thread.start()
        self.tc_thread = Thread(target=receive_tc, args=(self,))
        self.tc_thread.daemon = True
        self.tc_thread.start()
        #start network socket
        self.tc_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.tc_socket.bind((GNURADIO_ADDDRESS, GNURADIO_PORT))

    def check_status(self):
        cmdhex = None
        if self.last_tc:
            cmdhex = binascii.hexlify(self.last_tc).decode('ascii')

        if self.tc_counter > self.last_tc_counter:
            radio_out(self, self.last_tc)
            self.last_tc_counter = self.tc_counter

        return 'TM: {} packets. TC: {} commands. Last command: {}'.format(
                         self.tm_counter, self.tc_counter, cmdhex)
    
if __name__ =='__main__':
    qubesat = QUBESAT(RATE)
    qubesat.start()
    sys.stdout.write('START rx.py NOW\n');
    sys.stdout.write('Using playback rate of ' + str(RATE) + 'Hz, ');
    sys.stdout.write('TM host=' + str(TM_SEND_ADDRESS) + ', TM port=' + str(TM_SEND_PORT) + ', ');
    sys.stdout.write('TC host=' + str(TC_RECEIVE_ADDRESS) + ', TC port=' + str(TC_RECEIVE_PORT) + '\r\n');

    try:
        prev_status = None
        while True:
            status = qubesat.check_status()
            if status != prev_status:
                sys.stdout.write('\r')
                sys.stdout.write(status)
                sys.stdout.flush()
                prev_status = status
                sleep(RATE)
    except KeyboardInterrupt:
        sys.stdout.write('\n')
        sys.stdout.flush()