void Hist_overlay(){
    TFile *file_Eu = TFile::Open("./calibs/r0901_000a.root");
    TFile *file_BG = TFile::Open("./calibs/r0904_000a.root");
    TFile *file_Bi = TFile::Open("./calibs/r0900_000a.root");

    TTree *tree_Eu = (TTree*)file_Eu->Get("AD");
    TTree *tree_BG = (TTree*)file_BG->Get("AD");
    TTree *tree_Bi = (TTree*)file_Bi->Get("AD");

    tree_Eu->Draw("Inner6MV>>hist_Eu(19990,10,20000)", "Inner6MVN==6", "goff");
    tree_BG->Draw("Inner6MV>>hist_BG(19990,10,20000)", "Inner6MVN==6", "goff");
    tree_Bi->Draw("Inner6MV>>hist_Bi(19990,10,20000)", "Inner6MVN==6 && Sum$(BGOVN==6 && BGOV>80)==0", "goff");

    TH1F *histogram_Eu = (TH1F*)gDirectory->Get("hist_Eu");
    TH1F *histogram_BG = (TH1F*)gDirectory->Get("hist_BG");
    TH1F *histogram_Bi = (TH1F*)gDirectory->Get("hist_Bi");

    histogram_BG->SetLineColor(kRed);
    histogram_Bi->SetLineColor(kBlue);
    histogram_Eu->SetLineColor(kGreen);


    new TCanvas();
    histogram_Eu->Draw("HIST");
    histogram_BG->Draw("HIST SAME");
   // histogram_Bi->Draw("HIST SAME");
}