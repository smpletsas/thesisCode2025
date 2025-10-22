#import mne
import numpy as np
import csv
import sys
# Διάβασε subjectname από τη γραμμή εντολών
if len(sys.argv) < 2:
    print("Χρήση: python psd_v5.py <subjectname>")
    sys.exit(1)
print(sys.argv[1])
subjectdirectory = "/home/mpl/mne_data/all_fif/"
subjectname = sys.argv[1]
methodname = ["_VR", "_AR"]
eegtype = ["_", "_baseline"]
resultscsvname = f"{subjectdirectory}/allcsv/Results_{subjectname}.csv"
# Σταθερή σειρά καναλιών στις στήλες (προσαρμόσ’ το αν χρειάζεται)
ch_names = ["Fp1","Fp2","F3","Fz","F4","T7","C3","Cz","C4","T8",
            "P3","Pz","P4","PO7","PO8","Oz"]
BANDS = {
    "delta": (1, 4),    
    "theta": (4, 7),
    "alpha": (8, 12),
    "beta" : (13, 30),
    "gamma": (30, 45),
}
# paths
names1 = {}
for x in range(2):
    for y in range(2):
        eegfifname = subjectdirectory + subjectname + methodname[x] + eegtype[y] + ".fif"
        names1[(x, y)] = eegfifname
with open(resultscsvname, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    header = ["condition", "metric"] + ch_names
    writer.writerow(header)
    for (x, y), eegfifname in names1.items():
        condition = subjectname + methodname[x] + eegtype[y]
        print("Start Working with:", eegfifname)

        raw = mne.io.read_raw_fif(eegfifname, preload=True, verbose="ERROR")

        # PSD (αν θες delta 0.5–4 Hz, βάλε fmin=0.5 εδώ)
        spec = raw.compute_psd(fmin=1, fmax=45, picks="eeg",
                               n_fft=2048, n_per_seg=1024, n_overlap=512, verbose="ERROR")
        psd, freqs = spec.get_data(return_freqs=True)
        dfreq = float(np.mean(np.diff(freqs)))
        to_uV2 = 1e12
        # Υπολογισμός για ΟΛΑ τα διαθέσιμα κανάλια του αρχείου
        # vals[ch] = dict με όλες τις μπάντες + total
        vals = {ch: {} for ch in spec.ch_names}
        # total power για relative
        total_per_ch = (psd * dfreq).sum(axis=1) * to_uV2  # shape (n_ch,)
        # Absolute per band
        for band_name, (lo, hi) in BANDS.items():
            idx = (freqs >= lo) & (freqs <= hi)
            band_abs = (psd[:, idx] * dfreq).sum(axis=1) * to_uV2  # (n_ch,)
            for i, ch in enumerate(spec.ch_names):
                vals[ch][f"{band_name}_uV2"] = band_abs[i]
        # Relative per band
        eps = 1e-20
        for i, ch in enumerate(spec.ch_names):
            vals[ch]["total_uV2"] = total_per_ch[i]
            for band_name in BANDS.keys():
                abs_val = vals[ch][f"{band_name}_uV2"]
                vals[ch][f"{band_name}_rel"] = abs_val / max(total_per_ch[i], eps)
        # Γράψιμο στο CSV (οριζόντια)
        # 1) όλες οι absolute σειρές
        for band_name in BANDS.keys():
            row = [condition, f"{band_name}_uV2"]
            for ch in ch_names:
                row.append(vals[ch][f"{band_name}_uV2"] if ch in vals else np.nan)
            writer.writerow(row)
        # 2) total σειρά
        row_total = [condition, "total_uV2"]
        for ch in ch_names:
            row_total.append(vals[ch]["total_uV2"] if ch in vals else np.nan)
        writer.writerow(row_total)
        # 3) όλες οι relative σειρές
        for band_name in BANDS.keys():
            row = [condition, f"{band_name}_rel"]
            for ch in ch_names:
                row.append(vals[ch][f"{band_name}_rel"] if ch in vals else np.nan)
            writer.writerow(row)
        print("Stop Working with:", eegfifname)
print(f"[OK] Saved -> {resultscsvname}")



