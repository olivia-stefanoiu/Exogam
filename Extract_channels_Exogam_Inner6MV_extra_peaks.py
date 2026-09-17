#!/usr/bin/env python
# coding: utf-8

# In[ ]:


from dataclasses import dataclass

import ROOT

ROOT.gROOT.SetBatch(False)     # True -> no windows, PDF export still works

ROOT.gStyle.SetOptStat(1110)   # entries / mean / rms
ROOT.gStyle.SetOptFit(1111)    # chi2/ndf, probability, parameters + errors


# In[ ]:


@dataclass
class Peak:

    energy_keV: float                            # literature energy
    sigma: float                                 # expected width, ADC channels
    formula: str = "gaus(0)+pol1(3)"             # full ROOT fit formula
    lo: float = 3.0                              # fit window: lo * sigma left of center
    hi: float = 3.0                              # fit window: hi * sigma right of center

    satellite_offset: float = None               # channels from the main mean, signed
    satellite_sigma: float = None                # channels
    satellite_amplitude_ratio: float = None      # fraction of the main amplitude

    @property
    def fit_name(self):
        return f"{self.energy_keV:.0f}keV"

    def window(self, center: float, scale: float = 1.0):
        scaled_sigma = self.sigma * scale
        return (center - self.lo * scaled_sigma,
                center + self.hi * scaled_sigma)


# In[ ]:


BG_ENERGIES = [2615.5]          
BG_INITIAL = [
    dict(sigma=6, lo=11, hi=11, formula="gaus(0)+pol1(3)"),
]

CO60_ENERGIES = [1173.2, 1332.5]
CO60_INITIAL = [
    dict(sigma=5.0,  lo=7, hi=7,   formula="gaus(0)+gaus(3)+pol1(6)"),
    dict(sigma=5.5,  lo=7, hi=7, formula="gaus(0)+gaus(3)+pol1(6)"),
]

BI207_ENERGIES = [569.7, 1063.7]
BI207_INITIAL = [
    dict(sigma=5, lo=6.0,  hi=6.0,  formula="gaus(0)+pol1(3)"),
    dict(sigma=5, lo=6.0,  hi=6.0,  formula="gaus(0)+pol1(3)")   
]

EU152_ENERGIES = [1112.1,1408,1435.8]#[121.8, 244.7, 344.3] #, 778.9, 964.1, 1112.1, 1408.0]
EU152_INITIAL = [
    dict(sigma=5,  lo=7,  hi=7,  formula="gaus(0)+gaus(3)+pol1(6)",
         satellite_offset=-18, satellite_sigma=7,
         satellite_amplitude_ratio=0.1),
    dict(sigma=5,  lo=8,  hi=7,  formula="gaus(0)+gaus(3)+pol2(6)",
         satellite_offset=-18, satellite_sigma=7,
         satellite_amplitude_ratio=0.1),
    dict(sigma=5,  lo=6.5,  hi=6.5,  formula="gaus(0)+gaus(3)+pol2(6)",
         satellite_offset=-18, satellite_sigma=7,
         satellite_amplitude_ratio=0.1)
]

AMBE_ENERGIES = [2223.2, 4438.9, 8998.4]
AMBE_INITIAL = [
    dict(sigma=50.0,  lo=3.0, hi=3.0, formula="gaus(0)+expo(3)"),
    dict(sigma=95.0,  lo=3.0, hi=3.0, formula="gaus(0)+expo(3)"),
    dict(sigma=135.0, lo=3.0, hi=3.0, formula="gaus(0)+expo(3)"),
]

def build_peaks(energies, initial_parameters):
    return [Peak(energy_keV=energy, **parameters)
            for energy, parameters in zip(energies, initial_parameters)]


SOURCES = {
    "Co60":  build_peaks(CO60_ENERGIES, CO60_INITIAL),
    "Bi207": build_peaks(BI207_ENERGIES, BI207_INITIAL),
    "Eu152": build_peaks(EU152_ENERGIES, EU152_INITIAL),
    "AmBe":  build_peaks(AMBE_ENERGIES, AMBE_INITIAL),
    "BG":    build_peaks(BG_ENERGIES, BG_INITIAL),

}


# Per-source binning, keyed like SOURCES.
BINNING = {
    "Co60":  dict(n_bins=15900, x_min=100, x_max=16000),
    "Bi207": dict(n_bins=5000, x_min=50.0, x_max=16000.0),
    "Eu152": dict(n_bins=12000, x_min=4000, x_max=16000.0),
    "AmBe":  dict(n_bins=5000, x_min=0.0, x_max=10000.0),
    "BG":    dict(n_bins=6000, x_min=10000, x_max=16000.0),

}

