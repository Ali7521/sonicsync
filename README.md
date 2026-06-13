# SonicSync 🦇🔊

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Air-Gapped](https://img.shields.io/badge/Network-Air--Gapped-red)
![Status](https://img.shields.io/badge/Status-Active-success)

**SonicSync** is a Proof-of-Concept physical air-gapped data transfer CLI tool. It transmits textual data between completely disconnected computers using nothing but soundwaves.

By utilizing high-frequency **Near-Ultrasound** (18kHz - 20kHz) and **Frequency Shift Keying (FSK)**, SonicSync broadcasts data through standard laptop speakers in a way that is virtually inaudible to human ears, and decodes it on the receiver's end using **Fast Fourier Transforms (FFT)**.

## Features
- **100% Air-Gapped**: No Wi-Fi, no Bluetooth, no cables. Data travels via physical acoustic waves.
- **Near-Ultrasound FSK Modulation**:
  - `18,000 Hz`: Binary '0'
  - `19,000 Hz`: Binary '1'
  - `20,000 Hz`: Wake-Up Start Bit
- **FFT Signal Processing**: Uses `scipy.fft` with Hanning windowing to perfectly detect dominant acoustic frequencies in noisy room environments.
- **Acoustic Error Correction**: Built-in Parity Checksums ensure that data corrupted by room echo is instantly flagged by the receiver.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/sonicsync.git
   cd sonicsync
   ```

2. Install mathematical audio dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: You may need to grant your terminal permission to access your microphone).*

## Usage

Place two laptops in a relatively quiet room.

**1. Start the Acoustic Receiver (Laptop A):**
```bash
python3 receiver.py
```
*Laptop A will silently monitor the room's frequency spectrum using its microphone.*

**2. Transmit Data (Laptop B):**
```bash
python3 sender.py "HELLO WORLD"
```
*Laptop B will modulate the text into binary, generate high-frequency sine waves, and blast them through its speakers.*

Within seconds, Laptop A's FFT algorithm will detect the 20kHz start pulse, decode the FSK sine waves, calculate the parity checksum, and print `HELLO WORLD` to the terminal!

---
*Developed for Acoustic Cryptography and Air-Gapped Network Research.*
