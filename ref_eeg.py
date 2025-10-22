#!/usr/bin/env python3
import argparse
import mne
import os
def main():
    parser = argparse.ArgumentParser(description="Φιλτράρισμα EEG αρχείων FIF με προβολή πριν το φίλτρο")
    parser.add_argument("fif_path", type=str, help="Input .fif αρχείο")
    
    args = parser.parse_args()
    infile = args.fif_path
    if not os.path.exists(infile):
        raise FileNotFoundError(f"Δε βρέθηκε το αρχείο: {infile}")
    print(f"[INFO] Φόρτωση {infile}")
    raw = mne.io.read_raw_fif(infile, preload=True)
    # --- Εμφάνιση αρχικών δεδομένων ---
    print("[INFO] Προβολή original raw (άφιλτρο)")
    #raw.plot(n_channels=16, duration=300,scalings={"eeg": 50e-6}, block=True)
   # Αντιγραφή & re-reference
    raw1 = raw.copy()
    raw1.set_eeg_reference('average')
    # --- Αποθήκευση ---
    outfile = infile.replace(".fif", "_ref.fif")
    print(f"[INFO] Αποθήκευση σε {outfile}")
    raw1.save(outfile, overwrite=True)
    # --- Εμφάνιση telikwn δεδομένων ---
    print("[INFO] Προβολή original raw (άφιλτρο)")
    raw1.plot(n_channels=16, duration=300,scalings={"eeg": 50e-6}, block=True)
    print("[DONE] Τέλος!")
if __name__ == "__main__":
    main()