# Channel range handed to TSpectrum. The histogram may be much wider than
# this; the search is restricted so that structures outside the region of
# interest cannot set the threshold or steal a slot.
SEARCH_RANGE = {
    "Co60":  (100, 16000),
    "Bi207": (0.0, 16000),
    "Eu152": (4000, 10000),
    "AmBe":  (0.0, 10000.0),
    "BG":    (10000, 16000),

}

# Per-detector gain correction, applied to center and sigma. Empty -> all 1.0.
# DETECTOR_SCALE = {3: 1.02, 27: 0.98}
DETECTOR_SCALE = {}


# In[ ]:


def make_chain(file_pattern, tree_name):
    chain = ROOT.TChain(tree_name)
    chain.Add(file_pattern)
    print(f"  {file_pattern}  ->  {chain.GetEntries()} entries")
    return chain


# In[ ]:


# Fill and return the spectrum of one detector. None if the selection is empty.
def detector_hist(chain, detector, source_name, extra_cut=""):
    hist_name = f"hist_{source_name}_det{detector}"
    cut = f"{DETECTOR_BRANCH}=={detector}"
    if extra_cut:
        cut = f"({cut}) && ({extra_cut})"

    binning = BINNING[source_name]
    expression = (f"{VALUE_BRANCH}>>{hist_name}"
                  f"({binning['n_bins']},{binning['x_min']},{binning['x_max']})")
    chain.Draw(expression, cut, "goff")

    hist = ROOT.gDirectory.Get(hist_name)
    if hist is None or hist.GetEntries() == 0:
        print(f"  det {detector:2d}: empty selection")
        return None

    hist.SetDirectory(0)          # otherwise ROOT owns it and deletes it on us
    hist.SetTitle(f"{source_name} - detector {detector};"
                  f"{VALUE_BRANCH} [channel];counts")
    hist.SetLineColor(ROOT.kBlack)
    hist.SetLineWidth(1)
    return hist


# In[ ]:


# TSpectrum peak search, restricted to search_range. Keeps the n_peaks
# tallest, returns them ordered by position.
# -> [(position_channel, height_counts), ...]
# threshold is a fraction of the tallest peak inside the range: anything
# shorter than that is discarded.
def find_peaks(hist, n_peaks, search_sigma_channels, search_range=None,
               threshold=0.20):
    search_sigma_bins = max(search_sigma_channels / hist.GetBinWidth(1), 1.0)

    axis = hist.GetXaxis()
    saved_first, saved_last = axis.GetFirst(), axis.GetLast()
    if search_range is not None:
        axis.SetRangeUser(*search_range)

    try:
        spectrum = ROOT.TSpectrum(2 * n_peaks + 10)
        n_found = spectrum.Search(hist, search_sigma_bins, "goff", threshold)

        found = []
        for index in range(n_found):
            position = spectrum.GetPositionX()[index]
            height = hist.GetBinContent(hist.FindBin(position))
            found.append((height, position))
    finally:
        axis.SetRange(saved_first, saved_last)     # always undo the zoom

    # tallest = sorted(found, reverse=True)[:n_peaks]
    # tallest.sort(key=lambda height_position: height_position[1])
    # return [(position, height) for height, position in tallest]

    #we are taking the 1408 14
    # selected = sorted(found, key=lambda height_position: height_position[1])[-n_peaks:]
    # return [(position, height) for height, position in selected]

    selected = sorted(found, reverse=True)[:n_peaks]
    selected.sort(key=lambda height_position: height_position[1])
    return [(position, height) for height, position in selected]


