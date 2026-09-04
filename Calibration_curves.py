import ROOT
from array import array

DATA_DIR = "."
TAG = "Inner6MV"
FIT_TYPE = "pol1"

RUN_SOURCES = [("r0900", "Co60"), ("r0901", "Eu152"), ("r0903", "Bi207")]

points_per_detector = {}

output_txt = open(f"{TAG}_calibration.txt", "w")
output_txt.write("# detector slope intercept\n")

for run, source in RUN_SOURCES:
    for line in open(f"{DATA_DIR}/{source}_runs_{run}_peaks_{TAG}.txt"):
        if line.startswith("#") or not line.strip():
            continue
        fields = line.split()
        detector = int(fields[0])
        energy = float(fields[3])
        channel = float(fields[5])
        channel_error = float(fields[6])
        points_per_detector.setdefault(detector, []).append((energy, channel, channel_error))

output_pdf = f"{TAG}_calibration_curves.pdf"
canvas = ROOT.TCanvas(f"canvas_{TAG}", TAG, 900, 650)
canvas.Print(f"{output_pdf}[")

for detector in sorted(points_per_detector):
    entries = sorted(points_per_detector[detector])
    energies = array("d", [entry[0] for entry in entries])
    channels = array("d", [entry[1] for entry in entries])
    energy_errors = array("d", [0.0] * len(entries))
    channel_errors = array("d", [entry[2] for entry in entries])

    graph = ROOT.TGraph(len(entries), channels, energies)    
    graph.SetName(f"graph_{TAG}_{detector}")
    graph.SetTitle(f"{TAG} detector {detector};channel;energy [keV]")
    graph.SetMarkerStyle(20)

    fit = ROOT.TF1(f"{FIT_TYPE}_{TAG}_{detector}", FIT_TYPE, channels[0], channels[-1])
    fit.SetLineColor(ROOT.kRed)
    graph.Fit(fit, "QR")

    chi2 = fit.GetChisquare()

    output_txt.write(f"{detector} {fit.GetParameter(1):.6f} {fit.GetParameter(0):.6f}\n")

    canvas.Clear()
    graph.Draw("AP")
    fit.Draw("SAME")

    legend = ROOT.TLegend(0.15, 0.78, 0.60, 0.88)
    legend.AddEntry(fit, f"{FIT_TYPE}  #chi^{{2}} = {chi2:.2f}", "l")
    legend.Draw()

    canvas.Update()
    canvas.Print(output_pdf)
    print(f"detector {detector}: a = {fit.GetParameter(1):.6f} +- {fit.GetParError(1):.6f}, "
          f"b = {fit.GetParameter(0):.6f} +- {fit.GetParError(0):.6f}")

canvas.Print(f"{output_pdf}]")
output_txt.close()
input("wait")