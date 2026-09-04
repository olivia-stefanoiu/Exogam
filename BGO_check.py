import ROOT

ROOT.gROOT.SetBatch(True)

tag = "run"
first_index = 0
last_index = 31
energy_threshold = 400

chain = ROOT.TChain("AD")
chain.Add("./calibs/*900*")
print(chain.GetNtrees(), chain.GetEntries())

canvas = ROOT.TCanvas("canvas_" + tag, tag, 900, 700)
output_name = "csi_scan_%s.pdf" % tag
canvas.Print(output_name + "[")

for index in range(first_index, last_index + 1):
    histogram_name = "bgovn_%s_%d" % (tag, index)
    selection = "Inner6MVN==%d && Inner6MV>%g" % (index, energy_threshold)

   # chain.Draw("BGOVN >> %s(32,0,32)" % histogram_name, selection)
    chain.Draw("CSIVN >> %s(32,0,32)" % histogram_name, selection)


    histogram = ROOT.gDirectory.Get(histogram_name)
    if not histogram:
        continue

    histogram.SetTitle("BGOVN  |  Inner6MVN==%d  &&  Inner6MV>%g" % (index, energy_threshold))
    histogram.GetXaxis().SetTitle("BGOVN")
    histogram.Draw()

    canvas.Print(output_name)

canvas.Print(output_name + "]")
print("wrote " + output_name)