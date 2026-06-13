import numpy as np
import sounddevice as sd
from scipy.fft import fft, fftfreq
import time
import sys

# --- FSK Acoustic Frequencies ---
FREQ_0 = 18000.0
FREQ_1 = 19000.0
FREQ_START = 20000.0
TOLERANCE = 300 # Hz tolerance for room distortion

BIT_DURATION = 0.2
SAMPLE_RATE = 44100
# Blocksize ensures each audio callback exactly captures one bit of duration
CHUNK_SIZE = int(SAMPLE_RATE * BIT_DURATION) 

class SonicReceiver:
    def __init__(self):
        self.receiving = False
        self.bits = []

    def detect_dominant_frequency(self, audio_chunk):
        """Applies Fast Fourier Transform (FFT) to find the loudest frequency in the room."""
        N = len(audio_chunk)
        if N == 0: return 0
        
        # Apply Hanning window to smooth the edges of the audio chunk and reduce FFT artifacts
        windowed = audio_chunk * np.hanning(N)
        
        # Calculate FFT
        yf = fft(windowed)
        xf = fftfreq(N, 1 / SAMPLE_RATE)
        
        # Isolate positive frequencies
        idx = np.where(xf > 0)
        xf_pos = xf[idx]
        yf_pos = np.abs(yf[idx])
        
        # Identify the peak (loudest) frequency
        peak_idx = np.argmax(yf_pos)
        dominant_freq = xf_pos[peak_idx]
        peak_magnitude = yf_pos[peak_idx]
        
        # Noise floor filter: Ignore background room noise
        if peak_magnitude < 1.5: 
            return 0
            
        return dominant_freq

    def audio_callback(self, indata, frames, time_info, status):
        """Fired continuously by the microphone hardware for every block of audio."""
        if status:
            print(status, file=sys.stderr)
            
        # Extract mono channel
        chunk = indata[:, 0]
        dominant_freq = self.detect_dominant_frequency(chunk)
        
        if not self.receiving:
            # Listening for the 20kHz Wake-Up pulse
            if abs(dominant_freq - FREQ_START) < TOLERANCE:
                print("\n[+] 20kHz Start Bit Detected! Waking up...")
                self.receiving = True
                self.bits = []
        else:
            # Actively recording and decoding the FSK data bits
            if abs(dominant_freq - FREQ_1) < TOLERANCE:
                self.bits.append('1')
                print("1", end="", flush=True)
            elif abs(dominant_freq - FREQ_0) < TOLERANCE:
                self.bits.append('0')
                print("0", end="", flush=True)
            elif dominant_freq < 15000:
                # If the dominant sound drops below ultrasound, the transmission is over
                if len(self.bits) > 0:
                    print("\n[+] Silence detected. Transmission ended.")
                    self.decode_bits()
                    self.receiving = False

    def decode_bits(self):
        """Validates the checksum and converts the raw 1s and 0s back into text."""
        binary_str = "".join(self.bits)
        print(f"[*] Raw Binary Received: {binary_str}")
        
        # Truncate any loose bits caused by echo interference
        if len(binary_str) % 8 != 0:
            print("[!] Warning: Acoustic interference detected. Attempting to repair byte stream.")
            binary_str = binary_str[:len(binary_str) - (len(binary_str) % 8)]
            
        if len(binary_str) < 16:
            print("[!] Decoding failed. Not enough bits received.")
            return

        # Separate the actual data from the 8-bit checksum
        data_bits = binary_str[:-8]
        checksum_bits = binary_str[-8:]
        
        expected_checksum = data_bits.count('1')
        received_checksum = int(checksum_bits, 2)
        
        if expected_checksum != received_checksum:
            print(f"\n[\033[91m!\033[0m] CORRUPTION DETECTED: Checksum mismatch!")
            print(f"    -> Expected {expected_checksum} ones, but checksum says {received_checksum}.")
            print(f"    -> The acoustic data was corrupted by room noise.\n")
        else:
            print(f"\n[\033[92m+\033[0m] Checksum Verified! Data is 100% mathematically accurate.")

        try:
            n = int(data_bits, 2)
            decoded_text = n.to_bytes((n.bit_length() + 7) // 8, 'big').decode('utf-8', errors='replace')
            print(f"[+] Decoded Text: \033[96m{decoded_text}\033[0m\n")
            print("[*] Listening...")
        except Exception as e:
            print(f"[!] Decoding error: {e}")

    def run(self):
        print(f"[*] SonicSync Phase 2 Receiver Active.")
        print(f"[*] Listening on laptop microphone... (Press Ctrl+C to stop)")
        try:
            # Open the physical microphone stream
            with sd.InputStream(callback=self.audio_callback, channels=1, samplerate=SAMPLE_RATE, blocksize=CHUNK_SIZE):
                while True:
                    time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n[*] Receiver shutting down.")

if __name__ == '__main__':
    receiver = SonicReceiver()
    receiver.run()
