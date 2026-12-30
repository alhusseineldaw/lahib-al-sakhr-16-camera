"""Lahib Al Sakhr - 16-camera CCTV system planner.
Camera registry, storage calculator, bandwidth and PoE budget.
Author: Alhussein Eldaw, Rawabi Systems, Muscat, Oman.
"""
from dataclasses import dataclass

@dataclass
class Camera:
    channel: int
    location: str
    resolution_mp: float = 4.0
    bitrate_mbps: float = 4.0   # H.265 main stream
    poe_watts: float = 7.0
    online: bool = True

LOCATIONS = ["Main Gate", "Side Gate", "Perimeter North", "Perimeter South",
             "Perimeter East", "Perimeter West", "Yard", "Parking",
             "Warehouse Door", "Warehouse Inside", "Office Entrance",
             "Reception", "Corridor", "Loading Area", "Roof", "Back Yard"]

class CCTVSystem:
    def __init__(self, site="Lahib Al Sakhr"):
        self.site = site
        self.cameras = [Camera(i + 1, loc) for i, loc in enumerate(LOCATIONS)]

    def total_bandwidth_mbps(self):
        return round(sum(c.bitrate_mbps for c in self.cameras), 1)

    def storage_tb(self, days=30, hours_per_day=24):
        bits = sum(c.bitrate_mbps for c in self.cameras) * 1e6
        bytes_total = bits / 8 * 3600 * hours_per_day * days
        return round(bytes_total / 1e12, 2)

    def poe_budget_watts(self):
        return round(sum(c.poe_watts for c in self.cameras), 1)

    def health_report(self):
        offline = [c.location for c in self.cameras if not c.online]
        return {"site": self.site, "cameras": len(self.cameras),
                "online": len(self.cameras) - len(offline), "offline": offline}

    def summary(self):
        print(f"{self.site}: {len(self.cameras)} cameras")
        for c in self.cameras:
            print(f"  CH{c.channel:02d}  {c.location:20} {c.resolution_mp}MP  {c.bitrate_mbps} Mbps")
        print(f"Total bandwidth : {self.total_bandwidth_mbps()} Mbps")
        print(f"Storage (30 days): {self.storage_tb(30)} TB")
        print(f"PoE budget       : {self.poe_budget_watts()} W")
        print(self.health_report())

if __name__ == "__main__":
    CCTVSystem().summary()
