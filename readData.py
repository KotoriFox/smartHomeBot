from solarman import Inverter

class collector:
  def printData(self, res):
     for i in res:
         print(i," = ",res[i])
  def __init__(self, serial, ip, port=502):
     self.inv = Inverter(serial,ip,port,1)
     self.data = {}
  def readData(self):
     self.inv.get_statistics()
     s = self.inv.get_current_val()
     self.data = s if s else {}
  def getData(self):
     s = self.data
     s["ts"] = self.inv.status_lastUpdate
     return s
fields = '''
PV1 Current  =  0.4
PV2 Current  =  0.4
Daily Energy Sold  =  0
Total Energy Sold  =  0
Total Grid Production  =  1.5
Total Load Consumption  =  1.6
Running Status  =  Normal
Inverter ID  =  2210076417
Communication Board Version No.  =  50010
Control Board Version No.  =  13172
Alert  =  ['0x0', '0x0', '0x0', '0x0', '0x0', '0x0']
PV1 Power  =  169
PV2 Power  =  163
Micro-inverter Power  =  0
Battery Status  =  Charge
Battery Power  =  -108
Battery SOC  =  99
Battery Temperature  =  25
Grid Voltage L1  =  225.5
Grid Voltage L2  =  0
Internal CT L2 Power  =  0
External CT L2 Power  =  0
Load L1 Power  =  206
Load L2 Power  =  0
Load Voltage  =  224.20000000000002
SmartLoad Enable Status  =  LOOKUP
Total Power  =  193
Current L1  =  1.2
Current L2  =  0
Inverter L1 Power  =  193
Inverter L2 Power  =  0
Grid-connected Status  =  On-Grid
Gen-connected Status  =  none
Gen Power  =  0
Time of use  =  LOOKUP
Work Mode  =  Zero-Export to Home&Solar Sell
'''

if __name__ == "__main__":
  x = collector("D26422493560", "192.168.131.227")
  x.readData()
  res = x.getData()
  for i in res:
    print(i," = ",res[i])