def fit_peak(hist, peak, detector, source_name, runs_tag, seed, scale=1.0,
             fit_option="RQS0+"):
    mean, amplitude = seed
    sigma = peak.sigma * scale
    window_low, window_high = peak.window(mean, scale)

    fit = ROOT.TF1(f"fit_{source_name}_det{detector}_{peak.fit_name}",
                   peak.formula, window_low, window_high)

    # Satellite, when declared, takes slots 0-2 and pushes the main peak to 3-5.
    if peak.satellite_offset is None:
        main_slot = 0
        fit.SetParameters(amplitude, mean, sigma)
    else:
        main_slot = 3
        fit.SetParameter(0, amplitude * peak.satellite_amplitude_ratio)
        fit.SetParameter(1, mean + peak.satellite_offset * scale)
        fit.SetParameter(2, peak.satellite_sigma * scale)
        fit.SetParameter(3, amplitude)
        fit.SetParameter(4, mean)
        fit.SetParameter(5, sigma)
        fit.SetParName(0, "satellite_amplitude")
        fit.SetParName(1, "satellite_mean")
        fit.SetParName(2, "satellite_sigma")

    fit.SetParName(main_slot + 0, "amplitude")
    fit.SetParName(main_slot + 1, "mean")
    fit.SetParName(main_slot + 2, "sigma")

    # "S" -> returns a TFitResultPtr, "0" -> do not spawn an implicit canvas
    fit_result = hist.Fit(fit, fit_option)
    converged = bool(fit_result.Get()) and fit_result.Get().IsValid()

    results = dict(
        detector=detector,
        runs=runs_tag,
        source=source_name,
        energy_keV=peak.energy_keV,
        seed_channel=mean,
        channel=fit.GetParameter(main_slot + 1),
        channel_err=fit.GetParError(main_slot + 1),
        amplitude=fit.GetParameter(main_slot + 0),
        amplitude_err=fit.GetParError(main_slot + 0),
        sigma=abs(fit.GetParameter(main_slot + 2)),
        sigma_err=fit.GetParError(main_slot + 2),
        chi2_ndf=fit.GetChisquare() / fit.GetNDF() if fit.GetNDF() > 0 else -1.0,
        converged=converged,
    )
    return fit, results


# Fit every peak of the source, independently. -> (list[TF1], list[dict])
def fit_detector(hist, peaks, detector, source_name, runs_tag, scale=None,
                 threshold=0.20):
    if scale is None:
        scale = DETECTOR_SCALE.get(detector, 1.0)

    search_sigma = sum(peak.sigma for peak in peaks) / len(peaks) * scale
    found = find_peaks(hist, len(peaks), search_sigma,
                       search_range=SEARCH_RANGE.get(source_name),
                       threshold=threshold)
    if len(found) != len(peaks):
        positions = ", ".join(f"{position:.1f}" for position, height in found)
        print(f"  det {detector:2d}: TSpectrum found {len(found)} of "
              f"{len(peaks)} peaks at [{positions}] -- skipping detector")
        return [], []

    fits, fit_results = [], []
    for peak, seed in zip(peaks, found):
        fit, results = fit_peak(hist, peak, detector, source_name, runs_tag,
                                seed, scale)
        fits.append(fit)
        fit_results.append(results)
    return fits, fit_results

# SATELLITE_OFFSET_CHANNELS = -12.2
# SATELLITE_AMPLITUDE_RATIO = 0.084
# SATELLITE_SIGMA_RATIO = 1.85


# def fit_peak_cobalt(hist, peak, detector, source_name, runs_tag, seed, scale=1.0,
#                     fit_option="RQS0+"):
#     mean, amplitude = seed
#     sigma = peak.sigma * scale
#     window_low, window_high = peak.window(mean, scale)

#     fit = ROOT.TF1(f"fit_{source_name}_det{detector}_{peak.fit_name}",
#                    peak.formula, window_low, window_high)

#     fit.SetParameters(amplitude * SATELLITE_AMPLITUDE_RATIO,
#                       mean + SATELLITE_OFFSET_CHANNELS * scale,
#                       sigma * SATELLITE_SIGMA_RATIO,
#                       amplitude, mean, sigma)
#     fit.SetParName(0, "satellite_amplitude")
#     fit.SetParName(1, "satellite_mean")
#     fit.SetParName(2, "satellite_sigma")
#     fit.SetParName(3, "amplitude")
#     fit.SetParName(4, "mean")
#     fit.SetParName(5, "sigma")

#     fit_result = hist.Fit(fit, fit_option)
#     converged = bool(fit_result.Get()) and fit_result.Get().IsValid()

#     results = dict(
#         detector=detector,
#         runs=runs_tag,
#         source=source_name,
#         energy_keV=peak.energy_keV,
#         seed_channel=mean,
#                 channel=fit.GetParameter(4),
#         channel_err=fit.GetParError(4),
#         amplitude=fit.GetParameter(3),
#         amplitude_err=fit.GetParError(3),
#         sigma=abs(fit.GetParameter(5)),
#         sigma_err=fit.GetParError(5),
#         chi2_ndf=fit.GetChisquare() / fit.GetNDF() if fit.GetNDF() > 0 else -1.0,
#         converged=converged,
#     )
#     return fit, results


# def fit_detector_cobalt(hist, peaks, detector, source_name, runs_tag, scale=None,
#                         threshold=0.20):
#     if scale is None:
#         scale = DETECTOR_SCALE.get(detector, 1.0)

