# Lahib Al Sakhr — 16-Camera CCTV System

Design, installation and configuration of a 16-camera IP CCTV system for Lahib Al Sakhr: full site coverage, central NVR recording, remote mobile viewing and motion alerts.

## Overview
Sixteen IP cameras cover entrances, perimeter, yard, warehouse and office areas with no blind spots at critical points. All cameras are powered over Ethernet from a central rack with UPS backup.

## System Design
- 16 x IP cameras (4MP, IR night vision, weatherproof outdoor units)
- 16-channel NVR with surveillance HDD, 30-day retention target
- 24-port PoE switch, Cat6 cabling, labelled patch panel
- Central rack: NVR, switch, router, UPS
- Monitor wall / office viewing station

## Features
- Live view and playback from mobile app (iOS/Android) and PC
- Motion detection with push notifications per zone
- Smart search by time, camera and motion event
- User accounts with per-camera permissions
- Health monitoring: camera offline alerts, disk status

## Tech Stack
- IP CCTV (ONVIF), H.265 compression, PoE (802.3af/at)
- Python system model (`camera_system.py`): camera registry, storage
  calculator, bandwidth planner and health checks

## Project Structure
```
camera_system.py   # 16-camera registry, storage/bandwidth planning
README.md
```

## Getting Started
```bash
git clone https://github.com/alhusseineldaw/lahib-al-sakhr-16-camera.git
cd lahib-al-sakhr-16-camera
python3 camera_system.py
```
Prints the camera list, required storage for 30 days and total bandwidth.

## Installation Notes
- Camera angles verified day and night before handover
- Cables in conduit outdoors, drip loops, sealed junction boxes
- Admin passwords handed over securely, remote access via P2P/VPN

## Author
Alhussein Eldaw — Rawabi Systems, Muscat, Oman
GitHub: https://github.com/alhusseineldaw
