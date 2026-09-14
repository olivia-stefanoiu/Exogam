#define E_DT_matrix_cxx

#include "E_DT_matrix.h"
#include <TH2.h>
#include <TStyle.h>
#include <TFile.h>
#include <fstream>

void E_DT_matrix::Begin(TTree * /*tree*/)
{
   TString option = GetOption();
}

void E_DT_matrix::SlaveBegin(TTree * /*tree*/)
{
   histogram_energy_vs_time = new TH2F("h2",
                                       "Energy vs aligned DeltaTV;DeltaTV;Energy [keV]",
                                       10000, 0, 70000,
                                       19980, 10, 10000);
      histogram_energy = new TH1F("h_energy", "Calibrated energy;Energy [keV];counts",
                               9990, 10, 10000);
   fOutput->Add(histogram_energy);

   histogram_time = new TH1F("h_time", "Aligned DeltaTV;DeltaTV;counts",
                             10000, 0, 70000);
   fOutput->Add(histogram_time);
   fOutput->Add(histogram_energy_vs_time);

   std::ifstream time_stream("DeltaTV_mean_per_crystal_energy_thresh_100.txt");
   int detector_number = 0;
   float detector_mean = 0.0;

   //reading DeltaTV calibration data
   while (time_stream >> detector_number >> detector_mean) {
      time_shift_by_detector[detector_number] = detector_mean - 31490.31;
   }
   time_stream.close();

   //Exogam energy calibration
   std::ifstream energy_stream("Inner6MV_calibration.txt");
   float calibration_slope = 0.0;
   float calibration_intercept = 0.0;
   while (energy_stream >> detector_number >> calibration_slope >> calibration_intercept) {
      energy_slope_by_detector[detector_number] = calibration_slope;
      energy_intercept_by_detector[detector_number] = calibration_intercept;
   }
   energy_stream.close();

   TString option = GetOption();
}
bool E_DT_matrix::Process(Long64_t entry)
{
   fReader.SetLocalEntry(entry);

   int Exogam_multiplicity = *Inner6MVM;
   if(Exogam_multiplicity!=1)return true;
   for (int hit_index = 0; hit_index < Exogam_multiplicity; hit_index++) {

      unsigned short crystal_number = Inner6MVN[hit_index];
      if (crystal_number == 0) continue;

      float raw_energy = Inner6MV[hit_index];
      float raw_time = DeltaTV[hit_index];

      if (raw_energy <= 300 || raw_time <= 0) continue;

      float calibrated_energy = energy_slope_by_detector[crystal_number] * raw_energy
                                + energy_intercept_by_detector[crystal_number];
      float aligned_time = raw_time - time_shift_by_detector[crystal_number];

      histogram_energy_vs_time->Fill(aligned_time, raw_energy);
            histogram_energy->Fill(raw_energy);
      histogram_time->Fill(aligned_time);
   }

   return true;
}

void E_DT_matrix::SlaveTerminate()
{
}

void E_DT_matrix::Terminate()
{
   histogram_energy_vs_time = dynamic_cast<TH2F*>(fOutput->FindObject("h2"));
   TFile output_file("E_DT_matrix_raw_Mult1_thresh300.root", "RECREATE");
    histogram_energy = dynamic_cast<TH1F*>(fOutput->FindObject("h_energy"));
   histogram_time = dynamic_cast<TH1F*>(fOutput->FindObject("h_time"));
   histogram_energy->Write();
   histogram_time->Write();
   histogram_energy_vs_time->Write();
   output_file.Close();

}