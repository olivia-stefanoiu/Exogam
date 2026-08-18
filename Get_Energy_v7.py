#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import os
from dataclasses import dataclass

import numpy as np
import ROOT

ROOT.gROOT.SetBatch(False)     # True -> no windows, PDF export still works

ROOT.gStyle.SetOptStat(1110)   # entries / mean / rms
ROOT.gStyle.SetOptFit(1111)    # chi2/ndf, probability, parameters + errors


# In[ ]:


@dataclass
class Peak:

    energy_keV: float                            # literature energy
    center: float                                # expected position, ADC channels
    sigma: float                                 # expected width, ADC channels
    formula: str = "gaus(0)+pol1(3)"             # full ROOT fit formula
    lo: float = 3.0                              # fit window: lo * sigma left of center
    hi: float = 3.0                              # fit window: hi * sigma right of center

    # ROOT-safe name for the TF1: 1332.5 -> '1332keV'
    @property
    def fit_name(self) -> str:
        return f"{self.energy_keV:.0f}keV"

    # due to gain shift we might scale up or down the channel of a peak
    def window(self, scale: float = 1.0) -> tuple[float, float]:
        scaled_center = self.center * scale
        scaled_sigma = self.sigma * scale
        return (scaled_center - self.lo * scaled_sigma,
                scaled_center + self.hi * scaled_sigma)

    # (amplitude, mean, sigma) -- exactly what gaus(0) expects
    def initial_values(self, hist, scale: float = 1.0) -> tuple[float, float, float]:
        scaled_center = self.center * scale
        scaled_sigma = self.sigma * scale

        window_low, window_high = self.window(scale)
        first_bin = hist.FindBin(window_low)
        last_bin = hist.FindBin(window_high)
        tallest_bin_content = max(hist.GetBinContent(bin_index)
                                  for bin_index in range(first_bin, last_bin + 1))
        amplitude = max(tallest_bin_content, 1.0)

        return amplitude, scaled_center, scaled_sigma


# In[ ]:


CO60_ENERGIES = [1173.2, 1332.5]
CO60_INITIAL = [
    dict(center=1536, sigma=8.0,  lo=3, hi=3, formula="gaus(0)+pol2(3)"),
    dict(center=1743, sigma=8.0,  lo=2.5, hi=2.5, formula="gaus(0)+pol1(3)"),
]

