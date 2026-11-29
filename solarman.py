import socket
import struct
import yaml
import logging
from datetime import datetime
from parser import ParameterParser

log = logging.getLogger(__name__)

class Inverter:
    def __init__(self, serial, host, port, mb_slaveid):
        self._serial = serial
        self._host = host
        self._port = port
        self._mb_slaveid = mb_slaveid
        self._transaction_id = 0
        self._current_val = None
        self._unavailable_optional = set()
        self.status_connection = "Disconnected"
        self.status_lastUpdate = "N/A"
        lookup_file = 'deye_hybrid.yaml'
        with open(lookup_file) as f:
            self.parameter_definition = yaml.full_load(f) 

    @staticmethod
    def _recv_exact(sock, size):
        response = bytearray()
        while len(response) < size:
            chunk = sock.recv(size - len(response))
            if not chunk:
                raise ConnectionError("Modbus TCP connection closed before response was complete")
            response.extend(chunk)
        return bytes(response)

    def send_request (self, params, start, end, mb_fc):
        length = end - start + 1
        self._transaction_id = (self._transaction_id + 1) & 0xFFFF
        transaction_id = self._transaction_id
        request = struct.pack(
            ">HHHBBHH",
            transaction_id,
            0,
            6,
            self._mb_slaveid,
            mb_fc,
            start,
            length,
        )
        try:
            with socket.create_connection((self._host, self._port), timeout=10) as sock:
                sock.settimeout(10)
                log.debug(request.hex())
                sock.sendall(request)
                header = self._recv_exact(sock, 7)
                response_transaction, protocol_id, response_length = struct.unpack(">HHH", header[:6])
                unit_id = header[6]
                if response_length < 2:
                    raise ValueError("Invalid Modbus TCP response length")
                pdu = self._recv_exact(sock, response_length - 1)
                log.debug((header + pdu).hex())
                if response_transaction != transaction_id or protocol_id != 0:
                    raise ValueError("Modbus TCP transaction header mismatch")
                if unit_id != self._mb_slaveid:
                    raise ValueError("Modbus TCP unit ID mismatch")
                if len(pdu) < 2:
                    raise ValueError("Incomplete Modbus TCP response PDU")
                if pdu[0] == (mb_fc | 0x80):
                    raise ValueError("Modbus exception response: %d" % pdu[1])
                if pdu[0] != mb_fc or pdu[1] != length * 2 or len(pdu) != length * 2 + 2:
                    raise ValueError("Unexpected Modbus TCP response function or data length")
                params.parse(header + pdu, start, length, data_offset=9)
                return 1
        except (OSError, ValueError, struct.error) as exc:
            log.debug("Modbus TCP read %04x-%04x failed: %s", start, end, exc)
            return 0

    def update (self):
        self.get_statistics()
        return

    def get_statistics(self):
        result = 1
        params = ParameterParser(self.parameter_definition)
        for request in self.parameter_definition['requests']:
            start = request['start']
            end= request['end']
            mb_fc = request['mb_functioncode']
            if request.get('optional'):
                if self.send_request(params, start, end, mb_fc):
                    self._unavailable_optional.discard(start)
                elif start not in self._unavailable_optional:
                    log.warning("Optional Modbus block %04x-%04x unavailable", start, end)
                    self._unavailable_optional.add(start)
                continue
            if 0 == self.send_request(params, start, end, mb_fc):
                # retry once
                if 0 == self.send_request(params, start, end, mb_fc):
                    result = 0
                    break
                    
        if result == 1: 
            self.status_lastUpdate = datetime.now().strftime("%m/%d/%Y, %H:%M:%S")
            self.status_connection = "Connected"                               
            self._current_val = params.get_result()
        else:
            self.status_connection = "Disconnected"
            

    def get_current_val(self):
        return self._current_val

    def get_sensors(self):
        params = ParameterParser(self.parameter_definition)
        return params.get_sensors ()
