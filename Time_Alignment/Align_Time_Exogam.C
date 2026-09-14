#define Align_Time_Exogam_cxx
// The class definition in Align_Time_Exogam.h has been generated automatically
// by the ROOT utility TTree::MakeSelector(). This class is derived
// from the ROOT class TSelector. For more information on the TSelector
// framework see $ROOTSYS/README/README.SELECTOR or the ROOT User Manual.


// The following methods are defined in this file:
//    Begin():        called every time a loop on the tree starts,
//                    a convenient place to create your histograms.
//    SlaveBegin():   called after Begin(), when on PROOF called only on the
//                    slave servers.
//    Process():      called for each event, in this function you decide what
//                    to read and fill your histograms.
//    SlaveTerminate: called at the end of the loop on the tree, when on PROOF
//                    called only on the slave servers.
//    Terminate():    called at the end of the loop on the tree,
//                    a convenient place to draw/fit your histograms.
//
// To use this file, try the following session on your Tree T:
//
// root> T->Process("Align_Time_Exogam.C")
// root> T->Process("Align_Time_Exogam.C","some options")
// root> T->Process("Align_Time_Exogam.C+")
//


#include "Align_Time_Exogam.h"
#include <TH2.h>
#include <TStyle.h>
#include <fstream>
#include <TFile.h>


void Align_Time_Exogam::Begin(TTree * /*tree*/)
{
   // The Begin() function is called at the start of the query.
   // When running with PROOF Begin() is only called on the client.
   // The tree argument is deprecated (on PROOF 0 is passed).

   TString option = GetOption();
}

void Align_Time_Exogam::SlaveBegin(TTree * /*tree*/)
{
   histogram_Exogam_tv_vs_crystal = new TH2F("h2",
                                             "DeltaTV:Inner6MVN;Inner6MVN;DeltaTV",
                                             32, -0.5, 31.5,
                                             10000, 0, 70000);
   fOutput->Add(histogram_Exogam_tv_vs_crystal);

   time_shift_by_detector.assign(32, 0.0);

   std::ifstream input_stream("DeltaTV_mean_per_crystal_energy_thresh_100.txt");
   int detector_number = 0;
   float detector_mean = 0.0;
   while (input_stream >> detector_number >> detector_mean) {
      time_shift_by_detector[detector_number] = detector_mean - 31490.31;
   }
   input_stream.close();

   TString option = GetOption();
}

bool Align_Time_Exogam::Process(Long64_t entry)
{
   fReader.SetLocalEntry(entry);

   int Exogam_multiplicity = *Inner6MVM;

   for (int hit_index = 0; hit_index < Exogam_multiplicity; hit_index++) {

      float Exogam_energy = Inner6MV[hit_index];
      float Exogam_time = DeltaTV[hit_index];
      unsigned short crystal_number = Inner6MVN[hit_index];

      if (Exogam_energy > 100 && Exogam_time > 0) {
         histogram_Exogam_tv_vs_crystal->Fill(crystal_number,
                                              Exogam_time - time_shift_by_detector[crystal_number]);
      }
   }

   return true;
}

void Align_Time_Exogam::SlaveTerminate()
{
   // The SlaveTerminate() function is called after all entries or objects
   // have been processed. When running with PROOF SlaveTerminate() is called
   // on each slave server.

}
void Align_Time_Exogam::Terminate()
{
   histogram_Exogam_tv_vs_crystal = dynamic_cast<TH2F*>(fOutput->FindObject("h2"));

   TFile output_file("Delta_TV_Inner6MVN_aligned.root", "RECREATE");
   histogram_Exogam_tv_vs_crystal->Write();
   output_file.Close();
}