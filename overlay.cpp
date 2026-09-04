// Overlay the spectrum of one detector for two runs on a single canvas.
//
//   root -l 'overlay_runs.C'          -> detector 7, runs 901 and 903
//   root -l 'overlay_runs.C(12)'      -> detector 12
//
// Both histograms are drawn raw, with no scaling: run 903 is roughly
// 18 hours and run 901 roughly 16, so the vertical difference between
// them is a real difference in counts, not only in source activity.

void overlay(int detector = 7,
                  const char *data_dir = "./calibs",
                  const char *runs_first = "r0901",
                  const char *runs_second = "r0903",
                  int n_bins = 2000,
                  double x_min = 0.0,
                  double x_max = 4000.0)
{
    gStyle->SetOptStat(0);

    TChain *chain_first = new TChain("AD");
    TChain *chain_second = new TChain("AD");
    chain_first->Add(Form("%s/%s*.root", data_dir, runs_first));
    chain_second->Add(Form("%s/%s*.root", data_dir, runs_second));

    printf("  %s -> %lld entries\n", runs_first, chain_first->GetEntries());
    printf("  %s -> %lld entries\n", runs_second, chain_second->GetEntries());

    TString cut = Form("Inner20MVN==%d", detector);

    chain_first->Draw(Form("Inner20MV>>hist_first(%d,%g,%g)",
                           n_bins, x_min, x_max), cut, "goff");
    chain_second->Draw(Form("Inner20MV>>hist_second(%d,%g,%g)",
                            n_bins, x_min, x_max), cut, "goff");

    TH1F *hist_first = (TH1F *)gDirectory->Get("hist_first");
    TH1F *hist_second = (TH1F *)gDirectory->Get("hist_second");

    if (!hist_first || !hist_second) {
        printf("  one of the histograms is missing -- check the file pattern\n");
        return;
    }

    hist_first->SetDirectory(0);
    hist_second->SetDirectory(0);

    hist_first->SetLineColor(kBlue + 1);
    hist_second->SetLineColor(kRed + 1);
    hist_first->SetLineWidth(2);
    hist_second->SetLineWidth(2);

    hist_first->SetTitle(Form("detector %d;Inner20MV [channel];counts",
                              detector));

    // draw the taller one first so nothing is clipped by the y range
    TH1F *taller = (hist_first->GetMaximum() >= hist_second->GetMaximum())
                       ? hist_first : hist_second;
    TH1F *shorter = (taller == hist_first) ? hist_second : hist_first;

    TCanvas *canvas = new TCanvas("canvas_overlay",
                                  Form("detector %d", detector), 1200, 700);
    canvas->SetLogy();

    taller->Draw("hist");
    shorter->Draw("hist same");

    TLegend *legend = new TLegend(0.65, 0.75, 0.88, 0.88);
    legend->AddEntry(hist_first, Form("%s", runs_first), "l");
    legend->AddEntry(hist_second, Form("%s", runs_second), "l");
    legend->Draw();

    canvas->Update();
}