//////////////////////////////////////////////////////////
// This class has been automatically generated on
// Wed Sep  9 13:27:40 2026 by ROOT version 6.34.04
// from TChain AD/
//////////////////////////////////////////////////////////

#ifndef E_DT_matrix_h
#define E_DT_matrix_h

#include <TROOT.h>
#include <TChain.h>
#include <TFile.h>
#include <TSelector.h>
#include <TTreeReader.h>
#include <TTreeReaderValue.h>
#include <TTreeReaderArray.h>
#include <TH2.h>
#include <TH1.h>

// Headers needed by this particular selector


class E_DT_matrix : public TSelector {
public :
   TTreeReader     fReader;  //!the tree reader
   TTree          *fChain = 0;   //!pointer to the analyzed TTree or TChain

      TH2F *histogram_energy_vs_time = 0;
         TH1F *histogram_energy = 0;
   TH1F *histogram_time = 0;
      //Calibration parameters
   float time_shift_by_detector[32] = {0.0};
   float energy_slope_by_detector[32] = {0.0};
   float energy_intercept_by_detector[32] = {0.0};

   // Readers to access the data (delete the ones you do not need).
   TTreeReaderValue<UShort_t> DATATRIG_CATS1 = {fReader, "DATATRIG_CATS1"};
   TTreeReaderValue<ULong64_t> DATATRIG_CATS1TS = {fReader, "DATATRIG_CATS1TS"};
   TTreeReaderValue<UShort_t> DATATRIG_CATS2 = {fReader, "DATATRIG_CATS2"};
   TTreeReaderValue<ULong64_t> DATATRIG_CATS2TS = {fReader, "DATATRIG_CATS2TS"};
   TTreeReaderValue<UShort_t> CONFDEC = {fReader, "CONFDEC"};
   TTreeReaderValue<ULong64_t> CONFDECTS = {fReader, "CONFDECTS"};
   TTreeReaderValue<Float_t> CATS1_X = {fReader, "CATS1_X"};
   TTreeReaderValue<Float_t> CATS1_Y = {fReader, "CATS1_Y"};
   TTreeReaderValue<Int_t> CATS1XVM = {fReader, "CATS1XVM"};
   TTreeReaderArray<Float_t> CATS1XV = {fReader, "CATS1XV"};
   TTreeReaderArray<UShort_t> CATS1XVN = {fReader, "CATS1XVN"};
   TTreeReaderValue<Int_t> CATS1YVM = {fReader, "CATS1YVM"};
   TTreeReaderArray<Float_t> CATS1YV = {fReader, "CATS1YV"};
   TTreeReaderArray<UShort_t> CATS1YVN = {fReader, "CATS1YVN"};
   TTreeReaderValue<Float_t> CATS2_X = {fReader, "CATS2_X"};
   TTreeReaderValue<Float_t> CATS2_Y = {fReader, "CATS2_Y"};
   TTreeReaderValue<Int_t> CATS2XVM = {fReader, "CATS2XVM"};
   TTreeReaderArray<Float_t> CATS2XV = {fReader, "CATS2XV"};
   TTreeReaderArray<UShort_t> CATS2XVN = {fReader, "CATS2XVN"};
   TTreeReaderValue<Int_t> CATS2YVM = {fReader, "CATS2YVM"};
   TTreeReaderArray<Float_t> CATS2YV = {fReader, "CATS2YV"};
   TTreeReaderArray<UShort_t> CATS2YVN = {fReader, "CATS2YVN"};
   TTreeReaderValue<Float_t> Xf = {fReader, "Xf"};
   TTreeReaderValue<Float_t> dX = {fReader, "dX"};
   TTreeReaderValue<Float_t> Yf = {fReader, "Yf"};
   TTreeReaderValue<Float_t> dY = {fReader, "dY"};
   TTreeReaderValue<Float_t> Zf = {fReader, "Zf"};
   TTreeReaderValue<Float_t> Xf_Corr = {fReader, "Xf_Corr"};
   TTreeReaderValue<Float_t> Yf_Corr = {fReader, "Yf_Corr"};
   TTreeReaderValue<Float_t> X2 = {fReader, "X2"};
   TTreeReaderValue<Float_t> Y2 = {fReader, "Y2"};
   TTreeReaderValue<Int_t> ParisQSVM = {fReader, "ParisQSVM"};
   TTreeReaderArray<Float_t> ParisQSV = {fReader, "ParisQSV"};
   TTreeReaderArray<UShort_t> ParisQSVN = {fReader, "ParisQSVN"};
   TTreeReaderArray<ULong64_t> ParisQSVTS = {fReader, "ParisQSVTS"};
   TTreeReaderValue<Int_t> ParisQLVM = {fReader, "ParisQLVM"};
   TTreeReaderArray<Float_t> ParisQLV = {fReader, "ParisQLV"};
   TTreeReaderArray<UShort_t> ParisQLVN = {fReader, "ParisQLVN"};
   TTreeReaderArray<ULong64_t> ParisQLVTS = {fReader, "ParisQLVTS"};
   TTreeReaderValue<Int_t> ParisCFDVM = {fReader, "ParisCFDVM"};
   TTreeReaderArray<Float_t> ParisCFDV = {fReader, "ParisCFDV"};
   TTreeReaderArray<UShort_t> ParisCFDVN = {fReader, "ParisCFDVN"};
   TTreeReaderValue<Int_t> ParisT1VM = {fReader, "ParisT1VM"};
   TTreeReaderArray<Float_t> ParisT1V = {fReader, "ParisT1V"};
   TTreeReaderArray<UShort_t> ParisT1VN = {fReader, "ParisT1VN"};
   TTreeReaderValue<Int_t> ParisT2VM = {fReader, "ParisT2VM"};
   TTreeReaderArray<Float_t> ParisT2V = {fReader, "ParisT2V"};
   TTreeReaderArray<UShort_t> ParisT2VN = {fReader, "ParisT2VN"};
   TTreeReaderValue<Int_t> ParisT3VM = {fReader, "ParisT3VM"};
   TTreeReaderArray<Float_t> ParisT3V = {fReader, "ParisT3V"};
   TTreeReaderArray<UShort_t> ParisT3VN = {fReader, "ParisT3VN"};
   TTreeReaderValue<Int_t> ParisTHFVM = {fReader, "ParisTHFVM"};
   TTreeReaderArray<Float_t> ParisTHFV = {fReader, "ParisTHFV"};
   TTreeReaderArray<UShort_t> ParisTHFVN = {fReader, "ParisTHFVN"};
   TTreeReaderArray<ULong64_t> Paris_RefTS = {fReader, "Paris_RefTS"};
   TTreeReaderArray<Float_t> Paris_RefCFD = {fReader, "Paris_RefCFD"};
   TTreeReaderValue<Float_t> ParisM = {fReader, "ParisM"};
   TTreeReaderValue<Int_t> S1_StrRawM = {fReader, "S1_StrRawM"};
   TTreeReaderArray<UShort_t> S1_StrRawNr = {fReader, "S1_StrRawNr"};
   TTreeReaderArray<UShort_t> S1_StrRaw = {fReader, "S1_StrRaw"};
   TTreeReaderArray<ULong64_t> S1_StrRawTS = {fReader, "S1_StrRawTS"};
   TTreeReaderValue<Int_t> S1_SecRawM = {fReader, "S1_SecRawM"};
   TTreeReaderArray<UShort_t> S1_SecRawNr = {fReader, "S1_SecRawNr"};
   TTreeReaderArray<UShort_t> S1_SecRaw = {fReader, "S1_SecRaw"};
   TTreeReaderArray<ULong64_t> S1_SecRawTS = {fReader, "S1_SecRawTS"};
   TTreeReaderValue<Float_t> S1_X = {fReader, "S1_X"};
   TTreeReaderValue<Float_t> S1_Y = {fReader, "S1_Y"};
   TTreeReaderValue<Float_t> S1_Z = {fReader, "S1_Z"};
   TTreeReaderValue<Float_t> S1_Theta = {fReader, "S1_Theta"};
   TTreeReaderValue<Float_t> S1_Phi = {fReader, "S1_Phi"};
   TTreeReaderValue<Float_t> S1_Erings = {fReader, "S1_Erings"};
   TTreeReaderValue<Float_t> S1_Esectors = {fReader, "S1_Esectors"};
   TTreeReaderArray<UShort_t> PlasticRaw = {fReader, "PlasticRaw"};
   TTreeReaderArray<ULong64_t> PlasticRawTS = {fReader, "PlasticRawTS"};
   TTreeReaderValue<Int_t> TACRawM = {fReader, "TACRawM"};
   TTreeReaderArray<UShort_t> TACRawNr = {fReader, "TACRawNr"};
   TTreeReaderArray<UShort_t> TACRaw = {fReader, "TACRaw"};
   TTreeReaderArray<ULong64_t> TACRawTS = {fReader, "TACRawTS"};
   TTreeReaderValue<Int_t> TAC_LISERawM = {fReader, "TAC_LISERawM"};
   TTreeReaderArray<UShort_t> TAC_LISERawNr = {fReader, "TAC_LISERawNr"};
   TTreeReaderArray<UShort_t> TAC_LISERaw = {fReader, "TAC_LISERaw"};
   TTreeReaderArray<ULong64_t> TAC_LISERawTS = {fReader, "TAC_LISERawTS"};
   TTreeReaderArray<UShort_t> IC_ZDDRaw = {fReader, "IC_ZDDRaw"};
   TTreeReaderArray<ULong64_t> IC_ZDDRawTS = {fReader, "IC_ZDDRawTS"};
   TTreeReaderArray<UShort_t> DC_ZDDRaw = {fReader, "DC_ZDDRaw"};
   TTreeReaderArray<ULong64_t> DC_ZDDRawTS = {fReader, "DC_ZDDRawTS"};
   TTreeReaderValue<Float_t> DC_ZDD_TSdX1 = {fReader, "DC_ZDD_TSdX1"};
   TTreeReaderValue<Float_t> DC_ZDD_TSdX2 = {fReader, "DC_ZDD_TSdX2"};
   TTreeReaderValue<Float_t> DC_ZDD_TSdY1 = {fReader, "DC_ZDD_TSdY1"};
   TTreeReaderValue<Float_t> DC_ZDD_TSdY2 = {fReader, "DC_ZDD_TSdY2"};
   TTreeReaderArray<UShort_t> EXO_ZDDRaw = {fReader, "EXO_ZDDRaw"};
   TTreeReaderArray<ULong64_t> EXO_ZDDRawTS = {fReader, "EXO_ZDDRawTS"};
   TTreeReaderValue<UShort_t> CHIO_LISE = {fReader, "CHIO_LISE"};
   TTreeReaderValue<ULong64_t> CHIO_LISETS = {fReader, "CHIO_LISETS"};
   TTreeReaderValue<Int_t> D4_LISERawM = {fReader, "D4_LISERawM"};
   TTreeReaderArray<UShort_t> D4_LISERawNr = {fReader, "D4_LISERawNr"};
   TTreeReaderArray<UShort_t> D4_LISERaw = {fReader, "D4_LISERaw"};
   TTreeReaderArray<ULong64_t> D4_LISERawTS = {fReader, "D4_LISERawTS"};
   TTreeReaderValue<Float_t> E_D4_C = {fReader, "E_D4_C"};
   TTreeReaderValue<Float_t> GalD4X_C = {fReader, "GalD4X_C"};
   TTreeReaderValue<Float_t> GalD4Y_C = {fReader, "GalD4Y_C"};
   TTreeReaderValue<Int_t> D6_LISERawM = {fReader, "D6_LISERawM"};
   TTreeReaderArray<UShort_t> D6_LISERawNr = {fReader, "D6_LISERawNr"};
   TTreeReaderArray<UShort_t> D6_LISERaw = {fReader, "D6_LISERaw"};
   TTreeReaderArray<ULong64_t> D6_LISERawTS = {fReader, "D6_LISERawTS"};
   TTreeReaderValue<Float_t> GalD6X_C = {fReader, "GalD6X_C"};
   TTreeReaderValue<Float_t> GalD6Y_C = {fReader, "GalD6Y_C"};
   TTreeReaderValue<Int_t> WireVM = {fReader, "WireVM"};
   TTreeReaderArray<Float_t> WireV = {fReader, "WireV"};
   TTreeReaderArray<UShort_t> WireVN = {fReader, "WireVN"};
   TTreeReaderValue<Float_t> WirePos = {fReader, "WirePos"};
   TTreeReaderValue<Float_t> WireM = {fReader, "WireM"};
   TTreeReaderValue<Float_t> xdisp_cm = {fReader, "xdisp_cm"};
   TTreeReaderValue<Float_t> A_Q_D4 = {fReader, "A_Q_D4"};
   TTreeReaderValue<Float_t> Beta_D4 = {fReader, "Beta_D4"};
   TTreeReaderValue<Float_t> TOF_CATSD4 = {fReader, "TOF_CATSD4"};
   TTreeReaderValue<Float_t> A_Q_D6 = {fReader, "A_Q_D6"};
   TTreeReaderValue<Float_t> Beta_D6 = {fReader, "Beta_D6"};
   TTreeReaderValue<Float_t> TOF_CFA = {fReader, "TOF_CFA"};
   TTreeReaderValue<Float_t> Id_6 = {fReader, "Id_6"};
   TTreeReaderValue<Float_t> Id_7 = {fReader, "Id_7"};
   TTreeReaderValue<Float_t> Id_8 = {fReader, "Id_8"};
   TTreeReaderValue<Float_t> Id_9 = {fReader, "Id_9"};
   TTreeReaderValue<Float_t> Id_10 = {fReader, "Id_10"};
   TTreeReaderValue<Float_t> Id_11 = {fReader, "Id_11"};
   TTreeReaderValue<Float_t> Id_12 = {fReader, "Id_12"};
   TTreeReaderValue<Float_t> Id_13 = {fReader, "Id_13"};
   TTreeReaderValue<Float_t> Id_14 = {fReader, "Id_14"};
   TTreeReaderValue<Float_t> A_Q_D4_D6 = {fReader, "A_Q_D4_D6"};
   TTreeReaderValue<Float_t> Beta_D4_D6 = {fReader, "Beta_D4_D6"};
   TTreeReaderValue<Int_t> Inner6MVM = {fReader, "Inner6MVM"};
   TTreeReaderArray<Float_t> Inner6MV = {fReader, "Inner6MV"};
   TTreeReaderArray<UShort_t> Inner6MVN = {fReader, "Inner6MVN"};
   TTreeReaderArray<ULong64_t> Inner6MVTS = {fReader, "Inner6MVTS"};
   TTreeReaderValue<Int_t> Inner20MVM = {fReader, "Inner20MVM"};
   TTreeReaderArray<Float_t> Inner20MV = {fReader, "Inner20MV"};
   TTreeReaderArray<UShort_t> Inner20MVN = {fReader, "Inner20MVN"};
   TTreeReaderArray<ULong64_t> Inner20MVTS = {fReader, "Inner20MVTS"};
   TTreeReaderValue<Int_t> DeltaTVM = {fReader, "DeltaTVM"};
   TTreeReaderArray<Float_t> DeltaTV = {fReader, "DeltaTV"};
   TTreeReaderArray<UShort_t> DeltaTVN = {fReader, "DeltaTVN"};
   TTreeReaderArray<ULong64_t> DeltaTVTS = {fReader, "DeltaTVTS"};
   TTreeReaderValue<Int_t> OutersVM = {fReader, "OutersVM"};
   TTreeReaderArray<Float_t> OutersV = {fReader, "OutersV"};
   TTreeReaderArray<UShort_t> OutersVN = {fReader, "OutersVN"};
   TTreeReaderValue<Int_t> BGOVM = {fReader, "BGOVM"};
   TTreeReaderArray<Float_t> BGOV = {fReader, "BGOV"};
   TTreeReaderArray<UShort_t> BGOVN = {fReader, "BGOVN"};
   TTreeReaderValue<Int_t> CSIVM = {fReader, "CSIVM"};
   TTreeReaderArray<Float_t> CSIV = {fReader, "CSIV"};
   TTreeReaderArray<UShort_t> CSIVN = {fReader, "CSIVN"};


