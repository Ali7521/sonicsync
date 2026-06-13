import numpy as np
import sounddevice as sd
import sys

# --- FSK Acoustic Frequencies ---
FREQ_0 = 18000.0      # 18 kHz for binary '0'
FREQ_1 = 19000.0      # 19 kHz for binary '1'
FREQ_START = 20000.0  # 20 kHz for 'Start Bit'

BIT_DURATION = 0.2    # Extremely slow 0.2 seconds per bit to counter room echo
SAMPLE_RATE = 44100   # Standard audio CD quality

def text_to_binary(text):
    """Converts a string like 'HELLO' into a raw binary string like '01001000...'"""
    binary_str = bin(int.from_bytes(text.encode('utf-8'), 'big'))[2:]
    # Pad to ensure complete 8-bit bytes
    padded_str = binary_str.zfill(8 * ((len(binary_str) + 7) // 8))
    return padded_str

def calculate_checksum(binary_str):
    """Calculates an 8-bit parity checksum based on the number of '1's."""
    ones_count = binary_str.count('1')
    return bin(ones_count)[2:].zfill(8)

def generate_fsk_tone(frequency, duration, samplerate=SAMPLE_RATE):
    """Generates a perfect mathematical sine wave array at the given frequency."""
    t = np.linspace(0, duration, int(samplerate * duration), endpoint=False)
    # FSK Modulation: Creates the raw acoustic waveform. Amplitude 0.5 prevents speaker distortion.
    wave = 0.5 * np.sin(2 * np.pi * frequency * t)
    return wave

def main():
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
    else:
        text = "HELLO"
        
    print(f"[*] Formatting data payload: '{text}'")
    binary_data = text_to_binary(text)
    checksum = calculate_checksum(binary_data)
    
    full_payload = binary_data + checksum
    
    print(f"[*] Binary Data: {binary_data}")
    print(f"[*] Checksum:    {checksum}")
    print(f"[*] Full Transmit Payload generated.")
    
    # Constructing the Acoustic Packet
    acoustic_signal = []
    
    # 1. The Start Bit (Wakes up the receiver, made slightly longer to guarantee FFT detection)
    print(f"[*] Adding 20kHz Start Bit header...")
    acoustic_signal.extend(generate_fsk_tone(FREQ_START, BIT_DURATION * 2))
    
    # 2. The Data Bits & Checksum (FSK Modulation)
    print(f"[*] Modulating binary into 18kHz/19kHz FSK Acoustic waves...")
    for bit in full_payload:
        freq = FREQ_1 if bit == '1' else FREQ_0
        acoustic_signal.extend(generate_fsk_tone(freq, BIT_DURATION))
        
    # 3. Stop Silence (Allows room echo to decay)
    acoustic_signal.extend(np.zeros(int(SAMPLE_RATE * BIT_DURATION * 2)))
    
    # Compile the final physical audio array
    final_audio = np.array(acoustic_signal, dtype=np.float32)
    
    print("\n[+] Transmitting via system speakers...")
    # Fire the waveform through the physical speakers
    sd.play(final_audio, samplerate=SAMPLE_RATE)
    sd.wait() # Block execution until the sound finishes playing
    print("[+] Transmission complete.")

if __name__ == '__main__':
    main()
