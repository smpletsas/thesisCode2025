#!/usr/bin/env python3
# Metatropi mat se fif arxeio
import argparse, os, h5py, numpy as np, mne
# sensitivity  ±750 mV (Ρυθμιση απο την εφαρμογη :
#  μV/count = 0.750 / 2^23 * 1e6  =>  0.089406967 μV/count
#  V/count  = 0.089406967e-6
def lsb_volts(sensitivity_volts):
    return sensitivity_volts / (2**23)  # V per count (signed 24-bit)
# EEG channel names based on experimental setup
CH_NAMES = ["Fp1","Fp2","F3","Fz","F4","T7","C3","Cz","C4","T8","P3","Pz","P4","PO7","PO8","Oz"]
def load_mat_counts(path):
    with h5py.File(path, "r") as f:
        Y = f["y"][:]
    t = Y[:, 0]
    data_counts = Y[:, 1:17].T   # (16, n_times)
    return t, data_counts
def mat_to_fif(mat_path, out_path=None, sfreq=None, sensitivity_v=0.750, montage="standard_1005",
               overwrite=True):
    # 1) Load mat dat (sampling is 250Hz)
    t, counts = load_mat_counts(mat_path)
    sfreq = 250.0 if sfreq is None else float(sfreq)
    # 2) Scale counts -> Volts (sensitivity: 750mV for dry electrodes selected on SIMULINK app for nautilus) 
    V_per_count = lsb_volts(sensitivity_v)
    data_volts = counts * V_per_count
    # 3) Build Raw
    info = mne.create_info(ch_names=CH_NAMES, sfreq=sfreq, ch_types="eeg")
    raw = mne.io.RawArray(data_volts, info, verbose=False)
    raw.set_eeg_reference("average", projection=False, verbose=False)
    # 4) Montage (electrode position based on 10-20 protokol)
    # 'standard_1005' περιέχει όλα (Fp1, PO7, PO8, Oz κ.λπ.)
    try:
        raw.set_montage(montage, on_missing="ignore")
    except Exception as e:
        print(f"[WARN] montage '{montage}' failed: {e}")
       # 5) Setting average reference
    raw.set_eeg_reference("average", projection=False, verbose=False)
    # 6) Save FIF
    if out_path is None:
        base = os.path.splitext(os.path.basename(mat_path))[0]
        out_path = base + "_raw.fif"
    raw.save(out_path, overwrite=overwrite, verbose=False)
    print(f"[OK] Saved FIF: {out_path}  (sfreq={sfreq}, V/count={V_per_count:.3e})")
    # 7) Return raw object so it can be plotted outside
    return raw
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Convert g.Nautilus .mat (y: time+16ch counts) to MNE .fif")
    ap.add_argument("mat", help="input .mat file (with dataset 'y')")
    ap.add_argument("--sens", type=float, default=0.750, help="±Sensitivity in Volts (default: 0.750 for ±750 mV)")
    ap.add_argument("--out", default=None, help="output FIF filename")
    ap.add_argument("--plot", action="store_true",help="raw.plot() and PSD")
    ap.add_argument("--no-overwrite", action="store_true", help="do not overwrite output file if exists")
    args = ap.parse_args()
    raw = mat_to_fif(
        args.mat,
        out_path=args.out,
        sensitivity_v=args.sens,
        overwrite=(not args.no_overwrite)
    )
    if args.plot:
        print(">> Opening interactive plots...")
        raw.plot(n_channels=16, scalings='auto', duration=300, start=0, block=True)
        raw.plot_psd(fmax=45)