#     search_sigma = sum(peak.sigma for peak in peaks) / len(peaks) * scale
#     found = find_peaks(hist, len(peaks), search_sigma,
#                        search_range=SEARCH_RANGE.get(source_name),
#                        threshold=threshold)
#     if len(found) != len(peaks):
#         positions = ", ".join(f"{position:.1f}" for position, height in found)
#         print(f"  det {detector:2d}: TSpectrum found {len(found)} of "
#               f"{len(peaks)} peaks at [{positions}] -- skipping detector")
#         return [], []

#     fits, fit_results = [], []
#     for peak, seed in zip(peaks, found):
#         fit, results = fit_peak_cobalt(hist, peak, detector, source_name, runs_tag,
#                                        seed, scale)
#         fits.append(fit)
#         fit_results.append(results)
#     return fits, fit_results


# In[ ]:


# One canvas: the detector spectrum with every fit overlaid.
def draw_with_fits(hist, fits, detector, source_name, log_y=False):
    canvas = ROOT.TCanvas(f"canvas_{source_name}_det{detector}",
                          f"{source_name} det {detector}", 1200, 700)
    if log_y:
        canvas.SetLogy()

    hist.Draw("hist")

    for fit in fits:
        fit.SetLineWidth(3)
        fit.Draw("same")

    canvas.Update()
    return canvas


# In[ ]:


# Multi-page PDF, one page per detector.
def export_canvases(canvases, pdf_path):
    canvases = [canvas for canvas in canvases if canvas is not None]
    if not canvases:
        print("nothing to export")
        return

    if len(canvases) == 1:
        canvases[0].Print(pdf_path)
    else:
        canvases[0].Print(f"{pdf_path}[")          # open
        for canvas in canvases:
            canvas.Print(pdf_path)
        canvases[-1].Print(f"{pdf_path}]")         # close
    print(f"wrote {len(canvases)} page(s) -> {pdf_path}")


COLUMNS = ["detector", "runs", "source", "energy_keV", "seed_channel",
           "channel", "channel_err", "amplitude", "amplitude_err",
           "sigma", "sigma_err", "chi2_ndf", "converged"]


# One line per fitted peak.
def results_to_txt(fit_results, path):
    with open(path, "w") as out:
        out.write("# " + " ".join(COLUMNS) + "\n")
        for results in fit_results:
            out.write(f"{results['detector']:d} {results['runs']} {results['source']} "
                      f"{results['energy_keV']:.1f} {results['seed_channel']:.3f} "
                      f"{results['channel']:.3f} {results['channel_err']:.3f} "
                      f"{results['amplitude']:.3f} {results['amplitude_err']:.3f} "
                      f"{results['sigma']:.3f} {results['sigma_err']:.3f} "
                      f"{results['chi2_ndf']:.3f} {int(results['converged'])}\n")
    print(f"wrote {len(fit_results)} row(s) -> {path}")


# In[ ]:


DATA_DIR = "./calibs"
RUNS = "r0903"
TREE_NAME = "AD"
VALUE_BRANCH = "Inner6MV"      
DETECTOR_BRANCH = "Inner6MVN"  

SOURCE_NAME = "Bi207"
DETECTORS = [15] #range(29,31)
EXTRA_CUT = ""              

peaks = SOURCES[SOURCE_NAME] #we integrate the function call directly =)
chain = make_chain(f"{DATA_DIR}/{RUNS}*.root", TREE_NAME)

all_hists, all_fits, all_canvases, all_fit_results = [], [], [], []

for detector in DETECTORS:
    hist = detector_hist(chain, detector, SOURCE_NAME, extra_cut=EXTRA_CUT)
    if hist is None:
        continue

    fits, fit_results = fit_detector(hist, peaks, detector, SOURCE_NAME, RUNS)
    if not fits:
        continue

    canvas = draw_with_fits(hist, fits, detector, SOURCE_NAME)

    all_hists.append(hist)
    all_fits.extend(fits)
    all_canvases.append(canvas)
    all_fit_results.extend(fit_results)

    for results in fit_results:
        print(f"  det {detector:2d}  {results['energy_keV']:7.1f} keV  "
              f"seed {results['seed_channel']:8.2f}  "
              f"channel {results['channel']:8.2f} +- {results['channel_err']:.2f}  "
              f"sigma {results['sigma']:6.2f} +- {results['sigma_err']:.2f}  "
              f"chi2/ndf {results['chi2_ndf']:5.2f}"
              f"{'' if results['converged'] else '   <-- NOT converged'}")

input("press enter to close")


# In[ ]:


#export_canvases(all_canvases, f"{SOURCE_NAME}_runs_{RUNS}_{VALUE_BRANCH}_2615.pdf")
#results_to_txt(all_fit_results, f"{SOURCE_NAME}_runs_{RUNS}_peaks_{VALUE_BRANCH}_2615.txt")

