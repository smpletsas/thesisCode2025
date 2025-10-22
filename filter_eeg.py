#!/usr/bin/env python3
import argparse
import mne
import os
def main():
    parser = argparse.ArgumentParser(description="Φιλτράρισμα EEG αρχείων FIF με προβολή πριν το φίλτρο")
    parser.add_argument("fif_path", type=str, help="Input .fif αρχείο")
    parser.add_argument("--hp", type=float, default=1.0, help="High-pass Hz (default 1.0)")
    parser.add_argument("--lp", type=float, default=45.0, help="Low-pass Hz (default 45)")
    parser.add_argument("--notch", type=float, nargs="*", default=[50.0, 100.0],
                        help="Notch συχνότητες (default 50 100)")
    parser.add_argument("--duration", type=float, default=300.0,
                        help="Διάρκεια παραθύρου στο plot (default 30s)")
    args = parser.parse_args()
    infile = args.fif_path
    if not os.path.exists(infile):
        raise FileNotFoundError(f"Δε βρέθηκε το αρχείο: {infile}")
    print(f"[INFO] Φόρτωση {infile}")
    raw = mne.io.read_raw_fif(infile, preload=True)
    # --- Εμφάνιση αρχικών δεδομένων ---
    print("[INFO] Προβολή original raw (άφιλτρο)")
    raw.plot(n_channels=16, duration=args.duration, scalings="auto", block=True)
    # --- Κόψιμο πρώτων 10s ---
    print("[INFO] Κόψιμο πρώτων 10s για να φύγει πιθανός θόρυβος")
    raw.crop(tmin=10)
    # --- Αντιγραφή & φιλτράρισμα ---
    raw1 = raw.copy()
    print(f"[INFO] High-pass={args.hp} Hz, Low-pass={args.lp} Hz")
    raw1.filter(l_freq=args.hp, h_freq=args.lp)
    if args.notch:
        print(f"[INFO] Notch filter στις {args.notch} Hz")
        raw1.notch_filter(freqs=args.notch)
    # --- Αποθήκευση ---
    outfile = infile.replace(".fif", "_filt.fif")
    print(f"[INFO] Αποθήκευση σε {outfile}")
    raw1.save(outfile, overwrite=True)
    # --- Εμφάνιση αρχικών δεδομένων ---
    print("[INFO] Προβολή original raw (άφιλτρο)")
    raw1.plot(n_channels=16, duration=args.duration, scalings="auto", block=True)
    print("[DONE] Τέλος!")
if __name__ == "__main__":
    main()
