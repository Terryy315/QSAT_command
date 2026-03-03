from spacepackets.ccsds import SpacePacketHeader, PacketType, SequenceFlags
import struct
import socket

class CCSDSPacketCreator:
    def __init__(self, apid=0x2A):
        self.apid = apid
        self.sequence_count = 0

    def create_packet(self, data):
        header = SpacePacketHeader(
            apid=self.apid,
            seq_count=self.sequence_count,
            data_len=len(data) - 1,
            packet_type=PacketType.TM,
            seq_flags=SequenceFlags.UNSEGMENTED
        )

        self.sequence_count = (self.sequence_count + 1) % 16384 #14 bit vcounter

        packet = header.pack() + data

        return packet
    
    def create_telemetry_packet(self, sensor_data):
        payload = struct.pack(
            '>HHH',
            int(sensor_data.get('temperature', 0) * 100),
            int(sensor_data.get('voltage', 0) * 1000),
            int(sensor_data.get('current', 0) * 1000)
        )

        return self.create_packet(payload)
    