BI207_ENERGIES = [569.7, 1063.7, 1770.2]
BI207_INITIAL = [
    dict(center=572.59,  sigma=18.0, lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
    dict(center=1072.12, sigma=27.0, lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
    dict(center=1783.82, sigma=42.0, lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
]

EU152_ENERGIES = [121.8, 244.7, 344.3, 778.9, 964.1, 1112.1, 1408.0]
EU152_INITIAL = [
    dict(center=118.975, sigma=6.0,  lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
    dict(center=242.869, sigma=9.0,  lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
    dict(center=343.848, sigma=12.0, lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
    dict(center=779.0,   sigma=22.0, lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
    dict(center=964.0,   sigma=26.0, lo=3.0,  hi=2.0,  formula="gaus(0)+pol1(3)"),  
    dict(center=1112.0,  sigma=29.0, lo=2.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
    dict(center=1408.0,  sigma=35.0, lo=3.0,  hi=3.0,  formula="gaus(0)+pol1(3)"),
]

AMBE_ENERGIES = [2223.2, 4438.9, 8998.4]
AMBE_INITIAL = [
    dict(center=2219.03, sigma=50.0,  lo=3.0, hi=3.0, formula="gaus(0)+expo(3)"),
    dict(center=4436.27, sigma=95.0,  lo=3.0, hi=3.0, formula="gaus(0)+expo(3)"),
    dict(center=8999.05, sigma=135.0, lo=3.0, hi=3.0, formula="gaus(0)+expo(3)"),
]


# zip the two parallel lists into Peak objects
def build_peaks(energies, initial_parameters) -> list[Peak]:
    if len(energies) != len(initial_parameters):
        raise ValueError(f"{len(energies)} energies but "
                         f"{len(initial_parameters)} parameter sets")
    return [Peak(energy_keV=energy, **parameters)
            for energy, parameters in zip(energies, initial_parameters)]


SOURCES = {
    "Co60":  build_peaks(CO60_ENERGIES, CO60_INITIAL),
    "Bi207": build_peaks(BI207_ENERGIES, BI207_INITIAL),
    "Eu152": build_peaks(EU152_ENERGIES, EU152_INITIAL),
    "AmBe":  build_peaks(AMBE_ENERGIES, AMBE_INITIAL),
}


# Per-source binning, keyed like SOURCES.
BINNING = {
    "Co60":  dict(n_bins=800, x_min=1300, x_max=2100),
    "Bi207": dict(n_bins=5000, x_min=0.0, x_max=5000.0),
    "Eu152": dict(n_bins=5000, x_min=0.0, x_max=2000.0),
    "AmBe":  dict(n_bins=5000, x_min=0.0, x_max=10000.0),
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


# TSpectrum peak search. Keeps the n_peaks tallest, returns them ordered by
# position. -> [(position_channel, height_counts), ...]
def find_peaks(hist, n_peaks, search_sigma_channels, threshold=0.5):
    search_sigma_bins = max(search_sigma_channels / hist.GetBinWidth(1), 1.0)

    spectrum = ROOT.TSpectrum(2 * n_peaks + 10)
    n_found = spectrum.Search(hist, search_sigma_bins, "goff", threshold)

    found = []
    for index in range(n_found):
        position = spectrum.GetPositionX()[index]
        height = hist.GetBinContent(hist.FindBin(position))
        found.append((height, position))

    tallest = sorted(found, reverse=True)[:n_peaks]
    tallest.sort(key=lambda height_position: height_position[1])
    return [(position, height) for height, position in tallest]


# Fit one Peak on its own window. seed = (mean, amplitude) from find_peaks,
# None -> fall back to peak.center. -> (TF1, results dict).
def fit_peak(hist, peak, detector, source_name, runs_tag, scale=1.0,
             fit_option="RQS+", seed=None):
    if seed is None:
        amplitude, mean, sigma = peak.initial_values(hist, scale)
        window_low, window_high = peak.window(scale)
    else:
        mean, amplitude = seed
        sigma = peak.sigma * scale
        window_low = mean - peak.lo * sigma
        window_high = mean + peak.hi * sigma

    fit = ROOT.TF1(f"fit_{source_name}_det{detector}_{peak.fit_name}",
                   peak.formula, window_low, window_high)
    fit.SetNpx(1000)

    fit.SetParameters(amplitude, mean, sigma)
    fit.SetParLimits(0, 0.0, 1e9)
    fit.SetParLimits(1, window_low, window_high)
    fit.SetParLimits(2, 0.2 * sigma, 3.0 * sigma)
    fit.SetParName(0, "amplitude")
    fit.SetParName(1, "mean")
    fit.SetParName(2, "sigma")

    fit_result = hist.Fit(fit, fit_option)      # "S" -> returns a TFitResultPtr
    converged = bool(fit_result.Get()) and fit_result.Get().IsValid()

    results = dict(
        detector=detector,
        runs=runs_tag,
        source=source_name,
        energy_keV=peak.energy_keV,
        seed_channel=mean,
        channel=fit.GetParameter(1),
        channel_err=fit.GetParError(1),
        amplitude=fit.GetParameter(0),
        amplitude_err=fit.GetParError(0),
        sigma=abs(fit.GetParameter(2)),
        sigma_err=fit.GetParError(2),
        chi2_ndf=fit.GetChisquare() / fit.GetNDF() if fit.GetNDF() > 0 else -1.0,
        converged=converged,
    )
    return fit, results


# Fit every peak of the source, independently. -> (list[TF1], list[dict])
def fit_detector(hist, peaks, detector, source_name, runs_tag, scale=None,
                 use_peak_finder=True):
    if scale is None:
        scale = DETECTOR_SCALE.get(detector, 1.0)

    seeds = [None] * len(peaks)
    if use_peak_finder:
        search_sigma = sum(peak.sigma for peak in peaks) / len(peaks) * scale
        found = find_peaks(hist, len(peaks), search_sigma)
        if len(found) == len(peaks):
            seeds = found
        else:
            print(f"  det {detector:2d}: TSpectrum found {len(found)} of "
                  f"{len(peaks)} peaks -- using config centers")

    fits, fit_results = [], []
    for peak, seed in zip(peaks, seeds):
        fit, results = fit_peak(hist, peak, detector, source_name, runs_tag,
                                scale, seed=seed)
        fits.append(fit)
        fit_results.append(results)
    return fits, fit_results


# In[ ]:


PEAK_COLORS = [ROOT.kRed, ROOT.kBlue, ROOT.kGreen + 2, ROOT.kMagenta + 1,
               ROOT.kOrange + 7, ROOT.kViolet, ROOT.kCyan + 2]


# One canvas: the detector spectrum with every fit overlaid.
def draw_with_fits(hist, fits, detector, source_name, log_y=False):
    canvas = ROOT.TCanvas(f"canvas_{source_name}_det{detector}",
                          f"{source_name} det {detector}", 1200, 700)
    if log_y:
        canvas.SetLogy()

    hist.Draw("hist")

    for index, fit in enumerate(fits):
        color = PEAK_COLORS[index % len(PEAK_COLORS)]
        fit.SetLineColor(color)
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


DATA_DIR = "."
RUNS = "r0900"
TREE_NAME = "AD"
VALUE_BRANCH = "Inner20MV"      # what goes on the x axis
DETECTOR_BRANCH = "Inner20MVN"  # what selects the detector

SOURCE_NAME = "Co60"
DETECTORS = range(28, 29)
EXTRA_CUT = ""               #hist conditions
USE_PEAK_FINDER = True       # False -> seed from the config centers

peaks = SOURCES[SOURCE_NAME]
chain = make_chain(f"{DATA_DIR}/{RUNS}*.root", TREE_NAME)

all_hists, all_fits, all_canvases, all_fit_results = [], [], [], []

for detector in DETECTORS:
    hist = detector_hist(chain, detector, SOURCE_NAME, extra_cut=EXTRA_CUT)
    if hist is None:
        continue

    fits, fit_results = fit_detector(hist, peaks, detector, SOURCE_NAME, RUNS,
                                     use_peak_finder=USE_PEAK_FINDER)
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


export_canvases(all_canvases, f"{SOURCE_NAME}_runs_{RUNS}.pdf")
results_to_txt(all_fit_results, f"{SOURCE_NAME}_runs_{RUNS}_peaks.txt")

