import yaml
import struct




# The parameters start in the "business field" 
# just after the first two bytes.
OFFSET_PARAMS = 28


class ParameterParser:
    def __init__(self, lookups):
        self.result = {}
        self._lookups = lookups 
        return

    def parse (self, rawData, start, length, data_offset=OFFSET_PARAMS):
        for i in self._lookups['parameters']:
            for j in i['items']:
                self.try_parse_field(rawData, j, start, length, data_offset)
        return

    def get_result(self):
        return self.result


    def try_parse_field (self, rawData, definition, start, length, data_offset):
        rule = definition['rule']
        if rule == 1:
            self.try_parse_unsigned(rawData,definition, start, length, data_offset)
        elif rule == 2:
            self.try_parse_signed(rawData,definition, start, length, data_offset)
        elif rule == 3:
            self.try_parse_unsigned(rawData,definition, start, length, data_offset)
        elif rule == 4:
            self.try_parse_signed(rawData,definition, start, length, data_offset)
        elif rule == 5:
            self.try_parse_ascii(rawData,definition, start, length, data_offset)
        elif rule == 6:
            self.try_parse_bits(rawData,definition, start, length, data_offset)
        return

    def try_parse_signed (self, rawData, definition, start, length, data_offset):
        title = definition['name']
        scale = definition['scale']
        value = 0
        found = True
        shift = 0
        maxint = 0
        for r in definition['registers']:
            index = r - start   # get the decimal value of the register'
            if (index >= 0) and (index < length):
                maxint <<= 16
                maxint |= 0xFFFF
                offset = data_offset + (index * 2)
                temp = struct.unpack('>H', rawData[offset:offset + 2])[0]
                value += (temp & 0xFFFF) << shift
                shift += 16
            else:
                found = False
        if found:
            if value > maxint // 2:
                value -= maxint + 1
            self.store_numeric(definition, value, scale)
        return
    
    def try_parse_unsigned (self, rawData, definition, start, length, data_offset):
        title = definition['name']
        scale = definition['scale']
        value = 0
        found = True
        shift = 0
        for r in definition['registers']:
            index = r - start   # get the decimal value of the register'
            if (index >= 0) and (index < length):
                offset = data_offset + (index * 2)
                temp = struct.unpack('>H', rawData[offset:offset + 2])[0]
                value += (temp & 0xFFFF) << shift
                shift += 16
            else:
                found = False
        if found:
            self.store_numeric(definition, value, scale)
        return

    def store_numeric(self, definition, value, scale):
        if 'mask' in definition:
            value = (value & definition['mask']) >> definition.get('shift', 0)
        if definition.get('lookup_sign'):
            value = (value > 0) - (value < 0)
        if 'lookup' in definition:
            value = self.lookup_value(value, definition['lookup'])
        else:
            value = (value - definition.get('offset', 0)) * scale
            if self.is_integer_num(value):
                value = int(value)
        self.result[definition['name']] = value

    def lookup_value (self, value, options):
        for o in options:
            if (o['key'] == value):
                return o['value']
        return f"Unknown ({value})"


    def try_parse_ascii (self, rawData, definition, start, length, data_offset):
        title = definition['name']         
        found = True
        value = ''
        for r in definition['registers']:
            index = r - start   # get the decimal value of the register'
            if (index >= 0) and (index < length):
                offset = data_offset + (index * 2)
                temp = struct.unpack('>H', rawData[offset:offset + 2])[0]
                value = value + chr(temp >> 8) + chr(temp & 0xFF)
            else:
                found = False

        if found:
            self.result[title] = value
        return  
    
    def try_parse_bits (self, rawData, definition, start, length, data_offset):
        title = definition['name']         
        found = True
        value = []
        for r in definition['registers']:
            index = r - start   # get the decimal value of the register'
            if (index >= 0) and (index < length):
                offset = data_offset + (index * 2)
                temp = struct.unpack('>H', rawData[offset:offset + 2])[0]
                value.append(hex(temp))
            else:
                found = False

        if found:
            self.result[title] = value
        return 
    
    def get_sensors (self):
        result = []
        for i in self._lookups['parameters']:
            for j in i['items']:
                result.append(j)
        return result
    
    def is_integer_num(self, n):
        if isinstance(n, int):
            return True
        if isinstance(n, float):
            return n.is_integer()
        return False