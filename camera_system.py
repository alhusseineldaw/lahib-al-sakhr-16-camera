"""Lahib Al Sakhr - professional 16-camera CCTV system (v2.0).
16-channel registry by zone, motion/human/vehicle events, alert rules,
bandwidth, storage & retention, PoE budget, NVR/disk sizing, health
monitoring, maintenance schedule, itemised quote with VAT, JSON report,
self-tests. Author: Alhussein Eldaw, Rawabi Systems, Muscat, Oman.
Run: python camera_system.py  |  python camera_system.py --test
"""
import argparse, json, math
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
VAT=0.05
LOCATIONS=[('Main Gate','entrance'),('Side Gate','entrance'),('Perimeter North','perimeter'),
('Perimeter East','perimeter'),('Perimeter West','perimeter'),('Warehouse Door','warehouse'),
('Warehouse Inside','warehouse'),('Reception','office'),('Corridor','office'),('Loading Bay','warehouse'),
('Parking','perimeter'),('Office','office'),('Store Room','warehouse'),('Back Wall','perimeter'),
('Roof Access','roof'),('Yard','perimeter')]
@dataclass
class Camera:
    channel: int; location: str; zone: str='perimeter'; resolution_mp: float=4.0
    bitrate_mbps: float=4.0; poe_watts: float=7.0; cable_m: float=40.0
    online: bool=True; motion_enabled: bool=True; price_omr: float=18.5
    def __post_init__(self):
        if not 1<=self.channel<=16: raise ValueError('channel 1-16')
        if self.bitrate_mbps<=0: raise ValueError('bitrate > 0')
    @property
    def gb_per_day(self): return round(self.bitrate_mbps*86400/8/1000,2)
@dataclass
class Event:
    channel: int; kind: str; note: str=''
    at: str=field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    acknowledged: bool=False
class CCTVSystem:
    def __init__(self,site='Lahib Al Sakhr',retention_days=30):
        self.site=site; self.retention_days=retention_days; self.cameras={}; self.events=[]
    def add(self,camera):
        if camera.channel in self.cameras: raise ValueError('channel in use')
        if len(self.cameras)>=16: raise ValueError('16-channel NVR is full')
        self.cameras[camera.channel]=camera; return camera
    def load_default_layout(self):
        for i,(loc,zone) in enumerate(LOCATIONS,1):
            self.add(Camera(i,loc,zone,cable_m=25+i*4))
        return self
    def total_bitrate_mbps(self): return round(sum(c.bitrate_mbps for c in self.cameras.values()),2)
    def storage_tb(self,days=None):
        return round(sum(c.gb_per_day for c in self.cameras.values())*(days or self.retention_days)/1000,3)
    def recommended_disk_tb(self):
        need=self.storage_tb()*1.15
        for s in (2,4,6,8,10,12,16,20,24):
            if s>=need: return s
        return math.ceil(need)
    def poe_watts(self): return round(sum(c.poe_watts for c in self.cameras.values()),1)
    def poe_ok(self,switch_watts=150): return self.poe_watts()*1.25<=switch_watts
    def record_event(self,channel,kind,note=''):
        if kind not in ('motion','human','vehicle','tamper','offline','online'): raise ValueError('bad event kind')
        cam=self.cameras[channel]
        if kind=='offline': cam.online=False
        if kind=='online': cam.online=True
        ev=Event(channel,kind,note); self.events.append(ev); return ev
    def alerts(self):
        return [e for e in self.events if e.kind in ('human','vehicle','tamper','offline') and not e.acknowledged]
    def acknowledge_all(self):
        n=len(self.alerts())
        for e in self.events: e.acknowledged=True
        return n
    def health(self):
        online=sum(c.online for c in self.cameras.values())
        return {'channels_used':len(self.cameras),'online':online,'offline':len(self.cameras)-online,
          'health_pct':round(100*online/len(self.cameras),1) if self.cameras else 100.0,
          'offline_locations':[c.location for c in self.cameras.values() if not c.online],
          'long_cable_runs':[c.location for c in self.cameras.values() if c.cable_m>100],
          'open_alerts':len(self.alerts())}
    def by_zone(self): return dict(Counter(c.zone for c in self.cameras.values()))
    def quote(self):
        cams=round(sum(c.price_omr for c in self.cameras.values()),3); nvr=65.0
        disk=self.recommended_disk_tb()*11; poe=48.0
        cable=round(sum(c.cable_m for c in self.cameras.values())*0.25,3)
        labour=round(len(self.cameras)*8,3); sub=round(cams+nvr+disk+poe+cable+labour,3)
        vat=round(sub*VAT,3)
        return {'cameras_omr':cams,'nvr_16ch_omr':nvr,'disk_omr':disk,'poe_switch_omr':poe,
          'cable_omr':cable,'labour_omr':labour,'subtotal_omr':sub,'vat_omr':vat,'total_omr':round(sub+vat,3)}
    def maintenance(self):
        return ['Monthly: check all 16 views and clean lenses','Monthly: test motion/human alerts',
          'Quarterly: check disk health and retention','Quarterly: update firmware','Yearly: inspect cables, mounts and PoE switch']
    def report(self):
        return {'site':self.site,'health':self.health(),'zones':self.by_zone(),
          'total_bitrate_mbps':self.total_bitrate_mbps(),'storage_tb':self.storage_tb(),
          'retention_days':self.retention_days,'recommended_disk_tb':self.recommended_disk_tb(),
          'poe_watts':self.poe_watts(),'poe_ok_150w':self.poe_ok(),'quote':self.quote(),
          'maintenance':self.maintenance()}
def demo():
    s=CCTVSystem().load_default_layout()
    s.record_event(1,'human','Person at main gate'); s.record_event(11,'vehicle','Car in parking')
    print(json.dumps(s.report(),indent=2)); print('Open alerts:',len(s.alerts()))
def self_test():
    s=CCTVSystem().load_default_layout()
    assert len(s.cameras)==16 and s.total_bitrate_mbps()==64.0
    assert s.storage_tb()>20 and s.recommended_disk_tb()>=s.storage_tb()
    assert s.poe_watts()==112.0 and s.poe_ok()
    s.record_event(3,'offline'); assert s.health()['online']==15 and len(s.alerts())==1
    s.record_event(3,'online'); assert s.health()['health_pct']==100.0
    assert s.acknowledge_all()>=1 and s.quote()['total_omr']>s.quote()['subtotal_omr']
    print('ALL TESTS PASSED: lahib-al-sakhr-16-camera')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--test',action='store_true'); a=ap.parse_args()
    self_test() if a.test else demo()
