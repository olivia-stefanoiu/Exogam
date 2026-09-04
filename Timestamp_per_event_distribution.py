import ROOT

ROOT.gROOT.SetBatch(False)
ROOT.gStyle.SetOptStat(1110)

DATA_DIR = "./calibs"
RUNS = "r0900"
TREE_NAME = "AD"

MULTIPLICITY_BRANCH = "Inner6MVM"
TIMESTAMP_BRANCH = "Inner6MVTS"

N_BINS = 200
X_MIN = -100.0
X_MAX = 100.0

chain = ROOT.TChain(TREE_NAME)
chain.Add(f"{DATA_DIR}/{RUNS}*.root")
print(f"{DATA_DIR}/{RUNS}*.root  ->  {chain.GetEntries()} entries")

# Explicit [0] and [1] indices fill once per event, not once per array element.
expression = f"{TIMESTAMP_BRANCH}[0]-{TIMESTAMP_BRANCH}[1]"
cut = f"{MULTIPLICITY_BRANCH}==2"

histogram_name = f"hist_timestamp_difference_{RUNS}"
chain.Draw(f"{expression}>>{histogram_name}({N_BINS},{X_MIN},{X_MAX})",
           cut, "goff")

histogram = ROOT.gDirectory.Get(histogram_name)
if histogram is None or histogram.GetEntries() == 0:
    raise SystemExit("empty selection -- check branch names and the cut")

histogram.SetDirectory(0)
histogram.SetTitle(f"{TIMESTAMP_BRANCH} difference, {MULTIPLICITY_BRANCH}==2;"
                   f"TS[0] - TS[1] [10 ns ticks];counts")
histogram.SetLineColor(ROOT.kBlack)
histogram.SetLineWidth(1)

print(f"in range {histogram.GetEntries():.0f}   "
      f"underflow {histogram.GetBinContent(0):.0f}   "
      f"overflow {histogram.GetBinContent(N_BINS + 1):.0f}")

canvas = ROOT.TCanvas("canvas_timestamp_difference",
                      "timestamp difference", 1200, 700)
histogram.Draw("hist")
canvas.Update()

input("press enter to close")