   E_DT_matrix(TTree * /*tree*/ =0) { }
   ~E_DT_matrix() override { }
   Int_t   Version() const override { return 2; }
   void    Begin(TTree *tree) override;
   void    SlaveBegin(TTree *tree) override;
   void    Init(TTree *tree) override;
   bool    Notify() override;
   bool    Process(Long64_t entry) override;
   Int_t   GetEntry(Long64_t entry, Int_t getall = 0) override { return fChain ? fChain->GetTree()->GetEntry(entry, getall) : 0; }
   void    SetOption(const char *option) override { fOption = option; }
   void    SetObject(TObject *obj) override { fObject = obj; }
   void    SetInputList(TList *input) override { fInput = input; }
   TList  *GetOutputList() const override { return fOutput; }
   void    SlaveTerminate() override;
   void    Terminate() override;

   ClassDefOverride(E_DT_matrix,0);

};

#endif

#ifdef E_DT_matrix_cxx
void E_DT_matrix::Init(TTree *tree)
{
   // The Init() function is called when the selector needs to initialize
   // a new tree or chain. Typically here the reader is initialized.
   // It is normally not necessary to make changes to the generated
   // code, but the routine can be extended by the user if needed.
   // Init() will be called many times when running on PROOF
   // (once per file to be processed).

   fReader.SetTree(tree);
}

bool E_DT_matrix::Notify()
{
   // The Notify() function is called when a new file is opened. This
   // can be either for a new TTree in a TChain or when when a new TTree
   // is started when using PROOF. It is normally not necessary to make changes
   // to the generated code, but the routine can be extended by the
   // user if needed. The return value is currently not used.

   return true;
}


#endif // #ifdef E_DT_matrix_cxx
