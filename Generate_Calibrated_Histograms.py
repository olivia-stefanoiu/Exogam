import ROOT

DATA_DIR = "./calibs"
TAG = "Inner6MV"
RUNS = "r0903"
SOURCE_NAME = "Bi207"
TREE_NAME = "AD"
VALUE_BRANCH = "Inner6MV"
DETECTOR_BRANCH = "Inner6MVN"
N_BINS, E_MIN, E_MAX = 10080, 60.0, 6000.0

calibration = {}
for line in open(f"{TAG}_calibration.txt"):
    if line.startswith("#") or not line.strip():
        continue
    fields = line.split()
    calibration[int(fields[0])] = (float(fields[1]), float(fields[2]))

chain = ROOT.TChain(TREE_NAME)
chain.Add(f"{DATA_DIR}/{RUNS}*.root")

hist_sum = ROOT.TH1D(f"hist_sum_{SOURCE_NAME}_{RUNS}_{TAG}",
                     f"{SOURCE_NAME} {RUNS} {TAG} sum;energy [keV];counts",
                     N_BINS, E_MIN, E_MAX)
hist_sum.SetDirectory(0)

detector_hists = []

for detector in sorted(calibration):
    slope, intercept = calibration[detector]
    hist_name = f"hist_{SOURCE_NAME}_{RUNS}_{TAG}_det{detector}"
    expression = f"{slope}*{VALUE_BRANCH}+{intercept}>>{hist_name}({N_BINS},{E_MIN},{E_MAX})"
    chain.Draw(expression, f"{DETECTOR_BRANCH}=={detector}", "goff")

    hist = ROOT.gDirectory.Get(hist_name)
    if hist is None or hist.GetEntries() == 0:
        print(f"  det {detector:2d}: empty selection")
        continue

    hist.SetDirectory(0)
    hist.SetTitle(f"{SOURCE_NAME} {RUNS} {TAG} detector {detector};energy [keV];counts")
    hist_sum.Add(hist)
    detector_hists.append(hist)
    print(f"  det {detector:2d}: {hist.GetEntries():.0f} entries")

canvas_overlay = ROOT.TCanvas(f"canvas_overlay_{SOURCE_NAME}_{RUNS}_{TAG}", "overlay", 1200, 700)
for index, hist in enumerate(detector_hists):
    hist.SetLineColor((index % 9) + 2)
    hist.Draw("HIST" if index == 0 else "HIST SAME")
canvas_overlay.Update()

canvas_sum = ROOT.TCanvas(f"canvas_sum_{SOURCE_NAME}_{RUNS}_{TAG}", "sum", 1200, 700)
hist_sum.Draw("HIST")
canvas_sum.Update()

canvas_overlay.SaveAs(f"{SOURCE_NAME}_{RUNS}_{TAG}_overlay.jpg")
canvas_sum.SaveAs(f"{SOURCE_NAME}_{RUNS}_{TAG}_sum.jpg")

output_file = ROOT.TFile(f"{SOURCE_NAME}_{RUNS}_{TAG}_calibrated.root", "RECREATE")
hist_sum.Write()
for hist in detector_hists:
    hist.Write()
output_file.Close()
print(f"wrote {SOURCE_NAME}_{RUNS}_{TAG}_calibrated.root")
input("wait")